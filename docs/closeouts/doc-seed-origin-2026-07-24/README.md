# Doc-seed prompt: origin record

This is the record of the work that started on July 24, 2026 with one request: a reusable prompt to audit each project and seed or patch its `AGENTS.md` and `CLAUDE.md`. It is historical. Nothing in this folder is an installable skill.

## Files

| File | What it is |
|---|---|
| [project-doc-seed-prompt.v2.md](project-doc-seed-prompt.v2.md) | Last standalone version of the prompt, recovered byte for byte. SHA-256 `6d6a13051ff851fe3b87d6f3107c4672c863fdc89536de56eb1851286466c6ed`. Do not run it as written. |
| [build_tracker.py](build_tracker.py) | Original script for the 8-column tracker workbook. Needs `openpyxl`. Writes `project-doc-audit-tracker.xlsx` to the current folder. |
| [v1 prompt](../audit-project-docs-019f95df/audit-prompt.md) | First version, already in this repository. |

The two files copied here are unchanged originals, punctuation included.

## The defect

The prompt told the agent to write `CLAUDE.md` as a short prose pointer ending "See AGENTS.md for full project instructions." That does not load `AGENTS.md`. When a `CLAUDE.md` exists, Claude Code reads it and not `AGENTS.md` unless a line imports it as `@AGENTS.md`, outside backticks and code blocks. Source: [Claude Code memory documentation](https://code.claude.com/docs/en/memory.md), checked December 24, 2026.

In this repository, commit `392d408d` replaced the single line `@AGENTS.md` with prose. The [earlier closeout](../audit-project-docs-019f95df/README.md) describes that change as expanding the pointer. The diff shows the import line was removed. That the sweep prompt caused this and similar July 24 removals is inferred from the dates and matching wording. Some removals in other repositories are older than the prompt.

## Repair status

23 publicly cloneable OKHP3 repositories were checked on December 24, 2026. Ten had a `CLAUDE.md` with no import. Pull requests were opened for nine. All nine were merged on December 25, 2026, and a rescan that day found the import on each default branch:

| Repository | Pull request |
|---|---|
| skillz | https://github.com/OKHP3/skillz/pull/371 |
| overkill-hill | https://github.com/OKHP3/overkill-hill/pull/362 |
| glee-fullytools | https://github.com/OKHP3/glee-fullytools/pull/157 |
| infusing-a-soul | https://github.com/OKHP3/infusing-a-soul/pull/27 |
| mermaid-diagram-bpmn | https://github.com/OKHP3/mermaid-diagram-bpmn/pull/142 |
| abrahamic-reference-engine | https://github.com/OKHP3/abrahamic-reference-engine/pull/39 |
| askjamie | https://github.com/OKHP3/askjamie/pull/142 |
| askjamie-foundry | https://github.com/OKHP3/askjamie-foundry/pull/270 |
| skillz-shield | https://github.com/OKHP3/skillz-shield/pull/71 |

The tenth, `murderbird-uncaged`, is held: its `CLAUDE.md` requires explicit owner authorization before anyone creates a branch or pull request.

## Known gaps in the packaged skill

The prompt was later packaged as an account skill, `project-doc-audit`, which is not part of this catalog. A portable version, `okhp3-project-doc-audit`, is proposed in [pull request 385](https://github.com/OKHP3/skillz/pull/385). It already covered gaps 1 and 5 and part of 3. Commit `13289f1` on that branch added 2, 4 and the rest of 3. It was not merged when this was written.

| # | Gap | Proposed change |
|---|---|---|
| 1 | The `CLAUDE.md` instruction produces a pointer with no import. | Require `@AGENTS.md` as the first line, keep any Claude-specific notes below it, and never replace an existing import with prose. |
| 2 | Section 2 offers `CLEAR` or `AMBIGUOUS`. Section 6 offers `CLEAR` or `NEEDS INPUT`. | Use `CLEAR` or `NEEDS INPUT` in both, with the question that would resolve it. |
| 3 | A correct short `CLAUDE.md` fails the "under about 15 substantive lines, no build commands" test. | Apply those checks to `AGENTS.md`. A short `CLAUDE.md` with the import is solid. One that only mentions `AGENTS.md` is weak. |
| 4 | Tracker status values exist only in the workbook dropdown. | List them in the skill: `created`, `patched`, `ok`, `missing-unaddressed`. |
| 5 | The standalone v2 prompt has a 7-column tracker row. The skill and workbook have 8. | Already fixed in the skill. Use the skill, or add `Local path` as the second column. |

The workbook's clarity dropdown still includes `AMBIGUOUS`. Drop it if change 2 is adopted.
