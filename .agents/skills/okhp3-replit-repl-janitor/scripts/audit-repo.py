#!/usr/bin/env python3
"""Read-only-by-default audit for one Replit Git checkout.

Reports local branch facts, naming violations, and nested detritus folders as
JSON. The script never deletes, renames, prunes, merges, or force-pushes.
Network fetch is opt-in with --fetch and still never prunes. Its pre-delete
check only emits deletion commands for an unprotected branch whose reviewed
local and remote tips match their freshly read tips, and whose commits are
already in the remote-tracking base and in the current checkout. Anything else
is held for the owner.

The canonical .agents/skills copy and this shipped replit mirror intentionally
share the complete deletion-safety and hosted-evidence implementation. Package
metadata and evaluation records may diverge outside this runtime boundary.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Mapping, NamedTuple


ROOT_GOVERNANCE_FILES = {
    "README.md", "LICENSE", "CHANGELOG.md", "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md", "SECURITY.md", "AGENTS.md", "CLAUDE.md",
    "SKILL.md", "ROADMAP.md", "NOTICE",
}
TOOL_REQUIRED_PATTERNS = re.compile(
    r"^(package(-lock)?\.json|pnpm-lock\.yaml|pnpm-workspace\.yaml|"
    r"tsconfig.*\.json|vite\.config\.\w+|\.gitignore|\.replit|"
    r"\.replitignore|\.npmrc|\.prettierrc.*|Makefile|CNAME|Dockerfile|"
    r"\.env.*|Pipfile.*|requirements.*\.txt|go\.(mod|sum)|Gemfile.*|"
    r"Cargo\.(toml|lock))$"
)
WEB_STANDARD_FILES = {
    "humans.txt", "robots.txt", "llms.txt", "404.html", "_headers",
    "favicon.ico", "favicon.svg", "site.webmanifest", "sitemap.xml",
    "manifest.json",
}
DETRITUS_FOLDER_NAMES = {
    "attached_assets", "attached-assets", "_unused", "unused",
    "_drafts", "_scratch", "_old", "tmp", "temp",
}
IGNORED_DIRS = {
    ".git", "node_modules", ".cache", ".local", ".config", ".pythonlibs",
    ".upm", "dist", "build", ".next", ".vite", "__pycache__",
}
KEBAB_OK = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REPLIT_BRANCH_PATTERNS = re.compile(r"^(subrepl-|replit-agent$|agent/)")


class AuditError(RuntimeError):
    """A Git or repository precondition failed."""


def run(args: list[str], cwd: Path) -> str:
    result = subprocess.run(args, cwd=cwd, capture_output=True, text=True)
    if result.returncode:
        command = " ".join(args)
        detail = result.stderr.strip() or result.stdout.strip() or "no output"
        raise AuditError(f"`{command}` failed ({result.returncode}): {detail}")
    return result.stdout.strip()


def ensure_repository(root: Path) -> None:
    if not root.is_dir():
        raise AuditError(f"repository root does not exist: {root}")
    inside = run(["git", "rev-parse", "--is-inside-work-tree"], root)
    if inside != "true":
        raise AuditError(f"not inside a Git work tree: {root}")


def ensure_base(root: Path, base: str) -> None:
    run(["git", "rev-parse", "--verify", f"{base}^{{commit}}"], root)


def try_git(root: Path, *args: str) -> str:
    """Return the output of a read-only Git query, or "" when it fails."""
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ""


class BaseRef(NamedTuple):
    """The ref that merges are measured against, and the names it protects."""

    ref: str | None  # None: no trustworthy base ref could be determined
    remote: str | None
    names: frozenset[str]


def resolve_base(root: Path, base: str, remote: str | None = None) -> BaseRef:
    """Resolve a base to its remote-tracking ref.

    A local base branch stands for its upstream, or for the branch of the same
    name on ``remote``, because work merged only into an unpushed local branch
    is not safe yet. The local ref itself is used only when the repository has
    no remote. A commit, tag, or expression such as ``main~0`` names no branch.
    """
    ensure_base(root, base)
    remotes = run(["git", "remote"], root).splitlines()
    ref = try_git(root, "rev-parse", "--symbolic-full-name", base)
    names: set[str] = set()
    if ref.startswith("refs/heads/"):
        name = ref.removeprefix("refs/heads/")
        names.add(name)
        if not remotes:
            return BaseRef(ref, None, frozenset(names))
        if remote is None:
            remote = "origin" if "origin" in remotes else remotes[0]
        ref = (
            try_git(root, "for-each-ref", "--format=%(upstream)", ref)
            or f"refs/remotes/{remote}/{name}"
        )
    # The longest match wins, because a remote name may contain a slash.
    for candidate in sorted(remotes, key=len, reverse=True):
        prefix = f"refs/remotes/{candidate}/"
        if ref.startswith(prefix) and ref != f"{prefix}HEAD":
            names.add(ref.removeprefix(prefix))
            if try_git(root, "rev-parse", "--verify", f"{ref}^{{commit}}"):
                return BaseRef(ref, candidate, frozenset(names))
    return BaseRef(None, None, frozenset(names))


def remote_default_branch(root: Path, remote: str) -> str | None:
    """Ask the remote for its default branch; None when it does not say."""
    for line in try_git(root, "ls-remote", "--symref", remote, "HEAD").splitlines():
        target, _, name = line.partition("\t")
        if name == "HEAD" and target.startswith("ref: refs/heads/"):
            return target.removeprefix("ref: refs/heads/")
    return None


def tracked_default_branches(root: Path) -> dict[str, str]:
    """Map each remote to the default branch recorded locally, or to ""."""
    defaults = {}
    for remote in run(["git", "remote"], root).splitlines():
        ref = try_git(root, "symbolic-ref", "--quiet", f"refs/remotes/{remote}/HEAD")
        defaults[remote] = ref.removeprefix(f"refs/remotes/{remote}/")
    return defaults


def read_remote_branch(root: Path, remote: str, branch: str) -> tuple[str, bool]:
    """Read a branch from the remote itself: its SHA, and whether it is a symref.

    The SHA is "" when the remote has no such branch.
    """
    ref = f"refs/heads/{branch}"
    sha, symref = "", False
    for line in run(["git", "ls-remote", "--symref", remote, ref], root).splitlines():
        value, _, name = line.partition("\t")
        if name == ref and value.startswith("ref: "):
            symref = True
        elif name == ref:
            sha = value
    return sha, symref


def live_base_hold(root: Path, base: BaseRef) -> str | None:
    """Explain why the tracking ref cannot stand for the base, or return None.

    The tracking ref only records the last fetch. The remote may since have
    deleted or rewound the base, and the branch may hold the last copy.
    """
    if not base.ref or not base.remote:
        return None  # unmerged_reason holds a base with no remote-tracking ref.
    name = base.ref.removeprefix(f"refs/remotes/{base.remote}/")
    sha, symref = read_remote_branch(root, base.remote, name)
    if not sha:
        return f"base branch {name} no longer exists on {base.remote}"
    if symref:
        return f"base branch {name} is a symbolic ref on {base.remote}"
    if sha != run(["git", "rev-parse", "--verify", f"{base.ref}^{{commit}}"], root):
        return f"base branch {name} moved on {base.remote}; fetch without pruning and check again"
    return None


def push_target_hold(root: Path, remote: str) -> str | None:
    """Explain why a push would not go to the repository that was read."""
    fetch = try_git(root, "remote", "get-url", "--all", remote).splitlines()
    push = try_git(root, "remote", "get-url", "--push", "--all", remote).splitlines()
    # Git reads from the first URL only, but pushes to every push URL.
    if not fetch or push != fetch[:1]:
        return f"{remote} pushes to a different URL than it reads from"
    return None


def branches_in_progress(root: Path) -> set[str]:
    """Return branches that a rebase or bisect holds in any worktree.

    Such a worktree has a detached HEAD, so Git does not list the branch as
    checked out, yet finishing the operation writes to it.
    """
    common = root / run(["git", "rev-parse", "--git-common-dir"], root)
    held: set[str] = set()
    for git_dir in [common, *common.glob("worktrees/*")]:
        for name in (
            "rebase-merge/head-name", "rebase-merge/update-refs",
            "rebase-apply/head-name", "BISECT_START",
        ):
            state = git_dir / name
            if state.is_file():
                lines = state.read_text(encoding="utf-8", errors="replace").splitlines()
                held.update(line.strip().removeprefix("refs/heads/") for line in lines)
    return held


def worktree_hold(root: Path, branch: str) -> str | None:
    """Explain how a worktree is using a branch, or return None."""
    if run(
        ["git", "for-each-ref", "--format=%(worktreepath)", f"refs/heads/{branch}"],
        root,
    ):
        return "branch is checked out"
    if branch in branches_in_progress(root):
        return "branch is in a rebase or bisect"
    return None


def protection_reason(root: Path, branch: str, base_names: Iterable[str]) -> str | None:
    """Explain why a branch may never be deleted, or return None."""
    if branch == "main":
        return "protected main branch"
    if branch in base_names:
        return "branch is the base branch"
    return worktree_hold(root, branch)


def is_ancestor(root: Path, commit: str, target: str) -> bool:
    args = ["git", "merge-base", "--is-ancestor", commit, target]
    result = subprocess.run(args, cwd=root, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        raise AuditError(f"`{' '.join(args)}` failed: {result.stderr.strip()}")
    return result.returncode == 0


def unmerged_reason(
    root: Path, branch: str, head: str, remote_head: str, remote: str, base: BaseRef,
) -> str | None:
    """Explain why a branch is not proven merged, or return None."""
    if not base.ref or not base.remote:
        return (
            "the base is not a remote-tracking branch, so a merge into the "
            "remote cannot be proven; pass one such as origin/main"
        )
    if not try_git(root, "symbolic-ref", "--quiet", "HEAD"):
        return "HEAD is detached; identify the active work first"
    if not is_ancestor(root, head, base.ref):
        return (
            f"branch commits are not in {base.ref}, for example after a squash "
            "merge or an unpushed merge; the owner must decide"
        )
    if not try_git(root, "rev-parse", "--verify", f"{remote_head}^{{commit}}"):
        return "remote branch tip is not available locally; fetch and review it"
    if not is_ancestor(root, remote_head, base.ref):
        return f"remote branch commits are not in {base.ref}; the owner must decide"
    # `git branch -d` compares with the upstream while it exists, else with HEAD.
    # Deleting the remote branch first also removes its own tracking ref.
    upstream = try_git(
        root, "for-each-ref", "--format=%(upstream)", f"refs/heads/{branch}"
    )
    targets = ["HEAD"]
    if upstream != f"refs/remotes/{remote}/{branch}" and try_git(
        root, "rev-parse", "--verify", f"{upstream}^{{commit}}"
    ):
        targets.append(upstream)
    for target in targets:
        if not is_ancestor(root, head, target):
            return (
                f"branch commits are not in {target}, so `git branch -d` would "
                "refuse after the remote branch is gone; update it first"
            )
    return None


def prepare_branch_deletion(
    root: Path,
    branch: str,
    reviewed_head: str,
    *,
    base: str = "origin/main",
    remote: str = "origin",
    reviewed_remote_head: str | None = None,
) -> dict[str, object]:
    """Refresh a branch tip and prepare, but never execute, its deletion.

    The reviewed SHAs are the approval boundary.  The remote tip is read
    directly from the configured remote rather than from a possibly stale
    remote-tracking ref.  A changed local or remote tip produces a review hold
    with no deletion commands; a missing branch or other Git failure raises
    visibly.  The main and base branches, the remote's default branch, and any
    branch in use by a worktree are always kept.  Both tips must be in the
    remote-tracking base, so a merge that exists only in a local branch does
    not count, and a squash merge is held for the owner.  The base is read from
    its remote too, and a base that was deleted or moved since the last fetch
    holds the branch.  So does a remote branch that is a symbolic ref, or a
    remote whose push URLs differ from the URL it reads.  The local tip must
    also be in the current checkout, or `git branch -d` would refuse it after
    the remote branch is already gone.  The returned commands preserve the
    required remote-first order.
    """
    if not branch:
        raise AuditError("branch is required for the pre-delete check")
    if not reviewed_head:
        raise AuditError("reviewed branch head is required for the pre-delete check")
    if not remote:
        raise AuditError("remote is required for the pre-delete check")
    reviewed_remote_head = reviewed_remote_head or reviewed_head
    resolved_base = resolve_base(root, base, remote)

    current_head = run(
        ["git", "rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}"],
        root,
    )
    current_remote_head, remote_symref = read_remote_branch(root, remote, branch)
    if not current_remote_head:
        raise AuditError(
            "git ls-remote could not read the exact remote branch tip for "
            f"{remote}/{branch}"
        )
    result: dict[str, object] = {
        "branch": branch,
        "reviewed_head": reviewed_head,
        "current_head": current_head,
        "remote": remote,
        "reviewed_remote_head": reviewed_remote_head,
        "current_remote_head": current_remote_head,
    }
    if current_head != reviewed_head:
        result.update({
            "bucket": "review",
            "reason": "branch tip changed since review",
            "deletion_commands": [],
        })
        return result
    if current_remote_head != reviewed_remote_head:
        result.update({
            "bucket": "review",
            "reason": "remote branch tip changed since review",
            "deletion_commands": [],
        })
        return result
    protected = protection_reason(root, branch, resolved_base.names)
    default_branch = remote_default_branch(root, remote)
    if not protected and branch == default_branch:
        protected = f"branch is the default branch of {remote}"
    if protected:
        result.update({
            "bucket": "keep",
            "reason": protected,
            "deletion_commands": [],
        })
        return result
    if not default_branch:
        hold = f"could not determine the default branch of {remote}"
    elif remote_symref:
        # A push that deletes a symbolic ref deletes the branch it points to.
        hold = f"branch is a symbolic ref on {remote}"
    else:
        hold = (
            push_target_hold(root, remote)
            or live_base_hold(root, resolved_base)
            or unmerged_reason(
                root, branch, current_head, current_remote_head, remote, resolved_base,
            )
        )
    if hold:
        result.update({
            "bucket": "review",
            "reason": hold,
            "deletion_commands": [],
        })
        return result

    result.update({
        "bucket": "delete",
        "reason": (
            "local and remote branch tips match reviewed heads and are in "
            f"{resolved_base.ref}"
        ),
        "deletion_commands": [
            # A tag may share the short name.
            ["git", "push", remote, "--delete", f"refs/heads/{branch}"],
            ["git", "branch", "-d", "--", branch],
        ],
    })
    return result


_HOSTED_PR_NOT_CHECKED = object()


def hosted_lookup_status(hosted_pr: Mapping[str, object]) -> str:
    """Normalize caller-supplied lookup state without echoing arbitrary text."""
    raw = hosted_pr.get("lookup_status", hosted_pr.get("lookup", "available"))
    if isinstance(raw, str) and raw in {"available", "not_found", "unknown", "failed"}:
        return raw
    return "unknown"


def classify_branch_for_cleanup(
    branch: dict[str, object],
    *,
    expected_head: str | None = None,
    hosted_pr: dict[str, object] | None | object = _HOSTED_PR_NOT_CHECKED,
) -> dict[str, str]:
    """Classify a branch without treating incomplete evidence as disposable.

    ``hosted_pr`` is deliberately supplied by the caller after a separate
    pull-request lookup.  The supported evidence keys are ``state`` (``open``
    or ``closed``), ``merged``, ``head_sha``, and
    ``merge_commit_reachable``.  Passing ``None`` records an unavailable
    lookup; a lookup status of ``unknown`` or ``failed`` is also incomplete
    evidence.  Each holds the branch for review rather than inferring that it
    can be deleted.  Omitting ``hosted_pr`` retains local-only classification
    for callers that have not requested a hosted lookup.

    ``delete`` always needs ``merged_into_base``, because a squash merge leaves
    the branch commits out of the base, and an explicit false
    ``is_remote_default``; a missing value is unknown and holds the branch.
    """
    name = str(branch.get("branch", ""))
    if branch.get("is_current") or branch.get("is_base") or name == "main":
        return {"bucket": "keep", "reason": "current, base, or protected main branch"}
    if branch.get("is_remote_default"):
        return {"bucket": "keep", "reason": "default branch of a remote"}
    if branch.get("held_reason"):
        return {"bucket": "keep", "reason": str(branch["held_reason"])}

    head_sha = str(branch.get("head_sha", ""))
    if not head_sha:
        return {"bucket": "review", "reason": "branch tip is unavailable"}
    if expected_head and head_sha != expected_head:
        return {"bucket": "review", "reason": "branch tip changed since review"}

    if hosted_pr is None:
        return {
            "bucket": "review",
            "reason": "hosted pull-request lookup is unavailable; hosted evidence is missing",
        }

    if hosted_pr is not _HOSTED_PR_NOT_CHECKED:
        lookup_status = hosted_lookup_status(hosted_pr)
        if lookup_status != "available":
            return {
                "bucket": "review",
                "reason": (
                    f"hosted pull-request lookup is {lookup_status}; "
                    "hosted evidence is missing"
                ),
            }

        hosted_head = hosted_pr.get("head_sha")
        if hosted_head != head_sha:
            reason = (
                "hosted PR head does not match branch tip"
                if hosted_head
                else "hosted PR head is unavailable"
            )
            return {"bucket": "review", "reason": reason}

        state = hosted_pr.get("state")
        merged = hosted_pr.get("merged") is True
        if state == "open":
            return {"bucket": "keep", "reason": "open pull request"}
        if state == "closed" and not merged:
            return {"bucket": "review", "reason": "closed pull request was not merged"}
        if merged and hosted_pr.get("merge_commit_reachable") is not True:
            return {"bucket": "review", "reason": "merged commit is not reachable from the base"}
        if state not in {"closed", "merged"}:
            return {
                "bucket": "review",
                "reason": "hosted pull-request state is unknown; hosted evidence is missing",
            }
        if merged and not branch.get("merged_into_base"):
            return {
                "bucket": "review",
                "reason": (
                    "merged pull request, but the branch commits are not in the base, "
                    "for example after a squash merge; the owner must decide"
                ),
            }

    if branch.get("merged_into_base"):
        if branch.get("is_remote_default") is not False:
            return {
                "bucket": "review",
                "reason": (
                    "the remote default branch is unknown; "
                    "run `git remote set-head <remote> --auto`"
                ),
            }
        return {"bucket": "delete", "reason": "branch tip is reachable from the base"}
    return {"bucket": "review", "reason": "branch has not been proven disposable"}


def hosted_lookup_summary(
    hosted_pr: dict[str, object] | None,
) -> dict[str, object]:
    """Return a bounded status, never a caller-supplied diagnostic string."""
    if hosted_pr is None:
        return {"status": "unavailable"}

    return {"status": hosted_lookup_status(hosted_pr)}


def audit_branches(
    root: Path,
    base: str,
    *,
    hosted_prs: Mapping[str, dict[str, object] | None] | None = None,
) -> tuple[list[dict[str, object]], str]:
    """Collect branch facts and, when supplied, hosted cleanup evidence.

    ``hosted_prs`` is an explicit lookup result keyed by local branch name.
    Supplying it means every non-protected branch is classified with hosted
    evidence; an omitted branch is treated as an unavailable lookup.  Leaving
    it unset preserves the local-only audit for callers that have not made
    hosted lookups.
    """
    current = run(["git", "branch", "--show-current"], root)
    branches = run(
        ["git", "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads/"],
        root,
    ).splitlines()
    resolved_base = resolve_base(root, base)
    merged = set(
        run(
            [
                "git", "for-each-ref", "--merged", resolved_base.ref,
                "--format=%(refname:lstrip=2)", "refs/heads/",
            ],
            root,
        ).splitlines()
    ) if resolved_base.ref else set()
    defaults = tracked_default_branches(root)
    ledger: list[dict[str, object]] = []
    for branch in branches:
        if not branch:
            continue
        last = run(
            ["git", "log", "-1", "--format=%ci%x00%an%x00%s", f"refs/heads/{branch}"],
            root,
        )
        head_sha = run(["git", "rev-parse", f"refs/heads/{branch}"], root)
        date, author, subject = (last.split("\0", 2) + ["", "", ""])[:3]
        item: dict[str, object] = {
            "branch": branch,
            "is_current": bool(current) and branch == current,
            "is_base": branch in resolved_base.names,
            # None means unknown: the base names no usable branch.
            "merged_into_base": branch in merged if resolved_base.ref else None,
            # None means that at least one remote records no default branch.
            "is_remote_default": branch in defaults.values() or (
                False if all(defaults.values()) else None
            ),
            "held_reason": worktree_hold(root, branch),
            "head_sha": head_sha,
            "last_commit_date": date,
            "last_commit_author": author,
            "last_commit_subject": subject,
            "replit_generated_pattern": bool(REPLIT_BRANCH_PATTERNS.match(branch)),
        }
        if hosted_prs is not None:
            hosted_pr = hosted_prs.get(branch)
            item["hosted_lookup"] = hosted_lookup_summary(hosted_pr)
            decision = classify_branch_for_cleanup(item, hosted_pr=hosted_pr)
            if not current and decision["bucket"] == "delete":
                decision = {
                    "bucket": "review",
                    "reason": "HEAD is detached; identify the active work first",
                }
            item["bucket"] = decision["bucket"]
            item["reason"] = decision["reason"]
        ledger.append(item)
    return ledger, current


def is_exception(path: Path, root: Path) -> bool:
    name = path.name
    if name in WEB_STANDARD_FILES or TOOL_REQUIRED_PATTERNS.match(name):
        return True
    if path.parent == root and name in ROOT_GOVERNANCE_FILES:
        return True
    if name.startswith("."):
        return True
    if path.suffix.lower() in {".tsx", ".jsx"}:
        return True
    if path.suffix.lower() == ".ts" and re.match(r"^use[A-Z]", path.stem):
        return True
    return False


def iter_visible(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        yield path


def naming_reason(path: Path, root: Path) -> str | None:
    if is_exception(path, root):
        return None
    name = path.name
    stem = path.stem
    if " " in name:
        return "contains spaces"
    if path.suffix and path.suffix != path.suffix.lower():
        return "uppercase extension"
    if "_" in stem:
        return "uses underscores instead of hyphens"
    if re.search(r"[A-Z]", stem) and not stem.isupper():
        return "mixed/camel/Pascal case"
    if stem.isupper():
        return None  # avoid treating established all-caps docs as clear violations
    if not KEBAB_OK.fullmatch(stem):
        return "not kebab-case"
    return None


def audit_naming(root: Path) -> list[dict[str, str]]:
    violations: list[dict[str, str]] = []
    for path in iter_visible(root):
        if path.is_dir():
            continue
        reason = naming_reason(path, root)
        if reason:
            violations.append({
                "path": path.relative_to(root).as_posix(),
                "reason": reason,
            })
    return sorted(violations, key=lambda item: item["path"])


def audit_detritus(root: Path) -> list[dict[str, object]]:
    found: list[dict[str, object]] = []
    for path in iter_visible(root):
        if not path.is_dir() or path.name not in DETRITUS_FOLDER_NAMES:
            continue
        relative = path.relative_to(root).as_posix()
        tracked = run(["git", "ls-files", "--", relative], root)
        found.append({
            "folder": relative,
            "tracked_file_count": len(tracked.splitlines()) if tracked else 0,
        })
    return sorted(found, key=lambda item: str(item["folder"]))


def load_hosted_prs(path: Path) -> dict[str, dict[str, object] | None]:
    """Load explicit hosted lookup results without making any network calls."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AuditError(f"could not read hosted lookup report {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise AuditError(f"hosted lookup report must be a JSON object: {path}")

    hosted_prs: dict[str, dict[str, object] | None] = {}
    for branch, result in payload.items():
        if not isinstance(branch, str):
            raise AuditError(f"hosted lookup branch names must be strings: {path}")
        if result is not None and not isinstance(result, dict):
            raise AuditError(
                f"hosted lookup result for {branch!r} must be an object or null: {path}"
            )
        hosted_prs[branch] = result
    return hosted_prs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--base", default="origin/main")
    parser.add_argument(
        "--check-delete",
        action="store_true",
        help="refresh one branch tip and emit a safe deletion plan; never deletes",
    )
    parser.add_argument(
        "--branch",
        help="exact local branch to check with --check-delete",
    )
    parser.add_argument(
        "--reviewed-head",
        help="branch SHA recorded during review with --check-delete",
    )
    parser.add_argument(
        "--reviewed-remote-head",
        help=(
            "remote branch SHA recorded during review; defaults to "
            "--reviewed-head with --check-delete"
        ),
    )
    parser.add_argument(
        "--remote",
        default="origin",
        help="remote to use in the remote-first deletion plan (default: origin)",
    )
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="fetch all remotes before auditing; never prunes, whatever Git is configured to do",
    )
    parser.add_argument(
        "--hosted-lookups",
        type=Path,
        help=(
            "read a JSON object of branch names to hosted pull-request lookup "
            "results; null means unavailable and no network call is made"
        ),
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()
    try:
        ensure_repository(root)
        if args.fetch:
            run(["git", "fetch", "--all", "--no-prune", "--no-prune-tags"], root)
        if args.check_delete:
            if not args.branch or not args.reviewed_head:
                raise AuditError("--check-delete requires --branch and --reviewed-head")
            print(json.dumps(
                prepare_branch_deletion(
                    root,
                    args.branch,
                    args.reviewed_head,
                    base=args.base,
                    remote=args.remote,
                    reviewed_remote_head=args.reviewed_remote_head,
                ),
                indent=2,
            ))
            return 0
        ensure_base(root, args.base)
        hosted_prs = (
            load_hosted_prs(args.hosted_lookups)
            if args.hosted_lookups is not None
            else None
        )
        branches, current = audit_branches(
            root,
            args.base,
            hosted_prs=hosted_prs,
        )
        report = {
            "root": str(root),
            "base": args.base,
            "base_ref": resolve_base(root, args.base).ref,
            "fetch_performed": args.fetch,
            "current_branch": current or None,
            "detached_head": not bool(current),
            "hosted_lookups_provided": hosted_prs is not None,
            "branches": branches,
            "naming_violations": audit_naming(root),
            "detritus_folders": audit_detritus(root),
        }
        print(json.dumps(report, indent=2))
        return 0
    except (AuditError, OSError) as exc:
        print(json.dumps({"error": str(exc), "root": str(root)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
