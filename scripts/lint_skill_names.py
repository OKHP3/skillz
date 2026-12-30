#!/usr/bin/env python3
"""Lint distribution skill names against docs/naming-standard.md.

Checks every root family package (``<family>/<skill>/SKILL.md``):

- name matches ``^[a-z0-9]+(-[a-z0-9]+)*$``
- 2 to 5 hyphen tokens and at most 40 characters
- no reserved substring (``claude``, ``anthropic``)
- folder name equals the frontmatter ``name``
- first token is a registered noun, second token a registered verb
  (``core`` only as the exact name ``<noun>-core``)
- no duplicate name across families (installers flatten families)
- no SKILL.md nested deeper than ``<family>/<skill>/`` (the cataloger
  cannot see it, so catalog and Forge counts drift)

Names listed under ``exceptions`` in the vocabulary file are reported but
do not fail. An exception that no longer exists or now passes fails, so the
list can only shrink.

Standard library only. Exit code 0 when clean, 1 on any error.
"""
from __future__ import annotations

import argparse
import os
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_VOCAB = ROOT / "docs" / "naming-vocabulary.json"

# Mirrors FULL_SKIP in .agents/skills/okhp3-skill-cataloger/scripts/gen-skills-readme.py
SKIP_DIRS = frozenset({
    ".git", ".github", ".agents", ".claude", ".vscode", "skills",
    "node_modules", "__pycache__", ".venv", "venv", "dist", "build",
    "coverage", ".nyc_output", "attached_assets", "docs",
})
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FM_NAME_RE = re.compile(r"^name:\s*(.+?)\s*$", re.M)


def read_frontmatter_name(skill_md: Path) -> str | None:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end == -1:
        return None
    m = FM_NAME_RE.search(text[3:end])
    if not m:
        return None
    return m.group(1).strip().strip("'\"")


def check_name(name: str, vocab: dict) -> list[str]:
    """Return rule violations for one name (empty list when valid)."""
    errors: list[str] = []
    tokens = name.split("-")
    if not NAME_RE.match(name):
        errors.append("pattern: must match ^[a-z0-9]+(-[a-z0-9]+)*$")
    if not vocab["minTokens"] <= len(tokens) <= vocab["maxTokens"]:
        errors.append(f"tokens: {len(tokens)} (allowed {vocab['minTokens']} to {vocab['maxTokens']})")
    if len(name) > vocab["maxLength"]:
        errors.append(f"length: {len(name)} chars (max {vocab['maxLength']})")
    for word in vocab["reservedSubstrings"]:
        if word in name:
            errors.append(f"reserved: contains '{word}'")
    if tokens and tokens[0] not in vocab["nouns"]:
        errors.append(f"noun: '{tokens[0]}' is not in the noun registry")
    if len(tokens) >= 2:
        verb = tokens[1]
        if verb == vocab["coreSuffix"]["token"]:
            if len(tokens) != 2:
                errors.append("core: 'core' in the verb slot is allowed only as <noun>-core")
        elif verb not in vocab["verbs"]:
            errors.append(f"verb: '{verb}' is not in the verb vocabulary")
    return errors


def discover(root: Path) -> tuple[list[tuple[str, Path]], list[Path]]:
    """Return (family, skill_dir) pairs and SKILL.md files nested too deep."""
    skills: list[tuple[str, Path]] = []
    nested: list[Path] = []
    for fam in sorted(p for p in root.iterdir() if p.is_dir()):
        if fam.name in SKIP_DIRS or fam.name.startswith(".") or fam.is_symlink():
            continue
        direct = [d for d in sorted(fam.iterdir()) if d.is_dir() and (d / "SKILL.md").is_file()]
        skills.extend((fam.name, d) for d in direct)
        # A new family may contain only misplaced packages and no FAMILY.md yet.
        for md in fam.rglob("SKILL.md"):
            rel = md.relative_to(fam)
            if len(rel.parts) <= 2 or "node_modules" in rel.parts:
                continue
            # A SKILL.md inside a valid package (references, fixtures) is content, not a skill.
            if (fam / rel.parts[0] / "SKILL.md").is_file():
                continue
            nested.append(md)
    return skills, nested


def lint(root: Path, vocab: dict) -> dict:
    skills, nested = discover(root)
    exceptions = {e["name"]: e for e in vocab.get("exceptions", [])}
    errors: list[dict] = []
    excepted: list[dict] = []
    seen: dict[str, str] = {}
    present: set[str] = set()

    for family, skill_dir in skills:
        name = skill_dir.name
        present.add(name)
        problems = check_name(name, vocab)
        fm_name = read_frontmatter_name(skill_dir / "SKILL.md")
        if fm_name != name:
            problems.append(f"folder: frontmatter name '{fm_name}' does not equal folder '{name}'")
        if name in seen:
            problems.append(f"duplicate: also in family '{seen[name]}'")
        seen.setdefault(name, family)
        if not problems:
            continue
        entry = {"family": family, "name": name, "problems": problems}
        if name in exceptions:
            entry["reason"] = exceptions[name]["reason"]
            excepted.append(entry)
        else:
            errors.append(entry)

    for md in nested:
        family, _, rel = md.relative_to(root).as_posix().partition("/")
        errors.append({"family": family, "name": rel,
                       "problems": ["nested: SKILL.md must sit at <family>/<skill>/SKILL.md"]})

    excepted_names = {e["name"] for e in excepted}
    for name in exceptions:
        if name not in present:
            errors.append({"family": exceptions[name].get("family", "?"), "name": name,
                           "problems": ["stale exception: skill no longer exists; remove it from the vocabulary file"]})
        elif name not in excepted_names:
            errors.append({"family": exceptions[name].get("family", "?"), "name": name,
                           "problems": ["stale exception: name now passes; remove it from the vocabulary file"]})

    return {"checked": len(skills), "errors": errors, "exceptions": excepted}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT, help="repository root")
    ap.add_argument("--vocab", type=Path, default=None, help="vocabulary JSON (default: <root>/docs/naming-vocabulary.json)")
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    ap.add_argument("--strict", action="store_true",
                    help="fail on errors even when the vocabulary sets mode to warn")
    args = ap.parse_args(argv)
    vocab_path = args.vocab or (args.root / "docs" / "naming-vocabulary.json")
    vocab = json.loads(vocab_path.read_text(encoding="utf-8"))
    result = lint(args.root, vocab)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for e in result["exceptions"]:
            print(f"EXCEPTION {e['family']}/{e['name']}: {'; '.join(e['problems'])}")
        for e in result["errors"]:
            print(f"ERROR {e['family']}/{e['name']}: {'; '.join(e['problems'])}")
        warn = vocab.get("mode") == "warn" and not args.strict
        if warn and os.environ.get("GITHUB_ACTIONS") == "true":
            for e in result["errors"]:
                print(f"::warning title=Skill name::{e['family']}/{e['name']}: {'; '.join(e['problems'])}")
        status = ("WARN" if warn else "FAIL") if result["errors"] else "OK"
        print(f"{status}: {result['checked']} skills checked, {len(result['errors'])} errors, "
              f"{len(result['exceptions'])} tracked exceptions")
    if vocab.get("mode") == "warn" and not args.strict:
        return 0
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
