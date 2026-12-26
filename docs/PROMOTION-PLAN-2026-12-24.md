# Promotion Plan, 2026-12-24

Status: accepted 2026-12-24. The install fix shipped 2026-12-25 (PRs [#382](https://github.com/OKHP3/skillz/pull/382) and [#388](https://github.com/OKHP3/skillz/pull/388)): the default listing now shows 66 skills, including all ten Mermaid skills. Nothing has been posted or submitted to any channel. The findings below describe `main` at `76c5ad5` (2026-12-24), before the fix.

Updates `docs/archive/planning-2026-08/PROMOTION-STRATEGY-2026-08-06.md` and `docs/COMPETITIVE-LANDSCAPE-SCAN-2026-08-06.md`.

## Executive summary

- **The front door is broken.** `npx skills add OKHP3/skillz --list` finds 56 skills and no `okhp3-mermaid-*` skill. The 56 matches the count in `.agents/skills/`. With `--full-depth` it finds 437.
- **Naming the skills works today.** The three-skill command below installed cleanly into an empty folder.
- **The README has no install command.** A search for `skills add`, `plugin marketplace` and install headings found none.
- **The repo is much bigger and only slightly more mature.** 419 distribution skills in 23 families; 335 draftable, 79 skeleton, 5 usable. The 5 are Mermaid core, bpmn, publish, update, repair.
- **The August bar was stricter than the repo's own.** August said wait for Validated. `docs/PUBLISHING.md` asks for worked examples, a validation section, a release tag, and (for the public page) a usable core, bpmn and publish. The trio has those.
- **Traction is small:** 4 stars and 0 forks (page copy of 2026-12-22).
- **Release is stale.** `v0.1.0` is 846 commits behind `main`; the manifest still says `0.0.0-unreleased`.

## Install command (tested 2026-12-24)

```bash
npx skills add OKHP3/skillz --skill okhp3-mermaid-core --skill okhp3-mermaid-bpmn --skill okhp3-mermaid-publish
```

The whole family also lists from `https://github.com/OKHP3/skillz/tree/main/mermaid` (10 skills). Tests ran with telemetry off, so they add nothing to install counts.

## Options

| Option | What it is | Upside | Cost |
|---|---|---|---|
| A. Fix install, soft-launch the BPMN slice | README command, one rendered diagram, new tag, then post | Uses what already works | Trio is Usable, not Validated, and you have to say so |
| B. Hold for Validated (August plan) | Add version-matched evals and a protected holdout first | Strongest claim | Silence while competitors collect users. Core and bpmn have no evals or tests folder; publish has a test script only |
| C. Launch the whole catalog | Lead with "419 skills" | Big number | 414 are below Usable. Your own publishing principle says no |

## Recommendation

**A.** Sell one thing: BPMN-style process diagrams as Mermaid text, installed with one line. Call it Usable. Keep the catalog count out of the headline. Start B in the background and announce Validated as its own milestone.

## Landscape

| Project | Seen | What it means |
|---|---|---|
| [architawr/claude-bpmn-skill](https://github.com/architawr/claude-bpmn-skill) | 19 stars, 4 forks, plugin marketplace install, `evals/` folder | Closest rival. It produces BPMN 2.0 XML; yours is Mermaid text that reads and diffs in Markdown |
| [mattpocock/skills, obra/superpowers, anthropics/skills](https://linkly.ai/skills/top-repos) | About 356k, 343k and 211k stars | Don't compete on volume |
| [Stars are not trust](https://lowsight.cloud/posts/261111003/) | Argues popularity says nothing about safety | Skillz Shield scanning is a talking point. Say what it scans, not that skills are "safe" |
| [OKHP3/mermaid-diagram-bpmn](https://github.com/OKHP3/mermaid-diagram-bpmn) | 9 stars (page copy of 2026-11-08) | Your own better-starred door. Cross-link it |

Star counts come from stored page copies of differing dates. Not rechecked from August: Agents365-ai/mermaid-skill, ComposioHQ and BehiSecc lists, and the open Mermaid BPMN feature requests.

## Where to list, in order

| Channel | Entry rule | When |
|---|---|---|
| [skills.sh](https://www.skills.sh/docs) | No submission. Appears when people install through the CLI; [suspicious skills are hidden and odd install patterns reviewed](https://vercel.com/blog/building-a-self-driving-skills-sh-leaderboard) | Once the README command is up. Never self-install to pad counts |
| [awesomeskills.dev](https://www.awesomeskills.dev/en/submit) | Public repo with SKILL.md; says no moderation queue | With the soft launch |
| [VoltAgent list](https://github.com/VoltAgent/awesome-agent-skills/blob/main/CONTRIBUTING.md) | Real community usage, no brand-new skills, description of 10 words or fewer | After outside users exist |
| [travisvn list](https://github.com/vawe-hq/awesome-agent-skills-directories) (rule as reported by this index) | 10 stars minimum; AI help must be disclosed | At 10 stars |
| [heilcheng list](https://github.com/heilcheng/awesome-agent-skills) (rule from a partial read, confirm) | 20 stars, older than 14 days | At 20 stars |

## Stars, followers, interaction

1. README top: one rendered BPMN diagram, the install command, the maturity label.
2. Ask a few named people who model processes to install it and file an issue. Real usage unlocks the lists.
3. Answer every issue and comment quickly, by hand.
4. No star swaps, no engagement pods.

## LinkedIn

LinkedIn says comments [posted with a browser extension, script, or third-party tool aren't allowed](https://news.linkedin.com/2026/authentic-content-and-conversations) (2026-03-13), and that engagement pods aren't either. That matters here: this repo includes LinkedIn browser-operator skills. Draft with AI, post and comment by hand. The LinkedIn help pages on automation couldn't be read, so check them yourself before relying on any tool.

- Post when there's something to show, at most weekly.
- First post after the fix: the installer found 56 skills and none of the ones you were proud of. It's true, dry, and specific.
- Put the diagram in the post as an image. Route links through overkillhill.com where your link rule applies.
- `docs/LINKEDIN-POST-QUEUE-2026-08-06.md` is marked unpublished. Refresh its facts before using any of it (it says 113 skills).

## Risks

| Risk | Mitigation |
|---|---|
| Installer picks up support skills and visitors think that's the product | Publish the named-skill command. Then fix discovery |
| Support copies share names with family skills and the CLI keeps only the first | Compare the copies, or hide support skills with `metadata.internal: true` |
| Someone judges the catalog by a skeleton folder | Lead with the slice; show maturity labels |
| Overclaiming against the field | Say "Usable, with worked examples"; don't say "only" |
| LinkedIn restriction | Manual posting and commenting |

## Next actions

- [x] Add the install command and one rendered diagram to the README
- [x] Fix default discovery: Mermaid paths declared in `.claude-plugin/marketplace.json` (marking support skills `internal` wasn't needed)
- [x] Recheck with `npx skills add OKHP3/skillz --list` until Mermaid appears
- [ ] When the Mermaid family is renamed, update `marketplace.json` and the README install command in the same change
- [ ] Run the repo-wide safety items in `docs/PUBLISHING.md` (not checked here: secrets and employer scrub, Notion page currency)
- [ ] Cut `v0.2.0` through the release gate and align the manifest version
- [ ] Post, then submit to awesomeskills.dev
- [ ] Add evals for core, bpmn and publish toward Validated
