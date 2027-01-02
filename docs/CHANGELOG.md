# Changelog

## 2027-01-02 Skills copied from their home repositories

- `okhp3-bpmn-to-process-narrative`: 0.2.12 to 0.2.13 (OKHP3/mermaid-diagram-bpmn `497f3ca`)
- `okhp3-process-validation-scoring`: 0.8.2, files changed (OKHP3/mermaid-diagram-bpmn `497f3ca`)
- `okhp3-visual-process-modeling`: 0.7.12 to 0.7.13 (OKHP3/mermaid-diagram-bpmn `497f3ca`)

## 2027-01-02 Repository janitor passes Git only the settings it needs

- `okhp3-repository-janitor` 0.5.1. `audit_mirrors.py` and `repo_sweep.py` handed Git the
  whole environment, saved keys included. They now pass the same named settings as
  `plan_merges.py` and `audit_branches.py`, and a test keeps the four lists equal.

## 2027-01-02 Process version comparison

- Add `okhp3-process-version-comparison` 0.1.5 to the Process Capture family, an exact
  copy from its home, BPMN for Mermaid. It compares the records of one process across
  sites, teams or revisions. The SOP skill already pointed to it.

## 2027-01-02 Support copies brought up to date

- Three skills in `.agents/skills/` match their packages in this repository again:
  `okhp3-chatgpt-project-migration`, `okhp3-repository-organizer` and
  `okhp3-thread-context-extraction`.
- The list of known differences loses the entries that this fixes, one for a copy in the
  BPMN repository that matches again, and three for folders named "copy" that First Diagram
  no longer has.

## 2027-01-02 Skills copied from their home repositories

