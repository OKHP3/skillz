#!/usr/bin/env python3
"""Résumé quality gate: grade role-specific résumés against a candidate's fact ledger and master sources.

The ledger (see references/ledger-schema.md) is a machine-checkable projection of the
candidate's career evidence canon. It holds contact details, banned patterns, restricted
disclosures, soft checks, canonical metrics and the files whose numbers count as verified.

Two modes:
  catalog  Grade every résumé under a Role-Specific Résumés folder and write a ranked catalog.
  single   Grade one draft before delivery (exit code 0 = pass, 1 = blocked or below threshold).

Only the standard library plus python-docx and openpyxl are needed. Nothing is sent over the network.
"""
import argparse, json, os, re, subprocess, sys, zipfile, datetime, collections

RUBRIC_VERSION = "2026-12-19.1"
WEIGHTS = {"fact": 25, "evidence": 20, "tailoring": 20, "voice": 15, "structure": 20}
EXCLUDE_DIRS = re.compile(r"(?i)(supporting-details|preserved|/before/|/evidence|/sources|concepts-and-examples|archive|_to_delete)")
NOT_RESUME = re.compile(r"(?i)(cover|letter|follow-?up|thank|interview|brief|notes|job-description|description|posting|merge-map|status|question|answers|screening|prep|outreach|pitch|deck|spec|mission)")
STOP = set("""a an the and or of to in for on with by at from as is are be will you your our we us this that these those it its
their they them who what which when where how all any can may must should would could more most other such into over under per via
than then also not no yes using use used work working team teams role roles position job jobs candidate candidates experience
experiences years year ability able strong excellent including include includes required preferred plus etc across within
new well help helps support supports make makes ensure ensures based level levels skills skill knowledge understanding
company companies business businesses opportunity opportunities apply equal employer status race color religion sex sexual
orientation gender identity national origin disability veteran protected law benefits salary pay range location remote hybrid
office day days time full part per hour annual bonus eligible medical dental vision 401k pto paid leave""".split())

# ---------------------------------------------------------------- text extraction
def docx_text(path):
    try:
        import docx  # python-docx
        d = docx.Document(path)
        parts = [p.text for p in d.paragraphs]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text for c in row.cells))
        # headers/footers carry contact lines on some templates
        for s in d.sections:
            for p in s.header.paragraphs + s.footer.paragraphs:
                parts.append(p.text)
        return "\n".join(x for x in parts if x is not None)
    except Exception:
        try:
            x = zipfile.ZipFile(path).read("word/document.xml").decode("utf8", "ignore")
            paras = re.findall(r"<w:p[ >].*?</w:p>", x, re.S)
            return "\n".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paras)
        except Exception:
            return ""

def docx_pages(path):
    try:
        x = zipfile.ZipFile(path).read("docProps/app.xml").decode("utf8", "ignore")
        m = re.search(r"<Pages>(\d+)</Pages>", x)
        return int(m.group(1)) if m else None
    except Exception:
        return None

def any_text(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return docx_text(path)
    if ext == ".pdf":
        try:
            return subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, timeout=60).stdout
        except Exception:
            return ""
    if ext == ".json":
        try:
            with open(path, encoding="utf8") as source:
                data = json.load(source)
        except Exception:
            return ""
        out = []
        def walk(v):
            if isinstance(v, str): out.append(v)
            elif isinstance(v, dict): [walk(x) for x in v.values()]
            elif isinstance(v, list): [walk(x) for x in v]
        walk(data)
        return "\n".join(out)
    try:
        with open(path, encoding="utf8", errors="ignore") as source:
            return source.read()
    except Exception:
        return ""

# ---------------------------------------------------------------- helpers
ID_CONTEXT = re.compile(r"(?i)(?:\b|#)(req(uisition)?|job|posting|position|opening|ref(erence)?|id|no\.?|number|#)\W{0,4}[A-Z]{0,3}-?$")
NUM_RE = re.compile(r"(?<![\w/.-])\$?\d[\d,]*(?:\.\d+)?\+?%?(?![\w/])")
WORD_NUMS = {"two": "2", "three": "3", "four": "4", "five": "5", "six": "6",
             "seven": "7", "eight": "8", "nine": "9", "ten": "10"}
