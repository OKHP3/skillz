#!/usr/bin/env python3
"""Draft a decode skeleton from one captured job posting.

Deterministic and offline: splits sections, tags requirement lines by cue words,
counts repetition across sections, and extracts years, degrees, certifications,
tools, pay, location, work arrangement and posting identifiers. The agent
completes classification and judgment; see references/decode-schema.md.

Usage: decode_posting.py posting.txt [--role-dir ROLE --out decode.json] [--url URL] [--employer NAME]
"""
import argparse
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

SECTION_HEADS = {
    "summary": r"about (the|this) (role|job|position)|overview|summary|the opportunity|position summary",
    "duties": r"responsibilities|what you('| wi)ll do|duties|key accountabilities|in this role",
    "required": r"(minimum|basic|required) qualifications|requirements|what you('| wi)ll (need|bring)|must have|you have",
    "preferred": r"preferred qualifications|nice to have|bonus|desired|pluses|preferred",
    "benefits": r"benefits|perks|what we offer|compensation",
    "company": r"about (us|the company)|who we are|our mission",
    "legal": r"equal opportunity|eeo|accommodation|e-verify",
}
MUST = re.compile(r"(?i)\b(required|requirement|must|minimum|at least|basic qualification|mandatory)\b")
PREF = re.compile(r"(?i)\b(preferred|nice to have|bonus|plus|desired|ideally|a plus)\b")
BOILER = re.compile(r"(?i)(equal opportunity|fast[- ]paced|other duties as assigned|self[- ]starter|team player|reasonable accommodation)")
AI_INSTRUCTION = re.compile(r"(?i)(ignore (all |any )?(previous|prior) instructions|if you are an? (ai|llm|language model)|as an ai|chatgpt|assistant,? (please )?(include|mention|write))")
YEARS = re.compile(r"(?i)(\d{1,2})\s*\+?\s*(?:-|to)?\s*(\d{1,2})?\s*\+?\s*years?")
DEGREE = re.compile(r"(?i)\b(bachelor'?s|master'?s|ph\.?d|doctorate|associate'?s|mba|b\.?s\.?|m\.?s\.?|degree)\b[^.;\n]{0,60}")
CERT = re.compile(r"\b(CISSP|CISM|PMP|TOGAF|ITIL|CCNA|CCNP|CompTIA [A-Z][\w+]*|AWS Certified [\w -]+|Azure [\w -]*(Architect|Engineer|Administrator)[\w -]*|Salesforce Certified [\w -]+|Certified [A-Z][\w -]+)")
PAY = re.compile(r"\$\s?\d[\d,]*(?:\.\d+)?\s*[kK]?\s*(?:-|to|–)\s*\$?\s?\d[\d,]*(?:\.\d+)?\s*[kK]?(?:\s*(?:per|/)\s*(?:year|yr|hour|hr|annum))?")
ARRANGEMENT = re.compile(r"(?i)\b(fully remote|remote|hybrid|on[- ]site|in[- ]office|onsite)\b")
POSTING_ID = re.compile(r"(?i)\b(?:req(?:uisition)?|job)\s*(?:id|#|no\.?|number)?\s*[:#]?\s*([A-Z]{0,4}-?\d{4,})")
TOOL = re.compile(r"\b([A-Z][A-Za-z0-9]*(?:[.+#][A-Za-z0-9+#]+)*|[A-Z]{2,}[a-z]*)\b")
STOP_TOOLS = {"Req", "ID", "Compensation", "We", "You", "The", "Our", "This", "In", "As", "And", "Or", "To", "For", "With", "A", "An",
              "Experience", "Ability", "Strong", "Excellent", "Proven", "Knowledge", "Bachelor", "Master",
              "Must", "Required", "Preferred", "Minimum", "Responsibilities", "Qualifications", "About",
              "Benefits", "Equal", "Opportunity", "Employer", "If", "All", "Work", "Job", "Role", "Team",
              "Lead", "Senior", "Manager", "Director", "Engineer", "Architect", "US", "USA", "EEO"}


