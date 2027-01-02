# Public Surface Strategy — `skillz`

This document captures the public information architecture for `OKHP3/skillz`: where the project should be explained, advertised, cross-linked, and supported without turning the OKHP3 brand system into duplicate content sprawl.

## Decision

Create one canonical public landing page for `skillz` under OverKill Hill, then add lightweight contextual touchpoints on Glee-fully and AskJamie.

```text
overkillhill.com/skillz-forge/
```

Contextual touchpoints:

```text
glee-fully.tools/toolbox/
askjamie.bot/lens-system/
```

The GitHub repository remains the installable source of truth. Notion remains the strategy, architecture, roadmap, and decision-history layer.

## Brand routing model

| Surface | Role | Depth | Primary CTA |
|---|---|---:|---|
| OverKill Hill `/skillz-forge/` | Canonical public landing page | High | View repo, browse skill families, install/use |
| GitHub `OKHP3/skillz` | Source of truth and installable artifact | Highest | Clone, inspect, contribute, install |
| Notion `skillz` page | Strategy, decision log, roadmap | Highest but operational | Planning and long-form context |
| Glee-fully Toolbox | Consumer-friendly mention of future Glee skills | Low to medium | Learn about OKHP3 `skillz` |
| AskJamie Lens System | Professional lens-oriented support note | Low to medium | Learn about OKHP3 `skillz` |

## Why OverKill Hill is canonical

`skillz` is an OKHP3 infrastructure project. It is not primarily a Glee-fully consumer tool and not primarily an AskJamie lens.

The correct canonical home is:

```text
overkillhill.com/skillz-forge/
```

OverKill Hill is the forge, project hub, and protocol surface. `skillz` belongs there because Agent Skills are reusable delegation contracts, not end-user tool pages.

## What not to do

Do not create three separate full marketing pages with overlapping explanations.

That would create:

- duplicate claims
- outdated status drift
- competing CTAs
- unclear source of truth
- brand confusion between tools, lenses, and skills

## Recommended OverKill Hill project page

Recommended title:

```text
skillz: Agent Skills by OverKill Hill
```

Recommended positioning:

```text
Reusable SKILL.md delegation contracts for Claude, OpenClaw, Codex, and compatible AI agents.
```

Leave the skill and family counts out of copied text, because they change
often. `distributionSkillCount` and `activeFamilyCount` in
[`skillz.manifest.json`](../skillz.manifest.json) hold the current numbers.
Project-local support skills are counted separately and are not public
distribution entries.

Forge is a live discovery workbench with guided discovery and visitor-built
local stack composition. That is not a claim that every listed contract is
released or fully trustworthy for every use. The current requirements are in
[`docs/PRD-SKILLZ-FORGE-CURRENT.md`](PRD-SKILLZ-FORGE-CURRENT.md).

The overkillhill.com page reads both counts and the snapshot date from
`project-summary.json` when it loads. See "Syncing the overkillhill.com dossier"
in [`docs/PUBLISHING.md`](PUBLISHING.md) for how that works and what still needs
a manual update.

Recommended sections:

1. What Agent Skills are
2. Why OKHP3 is building `skillz`
3. Skill families
4. How to use them
5. Current maturity status
6. Relationship to GitHub, Notion, Glee-fully, and AskJamie
7. Roadmap
8. Links

## Skill family cards

| Family | Public angle | Current public status |
|---|---|---|
| Abrahamic | Scripture lookup, observance calendars, tradition reference, and cross-tradition comparison | Active distribution family |
| Agent Foundry | AI-agent creation, readiness, portability, comparison, and lifecycle | Active distribution family |
| AskJamie | AskJamie-specific Custom GPT and professional-support capabilities | Active distribution family |
| Career Canon | Career evidence, résumés, applications, interviews, and offers | Active distribution family |
| Community | General-purpose UI, MCP, authoring, social, and engineering guidance | Active distribution family |
| Context Extraction | Cross-platform AI-thread extraction, provenance preservation, and migration | Active distribution family |
| Copilot | Task-focused skills for Copilot-branded hosts, each naming its exact host | Active distribution family |
| Dispatch Desk | One personal task hub shared by several AI assistants, local agents, and people | Active distribution family |
| Glee-fully | Tool and Tool-ette architecture, persona density, and future consumer-skill conversion | Active distribution family |
| Knowledge Operations | Capture, classify, research, validate, and promote information work | Active distribution family |
| Language Mediation | Translation from US English and plain-language versions of specialist text | Active distribution family |
| LifeTrkr | Offline celestial data and daily oracle workflows | Active distribution family |
| Social posting | Turn finished work into platform-specific drafts, comments, and LinkedIn-ready angles | Active distribution family |
| Mermaid | Governed diagram authoring, theming, publishing, updating, and repair | Active distribution family |
| MurderBird | Thesis building and editorial red-teaming of draft arguments | Active distribution family |
| Notion | Route AI conversations into Notion with deduplication and GitHub reconciliation | Active distribution family |
| OpenClaw | Task-focused skills for OpenClaw agent runtimes | Active distribution family |
| Outcome Modeling | Event-to-state forecasting and constrained decision adapters | Active distribution family |
| Process Capture | Document, validate, govern, and package recurring organizational processes | Active distribution family |
| Red Teaming | Defensive agentic security assessment, detection, response, and governance | Active distribution family |
| ReFolDec | Transform artifacts across representations while tracking semantic loss | Active distribution family |
| Replit | Build, present, deploy, and maintain projects on Replit | Active distribution family |
| Software Reclamation | Document undocumented applications and plan their support or replacement | Active distribution family |
| Universal | Cross-project builders, cataloging, database, API proxy, OAuth, and deployment skills | Active distribution family |

## Glee-fully Toolbox touchpoint

Recommended section title:

```text
Behind the Toolbox: Agent Skills
```

Suggested copy:

> Some Glee-fully Tools may eventually become portable Agent Skills, allowing the same reusable structure and workflows to run outside a single GPT surface. The public skill library lives under OKHP3's `skillz` project.

CTA:

```text
Learn about OKHP3 skillz → overkillhill.com/skillz-forge/
```

## AskJamie Lens System touchpoint

Recommended section title:

```text
Lens Support Skills
```

Suggested copy:

> Some AskJamie lenses may eventually gain portable Agent Skill support. The goal is not to collapse the lens model into a single ecosystem, but to make durable lens behaviors reusable across compatible agent runtimes.

CTA:

```text
See the OKHP3 skillz project → overkillhill.com/skillz-forge/
```

## Operating rule

GitHub is the source of truth for file state and installable artifacts.

Notion is the source of truth for strategy, architecture, maturity assessment, roadmap, and decision history.

OverKill Hill is the canonical public landing surface.

Glee-fully and AskJamie are contextual side doors only.

## Current public-state rule

Public surfaces must use the generated repository inventory for counts and
describe Forge by observed capability, not planned features. The live Forge
supports catalog discovery, guided discovery, detail inspection, family
narratives, curated stacks, visitor-built local stack composition, Compare,
build-time activity, source/install links, and GitHub contribution handoff. It
must not be described as a released or fully trustworthy distribution center
until the M4 gates in the capability audit pass.
