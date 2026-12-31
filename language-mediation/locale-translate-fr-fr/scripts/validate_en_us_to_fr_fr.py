#!/usr/bin/env python3
"""Validate one en-US to fr-FR text-artifact manifest and optional pair.

This helper is deterministic and dependency-free. It never translates, fetches,
publishes, or edits files. It checks one declared language pair, structure, and
protected tokens; it cannot certify idiomatic French or native review.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


SOURCE_LOCALE = "en-US"
TARGET_LOCALE = "fr-FR"
URL_RE = re.compile(r"https?://[^\s)\]>\"']+", re.IGNORECASE)
URL_TRAILING_PUNCTUATION = ".,;:!?\u2026\u201c\u201d\u2019\u00bb\u00ab\u201e\u2039\u203a"
LINE_BASED_SUFFIXES = {".yaml", ".yml"}
MARKUP_SUFFIXES = {".html", ".htm"}
PLACEHOLDER_RE = re.compile(
    r"\{\{[^{}]+\}\}|\$\{[^{}]+\}|%\([A-Za-z_][A-Za-z0-9_.-]*\)[a-z]|"
    r"\{(?:[A-Za-z0-9_][A-Za-z0-9_.-]*(?:![rsa])?(?::[^{}\s]*)?)?\}|(?<!\w):[A-Za-z][A-Za-z0-9_-]*"
)
# No space flag, so "100 % sure" is prose. A unit may follow directly, as in "%ds".
PRINTF_RE = re.compile(
    r"(?<!%)%(?:(\d+)\$)?([-+0#]*(?:[1-9]\d*)?(?:\.\d+)?(?:hh?|ll?|[zjL])?[sdiufFeEgGxXoc@])(?=(?:s|ms|min|h|m|x|px|th|k|kB|KB|MB|GB)?(?!\w))"
)
AFTER_NUMBER_RE = re.compile(r"\d[ \u00a0\u202f]?$")
ICU_FORMAT_RE = re.compile(r"\{\s*([\w.-]+)\s*,\s*(number|date|time|spellout|ordinal|duration)\s*(?:,([^{}]*))?\}")
ICU_CHOICE_RE = re.compile(r"\{\s*([\w.-]+)\s*,\s*(plural|selectordinal|select)\s*,(?:\s*offset:\s*(\d+))?")
ICU_SELECTOR_RE = re.compile(r"\s*(=\d+|[^\s{}=,]+)\s*(?=\{)")
MAX_ICU_DEPTH = 20
ICU_DATE_STYLES = {"short", "medium", "long", "full"}
# CLDR plural categories that may differ from en-US. French adds many (1 000 000 de), and uses one and other for ordinals.
OPTIONAL_CATEGORIES = {"plural": {"many"}, "selectordinal": {"two", "few"}}
HTML_TAG_RE = re.compile(r"<(/?)([A-Za-z][A-Za-z0-9:-]*)\b[^<>]*>")
FENCE_OPEN_RE = re.compile(r"[ \t>]*(?:(?:[-*+]|\d{1,9}[.)])[ \t]+)*(\x60{3,}(?=[^\x60]*$)|~{3,})")
FENCE_CLOSE_RE = re.compile(r"[ \t>]*(\x60{3,}|~{3,})[ \t]*$")
HEADING_RE = re.compile(r"^\s{0,3}(#{1,6})\s+.+$", re.MULTILINE)
BLOCK_TAGS = set(
    "address article aside blockquote body caption col colgroup dd details dialog div dl dt fieldset figcaption figure "
    "footer form h1 h2 h3 h4 h5 h6 head header hr html legend li link main menu meta nav ol optgroup option p pre "
    "script section style summary table tbody td template tfoot th thead title tr ul".split()
)
VOID_BLOCK_TAGS = {"col", "hr", "link", "meta"}
FRONT_MATTER_RE = re.compile(r"\A---[ \t]*\n.*?^---[ \t]*$", re.DOTALL | re.MULTILINE)
FRONT_MATTER_KEY_RE = re.compile(r"\s*[\w.-]+:(?:\s|$)")
QUOTE_RE = re.compile(r"(?:\s{0,3}>\s?)+")
LIST_ITEM_RE = re.compile(r"(\s*)(?:[-*+]|(\d{1,9})[.)])(?:\s+(?=\S)|\s*$)")
RULE_RE = re.compile(r"\s{0,3}(?:=+|-{2,}|(?:[-*_][ \t]*){3,})$")
STANDALONE_LINE_RE = re.compile(r"\s{0,3}#{1,6}(?:\s|$)|\s*(?:\x60{3,}|~{3,})")
REFERENCE_RE = re.compile(r"\s{0,3}\[[^\]]+\]:\s")
TABLE_DELIMITER_RE = re.compile(r"\|?\s*:?-+:?\s*(?:\|\s*:?-+:?\s*)*\|?$")
CELL_RE = re.compile(r"(?<!\\)\|")
LINK_TARGET_RE = re.compile(
    r"\]\(\s*<?([^)\s>]+)|\b(?:href|src)\s*=\s*[\"'{]*([^\"'\s>}]+)|^\s{0,3}\[[^\]\n]+\]:\s*<?([^\s>]+)|"
    r"(https?://[^\s)\]>\"']+)",
    re.IGNORECASE | re.MULTILINE,
)
TARGET_STATUSES = {"draft", "ready-for-native-review", "approved"}
ENTRY_HANDLING = {"translate", "adapt", "preserve"}
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


def add_error(errors: List[str], message: str) -> None:
    errors.append(message)


def review_records(target: Any) -> List[Tuple[str, Any]]:
    """Label each approval: one review_record, a review_records list, or both."""
    if not isinstance(target, dict):
        return []
    many = target.get("review_records")
    records = [(f"target.review_records[{index}]", item) for index, item in enumerate(many)] if isinstance(many, list) else []
    if target.get("review_record") is not None or not records:
        records.insert(0, ("target.review_record", target.get("review_record")))
    return records


def validate_review_record(record: Any, errors: List[str], label: str = "target.review_record") -> None:
    if not isinstance(record, dict):
        add_error(errors, f"{label} is required for approved output")
        return
    if record.get("target_locale") != TARGET_LOCALE:
        add_error(errors, f"{label}.target_locale must be {TARGET_LOCALE}")
    if record.get("decision") != "approved":
        add_error(errors, f"{label}.decision must be approved")
    require_nonempty_string(record.get("reviewer_role"), f"{label}.reviewer_role", errors)
    require_nonempty_string(record.get("record_ref"), f"{label}.record_ref", errors)
    if not isinstance(record.get("reviewed_at"), str):
        add_error(errors, f"{label}.reviewed_at must be an ISO date")
    else:
        try:
            date.fromisoformat(record["reviewed_at"])
        except ValueError:
            add_error(errors, f"{label}.reviewed_at must be an ISO date")
    for key in ("source_sha256", "target_sha256"):
        if not isinstance(record.get(key), str) or not SHA256_RE.fullmatch(record[key]):
            add_error(errors, f"{label}.{key} must be a lowercase SHA-256")
    if not isinstance(record.get("unresolved_terms"), list) or not all(isinstance(item, str) for item in record["unresolved_terms"]):
        add_error(errors, f"{label}.unresolved_terms must be a list of strings")


def load_json(path: Path, errors: List[str], label: str = "project manifest") -> Any:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(value, dict):
            add_error(errors, f"{label} must contain a JSON object: {path}")
            return None
        return value
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        add_error(errors, f"cannot read {label} as UTF-8 JSON: {path}: {exc}")
    return None


def require_nonempty_string(value: Any, label: str, errors: List[str]) -> None:
    if not isinstance(value, str) or not value.strip():
        add_error(errors, f"{label} must be a non-empty string")


def resolve_control_path(base_dir: Path, raw_path: Any, label: str, errors: List[str]) -> Optional[Path]:
    if not isinstance(raw_path, str) or not raw_path.strip():
        add_error(errors, f"{label} must be a non-empty relative path")
        return None
    candidate = Path(raw_path)
    if candidate.is_absolute() or ".." in candidate.parts:
        add_error(errors, f"{label} must be a relative path without '..': {raw_path}")
        return None
    try:
        resolved = (base_dir / candidate).resolve()
        resolved.relative_to(base_dir.resolve())
    except (OSError, RuntimeError, ValueError):
        add_error(errors, f"{label} must resolve within the project directory: {raw_path}")
        return None
    return resolved


def validate_voice_profile(profile: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(profile, dict):
        return ["source.voice_profile must contain a JSON object"]
    if profile.get("schema_version") != "1.0":
        add_error(errors, "source.voice_profile schema_version must be '1.0'")
    if profile.get("source_locale") != SOURCE_LOCALE:
        add_error(errors, f"source.voice_profile source_locale must be {SOURCE_LOCALE}")
    require_nonempty_string(profile.get("profile_id"), "source.voice_profile profile_id", errors)
    traits = profile.get("traits")
    if not isinstance(traits, dict) or not traits:
        add_error(errors, "source.voice_profile traits must be a non-empty object")
    samples = profile.get("samples")
    if not isinstance(samples, list) or not samples:
        add_error(errors, "source.voice_profile samples must be a non-empty array")
    return errors


def validate_dictionary(dictionary: Any) -> List[str]:
    errors: List[str] = []
    if not isinstance(dictionary, dict):
        return ["target.dictionary must contain a JSON object"]
    if dictionary.get("schema_version") != "1.0":
        add_error(errors, "target.dictionary schema_version must be '1.0'")
    pair = dictionary.get("language_pair")
    if not isinstance(pair, dict) or pair.get("source_locale") != SOURCE_LOCALE or pair.get("target_locale") != TARGET_LOCALE or pair.get("direction") != "one-way":
        add_error(errors, "target.dictionary must declare exactly the en-US to fr-FR one-way pair")
    entries = dictionary.get("entries")
    if not isinstance(entries, list) or not entries:
        add_error(errors, "target.dictionary entries must be a non-empty array")
        return errors
    seen = set()
    for index, entry in enumerate(entries):
        label = f"target.dictionary entries[{index}]"
        if not isinstance(entry, dict):
            add_error(errors, f"{label} must be an object")
            continue
        for field in ("source", "target", "context"):
            require_nonempty_string(entry.get(field), f"{label}.{field}", errors)
        if entry.get("handling") not in ENTRY_HANDLING:
            add_error(errors, f"{label}.handling must be one of {sorted(ENTRY_HANDLING)}")
        key = (entry.get("source"), entry.get("context"))
        if all(isinstance(value, str) and value.strip() for value in key):
            if key in seen:
                add_error(errors, f"duplicate target.dictionary entry for source and context: {key[0]!r}, {key[1]!r}")
            seen.add(key)
    return errors


def load_supporting_controls(project: Dict[str, Any], base_dir: Path) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]], List[str]]:
    errors: List[str] = []
    source = project.get("source") if isinstance(project, dict) else None
    target = project.get("target") if isinstance(project, dict) else None
    voice_path = resolve_control_path(base_dir, source.get("voice_profile") if isinstance(source, dict) else None, "source.voice_profile", errors)
    dictionary_path = resolve_control_path(base_dir, target.get("dictionary") if isinstance(target, dict) else None, "target.dictionary", errors)
    voice_profile = None
    dictionary = None
    if voice_path:
        if not voice_path.is_file():
            add_error(errors, f"missing source.voice_profile: {voice_path}")
        else:
            voice_profile = load_json(voice_path, errors, "source.voice_profile")
    if dictionary_path:
        if not dictionary_path.is_file():
            add_error(errors, f"missing target.dictionary: {dictionary_path}")
        else:
            dictionary = load_json(dictionary_path, errors, "target.dictionary")
    if voice_profile is not None:
        errors.extend(validate_voice_profile(voice_profile))
    if dictionary is not None:
        errors.extend(validate_dictionary(dictionary))
    return voice_profile if isinstance(voice_profile, dict) else None, dictionary if isinstance(dictionary, dict) else None, errors


def validate_manifest(project: Any, path: Path) -> List[str]:
    errors: List[str] = []
    if not isinstance(project, dict):
        return [f"project manifest must be an object: {path}"]
    if project.get("schema_version") != "2.0":
        add_error(errors, "project schema_version must be '2.0'")
    require_nonempty_string(project.get("project_id"), "project_id", errors)
    pair = project.get("language_pair")
    if not isinstance(pair, dict):
        add_error(errors, "language_pair must be an object")
    else:
        if pair.get("source_locale") != SOURCE_LOCALE:
            add_error(errors, f"language_pair.source_locale must be {SOURCE_LOCALE}")
        if pair.get("target_locale") != TARGET_LOCALE:
            add_error(errors, f"language_pair.target_locale must be {TARGET_LOCALE}")
        if pair.get("direction") != "one-way":
            add_error(errors, "language_pair.direction must be 'one-way'")
    source = project.get("source")
    if not isinstance(source, dict):
        add_error(errors, "source must be an object")
    else:
        if source.get("locale") != SOURCE_LOCALE:
            add_error(errors, f"source.locale must be {SOURCE_LOCALE}")
        if source.get("register_state") != "plainspoken":
            add_error(errors, "source.register_state must be 'plainspoken'; specialist sources require a completed register-mediation stage")
        for key in ("root", "voice_profile"):
            require_nonempty_string(source.get(key), f"source.{key}", errors)
        mediation_record = source.get("register_mediation_record")
        if mediation_record is not None:
            if not isinstance(mediation_record, dict):
                add_error(errors, "source.register_mediation_record must be null or an object")
            else:
                if mediation_record.get("output_locale") != SOURCE_LOCALE:
                    add_error(errors, f"source.register_mediation_record.output_locale must be {SOURCE_LOCALE}")
                if mediation_record.get("output_register") != "plainspoken":
                    add_error(errors, "source.register_mediation_record.output_register must be 'plainspoken'")
                if mediation_record.get("status") != "completed":
                    add_error(errors, "source.register_mediation_record.status must be 'completed'")
                require_nonempty_string(mediation_record.get("record"), "source.register_mediation_record.record", errors)
    target = project.get("target")
    if not isinstance(target, dict):
        add_error(errors, "target must be one object for the fr-FR output")
    else:
        if target.get("locale") != TARGET_LOCALE:
            add_error(errors, f"target.locale must be {TARGET_LOCALE}")
        for key in ("root", "dictionary"):
            require_nonempty_string(target.get(key), f"target.{key}", errors)
        if target.get("status") not in TARGET_STATUSES:
            add_error(errors, "target.status must be draft, ready-for-native-review, or approved")
        if not isinstance(target.get("needs_native_review"), bool):
            add_error(errors, "target.needs_native_review must be boolean")
        if target.get("status") == "approved":
            if "review_records" in target and (not isinstance(target["review_records"], list) or not target["review_records"]):
                add_error(errors, "target.review_records must be a non-empty array")
            for label, record in review_records(target):
                validate_review_record(record, errors, label)
    if "targets" in project:
        add_error(errors, "targets is not allowed; this package permits exactly one fr-FR output")
    rules = project.get("rules")
    if not isinstance(rules, dict):
        add_error(errors, "rules must be an object")
    else:
        if rules.get("slug_policy") not in {"stable", "localized", "explicit-mapping"}:
            add_error(errors, "rules.slug_policy must be stable, localized, or explicit-mapping")
        if not isinstance(rules.get("preserve_urls"), bool):
            add_error(errors, "rules.preserve_urls must be boolean")
        if rules.get("default_status") not in {"machine-drafted", "ready-for-native-review"}:
            add_error(errors, "rules.default_status must be machine-drafted or ready-for-native-review")
        extensions = rules.get("allowed_extensions")
        if not isinstance(extensions, list) or not extensions or not all(isinstance(item, str) and item.startswith(".") for item in extensions):
            add_error(errors, "rules.allowed_extensions must be a non-empty array of extensions")
    return errors


def cover(match: Any) -> str:
    return "x" * len(match.group(0))


def mask(text: str, ranges: List[Tuple[int, int]], fill: str = "x") -> str:
    """Blank out ordered ranges without changing any offset."""
    parts = []
    position = 0
    for start, end in ranges:
        parts.append(text[position:start] + fill * (end - start))
        position = end
    return "".join(parts) + text[position:]


def fences(text: str) -> Tuple[List[Tuple[int, int, str]], bool]:
    """Return (start, end, code) for each closed backtick or tilde fence, and whether one is never closed."""
    lines = text.split("\n")
    starts = [0]
    for line in lines:
        starts.append(starts[-1] + len(line) + 1)
    found = []
    unclosed: Dict[str, int] = {}
    index = 0
    while index < len(lines):
        opening = FENCE_OPEN_RE.match(lines[index])
        marker = opening.group(1) if opening else ""
        # Where one fence found no closing line, a later one of the same length cannot either.
        if marker and len(marker) < unclosed.get(marker[0], len(marker) + 1):
            for last in range(index + 1, len(lines)):
                closing = FENCE_CLOSE_RE.match(lines[last])
                if closing and closing.group(1).startswith(marker):
                    found.append((starts[index], min(starts[last + 1], len(text)), "\n".join(lines[index + 1:last])))
                    index = last
                    break
            else:
                unclosed[marker[0]] = len(marker)
        index += 1
    return found, bool(unclosed)


def code_spans(text: str) -> List[Tuple[int, int, str]]:
    """Return (start, end, code) for inline code. A span may wrap, so a line break in it counts as one space. Other spaces stay."""
    runs = [match.span() for match in re.finditer(r"\x60+", text)]
    closing: List[Optional[int]] = [None] * len(runs)
    latest: Dict[int, int] = {}
    for index in range(len(runs) - 1, -1, -1):
        size = runs[index][1] - runs[index][0]
        closing[index] = latest.get(size)
        latest[size] = index
    spans = []
    index = 0
    while index < len(runs):
        start, end = runs[index]
        last = closing[index]
        escaped = text[max(start - 1, 0):start] == "\\" and text[max(start - 2, 0):start] != "\\\\"
        if last is None or escaped:
            index += 1
            continue
        spans.append((start, runs[last][1], re.sub(r"\s*\n\s*", " ", text[end:runs[last][0]]).strip()))
        index = last + 1
    return spans


def icu_choices(text: str, nested: bool = False) -> List[Dict[str, Any]]:
    """Find outermost ICU plural, selectordinal, and select messages with their branches."""
    partner: Dict[int, int] = {}
    stack: List[Tuple[int, Any]] = []
    depth = 1 if nested else 0
    position = 0
    for brace in re.finditer(r"''|'(?=[{}])|[{}]", text):
        # Two apostrophes are one apostrophe in the text, and quote nothing.
        if brace.start() < position or brace.group(0) == "''":
            continue
        if brace.group(0) == "'":
            # Inside a message, '{...}' is literal text.
            end = text.find("'", brace.end()) if depth else -1
            position = max(position, end + 1)
        elif brace.group(0) == "{":
            opening = ICU_CHOICE_RE.match(text, brace.start())
            stack.append((brace.start(), opening))
            depth += 1 if opening else 0
        elif stack:
            start, opening = stack.pop()
            partner[start] = brace.start()
            depth -= 1 if opening else 0
    choices: List[Dict[str, Any]] = []
    for opening in ICU_CHOICE_RE.finditer(text):
        close = partner.get(opening.start())
        if close is None or (choices and opening.start() < choices[-1]["end"]):
            continue
        branches = []
        position = opening.end()
        selector = ICU_SELECTOR_RE.match(text, position)
        while selector and partner.get(selector.end(), close) < close:
            position = partner[selector.end()] + 1
            branches.append((selector.group(1), selector.end() + 1, position - 1))
            selector = ICU_SELECTOR_RE.match(text, position)
        if branches and not text[position:close].strip():
            choices.append({
                "start": opening.start(), "end": close + 1, "argument": opening.group(1),
                "type": opening.group(2), "offset": opening.group(3), "branches": branches,
            })
    return choices


def icu_ranges(text: str) -> List[Tuple[int, int]]:
    return [(choice["start"], choice["end"]) for choice in icu_choices(text)]


def number_printf(found: List[Tuple[Optional[str], str]], numbered: bool = True) -> List[str]:
    """Number printf arguments by position: unnumbered arguments are read in order, so a swap is drift."""
    result = []
    position = 0
    for index, conversion in found:
        if index is None:
            position += 1
        result.append(f"%{index or position}${conversion}" if numbered else f"%{conversion}")
    return result


def icu_signature(text: str, choice: Dict[str, Any], urls: bool, depth: int, counted: Optional[Tuple[str, bool]]) -> str:
    """Reduce a message to what must survive: argument, type, selectors, and each branch's tokens."""
    plural = choice["type"] != "select"
    optional = OPTIONAL_CATEGORIES.get(choice["type"], set())
    branches = {}
    for selector, start, end in choice["branches"]:
        inherited = counted
        if plural:
            # "one item" may become "# item" or back, and "0 items" "no items"; elsewhere the number must stay.
            keep = selector in optional or not (selector in {"one", "=0", "=1"})
            inherited = (choice["argument"], keep)
        found = tokens(text[start:end], urls, depth + 1, inherited)
        branches[selector] = sorted(
            found["placeholders"] + number_printf(found["printf"]) + found["urls"]
            + ["\x60" + code + "\x60" for code in found["inline_code"]] + [f"<{tag}>" for tag in found["inline_html"] + found["html_structure"]]
        )
    if plural and "other" in branches:
        def essential(content: List[str]) -> List[str]:
            return [item for item in content if item != "#"] if choice["type"] == "selectordinal" else content

        other = essential(branches["other"])
        branches = {key: value for key, value in branches.items() if key not in optional or essential(value) != other}
    offset = f" offset:{choice['offset']}" if choice["offset"] else ""
    body = " ".join(f"{key} [{', '.join(value)}]" for key, value in sorted(branches.items()))
    return f"{{{choice['argument']}, {choice['type']},{offset} {body}}}"


