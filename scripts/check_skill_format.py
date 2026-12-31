#!/usr/bin/env python3
"""Check every skill header with the Agent Skills reference validator.

Reads each tracked ``SKILL.md`` outside ``docs/`` with ``skills-ref``, the validator from
https://github.com/agentskills/agentskills. It checks the format only: a skill that fails may
still work in a given host, and one that passes may still be a poor skill.

Imported skills may keep header fields of their own host when ``docs/skill-format-exemptions.json``
names the package and the fields. Everything else in those headers is still checked. A listed
field that is gone, or a listed package that is gone, fails, so the list can only shrink.

Install the validator first:

    python -m pip install --require-hashes -r .github/skill-format/requirements.txt

Exit code 0 when clean, 1 on any error.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from skills_ref.errors import ParseError
from skills_ref.parser import parse_frontmatter
from skills_ref.validator import validate_metadata

ROOT = Path(__file__).resolve().parent.parent
EXEMPTIONS = "docs/skill-format-exemptions.json"


def tracked_packages(root: Path) -> list[str]:
    """Folders with a tracked SKILL.md. Archived and test copies under docs/ are records."""
    listed = subprocess.run(
        ["git", "ls-files", "-z", "--", "*SKILL.md"], cwd=root, check=True, capture_output=True
    ).stdout.decode("utf-8")
    paths = (Path(name) for name in listed.split("\0") if name)
    return sorted(p.parent.as_posix() for p in paths if p.name == "SKILL.md" and p.parts[0] != "docs")


def check_package(root: Path, package: str, exempt: list[str]) -> list[str]:
    """Errors of one package, with its exempted header fields set aside."""
    folder = root / package
    try:
        header, _ = parse_frontmatter((folder / "SKILL.md").read_text(encoding="utf-8"))
    except ParseError as error:
        return [" ".join(str(error).split())]
    stale = [field for field in exempt if field not in header]
    kept = {key: value for key, value in header.items() if key not in exempt}
    return validate_metadata(kept, folder) + [f"exempted field '{field}' is no longer in the header" for field in stale]


def run(root: Path = ROOT) -> dict[str, list[str]]:
    exemptions = json.loads((root / EXEMPTIONS).read_text(encoding="utf-8"))["exemptions"]
    packages = tracked_packages(root)
    problems = {package: ["exempted package does not exist"] for package in exemptions if package not in packages}
    for package in packages:
        errors = check_package(root, package, exemptions.get(package, []))
        if errors:
            problems[package] = errors
    print(f"Checked {len(packages)} skill headers, {len(exemptions)} with exempted fields: {len(problems)} with problems.")
    return problems


def main() -> int:
    problems = run()
    for package, errors in sorted(problems.items()):
        for error in errors:
            print(f"{package}: {error}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
