#!/usr/bin/env python3
"""Check a thread capture folder against its manifest.json.

Exit 0: every file is present and matches, nothing is missing.
Exit 1: gaps or mismatches. Exit 2: manifest unreadable or malformed.
"""
import hashlib
import json
import sys
from pathlib import Path

FILE_DIRS = ("user-uploads", "generated-files")
OWN_FILES = {"manifest.json", "conversation.md", "extract.md"}
OS_JUNK = {".DS_Store", "Thumbs.db", "desktop.ini"}


def verify(folder):
    """Return a list of problems. Raise ValueError for a malformed manifest."""
    root = Path(folder).resolve()
    data = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        raise ValueError("manifest needs a 'files' list")
    problems, listed = [], set()
    text = root / "conversation.md"
    if not text.is_file() or not text.read_bytes().strip():
        problems.append("no conversation.md text")
    if not data["files"]:
        problems.append("no files listed")
    for entry in data["files"]:
        if not isinstance(entry, dict):
            raise ValueError("each files entry must be an object")
        if "status" in entry:
            if str(entry["status"]).lower() != "missing":
                raise ValueError("the only status is 'missing'")
            problems.append("missing: %s" % entry.get("name", "unnamed"))
            continue
        rel = entry.get("path")
        if not isinstance(rel, str) or not rel:
            raise ValueError("a captured entry needs a 'path'")
        target = (root / rel).resolve()
        if not any(root / name in target.parents for name in FILE_DIRS):
            problems.append("outside the file folders: %s" % rel)
            continue
        listed.add(target)
        if not target.is_file():
            problems.append("not on disk: %s" % rel)
        elif hashlib.sha256(target.read_bytes()).hexdigest() != str(entry.get("sha256")).lower():
            problems.append("hash mismatch: %s" % rel)
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            problems.append("symlink, not a captured copy: %s" % rel)
        elif not path.is_file() or path.name in OS_JUNK or rel in OWN_FILES:
            continue
        elif path.resolve() not in listed:
            problems.append("not in manifest: %s" % rel)
    if data.get("complete") is True and problems:
        problems.append("manifest says complete but it is not")
    return problems


def main(argv):
    if len(argv) != 2:
        print("usage: verify_capture.py <thread-folder>", file=sys.stderr)
        return 2
    try:
        problems = verify(argv[1])
    except (OSError, ValueError) as error:
        print("ERROR: %s" % error, file=sys.stderr)
        return 2
    for problem in problems:
        print(problem)
    print("FAIL: %d problem(s)" % len(problems) if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