def icu_format(match: Any) -> str:
    style = " ".join((match.group(3) or "").split())
    if match.group(2) in {"date", "time"} and style and style not in ICU_DATE_STYLES and not style.startswith("::"):
        style = "pattern"  # A written-out pattern such as MM/dd/yyyy follows the locale.
    return f"{{{match.group(1)}, {match.group(2)}{', ' + style if style else ''}}}"


def tokens(text: str, urls: bool = True, depth: int = 0, counted: Optional[Tuple[str, bool]] = None) -> Dict[str, List[Any]]:
    """Collect the protected tokens of one block, given the plural argument that a number sign stands for."""
    result: Dict[str, List[Any]] = {key: [] for key in (
        "urls", "links", "placeholders", "printf", "unclear_printf", "inline_code", "inline_html", "fenced_code", "html_structure", "headings",
    )}
    fenced = fences(text)[0]
    if fenced and fenced[0][:2] == (0, len(text)):
        result["fenced_code"] = [fenced[0][2]]
        return result
    spans = code_spans(text)
    covered = mask(text, [(start, end) for start, end, _ in spans])
    choices = icu_choices(covered, depth > 0) if depth < MAX_ICU_DEPTH else []
    ranges = [(choice["start"], choice["end"]) for choice in choices]
    # A message is one token, so an added plural branch does not add tokens.
    plain = mask(text, ranges, " ")
    prose = mask(covered, ranges, " ")
    result["inline_code"] = [code for start, _, code in spans if prose[start] == "x"]
    if urls:
        result["urls"] = [url.rstrip(URL_TRAILING_PUNCTUATION) for url in URL_RE.findall(plain)]
    result["links"] = link_targets(prose)
    result["placeholders"] = [" ".join(item.split()) for item in PLACEHOLDER_RE.findall(plain)]
    result["placeholders"] += [icu_format(match) for match in ICU_FORMAT_RE.finditer(plain)]
    if counted:
        argument, keep = counted
        count = result["placeholders"].count(f"{{{argument}}}") + len(re.findall(r"(?<![&\w/])#", prose))
        result["placeholders"] = [item for item in result["placeholders"] if item != f"{{{argument}}}"] + ["#"] * (count if keep else 0)
    result["placeholders"] += [icu_signature(text, choice, urls, depth, counted) for choice in choices]
    without_links = LINK_TARGET_RE.sub(cover, plain)
    for match in PRINTF_RE.finditer(without_links):
        after_number = AFTER_NUMBER_RE.search(without_links[max(match.start() - 2, 0):match.start()])
        result["unclear_printf" if after_number else "printf"].append(match.group(0) if after_number else match.groups())
    for match in HTML_TAG_RE.finditer(prose):
        result["html_structure" if is_block_tag(match) else "inline_html"].append(f"{match.group(1)}{match.group(2).lower()}")
    result["headings"] = [match.group(1).count("#") for match in HEADING_RE.finditer(prose)]
    return result


