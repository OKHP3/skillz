#!/usr/bin/env python3
"""Find places where a repository's guides no longer match its files.

Read-only. Uses Git and the Python standard library, and makes no network
requests. It compares the guides with the files Git tracks, staged ones included.

Checks the guides for:
  link       a relative Markdown link to a file or folder that is not tracked
  path       a repository path in code marks that is not tracked
  script     an npm, pnpm, yarn or bun script that no package.json defines
  command    a script file that a documented command runs but is not tracked

It also lists top-level folders and GitHub workflows that AGENTS.md never names.
Those are notes. They don't change the exit code.

Each finding is a question to check, not proof that the guide is wrong.

It does not check: paths whose first folder is gone, bare file names, folder
trees, #anchors, HTML links, command files in a block that changes folder, or
files run through another tool such as npx or sudo.

Exit codes: 0 nothing found, 1 findings, 2 the check could not run.
"""

from __future__ import annotations

import argparse
import json
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

GUIDES = {"agents.md", "claude.md", "gemini.md", "readme.md", "contributing.md", "copilot-instructions.md"}
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n(.*?)(?:^[ \t]*\1[`~]*[ \t]*$|\Z)", re.M | re.S)
COMMENT = re.compile(r"<!--(?:(?!<!--).)*?-->", re.S)
INLINE = re.compile(r"(?<!`)(`+)(?!`)([^\n]+?)(?<!`)\1(?!`)")
LINK = re.compile(r"\]\(\s*(<[^>\n]+>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)(?:\s+[\"'(][^\n]*?[\"')])?\s*\)")
REF_LINK = re.compile(r"^ {0,3}\[(?!\^)[^\]\n]+\]:\s*(<[^>\n]+>|\S+)[ \t]*(?:[\"'(].*)?$", re.M)
SCHEME = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)
PLAIN_PATH = re.compile(r"^(?:\./)?[\w.@+-]+(?:/[\w.@+()\[\]-]+)*/?$")
COMMAND_START = r"(?:^|[&|;(])[ \t]*(?:\$[ \t]+)?(?:[A-Za-z_]\w*=\S*[ \t]+)*"
VALUE_OPTION = r"(?:-C|-F|-w|--filter|--workspace|--prefix|--cwd|--dir)"
RUN = re.compile(
    COMMAND_START + r"(npm|pnpm|yarn|bun)[ \t]+"
    r"((?:" + VALUE_OPTION + r"[ \t]+[^\s-]\S*[ \t]+|-[\w-]+(?:=\S+)?[ \t]+)*)"
    r"(run(?:-script)?[ \t]+(?:-[\w-]+[ \t]+)*)?([A-Za-z][\w:.-]*)(?![\w/*<{@$])",
    re.M,
)
FILE_COMMAND = re.compile(
    COMMAND_START + r"(?:(?:node|bash|sh|python3?|py)[ \t]+(?:-[\w-]+[ \t]+)*|(?=\./))"
    r"((?:\./)?[\w.-]+(?:/[\w.-]+)*\.(?:py|sh|bash|js|mjs|cjs|ts))(?![\w/*])",
    re.M,
)
# These names run a script of the same name without the word "run".
BARE_NPM = {"test", "start", "stop", "restart"}
# Words after pnpm, yarn or bun that are the tool's own commands.
TOOL_COMMANDS = set(
    "add approve-builds audit bin cache catalogs ci config constraints create dedupe deploy dist-tag dlx "
    "doctor env exec explain fetch global help i import info init install licenses link list ll login "
    "logout ls node npm outdated pack patch patch-commit pm prune publish rb rebuild recursive remove "
    "repl rm root run search self-update server set setup store uninstall unlink up update upgrade "
    "upgrade-interactive ignored-builds clean plugin version versions view why whoami workspace workspaces x build-binary".split()
)
# Commands that a package installs under a different name from its own.
INSTALLED = {"typescript": "tsc", "@playwright/test": "playwright"}


class CheckError(Exception):
    """The check could not run."""


def git_files(root: Path) -> tuple[set[str], set[str]]:
    """Tracked files, and tracked names that stand for a submodule or a link."""
    try:
        top = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, encoding="utf-8", check=True,
        ).stdout.strip()
        if not os.path.samefile(top, root):
            raise CheckError(f"{root} is not the top folder of its repository; use {top}")
        listed = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-s", "-z"], capture_output=True, check=True
        ).stdout
    except FileNotFoundError as error:
        raise CheckError("Git is not installed") from error
    except subprocess.CalledProcessError as error:
        detail = error.stderr if isinstance(error.stderr, str) else error.stderr.decode("utf-8", "replace")
        raise CheckError(f"Git could not read {root}: {detail.strip()}") from error
    files, opaque = set(), set()
    for entry in listed.split(b"\0"):
        if entry:
            mode, name = entry.split(b" ", 1)[0], entry.split(b"\t", 1)[1].decode("utf-8", "surrogateescape")
            files.add(name)
            if mode in (b"160000", b"120000"):
                opaque.add(name)
    return files, opaque


