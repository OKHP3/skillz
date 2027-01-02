#!/usr/bin/env python3
"""
repo_sweep.py: find every Git loose end on one computer and say what is safe to retire.

READ-ONLY. It never commits, pushes, merges, moves, deletes, stashes or prunes.
The only optional write is --fetch, which refreshes remote-tracking refs so the
comparison with GitHub is current. It never touches your files or your branches.

What it finds
  clone      a normal checkout, wherever it sits
  worktree   a linked worktree, including Codex and Claude ones, and dead registrations
  submodule  a nested checkout owned by a parent repo
  bare       a bare repository
  stray      a project-looking folder with no .git (a former clone, zip or copy)

How it decides
  "On GitHub" means reachable from a branch or tag GitHub reports right now, not from
  a leftover local origin/* ref. Loose files are hashed the way Git hashes them and
  looked up in that history, so a stale copy is told apart from the only copy.

Run
  Windows:  py repo_sweep.py --fetch
  Mac:      python3 repo_sweep.py --fetch
  Combine:  python3 repo_sweep.py --combine asus/sweep.json mac/sweep.json

Needs Python 3.9+ and Git 2.31+. No packages.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import platform
import re
import stat
import subprocess
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RESCUE, REVIEW, RETIRE, KEEP = "RESCUE", "REVIEW", "SAFE TO RETIRE", "KEEP"
ORDER = {RESCUE: 0, REVIEW: 1, RETIRE: 2, KEEP: 3}

# Never worth walking: caches, dependencies, operating system folders.
SKIP_DIRS = {
    "node_modules", "site-packages", "__pycache__", ".venv", "venv", ".tox", ".cache",
    ".npm", ".pnpm-store", ".cargo", ".rustup", ".nuget", ".gradle", ".m2", ".ollama",
    ".lmstudio", ".vscode", ".vscode-insiders", ".trash", "$recycle.bin",
    "system volume information", ".spotlight-v100", ".fseventsd",
    ".documentrevisions-v100", ".temporaryitems", "huggingface-cache",
}
# Skipped only directly under the home folder, since a project may use these names.
SKIP_IN_HOME = {"appdata", "library"}
# The only things left out when judging whether a folder without Git is a full duplicate.
DISPOSABLE = {"node_modules", "__pycache__", ".venv", ".ds_store", "thumbs.db"}
# Git-ignored things a build or install recreates. Anything else ignored gets reported.
REGENERABLE = {
    "node_modules", "dist", "build", "out", ".next", ".nuxt", ".cache", ".venv", "venv",
    "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".turbo", ".vite",
    "coverage", ".ds_store", "thumbs.db", "desktop.ini", ".parcel-cache", ".svelte-kit",
    "bin", "obj", "target", ".eslintcache", ".tsbuildinfo", ".idea", ".vs",
    "playwright-report", "test-results",
}
MARKERS = {
    "package.json", "pyproject.toml", "requirements.txt", "agents.md", "claude.md",
    "readme.md", "license", ".gitignore", ".github", "tsconfig.json", "vite.config.ts",
    "cname", ".replit", "replit.md", "cargo.toml", "go.mod", "index.html", "skill.md",
}
STRONG = MARKERS - {"readme.md", "license", "index.html", "package.json", "skill.md"}
SUFFIX = re.compile(
    r"([-_. ]*(main|master|old|copy|backup|bak|clone|local|temp|tmp|wip|archive|orig|"
    r"\(\d+\)|\d{4}-?\d{2}-?\d{2}|v?\d+))+$", re.I)
MAX_HASH = 200 * 1024 * 1024

# Git and the GitHub CLI get only these: where things are, how to reach GitHub, and how to sign in.
PASSED_ON = '''PATH PATHEXT SYSTEMROOT WINDIR COMSPEC TEMP TMP TMPDIR LANG LC_ALL USER USERNAME LOGNAME
HOME USERPROFILE HOMEDRIVE HOMEPATH APPDATA LOCALAPPDATA PROGRAMDATA PROGRAMFILES
XDG_CONFIG_HOME XDG_CACHE_HOME XDG_DATA_HOME XDG_STATE_HOME XDG_RUNTIME_DIR DBUS_SESSION_BUS_ADDRESS
HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy
SSL_CERT_FILE SSL_CERT_DIR CURL_CA_BUNDLE GIT_SSL_CAINFO GIT_SSL_CAPATH GIT_CONFIG_GLOBAL GIT_CONFIG_SYSTEM
GIT_CONFIG_NOSYSTEM GIT_SSH GIT_SSH_COMMAND GIT_ASKPASS SSH_AUTH_SOCK SSH_ASKPASS
GH_TOKEN GITHUB_TOKEN GH_CONFIG_DIR GH_HOST'''.split()
ENV = {name: os.environ[name] for name in PASSED_ON if name in os.environ}
ENV.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0",
           GCM_INTERACTIVE="never", GIT_NO_LAZY_FETCH="1", LC_ALL="C")


def git(cwd, *args, timeout=180):
    """Run git. Returns (ok, stdout, stderr)."""
    cmd = ["git", "--no-optional-locks", "-c", "core.fsmonitor=false",
           "-c", "core.quotepath=false", "-c", "gc.auto=0", "-c", "maintenance.auto=false",
           "-C", str(cwd), *args]
    try:
        p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                           env=ENV, timeout=timeout)
        return (p.returncode == 0, p.stdout.decode("utf-8", "replace"),
                p.stderr.decode("utf-8", "replace").strip())
    except subprocess.TimeoutExpired:
        return False, "", "timed out"
    except OSError as e:
        return False, "", str(e)


def norm(p):
    return os.path.normcase(os.path.realpath(str(p)))


def inside(child, parent):
    c, p = norm(child), norm(parent).rstrip(os.sep)
    return c == p or c.startswith(p + os.sep)


def repo_key(url):
    """github.com/Owner/Repo.git in any URL form becomes owner/repo."""
    if not url:
        return ""
    u = re.sub(r"\.git/?$", "", url.strip().rstrip("/"))
    m = re.search(r"[:/]([^/:]+)/([^/]+)$", u.replace("\\", "/"))
    return f"{m.group(1)}/{m.group(2)}".lower() if m else u.lower()


def clean_url(url):
    """Drop any user:token@ part so credentials never reach the report."""
    return re.sub(r"(://)[^/@]+@", r"\1", url or "")


def base_name(name):
    return SUFFIX.sub("", name).lower() or name.lower()


def cloud_placeholder(st):
    """True for a OneDrive or iCloud file that is not downloaded. Reading would pull it."""
    return bool(getattr(st, "st_file_attributes", 0) & (0x1000 | 0x400000)
                or getattr(st, "st_flags", 0) & 0x40000000)


def is_link(path):
    try:
        st = os.lstat(path)
    except OSError:
        return True
    return stat.S_ISLNK(st.st_mode) or getattr(st, "st_reparse_tag", 0) in (0xA0000003, 0xA000000C)


def blob_ids(path):
    """Git blob ids for a file, raw and with CRLF turned to LF. None if not readable here."""
    try:
        st = os.lstat(path)
        if stat.S_ISLNK(st.st_mode):
            data = os.fsencode(os.readlink(path))
        elif not stat.S_ISREG(st.st_mode) or st.st_size > MAX_HASH or cloud_placeholder(st):
            return None
        else:
            with open(path, "rb") as f:
                data = f.read()
    except OSError:
        return None
    out = {hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()}
    if b"\r\n" in data:
        lf = data.replace(b"\r\n", b"\n")
        out.add(hashlib.sha1(b"blob %d\0" % len(lf) + lf).hexdigest())
    return out


def folder_size(path):
    total = 0
    for root, dirs, files in os.walk(path):
        dirs[:] = [d for d in dirs if not is_link(os.path.join(root, d))]
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


# ---------------------------------------------------------------- discovery

def discover(roots, canonical):
    """Walk the disk. Returns ({path: kind}, [project-looking folders with no .git])."""
    found, strays, seen, denied = {}, [], set(), []
    home = norm(Path.home())
    canon = norm(canonical) if canonical else None

    def walk(path, in_repo, in_stray):
        key = norm(path)
        if key in seen:
            return
        seen.add(key)
        try:
            entries = list(os.scandir(path))
        except OSError:
            denied.append(path)
            return
        names = {e.name.lower() for e in entries}
        if ".git" in names:
            g = os.path.join(path, ".git")
            found[path] = "clone" if os.path.isdir(g) else "link"
            in_repo, in_stray = True, False
        elif {"head", "objects", "refs", "config"} <= names:
            found[path] = "bare"
            return
        elif not in_repo and not in_stray:
            marks = names & MARKERS
            child = canon and norm(os.path.dirname(path)) == canon
            if child or (len(marks) >= 2 and marks & STRONG):
                strays.append(path)
                in_stray = True       # still walk inside: a clone may be nested in it
        for e in entries:
            low = e.name.lower()
            if low == ".git" or low in SKIP_DIRS or (key == home and low in SKIP_IN_HOME):
                continue
            try:
                if e.is_dir(follow_symlinks=False) and not is_link(e.path):
                    walk(e.path, in_repo, in_stray)
            except OSError:
                continue

    sys.setrecursionlimit(10000)
    for r in roots:
        if os.path.isdir(r):
            print(f"  scanning {r}", flush=True)
            walk(os.path.abspath(r), False, False)
    return found, strays, denied


# ---------------------------------------------------------------- inspection

def live_refs(cwd):
    """Ask GitHub which branches and tags exist right now."""
    ok, out, err = git(cwd, "ls-remote", "--heads", "--tags", "origin", timeout=60)
    if ok:
        return "ok", {l.split("\t")[0] for l in out.splitlines() if "\t" in l}
    low = err.lower()
    if "not found" in low or "does not exist" in low or "does not appear to be a git" in low:
        return "gone", set()
    return "unreachable", set()


def inspect_store(common, sample, args):
    """Facts shared by a clone and all its worktrees (one object database)."""
    s = {"common": common, "sample": sample, "origin": "", "key": "", "remote": "none",
         "tips": [], "missing_tips": 0, "stashes": 0, "branches": [], "error": "",
         "lost_commits": 0, "lost_blobs": []}
    ok, out, err = git(sample, "rev-parse", "--git-dir")
    if not ok:
        s["error"] = err.splitlines()[0] if err else "git could not read this repository"
        return s
    _, url, _ = git(sample, "remote", "get-url", "origin")
    s["origin"], s["key"] = clean_url(url.strip()), repo_key(clean_url(url.strip()))
    if url.strip():
        if args.offline:
            s["remote"] = "not checked"
            _, out, _ = git(sample, "for-each-ref", "--format=%(objectname)", "refs/remotes")
            s["tips"] = sorted(set(out.split()))
        else:
            s["remote"], tips = live_refs(sample)
            if s["remote"] == "ok" and args.fetch:
                ok, _, err = git(sample, "-c", "fetch.prune=false", "-c", "fetch.pruneTags=false",
                                 # Ignore the clone's own fetch rules: a custom one can
                                 # overwrite local branches.
                                 "fetch", "--quiet", "--no-prune", "--no-prune-tags", "--refmap=",
                                 "origin", "+refs/heads/*:refs/remotes/origin/*", timeout=600)
                if not ok:
                    s["error"] = "fetch failed: " + (err.splitlines()[-1] if err else "?")
            have = [t for t in tips if git(sample, "cat-file", "-e", t)[0]]
            s["tips"], s["missing_tips"] = sorted(have), len(tips) - len(have)
    _, out, _ = git(sample, "stash", "list", "--format=%gd|%cs|%gs")
    s["stash_list"] = out.splitlines()
    s["stashes"] = len(s["stash_list"])
    _, out, _ = git(sample, "for-each-ref",
                    "--format=%(refname)%09%(objectname)%09%(upstream:short)%09"
                    "%(upstream:track)%09%(committerdate:short)")
    for line in out.splitlines():
        name, sha, up, track, date = (line.split("\t") + [""] * 5)[:5]
        if name == "refs/stash" or re.fullmatch(r"refs/remotes/[^/]+/HEAD", name):
            continue
        # Leftover origin/* refs and archive refs can be the last copy of deleted work.
        name = re.sub(r"^refs/(heads|remotes)/", "", name)
        s["branches"].append(dict(name=name, sha=sha, upstream=up, gone="gone" in track,
                                  date=date, **local_only(sample, sha, s["tips"])))
    s["lost_commits"], s["lost_blobs"] = undo_history(sample, s["tips"])
    return s


def undo_history(cwd, tips):
    """Commits and file versions no branch, tag, stash or index points to any more."""
    _, stash, _ = git(cwd, "stash", "list", "--format=%H")
    ok, out, _ = git(cwd, "rev-list", "--objects", "--no-object-names", "--all",
                     "--indexed-objects", *tips, *stash.split(), timeout=1800)
    ok2, every, _ = git(cwd, "cat-file", "--batch-all-objects", "--unordered",
                        "--batch-check=%(objectname) %(objecttype)", timeout=1800)
    if not ok or not ok2:
        return None, None
    kept, lost = set(out.split()), {"commit": [], "blob": []}
    for line in every.splitlines():
        sha, kind = line.split()[:2]
        if kind in lost and sha not in kept:
            lost[kind].append(sha)
    return len(lost["commit"]), lost["blob"]


def local_only(cwd, sha, tips):
    """Commits on sha that GitHub does not have, and the file contents they introduce."""
    if not tips:
        _, n, _ = git(cwd, "rev-list", "--count", sha)
        return {"ahead": int(n or 0), "blobs": None}
    _, n, _ = git(cwd, "rev-list", "--count", sha, "--not", *tips)
    n = int(n or 0)
    if not n:
        return {"ahead": 0, "blobs": []}
    # Contents introduced by those commits. If GitHub already has them all, the branch
    # was almost certainly squash-merged or re-applied, not lost.
    ok, out, _ = git(cwd, "log", "--format=", "--raw", "--no-abbrev", "-m", "--no-renames",
                     sha, "--not", *tips)
    if not ok:
        return {"ahead": n, "blobs": None}
    ids = {l.split()[3] for l in out.splitlines() if l.startswith(":")}
    # Judge the finished files, not every intermediate save along the way.
    ok, out, _ = git(cwd, "ls-tree", "-r", "--format=%(objectname)", sha)
    if not ok:
        ok, out, _ = git(cwd, "ls-tree", "-r", sha)
        out = "\n".join(l.split()[2] for l in out.splitlines())
    ids &= set(out.split())
    return {"ahead": n, "blobs": sorted(i for i in ids if set(i) != {"0"})}


def inspect_checkout(path, kind, args):
    c = {"path": path, "kind": kind, "error": "", "common": "", "branch": "", "head": "",
         "head_only": None, "dirty": [], "deleted": 0, "ignored": [], "in_progress": "",
         "last_commit": "", "size": 0, "hashes": {}, "unread": 0,
         "hidden": 0}
    ok, out, err = git(path, "rev-parse", "--path-format=absolute", "--git-common-dir", "--git-dir")
    if not ok:
        c["error"] = err.splitlines()[0] if err else "not a working Git checkout"
        if kind == "link":
            c["kind"] = "worktree"
            try:
                target = Path(path, ".git").read_text(errors="replace").strip()
                c["error"] = "parent repository is gone or moved (" + target + ")"
            except OSError:
                pass
        c["size"] = folder_size(path) if args.sizes else 0
        # The Git link is dead, so treat its files like a stray folder.
        c["hashes"], c["unread"] = hash_tree(path)
        return c
    common, gitdir = out.splitlines()[:2]
    c["common"] = norm(common)
    if kind == "link":
        c["kind"] = "worktree" if norm(common) != norm(gitdir) else "submodule"
    _, b, _ = git(path, "symbolic-ref", "--short", "-q", "HEAD")
    _, h, _ = git(path, "rev-parse", "-q", "--verify", "HEAD")
    c["branch"], c["head"] = b.strip() or "(detached)", h.strip()
    _, d, _ = git(path, "log", "-1", "--format=%cs")
    c["last_commit"] = d.strip()
    c["size"] = folder_size(path) if args.sizes else 0
    if kind == "bare":
        return c
    for f, label in (("MERGE_HEAD", "merge"), ("rebase-merge", "rebase"),
                     ("rebase-apply", "rebase"), ("CHERRY_PICK_HEAD", "cherry-pick"),
                     ("REVERT_HEAD", "revert"), ("BISECT_LOG", "bisect")):
        if os.path.exists(os.path.join(gitdir, f)):
            c["in_progress"] = label
    ok, out, err = git(path, "status", "--porcelain", "-z", "-uall", "--no-renames", timeout=600)
    if not ok:
        c["error"] = "status failed: " + (err.splitlines()[0] if err else "?")
    for item in filter(None, out.split("\0")):
        code, rel = item[:2], item[3:]
        full = os.path.join(path, rel)
        if rel.endswith("/"):                     # a nested checkout, reported on its own
            continue
        if not os.path.lexists(full):
            c["deleted"] += 1
            continue
        c["dirty"].append(rel)
        ids = blob_ids(full)
        if ids is None:
            c["unread"] += 1
        else:
            c["hashes"][rel] = sorted(ids)
        # Staged content can differ from the file on disk, so check it as well.
        if code[0] not in " ?!" and code[1] != " ":
            ok2, out2, _ = git(path, "ls-files", "-s", "--", rel)
            if ok2 and out2:
                c["hashes"][rel + " (staged version)"] = [out2.split()[1]]
    _, out, _ = git(path, "ls-files", "-z", "-o", "-i", "--exclude-standard", "--directory")
    _, flags, _ = git(path, "ls-files", "-v")
    c["hidden"] = sum(l[:1].islower() or l[:1] == "S" for l in flags.splitlines())
    for rel in filter(None, out.split("\0")):
        parts = [p.lower() for p in rel.strip("/").split("/")]
        if any(p in REGENERABLE for p in parts) or parts[-1].endswith((".log", ".pyc", ".tsbuildinfo")):
            continue
        if rel.endswith("/") and not has_loose_files(os.path.join(path, rel)):
            continue                              # only checkouts, each inspected on its own
        c["ignored"].append(rel)
    return c


def has_loose_files(path):
    """True if a folder holds anything outside a checkout, or cannot be fully read."""
    failed = []
    for root, dirs, files in os.walk(path, onerror=failed.append):
        if os.path.lexists(os.path.join(root, ".git")):
            dirs[:] = []
            continue
        if files or any(is_link(os.path.join(root, d)) for d in dirs):
            return True
        dirs[:] = [d for d in dirs if d.lower() not in DISPOSABLE]
    return bool(failed)


def hash_tree(path):
    """Hash everything in a folder. Returns ({file: ids}, how many could not be read)."""
    hashes, failed = {}, []
    for root, dirs, files in os.walk(path, onerror=failed.append):
        dirs[:] = [d for d in dirs if d.lower() not in DISPOSABLE and d != ".git"
                   and not is_link(os.path.join(root, d))
                   and not os.path.exists(os.path.join(root, d, ".git"))]
        for f in files:
            if f == ".git" or f.lower() in DISPOSABLE:
                continue
            full = os.path.join(root, f)
            ids = blob_ids(full)
            if ids is None:
                failed.append(full)
            else:
                hashes[os.path.relpath(full, path)] = sorted(ids)
    return hashes, len(failed)


def on_github(stores, wanted):
    """Which wanted blob ids are reachable from a live GitHub branch or tag, and where."""
    where = defaultdict(set)
    done = set()
    for s in stores:
        sig = (s["key"], tuple(s["tips"]))
        if not s["tips"] or sig in done or s["remote"] in ("gone", "none"):
            continue
        done.add(sig)
        cmd = ["git", "--no-optional-locks", "-C", s["sample"], "rev-list", "--objects", "--stdin"]
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, env=ENV)
            p.stdin.write(("\n".join(s["tips"]) + "\n").encode())
            p.stdin.close()
            for line in p.stdout:
                sha = line[:40].decode("ascii", "replace")
                if sha in wanted:
                    where[sha].add(s["key"])
            p.wait()
        except OSError:
            continue
    return where


# ---------------------------------------------------------------- verdicts

def split_unique(hashes, where):
    unique = [r for r, ids in hashes.items() if not any(i in where for i in ids)]
    homes = defaultdict(int)
    for ids in hashes.values():
        for k in set().union(*(where.get(i, set()) for i in ids)):
            homes[k] += 1
    return unique, (max(homes, key=homes.get) if homes else "")


def judge_checkout(c, s, where, canonical_path):
    must, look = [], []
    if c["error"]:
        (look if c["kind"] == "worktree" and not c["common"] else must).append(c["error"])
    unique, home = split_unique(c["hashes"], where)
    c["unique_files"], c["matches"] = unique, home
    if unique:
        must.append(f"{len(unique)} file(s) whose contents are not on GitHub")
    known = len(c["hashes"]) - len(unique)
    if known and c["dirty"]:
        look.append(f"{known} changed file(s), all already on GitHub in some version")
    if c["deleted"]:
        look.append(f"{c['deleted']} tracked file(s) deleted but not committed")
    if c["unread"]:
        look.append(f"{c['unread']} file(s) not checked (cloud-only, unreadable or very large)")
    if c["hidden"]:
        look.append(f"{c['hidden']} file(s) Git was told to ignore changes in")
    if c["in_progress"]:
        must.append(f"{c['in_progress']} left unfinished")
    if c["ignored"]:
        look.append(f"{len(c['ignored'])} git-ignored item(s) that exist only here: "
                    + ", ".join(c["ignored"][:3]))
    if s:
        if s["error"] and s["error"] != c["error"]:
            must.append(s["error"])
        if s["remote"] == "none":
            must.append("no origin, so this is the only copy")
        elif s["remote"] == "gone":
            must.append("GitHub repo is gone, renamed, or not visible to this login")
        elif s["remote"] == "unreachable":
            look.append("could not reach GitHub to verify")
        elif s["remote"] == "not checked":
            look.append("offline run, GitHub not verified")
        if s["missing_tips"]:
            look.append(f"{s['missing_tips']} GitHub branch(es) not fetched; rerun with --fetch")
        if s["remote"] not in ("none", "gone"):
            mine = s["branches"] if c["kind"] != "worktree" else \
                [b for b in s["branches"] if b["name"] == c["branch"]]
            lost = [b for b in mine if b["ahead"] and b["status"] == RESCUE]
            likely = [b for b in mine if b["ahead"] and b["status"] == REVIEW]
            if lost:
                must.append(f"{len(lost)} branch(es) with work GitHub lacks: "
                            + ", ".join(f"{b['name']} (+{b['ahead']})" for b in lost[:4]))
            if likely:
                look.append(f"{len(likely)} branch(es) not merged as such, but every file is on GitHub: "
                            + ", ".join(b["name"] for b in likely[:4]))
        if c["branch"] == "(detached)" and c["head"]:
            d = local_only(c["path"], c["head"], s["tips"])
            if d["ahead"] and s["remote"] not in ("none", "gone"):
                must.append(f"detached HEAD with {d['ahead']} commit(s) on no GitHub branch")
        if c["kind"] != "worktree":
            if s["stashes"]:
                must.append(f"{s['stashes']} stash(es)")
            if s["linked"]:
                look.append(f"{s['linked']} linked worktree(s) depend on this clone")
            if s["dead"]:
                look.append(f"{s['dead']} dead worktree registration(s)")
            if s["lost_commits"] is None:
                look.append("undo history could not be checked")
            else:
                gone = [b for b in s["lost_blobs"] if b not in where]
                if s["lost_commits"] or gone:
                    look.append(f"undo history only: {s['lost_commits']} commit(s) and "
                                f"{len(gone)} file version(s) on no branch")
    if c["kind"] == "submodule":
        verdict = RESCUE if must else KEEP
        look.insert(0, "owned by its parent repo")
    elif must:
        verdict = RESCUE
    elif canonical_path:
        verdict = KEEP
    else:
        verdict = REVIEW if look else RETIRE
    c["verdict"], c["why"] = verdict, "; ".join(must + look) or "clean, everything is on GitHub"
    return c


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    ap = argparse.ArgumentParser(description="Read-only sweep for Git loose ends.")
    ap.add_argument("--scan", nargs="*", default=[], help="extra folders or drives to scan")
    ap.add_argument("--only", nargs="*", help="scan just these folders")
    ap.add_argument("--canonical", help="the one folder where clones belong")
    ap.add_argument("--fetch", action="store_true", help="refresh origin refs first (no prune)")
    ap.add_argument("--offline", action="store_true", help="do not contact GitHub")
    ap.add_argument("--no-sizes", dest="sizes", action="store_false", help="skip folder sizes")
    ap.add_argument("--out", help="report folder (default: repo-sweep in your home folder)")
    ap.add_argument("--combine", nargs="+", help="merge sweep.json files from several computers")
    ap.add_argument("--into", nargs="+", default=[], metavar="OLD=NEW",
                    help="with --combine: count a retired repo under the one that absorbed it")
    args = ap.parse_args()
    if args.offline and args.fetch:
        ap.error("--offline and --fetch do not go together")
    if any("=" not in pair for pair in args.into):
        ap.error("--into needs OLD=NEW, for example owner/old=owner/new")
    if args.combine:
        return combine(args)

    home = str(Path.home())
    okh = [p for p in (os.path.join(home, "OKH-Local"), "/Volumes/OKH-Local") if os.path.isdir(p)]
    canonical = args.canonical or next(
        (os.path.join(p, "04_GitHub_Mirrors") for p in okh
         if os.path.isdir(os.path.join(p, "04_GitHub_Mirrors"))), None)
    cloud = os.path.join(home, "Library", "CloudStorage")      # OneDrive on a Mac
    roots = args.only or [home, *okh, *([cloud] if os.path.isdir(cloud) else []), *args.scan]
    if canonical and not any(inside(canonical, r) for r in roots):
        roots.append(canonical)
    host = platform.node().split(".")[0] or "computer"
    print(f"Computer:  {host}\nCanonical: {canonical or 'not found, pass --canonical'}")

    found, stray_paths, denied = discover(roots, canonical)
    if denied:
        print(f"  {len(denied)} folder(s) could not be opened and are listed in the report")
    print(f"  {len(found)} checkouts and {len(stray_paths)} folders without Git found")
    with ThreadPoolExecutor(8) as pool:
        checkouts = list(pool.map(lambda kv: inspect_checkout(*kv, args), found.items()))

        # Follow worktree registrations to checkouts the walk did not reach.
        by_common = defaultdict(list)
        for c in checkouts:
            if c["common"]:
                by_common[c["common"]].append(c)
        known, extra, dead = {norm(c["path"]) for c in checkouts}, {}, defaultdict(list)
        for common, group in by_common.items():
            _, out, _ = git(group[0]["path"], "worktree", "list", "--porcelain")
            for p in re.findall(r"^worktree (.+)$", out, re.M)[1:]:
                if not os.path.isdir(p):
                    dead[common].append(p)
                elif norm(p) not in known:
                    extra[p] = "link"
        for c in pool.map(lambda kv: inspect_checkout(*kv, args), extra.items()):
            checkouts.append(c)
            by_common[c["common"]].append(c)

        print(f"  comparing {len(by_common)} repositories with GitHub", flush=True)
        jobs = [(k, next((c for c in g if c["kind"] != "worktree"), g[0])["path"])
                for k, g in by_common.items() if k]
        stores = {s["common"]: s for s in
                  pool.map(lambda j: inspect_store(j[0], j[1], args), jobs)}
        strays = []
        for path, (hashes, unread) in zip(stray_paths, pool.map(hash_tree, stray_paths)):
            strays.append({"path": path, "kind": "stray", "hashes": hashes, "unread": unread,
                           "size": folder_size(path) if args.sizes else 0})

    for k, s in stores.items():
        s["linked"] = sum(c["kind"] == "worktree" for c in by_common[k])
        s["dead_paths"] = dead[k]
        s["dead"] = len(dead[k])

    wanted = {i for x in checkouts + strays for ids in x["hashes"].values() for i in ids}
    wanted |= {i for s in stores.values() for b in s["branches"] for i in b["blobs"] or []}
    wanted |= {i for s in stores.values() for i in s["lost_blobs"] or []}
    print(f"  checking {len(wanted)} file versions against GitHub history", flush=True)
    where = on_github(stores.values(), wanted)

    for s in stores.values():
        for b in s["branches"]:
            missing = None if b["blobs"] is None else sum(i not in where for i in b["blobs"])
            b["missing"] = missing
            b["status"] = KEEP if not b["ahead"] else REVIEW if missing == 0 else RESCUE

    # One canonical home per repo: prefer the clone already in the canonical folder.
    homes = {}
    for c in sorted(checkouts, key=lambda c: len(c["path"])):
        s = stores.get(c["common"])
        if canonical and c["kind"] == "clone" and s and s["key"] and \
                norm(os.path.dirname(c["path"])) == norm(canonical):
            homes.setdefault(s["key"], c["path"])
    rows = []
    for c in checkouts:
        s = stores.get(c["common"])
        key = s["key"] if s else ""
        judge_checkout(c, s, where, homes.get(key) == c["path"])
        if c["verdict"] == RETIRE and c["kind"] == "clone" and key not in homes:
            c["verdict"], c["why"] = REVIEW, "only clone on this computer: move or re-clone it into the canonical folder"
        nested = [x for x in checkouts if x is not c and x["kind"] != "submodule"
                  and inside(x["path"], c["path"])]
        if nested and c["verdict"] == RETIRE:
            c["verdict"] = REVIEW
            c["why"] = f"clean itself, but has {len(nested)} other checkout(s) nested inside"
        rows.append(dict(verdict=c["verdict"], kind=c["kind"], repo=key or c["matches"],
                         path=c["path"], branch=c["branch"], last_commit=c["last_commit"],
                         size_mb=round(c["size"] / 1048576, 1), why=c["why"],
                         canonical=homes.get(key, ""), unique_files=c["unique_files"],
                         ignored=c["ignored"], origin=s["origin"] if s else ""))
    names = defaultdict(set)
    for k in {s["key"] for s in stores.values()} - {""}:
        names[k.split("/")[-1]].add(k)
    for x in strays:
        unique, match = split_unique(x["hashes"], where)
        n = len(x["hashes"])
        same_name = names.get(base_name(os.path.basename(x["path"])), set())
        match = match or (next(iter(same_name)) if len(same_name) == 1 else "")
        nested = [c["path"] for c in checkouts if inside(c["path"], x["path"])]
        why, verdict = [], RETIRE
        if unique:
            verdict = RESCUE if match else REVIEW
            why.append(f"{len(unique)} of {n} files are not on GitHub")
        elif n:
            why.append(f"all {n} files are already on GitHub")
        elif not x["unread"]:
            why.append("no files in it")
        if x["unread"]:
            verdict = RESCUE if verdict == RESCUE else REVIEW
            why.append(f"{x['unread']} file(s) not checked (cloud-only, unreadable or very large)")
        if nested:
            verdict = RESCUE if verdict == RESCUE else REVIEW
            why.append(f"has {len(nested)} Git checkout(s) nested inside")
        if unique and not match:
            why.append("matches no repo here, so it may be a new project or not yours")
        rows.append(dict(verdict=verdict, kind="stray", repo=match, path=x["path"], branch="",
                         last_commit="", size_mb=round(x["size"] / 1048576, 1),
                         why="; ".join(why), canonical=homes.get(match, ""),
                         unique_files=unique, ignored=[], origin=""))
    if args.offline:                  # nothing is safe until GitHub itself confirms it
        for r in rows:
            if r["verdict"] == RETIRE:
                r["verdict"], r["why"] = REVIEW, r["why"] + "; offline run, GitHub not verified"
    rows.sort(key=lambda r: (ORDER[r["verdict"]], r["repo"], r["path"]))

    branches = [dict(repo=s["key"] or s["sample"], clone=s["sample"], branch=b["name"],
                     status=b["status"] if s["remote"] not in ("none", "gone") else RESCUE,
                     commits_not_on_github=b["ahead"],
                     file_versions_not_on_github="" if b["missing"] is None else b["missing"],
                     upstream=b["upstream"], upstream_deleted=b["gone"], last_commit=b["date"])
                for s in stores.values() for b in s["branches"]
                if b["ahead"] or b["gone"]]
    branches.sort(key=lambda b: (ORDER[b["status"]], b["repo"], b["branch"]))
    stashes = [dict(repo=s["key"] or s["sample"], clone=s["sample"], stash=x)
               for s in stores.values() for x in s.get("stash_list", [])]
    deadlist = [dict(repo=s["key"] or s["sample"], clone=s["sample"], missing_path=p)
                for s in stores.values() for p in s["dead_paths"]]

    out = Path(args.out or os.path.join(home, "repo-sweep", f"{host}-{dt.date.today()}"))
    out.mkdir(parents=True, exist_ok=True)
    data = dict(computer=host, date=str(dt.date.today()), canonical=canonical or "",
                scanned=roots, github="offline" if args.offline else "live",
                fetched=args.fetch, folders=rows, branches=branches, stashes=stashes,
                dead_worktrees=deadlist, could_not_open=denied)
    (out / "sweep.json").write_text(json.dumps(data, indent=1), encoding="utf-8")
    write_csv(out / "folders.csv", [{**r, "unique_files": " | ".join(r["unique_files"][:50]),
                                     "ignored": " | ".join(r["ignored"][:50])} for r in rows])
    write_csv(out / "branches.csv", branches)
    (out / "SUMMARY.md").write_text(summary(data), encoding="utf-8")
    print("\n" + tally(rows) + f"\nReport: {out}")


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        if rows:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)


def tally(rows):
    lines = []
    for v in (RESCUE, REVIEW, RETIRE, KEEP):
        r = [x for x in rows if x["verdict"] == v]
        lines.append(f"{v:15} {len(r):4} folders  {sum(x['size_mb'] for x in r) / 1024:8.2f} GB")
    return "\n".join(lines)


def summary(d):
    o = [f"# Repo sweep: {d['computer']}, {d['date']}", "", "```", tally(d["folders"]), "```", "",
         f"Canonical folder: `{d['canonical'] or 'not set'}`. GitHub check: {d['github']}"
         f"{', fetched first' if d['fetched'] else ''}. Nothing was changed.", ""]
    notes = {RESCUE: "Holds something GitHub does not have. Save it before touching the folder.",
             REVIEW: "Probably fine, with one thing only you can judge.",
             RETIRE: "Every file and commit is on GitHub. Clear these last."}
    for v, note in notes.items():
        r = [x for x in d["folders"] if x["verdict"] == v]
        if r:
            o += [f"## {v} ({len(r)})", "", note, "", "| Repo | Kind | Folder | Why |", "|---|---|---|---|"]
            o += [f"| {x['repo'] or '?'} | {x['kind']} | `{x['path']}` | {x['why'].replace('|', '/')} |" for x in r]
            o.append("")
    if d["stashes"]:
        o += [f"## Stashes ({len(d['stashes'])})", ""] + [f"- {s['repo']}: {s['stash']}" for s in d["stashes"]] + [""]
    if d["dead_worktrees"]:
        o += [f"## Dead worktree registrations ({len(d['dead_worktrees'])})", ""]
        o += [f"- {w['repo']}: `{w['missing_path']}`" for w in d["dead_worktrees"]] + [""]
    if d["could_not_open"]:
        o += [f"## Folders that could not be opened ({len(d['could_not_open'])})", ""]
        o += [f"- `{p}`" for p in d["could_not_open"]] + [""]
    return "\n".join(o)


def combine(args):
    """One row per destination repo, with the kind of thread it deserves."""
    sweeps = [json.loads(Path(p).read_text(encoding="utf-8")) for p in args.combine]
    into = dict(pair.lower().split("=", 1) for pair in args.into)

    def destination(repo):
        """Follow --into. A bare name matches any owner and keeps that owner."""
        owner, _, short = repo.rpartition("/")
        new = into.get(repo) or into.get(short)
        return repo if not new else new if "/" in new or not owner else f"{owner}/{new}"

    groups = defaultdict(list)
    for i, d in enumerate(sweeps):
        for r in d["folders"]:
            groups[destination(r["repo"]) or "(no matching repo)"].append((i, r))
    lanes = {"1 own thread": 0, "2 quick-fix batch": 1, "3 decide batch": 2, "4 clear-out batch": 3, "5 done": 4}
    rows = []
    for k, items in groups.items():
        rescue = [r for _, r in items if r["verdict"] == RESCUE]
        review = [r for _, r in items if r["verdict"] == REVIEW]
        retire = [r for _, r in items if r["verdict"] == RETIRE]
        lane = ("3 decide batch" if k == "(no matching repo)" else
                "1 own thread" if len(rescue) > 1 else "2 quick-fix batch" if rescue else
                "3 decide batch" if review else "4 clear-out batch" if retire else "5 done")
        row = {"destination": k, "lane": lane, "rescue": len(rescue), "review": len(review),
               "safe to retire": len(retire)}
        for i, d in enumerate(sweeps):
            mine = [r for n, r in items if n == i]
            col = d["computer"] if sum(x["computer"] == d["computer"] for x in sweeps) == 1 \
                else f"{d['computer']} {i + 1}"
            row[f"{col}: canonical clone"] = next((r["canonical"] for r in mine if r["canonical"]), "none")
            row[f"{col}: folders to deal with"] = " | ".join(
                r["path"] for r in mine if r["verdict"] != KEEP)
        rows.append(row)
    rows.sort(key=lambda r: (lanes[r["lane"]], -r["rescue"], r["destination"]))
    out = Path(args.out or ".") / "combined-ledger.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    write_csv(out, rows)
    print(f"{len(rows)} destinations across {len(sweeps)} computers")
    for lane in lanes:
        print(f"  {lane[2:]:18} {sum(r['lane'] == lane for r in rows):4}")
    print(f"Ledger: {out}")


if __name__ == "__main__":
    main()