def is_block_tag(match: Any) -> bool:
    # <Link> in MDX is an inline component, not the HTML <link> element.
    return match.group(2).lower() in BLOCK_TAGS and match.group(2) != "Link"


def text_blocks(text: str, suffix: str) -> List[str]:
    """Split text into the blocks a token must not leave.

    A block is a paragraph, heading, list item, table cell, front matter value,
    HTML block element, or code fence. Wrapped lines stay in their block. YAML has
    no dependency-free parser, so there each line outside an ICU message is a block.
    """
    text = text.replace("\r\n", "\n")
    blocks: List[str] = []
    position = 0
    for start, end, _ in fences(text)[0]:
        blocks += prose_blocks(text[position:start], suffix, position == 0) + [text[start:end]]
        position = end
    return blocks + prose_blocks(text[position:], suffix, position == 0)


def prose_blocks(source: str, suffix: str, first: bool) -> List[str]:
    """Split text between code fences. Block markers count before inline code, as in Markdown."""
    # Same length as the text, so that markers inside code, placeholders, and tags are not seen as block starts.
    hidden = "\n".join(mask(line, [(start, end) for start, end, _ in code_spans(line)]) for line in source.split("\n"))
    hidden = PLACEHOLDER_RE.sub(cover, mask(hidden, icu_ranges(hidden)))
    if suffix in LINE_BASED_SUFFIXES:
        blocks = []
        start = 0
        for raw in hidden.split("\n"):
            blocks.append(source[start:start + len(raw)])
            start += len(raw) + 1
        return [block for block in blocks if block.strip()]
    hidden = HTML_TAG_RE.sub(lambda match: match.group(0) if re.search(r"\n\s*\n", match.group(0)) else cover(match), hidden)
    markup = suffix in MARKUP_SUFFIXES

    # Drop quote markers, so that a wrapped quote reads like any other paragraph.
    lines = []
    parts = []
    start = length = 0
    for raw in hidden.split("\n"):
        quote = None if markup else QUOTE_RE.match(raw)
        prefix = quote.group(0) if quote else ""
        part = source[start + len(prefix):start + len(raw) + 1]
        lines.append((length, length + len(part), prefix.count(">"), raw[len(prefix):]))
        parts.append(part)
        start += len(raw) + 1
        length += len(part)
    text = "".join(parts)
    front_matter = FRONT_MATTER_RE.match("\n".join(line for _, _, _, line in lines)) if first else None
    front_matter_end = front_matter.end() if front_matter else 0
    cuts = {0, len(text)}

    table_lines = set()
    for index, (_, _, _, line) in enumerate(lines):
        row = line.strip()
        if len(row) > 1 and row[0] == row[-1] == "|":
            table_lines.add(index)
        if "|" in row and (
            index - 1 in table_lines or index and "|" in lines[index - 1][3] and TABLE_DELIMITER_RE.match(row)
        ):
            table_lines.update((index - 1, index))

    in_paragraph = False
    item_indent = 0
    depth = 0
    for index, (start, end, quotes, line) in enumerate(lines):
        if not line.strip():
            cuts.add(end)
            in_paragraph, item_indent, depth = False, 0, quotes
            continue
        if markup:
            continue
        if quotes > depth:
            cuts.add(start)
            in_paragraph = False
        depth = max(depth, quotes)
        if index in table_lines:
            first_cell, last_cell = len(line) - len(line.lstrip()), len(line.rstrip()) - 1
            cells = [match.start() for match in CELL_RE.finditer(line)]
            cuts.update(start + cell for cell in cells if first_cell < cell < last_cell)
            cuts.update((start, end))
            in_paragraph = False
            continue
        rule = RULE_RE.match(line.rstrip())
        if rule or STANDALONE_LINE_RE.match(line):
            if not rule:
                cuts.add(start)
            cuts.add(end)
            in_paragraph = False
            continue
        item = LIST_ITEM_RE.match(line)
        # As in Markdown, a wrapped line that starts with "2024. ", or holds only "-", does not open a list.
        if item and in_paragraph and len(item.group(1)) >= item_indent and (
            item.end() == len(line) or item.group(2) and int(item.group(2)) != 1
        ):
            item = None
        if item:
            item_indent = item.end()
        if item or REFERENCE_RE.match(line) or (start < front_matter_end and FRONT_MATTER_KEY_RE.match(line)):
            cuts.add(start)
        in_paragraph = True

    bounds = sorted(cuts)
    blocks = [part for a, b in zip(bounds, bounds[1:]) for part in split_at_block_tags(text[a:b])]
    return [block for block in blocks if block.strip()]


