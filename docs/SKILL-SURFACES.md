# Skill surfaces: one owner per skill

Reviewed 2026-12-24.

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
| `identical` | Same paths and bytes, plus the same Git modes in committed checks |
| `eol-only` | Same files, differing only in line endings |
| `frontmatter-only` | Only `SKILL.md` differs, and only above the body |
| `divergent` | Any other difference, including added or missing files |

A class describes present equality only. It does not say which copy is better,
which is newer, or whether a difference is intended. A version number is an
identifier, not evidence.

## The check

```bash
# Copies inside this repository only. Runs on every pull request.
node scripts/check-skill-surfaces.mjs --committed --strict

# The whole stack, given local checkouts of the sibling repositories.
node scripts/check-skill-surfaces.mjs --committed \
  --checkout OKHP3/mermaid-theme-builder=../mermaid-theme-builder \
  --checkout OKHP3/mermaid-diagram-bpmn=../mermaid-diagram-bpmn \
  --checkout OKHP3/first-diagram-is-a-liar=../first-diagram-is-a-liar \
  --json validation-reports/skill-surfaces.json

# Tests for the check itself.
node --test scripts/check-skill-surfaces.test.mjs scripts/committed-skill-files.test.mjs
```

Use `--committed` for release and reconciliation checks. By default this reads
`HEAD` from each supplied checkout. Use `--commit owner/repository=<ref>` to
select a different local revision for one repository. This also enables
committed mode for the entire run. The JSON report names the resolved commits.
Git reads the package blobs directly, so line ending conversion, untracked
files and local edits cannot affect the result. Symlinks compare by target
text. The check rejects submodules inside a package. It writes no skill files.

Omit both revision options to preview working files, including local edits.
That preview cannot verify Git modes. In either mode the ledger and baseline
come from the paths on disk.

### Verify one or more mirrors

Add `--verify-mirror` for each copy that must match its owner exactly. A
missing or ambiguous comparison, an unavailable owner or any difference fails
this check, even for a known difference. The usual drift checks still apply.
For example, check a support package against its BPMN source with this command.

```bash
node scripts/check-skill-surfaces.mjs --committed \
  --checkout OKHP3/mermaid-diagram-bpmn=../mermaid-diagram-bpmn \
  --verify-mirror OKHP3/mermaid-diagram-bpmn:.agents/skills/okhp3-elicitation-interviews
```

The path names the copy, relative to its repository. The checker uses the
ledger to find the owner. It never copies or promotes the package.

### The plugin icon

A package's `.claude-plugin/icon.png` stays with its owner. The security scan
reports a package with a picture as incomplete, so the copies here leave it
out, and the comparison and the daily copy ignore that one path. Any other
missing file is still a difference.

### Copy what changed automatically

`.github/workflows/skill-sync.yml` runs every day. It compares the committed
files here with BPMN for Mermaid and Mermaid Theme Builder, replaces each copy
that fell behind its owner with an exact copy, regenerates the catalogs and
keeps one draft pull request up to date. The usual checks, including the
security scan, run on that pull request. It never merges. Set the repository
variable `SKILL_SYNC` to `off` to pause it.

These cases are reported and left for a person:

- The copy here has a higher version than its owner.
- The owner no longer has the skill.
- The package holds a symbolic link or a submodule.
- Someone else added a commit to the automatic pull request.

It does not add a skill that has no copy here yet, and it does not change the
copies in other repositories. Preview a run from local checkouts:

```bash
node scripts/sync-owned-skills.mjs \
  --checkout OKHP3/mermaid-theme-builder=../mermaid-theme-builder \
  --checkout OKHP3/mermaid-diagram-bpmn=../mermaid-diagram-bpmn
```

### Maintain the baseline

[`skill-surfaces.baseline.json`](skill-surfaces.baseline.json) lists the
differences that existed when the check was introduced. The rules:

- A difference recorded in the baseline is tolerated at its current severity.
  Edits within the same class can still change behavior. Use the exact check
  above before promoting a package.
- A difference that is not in the baseline fails the check.
- A recorded difference that becomes more significant fails the check.
- With `--strict`, a recorded difference that no longer exists also fails, so
  the baseline is trimmed in the same change that fixes the drift.
- If a recorded comparison disappears or its owner changes, review the
  package locations and ownership. Removing a package cannot resolve drift.
- The baseline may only shrink. After committing a reviewed reconciliation,
  rerun the comparison with `--committed --write-baseline`. The checker
  refuses to rewrite the baseline on failure and records the measured commits
  automatically. Review the resulting diff before committing it.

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

## Skills installed in Notion

A skill installed in Notion is another copy, and nothing here updates it. The
check above cannot see it. `scripts/check_notion_installs.py` takes an
inventory you export from Notion (`name<TAB>installed-at`) and lists packages
that changed in git since then. Add `--downloads` with the SKILL.md text Notion
returns, saved as `<name>.md`, to list words the installed copy is missing.

It never contacts Notion and writes nothing. It compares the SKILL.md body by
word count, so it misses changed operators, reordered words, description edits
and other package files. A clean result is not proof of a match. Keep the export
outside this repository.

```bash
python3 scripts/check_notion_installs.py ../notion-inventory.tsv \
  --downloads ../notion-downloads --show 5
python3 -m unittest scripts.test_check_notion_installs
```

Replacing an installed copy changes what your assistants load, so review the
list before you upload anything.

## Reconciling a difference

Use `okhp3-skill-promotion`. Inventory every copy, select the source on
evidence, validate it, review public safety, mirror with the bundled script,
then regenerate the baseline. Do not overwrite a divergent copy to make the
check pass, and do not add a baseline entry to hide new drift.

## Limits

- The check does not run a skill, score it, or review its safety.
- Strict mode enforces drift within the supplied scope. Unregistered skills,
  misnamed directories and registry comparisons made while a sibling is
  skipped are inventory warnings. A requested mirror must have the expected
  name and an available owner to pass. Only the full stack run inspects all
  four repositories.
- A copy that has never drifted has no baseline entry. Name required copies
  with `--verify-mirror` to detect their disappearance.
- It sees only the repositories and surfaces listed in the ledger.
- The weekly comparison reads sibling default branches. A difference introduced
  in a sibling repository is reported on the next run, not on that
  repository's pull request.