# A small count of a named thing ("six models", "eight-part series", "3 agents") is a
# claim like any other number; bare small numbers stay unpoliced because they are noisy.
COUNT_NOUNS = (r"(?:apps?|applications?|models?|agents?|skills?|posts?|articles?|parts?|"
               r"people|users?|designers?|estimators?|teams?|sites?|projects?|workflows?|"
               r"solutions?|systems?|integrations?|pilots?|prototypes?|certifications?|"
               r"courses?|workshops?|repos|repositories|tools?|series|releases?)")
# A duration or scale can sit between a number and a noun without counting it.
# Keep ordinary modifiers, including hyphenated adjectives such as "year-end".
TIME_UNIT = (r"(?:seconds?|minutes?|hours?|days?|weeks?|months?|quarters?|"
             r"years?|decades?|hrs?|mos?|yrs?)")
SCALE = r"(?:hundred|thousand|million|billion|trillion)"
COUNT_MODIFIER = rf"(?!(?:{TIME_UNIT}|{SCALE})\s)[a-z][\w+-]*\s+"
# Capture a leading scale or tens word so "six hundred and five users" cannot
# contribute the trailing five as a separate count.
COMPOUND_PREFIX = rf"(?:{SCALE}(?:\s+and)?|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
SMALL_COUNT_RE = re.compile(
    rf"(?i)(?<![\w.$-])(?P<prefix>{COMPOUND_PREFIX}\s+)?"
    r"(?P<count>" + "|".join(WORD_NUMS) + r"|[2-9]|10)"
    rf"(?:-(?!{TIME_UNIT}\b)|\s+)(?:{COUNT_MODIFIER}){{0,2}}?{COUNT_NOUNS}\b"
)

def numbers_in(text):
    out = set()
    for m in NUM_RE.finditer(text):
        raw = m.group(0)
        n = raw.replace("$", "").replace(",", "").replace("+", "").replace("%", "")
        try:
            v = float(n)
        except ValueError:
            continue
        if 1980 <= v <= 2035 and "." not in n:   # years
            continue
        if v <= 10:                                 # small counts are too noisy to police
            continue
        if "," not in raw and "$" not in raw and len(n) >= 6 and ID_CONTEXT.search(text[max(0, m.start() - 24):m.start()]):
            continue                                # requisition and posting IDs, not claims
        out.add(n.rstrip("0").rstrip(".") if "." in n else n)
    for m in SMALL_COUNT_RE.finditer(text):
        if m.group("prefix"):
            continue
        token = m.group("count").lower()
        out.add(WORD_NUMS.get(token, token))
    return out

def jd_keywords(jd, k=40):
    words = re.findall(r"[a-z][a-z+#./-]{2,}", jd.lower())
    words = [w.strip("./-") for w in words if w.strip("./-") not in STOP and not w.isdigit()]
    uni = collections.Counter(words)
    bi = collections.Counter(" ".join(p) for p in zip(words, words[1:]) if p[0] != p[1])
    ranked = [w for w, c in bi.most_common(60) if c >= 2][:15] + [w for w, _ in uni.most_common(80)]
    seen, out = set(), []
    for w in ranked:
        if w not in seen:
            seen.add(w); out.append(w)
        if len(out) >= k:
            break
    return out

def choppy_runs(text):
    sents = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]
    runs, cur = 0, 0
    for s in sents:
        if len(s.split()) <= 5 and not re.search(r"\||\d{3}-\d{3}|@|\.com", s):
            cur += 1
            if cur == 3:
                runs += 1
        else:
            cur = 0
    return runs

def target_from_folder(folder):
    base = os.path.basename(folder.rstrip("/"))
    title = re.sub(r"-(R?\d{3,}R?|LI\d+|REQ\d+|JN\d+(-\d+)?|\d{6,}|\d{8}|[0-9a-f]{8})$", "", base)
    title = re.sub(r"-(\d{8})$", "", title)
    return base, title.replace("-", " ")

