# Skill surfaces: one owner per skill

Reviewed 2026-12-23.

A skill package in the OverKill Hill stack can exist in several places at once.
This document names those places, states which copy owns each skill, and
describes the check that keeps the copies from drifting apart unnoticed.

It extends the three-surface model in
[`okhp3-skill-promotion`](../universal/okhp3-skill-promotion/SKILL.md). That
skill governs how one package is promoted. This ledger governs the whole stack
after promotion.

## Surfaces

| Repository | Surface | Path | Role |
|---|---|---|---|
| `OKHP3/skillz` | distribution | every root directory with `FAMILY.md` | Canonical, installable packages |
| `OKHP3/skillz` | support | `.agents/skills/` | Project-local working copies |
| `OKHP3/skillz` | publication | `skills/` | Publication mirror |
| `OKHP3/mermaid-theme-builder` | publication | `skills/` | Canonical for packages that declare this origin |
| `OKHP3/mermaid-diagram-bpmn` | publication | `skills/` | Canonical for packages that declare this origin |
| `OKHP3/first-diagram-is-a-liar` | publication | `skills/` | Publication mirror |
| all three sibling repositories | support | `.agents/skills/` | Project-local working copies |

The machine-readable form is [`skill-surfaces.json`](skill-surfaces.json).

## Owner rule

1. A skill is owned by the repository named in `metadata.origin` of its
   distribution copy here, when that repository is in the ledger and holds the
   package on its owner surface.
2. Otherwise the distribution family in this repository owns it.
3. An entry under `owners` in the ledger overrides both. It is empty today.

Ownership is therefore declared once, in the package frontmatter that already
records origin. Moving a skill to a new owner is a one-line change to that field
followed by a reviewed reconciliation, not a search through four repositories.

Every other copy is compared with the owner and classified:

| Class | Meaning |
|---|---|
| `identical` | Same files, same bytes |
| `eol-only` | Same files, differing only in line endings |
| `frontmatter-only` | Only `SKILL.md` differs, and only above the body |
| `divergent` | Any other difference, including added or missing files |

A class describes present equality only. It does not say which copy is better,
which is newer, or whether a difference is intended. A version number is an
identifier, not evidence.

## The check

```bash
# Copies inside this repository only. Runs on every pull request.
node scripts/check-skill-surfaces.mjs --strict

# The whole stack, given local checkouts of the sibling repositories.
node scripts/check-skill-surfaces.mjs \
  --checkout OKHP3/mermaid-theme-builder=../mermaid-theme-builder \
  --checkout OKHP3/mermaid-diagram-bpmn=../mermaid-diagram-bpmn \
  --checkout OKHP3/first-diagram-is-a-liar=../first-diagram-is-a-liar \
  --json validation-reports/skill-surfaces.json

# Tests for the check itself.
node --test scripts/check-skill-surfaces.test.mjs
```

The check reads committed files and writes nothing to a skill package. It uses
Node built-ins only.

[`skill-surfaces.baseline.json`](skill-surfaces.baseline.json) lists the
differences that existed when the check was introduced. The rules:

- A difference recorded in the baseline is tolerated.
- A difference that is not in the baseline fails the check.
- A recorded difference that becomes more significant fails the check.
- With `--strict`, a recorded difference that no longer exists also fails, so
  the baseline is trimmed in the same change that fixes the drift.
- The baseline may only shrink. Regenerate it with `--write-baseline` after a
  reviewed reconciliation, and pass `--commit owner/repository=<sha>` for each
  inspected repository so the record names what was measured.

A run that cannot see a sibling repository neither clears nor widens drift that
was measured against that repository. Rewriting the baseline from such a run keeps
those entries; an entry is replaced only when both its copy and its recorded
owner were inspected.

`.github/workflows/skill-surface-drift.yml` runs the first command on pull
requests and pushes to `main`. It runs the stack comparison weekly and on
manual dispatch, against the default branch of each sibling repository, and
archives the JSON report.

## Measurement at introduction

Commits: skillz `17e4a13`, mermaid-theme-builder `90ce9db`,
mermaid-diagram-bpmn `3b9eef5`, first-diagram-is-a-liar `6be4f5c`.

| Measure | Count |
|---|---|
| Distinct skill names | 432 |
| Package copies | 696 |
| Copies compared with an owner | 248 |
| Identical | 84 |
| Line endings only | 13 |
| Frontmatter only | 4 |
| Divergent | 147 |
| Packages with no distribution copy here | 15 |
| Directories whose name differs from the package name | 7 |

Three findings need an owner decision and are not changed by this check:

- All eight Mermaid packages that declare `okhp3/mermaid-theme-builder` as
  origin, and all fifteen process-capture packages that declare
  `OKHP3/mermaid-diagram-bpmn`, differ between this repository and their origin.
- `okhp3-bpmn-recoverability-audit` and `okhp3-bpmn-to-process-narrative` exist
  only in `OKHP3/mermaid-diagram-bpmn` and have never been promoted here.
- Seven support directories named `<package> copy` sit beside the package they
  duplicate, one in `OKHP3/mermaid-theme-builder` and six in
  `OKHP3/first-diagram-is-a-liar`.

## Reconciling a difference

Use `okhp3-skill-promotion`. Inventory every copy, select the source on
evidence, validate it, review public safety, mirror with the bundled script,
then regenerate the baseline. Do not overwrite a divergent copy to make the
check pass, and do not add a baseline entry to hide new drift.

## Limits

- The check compares committed bytes. It does not run a skill, score it, or
  review its safety.
- It sees only the repositories and surfaces listed in the ledger.
- The weekly comparison reads sibling default branches. A difference introduced
  in a sibling repository is reported on the next run, not on that
  repository's pull request.