class Known(set):
    """Tracked files and folders. Anything inside a submodule or linked folder counts too."""

    def __init__(self, files: set[str], opaque: set[str]):
        super().__init__(with_folders(files))
        self.opaque = tuple(name + "/" for name in opaque)

    def has(self, *paths: str | None) -> bool:
        """True when a path is known or leaves the repository, which this check can't judge."""
        return any(p is None or p == "." or p in self or (p + "/").startswith(self.opaque) for p in paths)


def read_inside(root: Path, name: str) -> str:
    """Text of a tracked file. A link that leads out of the repository is refused."""
    path = (root / name).resolve()
    if root.resolve() not in path.parents or not path.is_file():
        raise OSError("it is missing, or a link that leads out of the repository")
    return path.read_text(encoding="utf-8-sig")


def with_folders(files: set[str]) -> set[str]:
    known = set(files)
    for name in files:
        while "/" in name:
            name = name.rsplit("/", 1)[0]
            known.add(name)
    return known


def blank(match: re.Match[str]) -> str:
    """Replace text with spaces but keep its lines, so line numbers stay right."""
    return re.sub(r"[^\n]", " ", match.group(0))


def prose_of(text: str) -> str:
    return FENCE.sub(blank, COMMENT.sub(blank, text))


def resolve(target: str, folder: str) -> str | None:
    """A path relative to the repository root, or None when it leaves the repository."""
    joined = target.lstrip("/") if target.startswith("/") else posixpath.join(folder, target)
    path = posixpath.normpath(joined)
    return None if path == ".." or path.startswith("../") else path


def find_links(text: str, folder: str, known: set[str]):
    prose = INLINE.sub(blank, prose_of(text))
    for pattern in (LINK, REF_LINK):
        for match in pattern.finditer(prose):
            target = match.group(1).strip("<>")
            if not target or target.startswith("#") or SCHEME.match(target):
                continue
            path = resolve(unquote(re.split(r"[?#]", target)[0]), folder)
            if not known.has(path):
                yield match.start(1), target


def find_paths(text: str, folder: str, known: set[str], ignored):
    """Code-marked paths whose first folder is real. Others may belong to another project."""
    for match in INLINE.finditer(prose_of(text)):
        code = re.sub(r"(?::\d+(?:-\d+)?|#[\w-]+)$", "", match.group(2).strip())
        if "/" not in code.strip("/") or not PLAIN_PATH.match(code):
            continue
        candidates = {resolve(code, folder), resolve(code, "")}
        if known.has(*candidates):
            continue
        first = re.sub(r"^\./", "", code).split("/")[0]
        if not {resolve(first, folder), resolve(first, "")} & known:
            continue
        if re.search(r"(?:X\.Y\.Z|YYYY|NNN)", code) or any(ignored(path) for path in candidates):
            continue
        yield match.start(2), code


def code_lines(text: str):
    """Inline code and fenced blocks, each with its position."""
    clean = COMMENT.sub(blank, text)
    for match in INLINE.finditer(prose_of(text)):
        yield match.start(2), match.group(2)
    for match in FENCE.finditer(clean):
        yield match.start(2), re.sub(r"(?:^|(?<=\s))#[ \t][^\n]*", blank, match.group(2), flags=re.M)


def find_scripts(text: str, names: set[str], installed: set[str]):
    for offset, code in code_lines(text):
        for match in RUN.finditer(code):
            tool, options, run, name = match.groups()
            name = name.rstrip(".:")
            if not run:
                if tool == "npm" and name not in BARE_NPM:
                    continue
                # pnpm, yarn and bun also run an installed package's command by its name.
                if tool != "npm" and (name in TOOL_COMMANDS or name in installed):
                    continue
                if tool == "bun" and name in {"test", "build"}:
                    continue
                # In "pnpm --filter web" the last word is the package, not a script.
                if re.search(r"(?:^|\s)(?!-w)" + VALUE_OPTION + r"\s+$", options):
                    continue
            if name not in names:
                yield offset + match.start(4), f"{tool} {'run ' if run else ''}{name}"


def find_commands(text: str, folder: str, known: set[str]):
    for offset, code in code_lines(text):
        if re.search(r"(?:^|[&;(])\s*cd\s", code, re.M):
            continue
        for match in FILE_COMMAND.finditer(code):
            target = match.group(1)
            if not known.has(resolve(target, folder), resolve(target, "")):
                yield offset + match.start(1), target