def split_at_block_tags(text: str) -> List[str]:
    covered = mask(text, [(start, end) for start, end, _ in code_spans(text)])
    covered = mask(covered, icu_ranges(covered))
    cuts = {0, len(text)}
    for match in HTML_TAG_RE.finditer(covered):
        if is_block_tag(match):
            if not match.group(1):
                cuts.add(match.start())
            if match.group(1) or match.group(2).lower() in VOID_BLOCK_TAGS:
                cuts.add(match.end())
    bounds = sorted(cuts)
    return [text[a:b] for a, b in zip(bounds, bounds[1:])]


class JsonObject(list):
    """Key and value pairs in file order, so that a repeated key is not lost."""


def json_blocks(value: Any, path: str = "$", key: str = "") -> Dict[str, List[str]]:
    """Map each JSON key path to its blocks: the key itself, then its string value."""
    if isinstance(value, JsonObject):
        seen: Dict[str, int] = {}
        found: Dict[str, List[str]] = {}
        for name, item in value:
            seen[name] = seen.get(name, 0) + 1
            repeat = f"#{seen[name]}" if seen[name] > 1 else ""
            found.update(json_blocks(item, f"{path}[{json.dumps(name, ensure_ascii=False)}]{repeat}", name))
        return found
    if isinstance(value, list):
        found = {}
        for index, item in enumerate(value):
            found.update(json_blocks(item, f"{path}[{index}]", key))
        return found
    return {path: [key] + (text_blocks(value, ".md") if isinstance(value, str) else [])}


