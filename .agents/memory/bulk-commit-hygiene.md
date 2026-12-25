# Bulk commit hygiene

Commit `a6bfd720` (2026-07-21, catalog refresh from a Windows mirror) touched 654 files. Ignoring end-of-line whitespace and blank lines, 39 changed. The rest was line-ending churn. It also carried renamed `.git/index.lock` leftovers from `_to_delete/`.

Before committing a catalog or bulk refresh:

- Compare `git diff --cached --shortstat` with the same command plus `--ignore-space-at-eol --ignore-blank-lines`. A large gap means line-ending churn: stop and normalize.
- Stage named paths. Avoid `git add -A` while scratch or quarantine folders sit in the tree.
- Read `git status --short` for lock files, archives and temp folders, again right before the commit, since a later add can re-stage what you removed.
- Before reporting publication or archive readiness, fetch and check `origin/main`. A saved summary is not current state.
