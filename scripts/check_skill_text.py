#!/usr/bin/env python3
"""Find skill text that disappears when a host renders SKILL.md as Markdown.

Two mistakes read fine in the raw file and lose words once it is rendered, on GitHub and in
some apps that import skills:

* a bare placeholder such as <date> outside code marks is taken for an HTML tag and dropped
  (one like <date/unknown> survives on GitHub, but not everywhere, so it is reported too);
* a vertical bar inside code in a table row ends the cell, so the rest of the row is cut.

Put code marks around a placeholder. In a table, write the alternatives as separate pieces of
code, or escape the bar. Real HTML and comments pass, and so does everything in fenced or
inline code. Two limits: a table row is only checked when it starts with a bar, and a code
block made by indenting four spaces is read as ordinary text, so use a fence.

Reads each tracked ``SKILL.md`` outside ``docs/`` (records) and ``community/`` (kept as their
authors wrote them). Exit code 0 when clean, 1 on any finding.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIPPED = ("docs", "community")
HTML = frozenset(
    "a abbr b blockquote br center code dd del details div dl dt em figcaption figure h1 h2 h3 h4 h5 h6 hr i "
    "img ins kbd li mark ol p picture pre q s samp small source span strong sub summary sup table tbody td th "
    "thead tr u ul var video".split()
)
NEEDS_ATTRIBUTE = frozenset("a code img picture source table video".split())  # likely placeholder names too
FENCE = re.compile(r"[ \t]*(?:>[ \t]*)*(?:(?:[-*+]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)")
# Inline code may wrap, but not past a blank line or into the next row, heading or list item.
STOP = r"\n[ \t]*(?:\n|\||#|[-*+][ \t]|\d+[.)][ \t])"
CODE = re.compile(r"(?<![`\\])(`+)(?!`)((?:(?!" + STOP + r").)+?)(?<!`)\1(?!`)", re.S)
HIDDEN = re.compile(r"<!--.*?-->|" + CODE.pattern, re.S)
TAG = re.compile(r"(?<!\\)<(/?)([A-Za-z][\w-]*)((?:(?!\n[ \t]*\n)[^<>])*)>")


def blank(match: re.Match) -> str:
    return re.sub(r"[^\n]", " ", match[0])


def prose(text: str) -> tuple[list[str], int]:
    """Body lines with the header and fenced code blanked out, and the line of an unclosed fence or 0."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\A\ufeff?---[ \t]*\n.*?\n---[ \t]*(?=\n|\Z)", blank, text, flags=re.S)
    lines, fence, opened = [], "", 0
    for number, line in enumerate(text.split("\n"), 1):
        mark = FENCE.match(line)
        if fence:
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
                fence = ""
            line = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            fence, line, opened = mark[1], "", number
        lines.append(line)
    return lines, opened if fence else 0


def is_html(close: str, name: str, rest: str, after: str) -> bool:
    """Real HTML, an autolink or an address, as opposed to a placeholder. ``after`` is the text behind the tag."""
    if rest.startswith(":") or "@" in rest:
        return True
    if name.lower() not in HTML:
        return False
    if close:
        return not rest.strip()
    if "=" in rest or f"</{name.lower()}>" in after.lower():
        return True
    return name.lower() not in NEEDS_ATTRIBUTE and rest.strip() in ("", "/", "open")


def check_text(text: str) -> list[tuple[int, str]]:
    """Findings of one SKILL.md as (line number, message)."""
    lines, unclosed = prose(text)
    found = [(unclosed, "code fence never closes, so the rest of the file is code")] if unclosed else []
    for number, line in enumerate(lines, 1):
        if line.lstrip(" \t>").startswith("|"):
            for code in CODE.finditer(line):
                if re.search(r"(?<!\\)\|", code[2]):
                    found.append((number, f"a bar inside code cuts this table cell: {code[0]}"))
    body = HIDDEN.sub(blank, "\n".join(lines))
    for tag in TAG.finditer(body):
        if not is_html(tag[1], tag[2], tag[3], body[tag.end():]):
            shown = " ".join(tag[0].split())
            found.append((body.count("\n", 0, tag.start()) + 1, f"placeholder needs code marks: {shown}"))
    return sorted(found)


def tracked_skills(root: Path) -> list[str]:
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", "*SKILL.md"], cwd=root, check=True, capture_output=True
    ).stdout.decode("utf-8")
    paths = (Path(name) for name in listed.split("\0") if name)
    return sorted(p.as_posix() for p in paths if p.name == "SKILL.md" and p.parts[0] not in SKIPPED)


def run(root: Path = ROOT) -> dict[str, list[tuple[int, str]]]:
    skills = tracked_skills(root)
    problems = {name: found for name in skills if (found := check_text((root / name).read_text(encoding="utf-8")))}
    print(f"Checked the text of {len(skills)} skills: {len(problems)} with problems.")
    return problems


def main() -> int:
    problems = run()
    for name, found in problems.items():
        for number, message in found:
            print(f"{name}:{number}: {message}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