def paired_blocks(source: str, target: str, suffix: str, errors: List[str], warnings: List[str]) -> List[Tuple[str, List[str], List[str]]]:
    """Return (label, source blocks, target blocks) groups: one per JSON key, otherwise one per file."""
    if suffix != ".json":
        return [("", text_blocks(source, suffix), text_blocks(target, suffix))]
    parsed = []
    for label, text in (("source", source), ("target", target)):
        try:
            parsed.append(json_blocks(json.loads(text.lstrip("\ufeff"), object_pairs_hook=JsonObject)))
        except (ValueError, RecursionError) as exc:
            if label == "target":
                add_error(errors, f"target is not valid JSON: {exc}")
            else:
                warnings.append(f"source is not valid JSON, so tokens were compared by line and not by key: {exc}")
            return [("", text_blocks(source, ".yaml"), text_blocks(target, ".yaml"))]
    source_keys, target_keys = parsed
    changed = [key for key in source_keys if key not in target_keys] + [key for key in target_keys if key not in source_keys]
    if changed:
        warnings.append(f"JSON keys differ between source and target: {', '.join(changed)}")
    return [(key, source_keys.get(key, []), target_keys.get(key, [])) for key in {**source_keys, **target_keys}]


def block_drift(source: List[List[str]], target: List[List[str]]) -> Optional[str]:
    """Classify token movement between blocks; order inside one block is free.

    Returns "changed" (tokens added or lost), "moved" (a token left its block),
    "uncertain" (blocks were split or merged, so the move may be natural), or None.
    """
    source_flat = [token for block in source for token in block]
    target_flat = [token for block in target for token in block]
    if sorted(source_flat) != sorted(target_flat):
        return "changed"
    if len(source) == len(target):
        return "moved" if any(sorted(a) != sorted(b) for a, b in zip(source, target)) else None
    if source_flat == target_flat:
        source_sizes, target_sizes = ([len(block) for block in blocks if block] for blocks in (source, target))
        return None if source_sizes == target_sizes else "uncertain"
    # Walk the smallest runs of blocks that hold the same tokens. A run of one block
    # against several is a split or merge; several against several is a real move.
    left, right = ([block for block in blocks if block] for blocks in (source, target))
    result = None
    i = j = 0
    while i < len(left):
        a, b, a_start, b_start = list(left[i]), list(right[j]), i, j
        i, j = i + 1, j + 1
        while sorted(a) != sorted(b):
            if len(a) <= len(b) and i < len(left):
                a += left[i]
                i += 1
            else:
                b += right[j]
                j += 1
        if a != b and i - a_start > 1 and j - b_start > 1:
            return "moved"
        if i - a_start > 1 or j - b_start > 1:
            result = "uncertain"
    return result