def allowed_disclosures(target, ledger, explicit=()):
    """IDs of restricted disclosures permitted for this target (folder or role name) plus explicit grants."""
    t = (target or "").lower()
    ok = set(explicit or ())
    for d in ledger.get("restricted_disclosures", []):
        for pat in d.get("allowed_target_patterns", []):
            if re.search(pat, t, re.I):
                ok.add(d["id"])
    return ok

# ---------------------------------------------------------------- grading
def grade(text, pages, ledger, allowed_numbers, jd_text=None, role_title="", allowed=None, is_master=False, target_ids=()):
    findings, gates = [], []
    low = text.lower()

    # hard gates
    allowed = set(allowed or ())
    for g in ledger["hard_gates"]:
        if g.get("special") == "restricted_disclosures":
            for d in ledger.get("restricted_disclosures", []):
                if is_master or d["id"] in allowed:
                    continue
                hits = [t for t in d.get("terms", []) if re.search(r"\b" + re.escape(t) + r"\b", text, re.I)]
                if hits:
                    gates.append(f"{g['id']} {d['name']} (found: {', '.join(sorted(set(hits)))})")
            continue
        if g.get("special") == "contact":
            c = ledger["contact"]
            phones = set(re.findall(r"\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}", text))
            emails = set(e.lower() for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
            bad_ph = [p for p in phones if c.get("phone") and re.sub(r"\D", "", p) != re.sub(r"\D", "", c["phone"])]
            bad_em = [e for e in emails if c.get("email") and e != c["email"].lower()]
            if bad_ph or bad_em:
                gates.append(f"{g['id']} {g['name']} (unexpected: {', '.join(bad_ph + bad_em)})")
            continue
        m = re.search(g["pattern"], text)
        if m:
            snippet = text[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
            gates.append(f"{g['id']} {g['name']} (…{snippet}…)")

    # fact accuracy and currency (25)
    fact = WEIGHTS["fact"]
    voice = WEIGHTS["voice"]
    for s in ledger["soft_checks"]:
        if s.get("context") and not re.search(s["context"], text):
            continue
        if s.get("unless") and re.search(s["unless"], text):
            continue
        hits = re.findall(s["pattern"], text, re.M)
        n = len(hits)
        if not n:
            continue
        pen = min(s.get("penalty", 0) * n, s.get("cap", 99)) if s.get("per_hit") else s.get("penalty", 0)
        if s.get("dimension") == "voice":
            voice -= pen
        else:
            fact -= pen
        findings.append(f"{s['id']} {s['name']}" + (f" x{n}" if s.get("per_hit") else ""))

    nums = numbers_in(text)
    unverified = sorted(n for n in nums if n not in allowed_numbers and n not in set(target_ids))
    if unverified and not is_master:
        fact -= min(len(unverified), 8)
        findings.append("Numbers not found in master sources: " + ", ".join(unverified[:12]))
    fact = max(fact, 0)

    # evidence density (20)
    found = [m for m in ledger["canonical_metrics"] if re.search(m["pattern"], text)]
    evidence = min(WEIGHTS["evidence"], round(len(found) * 2.5, 1))

    # tailoring (20)
    if jd_text and len(jd_text) > 400:
        kws = jd_keywords(jd_text)
        hit = [k for k in kws if k in low]
        cov = len(hit) / max(len(kws), 1)
        tailoring = round(min(1.0, cov / 0.6) * WEIGHTS["tailoring"], 1)
        tailor_note = f"JD coverage {len(hit)}/{len(kws)}"
        missing = [k for k in kws if k not in low][:10]
    else:
        words = [w for w in re.findall(r"[a-z]{3,}", role_title.lower()) if w not in STOP]
        head = low[:600]
        cov = sum(1 for w in words if w in head) / max(len(words), 1)
        tailoring = round(min(1.0, cov) * 12, 1)
        tailor_note = "No JD on file; headline-to-title match only (max 12)"
        missing = []

    # voice and honesty (15)
    runs = choppy_runs(text)
    if runs:
        voice -= min(runs * 2, 6); findings.append(f"Choppy short-sentence runs x{runs}")
    if not any(mk in low for mk in ledger["honest_scoping_markers"]):
        voice -= 2; findings.append("No honest-scoping language (pilot, synthetic, proposed, underway…)")
    voice = max(voice, 0)

    # structure and completeness (20)
    c = ledger["contact"]
    structure = 0
    structure += 3 if c.get("phone") and re.sub(r"\D", "", c["phone"]) in re.sub(r"\D", "", text) else 0
    structure += 3 if c.get("email") and c["email"].lower() in low else 0
    structure += 2 if c.get("linkedin") and c["linkedin"].lower() in low else 0
    structure += 3 if re.search(r"(?i)experience", text) else 0
    structure += 2 if re.search(r"(?i)education|credentials|certifications", text) else 0
    structure += 2 if re.search(r"(?i)skills|competencies|stack|tools", text) else 0
    wc = len(text.split())
    if is_master:
        structure += 3
    elif pages:
        structure += 3 if 1 <= pages <= 3 else 0
        if pages > 3: findings.append(f"{pages} pages (target 2, max 3)")
    else:
        structure += 3 if 450 <= wc <= 1300 else 1
    portfolio = c.get("portfolio_patterns") or []
    structure += 2 if any(re.search(pat, text, re.I) for pat in portfolio) else 0

    total = round(fact + evidence + tailoring + voice + structure, 1)
    if gates:
        grade_ = "Blocked"
    else:
        grade_ = "A" if total >= 85 else "B" if total >= 75 else "C" if total >= 65 else "D"
    return {
        "total": total, "grade": grade_, "fact": fact, "evidence": evidence, "tailoring": tailoring,
        "voice": voice, "structure": structure, "gates": gates, "findings": findings,
        "metrics_found": [m["id"] for m in found], "tailor_note": tailor_note, "jd_missing": missing,
        "unverified_numbers": unverified, "words": wc, "pages": pages,
    }

# ---------------------------------------------------------------- corpus
def target_ids(*names):
    """Requisition and posting numbers carried by the target's folder or file name.
    A footer such as "Name | Employer 1719897" repeats them; they are not claims."""
    return {n for name in names for n in re.findall(r"\d{5,}", os.path.basename(str(name or "")))}

def load_allowed_numbers(career_root, ledger):
    allowed = set(str(x) for x in ledger.get("owner_confirmed_numbers", []))
    for rel in ledger["allowed_number_sources"]:
        p = os.path.join(career_root, rel)
        if os.path.exists(p):
            allowed |= numbers_in(any_text(p))
    return allowed

def find_jd(role_dir):
    best = None
    for dp, _, files in os.walk(role_dir):
        for f in files:
            if re.search(r"(?i)(job[-_ ]?description|posting|\bjd\b)", f) and os.path.splitext(f)[1].lower() in (".md", ".txt", ".pdf", ".docx", ".json", ".html"):
                p = os.path.join(dp, f)
                t = any_text(p)
                if len(t) > 400 and (best is None or len(t) > len(best[1])):
                    best = (p, t)
    return best

def discover(root):
    out = []
    for dp, dirs, files in os.walk(root):
        rel = os.path.relpath(dp, root).replace("\\", "/")
        if EXCLUDE_DIRS.search("/" + rel + "/"):
            continue
        for f in files:
            if not f.lower().endswith(".docx") or f.startswith("~$"):
                continue
            if NOT_RESUME.search(f) and not re.search(r"(?i)resume|r[ée]sum[ée]", f):
                continue
            if re.search(r"(?i)cover|letter|follow-?up|thank", f):
                continue
            out.append(os.path.join(dp, f))
    return sorted(out)

def catalog(args):
    ledger = json.load(open(args.ledger, encoding="utf8"))
    allowed = load_allowed_numbers(args.career_root, ledger)
    master_abs = os.path.normpath(os.path.join(args.career_root, ledger["master_reference"]))
    gold_abs = {os.path.normpath(os.path.join(args.career_root, g)) for g in ledger["gold_references"]}
    rows, jd_cache = [], {}
    for path in discover(args.root):
        rel = os.path.relpath(path, args.root)
        role_dir = os.path.join(args.root, rel.split(os.sep)[0])
        folder, title = target_from_folder(role_dir)
        if role_dir not in jd_cache:
            jd_cache[role_dir] = find_jd(role_dir)
        jd = jd_cache[role_dir]
        text = docx_text(path)
        if len(text.split()) < ledger.get("min_words", 150):
            continue
        is_master = os.path.normpath(path) == master_abs
        r = grade(text, docx_pages(path), ledger, allowed, jd[1] if jd else None, title,
                  allowed=allowed_disclosures(folder, ledger), is_master=is_master,
                  target_ids=target_ids(folder, path))
        st = os.stat(path)
        r.update({
            "folder": folder, "file": os.path.basename(path), "path": rel,
            "employer": folder.split("-")[0], "role": title,
            "modified": datetime.datetime.fromtimestamp(st.st_mtime).strftime("%Y-%m-%d"),
            "modified_ts": st.st_mtime,  # full timestamp for ordering same-day versions
            "jd_file": os.path.relpath(jd[0], args.root) if jd else "",
            "tier": "Master" if is_master else "Gold" if os.path.normpath(path) in gold_abs else "",
            "disclosures_allowed": sorted(allowed_disclosures(folder, ledger)),
        })
        rows.append(r)
    # latest version per folder
    by_folder = collections.defaultdict(list)
    for r in rows:
        by_folder[r["folder"]].append(r)
    for lst in by_folder.values():
        lst.sort(key=lambda r: r["modified_ts"], reverse=True)
        for i, r in enumerate(lst):
            r["latest_in_folder"] = (i == 0)
            r["versions_in_folder"] = len(lst)
    order = {"A": 0, "B": 1, "C": 2, "D": 3, "Blocked": 4}
    rows.sort(key=lambda r: (order[r["grade"]], -r["total"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    os.makedirs(args.out, exist_ok=True)
    json.dump({"rubric_version": RUBRIC_VERSION, "ledger_version": ledger["ledger_version"],
               "graded": len(rows), "rows": rows}, open(os.path.join(args.out, "resume-grades.json"), "w", encoding="utf8"), indent=1)
    write_xlsx(rows, ledger, os.path.join(args.out, "Resume-Quality-Catalog.xlsx"))
    print(f"Graded {len(rows)} résumés -> {args.out}")
    print(collections.Counter(r["grade"] for r in rows))

def write_xlsx(rows, ledger, path):
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    wb = Workbook()
    ws = wb.active; ws.title = "Ranked"
    cols = ["rank", "grade", "total", "tier", "employer", "role", "file", "modified", "latest_in_folder", "versions_in_folder",
            "fact", "evidence", "tailoring", "voice", "structure", "pages", "words", "tailor_note", "gate_count", "gates", "findings",
            "metrics_found", "jd_missing", "jd_file", "path"]
    ws.append([c.replace("_", " ").title() for c in cols])
    fills = {"A": "C6EFCE", "B": "DDEBF7", "C": "FFF2CC", "D": "FCE4D6", "Blocked": "F4B6B6"}
    for r in rows:
        vals = []
        for c in cols:
            v = len(r["gates"]) if c == "gate_count" else r.get(c, "")
            if isinstance(v, list): v = "; ".join(v)
            vals.append(v)
        ws.append(vals)
        ws.cell(ws.max_row, 2).fill = PatternFill("solid", fgColor=fills[r["grade"]])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="1F3864")
    widths = {"file": 48, "role": 40, "gates": 60, "findings": 60, "tailor_note": 26, "jd_missing": 40, "path": 60, "metrics_found": 30}
    for i, c in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(i)].width = widths.get(c, 11)
    ws.freeze_panes = "C2"; ws.auto_filter.ref = ws.dimensions
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=cell.column_letter in ("T", "U"))

    g = wb.create_sheet("Gate Failures")
    g.append(["Rank", "File", "Folder", "Gate"])
    for r in rows:
        for x in r["gates"]:
            g.append([r["rank"], r["file"], r["folder"], x])
    for c in g[1]: c.font = Font(bold=True)
    g.column_dimensions["B"].width = 50; g.column_dimensions["C"].width = 45; g.column_dimensions["D"].width = 90

    s = wb.create_sheet("By Employer")
    s.append(["Employer", "Résumés", "Best score", "Best grade", "Blocked", "Mean score"])
    by = collections.defaultdict(list)
    for r in rows: by[r["employer"]].append(r)
    for emp, lst in sorted(by.items(), key=lambda kv: -max(x["total"] for x in kv[1])):
        best = max(lst, key=lambda x: x["total"])
        s.append([emp, len(lst), best["total"], best["grade"], sum(1 for x in lst if x["grade"] == "Blocked"),
                  round(sum(x["total"] for x in lst) / len(lst), 1)])
    for c in s[1]: c.font = Font(bold=True)

    rb = wb.create_sheet("Rubric")
    rb.append(["Dimension", "Points", "What earns or loses points"])
    rb.append(["Hard gates", "Pass/Fail", "; ".join(f"{g['id']} {g['name']}" for g in ledger["hard_gates"]) + ". Any failure = Blocked, regardless of score."])
    rb.append(["Fact accuracy and currency", WEIGHTS["fact"], "Soft checks S01–S07 from the ledger; -1 per number not found in master sources (max -8)."])
    rb.append(["Evidence density", WEIGHTS["evidence"], "2.5 points per canonical metric present (M01–M14), capped at 20."])
    rb.append(["Tailoring", WEIGHTS["tailoring"], "Coverage of the top 40 JD keywords (60% coverage = full marks). Without a JD on file: headline-to-title match, max 12."])
    rb.append(["Voice and honesty", WEIGHTS["voice"], "-2 per run of 3+ short sentences (max -6); weak openers and filler buzzwords; -2 if no honest-scoping language."])
    rb.append(["Structure and completeness", WEIGHTS["structure"], "Phone 3, email 3, LinkedIn 2, Experience 3, Education/Credentials 2, Skills 2, length 1–3 pages 3, portfolio link 2."])
    rb.append(["Grade bands", "", "A ≥ 85 · B 75–84 · C 65–74 · D < 65 · Blocked = any hard gate"])
    rb.append(["Versions", "", f"Rubric {RUBRIC_VERSION}; ledger {ledger['ledger_version']}"])
    rb.column_dimensions["A"].width = 28; rb.column_dimensions["C"].width = 120
    for c in rb[1]: c.font = Font(bold=True)
    wb.save(path)

def single(args):
    ledger = json.load(open(args.ledger, encoding="utf8"))
    allowed = load_allowed_numbers(args.career_root, ledger)
    text = any_text(args.file)
    jd = any_text(args.jd) if args.jd else None
    pages = docx_pages(args.file) if args.file.lower().endswith(".docx") else None
    r = grade(text, pages, ledger, allowed, jd, args.role or "",
              allowed=allowed_disclosures(args.role or "", ledger, args.allow_disclosure),
              target_ids=target_ids(args.file, args.jd))
    r["threshold"] = args.threshold
    r["pass"] = (r["grade"] != "Blocked") and r["total"] >= args.threshold
    print(json.dumps(r, indent=1, ensure_ascii=False))
    sys.exit(0 if r["pass"] else 1)

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("mode", choices=["catalog", "single"])
    ap.add_argument("--career-root", required=True, help="Root folder that ledger paths are relative to")
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--root", help="catalog: Role-Specific Résumés folder")
    ap.add_argument("--out", help="catalog: output folder")
    ap.add_argument("--file", help="single: résumé to grade (.docx, .md, .txt or .pdf)")
    ap.add_argument("--jd", help="single: job description file")
    ap.add_argument("--role", help="single: target role title")
    ap.add_argument("--allow-disclosure", action="append", default=[], metavar="ID",
                    help="single: permit one restricted disclosure (ledger id) the candidate explicitly approved for this application")
    ap.add_argument("--threshold", type=float, default=85)
    a = ap.parse_args()
    catalog(a) if a.mode == "catalog" else single(a)
