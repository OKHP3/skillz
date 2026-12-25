# Assistant directive audit closeout

Date: 2026-12-25
Scope: the December 2026 audit of standing instructions given to several AI assistants, and the skill changes that came out of it. Personal settings, memory and account details are out of scope and are not recorded here.

## Method

Standing instructions pile up in several places, get copied, and then disagree. The audit sorted every directive into the one layer that should hold it, settled the conflicts, and replaced copies with pointers.

| Layer | What belongs there | Test |
|---|---|---|
| Preferences | How the assistant should behave in every conversation | Would this still be right next year, in any project? |
| Memory | Facts that are true now | Could this change without a change in taste? |
| Rules | Actions that are never allowed, or need a yes first | Would a miss cause harm that can't be undone? |
| Project or channel instructions | The purpose and limits of one workspace | Is this wrong anywhere else? |
| Skills | How a repeated job gets done | Are there steps, inputs and checks? |

Steps:

1. List every directive with its source and date, including copies.
2. Assign each one home. Every other place points to it or drops it.
3. Flag stale lines, duplicates and conflicts. A newer explicit statement by the owner beats an older one, and an owner's own words beat any assistant's summary.
4. Bring only the real conflicts to the owner, each with a recommendation.
5. Write one shared core that works in any assistant, then a thin module per tool for what only that tool has.
6. Keep changing facts out of the shared core: hardware, links, IDs, limits and project status. Name the record to look them up in.
7. Apply approved changes, then read each one back where it was meant to land.

## What went wrong, and the check that catches it

| Failure | Check |
|---|---|
| An old preference was enforced after the owner had replaced it | Date every directive, and search for all copies when one changes |
| A rule kept as a memory note worked as a reminder, not a stop | Put prohibitions in the layer that can block the action |
| Scheduled jobs carried a limit that a later rule had tightened | List the scheduled prompts as copies of the rule, and update them in the same pass |
| Pasted copies of a skill family went stale and gave the wrong count | Paste a pointer to the family page, never its contents |
| The first audit missed one drafting skill that held the old wording | Search the whole library for the old phrase, not only the family under discussion |

## Completed

| Item | Evidence |
|---|---|
| MurderBird skills follow the one-standalone-line rule | Pull request #348, merged 2026-12-24 UTC |
| `okhp3-openclaw-linkedin-drop` follows the same rule | Version 0.1.1, this change |
| `okhp3-linkedin-voice` already followed it | Version 2.3.0, no change needed |

## Open items

None in this repository. The Glee-fully brand sheet in `glee-fully-repo-standardizer` keeps its own rule to preserve short lines; that is a separate brand voice and was left alone. No behavioral benchmark was run for the wording changes, so their effect on model output is unmeasured.