def link_targets(text: str) -> List[str]:
    """List link targets in reading order, including relative ones."""
    return [next(filter(None, match.groups())).rstrip(URL_TRAILING_PUNCTUATION) for match in LINK_TARGET_RE.finditer(text)]


def links_reordered(source: List[List[str]], target: List[List[str]]) -> bool:
    pairs = list(zip(source, target)) if len(source) == len(target) else []
    pairs.append(([link for block in source for link in block], [link for block in target for link in block]))
    return any(a != b and sorted(a) == sorted(b) for a, b in pairs)


def compare_review_hashes(target_config: Any, source_path: Path, target_path: Path) -> List[str]:
    """An approval covers exact bytes, so one record must match both files of the pair."""
    if not source_path.is_file() or not target_path.is_file():
        return []
    actual = {
        "source_sha256": hashlib.sha256(source_path.read_bytes()).hexdigest(),
        "target_sha256": hashlib.sha256(target_path.read_bytes()).hexdigest(),
    }
    paths = {"source_sha256": source_path, "target_sha256": target_path}
    records = [(label, record) for label, record in review_records(target_config) if isinstance(record, dict)]
    mismatches = [(label, [key for key in actual if record.get(key) != actual[key]]) for label, record in records]
    if not records or any(not keys for _, keys in mismatches):
        return []
    # With several records, only one that matches half of the pair is certainly about these files.
    related = mismatches if len(records) == 1 else [item for item in mismatches if len(item[1]) == 1]
    if not related:
        return [f"no target.review_records entry matches {source_path} and {target_path}; this version is not reviewed"]
    return [f"{label}.{key} does not match {paths[key]}; the approval does not cover this version" for label, keys in related for key in keys]