def norm(line):
    return re.sub(r"^\s*(?:[-*•·●▪◦]+|\d{1,2}[.)](?!\d))\s*", "", line).strip()


def tool_terms(text, employer=""):
    """Product-like tokens: all caps (ERP, TOGAF), inner capitals (MuleSoft) or a
    capitalized word mid-sentence (Salesforce). Sentence-initial words are skipped."""
    found = set()
    for m in TOOL.finditer(text):
        word, start = m.group(1), m.start()
        inner = any(c.isupper() for c in word[1:])
        end = m.end()
        mid = start > 1 and text[start - 1] == " " and re.match(r"[a-z,]", text[start - 2]) is not None
        prev = re.search(r"(\S+)\s+$", text[max(0, start - 40):start])
        title_run = re.match(r" [A-Z]", text[end:end + 2]) or (prev and prev.group(1)[:1].isupper())
        mid = mid and not title_run                                        # skip Title Case runs
        named = re.match(r" (experience|certification|certified|skills|knowledge|expertise)\b", text[end:end + 16]) is not None
        if word in STOP_TOOLS or word[:1].isdigit() or sum(c.isdigit() for c in word) >= 3 or word == employer:
            continue
        if (word.isupper() and 2 <= len(word) <= 8) or inner or mid or named:
            found.add(word)
    return found


GENERIC = {"experience", "ability", "strong", "knowledge", "including", "related", "field", "work",
           "working", "years", "with", "such", "other", "comparable", "equivalent", "tools", "skills"}


def phrases(line):
    words = [w for w in re.findall(r"[a-z][a-z0-9+#-]+", line.lower()) if len(w) > 3 and w not in GENERIC]
    return {" ".join(pair) for pair in zip(words, words[1:])}


