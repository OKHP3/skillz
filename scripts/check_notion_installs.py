#!/usr/bin/env python3
"""Find skills installed in Notion that have fallen behind this repository.

Read-only. It never contacts Notion. Export the inventory and, optionally, the
installed SKILL.md text with whatever Notion access you have, then point this
script at those files. Keep them outside the repository: they can hold private
workspace details.

Inventory: one skill per line, `name<TAB>installed-at` (ISO 8601). Use the row
title as the name; the name in downloaded frontmatter can differ.
Downloads: a folder of `<name>.md` files, each the SKILL.md text Notion returns.

Two answers, from weakest to strongest:
  changed  the package changed in git after the install time (a candidate)
  behind   words in the repository SKILL.md are missing from the Notion copy

Only the SKILL.md body is compared. Notion rewrites Markdown on import, so the
comparison counts words. It does not see changed symbols or operators, moved or
reordered words, added text, frontmatter (including the description) or other
files. A clean result is not proof that two copies mean the same thing.

An install time that Notion does not update when a copy is replaced will keep
listing that skill as changed, so record the date of your last upload.

Exit status is 1 only when a compared copy is behind, and 2 for bad input.
"""

import argparse
import collections
import datetime
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
NOT_DISTRIBUTION = {"skills", "artifacts", "scripts", "docs"}


def packages(root):
    """Map package name to directory for every distribution skill."""
    found = {}
    for skill in sorted(root.glob("*/*/SKILL.md")):
        family = skill.parent.parent.name
        if family.startswith(".") or family in NOT_DISTRIBUTION:
            continue
        found[skill.parent.name] = skill.parent
    return found


def words(text):
    text = re.sub(r"\A---\r?\n.*?\r?\n---[ \t]*\r?\n", "", text, flags=re.S)
    text = re.sub(r"<br\s*/?>", " ", text)
    text = re.sub(r"\\(?=\W)", "", text)
    return collections.Counter(w.lower() for w in re.findall(r"[^\W_]+", text))


def missing_words(repo_text, notion_text):
    return words(repo_text) - words(notion_text)


def missing_lines(repo_text, notion_text, missing):
    """Repository lines that carry at least one missing word."""
    have = words(notion_text)
    body = re.sub(r"\A---\r?\n.*?\r?\n---[ \t]*\r?\n", "", repo_text, flags=re.S)
    return [line.strip() for line in body.splitlines()
            if any(word in missing and not have[word]
                   for word in (w.lower() for w in re.findall(r"[^\W_]+", line)))]


def parse_time(value):
    stamp = datetime.datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    return stamp if stamp.tzinfo else stamp.replace(tzinfo=datetime.timezone.utc)


def read_inventory(path):
    rows = {}
    for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) != 2:
            raise ValueError(f"{path}:{number}: expected name<TAB>installed-at")
        rows[parts[0].strip()] = parse_time(parts[1])
    if not rows:
        raise ValueError(f"{path}: no skills listed")
    return rows


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


def changed_since(root, directory, stamp):
    return bool(git(root, "log", "-1", "--format=%h", f"--since={stamp.isoformat()}",
                    "--", str(directory.relative_to(root))))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inventory", type=pathlib.Path)
    parser.add_argument("--downloads", type=pathlib.Path)
    parser.add_argument("--root", type=pathlib.Path, default=ROOT)
    parser.add_argument("--show", type=int, default=0,
                        help="print up to N missing lines for each skill that is behind")
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.downloads and not args.downloads.is_dir():
        parser.error(f"--downloads is not a folder: {args.downloads}")
    try:
        shallow = git(root, "rev-parse", "--is-shallow-repository")
    except subprocess.CalledProcessError:
        parser.error(f"--root is not a git repository: {root}")
    if shallow == "true":
        parser.error("this clone is shallow, so change dates are unreliable; "
                     "run git fetch --unshallow first")
    try:
        installed = read_inventory(args.inventory)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    repo = packages(root)
    changed, unknown, behind, skipped, compared = [], [], [], [], 0
    for name, stamp in sorted(installed.items()):
        directory = repo.get(name)
        if directory is None:
            unknown.append(name)
            continue
        if changed_since(root, directory, stamp):
            changed.append(name)
        copy = args.downloads / f"{name}.md" if args.downloads else None
        if copy and copy.is_file():
            compared += 1
            source = (directory / "SKILL.md").read_text(encoding="utf-8")
            text = copy.read_text(encoding="utf-8")
            missing = missing_words(source, text)
            if missing:
                behind.append((name, sum(missing.values()),
                               missing_lines(source, text, missing)))
        elif args.downloads:
            skipped.append(name)
    absent = sorted(n for n, d in repo.items()
                    if n not in installed and d.parent.name != "community")

    print(f"installed {len(installed)}, changed since install {len(changed)}, "
          f"compared {compared}, not downloaded {len(skipped)}, behind {len(behind)}, "
          f"not in repository {len(unknown)}, not installed {len(absent)}")
    for name in changed:
        print(f"changed\t{name}")
    for name, count, lines in behind:
        print(f"behind\t{name}\t{count} words missing")
        for line in lines[: args.show]:
            print(f"\t{line}")
    for name in skipped:
        print(f"not-downloaded\t{name}")
    for name in unknown:
        print(f"unknown\t{name}")
    for name in absent:
        print(f"absent\t{name}")
    return 1 if behind else 0


if __name__ == "__main__":
    sys.exit(main())