def compare_pair(source_path: Path, target_path: Path, preserve_urls: bool) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    if not source_path.is_file():
        add_error(errors, f"missing en-US source file: {source_path}")
        return errors, warnings
    if not target_path.is_file():
        add_error(errors, f"missing fr-FR target file: {target_path}")
        return errors, warnings
    if source_path.resolve() == target_path.resolve():
        add_error(errors, "source and target must be different files")
        return errors, warnings
    try:
        source = source_path.read_text(encoding="utf-8")
        target = target_path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        add_error(errors, f"source and target must be UTF-8 text: {exc}")
        return errors, warnings
    suffix = target_path.suffix.lower()
    groups = paired_blocks(source, target, suffix, errors, warnings)
    compared = [
        (label, [tokens(block, preserve_urls) for block in source_blocks], [tokens(block, preserve_urls) for block in target_blocks])
        for label, source_blocks, target_blocks in groups
    ]

    def everything(key: str) -> Tuple[List[Any], List[Any]]:
        return (
            [token for _, side, _ in compared for block in side for token in block[key]],
            [token for _, _, side in compared for block in side for token in block[key]],
        )

    for _, source_side, target_side in compared:
        # Numbers are per block, so they only compare when the blocks line up.
        numbered = len(source_side) == len(target_side)
        for block in source_side + target_side:
            block["placeholders"] = block["placeholders"] + number_printf(block["printf"], numbered)
    url_error = False
    for key in ("placeholders", "inline_code", "inline_html", "urls"):
        if key == "urls" and not preserve_urls:
            continue
        name = "URL" if key == "urls" else key
        source_tokens, target_tokens = everything(key)
        found: Dict[str, List[str]] = {}
        for label, source_side, target_side in compared:
            drift = block_drift([block[key] for block in source_side], [block[key] for block in target_side])
            if drift:
                found.setdefault(drift, []).append(label)
        places = [label for drift in ("changed", "moved") for label in found.get(drift, []) if label]
        where = f" at {', '.join(places)}" if places else ""
        if "changed" in found or "moved" in found:
            url_error = url_error or key == "urls"
            reason = "" if "changed" in found else " (a token moved to another block, such as a list item, table cell, or paragraph)"
            add_error(errors, f"{name} drift{where}: source={source_tokens!r} target={target_tokens!r}{reason}")
        elif "uncertain" in found:
            warnings.append(
                f"{name} may have moved between paragraphs, because source and target split their text differently; "
                f"compare them by hand: source={source_tokens!r} target={target_tokens!r}"
            )
    unclear = everything("unclear_printf")
    if sorted(unclear[0]) != sorted(unclear[1]):
        warnings.append(f"possible placeholders after a number differ: source={unclear[0]!r} target={unclear[1]!r}")
    if not url_error:
        links = everything("links")
        detail = f"source={links[0]!r} target={links[1]!r}"
        if len(links[0]) != len(links[1]):
            message = f"link target drift, a link was added or dropped: {detail}"
            if preserve_urls:
                add_error(errors, message)
            else:
                warnings.append(message)
        elif sorted(links[0]) != sorted(links[1]) and preserve_urls:
            warnings.append(f"link targets changed; confirm that the project maps each one to its fr-FR route: {detail}")
        if links_reordered([links[0]], [links[1]]) or any(
            links_reordered([block["links"] for block in a], [block["links"] for block in b]) for _, a, b in compared
        ):
            warnings.append(f"link targets changed order; confirm that each label still opens its own target: {detail}")
    counts = [(len(a), len(b)) for _, a, b in groups if len(a) != len(b)]
    if suffix != ".json" and counts:
        warnings.append(f"source has {counts[0][0]} text blocks and target has {counts[0][1]}; confirm that no paragraph, list item, or table cell was added, dropped, split, or merged")
    for key in ("fenced_code", "html_structure", "headings"):
        if any([token for block in a for token in block[key]] != [token for block in b for token in block[key]] for _, a, b in compared):
            source_tokens, target_tokens = everything(key)
            add_error(errors, f"{key} drift: source={source_tokens!r} target={target_tokens!r}")
    if suffix != ".json" and fences(source)[1]:
        warnings.append("source has a code fence that is never closed; its content was compared as text, not as code")
    if source == target:
        warnings.append("target is byte-identical to source; confirm that France French translation was performed")
    if not target.strip():
        add_error(errors, "fr-FR target file is empty")
    return errors, warnings