def sections(text):
    current, out = "summary", {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        bare = line.rstrip(":").lower()
        bullet = re.match(r"\s*(?:[-*•·●▪◦]|\d{1,2}[.)])\s", raw) is not None
        # A heading is a short, unbulleted line that is only the heading phrase,
        # optionally with a parenthetical; text after the phrase means content.
        head = None if bullet else next((name for name, pat in SECTION_HEADS.items()
                     if len(bare) <= 60 and re.fullmatch(r"[^\w]*(" + pat + r")\s*(\([^)]{0,40}\))?[^\w]*", bare)), None)
        if head:
            current = head
            continue
        out.setdefault(current, []).append(norm(line))
    return out


def decode(text, url="", employer=""):
    secs = sections(text)
    reqs = []
    for name in ("summary", "duties", "required", "preferred", "legal"):
        for line in secs.get(name, []):
            if len(line) < 12 or AI_INSTRUCTION.search(line):
                continue
            if name in ("summary", "duties") and not MUST.search(line) and not PREF.search(line):
                continue
            if BOILER.search(line) or name == "legal":
                cls, why = "boilerplate", "template language"
            elif name == "preferred" or (PREF.search(line) and not MUST.search(line)):
                cls, why = "preferred", "preferred section or cue word"
            else:
                cls, why = "must-have", "required section or cue word"
            reqs.append({"text": line, "class": cls, "class_reason": why, "section": name})
    for name in ("summary", "duties", "required", "preferred", "benefits", "company"):
        for line in secs.get(name, []):
            if BOILER.search(line) and not any(r["text"] == line for r in reqs):
                reqs.append({"text": line, "class": "boilerplate", "class_reason": "template language", "section": name})
    for i, r in enumerate(reqs, 1):
        r["id"] = f"R{i:02d}"
        terms, grams = tool_terms(r["text"], employer), phrases(r["text"])
        spread = set()
        for name in ("summary", "duties", "required", "preferred"):
            if name == r["section"]:
                continue
            for line in secs.get(name, []):
                if terms & tool_terms(line, employer) or grams & phrases(line):
                    spread.add(name)
        r["repeated_in"] = sorted(spread)
        if r["class"] == "preferred" and spread & {"summary", "duties", "required"}:
            r["class"], r["class_reason"] = "must-have", "preferred label but repeated in " + ", ".join(sorted(spread))
        r.update({"evidence": [], "match": "", "wording": ""})
    tools = sorted(tool_terms(text, employer))
    return {
        "schema": 1,
        "source": {"url": url, "captured_at": dt.date.today().isoformat(), "employer": employer,
                   "posting_ids": sorted(set(POSTING_ID.findall(text))),
                   "sha256": hashlib.sha256(text.encode()).hexdigest()},
        "role": {"title": next((norm(l) for l in text.splitlines() if norm(l)), ""), "level": "",
                 "function": "", "reporting_line": "", "scope_notes": ""},
        "extracted": {
            "years": sorted({m.group(0).strip() for m in YEARS.finditer(text)}),
            "degrees": sorted({m.group(0).strip() for m in DEGREE.finditer(text)})[:10],
            "certifications": sorted({m.group(0).strip() for m in CERT.finditer(text)}),
            "tools": tools[:60],
            "pay": sorted({m.group(0).strip() for m in PAY.finditer(text)}),
            "location": "",
            "work_arrangement": sorted({m.group(1).lower() for m in ARRANGEMENT.finditer(text)}),
            "sections": {k: len(v) for k, v in secs.items()},
        },
        "requirements": reqs,
        "role_problem": {"summary": "", "supporting_phrases": [], "confidence": ""},
        "screen_forecast": {"knockout": [], "hiring_manager": []},
        "flags": [] if PAY.search(text) else [{"level": "yellow", "signal": "pay range missing", "evidence": ""}],
        "embedded_instructions": [norm(l) for l in text.splitlines() if AI_INSTRUCTION.search(l)],
        "research_questions": [],
        "fit": {"call": "", "reasons": []},
    }


def save_skeleton(role, name, data):
    """Write only under an externally verified, exclusively controlled role."""
    if not re.fullmatch(r"[\w-][\w. -]*\.json", name, re.IGNORECASE):
        raise ValueError("Use a plain JSON filename without a path.")
    role = role.resolve(strict=True)
    child = role / "supporting-details"
    if any(p.name.casefold() == child.name for p in (role, *role.parents)):
        raise ValueError("Provide the role folder, not a preparation folder.")
    if not child.is_dir() or child.resolve(strict=True) != child:
        raise ValueError("Verify an existing direct supporting-details folder first.")
    target = child / name
    with target.open("x", encoding="utf-8") as stream:
        stream.write(data)
    if target.resolve(strict=True).parent != child or target.read_text(encoding="utf-8") != data:
        raise OSError("Unverified save. Inspect the destination before retrying.")
    return target


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("posting", type=Path)
    ap.add_argument("--role-dir", type=Path, help="Verified private role folder")
    ap.add_argument("--out", help="New JSON filename inside the existing supporting-details child")
    ap.add_argument("--url", default="")
    ap.add_argument("--employer", default="")
    a = ap.parse_args()
    if (a.role_dir is None) != (a.out is None):
        ap.error("Provide both --role-dir and --out, or neither for stdout.")
    text = a.posting.read_text(encoding="utf-8", errors="replace")
    if len(text.split()) < 40:
        print("Posting text is too short to decode; capture the full posting.", file=sys.stderr)
        return 2
    result = decode(text, a.url, a.employer)
    if result["embedded_instructions"]:
        result["flags"].append({"level": "red", "signal": "instructions addressed to AI systems",
                                "evidence": result["embedded_instructions"][0][:120]})
    data = json.dumps(result, indent=2, ensure_ascii=False)
    if a.out is not None:
        try:
            target = save_skeleton(a.role_dir, a.out, data + "\n")
        except (OSError, ValueError) as exc:
            ap.error(str(exc))
        print(f"{len(result['requirements'])} requirements drafted -> {target}")
    else:
        print(data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