- `okhp3-as-is-process-capture`: 0.3.1 to 0.3.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-bpmn-recoverability-audit`: 0.3.2 to 0.3.4 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-bpmn-to-process-narrative`: 0.2.10 to 0.2.12 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-decision-model-authoring`: 0.3.3 to 0.3.4 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-elicitation-interviews`: 0.8.0 to 0.8.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-future-state-change-strategy`: 0.4.0 to 0.4.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-mermaid-bpmn`: 0.5.0 to 0.5.1 (OKHP3/mermaid-theme-builder `d50006b`)
- `okhp3-process-gap-exception-analysis`: 0.3.1 to 0.3.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-process-intake-and-scope`: 0.5.2 to 0.5.3 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-process-measures-controls`: 0.4.0 to 0.4.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-process-narrative-authoring`: 0.6.0 to 0.6.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-process-validation-scoring`: 0.6.2 to 0.8.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-publication-handoff-packaging`: 0.3.1 to 0.3.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-raci-governance-matrix`: 0.4.1 to 0.4.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-sipoc-generation`: 0.5.0 to 0.5.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-sop-work-instructions`: 0.7.2 to 0.8.1 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-stakeholder-and-role-mapping`: 0.5.1 to 0.5.2 (OKHP3/mermaid-diagram-bpmn `7add55c`)
- `okhp3-visual-process-modeling`: 0.7.7 to 0.7.12 (OKHP3/mermaid-diagram-bpmn `7add55c`)

## 2027-01-02 Mermaid publish skill draws without a browser

- `okhp3-mermaid-publish`: 0.4.1 to 0.5.0, an exact copy of OKHP3/mermaid-theme-builder
  `d50006b`. The render script draws SVG, PNG and text with Mermaid itself and no longer
  uses Mermaid CLI or a browser. SVG files have plain colors, so programs that aren't
  browsers can read them; `--live-colors` brings the CSS variables back.
- The technology check installs and compares every package that the skill pins, and runs
  the skill's drawing tests where it has them.
- The skill's recorded benchmark is for 0.4.1, so its evidence now counts as historical.

## 2027-01-02 Live results for the LinkedIn facts rule

- Record a [release test](skill-release-tests/linkedin-2027-01-02/README.md) of
  `okhp3-linkedin-voice` 2.4.0 and `okhp3-linkedin-post` 2.7.0. Graders found no hidden
  invented detail in 20 posts written from thin notes with the skills, and found one in
  3 of 20 without. A stricter reading found borderline lines on both sides. For
  polishing, every reply passed every general quality check, with or without the skill.
- No skill text changed.

## 2027-01-02 Theme builder skill 0.7.9

- Update `okhp3-mermaid-theme-builder` from 0.7.8 to 0.7.9, copied from its
  home, Mermaid Theme Builder, after its
  [PR 224](https://github.com/OKHP3/mermaid-theme-builder/pull/224).
- `apply-theme.mjs` and `check-drift.mjs` take the Mermaid version that a
  Confluence app or self-managed GitLab runs, so a centered pie legend gets the
  right color there.
- `validate-theme.mjs` warns when the words on arrows are hard to read.
- The description also covers CI and pull request checks for off-theme diagrams.
- The plugin icon stays in Theme Builder. Every other file is identical.

## 2027-01-02 Public-surface docs match the current library

- `docs/PUBLIC_SURFACES.md` lists all 24 families and no longer repeats the August
  skill count. It points to the manifest instead.
- `docs/PUBLISHING.md` describes the page at `/skillz-forge/` as it works today,
  without stored fallback numbers.
- `docs/README.md` names `PRD-SKILLZ-FORGE-CURRENT.md` as the current directive.

## 2027-01-01 Replit GitHub sync stops hanging on git prompts

- `okhp3-replit-github-sync` 1.1.0 adds a non-interactive execution section:
  inline prompt and editor guards, time limits on network commands only, one
  retry, and a stop on a half-finished merge, rebase or stale lock.

## 2027-01-01 General employer wording

- Docs, one mirrored review record and the capture-note tag example now use
  general employer wording. `okhp3-openclaw-capture-note` is 0.1.1.

## 2027-01-01 Draft support skill for capturing thread files

- Add `thread-capture-files` 0.1.0 under `.agents/skills/` (incubating, not a
  distribution skill). It keeps a chat thread's uploads and generated files with
  its text and verifies them against a manifest. The browser walk has not run.

## 2027-01-01 Glee-fully Foundry routing boundary

- `okhp3-glee-fully-foundry` 1.1.0 asks for each skill's use and non-use
  boundary in its frontmatter `description`, naming the sibling that takes the
  other request where one exists. A host picks a skill from `name` and `description`, so a
  boundary written only in the body cannot route anyone.

## 2027-01-01 Find leftover branches whose work already landed

- `okhp3-repository-janitor` 0.5.0 adds `audit_branches.py`. It sorts a
  repository's GitHub branches into done, needs review, no pull request and keep.
  It recognizes squash merges, which Git alone reports as unmerged.
- `--list` writes the finished branches with full commits for the owner's
  decision. `--recheck` compares that list with GitHub before anything is
  deleted, because agents reuse branch names.
- It never deletes, pushes or changes a ref.

## 2027-01-01 Release test kit in the Skill Foundry

- `okhp3-skill-foundry` 3.2.0 adds a method and a script for testing skills as they
  ship, on requests that nobody tuned them for. The script prepares the runs, hides
  which reply had the skill, adds up the grades, and lists what the skill made worse.
  It calls no model.
- First trial, on the five Dispatch Desk skills: 10 new requests, two models, one run
  each. Results and limits are in `docs/skill-release-tests/dispatch-desk-2027-01-01/`.
  The skills did not change.

## 2027-01-01 Merge plan for open pull requests

- `okhp3-repository-janitor` 0.4.0 adds `plan_merges.py`. It trial-merges the
  open pull requests of one or more repositories and prints an order. It names
  the files and pull requests that clash, finds work that is already merged, and
  flags version numbers that collide without a conflict.
- It reads GitHub and the local clone. It never merges, pushes or changes a ref.
- The project-local copy in `.agents/skills/` was still 0.1.0. It now matches the
  distribution package.

## 2027-01-01 Translation skills teach the current name pattern

- The five `locale-translate-*` skills still named the next pair with the old
  `okhp3-translation-<source-locale>-<target-locale>` pattern. They now say
  `locale-translate-<target-locale>`. `de-de`, `en-gb`, `es-es` and `es-mx` are
  1.2.3, and `fr-fr` is 1.3.4. Nothing was renamed.

## 2027-01-01 Project doc audit checks the guides against the repository

- `okhp3-project-doc-audit` 0.2.0 includes `check_docs.py`. It lists links,
  paths, scripts and command files in a repository's guides that the repository
  doesn't have, and says when a file with the same name exists elsewhere. It
  changes nothing and needs only Git and Python.
- The audit now starts with that check. Before, an agent had to find stale
  lines by reading.
- Run the check's tests in the release validation workflow.

## 2027-01-01 Skills follow their home repositories

- A daily workflow copies skills that changed in BPMN for Mermaid or Mermaid
  Theme Builder and proposes them as one draft pull request. It never merges.
  See `docs/SKILL-SURFACES.md`.
- `okhp3-skill-cataloger` 1.9.0 writes no dates into the catalogs. Two branches
  that changed different skills always had a conflict on those lines.
- The list of known differences between skill copies drops the copies that now
  match, and one skill that BPMN for Mermaid removed.
- The comparison ignores `.claude-plugin/icon.png`, which stays in the
  repository that owns the skill.

## 2027-01-01 LinkedIn group posts go out live

- `okhp3-linkedin-publish-ops` 1.3.0 stops planning scheduled group posts. On
  2026-12-31 and 2027-01-01 the feed composer listed only Anyone and Connections
  only, and the group page's composer had no clock icon, in three desktop
  browsers on one account. A bundle with a group and a schedule now goes back to
  the user with two choices, and the agent never swaps the audience. Adds one
  development case, which has not been run.
- `okhp3-linkedin-browser-ops` 1.1.5 records the same change in its selector
  notes. Older group notes stay, marked as earlier, in case the option returns.

## 2027-01-01 Live results for three Mermaid skills

- Run the test cases of `okhp3-mermaid-governance`, `okhp3-mermaid-repair` and
  `okhp3-mermaid-update` again on the versions that ship. Their benchmark
  records were historical and are live now: 15 of 16, 15 of 15 and 12 of 12.
- Their instructions did not change, so the versions stay the same. Only the
  evaluation note in each `SKILL.md` did.
- All nine skills also ran on 18 unseen requests with two models. The results
  are in `docs/skill-release-test/` of OKHP3/mermaid-theme-builder.

## 2027-01-01 Conversion planner tests the method before a build

- `okhp3-gpt-skill-conversion-plan` 1.3.0 adds a value test: run the GPT's own
  instructions against the same model without them before planning a skill.
- A new `no_measured_gain` disposition stops the plan when the method adds
  nothing on the cases tested. It never means deleting or retiring the GPT.
- The new eval case has not been run as a benchmark.

## 2027-01-01 Cloudflare Worker proxy review notes

- `okhp3-cloudflare-worker-api-proxy` 1.2.1 passes on the API's own success
  status, and its setup test sends the origin it needs to reach the caller check.
- Run the Worker's tests in the release validation workflow.

## 2027-01-01 Out-of-date skill tables fail a check

- `.github/workflows/catalog-freshness.yml` compares every generated skill table
  with the skills, on pull requests and on `main`. Since December 20, 47 of 101
  versions of `main` had a table that was out of date, and no check said so.
- It runs on `main` too, because two pull requests that each add a skill can
  merge cleanly and still leave a wrong count.

## 2027-01-01 Find stale skill copies in Notion

- `scripts/check_notion_installs.py` reports skills installed in Notion that
  have changed here since installation, or whose installed SKILL.md is missing
  words. It is read-only and works from files you export.

## 2026-12-31 Cloudflare Worker proxy checks who is calling

- Update `okhp3-cloudflare-worker-api-proxy` to 1.2.0. Its Worker added the API
  key to any request, and the text said `ALLOWED_ORIGIN` kept other callers out.
  The Worker now needs an access code or a Turnstile check, and refuses every
  call until one is set up.
- The Worker, not the browser, sets the model, length limit and system prompt.
- Anyone who deployed the earlier Worker should replace it and its API key.

## 2026-12-31 MCP builder names for Python SDK version 2

- The MCP builder's Python guide uses `MCPServer` and the other names of the
  SDK version it pins, with `httpx2` for requests. Its imports of
  `mcp.server.fastmcp` failed there.
- The guide no longer asks the user for an API key through the MCP client.
- The evaluator can list a server's tools again. It read a field that version
  2 renamed, so every evaluation stopped before its first question.

## 2026-12-31 MCP builder SDK examples

The MCP builder now points its TypeScript and Python examples to the SDK
revisions they use. The TypeScript document example lists and reads an explicit
collection through the SDK resource API. The Python structured response
example imports the types it declares. The evaluator serializes SDK content
blocks and gives the model a generic message on tool failures. Warnings about
malformed connection arguments omit the argument values. The TypeScript async
example uses a supplied data reader and can run against a local fixture.

## 2026-12-31 Theme builder skill 0.7.8

- Update `okhp3-mermaid-theme-builder` from 0.7.4 to 0.7.8, copied from its
  home, Mermaid Theme Builder, after its
  [PR 213](https://github.com/OKHP3/mermaid-theme-builder/pull/213).
- The scripts refuse an unknown renderer, scaffold format or theme color, and
  say so in one line. The drift check reads fences in nested lists and quotes,
  MkDocs containers and MDX components, which it used to skip without a word.
- Diagrams inside a flowchart, swimlane or state node get their own colors.
- Themes for Notion and Microsoft 365 follow the Mermaid versions those hosts
  ran on 2026-12-31. Loop's limit on long lines is respected.
- Harmful font, color or theme names can no longer add lines, tags or settings
  to a diagram.
- The package now has a plugin manifest. The icon beside it stays in Theme
  Builder, because the security scan reports a package with a picture as
  incomplete. Every other file is identical.
- The benchmark ran on 0.7.4 and is marked historical.

## 2026-12-31 Skill Creator evaluation workspace

- Keep generated evaluation commands inside the current project. An evaluation
  uses a new command file and preserves existing commands with the same name.

## 2026-12-31 Hermes backup ownership

- Update `okhp3-hermes-agent-upkeep` to 0.1.1. Link the vendor's backup and
  update instructions and have the owner handle snapshots that contain
  sign-in material. Record backup confirmation before the approved update.
  Extend the same handoff to configuration recovery and keep approvals enabled
  throughout maintenance. Verify local listeners and test model swaps with
  synthetic input at the context size that Ollama actually serves.

## 2026-12-31 One text for the Mermaid governance skill

- `okhp3-mermaid-governance` 1.3.1 joins the corrections of 1.2.1 with 1.3.0. It says
  how to compare a diagram that uses a look other than Classic. The recorded results
  are for 1.3.0 and were not run again, so the catalog counts them as historical.

## 2026-12-31 Bundled scripts that gave wrong or false results

Each fix has a test that fails on the earlier version.

- Repository janitors (`okhp3-replit-repository-janitor`, both copies, and
  `okhp3-replit-repl-janitor`): a branch is offered for deletion only when its local and
  remote tips are both in the base branch as it is on the remote now. The remote's
  default branch and any branch that a worktree has checked out or holds in a rebase or
  bisect are always kept. When the base, the default branch or the remote tip can't be
  verified, or the remote pushes to another URL, the answer is `review`. A squash-merged
  branch goes to the owner. Fetches never prune.
- `okhp3-celestial-data` 1.3.1: Mercury retrograde dates for 2026 to 2032 are recomputed
  (geocentric apparent ecliptic longitude, UTC dates). The validator compares both
  copies of the table and checks known stations. Moon phases are centered on their exact
  moment and can be one day off. The benchmark notes that its baseline answer, June 29,
  2026, was right and the skill's old table was wrong.
- `okhp3-i18n-page-release` 1.1.2 and `okhp3-i18n-page-sync` 1.2.2: a second robots tag
  or `none` can't hide a noindex, `max-image-preview: none` isn't read as one, and an
  in-scope route with no page and no record fails the check.
- `okhp3-google-gis-client-auth` 1.2.1: the check finds the common ways of writing a
  token to `localStorage`, reads `.jsx`, `.mjs` and `.cjs` files too, and no longer
  fails on names such as `design-tokens`, on CSRF flags or on comments. Its limits are
  documented.
- `okhp3-skill-foundry` 3.1.3: the validator measures descriptions that span lines in
  full, whichever YAML style they use.
- The five `locale-translate` packages (1.2.2, French 1.3.3): placeholders, code and
  URLs may change order within a paragraph, but not move to another list item, table
  cell, heading, HTML block or JSON key. Reordered or changed relative link targets give
  a warning. Wrapped inline code and inline HTML that changes order no longer fail. In
  ICU messages the branch text is free, while the argument, type, selectors and
  placeholders are protected. A dropped `{0}`, `%s`, `%d` or link, and changed code in a
  `~~~` fence, fail. An approval no longer passes for files that changed after the
  review, one manifest can hold an approval for each file pair in
  `target.review_records`, and a run that checks no approval hashes says so.
- `okhp3-tradition-observance-calendar` 1.2.1: Rosh Hashanah 2026 is September 12 to 13
  and Yom Kippur is September 21. The Ramadan sample date is corrected.
- `okhp3-project-compass` 1.3.1: listed public standards such as SHA-256 and ISO-8601 no
  longer count as ticket keys. Other keys with the same prefix, such as ISO-42, still
  do. The scan stays fast on very long lines.

## 2026-12-31 The Forge shows only what is recorded

- Skill pages no longer offer a supervised run that ran nothing. Checkpoints, their
  count and the bar come from the catalog. "Request final review" is now a link to a
  prefilled GitHub issue, shown when every checkpoint passes and nothing blocks release.
  An evaluation that was designed but never run doesn't count as recorded evidence.
  "Supervised run" is now "Graded live run", because nothing records supervision. A
  benchmark that declares itself historical is never shown as a live run: Daily Oracle's
  is an earlier simulation, so its release stays blocked.
- The Review Desk drops its simulated run, a command for a tool that doesn't exist and a
  fixed "schema valid" label. It ignores and clears the run results it stored before. A
  final review mark is a note in the reader's own browser.
- Contracts show tables as tables, keep wrapped lines in their list item and keep
  numbered steps in order, with sub-steps nested. Code samples that contain fences stay
  whole, and names such as PROJECT_TYPE keep their underscores. All text on skill pages
  has a contrast of at least 4.5:1 in both themes. Family pages show formatted text
  once, not twice.
- "When not to use" no longer repeats a skill's boundaries, and long bullets are no
  longer cut at the first line.
- Full stacks and comparisons say so. The slash shortcut leaves text fields and browser
  shortcuts alone, and following a link in the stack panel closes it.
- The FAQ says that skills may be drafted with AI help.
- Changes to evals, benchmarks, tests, references or scripts now publish the site. The
  publish health check no longer reports an issue that GitHub refused, can create its
  webhook label, and still reports a recovery when its closing comment is refused. Two
  browser checks now run in CI.

## 2026-12-31 Cleared work history, and no work made from spare allowance

- Update `okhp3-linkedin-post` to 2.7.0 and `okhp3-linkedin-comment` to 1.4.0.
  Work history the author has said may be public now passes the public-context
  gate. It covers the employer, role and dates only. A figure needs its own
  clearance, and internal material is still removed.
- Update `okhp3-token-aware-routing` to 0.2.0. It picks a tool by capability,
  access and privacy, then by cost. Unused allowance breaks a tie and never
  creates work.
- No evaluations were run for these three changes.

## 2026-12-31 Invented first-person facts and faults that parse

- Update `okhp3-linkedin-voice` to 2.4.0. A new hard rule removes numbers,
  durations, quotes and events that an AI draft put in the author's mouth. When
  nobody knows who wrote the draft, it keeps the claim and asks the author. An
  earlier AI draft does not count as a source. The change log lists every such
  claim. Four development cases cover the rule and have not been run.
- Update `okhp3-linkedin-post` to 2.6.0 and `okhp3-linkedin-comment` to 1.3.0.
  They give the voice pass the author's notes and report the claims it cut or
  could not confirm.
- Update `okhp3-mermaid-repair` to 0.7.0 from its home in Mermaid Theme Builder.
  It keeps everything from 0.6.0 and also checks the picture for a step drawn in
  the wrong subgraph and for a `linkStyle` number that points at the wrong arrow.
  Both parse without an error. A worked example was rendered in Mermaid 13.0.0
  and 11.16.0.
- Update `okhp3-mermaid-update` to 0.5.1 from the same home. It keeps arrow
  styles on their own arrows and steps in their own subgraphs during an edit.
- The benchmark records of both Mermaid skills are now marked historical. No
  benchmark ran on the new texts.

## 2026-12-31 Process skills caught up with BPMN for Mermaid

- Copy 17 process skills from their home,
  [BPMN for Mermaid](https://github.com/OKHP3/mermaid-diagram-bpmn) at `bda8949`.
  They share one example record, so they move together. Each `SKILL.md` lists its
  own changes. The largest ones:
  - `okhp3-sop-work-instructions` 0.7.2 links work instructions back to their SOP
    and process record, and turns a validated record into an agent skill.
  - `okhp3-process-validation-scoring` 0.6.2 compares the answers of each decision
    in the record with the diagram.
  - `okhp3-process-narrative-authoring` 0.6.0 no longer counts `waiver: none` as a
    waiver.
  - `okhp3-future-state-change-strategy` 0.4.0 and `okhp3-process-measures-controls`
    0.4.0 write `not recorded` where they used to fill in a value nobody had given.
  - `okhp3-elicitation-interviews` 0.8.0 asks about missing outputs.
- Bring the seven support copies in `.agents/skills/` to the same versions.
- No evaluations were run for these copies.

## 2026-12-31 Indeed alerts: test search operators live, read back what was kept

- Update `okhp3-indeed-job-board` to 0.2.0 as an exact mirror of its FoundRy
  source ([AskJamie FoundRy #298](https://github.com/OKHP3/askjamie-foundry/pull/298),
  merged as `7eec429`). Each search family keeps a fallback of plain keywords, one title
  per search, and is tested in the session that will save it, because Indeed's
  documented operators returned nothing or inverted an exclusion when observed.
- The candidate decides the pay step, every saved alert is read back on the
  alert page, and the approval to create an alert names Indeed's terms. In one
  session the saved alerts did not keep the pay filter. Two development cases
  were added. Hashes are in `docs/career-canon-indeed-sync-2026-12-31.json`.
- Catalog tables still show 0.1.1 until the next full-index catalog run, which
  would also rewrite unrelated family files.

## 2026-12-31 Mermaid skills tested with and without the skill

- Add 30 test requests and their live results to the nine Mermaid skills shared
  with Theme Builder, in `evals/` and `benchmarks/`. With the skill, all 131
  expectations passed, and 99 without it. The skills were corrected against these
  same cases, and the first run passed 127. General diagram quality was equal, 27 of
  27 each: the gain is in conventions, palette values and host facts. One run per
  setup, on one model, so this is not proof of production readiness.
- Fix the faults that the first round found, from Mermaid Theme Builder:
  `okhp3-mermaid-core` 0.5.0, `okhp3-mermaid-bpmn` 0.5.0,
  `okhp3-mermaid-architecture` 0.4.1, `okhp3-mermaid-publish` 0.4.1 and
  `okhp3-mermaid-repair` 0.6.0. `okhp3-mermaid-data` and `okhp3-mermaid-update`
  0.4.1 only point to their results.
- Update `okhp3-mermaid-governance` to 1.3.0. It names a rule that the team's
  standard does not contain instead of failing the diagram on it, gives each grade
  one disposition, and no longer says that GitHub cannot draw the Hand-Drawn look.

## 2026-12-31 Save and restore prompts

- Add `prompt-capture-spec` 1.0.0 to `agent-foundry`. It saves a prompt or
  prompt chain as an exact copy with a spec and a SHA-256 hash, rebuilds it,
  compares versions for drift, and writes a stricter version on request. It
  rebuilds the retired TellEPrompt-R GPT and takes in the drift checks from
  ToneStrik-R, both archived in
  [OverKill Hill FoundRy](https://github.com/OKHP3/OverKill-Hill-FoundRy/tree/main/capabilities/telleprompt-ry).
- Add `prompt` to the noun registry in the naming standard. No existing noun
  covers prompt text: `gpt` names a configured agent and `spec` names a
  software specification.
- Inventory: 433 distribution skills in 24 active families. The new skill is
  draftable, with no recorded benchmark.

## 2026-12-31 Recurring-task template passes the BPMN validator

- Copy `okhp3-recurring-task-capture` 1.1.1 from BPMN for Mermaid at `27bf89f`. Its
  example skeleton now carries `bp_skill_version`, and its conventions say when a new
  skill needs that field. Without it, a skill built from the example failed that
  repository's validator.

## 2026-12-31 Skill text that disappeared when rendered

- Put code marks around 31 placeholders in eleven distribution skills and one support
  copy. GitHub took names such as `<date>` or `<explicit promise>` for HTML tags and
  dropped them, so five Copilot Cowork output templates showed empty cells. Three with a
  slash, such as `<date/unknown>`, did show on GitHub and are marked to match.
- `okhp3-notion-row-write`: the checkbox row of the property table lost everything after
  the bar in `true|false`. It now lists the two payloads separately.
- `okhp3-cloudflare-worker-api-proxy`: the Scope section split the opening sentence in
  two. It now follows the sentence.
- `okhp3-google-gis-client-auth`: keep the Authorization header example on one line, so it
  copies as one string.
- Add `scripts/check_skill_text.py`, which finds bare placeholders and cut table cells, and
  run it on pull requests. Imported community skills stay as their authors wrote them.
- No instruction changes meaning, so package versions stay the same. The review records
  of `dispatch-handoff` and `dispatch-route` carry the new file hashes.

## 2026-12-31 Folder first, repository when it's earned

- Add `repo-route-idea` 0.1.0 to `universal`. It decides whether an idea belongs in
  a folder of an existing repository or in its own. A repository needs a reason
  that is true today: access, address, or system. It also says when to move work
  out of a folder or back into one, and lists the steps for each move.
- Point to it from `okhp3-repository-creator` 1.2.1, `okhp3-graduation-gate` 0.2.1,
  and `okhp3-project-promotion` 0.2.1, where a new repository gets suggested.
- Inventory: 432 distribution skills in 24 active families. The new skill is
  draftable, with no recorded benchmark.

## 2026-12-31 Repair skill finds a repeated node ID

- Update `okhp3-mermaid-repair` to 0.5.0 from
  [Mermaid Theme Builder #195](https://github.com/OKHP3/mermaid-theme-builder/pull/195).
  It finds a flowchart node ID that has two labels. Mermaid draws that without an
  error and loses the first label.
- Its advice on semicolons now depends on the diagram type. They break or show up in
  most types. In flowcharts and between sequence statements they are harmless and stay.

## 2026-12-31 Dispatch Desk fixes from its first pilot

A supervised pilot on a live Notion hub handed a made-up task from Claude to ChatGPT.
The handoff worked. These are the gaps it showed.

- One Now: when a finished or untouched row holds the only Now slot, the skills now
  say how long it has been there and what it needs, and offer to record it as
  finished. A row that waits for the slot says so.
- Finding the work again: every claim, report and handoff names the chat that did
  it. Cards and reports carry an issue time, so an old report can't overwrite newer
  work.
- Names: the roster gives each assistant the name the owner uses for it, and every
  paste-in block uses that name.
- Hub edits: the Report block lists them, and the coordinator compares the page with
  its history. An assistant told not to edit the hub answers in its chat.
- Plain words: each paste-in block comes with what the task is for, where to paste it
  and what to bring back.
- Approvals: a card or a next action never counts as the owner's yes to an outside
  act, and liking a draft isn't a yes to send it.
- Smaller gaps: closing a row with a check still open, sending a row back, swapping a
  row somebody is working on, a late yes, and a read-back that doesn't match.
- The card, report and read-back formats move to 0.2 and the hub contract to 0.1.2.
  `dispatch-capture` and `dispatch-review` move to 0.1.2. `dispatch-route`,
  `dispatch-claim`, `dispatch-handoff` and the `dispatch-desk` plugin move to 0.1.3.
  Add eleven cases.

## 2026-12-31 Theme builder scripts the security scan can read

- Update `okhp3-mermaid-theme-builder` to 0.7.4 from
  [Mermaid Theme Builder #188](https://github.com/OKHP3/mermaid-theme-builder/pull/188)
  (`27f38a6`). Its scripts and tests are written so that both scanners behind
  the package security check read every file to the end. Themed diagrams do not
  change. Import errors for palette files name fields in single quotes.
- The same copy uses the class names from the ReFolDec registry, such as `step`
  and `decision`, from
  [Theme Builder #182](https://github.com/OKHP3/mermaid-theme-builder/pull/182).

## 2026-12-31 Governance checks that match the theme builder

- `okhp3-mermaid-governance` 1.2.1 corrects its conformance checks. Colors are
  compared with what `okhp3-mermaid-theme-builder` writes for the declared
  renderer, because it changes some text colors for every host except
  mermaid.live. The grading table now treats palette and provenance as the
  critical items, as the text below it already did.
- The template says where `classDef` lines come from: the prompt scaffold, not
  re-theming a diagram. The class name note covers state diagrams, and the
  link to the family guide works.

## 2026-12-31 A skill cataloger that writes working links

- Update `okhp3-skill-cataloger` to 1.8.0. With `--output`, links now start from
  the file that holds the table. Before, a table written to a root README linked
  to paths that did not exist.
- `--check-current` finds README tables, `FAMILY.md` files and catalog metadata
  that no longer match the skills. `--check` still validates only.
- A line break or a `|` in a summary no longer splits a table row. The Language
  Mediation and Social Posting rows in the root README were broken this way.
- A run that finds nothing to change leaves every file alone, dates included.
- `--full` stops in a repository whose only packages sit in a root `skills/`
  folder. Before, it replaced the README table with an empty one.
- The script runs on Python 3.9 again, as its guide says. CI now runs its tests.

## 2026-12-30 Process skills that follow their own rules

- Sync five process-capture packages from [BPMN for Mermaid at ff02eeb](https://github.com/OKHP3/mermaid-diagram-bpmn/commit/ff02eeb4bd793d461620002cc278541b20ca9b73):
  `okhp3-stakeholder-and-role-mapping` 0.5.0, `okhp3-raci-governance-matrix` 0.4.0,
  `okhp3-decision-model-authoring` 0.3.2, `okhp3-process-narrative-authoring` 0.5.1
  and `okhp3-visual-process-modeling` 0.7.3.
- The stakeholder and RACI scripts now warn about unknown actor types, unknown
  influence values, nobody consulted, and an accountable role that does not own
  the process. The diagram repair script leaves front matter and settings blocks as
  the author wrote them.

## 2026-12-30 Class names from the ReFolDec registry

- Update the class library in `okhp3-mermaid-governance`, now 1.2.0, to eight
  role names from the [ReFolDec registry](https://github.com/OKHP3/refoldec/blob/main/semantic-class-registry/SEMANTIC-CLASSES.md).
  `process` becomes `step`, `dataStore` becomes `data`, `event` becomes `startend` or
  `control`, and `annotation` becomes `note`. `system` is new. A project that
  already declared other names keeps them.

## 2026-12-30 The article's test as a skill

- Add [`diagram-review-claims`](../universal/diagram-review-claims/) 0.1.0. It checks one
  process diagram with three tests drawn from
  [The First Diagram Is Usually a Liar](https://overkillhill.com/writings/first-diagram-is-a-liar/):
  follow every "no", name who decides, find the exception. Draftable, development
  cases not run. The catalog now lists 431 distribution skills in 24 active families.

## 2026-12-30 Database diagrams that read the right way round

- [`mermaid-diagrams`](../community/mermaid-diagrams/): the ER guide had the two
  relationship lines swapped. A solid line (`--`) is identifying and a dashed line
  (`..`) is not. The guide also listed two symbols that Mermaid rejects (`NN` and
  `}{`) and one example with keys that don't parse. All its examples now parse.
- [`okhp3-database-cartographer`](../universal/okhp3-database-cartographer/) 1.2.0: a
  nullable foreign key now makes the parent optional (`|o--o{`). It used to change the
  child side and draw every parent as required. The child side starts at zero, because
  no foreign key makes a parent have a child. The guide says how to read keys with
  several columns, a relationship can mark itself as identifying, and types such as
  `NUMERIC(10, 2)` no longer break the diagram, nor do table names such as `class`.
  The inventory loop runs on SQL Server, where SQLAlchemy can't list unique
  constraints by themselves. The converter has its first tests.
- One node in the flowchart guide is renamed from `Env` to `EnvType`, because the
  package scanner seems to read it as the shell command `env` and stop there. The
  binary search example now parses.

## 2026-12-30 Mermaid skills use process-map

- Sync `okhp3-mermaid-bpmn` and `okhp3-mermaid-core`, both now 0.4.2, from
  [Theme Builder #185](https://github.com/OKHP3/mermaid-theme-builder/pull/185)
  (`8cb524c`). The guides start a BPMN for Mermaid diagram with `process-map`.
  The older `bpmn-beta` spelling is still recognized.

## 2026-12-30 Readable centered pie legends in older Mermaid

- Update `okhp3-mermaid-theme-builder` to 0.7.3 from
  [Mermaid Theme Builder #180](https://github.com/OKHP3/mermaid-theme-builder/pull/180)
  (`fdb37a2`). Version 0.7.2 could make a centered pie legend hard to read in
  Mermaid before 11.16, which draws that legend beside the pie. The theme now
  picks colors that suit the Mermaid version it writes for.
- The same copy recognizes `process-map`, the current first word of a BPMN for
  Mermaid diagram, as well as the older `bpmn-beta`.

## 2026-12-30 Process skill scripts the security scan can read

- Sync eighteen process-capture packages from [BPMN for Mermaid at ac29c9d](https://github.com/OKHP3/mermaid-diagram-bpmn/commit/ac29c9dcf6b2f67ac20e1abf408b1fe4774312e2).
  Their scripts and tests are written so that both scanners behind the
  package security check read every file to the end. Only scripts and tests
  change. The instructions, package versions and results stay the same.

## 2026-12-30 Skill headers and the Agent Skills format

- Check every `SKILL.md` header on each pull request with
  [`skills-ref`](https://pypi.org/project/skills-ref/), the reference validator of the
  [Agent Skills specification](https://agentskills.io/specification).
- Fix the seven project skills under `.agents/skills/` that it rejected. The
  repository address moves into `metadata` and now names the right account.
- Leave eight imported community skills as their authors wrote them.
  `docs/skill-format-exemptions.json` lists the extra fields each one may have. This
  covers the rest of #374.

## 2026-12-30 Process maps and missing stakeholder details

- Sync eight process-capture packages from [BPMN for Mermaid at f44731b](https://github.com/OKHP3/mermaid-diagram-bpmn/commit/f44731bd3240f7ab0cb2ec3acd9c9873eac9ed4c).
  The diagram readers recognize `process-map` and warn about the older
  `bpmn-beta` spelling. The reverse reader keeps labels such as `001` as text.
- Leave missing stakeholder details unrecorded and correct the decision
  table and responsibility matrix examples. The catalog still lists
  430 distribution skills in 24 active families.

## 2026-12-30 BPMN reference ownership

- Clarify which guide files belong to Mermaid Core and which registry belongs
  to the user's project. The five bundled references remain unchanged.
  Source is [Theme Builder #183](https://github.com/OKHP3/mermaid-theme-builder/pull/183)
  at `6d6a599`. The package version remains 0.4.1.

## 2026-12-30 Remove the archived red-teaming drafts tarball

- Delete `cloud_skills.tar` from the 2026-09-19 archive at the owner's request and
  update that archive's manifest and README. Git history still holds the file.

## 2026-12-30 OpenClaw package headers

- Use block lists for the three packages that require executables. Omit empty
  requirements from the other five packages. The executable names, order and
  skill instructions remain unchanged. This addresses the OpenClaw part of #374.

## 2026-12-30 Process skills from BPMN for Mermaid

- Replace ten process-capture packages owned by OKHP3/mermaid-diagram-bpmn
  with exact copies of `026660e`:

  | Package | From | To |
  |---|---|---|
  | `okhp3-bpmn-to-process-narrative` | 0.2.2 | 0.2.4 |
  | `okhp3-elicitation-interviews` | 0.3.0 | 0.7.0 |
  | `okhp3-process-gap-exception-analysis` | 0.3.0 | 0.3.0, new instructions |
  | `okhp3-process-intake-and-scope` | 0.3.0 | 0.5.0 |
  | `okhp3-process-narrative-authoring` | 0.3.0 | 0.5.0 |
  | `okhp3-process-validation-scoring` | 0.3.0 | 0.3.1 |
  | `okhp3-raci-governance-matrix` | 0.3.0 | 0.3.1 |
  | `okhp3-sipoc-generation` | 0.3.0 | 0.4.0 |
  | `okhp3-sop-work-instructions` | 0.3.0 | 0.4.1 |
  | `okhp3-visual-process-modeling` | 0.4.0 | 0.7.1 |

- `okhp3-visual-process-modeling` can now open BPMN 2.0 files as text and save
  diagrams as BPMN 2.0 files. Its report names what was changed or left out.
  Since 2026-12-31 the routing index, the family page and the Forge process
  stack say so too, and Forge search lists skills that hold the typed words
  before near-spellings, so a search for Signavio or Bizagi finds this one.
- Three packages now carry evaluation cases that have not been run, so the
  catalog counts them as `not-run` and no longer as `local-checks`.
- Inventory unchanged: 430 distribution skills in 24 active families.

## 2026-12-30 BPMN text import and process maps

- Sync six scripts from [BPMN for Mermaid](https://github.com/OKHP3/mermaid-diagram-bpmn/compare/026660e...41ee466).
  The file converter keeps text in formatted notes and descriptions, separates
  adjacent table cells and preserves words split by inline formatting.
- The narrative, validation and visual modeling packages now accept both
  `process-map` and `bpmn-beta` headers. Package versions are unchanged.

## 2026-12-30 Mermaid diagrams for multiple audiences

- Update `okhp3-mermaid-core` and `okhp3-mermaid-bpmn` to 0.4.1 from
  [Mermaid Theme Builder #179](https://github.com/OKHP3/mermaid-theme-builder/pull/179)
  (`4b4681a`). Both packages explain how to show different levels of detail
  from one `bpmn-beta` source and when to draw separate flowcharts.
- For an importable BPMN 2.0 file, the Mermaid BPMN skill directs readers to
  `okhp3-visual-process-modeling`.

## 2026-12-30 Mermaid chart and sequence colors

- Update `okhp3-mermaid-theme-builder` to 0.7.2 from
  [Mermaid Theme Builder #178](https://github.com/OKHP3/mermaid-theme-builder/pull/178)
  (`18952c8`). The theme now chooses legend text for the color behind it on
  a pie chart and sets a background for uncolored sequence diagram boxes.

## 2026-12-30 Remove an archived restoration script

- Delete `skillz_restore.py` from the 2026-09-19 archive at the owner's request and
  update that archive's manifest and README. The current red-teaming skills are
  unchanged. Git history still holds the file.

## 2026-12-30 Current process skills in the support folder

- Replace three retired support copies under `.agents/skills/` with the skills that
  succeeded them: `okhp3-future-state-change-strategy`,
  `okhp3-publication-handoff-packaging` and `okhp3-process-gap-exception-analysis`.
  Refresh the four process skills they work with. All seven match
  [BPMN for Mermaid at ac29c9d](https://github.com/OKHP3/mermaid-diagram-bpmn/commit/ac29c9dcf6b2f67ac20e1abf408b1fe4774312e2).
  `okhp3-process-capture` stays, because the catalog names it as Project Compass's
  project-local companion.

## 2026-12-29 Dispatch Desk rule gaps

- Routing: the tier now comes before the category default, so a local executor
  that can do the step wins over a frontier default. A roster with one frontier
  assistant no longer ends in "nobody can do it", and a step for an outside
  person has a place.
- Closing: a row the owner finished themselves can go to Ready to verify from any
  open status, not only from Now.
- Review: a row whose awaited item arrived but still has work left is marked
  "ready to resume", not "looks done".
- `dispatch-capture` and `dispatch-review` move to 0.1.1. `dispatch-route`,
  `dispatch-claim`, `dispatch-handoff` and the `dispatch-desk` plugin move to
  0.1.2. Add four cases.

## 2026-12-29 Dispatch card approval rule

- The pasted Dispatch card now tells the assistant to ask before any act that
  reaches someone else, publishes, spends money, signs, deletes or can't be
  undone, even when the card's gate list leaves it out. Version 0.1.0 relied on
  the list. Codex found this in its review of pull request 400.
- `dispatch-route`, `dispatch-claim`, `dispatch-handoff` and the `dispatch-desk`
  plugin move to 0.1.1. Add one case for a missing gate.

## 2026-12-29 Dispatch Desk family

- Add `dispatch-desk/` with five skills at 0.1.0: `dispatch-capture`,
  `dispatch-route`, `dispatch-claim`, `dispatch-handoff` and `dispatch-review`.
  They let several assistants, local agents and people work from one task hub.
- Add a `dispatch-desk` plugin to `.claude-plugin/marketplace.json`.
- Add `scripts/sync-dispatch-contract.mjs`, which keeps the shared contract
  identical in every skill.
- Add the noun `dispatch` and the verbs `claim` and `handoff` to the naming
  vocabulary.
- Structural validation only. The 28 synthetic cases have not been run as a
  benchmark.
- Inventory: 430 distribution skills in 24 active families.

## 2026-12-26 Project doc audit skill

- Add `okhp3-project-doc-audit` 0.1.0 under `universal/`. It has no evals yet.
- Inventory: 425 distribution skills in 23 active families.

## 2026-12-26 Catalog descriptions and stale guidance

- Cataloger 1.7.2 reads YAML block scalars with indicators, such as `>-`.
  Thirteen README rows showed `>-` in place of a description.
- Add `red-teaming/` and `replit/` to the repository map in `AGENTS.md`.
- Correct `docs/BACKLOG.md` notes that described old family contents and the
  removed `SKILLS.md` catalog. Maturity levels were not reassessed.
- Remove the README claim that the Review Desk has no tests or CI coverage.

## 2026-12-25 LinkedIn job search

- Update `okhp3-linkedin-job-search` to 0.2.0. Separate supervised search from
  offline alert intake, check Premium insights against candidate evidence and
  verify each authorized save before handing off for review.
- Add a private feedback workflow and an optional offline counter with synthetic
  tests for overlaps, incomplete evidence and individual decisions.

## 2026-12-25 Decision memos and model answer comparison

- Add `record-author-decision` 0.1.0 to `universal/`: a decision memo with one
  recommendation, or a record of a decision already made, in any host.
- Add `localai-compare-answers` 0.1.0 to `universal/`: score model answers to
  the same prompt and pick a model for that task type.
- Both come from the unpublished September Open WebUI family, rewritten without
  that host's tool names. Structural validation only. The six development cases
  have not been run.
- Inventory: 424 distribution skills in 23 active families.

## 2026-12-25 Mermaid skills visible to installers

- Add `.claude-plugin/marketplace.json`, which declares the ten Mermaid family
  skills. The default `npx skills add` listing showed none of them before.
- Add an install section with one BPMN diagram to the README.

## 2026-12-25 Texas property tax records skill (seed)

- Add `propertytax-find-records-texas` 0.1.0 under `glee-fully/`, with its
  research notes from `glee-fully/organized-life/`. It sends a Texas homeowner
  to the official county and state records and stops at a checklist. A fuller
  skill follows later. No evaluation has been run.

## 2026-12-25 Non-skill folders staged for deletion

- Move seven folders without a `SKILL.md` out of the skill families into
  `docs/pending-deletion/`, keeping their paths. Nothing is deleted. The README
  there says what to check first.

## 2026-12-25 Skillz Forge landing page address

- Name `overkillhill.com/skillz-forge/` as the public landing page in
  `AGENTS.md`, `docs/PUBLIC_SURFACES.md` and `docs/PUBLISHING.md`.

## 2026-12-25 Pilot rename of the language-mediation family

- Rename the five translation skills under `docs/naming-standard.md`:
  `okhp3-translation-en-us-<pair>` becomes `locale-translate-<target>`. The
  British English skill now ends in `en-gb`, its real locale tag.
- Keep each old name in `metadata.legacy-names` and add one-hop redirects to
  `docs/skill-migrations.json`. Installed copies keep their old names until
  they are reinstalled.
- `okhp3-i18n-page-sync` and `okhp3-i18n-page-release` now point to the new
  names. Dated records keep the names they were written with.

## 2026-12-25 Shared library access for local agents

- Add `okhp3-skillz-library` 0.2.0 to `universal/`: search this library, load
  one skill on demand, and save a draft without publishing it.
- Structural validation only. The three development cases have not been run.
- Inventory: 421 distribution skills in 23 active families.

## 2026-12-25 Hermes Agent upkeep

- Add `okhp3-hermes-agent-upkeep` 0.1.0 to `universal/`: check, update, verify,
  repair or roll back a self-hosted Hermes Agent on macOS with a local model.
- Structural validation only. The three development cases have not been run.
- The security scan reports PE3 and RA1. Both match safety rules in the text:
  never read the .env file, and keep approval on for skill edits.
- Inventory: 420 distribution skills in 23 active families.

## 2026-12-25 One standalone line in the OpenClaw LinkedIn drop

- `okhp3-openclaw-linkedin-drop` 0.1.1 drafts connected paragraphs and allows
  at most one standalone line. A library search found it still asking for
  several after the MurderBird change on 2026-12-23.
- Add a [closeout record](closeouts/assistant-directive-audit-2026-12-25.md)
  with the method used to audit standing instructions across AI assistants.

## 2026-12-25 LinkedIn scheduled-queue readback

- `okhp3-linkedin-publish-ops` 1.2.1 adds two observed behaviors. The scheduled
  list shows only an audience icon, and Modify schedule on a group post can
  reopen with the last-used group selected, so the target group is now logged
  at scheduling time and reset before a schedule change is saved. Opening Edit
  post and then discarding leaves a scheduled post unchanged, which makes it a
  safe way to read queued text.

## 2026-12-24 Machine-wide sweep for the repository janitor

- `okhp3-repository-janitor` 0.3.0 adds `repo_sweep.py`, which finds clones,
  linked worktrees and folders without Git anywhere on a computer. It compares
  their contents with live GitHub history and combines results from several
  computers into one ledger.
- Tested on Linux with synthetic repositories only. Windows and macOS runs, and
  clones whose repository was consolidated elsewhere, remain open limits.

## 2026-12-24: Skill name lint in warn mode

- Add `docs/naming-standard.md`, the frozen verb and noun lists in `docs/naming-vocabulary.json`, `scripts/lint_skill_names.py` with tests, and the `Skill name lint` workflow.
- The lint starts in warn mode: it annotates non-compliant names and never fails a build. Families migrate one pull request at a time, starting in the repository that owns the skill; removing `mode` from the vocabulary turns the lint into a hard gate.
- No skill is renamed in this change.

## 2026-12-24 Process skills at the state of their origin

- Replace the 16 process-capture packages owned by OKHP3/mermaid-diagram-bpmn
  with exact copies of `15d5b1f`. The copies here taught an older `bpmn-beta`
  syntax than the plugin reads.
- Add two packages from the same origin: `okhp3-bpmn-to-process-narrative` and
  `okhp3-bpmn-recoverability-audit`.
- Trim the surface baseline by the differences this removes.

## 2026-12-24 Catalog discovery and verification

- Cataloger 1.7.1 reports nested skill packages that the selected catalog
  layout would silently omit. Listing detects those paths without certifying
  package metadata.
- Foundry 3.1.2 retains dated synchronization receipts as historical evidence.
  Preflight checks the current receipt against the current package files.
- The project catalog now lists 56 support packages. Moving the promotion
  package up one directory made it discoverable. The distribution count is
  unchanged.

## 2026-12-24 OpenClaw research packets

- In `okhp3-openclaw-research-packet` 0.1.1, each finding records the population,
  task, version or time period its source covers. The evaluation checks that
  scope before a writer reuses the finding.

## 2026-12-24 Lockfile local-tool guard

- Reject pnpm lockfile importers that point into a machine-local pnpm tool
  installation. These entries are created by a local package-manager bootstrap
  and do not belong in the workspace lock.

## 2026-12-24 Committed skill comparisons

- Compare Git revisions directly in both skill surface jobs. Record the exact
  commits and include executable modes and link targets in comparisons.
- Require an exact match for named mirrors on request. Refuse baseline updates
  when a comparison disappears, an owner changes, or a difference grows.
  The [ledger](SKILL-SURFACES.md) explains both checks.

## 2026-12-23 Skill surface ledger

- Add [`SKILL-SURFACES.md`](SKILL-SURFACES.md), a ledger of every place a
  skill package lives across four repositories, and a check that compares each
  copy with one declared owner. Ownership follows the `origin` already recorded
  in package frontmatter.
- Record the 164 existing differences in a baseline that may only shrink. New
  drift fails on pull requests here and in a weekly comparison across the
  stack. No skill package changed.

## 2026-12-22 MurderBird rhythm rule

- Align the MurderBird family with the `flowing` profile in
  `okhp3-linkedin-voice`: connected paragraphs and at most one standalone line.
  Thesis forge and hook and close move to 0.1.1. Argument audit is unchanged,
  because its rule covers quoting an author's text.

## 2026-12-19 Career Canon résumé count checks

- [Sync both résumé graders and the quality gate rubric](career-canon-count-boundaries-sync-2026-12-19.json).
  Scorer 2026-12-19.1 distinguishes “five years managing teams” from
  “five teams” in both source material and drafts. It skips “six hundred
  users” without treating that phrase as evidence for “six users.”

## 2026-12-18 Career Canon résumé truth and pairing checks

- [Sync seven packages with Resume Representative](career-canon-truth-sync-2026-12-18.json).
  Targeted résumé 1.3.0 keeps actor-less outcomes actor-less, keeps inferred
  claims out of drafts, holds drafts with open claims back from "ready to send"
  and adds a best-of merge procedure.
- Evidence reconciliation 1.1.0 adds a `widen` disposition and high-risk claim
  classes. The quality gate 0.3.0 and corpus perfection 0.2.3 share scorer
  2026-12-18.1, which checks small counts of named things.
- Interview follow-up 1.2.0 adds a paired-attachment check. Career evidence
  canon 1.1.0 lists artifacts that still carry corrected wording.

## 2026-12-18 Career Canon application capacity and evidence

- [Sync three packages with Resume Representative](career-canon-capacity-sync-2026-12-18.json). Application capacity 0.1.0 prioritizes applications under an employer limit.
- Submission proof 1.2.0 rechecks affected drafts and dependent fields. Status reconciliation 1.8.0 preserves completed updates when resolving tracker exceptions.
- Career Canon now contains 51 shared packages and five Skillz originals. The LinkedIn DM package remains in Social Posting.

## 2026-12-18 Career Canon preparation filing

- [Synchronize 37 opening-related packages](career-canon-prep-sync-2026-12-18.json)
  from Resume Representative. Apply the same filing rule to the Skillz-owned
  addendum, recruiter check and referral tracker.
- File all authorized role, application and interview preparation in the
  matching role's direct `supporting-details` child. Verify file identity and
  parent before linking. Preserve final résumés, native drafts and shared records.
- Decoder file mode requires a verified role directory and a new JSON name.
  Template creation requires an explicit unused destination. No existing
  applicant files are migrated.

## 2026-12-18 LinkedIn post audience checks

- `okhp3-linkedin-publish-ops` 1.2.0 makes the audience a required bundle field and a hard readback gate. In an observed run, the feed composer's visibility button read "Post to Anyone" while the menu still had the last-used group selected, so a post meant for the public feed was scheduled to a group. The skill now reads the selected option in the open menu (not the label), rereads it after any media change and just before Schedule or Post, and verifies the scheduled entry's audience icon (globe for Anyone, people icon for a group).
- It also documents that changing a scheduled post's audience requires removing its images or video first and re-attaching them (a document post is recreated instead, since a scheduled post cannot take a document back), that the scheduled list can lag right after scheduling (reload before concluding an entry is missing, never reschedule on a stale read), and that a past-due group entry may be waiting on the group admin rather than stuck. The browser adapter adds feed-post image upload notes, including file-input capture and the fallback when an embedded browser pane has no upload action. The manual handoff adds the audience step and a change-audience path. Two development evals cover the sticky group default and the in-place fix.
- `okhp3-linkedin-browser-ops` 1.1.4 adds two failure modes (trusting a control's label over its state, and concluding failure from a stale list), the post composer audience selectors, and one development eval.
- Evidence: one observed live run, corrected in place, and structural validation only. No benchmark or holdout.

## 2026-12-17 Career Canon interview thank-yous

- [Mirror interview follow-up draft 1.1.0](career-canon-interview-sync-2026-12-17.json). Detailed thank-yous connect one takeaway with work the candidate can show and a benefit the team could test. Short notes and next-step inquiries remain available.
- Add two fictional emails and six development cases covering attribution, privacy, audience, brevity, role separation and revision readback. Native email behavior remains unverified.

## 2026-12-14 Career Canon application workflows

- Mirror [six packages](career-canon-portal-sync-2026-12-14.json) from Resume Representative. Career Canon now contains 55 skills, with 416 distribution skills in 23 families.
- Extend action gates 1.1.0, answer bank 0.2.0 and completion 0.4.0 with scoped decisions, event-specific dates and verification of dynamic fields after saving.
- Extend status reconciliation 1.7.0 and saved opportunity triage 1.2.0 with structured checkpoints, separate listing and role counts, and an optional local JSON queue checker.
- Add shared application files 0.1.0 for read-only assessment of shared defaults, exposure and file capacity. Development cases and local validation do not establish live portal behavior or performance.

## 2026-12-13 Client firewall retirement checks

- Update `okhp3-client-firewall` to 0.1.1. A retired party's aliases and restrictions remain in the private register. Restricted items are refused. Other retired matches and retired default destinations require owner review before any write.
- Add four synthetic development cases covering an alias alone, a party-specific restriction, a mixed note, and a retired default lane. The eleven cases are design examples. Live behavior and unseen holdouts remain untested.

## 2026-12-13: LinkedIn group run lessons

- Fold lessons from a 20-group posting run into five Social Posting packages; inventory unchanged (415 distribution skills in 23 families).
- `okhp3-linkedin-group-sweep` 0.2.0 adds:
  - a many-group mode that plans comments or original group posts across days;
  - language, commercial, and region filters;
  - a claim-trace table before approval, with the claim patterns that slipped past review (chronology, self-contradicting counts, unreported effects and habits, whole-versus-part, stale relative dates);
  - live-versus-pending status tracking and archiving.
  It also states that randomized timing, staged typing, and media re-attach meant to make automation look manual are declined. Three development evals cover these.
- `okhp3-linkedin-publish-ops` 1.1.0 covers group posts with images: attach media before typing (attaching after typing reverted drafts twice), upload a set in one selection, and read the live or pending toast. It adds a group-post kit to the manual handoff and a rule that many-group work is separate approvals over days.
- `okhp3-linkedin-browser-ops` 1.1.3 adds group composer selectors and two failure modes: Backspace-count word swaps that delete a space, and querying a messaging overlay instead of the composer.
- `okhp3-linkedin-post` 2.5.0 calibrates length and shape to the author's recent posts, varies a batch, and adds a claim check.
- `okhp3-linkedin-carousel` 1.1.0 notes that group composers take images, not documents, and to keep the local renderer when an external image tool fails.
- Evidence: one observed live run (operator mode, per-item text approval) and structural validation only. No benchmark or holdout.

## 2026-12-12: Client firewall intake gate

- Add `okhp3-client-firewall` 0.1.0 to knowledge-operations (14 packages; 415 distribution skills in 23 families). It sits in front of capture when material may belong to an employer, client, or partner: classify by party, stop on restricted content (non-public internal material, credentials, third-party personal data), split mixed items so the personal slice carries no party cues, route each slice to an owner-approved destination, and return a structured capture. A retirement procedure archives a party lane when an engagement ends instead of deleting it. A boundary register template ships as an asset; filled registers stay private.
- Generalized from a private single-engagement intake agent; no party is named in the package. Evidence: seven synthetic development evals and structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: ZipRecruiter job board

- Mirror `okhp3-ziprecruiter-job-board` 0.1.0 into Career Canon (54 packages; 414 distribution skills in 23 families). One package with profile, résumé, search and apply lanes for ZipRecruiter: one active résumé that every application and the résumé database receive (swap, apply, restore), profile lists that replace rather than merge, a wide search scored off the platform, 1-Click Apply treated as the submission, and external applies the platform does not track. Every platform fact carries an evidence label. FoundRy Resume Representative remains canonical. Hashes are in `docs/career-canon-ziprecruiter-sync-2026-12-12.json`.
- `career-canon/FAMILY.md` names it beside the Snagajob, Indeed and Monster adapters. Manifest counts regenerated with `build-catalog.js`; Forge public catalog data is left to the publishing workflow.
- Evidence: twelve synthetic development cases, not run, in the job-board eval schema, and structural validation only. No live-account run, benchmark or unseen holdout.

## 2026-12-12: Notion capture preservation, batch 2

- Promote thirteen private Notion captures into nine `references/` files inside six existing packages; no new packages, inventory unchanged (413 distribution skills in 23 families). `okhp3-notion-capture-router` gains the canonical capture-and-route protocol (four protocol captures consolidated: seven steps, Boundary Gate, V3 dual-domain routing and multi-relation schema, version lineage) and the Concept Foundry intake funnel. `okhp3-notion-core` gains the connector container boundary and an MCP connector inventory pattern with every endpoint, host and identifier removed. `okhp3-custom-gpt-builder` gains a merged mega-versus-meta prompt comparison (two duplicate captures). `okhp3-copilot-studio-skill-foundry` gains the Custom GPT incubator and eval-portability reference. `okhp3-chatgpt-project-migration` gains the AI conversation export vault and the history salvage, local refinery and governed-memory reference. `okhp3-research-file-renewal` gains the RAG file publication standard.
- Each touched SKILL.md gets a one-line pointer; the Custom GPT builder MANIFEST inventory gets a row. Sources are cited by capture title only. Employer and personal details were generalized or removed; inferred lines are labeled.
- Evidence: structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: Monster job board adapter

- Add `okhp3-monster-job-board` 0.1.0 to Career Canon (53 packages; 413 distribution skills in 23 families) as an exact mirror of AskJamie FoundRy Resume Representative. It adapts the career skills to Monster in four lanes (profile and visibility, résumé upload, search and saved searches, applying) and keeps a dated facts ledger that labels every platform fact sourced, observed or unverified. Every upload, alert, application and attestation stays behind the user's yes. Hashes are in `docs/career-canon-monster-sync-2026-12-12.json`.
- Evidence: eight synthetic development evals and structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: Indeed job board adapter

- Add `okhp3-indeed-job-board` 0.1.0 to Career Canon as an exact mirror of its FoundRy source (52 packages; 412 distribution skills in 23 families). It is a board adapter: it records Indeed's documented limits and observed quirks for profile visibility, the single uploaded résumé file, search syntax, job alerts, apply routes and status tracking, and routes each step to the existing board-neutral Career Canon packages. The saved-search and alert method is written board-neutral so other boards can reuse it.
- Authority stays a hard gate: the adapter reads by default, and uploading, consenting, attesting or submitting needs the candidate's explicit yes for that opening and action. An "apply automatically" instruction is a scope, not an approval.
- Facts are labeled documented (cited Indeed help pages, copy dates in `references/sources.md`), observed or unverified. No candidate data ships with the package. Hashes are in `docs/career-canon-indeed-sync-2026-12-12.json`.
- Evidence: eight design-ready development evals and structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: Direct-apply career skills

- Mirror three new AskJamie FoundRy packages into Career Canon (51 packages with the Snagajob and LinkedIn adapters; 411 distribution skills in 23 families), drawn from a live direct-apply search and written vendor-neutral: `okhp3-posting-verification` (stage 2: confirm an opening at the employer's own source before tailoring or applying), `okhp3-agency-representation-gate` (stage 6: screen a staffing agency's role, keep a written no-submission line, check for duplicate representation) and `okhp3-application-answer-bank` (stage 6: the candidate's own answers to recurring form questions with sensitivity classes).
- Re-mirror `okhp3-job-application-completion` 0.3.0: a portal-patterns reference and development cases A9 to A12.
- `okhp3-recruiter-legitimacy-check` 1.1.0 (Skillz-canonical): mass-blast and recalled-version signals, an `Intent` field, routing to the representation gate and posting verification, and two development cases.
- Hashes are in `docs/career-canon-direct-apply-sync-2026-12-12.json`. Evidence: structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: LinkedIn job-search adapters for Career Canon

- Mirror three new packages from AskJamie FoundRy Resume Representative into `career-canon/` (48 packages; 408 distribution skills in 23 families): `okhp3-linkedin-candidate-profile`, `okhp3-linkedin-job-search` and `okhp3-linkedin-application-route`, all 0.1.0. They carry LinkedIn-specific rules (refused hosted browsers, job IDs and reposts, alert emails as the feed, source verification at the employer, Open to Work title limits, Easy Apply versus company-site routes, stop at the review screen, what the Applied label proves) and route to the platform-neutral Career Canon packages and `social-posting/okhp3-linkedin-browser-ops` instead of copying them. Platform notes are tagged field or platform. FoundRy remains canonical. Hashes are in `docs/career-canon-linkedin-sync-2026-12-12.json`.
- Evidence: synthetic author-visible cases marked not-run and structural hash verification only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-12: Snagajob job-board adapter

- Add `okhp3-snagajob-job-board` 0.1.0 to Career Canon as an exact mirror of AskJamie FoundRy Resume Representative (405 distribution skills in 23 families). It covers profile setup, the board résumé, calibrated search, read-only scheduled scans and supervised applying on Snagajob, and routes each method step to existing Career Canon packages. Snagajob facts are dated and labeled by evidence (public page, partner docs, connector observation, unknown). A board-neutral calibration probe set and a search criteria template ship with it. Upload, screening answers, attestation and submit each wait for the candidate's yes for that opening. Hashes are in `docs/career-canon-snagajob-sync-2026-12-12.json`.
- Manifest counts regenerated with `build-catalog.js`; Forge public catalog data is left to the publishing workflow.
- Evidence: eight synthetic development cases, not run, and structural validation only. No benchmark, unseen holdout or live acceptance.

## 2026-12-11: LinkedIn group sweep

- Add `okhp3-linkedin-group-sweep` 0.1.0 to Social posting (42 packages; 404 distribution skills in 23 families). It reads one group's recent feed, scores each post for fit with a runtime-supplied experience packet before checking author reach, and returns a ranked, paced comment plan. Drafting stays with `okhp3-linkedin-comment` and `okhp3-linkedin-voice`. Approved posting stays with `okhp3-linkedin-browser-ops`. Packet-only fact-lock, per-item approval, capped profile reads, and theme diversification are part of the contract.
- `okhp3-linkedin-browser-ops` 1.1.2 records December comment-editor observations: focus the `role=textbox` editor by element rather than by coordinate, type with keyboard input, read the text back before submitting, and confirm the closing phrase renders and persists.
- Evidence: six design-ready development evals and structural validation only. No benchmark, unseen holdout or live acceptance run.

## 2026-12-10: Four prompts promoted from private working notes

- Add `okhp3-critical-review-mode` to `knowledge-operations/`: a skeptical pre-promotion review with a five-level severity dial, typed defects and exact fixes.
- Add `okhp3-human-ideation-distillation` to `context-extraction/`: human-only ideation with a per-turn truth gate and a closeout that excludes assistant content from the canonical artifact.
- Add `okhp3-caricature-brief` to `career-canon/` as a Skillz-canonical package: a privacy-safe illustrated caricature prompt. The original subject's personal details are replaced with placeholders.
- Add `okhp3-token-aware-routing` to `universal/`: routing across AI tools so cheap capacity reduces ambiguity before execution. Partial promotion: the source's maturity model, build-agent directive and prompt library were not recovered and are not reconstructed.
- Inventory: 403 distribution skills in 23 active families. Manifest counts regenerated with `build-catalog.js`; Forge public catalog data is left to the publishing workflow.
- Evidence: structural validation only. No live benchmark, unseen holdout or native-host acceptance.

## 2026-12-09: Résumé template and provenance stamp

- Re-mirror five Career Canon packages from AskJamie FoundRy: `okhp3-targeted-resume` 1.2.1, `okhp3-resume-quality-gate` 0.2.1, `okhp3-resume-corpus-perfection` 0.2.1, `okhp3-resume-generator` 0.1.3 and `okhp3-role-master-resumes` 0.3.1. Every Word résumé these skills produce starts from a placeholder template (`build_resume_template.py`, shipped as code) and is stamped before review: one footer line with the prepared date and page numbers, and organizing values in the file's properties only (company, title as posted, requisition, posting link, description name and hash, application date, status, version, parent). The stamp refuses local paths and keyword lists, and the quality gate checks it before delivery. No candidate data ships with the packages. Hashes are in `docs/career-canon-stamp-sync-2026-12-09.json`.

## 2026-12-09: Bundle-reference wording for the security scan

- The first full Skillz Shield scan found 175 packages where NVIDIA SkillSpector reported `reference_missing`: SKILL.md named a file the package does not ship, almost always a file in the user's project or one the skill writes at run time. Prose in 113 SKILL.md files now names those files in plain text or as a name under a code-formatted folder. Unquoted frontmatter values such as `consumes: pns.yaml` say the same thing in YAML.
- Fix 12 cross-skill paths in the Mermaid and Outcome-modeling families to sibling-relative form (`../okhp3-mermaid-core/references/...`).
- 59 packages now resolve every reference locally. The other 116 keep references that rewording would break or misstate: commands in fenced blocks, quoted prompt text, and dotted identifiers that the scanner mistakes for files (`Assert.Equal`, `en.asad`, version numbers). Those wait for line-level review records.
- Packages whose current SKILL.md bytes are pinned by release or review evidence are left unchanged: `okhp3-project-compass`, `okhp3-github-notification-maintainer`, `okhp3-repository-janitor`, `okhp3-replit-task-executor`, `okhp3-skill-promotion`, `okhp3-universe-map`. Career Canon mirrors change only at the FoundRy source.
- Wording only. No behavior, version or catalog count change.

## 2026-12-09: Job description decoder

- Mirror `okhp3-job-description-decoder` 0.1.0 into Career Canon (43 packages; 399 distribution skills in 23 families). It was the first package on the family backlog. FoundRy Resume Representative remains canonical.
- Re-mirror `okhp3-targeted-resume` and `okhp3-resume-generator`, whose eval sets now record their current versions and add a fact-ledger gate case.
- Re-mirror the résumé quality gate and corpus perfection: a requisition number carried by the target's folder or file name is no longer counted as an unverified claim.

## 2026-12-08: Career Canon family

- Add the `career-canon/` family (42 packages, 23 active families, 398 distribution skills). It gathers evidence-grounded career work in one installable home and adds a stage map with a cross-family composition index (`career-canon/FAMILY.md`).
- Move eight career packages from `askjamie/` (résumé generator, role master résumés, lifetime career reference, job application completion, interview questions, interview evidence map, coaching engagement, professional headshot) and three from `universal/` (career addendum, recruiter legitimacy check, network referral tracker). Location only; content unchanged. The old directories are README-only compatibility pointers.
- Mirror the rest of AskJamie FoundRy Resume Representative exactly, including the new résumé quality layer (`okhp3-resume-quality-gate`, `okhp3-resume-corpus-perfection`, `okhp3-resume-screen-simulation`), `okhp3-targeted-resume` 1.1.0 and `okhp3-resume-generator` 0.1.1. FoundRy remains the canonical refinement location. Hashes are in `docs/career-canon-family-sync-2026-12-08.json`.
- Mirror `okhp3-application-status-reconcile` and `okhp3-application-submission-proof`, renamed at the source from `okhp3-application-status-reconciliation` and `okhp3-application-submission-evidence` to fit the 36-character package-name limit. `okhp3-linkedin-dm-reconcile` stays in `social-posting/`.
- Evidence: structural validation and hash equality only. No live benchmark, unseen holdout or native-host acceptance.

## 2026-12-02: LinkedIn outreach evidence and queue reconciliation

- Network plan and connection note 1.1.1 preserve exclusion screening and separate discovery from verified relationship state. A required two-post check leaves the note blank if evidence is missing; a labeled profile fallback applies only when allowed.
- LinkedIn browser ops 1.1.1 keeps invitations and corrections owner-operated and preserves approved non-invitation actions.
- Notion row write 1.2.1 retains hosted connector property shapes and human-owned approval. Overlapping writers and uncertain updates require proof before another write.

## 2026-12-02: LinkedIn outreach cycle lessons

- Fold lessons from a live outreach cycle into four existing packages instead of adding new ones. No new skill, family, or catalog count change.
- `okhp3-linkedin-connection-note` 1.1.0: a hook ladder with a labelled profile-based fallback when a recipient has no recent post, a low-odds flag that suggests a follow for very high-reach names, and gate checks for indirect employer identifiers, links, fragment runs, and flattery-first notes.
- `okhp3-linkedin-browser-ops` 1.1.0: an owner check on the invite control, because suggestion panels carry their own invite controls in the main page region; immediate withdrawal and disclosure when an invitation reaches the wrong person; spaced profile reads; and a decline for timer-driven sending meant to look human.
- `okhp3-linkedin-network-plan` 1.1.0: an organization exclusion screen over full experience history, including former members and older brand names, and a tracker lifecycle that keeps approval with the sender and limits scheduled runs to intake and drafting.
- `okhp3-notion-row-write` 1.2.0: hosted MCP flattened write shapes for checkbox and date, a title check before every update, a rule that human-decision fields are written only by that human, and removal of a duplicated validation section.
- New development eval cases cover each change. Evidence stays `not-run`; no with-skill/without-skill run or holdout was executed.

## 2026-11-25: Local AI stack upgrade

- Add `universal/okhp3-local-ai-stack-upgrade`, the distribution copy of the upgrade routine from the Mac Studio Local AI Workbench (canonical source: `OKHP3/mac-studio-local-ai-workbench`, `skills/okhp3-local-ai-stack-upgrade/`). It checks a single-host local AI stack against upstream release APIs, upgrades one container at a time with a database copy, a kept `NAME-prev` rollback and automatic rollback on a failed health check, verifies loopback and tailnet exposure, retires rollbacks after a soak, and scans docs for machine identifiers before publication.
- Maturity is draftable. The five helper scripts pass 19 standard-library tests, including a simulated Docker run of every upgrade outcome; no live agent benchmark exists and the generalized container script has not yet run against a real Docker host. An installable bundle and receipt are published under `artifacts/skill-bundles/`.
- The first Skillz Shield scan flagged the package's network use. The optional GitHub token header was removed, upstream lookups are now limited in code to `api.github.com` and `hub.docker.com`, and every network destination is declared in the skill. The final bytes then pass the Skillz Shield scan outright (both engines complete, no high or critical findings), so no review record was needed; the bundle receipt records that run.
- Scanner findings were cleared at the source: network access is declared in the compatibility field, the description fits the 512-character limit, wording that read as self-modification was replaced, and every bundled reference resolves.
- Codex review fixes: environment values with spaces can no longer reach the log, a failed recovery now reports `RESULT=FAIL` instead of `ROLLED_BACK`, and exposure verification fails when `lsof` or `docker ps` cannot run. Each has a regression test.

## 2026-11-24: Project Compass 1.3.0

- Added per-claim intent records, deterministic file views and a documented adapter contract. Hardened repository evidence collection, managed writes and validation. The package includes portable installation instructions, behavioral evaluation records and a standalone prompt.

- Publish the installable package with a behavioral limit of supervised use. Final matched development scores were 8/12 with Compass and 2/12 without. The two critical cases remained below their required floors.
- Hold operational rollout pending package security review. The [Skillz Shield run](https://github.com/OKHP3/skillz/actions/runs/45348185516) returned incomplete coverage and 13 high or critical findings on the distributed bytes. The bundle receipt records the scanned source revision.

## 2026-11-20: Résumé Generator

- Add `askjamie/okhp3-resume-generator`, the portable distribution of the AskJamie FoundRy skill for tailoring a résumé to one opening. It ships with intake prompts, templates, worked fictional examples and evaluation cases. The package ends at delivery of the draft to the candidate.

## 2026-11-19: Notion CRUDq family closeout

- Record the previously unlogged 2026-09-03 addition of ten Notion skills
  (`core`, `identity-resolution`, `limits-and-retry`, `page-read`,
  `page-write`, `search-strategy`, `query`, `row-write`, `destructive-ops`,
  `agent-boundary`) and the tooling pass that gave each Notion skill, plus
  `capture-router` 0.4.0, a stdlib-only `scripts/` helper with `--self-test`.
- Add development evaluation designs for `row-write`, `query`, and
  `page-write`. No live with-skill/without-skill run, unseen holdout, or
  measured uplift is claimed; the equilibrium review is analytical and
  single-context.
- Add the ten skills to the `AGENTS.md` routing index and preserve the
  research memo, dependency graph, and review record under
  `docs/reviews/notion-crudq-family-2026-09/`.

## 2026-11-17: AI workforce bench gate

- Add draftable 0.2.0 guidance for assessing the learning and succession effects
  of AI workforce redesign, with explicit task, feeder-evidence, mentoring,
  economics and decision-scope contracts.
- Preserve the historical 0.1.0 review and record independent source review,
  adversarial findings, corrections and a single matched synthetic exercise.
  The exercise is descriptive evidence, not an uplift or production claim.
- Include seven development cases and 20 discovery design queries; refresh
  the catalog to 357 distribution skills across 22 families.

## 2026-11-10: Record location reconciliation field observation

- Record a read-only field check for v0.1.0 covering folder placement, version
  preservation, and reference resolution. The public summary records the
  snapshot limitation and keeps the observation separate from graded benchmarks.

## 2026-11-10: LinkedIn series continuity

- Add a draft-only, source-backed series-continuity skill with separate prior
  publication-state, evidence and disclosure checks.
- Add a neutral worked example and development evaluation design. No live
  behavioral benchmark, unseen holdout, or measured uplift is claimed.
- Refresh the distribution catalog for 356 skills across 22 families.

## 2026-11-09: LinkedIn carousel, publish operations, first comment, and rhythm

- Add `okhp3-linkedin-carousel` 1.0.0: page planning plus a local JSON-spec
  renderer (`scripts/build_carousel.py`) that escapes all text, disables page
  JavaScript, aborts network requests, enforces contrast and a 24px type
  floor, requires a source on claim pages, detects overflow, and writes an
  accessible text outline beside the image-only PDF. Fourteen unit and render
  tests pass locally; no live with/without-skill benchmark was run.
- Add `okhp3-linkedin-publish-ops` 1.0.0, the social-posting family's single
  scoped acting package: publish bundle with text hash and IANA time zone,
  manual handoff by default, opt-in operator mode behind a capability check,
  approval that names each action, recreate-to-attach for scheduled posts,
  duplicate-safe retries, and DOM-level verification. It records the LinkedIn
  User Agreement automated-methods clause as a residual risk. UI observations
  carry `observed_on` and `revalidate_after` dates.
- Revise `okhp3-linkedin-post` to 2.4.0 with an optional author first-comment
  section, including a role-based counterpoint variant; `okhp3-linkedin-comment`
  1.2.1 routes the author's own first comment there.
- Revise `okhp3-linkedin-voice` to 2.3.0 with rhythm profiles (`flowing` for
  standalone posts, `off` for comments, `staccato` on request) and measurable
  checks for stacked short sentences and single-line paragraphs. AGENTS.md
  now says to keep a deliberate standalone line without stacking them.
- Amend `social-posting/FAMILY.md` with the scoped acting-package exception and
  new routing rows. Record the deferred content-calendar candidate in the
  backlog. Refresh the catalogs and manifest to 359 skills across 22 families.
- Candidates were selected by an equilibrium review (evidence, outcome, and
  safety reviewers, then a disruptor and negotiator); all reviewers shared one
  model family, so their agreement is correlated evidence.

## 2026-11-09: Idea labels, success reconstruction, and context transfer

- Add three draftable 0.1.0 contracts: conversational idea labeling without
  forced development, evidence-led one-off reconstruction with proposed tests,
  and staged context transfer with an actual receiver read-back.
- Keep storage, experiments, archival preservation, and historical permissions
  distinct from each contract's output. Use generic examples and runtime
  domains; private source material is excluded.
- Include version-matched development designs and an independent analytical
  Equilibrium Review. Live quality, uplift, discovery, host integration, and
  unseen holdout remain untested. No release-tagged maturity is claimed.
- Refresh distribution inventory to 355 skills across 22 families.

## 2026-11-09: Interview preparation source packages

- Add exact AskJamie Resume Representative mirrors for Interview Evidence Map
  and Interview Questions, with 15 synthetic development cases and versioned
  equilibrium review. Keep canonical ownership in AskJamie Foundry and record
  complete file hashes in `docs/interview-skills-sync-2026-11-09.json`.
- Treat public-work selection and platform transfer as evidence-map branches;
  compose with existing social drafting skills when explicitly requested.
- Refresh catalogs to 352 skills across 22 active families. These two packages
  are draftable source with analytical review; behavioral evaluations, automatic
  activation, measured uplift and an unseen holdout remain not run.

## 2026-11-09: Career reference and coaching skill mirrors

- Catalog three 0.2.0 AskJamie source candidates: lifetime career reference,
  role master resumes and coaching engagement. Preserve exact canonical core
  hashes and the existing source-intake/career-canon boundary.
- Include independent analytical review, synthetic development/discovery cases
  and explicit save/retry/privacy guards. No live benchmark, unseen holdout
  or native-host acceptance is claimed.

## 2026-11-09: Professional portrait and guided still capture

- Add draftable `okhp3-professional-headshot` and `okhp3-guided-photo-session`
  0.1.0, with explicit reference roles, bounded live capture, partial-result and
  delivery contracts, and a conditional historical Camo adapter.
- Keep media handoff as a supporting contract. Route existing-record audits to
  the existing reconciliation skill without implying copy-delete authority.
- Include 16 synthetic development cases, 40 planned discovery queries, frozen
  core hashes and analytical Equilibrium Review. No live benchmark, image-quality
  measurement, trigger measurement or protected holdout is claimed.
- Link from Social Posting and refresh the distribution to 347 skills in 22
  active families. Resume Representative consumes a pinned canonical reference.

## 2026-11-09: Voice and research file renewal candidates

- Add two draftable knowledge-operations skills for authorship-aware voice and
  glossary renewal and for source-to-revision research updates. Their exposed
  cases are development designs; live benchmarks, host retrieval tests, and an
  unseen holdout are not established.

## 2026-11-09: Interrupted-work and application completion candidates

- Add task resumption and an exact AskJamie job-application-completion mirror.
- Preserve original-thread continuity, exact application identity, approved materials,
  safe retries and single-owner external actions in portable contracts.
- Include synthetic development cases, bounded equilibrium review and core hash records.
  No live host integration, unseen holdout or production-readiness claim is made.

## 2026-11-09: LinkedIn message 1.1.0

- Merge PR #222 into `okhp3-linkedin-message` from PR #220 as 1.1.0. Keep the
  1.0.0 role tier, length matching, one-ask rule, recruiter and scam
  verification, and message gate. Add relationship temperature (`active`,
  `dormant`, `distant`, `cold`), recipient-fact sourcing with a stale-source
  flag, a recipient-conflict check, attachments by temperature, and
  multi-recipient sequencing with true-on-arrival and forwarding checks.
  Extend the gate with clinical-metaphor and traveling-urgency items and add
  six development cases (eleven total).
- Evidence remains analytical and not-run. The merged package has not been
  re-reviewed by independent roles.

## 2026-11-09: Record location reconciliation

- Add a draftable Knowledge Operations skill for auditing record locations,
  preserving versions during authorized moves, and verifying affected references.
- Include a relocation record, 13 synthetic development cases, and an analytical
  Equilibrium Review. Live host benchmarking and a protected holdout remain open.
- Refresh the distribution inventory to 341 skills across 22 active families.


## 2026-11-09: follow-up and activity reconciliation

- Add `okhp3-activity-reconciliation` 0.1.0 to Knowledge Operations for
  scoped response-candidate review and bounded activity-log refresh.
- Include exact event matching, guarded tracker updates, optional private
  evidence filing, and synthetic development cases. Catalog as draftable with
  analytical review. A live benchmark and unseen release holdout remain open.
- Refresh the distribution catalog to 340 skills across 22 active families.

## 2026-11-09: Build in Public proof briefs

- Add draftable `okhp3-build-in-public-proof-brief` 1.0.0. It separates private
  claim decisions from candidate public facts, keeps revision and evidence
  limits attached, and withholds unmatched comparisons.
- Keep angle selection, prose, voice, and publication approval with their
  existing workflows. Four author-visible Codex development cases yielded
  16/16 checks with the skill and 12/16 without it. No unseen holdout or general
  effectiveness claim.

## 2026-11-09: LinkedIn outreach drafting family

- Add `okhp3-linkedin-connection-note`, `okhp3-linkedin-message`,
  `okhp3-linkedin-network-plan`, and `okhp3-linkedin-inbox-triage` as draftable
  portable skills for invite notes, direct messages and counter replies, paced
  outreach planning with an acceptance feedback loop, and a read-and-draft
  inbox review.
- Keep every package draft-only and public-neutral. Sending is a manual action
  by the account owner. The family contains no browser-send instructions
  because LinkedIn's terms prohibit bots and automated methods that send
  messages or add contacts. Inbox triage defaults to sender-pasted text.
- Record an inline equilibrium review in `social-posting/REVIEW-linkedin-outreach.md`.
  It is analytical only. No live model benchmark or holdout was run, so evidence
  stays `not-run` and no validated claim is made.
- Refresh the distribution catalogs and manifest to 338 skills across 22 active
  families.

## 2026-11-09 Session Handoff 0.3.0

- Add an opt-in exact-thread closeout profile. Bind observations to the required
  surface and revision, preserve dated corrections, verify the receipt and
  separate work completion from an exact archive outcome.
- Retain ordinary handoff behavior. Synchronize the distribution package and
  repository-local support copy. Add eleven synthetic development cases and
  record an [analytical review](closeouts/session-handoff-0.3.0-review.json).
  Live runs and a protected holdout remain open.

## 2026-11-09: career outreach skills

- Add `okhp3-linkedin-message` and `okhp3-linkedin-browser-ops` to
  `social-posting/`, and `okhp3-career-addendum`,
  `okhp3-recruiter-legitimacy-check`, and `okhp3-network-referral-tracker` to
  `universal/`. Each is a public-neutral, draftable package with synthetic
  evaluations; evidence status is not-run, with no live benchmark or unseen
  holdout recorded.
- Refresh the distribution catalogs and manifest to 339 skills across 22
  active families.

## 2026-11-09: Bidirectional LinkedIn conversation reconciliation

- Add `okhp3-linkedin-dm-reconcile` 1.0.1 as a draftable read-only source
  candidate, separating incoming notifications from the full DM conversation.
- Preserve account, opportunity and request identity, coverage gaps, explicit
  commitments and distinct transmission/submission milestones.
- Record separated analytical equilibrium reviews and targeted corrections;
  live connector, matched benchmark and unseen holdout claims remain open.
- Route an exact portable mirror into AskJamie Resume Representative without
  duplicating the existing drafting, addendum or application-status workflows.

## 2026-11-04: context-extraction workspace housekeeping

- Move the `okhp3-thread-context-extraction` evaluation workspace out of the
  family root (`context-extraction/thread-extract-work/`) to
  `docs/archive/eval-workspaces/okhp3-thread-context-extraction-2026-07-21/`,
  outside every installable package and its package-only Shield scan scope.
  The archive remains public. Preserve the original workspace files byte for
  byte and document the historical benchmark, relocated output, and metric
  discrepancies.
- Keep `okhp3-thread-context-extraction-grok/` as the documented redirect stub
  recorded in `MIGRATION.md`; it holds no `SKILL.md` and is not cataloged.

## 2026-10-25: explicit Notion destination roots

- Revise domain filing to 1.1.0: distinguish the canonical discovery root from
  exact trusted destination hubs, including intentionally top-level hubs and
  verified nested hubs. Require expected-location checks and reject unrelated
  roots, mutable scope expansion and incomplete ancestry.
- Preserve structural protections, source-content gates, deduplication and
  existing scheduler ownership. Define in-place layout repair with historical
  hold retention and read-only verification instead of test moves.
- Add an offline boundary checker and synthetic regressions. These establish
  boundary conformance only; no fresh live model benchmark or unseen release
  holdout was completed. Private workspace evidence remains outside this repo.

## 2026-10-25: Notion domain filing workflow

- Add `okhp3-notion-domain-filing` as a draftable portable workflow for
  filing existing loose pages, reconciling index locations, and adding
  catalog cross-links without rewriting original bodies or changing IDs.
- Keep workspace roots, domain destinations, protected objects, and scheduler
  state in private runtime configuration. Include synthetic setup and failure
  cases; no claim of public-package live evaluation or installed automation.
- Refresh the distribution catalogs and manifest to 334 skills across 22
  active families, including 12 Notion skills.

## 2026-10-23: translation security remediation

- Confine manifest control paths and planner roots to the project after
  resolving symlinks; reject source/target artifact escapes before hashing.
- Declare the existing translation tool scope. Keep CLI regressions, disable
  their shells explicitly, bound execution time, and disable bytecode writes.
- Correct the historical package identifier claim to 29 characters with a
  dated, revision-bound erratum. Retain all historical evidence in scan scope.
- Reproduce the NVIDIA 2.13.0 parser failure and verify the official 2.13.1
  maintenance release inspects the same Python source completely. No scanner
  rules, thresholds, workflow pins, or review exceptions are changed.

## 2026-10-22: directed French translation closeout

- Reject JSON null and other non-object manifests, voice profiles, and pair
  dictionaries with structured CLI errors. Preserve draft-only behavior.
- Correct the planner contract to describe missing/existing target inventory
  and current hashes; freshness requires the prior translation record or the
  separate page-sync workflow.
- Mark the v1.1.0 benchmark historical and preserve its original analytical
  provenance. French package version 1.3.1 remains an analytical candidate.
- Use the Foundry's plain SemVer form so reference scanners do not interpret
  the version as a missing package path.
- Preserve the separate Equilibrium role findings, regression evidence, and
  current Language Mediation placement in `docs/closeouts/translation-2026-10-22/`.

## 2026-10-21: portable contract links in Forge

- Resolve package-relative Full Contract links against the canonical SKILL.md
  source instead of the static site's root, keeping packaged evaluation links
  usable without changing portable skill files.
- Preserve in-page anchors, external-link isolation, and unsafe-scheme
  neutralization. Add unit and rendered-browser regressions.

## 2026-10-21: knowledge operations candidate closeout

- Matured the nine authored intake, triage, evidence, research, validation,
  graduation, promotion, discovery, and handoff contracts from 0.1.0 with explicit
  draftable status, worked examples, portable fallbacks, and output checks.
- Closed the graduation rubric's undefined high-score/zero cases and made
  uncertain cleanliness and required validation blockers non-compensatory.
- Distinguished pre-GO DRAFT packets from revision-bound owner review, and
  clarified validator side effects, preservation, source trust, and handoff
  audience/authority boundaries.
- Replaced scenario sketches with 36 concrete development cases and honest
  external-required holdout declarations. Fresh isolated fixture executions
  satisfied all 108 skilled-output expectations; the matched baseline satisfied
  95. These are single-sample conformance observations, not production or
  general uplift claims. A real collision-preserving capture trial and 24-query
  semantic routing exercise also passed.
- Retained seven packages in knowledge-operations, discovery in universal, and
  handoff in context-extraction. Expanded the family explanation and synchronized
  the inspected project-local mirrors. Community packages remain independent.
- Final package versions are 0.2.0 for seven contracts, 0.2.1 for capture,
  and 0.2.2 for discovery. Scanner feedback removed illustrative missing-path
  assumptions. A fresh discovery regression exposed missing body-review
  evidence in the output; the contract now requires it explicitly rather than
  treating file availability as review.

## 2026-10-21: non-destructive skill helper operations

- Keep existing port occupants alive when starting the skill evaluation viewer;
  use a free loopback port on address-in-use or Windows exclusive-port errors,
  and preserve other bind errors.
- Bound secret-history cleanup guidance to owner-reviewed refs and explicit
  remote commit leases after rotation, recovery preservation, and coordination.

## 2026-10-21: recover unpublished Replit validation work

- Preserve and integrate eighteen unpublished Replit commits with GitHub main
  through a merge that retains both histories, allowing a fast-forward back
  to Replit after the reviewed PR lands.
- Align canonical and distributed janitor safety checks, and exercise their
  remote-tip and preservation regressions in release validation.
- Add Pages artifact failure fixtures, GitHub-sync fixture parity checks,
  catalog cleanup diagnostics, and published review-surface regressions.
- Keep the archived predecessor contract unchanged. Package evaluation records
  retain their original Replit provenance and are not new behavioral benchmarks
  from this reconciliation.

## 2026-10-21: complete the Copilot host Foundry review circuit

- Mature Cowork, SharePoint, GitHub Copilot, and Copilot Studio Foundries to
  1.2.0 following three separately prompted reviewers and conditional challenge.
- Make portable-baseline composition, complete build outputs, and existing task
  authorization explicit. Keep documented host rules distinct from house policy.
- Refresh Cowork packaging limits, SharePoint personal/site ownership and
  bounded Library/List composition, and Studio load/resource verification.
- Expand development regressions, reclassify exposed holdouts, and preserve the
  September evidence unchanged. New task review receipts live in the owner's
  approved exports/skillz operations home. Native-host benchmarks and measured
  token savings remain unverified.

## 2026-10-21: source manifest inventory validation

- Refresh the manifest from the current 333 distribution skills and 54 support
  packages, including derived maturity and evidence counts.
- Check source inventory before catalog generation can overwrite stale counts
  in local integrity checks and release validation. Compare complete category
  maps as well as totals and family membership; ignore build timestamps.
- Keep publication regeneration and skill scanning unchanged. These checks
  establish metadata consistency, not behavioral or security acceptance.

## 2026-10-21: SQL reconciliation identifier safety

- Validate and quote table, schema, primary-key, and compared-column names
  before constructing SQL in the imported reconciliation skill. Reject malformed
  or expression-like names; focused tests cover valid queries and blocked inputs.
- The skill still requires an authorized SQL Server connection. Certificate
  trust is addressed in the separate TLS change below; wider Shield findings
  remain open.

## 2026-10-21: SQL reconciliation TLS validation

- Require encrypted, certificate-validated SQL Server connections by default.
  Endpoint-specific CLI flags allow controlled self-signed development servers
  with visible warnings while the other endpoint remains validated. Connection
  parameters now use driver keyword arguments to
  preserve special characters and prevent connection-string overrides.
- No live database compatibility test has run. The wider Shield scan remains
  a separate security review.

## 2026-10-21: repository inventory boundary

- Hardened `okhp3-repository-organizer` inventory in version 1.2.1: bounded
  text sampling, skipped symlink and Windows reparse-point targets (including
  junctions on older Python), rejected linked roots and ancestors, pruned
  dependency directories, and incomplete-scan signals for file failures.
  Skipped link names still receive portability and full-path-length checks.
  Added regression checks for repository-boundary and sampling behavior. Prior
  model evaluations remain
  historical; no current-version behavioral benchmark is claimed.

## 2026-10-11

- Skill Foundry 3.1.1 accepts strict SemVer as plain, single-quoted, or
  double-quoted YAML strings. Plain form is the default authoring template.
- Added deterministic syntax and missing-reference regressions without changing
  security workflows, scanner engines, severity, or incomplete-scan gates.
- Archived the July 28 sync receipt unchanged and recorded only the currently
  verified Skillz support mirror. Historical benchmarks remain historical;
  current-version behavioral performance has not been evaluated.

## 2026-10-21

- Corrected `okhp3-equilibrium-review` dry-run output so every recorded role
  points to an actual not-run result file instead of a nonexistent path. The
  package is now version 1.0.1; live reviewer quality and holdout evidence
  remain unrun.

## 2026-09-27: persona capability skills and the MurderBird family

- Add the `murderbird/` family with `okhp3-murderbird-argument-audit` and
  `okhp3-murderbird-thesis-forge`: editorial red-team and thesis-building
  methods for the MurderBird agent persona. Security red teaming stays in
  `red-teaming/`.
- Add `okhp3-openclaw-persona-route` and `okhp3-openclaw-research-packet` to
  `openclaw/` for the default agent's dispatch and research roles.
- Add `okhp3-askjamie-email-draft` (draft-only owner-voice correspondence) and
  `okhp3-glee-fully-wwgd-review` (persona-lens reception check).
- All six packages are version 0.1.0 with `not-run` evals. Structural
  validation passed; no live agent session or behavioral benchmark has run.

## 2026-09-20: valid YAML descriptions

- Quote the descriptions in the local future-state strategy skill and imported
  LSP architecture skill so their colon-space text parses as a YAML scalar.
  Preserve the exact description values, instructions, and upstream attribution.
- These syntax repairs do not clear the outstanding Skillz Shield coverage gaps
  or security findings; the full scan remains incomplete.

## 2026-09-20: dependency reconciliation and preserved local work

- Integrate the sixteen outstanding dependency and runtime proposals with one
  resolved workspace lockfile and compatible calendar, chart, and icon APIs.
- Preserve the unique historical Replit build directive under `docs/archive/`
  with its byte-level provenance; the current social preview already contains
  the image from the older local stash.
- Pin reviewed Skillz Shield coverage diagnostics. Incomplete analysis and
  security findings remain unresolved review outcomes, not passing verdicts.

## 2026-09-19: concise skill guidance and upstream sources

- Keep the public introduction brief and route skill-authoring guidance to
  Agent Skills best practices and the linked provider and project catalogs.
- Add the requested source directory to the FAQ, with links from the homepage
  and contribution page. Label Awesome Copilot as a community collection and
  retain OpenAI's deprecated skills URL alongside its current plugins destination.
- Keep Forge's own help focused on catalog use, evidence, and contributions.

## 2026-09-19: Skillz Shield identity

- Rename the external security companion to `OKHP3/skillz-shield` and update
  the consumer workflow and allowed-action policy to the new repository name.
- Link the companion's own README, contribution guidance, security reporting,
  changelog, and agent guide from the Forge documentation.
- Preserve package-only scan scope, draft support, immutable orchestration pins,
  automatic vendor release adoption, and independent Pages publishing.

## 2026-09-19: external skill security infrastructure

- Add a separate, SHA-pinned Cisco Skill Scanner and NVIDIA SkillSpector
  integration for committed skill packages and their supporting files.
- Skip scanner setup and execution for application-only changes. Accept
  unfinished skill contracts without authoring-quality or maturity gates.
- Adopt compatible stable vendor releases automatically using immutable source,
  wheel, and dependency-lock hashes; trigger scheduled full skill rescans on
  vendor changes and weekly vulnerability-data refreshes.
- Keep incomplete analysis distinct from security findings, retain sanitized
  report artifacts, and leave Pages deployment independent of this workflow.
- See [skill security infrastructure](SKILL-SECURITY-INFRASTRUCTURE.md).

## 2026-09-19: capability-led duplicate consolidation

- Reduce the active catalog from 350 to 326 skills while retaining all 21 families.
- Replace fourteen branded workflow copies with shared packages and bundled,
  conditionally loaded brand profiles. Preserve profile context in old web
  routes and saved composer notes.
- Consolidate overlapping browser, refactoring, README, and data-migration
  prompts into fuller contracts; combine the duplicate specification template
  under explicit create/update modes with update-identity preservation.
- Archive complete originals and retain unique useful safeguards and attribution.
  Preserve distinct platform, language, testing, security, and lifecycle methods.
- Add an archive-byte integrity check. Historical benchmarks remain historical;
  no live performance uplift is claimed. See the
  [redundancy audit](skill-redundancy-audit-2026-09-19.md).

## 2026-09-19: skill naming, family placement, and archival cleanup

- Apply the owner-requested repository creator and SharePoint names, and move
  the SharePoint workflows to Copilot with explicit unverified host support.
- Consolidate the retired Universal and current Replit janitors under
  `okhp3-replit-repository-janitor`; preserve both predecessor versions and the
  distinct local support implementation. Rename repository settings and the
  Grok extraction adapter consistently with their siblings.
- Preserve old directory links and web routes using move notices and an alias
  registry, without duplicate installable packages or transferred approvals.
- Derive complete manifest family membership from the catalog and refresh
  the 350-skill, 21-family distribution and 52-package support indexes.
- Archive 38 payload files with original paths and verified hashes; no source
  content is deleted. Retain current evaluation evidence and runtime inputs.
- See [the migration ledger](../MIGRATION.md#skill-organization-2026-09-19),
  [taxonomy audit](skill-taxonomy-audit-2026-09-19.md), and
  [archive](archive/skill-organization-2026-09-19/README.md).

## 2026-09-19: Replit task executor 1.2.0

- Retain Replit planning, design, and UI/UX acceptance while external coding
  agents own architecture, implementation, tests, and Git integration.
- Add finite-batch intake, completion receipts, rendered-revision evidence,
  bounded administrative return, and protection against head/base and queue races.
- Record three Foundry/Equilibrium review passes, visible development scenarios,
  discovery decisions, and an isolated Git counterexample. Evidence remains
  analytical and maturity draftable; no native-return or cost benchmark is claimed.
- Synchronize the OverKill-Hill package and refresh the generated catalogs.

## 2026-09-19: external execution of Replit plans

- Add `replit/okhp3-replit-task-executor` 0.1.0 with one-task intake, shared
  ownership, bounded external implementation, protected integration, and
  separate board/source/deployment evidence.
- Ground task and billing semantics in official Replit documentation. Require
  an atomic reviewed-head merge guard and review every artifact before Replit
  publication. Preserve private board observations outside the public package.
- Publish the task packet, eight development scenarios, provenance, and a
  review/promotion record. Maturity remains draftable: no live executor
  benchmark, unseen holdout, cross-host validation, or measured savings.
- Synchronize the project copy in OverKill-Hill and refresh catalog membership.

## 2026-09-19: technology inventory and update coverage

- Discover executable manifests, workspace catalog/overrides, Python imports, CI actions and the complete pnpm dependency graph; compare against official stable-release metadata.
- Add a source-linked inventory, JSON evidence ledger, host observations and a staged upgrade plan.
- Expand Dependabot coverage and dependency validation, share the pnpm/Node pins across application workflows, and rebuild Pages for dependency changes.
- Test failure, prerelease, yanked-release, downgrade, release-line and report-write boundaries. Updates remain reviewable PRs with separate host/deployment acceptance.

All notable changes to `OKHP3/skillz` will be documented in this file.

This project's release history follows Keep a Changelog conventions.

## Unreleased

### Changed

- Fixed mirror-janitor 0.1.2 to report an unresolved or non-commit `origin/main`
  as unknown, closing the remaining PR #86 ref-verification finding. Added
  offline regression cases for missing, valid, and non-commit refs, and wired
  them into the repository maintenance checks. Refreshed package provenance
  and retained the evaluation design without claiming live benchmark evidence.

- Preserved complete mirror-janitor scope bullets in the generated Forge catalog
  by keeping each source bullet on one physical line (0.1.1). This addresses
  PR #88's truncated-boundaries finding without changing authorization or behavior.

- Closed publication-repair review findings: preserve single tildes in catalog
  search text, declare Python and jq command dependencies in the two
  affected OpenClaw packages (0.1.1), and generate catalog metadata with the
  canonical repository label. Added home-path and strikethrough regression tests.
  Host memory reporting is optional, with a Windows capacity fallback, so a
  missing macOS-only command cannot block portable service checks.

- Repaired the six OpenClaw packages' missing Foundry catalog metadata using
  their existing scope and owner-authored source provenance (`f670bd3`). Initial
  package version is `0.1.0`; runtime instructions and dependency gates are
  unchanged. These remain unbenchmarked OpenClaw candidates, not live-validated
  releases. Catalog discovery now ignores symlinks, with regression coverage for
  regular source, directory cycles, linked skills, and dangling links. This
  preserves host installation links without importing other checkouts into the
  published catalog. Motivated by failed deployment run `34667062094`.

- Evolved `universal/okhp3-repo-settings` to owner-requested v2 (`2.0.0`), a
  local candidate with a 20-area coverage matrix, read-only Python helpers,
  synthetic profile and inactive manual/weekly/PR Actions adapter. Account/profile
  URLs and credentials are excluded from the portable package. Added strict input,
  identity, output-size, timeout and public-sharing regression checks. See
  [v2 evidence and handoff](repo-settings-v2/README.md). Hosted execution and
  unseen-holdout performance remain unverified; no workflow is activated by routing.


### Added

- Added `universal/okhp3-repo-settings` 0.1.0 as a local candidate companion to
  `okhp3-foundry-repo-creator`. Covers one-owner AI-assisted GitHub settings,
  check coverage, manual provider-independent review, auto-merge ordering,
  Copilot interface drift, Pages boundaries, and scoped MCP decisions. Includes
  a settings record, worked example, checklist, 12 development cases and 20
  discovery queries. Equilibrium review is analytical and approved with limits;
  live behavior, uplift, unseen holdout and publication are not established.
  See [configuration recap](archive/skill-organization-2026-09-19/repo-settings-0.1.0/repo-settings-recap.md) and
  [review and promotion evidence](archive/skill-organization-2026-09-19/repo-settings-0.1.0/repo-settings-review/README.md).

### Fixed

- Repository Janitor 0.2.1 now emits full `refs/archive/...` names in
  `archive_refs`, matching the keys in `archive_ref_shas`. Consumers of 0.2.0
  snapshots must normalize the shortened `archive_refs` names before joining
  them to the SHA map. The full-name SHA map and exception comparison are
  unchanged; this fix does not expand authority or enable unattended writes.

### Changed

- Refined GitHub Notification Maintainer to 1.2.0 with a schedule-health
  diagnostic that separates delivery, execution, coverage, repair and
  acknowledgement authority. Added four development evaluation cases for
  completed restricted audits, missing execution evidence, interrupted writes
  and notification injection. No schedule permissions or live-service state
  changed; behavioral benchmarks and unseen holdout evaluation remain not run.

- Refined Repository Janitor 0.2.0 and GitHub Notification Maintainer 1.1.0
  after the September estate-recovery investigation. Added fail-closed local
  and GitHub collectors, preservation/coverage reporting, exact incident gates,
  independent Outlook acknowledgement, and a scoped scheduling contract.
  Equilibrium and Foundry evidence supports supervised use and constrained
  audits only; unattended mutation and measured uplift remain deferred.

### Added

- Added the `copilot/` family scaffold for host-oriented Agent Skills targeting
  GitHub Copilot, Copilot Cowork, SharePoint Copilot, Copilot Studio, and future
  verified Copilot runtimes. The family is intentionally empty at creation;
  its package naming, host-support, portability, permission, evidence, and
  agent-versus-skill boundaries are documented in `copilot/FAMILY.md` and
  `copilot/README.md`. No runtime support or task-quality evidence is claimed
  until individual packages are added and tested.

- Added `okhp3-github-mirror-janitor` to `universal/` as an additive, scoped
  package that complements `okhp3-repository-janitor` and `okhp3-github-
  notification-maintainer` with notification-aware branch/PR triage and explicit
  mutation authorization boundaries.

- Added the `software-reclamation/` family as a candidate set of 15 fully
  remastered OKHP3 editions for reclaiming undocumented software. The family
  covers authority and intake, platform and code archaeology, runtime and
  identity tracing, partner transaction modeling, authorized security review,
  characterization tests, evidence-led documentation, modernization,
  replacement, migration, validation, and handoff. Source lineage is retained
  in `software-reclamation/README-PROVENANCE.md`; the promotion handoff and
  package hashes are recorded in
  `software-reclamation/promotion/family-promotion-manifest.json`. The
  analytical equilibrium dry run remains `defer-for-evidence`; no live target,
  production readiness, behavioral uplift, or publication is claimed.

- Added eight public community-originated skill packages to `community/` for
  codebase discovery, technology-stack analysis, architecture documentation,
  modernization planning, .NET guidance, and C4 documentation. The exact
  upstream repositories, commit revisions, license review, acquisition
  boundary, and structural-validation results are recorded in
  `community/COMMUNITY-SKILL-SOURCES.md`. The imported packages remain
  upstream material and are not presented as OKHP3 release-ready adaptations.

- Added 16 account-neutral, draft-only social-posting packages for Instagram,
  TikTok, Reddit, Patreon, Pinterest, Slack, Microsoft Teams, and Telegram.
  Each platform has at least two native-surface contracts, three
  version-matched design evaluations, no account-specific or subject-specific
  fixtures, and a source-backed boundary for account-side actions. The
  distribution-readiness record is
  `docs/SOCIAL-POSTING-MATURITY-2026-08-11.md`; it records an analytical
  structural pass, not live task-quality or publication evidence.

- Added five account-neutral, draft-only YouTube and Ko-fi packages to
  `social-posting/`: video metadata, channel and Community posts, and comments
  for YouTube; access-bound posts and redacted supporter replies for Ko-fi.
  Each package reflects a distinct native surface, defers all account actions,
  carries no fixed person, account, topic, or viewpoint, and contains
  version-matched design evaluations marked `not-run`. See
  `docs/SOCIAL-POSTING-PLATFORM-ADAPTERS-2026-08-11.md` for the first-party
  research ledger and scope decisions.

- Renamed the `linkedin/` family to `social-posting/` and expanded it from
  three to ten platform-prefixed skills. The original LinkedIn angle, post,
  and voice packages retain their purpose but move through a breaking
  path-level reorganization to version 2.0.0, with a new LinkedIn
  comment package and post/comment packages for Facebook, X/Twitter, and
  Discord. The packages are draft-only, public-context-aware contracts with
  versioned evaluation designs; no live evaluation or platform publication is
  claimed.

### Changed

- Completed a Foundry maturity pass over the 31-package `social-posting/`
  family. Every package now carries public-artifact metadata, a
  public-neutrality gate, account- and subject-neutral fixture boundary, a
  three-case risk-based evaluation declaration, and explicit draft-only scope.
  LinkedIn angle and post packages were renewed to `2.3.0`, replacing an
  internal shorthand with the portable `public-context scrub` term and a
  generic checklist.

- Renewed the LinkedIn subset of `social-posting` with source-bounded public
  progress claims, pending-outcome handling, reply-versus-post routing, CTA
  roles, hashtag preservation, and a draft-only host handoff. Added
  version-matched synthetic evaluation designs; live with-skill/without-skill
  evidence remains not run. See `docs/SOCIAL-POSTING-LEARNING-2026-08-11.md`.

- Promoted `okhp3-mermaid-update` and `okhp3-mermaid-repair` from `skeleton` to
  `usable` maturity, completing the `update + repair` step in the Mermaid promotion
  priority set in `docs/BACKLOG.md`. Each promotion is backed by a real, non-synthetic
  worked example: `mermaid/okhp3-mermaid-update/examples/WORKED-EXAMPLE-001.md`
  documents applying a style-preserving minimum diff (one new Author task node, one
  rerouted edge) to `skill-promotion-review-analyst-v1.mmd`, producing
  `skill-promotion-review-analyst-v2.mmd`, with all three validation gates passed
  (`mmdc` v11.16.0, exit 0).
  `mermaid/okhp3-mermaid-repair/examples/WORKED-EXAMPLE-001.md` documents diagnosing
  and repairing a reserved-keyword node-ID parse error (`end` used as a node ID),
  applying the minimum rename fix, and re-running Gate 1 (`mmdc`, exit 0). Neither
  worked example claims "evidence-backed" or "validated" status -- per the
  evidence/maturity vocabulary policy recorded below, Usable means a workflow was
  exercised, not that it produced a recorded eval/benchmark.

- Promoted `okhp3-mermaid-bpmn` and `okhp3-mermaid-publish` from `draftable` to
  `usable` maturity, completing the `core + bpmn + publish` promotion priority set in
  `docs/BACKLOG.md`. Each promotion is backed by a real, non-synthetic worked example:
  `mermaid/okhp3-mermaid-bpmn/examples/WORKED-EXAMPLE-001.md` documents producing
  `skill-promotion-review-analyst-v1.mmd` (a swim-lane BPMN diagram of this repo's own
  Author/Reviewer/Cataloger skill-promotion review process, with an Exclusive gateway
  and feedback loop) and passing all three `okhp3-mermaid-core` validation gates.
  `mermaid/okhp3-mermaid-publish/examples/WORKED-EXAMPLE-001.md` documents rendering
  that same diagram end-to-end with `references/render-pipeline.sh` (`mmdc` v11.16.0,
  exit 0), preserving the `.svg`/`.png` output alongside the write-up. Neither worked
  example claims "evidence-backed" or "validated" status - per the evidence/maturity
  vocabulary policy already recorded below, Usable means a workflow was exercised, not
  that it produced a recorded eval/benchmark.

- Removed three superseded pasted Forge checkpoint artifacts from the tracked
  `attached_assets/` working buffer, repaired stale README document links, and
  clarified that the `v0.1.0` entry is a release record rather than evidence of
  an existing Git tag.

- Promoted `okhp3-mermaid-core` from `draftable` to `usable` maturity. The
  promotion is backed by a real, non-synthetic worked example:
  `mermaid/okhp3-mermaid-core/examples/WORKED-EXAMPLE-001.md` documents the
  full workflow execution (audience declaration, type selection, design-system
  application, naming and registry, three-gate validation) used to produce
  `skill-maturity-lifecycle-analyst-v1.mmd` — an analyst-audience flowchart of
  the `OKHP3/skillz` skill maturity lifecycle. Syntax validated with `mmdc`
  v11.16.0 (exit 0); semantic and audience-fit gates passed. This is the first
  skill in the repository to reach `usable` maturity and unblocks the `v0.2.0`
  path described in the `v0.1.0` release notes.

## v0.1.0 -- Initial public scaffold record -- 2026-08-05

Recorded when the repository met a specific, checkable bar rather than a vague
"feels done": the catalog build pipeline (`build-catalog.js`,
`build-activity.mjs`), its deterministic regression suite
(`test-catalog.mjs`, `vitest run`), and the Pages deploy trigger's
family-agnostic regression guard (`verify-deploy-trigger.mjs`) all pass
against the current 113-skill, 15-family inventory; `README.md`,
`docs/PUBLIC_SURFACES.md`, and `docs/CHANGELOG.md` agree on that same
113/15 count; and no skill's provenance is fabricated (each has a distinct,
git-derived `createdAt`/`lastModified`/`commitSha`, verified against direct
`git log` output). No skill has reached `usable` maturity yet -- that remains
the bar for a future `v0.2.0` -- so this tag marks working, honest
infrastructure and documentation, not a claim of usable skill content.

No owner-approved release-gate policy existed when this tag was cut. One was
written retroactively on 2026-08-06 in `docs/PUBLISHING.md` ("Release gate"),
and that same section reconciles this tag against it honestly: five of seven
criteria were met at tag time (build pipeline, deterministic tests, deploy
trigger guard, doc-count agreement, non-fabricated provenance), and two were
open (public-truth convergence -- the `overkillhill.com` dossier was still
stale when this was tagged -- and a documented live-deployment check). This
tag's own scope claim already excluded usable skill content and
public-surface convergence, so the open criteria do not contradict what was
claimed; see `docs/PUBLISHING.md` for the full table.

The entries below, previously grouped under `Unreleased`, are the changes
this tag covers.

### Added

- Added `docs/PRD-SKILLZ-FORGE-M4-LIVE-CONVERGENCE-2026-08-04.md` (now archived
  at `docs/archive/planning-2026-08/`), the post-implementation
  release-readiness PRD. It requires Replit-to-Git-to-live reconciliation,
  source-backed provenance, complete in-app contract inspection,
  public-surface convergence, and deployed evidence before an M4
  distribution-center claim.

- Added `docs/SKILLZ-FORGE-CAPABILITY-MATURITY-AUDIT-2026-08-04.md` (now
  archived at `docs/archive/planning-2026-08/`), a capability-first review of
  the deployed Forge application. It records a 67/100 M3 decision-workbench
  assessment, observed capabilities beyond the earlier catalog-stage roadmap,
  confirmed M4 blockers, and an ordered build directive.

- Added `okhp3-skill-promotion` to `universal/` and synchronized its portable
  package to `.agents/skills/` and the root `skills/` publication mirror. The
  package defines source selection, provenance, safe mirror verification,
  public-safety gates, and canonical promotion handoff without autonomous
  publication. Updated `okhp3-skill-cataloger` to exclude root `skills/`
  publication mirrors from the canonical full distribution index.

- Added the authored `knowledge-operations/` family with seven portable,
  provenance-aware lifecycle skills for intake, triage, evidence, research,
  validation, graduation, and promotion. Added `okhp3-skill-discovery` to
  `universal/` and `okhp3-session-handoff` to `context-extraction/` after
  family-placement review. Community-originated packages remain unchanged.

- Added `okhp3-equilibrium-review`, a reusable five-role evidence, disruption,
  adjudication, and release-review workflow for documents, data evaluations,
  hypotheses, reports, and Agent Skills, with a provider-neutral Python
  orchestrator and machine-readable review records.

- Added `okhp3-repository-janitor`, an audit-first workflow and helper script for reconciling multiple local Git mirrors with `origin/main`, preserving uncertain work, and preparing evidence-gated branch merge and pruning decisions.

- Added 14 brand-specific forks under `glee-fully/` and `askjamie/` for visual style registration, FoundRy repository creation, content-first repository organization, ChatGPT project migration, shared thread-context extraction, and ChatGPT and Claude thread adapters. Each fork preserves its generic source workflow and adds an explicit brand overlay grounded in the current public site positioning.

- Added brand-specific GPT creation forks under `glee-fully/` and `askjamie/`: `okhp3-glee-fully-gpt-builder`, `okhp3-glee-fully-gpt-readiness`, `okhp3-askjamie-gpt-builder`, and `okhp3-askjamie-gpt-readiness`. They derive from the generic `agent-foundry/` Custom GPT packages and apply the current public Glee-fully and AskJamie positioning as explicit overlays.

- Added the `glee-fully/` family-level `okhp3-glee-fully-foundry` skill. It governs Glee-fully Tool and Tool-ette hierarchy, Persona Density, Twig `Best for` boundaries, leaf logic, sibling awareness, and canon-seal readiness. The consumer-skill conversion remains deferred until clustering is complete.

- Added the `outcome-modeling/` family with a Foundry-3.1-aligned core and four domain adapters: sports, NFL fantasy picks, business-sales, and prediction markets. Each package includes frozen development evaluations, an external-required holdout declaration, and a version-matched benchmark record marked `not-run`.

- Added `okhp3-repository-organizer`, a content-first workflow for profiling organically grown local Git repositories, choosing selective governance scaffolding, and executing approval-gated reorganizations without forcing an application layout.
- Added `okhp3-brand-style-registry`, a public, profile-driven workflow for capturing named visual styles and applying primary and explicitly bounded supporting profiles to SPAs and related artifacts.
- Added `okhp3-database-cartographer`, a read-only SQL schema-reflection,
  specification-diff, and Mermaid ER-handoff skill in the universal family.
- Added the `context-extraction/` distribution family with nine skills for cross-platform AI-thread extraction, platform-specific capture, provenance-preserving handoffs, and ChatGPT project migration.
- Added `okhp3-custom-gpt-readiness` and `okhp3-custom-gpt-skill-conversion-planner` with structured dossiers, gap analysis, semantic-loss tracking, and Foundry handoffs for the Custom GPT lifecycle.
- Added technology inventory, explicit Mermaid CLI and PyYAML dependency declarations, Dependabot configuration, and scheduled version-inventory pull-request automation.
- Added root `AGENTS.md` routing index for active and planned skills.
- Added Mermaid family skeletons:
  - `okhp3-mermaid-core`
  - `okhp3-mermaid-bpmn`
  - `okhp3-mermaid-architecture`
  - `okhp3-mermaid-data`
  - `okhp3-mermaid-publish`
  - `okhp3-mermaid-update`
  - `okhp3-mermaid-repair`
- Added LinkedIn family skeletons:
  - `okhp3-linkedin-voice`
  - `okhp3-linkedin-angles`
  - `okhp3-linkedin-post`
- Added process-capture meta-skill skeleton:
  - `okhp3-process-capture`
- Added Notion capture router family:
  - `okhp3-notion-capture-router`
- Added ReFolDec family skeleton:
  - `okhp3-refolddec-core`
- Added placeholder family area for `askjamie/`.
- Added `PUBLIC_SURFACES.md` to document the canonical OverKill Hill landing-page strategy and contextual Glee-fully / AskJamie touchpoints.
- Added `PUBLISHING.md` for validation, release, registry, and promotion workflow.
- Added `SECURITY.md` for skill supply-chain and employer-data safety posture.
- Added `skillz.manifest.json` as a lightweight machine-readable manifest.

### Changed

- Updated `docs/PUBLIC_SURFACES.md` and the root README to the current
  113-skill, 15-family public inventory and the observed Forge maturity. The
  document now distinguishes the active AskJamie and Glee-fully families from
  historical placeholders and explicitly prevents public release or M4 claims
  until their truth gates pass.

- Completed the 2026-07-31 Foundry metadata and presentation audit for all 92
  non-Community distribution skills. Repaired 25 packages, preserved existing
  versions except for assigning `0.1.0` to `universal/okhp3-repository-janitor`,
  and left all 13 Community packages unchanged. Updated the maturity-reforging
  PRD and machine-readable review record for the current 105-skill, 15-family
  inventory. This is an analytical structural pass, not a maturity promotion.

- Added the 2026-07-29 repository-wide maturity audit and Replit reconciliation
  PRD. The audit records all 75 distribution skills, package versions, first
  Git records, last modifications, package resources, maturity, and evidence
  state. The Forge catalog now keeps `usable` distinct from `validated` and
  exposes evidence states for none, local checks, analytical design, not-run,
  historical, and live records.
- Enhanced all five `outcome-modeling` skills to version `1.1.0` with
  computational-model references, plain-language glossaries, synthetic JSON
  fixtures, dependency-free Python helpers, package-level calculation tests,
  and evaluation cases for reproducible arithmetic. The helpers are local and
  read-only; live performance evidence remains not run.
- Advanced `okhp3-skill-foundry` to `3.1.0`, an analytical structural-integrity release. It enforces coherent evaluation and benchmark versions, finite protected/external-required holdout states, dated learning-ledger validation, current-state mirror-hash records, and regression tests for invalid evidence states. The release does not claim fresh live benchmarking, unseen-holdout results, task-quality uplift, or production readiness.
- Synchronized the `3.1.0` Foundry core, its verification record, and its validator regression suite to the project-local active copy and every discovered authorized `.agents/skills/okhp3-skill-foundry` mirror. The current-state record verifies present equality only and does not recreate unrecorded historical authorization or pre-sync state.

- Renewed `okhp3-skill-foundry` to version `3.0.0` with portable-core and host-adapter boundaries, risk-based version-specific evaluation records, protected-holdout rules, non-compensatory critical-risk gates, a learning ledger, a reviewed mirror manifest, and a conditional dissent protocol. The protocol treats agreement as a trigger for falsification and material disagreement as a trigger for evidence-based negotiation; it does not claim consensus or a historical benchmark proves current quality.
- Synchronized the reviewed Foundry core package, including its evaluation, evidence, validator, and equilibrium-review resources, to the project-local active copy and every discovered authorized `.agents/skills/okhp3-skill-foundry` mirror. Local `workspace/` evidence was intentionally excluded from propagation.
- Refined `okhp3-repository-organizer` with explicit assess/propose/execute inputs, optional-tool fallback behavior, assessment-only output semantics, compact portable examples, and stricter read-only inventory argument and truncation diagnostics. Bumped the skill package to `1.1.1`.
- Hardened `okhp3-repository-organizer` with a cross-platform naming gate covering ASCII-safe web paths, case and Unicode normalization collisions, Windows reserved names, URL and shell hazards, and conservative path-length diagnostics.
- Reindexed the full distribution surface at 68 skills across 11 active families, refreshed all generated `README.md` and `FAMILY.md` catalogs, refreshed the 18-entry project-local support catalog, and regenerated the Forge search catalog.
- Shortened 15 public and 7 project-local package identifiers to a 36-character maximum, updated their frontmatter, eval manifests, routing, manifest, stack references, and generated catalogs, and added a portable path gate to the Foundry validator.
- Hardened `okhp3-skill-cataloger` for UTF-8 Windows-console output and documented the explicit Forge search-index refresh step.
- Hardened `okhp3-skill-foundry` with a recursive, line-ending-safe validator that enforces current portable Agent Skills limits for names, descriptions, compatibility, bodies, and repository paths.
- Moved detailed observance-calendar and LDS reference-format material into focused reference files to keep every `SKILL.md` at or under the 500-line progressive-disclosure limit.
- Updated all Replit handoff PRDs to the 68-skill public inventory and required Replit to rebuild generated catalog data rather than preserve stale counts, timestamps, or package identifiers.
- Updated the Skillz Forge generated catalog, build pipeline, and curated AI conversation capture stack so new and improved repository skills are represented automatically. The catalog builder now preserves nested frontmatter metadata such as versions, categories, and maturity signals.
- Updated the Skillz Forge and OverKill Hill Replit handoffs, public-surface family cards, agent routing guide, and machine-readable manifest to reflect the current inventory and distinguish public distribution skills from project-local support tooling.
- Hardened the `agent-foundry`, `linkedin`, `mermaid`, `notion`, and `universal` skills against the current Agent Skills format: standardized discovery metadata, clarified scope and output contracts, replaced Mermaid scaffold references with operational guidance, tightened connector and publication safety, and removed brittle quota/platform guarantees.
- Created the `agent-foundry/` family and migrated the Custom GPT readiness, builder, and Agent Skill conversion-planning packages from `universal/`; updated the catalogs, routing guide, Forge catalog, and Pages workflow path.
- Generalized `okhp3-notion-capture-router` from a personal-workspace capture workflow into a platform-neutral Notion export and API/connector usage contract for pages, databases, and data sources.
- Clarified that GitHub is the installable source of truth, Notion is the strategy and decision ledger, and OverKill Hill is the canonical public landing surface.
- Updated root catalog, index, and README to include the Notion capture router and ReFolDec family.
- Merged `CLAUDE.md` into `AGENTS.md`; deleted `CLAUDE.md`.

### Removed

- Removed manually maintained `SKILLS.md` (was: human-facing catalog and maturity tracker).
  - Maturity model and promotion priority moved to `BACKLOG.md`.
  - Planned and active family status moved to `BACKLOG.md`.
  - Catalog upkeep rules moved to `BACKLOG.md`.
  - Skill family cards updated in `PUBLIC_SURFACES.md`.
  - Skill routing table is now auto-generated by `okhp3-skill-cataloger --full`.

### Next

- Verify every active `SKILL.md` frontmatter block.
- Add GitHub topic tags.
- Mermaid Core + BPMN + Publish promoted from skeleton/draftable to usable maturity (see promotion priority in `BACKLOG.md`); `update`, `repair`, `architecture`, `data` remain.
- Add worked examples and validation checklists.
- Tag `v0.2.0` after the first `usable`-maturity skill path is complete (see `v0.1.0` above for the infrastructure/documentation bar already met).

## 2026-09-06: Universe map skill candidate

Added `mermaid/okhp3-universe-map` 0.1.0 with an index-driven Python generator,
Mermaid templates, quality examples, regression tests, and integration guidance.
Installed verified local copies in all three public site repositories.
See `universe-map-validation-2026-09-06.md` for actual checks and limitations.

## 2026-09-06: Universe skill checkout portability

Version 0.1.1 enforces LF within the package so Git checkout preserves exact
core-file equality across the canonical and three installed copies.


### Universe map 0.1.2 regression fixes

Canonicalize origin-only homepage URLs and reject output directories anywhere inside the skill package. All 13 regression tests pass, including duplicate homepage detection and nested package output rejection in write/check modes. All 12 core files synchronized to the three site repositories.


### Universe map 0.1.3 overlay normalization

Normalize homepage URLs consistently across index, overlay keys, page parents, and concept parents. Reject duplicate canonical overlay keys and foreign-origin references. All 15 regression tests pass, including uppercase HTTPS origins and default-port normalization. Canonical origins are applied consistently to indexes and overlays; whitespace remains explicitly rejected. Site copies synchronize after review.


### Universe map 0.1.4 loose-end review

Fix slashless ancestor inference and require explicit parents for ambiguous slash aliases. Clarify trusted local index file selection, including absolute and parent-relative paths; reject malformed paths and remote URLs. All 19 regression tests pass, including repeated-slash ancestors, trimmed inputs, and rejected UNC/network paths. Closes remaining PR76 review findings.
