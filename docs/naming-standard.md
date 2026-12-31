# Skill naming standard

Status: adopted. Rolling out family by family from 2026-12. The lint runs in
**warn mode** (`"mode": "warn"` in `docs/naming-vocabulary.json`): it reports
every non-compliant name as a warning and never fails a build. When the last
family is migrated, delete the `mode` key and the lint becomes a hard gate.

One name. One job. Read left to right.

## Grammar

`<noun>-<verb>[-<qualifier>][-<variant>]`

| Slot | Meaning | Examples |
|---|---|---|
| noun | The primary object the skill acts on: a platform, artifact, or domain. One token from the noun registry. Brand tokens collapse to one word. | `mermaid`, `linkedin`, `gpt`, `gleefully` |
| verb | What the skill does, from the controlled verb vocabulary. No synonyms. | `draft`, `author`, `review` |
| qualifier | Object detail or scope. Optional. | `post`, `reply`, `list`, `as-is` |
| variant | Platform, persona, host, or locale when a shared capability exists. Optional. | `askjamie`, `m365`, `chatgpt`, `es-mx` |

Hard limits, all checked in CI:

- Pattern `^[a-z0-9]+(-[a-z0-9]+)*$`.
- 2 to 5 hyphen tokens. The grammar allows four slots; a locale code such as `es-mx` fills one slot with two tokens.
- 40 characters or fewer.
- Never contains `claude` or `anthropic`. Claude rejects those names.
- The folder name equals the frontmatter `name`.
- First token is a registered noun. Second token is a registered verb.
- No name repeats across families. Installers flatten families.
- A skill sits at `<family>/<skill>/SKILL.md`. Nothing deeper. The cataloger cannot see nested skills, so catalog and Forge counts drift.

Folders without a `SKILL.md`, such as redirect tombstones that keep old links alive, are not checked.

### Sanctioned exception: `<noun>-core`

`core` may fill the verb slot only as the exact two-token name `<noun>-core`, for a load-first foundation skill (`mermaid-core`, `notion-core`, `outcome-core`, `refolddec-core`). A core skill with a longer name uses a real verb, as in `thread-extract-core`.

### Persona rule

A persona or brand is the noun only when the capability is unique to it (`murderbird-audit-argument`). When a generic sibling exists, the shared object is the noun and the persona is the variant (`gpt-build-askjamie`). This surfaces consolidation candidates by construction.

### Platform-agnostic rules

- `comment` is normalized to `reply` across social families.
- The source locale is always en-US, so only the target code appears (`locale-translate-es-mx`).
- No adverbs (`safely`, `fully`). Every skill claims them. They belong in the description.

## Name versus description

The name says what the skill acts on and what it does, so an agent or a person
scanning a catalog can find it by object and action: `linkedin-draft-post`,
`mermaid-repair`, `notion-route-capture`. Everything else that helps findability
goes in the `description`: why to use it, when to trigger it, how it works, and
which hosts or platforms it supports. Agents load skills by description, so a
precise description matters as much as the name. Publisher, author, homepage,
GitHub profile, and family live in `metadata`, not in the name.

## Migration plan

1. Land the lint in warn mode (this change). New skills should follow the
   standard from day one; the warning shows in every PR that touches a `SKILL.md`.
2. Rename one family per pull request, stable families first and the fast-moving
   `career-canon` family last. **Rename at the owner first.** `docs/SKILL-SURFACES.md`
   gives every skill one owner, and many families here are mirrors of a sibling
   repository. Rename in the owning repository, then mirror the result here in the
   same change set. A rename made only in this repository is drift. Each rename
   moves folders, rewrites live references, adds one-hop redirects to
   `docs/skill-migrations.json`, updates `docs/skill-surfaces.json` data where
   needed, and regenerates catalogs. Historical records under `docs/` keep their
   original names.
3. Rename the support surfaces (`.agents/skills/`, `skills/`) in their own pass.
4. Remove `mode` from the vocabulary so the lint fails on new violations.

## Frontmatter

The `okhp3-` prefix no longer appears in names. Provenance moves into metadata, and the old name is kept for redirects and search.

```yaml
name: mermaid-style-theme
description: ...
metadata:
  publisher: okhp3
  family: mermaid
  legacy-names: okhp3-mermaid-theme-builder
```

Per the Agent Skills specification, `metadata` is a string-to-string map. Every rename also adds a one-hop redirect to `docs/skill-migrations.json`.

## Verb vocabulary

49 verbs, plus the `core` exception. Pick the verb whose definition fits; do not invent a synonym.