def report(errors: List[str], warnings: List[str], output_format: str, project: Path, pair: Optional[Tuple[Path, Path]]) -> int:
    result = {
        "passed": not errors,
        "language_pair": {"source_locale": SOURCE_LOCALE, "target_locale": TARGET_LOCALE, "direction": "one-way"},
        "project": str(project),
        "pair": {"source": str(pair[0]), "target": str(pair[1])} if pair else None,
        "errors": errors,
        "warnings": warnings,
        "scope": "manifest, completed plainspoken-register gate, structure, and protected-token checks only; no French-quality or native-review certification",
    }
    if output_format == "json":
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print("PASS" if result["passed"] else "FAIL")
        print("Language pair: en-US -> fr-FR")
        print(f"Project: {project}")
        if pair:
            print(f"Pair: {pair[0]} -> {pair[1]}")
        for message in errors:
            print(f"ERROR: {message}")
        for message in warnings:
            print(f"WARNING: {message}")
        print(result["scope"])
    return 0 if not errors else 1


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True, type=Path, help="single-pair en-US to fr-FR project JSON manifest")
    parser.add_argument("--source-file", type=Path, help="optional en-US source artifact to compare")
    parser.add_argument("--target-file", type=Path, help="optional fr-FR target artifact to compare")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if bool(args.source_file) != bool(args.target_file):
        parser.error("--source-file and --target-file must be supplied together")
    errors: List[str] = []
    warnings: List[str] = []
    project = load_json(args.project, errors)
    if project is not None:
        errors.extend(validate_manifest(project, args.project))
        if not errors:
            _, _, control_errors = load_supporting_controls(project, args.project.parent.resolve())
            errors.extend(control_errors)
    pair = (args.source_file, args.target_file) if args.source_file and args.target_file else None
    if pair and project is not None:
        rules = project.get("rules", {}) if isinstance(project, dict) else {}
        pair_errors, pair_warnings = compare_pair(pair[0], pair[1], rules.get("preserve_urls") is True)
        errors.extend(pair_errors)
        target_config = project.get("target") if isinstance(project, dict) else None
        if isinstance(target_config, dict) and target_config.get("status") == "approved":
            errors.extend(compare_review_hashes(target_config, pair[0], pair[1]))
        warnings.extend(pair_warnings)
    elif isinstance(project, dict) and isinstance(project.get("target"), dict) and project["target"].get("status") == "approved":
        warnings.append(
            "approval hashes were NOT checked: this run covers the manifest only; "
            "supply --source-file and --target-file for each approved pair"
        )
    return report(errors, warnings, args.format, args.project, pair)


if __name__ == "__main__":
    sys.exit(main())
