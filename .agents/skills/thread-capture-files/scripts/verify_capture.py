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


def verify(folder):
    """Return a list of problems. Raise ValueError for a malformed manifest."""
    root = Path(folder).resolve()
    data = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("files"), list):
        raise ValueError("manifest needs a 'files' list")
    problems, listed = [], set()
    if not (root / "conversation.md").is_file():
        problems.append("no conversation.md")
    for entry in data["files"]:
        if not isinstance(entry, dict):
            raise ValueError("each files entry must be an object")
        if entry.get("status") == "missing":
            problems.append("missing: %s" % entry.get("name", "unnamed"))
            continue
        rel = entry.get("path")
        if not isinstance(rel, str) or not rel:
            raise ValueError("a captured entry needs a 'path'")
        target = (root / rel).resolve()
        if root not in target.parents:
            problems.append("outside the capture folder: %s" % rel)
            continue
        listed.add(target)
        if not target.is_file():
            problems.append("not on disk: %s" % rel)
        elif hashlib.sha256(target.read_bytes()).hexdigest() != entry.get("sha256"):
            problems.append("hash mismatch: %s" % rel)
    for name in FILE_DIRS:
        for path in sorted((root / name).rglob("*")):
            if path.is_file() and path.resolve() not in listed:
                problems.append("not in manifest: %s" % path.relative_to(root).as_posix())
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
