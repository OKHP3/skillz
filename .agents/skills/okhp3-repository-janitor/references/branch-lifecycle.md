# Branch lifecycle rules

Use these categories after refreshing the remote and checking GitHub pull-request state.

All actions below are proposals during audit. Creating archive refs, merging,
and exact-target deletion require the separate current grants in SKILL.md.
Before remote deletion, require an expected-tip conditional operation; if the
adapter cannot prevent deleting a concurrently advanced branch, do not delete.

| Evidence | Decision | Action |
|---|---|---|
| Dirty checkout, stash, local-only commit, or unreachable commit | Preserve | Do not merge or prune; create or retain a recovery ref and review the content. |
| Branch is not reachable from `origin/main` and has an open PR | Review | Keep the branch and PR. Merge only after its purpose, checks, and target are reviewed. |
| Branch is reachable from `origin/main` and its PR is merged | Prune candidate | Verify it is not a deployment branch, then delete the remote branch and local counterpart in the same recorded batch. |
| Branch is the exact head commit of a PR that was merged into the default branch, by squash or rebase | Prune candidate | Git calls it unmerged, but the work landed. Verify the PR's merge commit is in the default branch, then treat it as the row above. |
| Branch name had a merged PR, but the branch has moved since | Review | The name was reused for new work. An earlier approval to delete it no longer applies. |
| Branch's commits are inside another PR that was merged by squash | Review, then prune candidate | Compare what the combined PR kept before proposing deletion. |
| Branch has a closed, unmerged PR and a newer open/merged branch supersedes the same work | Archive then prune candidate | Preserve a dated local archive ref if needed, document the superseding PR, then remove only after confirmation. |
| Branch has a closed, unmerged PR without a clear successor | Keep for decision | Compare files and commits to `origin/main`; ask whether to revive, archive, or delete. |
| Dependabot branch with an open PR | Review as dependency work | Keep it until the update is merged, closed, or superseded. Never delete solely because it is bot-created. |
| `gh-pages`, deployment, release, or explicitly protected branch | Retain | Do not apply ordinary feature-branch cleanup rules. |

`scripts/audit_branches.py` sorts remote branches with the pull-request rows above
and rechecks an approved list. It knows deployment and release branches only by
name, and it cannot see local checkouts or stashes.

Before any deletion, record the full branch name, its tip SHA, PR number/state, reachability result, and recovery ref. Refresh after the merge or deletion and verify the expected remote state.