def read_scripts(root: Path, files: set[str]) -> tuple[set[str], set[str], list[str]]:
    """Script names and installed commands in every package.json, plus the files that would not parse."""
    names: set[str] = set()
    installed: set[str] = set()
    unread = []
    for name in sorted(f for f in files if posixpath.basename(f) == "package.json"):
        try:
            package = json.loads(read_inside(root, name))
            names |= set(package.get("scripts") or {})
            for group in ("dependencies", "devDependencies"):
                installed |= {INSTALLED.get(dep, dep.rsplit("/", 1)[-1]) for dep in package.get(group) or {}}
        except (OSError, ValueError, AttributeError, TypeError):
            unread.append(name)
    return names, installed, unread


def find_inventory(text: str, files: set[str]):
    folders = {name.split("/")[0] for name in files if "/" in name}
    for folder in sorted(folders):
        if not re.search(rf"(?<![\w.-]){re.escape(folder)}(?![\w-])", text):
            yield f"{folder}/"
    for name in sorted(files):
        if re.fullmatch(r"\.github/workflows/[^/]+\.ya?ml", name):
            if not re.search(rf"(?<![\w.-]){re.escape(posixpath.basename(name))}(?![\w-])", text):
                yield name


def check(root: Path, guides: list[str] | None = None) -> dict:
    files, opaque = git_files(root)
    known = Known(files, opaque)
    chosen = guides or sorted(
        name for name in files
        if posixpath.basename(name).lower() in GUIDES and name.count("/") <= 1
    )
    missing = [name for name in chosen if name not in files]
    if missing:
        raise CheckError(f"not tracked by Git: {', '.join(missing)}")
    names, installed, unread = read_scripts(root, files)
    has_package = any(posixpath.basename(name) == "package.json" for name in files)

    def ignored(path: str) -> bool:
        # A rule such as "build/" only matches a folder, so also ask about a file inside it.
        # Asking about "path/" itself is wrong: Git then matches blank lines in .gitignore.
        return any(
            subprocess.run(
                ["git", "-C", str(root), "check-ignore", "-q", "--no-index", "--", form],
                capture_output=True,
            ).returncode == 0
            for form in (path, path + "/check-docs")
        )

    def same_name(target: str) -> list[str]:
        """Tracked files with the same name, in case the file only moved."""
        name = posixpath.basename(re.split(r"[?#]", unquote(target))[0])
        return sorted(f for f in files if "." in name and posixpath.basename(f) == name)[:3]

    findings, unnamed = [], []
    not_checked = [f"scripts, because {name} could not be read" for name in unread]
    for guide in chosen:
        try:
            text = read_inside(root, guide)
        except (OSError, UnicodeDecodeError) as error:
            not_checked.append(f"{guide}, because {error}")
            continue
        folder = posixpath.dirname(guide)
        found = [("link", *item) for item in find_links(text, folder, known)]
        found += [("path", *item) for item in find_paths(text, folder, known, ignored)]
        found += [("command", *item) for item in find_commands(text, folder, known)]
        if has_package and not unread:
            found += [("script", *item) for item in find_scripts(text, names, installed)]
        seen = set()
        for kind, position, target in sorted(found, key=lambda item: item[1]):
            line = text.count("\n", 0, position) + 1
            if (kind, target, line) not in seen:
                seen.add((kind, target, line))
                moved = [] if kind == "script" else same_name(target)
                findings.append(
                    {"file": guide, "line": line, "kind": kind, "target": target, "same_name": moved}
                )
        if guide == "AGENTS.md":
            unnamed = list(find_inventory(text, files))
    if "AGENTS.md" not in chosen:
        not_checked.append("folder and workflow inventory, because no root AGENTS.md was checked")
    return {"guides": chosen, "findings": findings, "unnamed_in_agents": unnamed, "not_checked": not_checked}


MESSAGES = {
    "link": "links to {}, which is not in the repository",
    "path": "names {}, which is not in the repository",
    "script": "uses {}, which no package.json defines",
    "command": "runs {}, which is not in the repository",
}


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description="Find guides that no longer match the repository.")
    parser.add_argument("--root", default=".", help="top folder of the repository (default: here)")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("guides", nargs="*", help="guides to check (default: root and first-level guides)")
    args = parser.parse_args(argv)
    try:
        result = check(Path(args.root), [posixpath.normpath(g.replace("\\", "/")) for g in args.guides] or None)
    except (CheckError, OSError, ValueError) as error:
        print(f"Could not check: {error}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        for item in result["findings"]:
            hint = f" (same name: {', '.join(item['same_name'])})" if item["same_name"] else ""
            print(f"{item['file']}:{item['line']}: {MESSAGES[item['kind']].format(item['target'])}{hint}")
        if result["unnamed_in_agents"]:
            print(f"Note: AGENTS.md never names {', '.join(result['unnamed_in_agents'])}")
        for item in result["not_checked"]:
            print(f"Not checked: {item}")
        print(f"{len(result['findings'])} to review in {len(result['guides'])} guide(s).")
    if not result["guides"]:
        print("Could not check: no guides found", file=sys.stderr)
        return 2
    return 1 if result["findings"] else 0


if __name__ == "__main__":
    sys.exit(main())
