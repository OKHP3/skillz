#!/usr/bin/env python3
"""Find skill text that disappears when a host renders SKILL.md as Markdown.

Two mistakes read fine in the raw file and lose words once it is rendered, on GitHub and in
apps that import skills:

* a bare placeholder such as <date> outside code marks is taken for an HTML tag and dropped;
* a vertical bar inside code in a table row ends the cell, so the rest of the row is cut.

Put code marks around a placeholder. In a table, write the alternatives as separate pieces of
code, or escape the bar. Real HTML and comments pass, and so does everything in fenced or
inline code.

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
    "a abbr b blockquote br code dd del details div dl dt em h1 h2 h3 h4 h5 h6 hr i img ins kbd li mark ol p "
    "picture pre q s samp small source span strong sub summary sup table tbody td th thead tr u ul var video".split()
)
FENCE = re.compile(r"[ \t]*(?:>[ \t]*)*(?:(?:[-*+]|\d+[.)])[ \t]+)?(`{3,}|~{3,})(.*)")
CODE = re.compile(r"(?<!`)(`+)(?!`)((?:(?!\n[ \t]*\n).)+?)(?<!`)\1(?!`)", re.S)
TAG = re.compile(r"(?<!\\)</?([A-Za-z][\w-]*)([^<>\n]*)>")


def blank(match: re.Match) -> str:
    return re.sub(r"[^\n]", " ", match[0])


def prose(text: str) -> list[str]:
    """Lines of the body with the header, comments and fenced code blanked out, numbering kept."""
    text = text.replace("\r\n", "\n")
    text = re.sub(r"\A\ufeff?---\n.*?\n---(?=\n|\Z)", blank, text, flags=re.S)
    lines, fence = [], ""
    for line in text.split("\n"):
        mark = FENCE.match(line)
        if fence:
            if mark and mark[1][0] == fence[0] and len(mark[1]) >= len(fence) and not mark[2].strip():
                fence = ""
            line = ""
        elif mark and not (mark[1][0] == "`" and "`" in mark[2]):
            fence, line = mark[1], ""
        lines.append(line)
    return re.sub(r"<!--.*?-->", blank, "\n".join(lines), flags=re.S).split("\n")


def check_text(text: str) -> list[tuple[int, str]]:
    """Findings of one SKILL.md as (line number, message)."""
    lines = prose(text)
    found = []
    for number, line in enumerate(lines, 1):
        if line.lstrip(" \t>").startswith("|"):
            for code in CODE.finditer(line):
                if re.search(r"(?<!\\)\|", code[2]):
                    found.append((number, f"a bar inside code cuts this table cell: {code[0]}"))
    for number, line in enumerate(CODE.sub(blank, "\n".join(lines)).split("\n"), 1):
        for tag in TAG.finditer(line):
            if tag[2].startswith((":", "@")):  # <https://...> and <name@host> are links
                continue
            if tag[1].lower() in HTML and (not tag[2].strip(" /") or "=" in tag[2]):
                continue
            found.append((number, f"placeholder needs code marks: {tag[0]}"))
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