| Verb | Definition |
|---|---|
| `analyze` | Decompose and explain causes, performance, or economics |
| `apply` | Apply a rule pack or guideline set to work in progress |
| `assess` | Evaluate readiness, risk, or exposure; returns a rating |
| `audit` | Systematic sweep of a collection for compliance or hygiene |
| `author` | Write a structured artifact from scratch to a defined format (spec, narrative, skill, ADR) |
| `build` | Produce a working thing (app, GPT, repo, container, proxy) |
| `capture` | Preserve raw input with provenance before interpretation |
| `catalog` | Inventory and index a collection of skills or styles |
| `claim` | Accept an assigned task, work it inside its brief and report the outcome |
| `classify` | Assign categories or tiers from a taxonomy |
| `clean` | Prune and tidy without losing work (janitor) |
| `compare` | Side-by-side or reconciliation of two or more sources |
| `compute` | Deterministic calculation |
| `configure` | Set up tooling or settings |
| `delete` | Remove content (CRUD, gated) |
| `design` | Shape a target-state structure before build (schema, architecture, controls) |
| `detect` | Find signals, drift, duplicates, or anomalies in data |
| `document` | Describe an existing system as it is |
| `draft` | Compose human-voiced text for sending or posting; never sends |
| `extract` | Pull structured content out of an unstructured source |
| `find` | Locate the right item or answer with citations |
| `generate` | Derive an artifact mechanically from an existing source (SIPOC from PNS, ERD from model) |
| `govern` | Define or enforce policy, authorization, or controls |
| `handoff` | Transfer live work from one holder to another with a confirmed receipt |
| `lookup` | Retrieve a reference fact or passage |
| `map` | Inventory and relate parts of a system |
| `migrate` | Move between platforms or versions |
| `model` | Forecast or simulate outcomes |
| `organize` | Restructure layout of a repository |
| `package` | Bundle artifacts for handoff, publication, or sharing |
| `plan` | Sequence future work or scope it; no execution |
| `promote` | Advance an item to a more formal tier |
| `publish` | Render, deploy, or release to a public surface |
| `query` | Filter structured records (CRUD) |
| `read` | Fetch content (CRUD) |
| `record` | Write a durable log or register entry |
| `refactor` | Change structure without changing behavior |
| `repair` | Fix broken syntax |
| `review` | Read-only judgment against stated criteria; returns findings |
| `route` | Decide which destination or owner gets the work |
| `run` | Operate a recurring workflow or mode |
| `style` | Apply a visual or brand profile |
| `sync` | Keep two copies aligned |
| `test` | Execute or author tests |
| `translate` | Convert language or locale |
| `triage` | Prioritize and disposition a queue |
| `update` | Modify an existing artifact while preserving style |
| `validate` | Pass/fail gate against a defined contract |
| `write` | Create or update records (CRUD) |

## Noun registry

94 nouns: `abrahamic`, `adr`, `agent`, `agentsec`, `api`, `appsec`, `artifact`, `askjamie`, `auth`, `azure`, `brand`, `browser`, `career`, `chatgpt`, `cloudflare`, `code`, `codebase`, `copilot`, `data`, `database`, `dependency`, `deploy`, `diagram`, `discord`, `dispatch`, `docker`, `docs`, `domain`, `dotnet`, `evidence`, `facebook`, `frontend`, `gis`, `github`, `gleefully`, `google`, `gpt`, `idea`, `inbox`, `incident`, `instagram`, `interview`, `job`, `kofi`, `legacy`, `lifetrkr`, `linkedin`, `localai`, `locale`, `logs`, `lsp`, `m365`, `mcp`, `mermaid`, `murderbird`, `notion`, `openclaw`, `outcome`, `patreon`, `photo`, `pinterest`, `process`, `project`, `prompt`, `propertytax`, `react`, `reactnative`, `record`, `reddit`, `refolddec`, `replit`, `repo`, `research`, `resume`, `secrets`, `security`, `session`, `sharepoint`, `skill`, `slack`, `social`, `spec`, `sql`, `teams`, `telegram`, `test`, `thread`, `threat`, `tiktok`, `tldr`, `twitter`, `vite`, `voice`, `youtube`.

## Changing the vocabulary

The lists live in `docs/naming-vocabulary.json`. To add a noun or verb, open a pull request that edits that file and this page together, and say why no existing entry fits. Prefer reusing a noun over minting one. A new verb needs a definition that does not overlap an existing one.

## Tracked exceptions

Names that fail today but are covered by an approved backlog decision. They are reported, not failed. An exception that no longer exists, or now passes, fails the lint, so this list only shrinks.

| Skill | Reason |
|---|---|
| `community/brand-guidelines` | Deferred: rename map says REMOVE (third-party Anthropic brand pack). Pending architect sign-off to move to docs/pending-deletion/. |
| `context-extraction/okhp3-thread-extract-claude` | Deferred: rename map says FOLD into thread-extract-core. Reserved word in name. Pending architect sign-off. |

## Scope

The lint covers the root distribution families. `.agents/skills/` (project-local support) and `skills/` (publication mirror) are not yet renamed and are out of scope until their own migration pass.

## Validate locally

```bash
python3 scripts/lint_skill_names.py
python3 -m unittest scripts.test_lint_skill_names
```
