# Capture and Route Protocol

This reference is the canonical intake protocol behind `okhp3-notion-capture-router`. The router's SKILL.md says how to run a capture; this file records the protocol it grew from: the seven steps, the Boundary Gate, V3's dual-domain routing and multi-relation schema, and how each version changed. Load it when you need the reasoning behind a routing rule or when you're revising the protocol itself.

Sources: four private Notion capture records (title only): "Capture & Route Protocol (canonical, archived)", "Capture & Route Prompt v2", "Capture & Route V3 Design: dual-domain routing and multi-relation schema" and "v[current] System Intake Definition". Workspace ids, data-source ids and page links in those records are deliberately left out.

## Doctrine

> Notion is the library; the chat is a quarry. Capture extracts that compound, not transcripts.

Two rules carry the protocol. First, over-capture: it's cheaper to prune later than to re-mine a deleted thread. Second, the origin lane is a hard rule, not a preference. Work content never lands in the personal brain.

## The two layers

| Layer | One row per | Fields |
|---|---|---|
| Chat Threads | conversation | Title, Platform, Origin, Date, Domain (relation), Project (relation), Key extracts (relation), Summary, Status, Link |
| Extracts | durable nugget | Title, Type, Confidence (High, Medium, Low), Status, Next action, Source thread (relation), Domains (relation), Projects (relation) |

Two supporting data sources sit beside them: Domains (each row has a Hub Page, Rules/boundaries and Routing Notes) and Projects.

| Vocabulary | Values |
|---|---|
| Origin | JMH (personal), OKH (OverKill Hill), WORK (employer), MIX |
| Thread Status | Inbox, Triaged, Active, Extracting, Extracted, Archived |
| Extract Status | Captured, Needs review, In use, Canonical, Archived |
| Extract Type | Decision, Framework, Prompt, Checklist, Definition, Outline, Draft, Research Finding |

## The seven steps

The canonical record numbers these Step 0 through Step 7; v2 renumbered them as seven steps by merging backlink and archive. This table uses the v2 numbering and notes where canonical split a step.

| Step | Name | What it does |
|---|---|---|
| 1 | Boundary Gate | Load context, then set Origin. WORK, or MIX that carries employer content, is summarized in the chat only and routed nowhere in the personal brain. The personal brain takes JMH, OKH and clean MIX. |
| 2 | Exhaustive extraction | Produce a one-line summary and an exhaustive nugget list: decisions, frameworks, prompts, checklists, definitions, drafts, research findings, open questions, rejected options with why, caveats and rationale. |
| 3 | Domain routing | Match each nugget against the Domains table's Rules/boundaries and Routing Notes and return the Hub Page. At low confidence, offer the top two candidates and ask. Never invent a domain. |
| 4 | Dedupe | Check both layers and classify each item as new, partial overlap or already captured. Update the existing row on overlap; skip true duplicates. |
| 5 | Dual-layer writes | Write the Chat Threads row and one Extracts row per nugget. High-confidence extracts are candidates for promotion toward Canonical. |
| 6 | GitHub reconciliation | Check the OKHP3 repositories through a repo-to-Notion routing index (each repo has exactly one Notion anchor). Build a gap table of Nugget, In Notion?, In GitHub?, and flag anything in neither. |
| 7 | Backlink and archive contract | Canonical split this into Step 6 (backlink) and Step 7 (archive). See below. |

### Extraction fidelity rules

- Keep phrasing verbatim when the phrasing carries the value.
- Keep numbers, names, dates and caveats intact.
- One idea per Extract.
- Exhaustiveness lives at the nugget layer. A transcript dump is not a capture.

### Backlink

The per-thread URL isn't in the connector payload. The platform can be inferred; the URL can't. Mark the link pending and ask the user to paste it. Never fabricate one. Threads run inside Notion's own AI are the exception, because the page link is known.

### Archive contract

A thread moves to Archived only when all of these hold:

- At least 70% of its value has been extracted.
- It has a Title, an Origin, a one-line Summary and at least one real backlink (a Domain hub or a repo).
- It is retrievable on four axes: Topic or Domain, Date, Origin, and a canonical destination link.

If any condition fails, the thread stays Extracted with the gap noted.

## Boundary Gate

The gate runs before anything else is written. Its job is containment, not tagging.

| Origin | Personal brain | Behavior |
|---|---|---|
| JMH | Yes | Route normally. |
| OKH | Yes | Route normally. |
| MIX, clean | Yes | Route normally. |
| MIX with employer content | No | Summarize in the chat only. |
| WORK | No | Stop. Summarize in the chat only, or route to a work hub outside the personal brain. |

V2's failure is why the gate is strict: it tagged provenance but still let employer-adjacent items sit in the personal Inbox. V3's doctrine is to contain WORK content in WORK hubs only.

## V3: dual-domain routing

Some captures belong in two places at once. V3 records the protocol's own iteration as the worked example.

| Role | Domain | Domain rule |
|---|---|---|
| Primary | Governance & Protocols | Prompt governance, canon rules, ethical guardrails, operating protocols. |
| Secondary | Experimentation / Meta-R&D | Anything not yet canon. Promote winners into Governance, Tooling or Brand. |

The secondary domain holds the V1, V2 and V3 iteration history until the protocol is stable; the primary domain holds the current canon.

## V3: multi-relation schema

The Extracts Domains property is a relation whose value is an array. One Extract can relate to two or more Domains. When a nugget spans two domains, pass both. The record notes this was confirmed from a schema fetch on 2026-06-20.

## V3: Clean and Enhanced variants

V3 kept two variants on one canonical prompt page.

| Variant | Use | Steps |
|---|---|---|
| Clean | Everyday threads | 1 Summarize; 2 Set Origin (stop if WORK); 3 Find the Domain home via Hub Page and Rules; 4 Dedupe; 5 Capture both layers; 6 GitHub cross-check; 7 Ask the user to paste the Link; 8 Archive gate. |
| Enhanced | High-value threads | Steps 0 through 7 as in the canonical record: exhaustive and lossless. |

Either variant needs a targets block beside the prompt: the live anchors for the brain hub, the intake page, the four data sources, the GitHub owner and the repo-to-Notion index. Without these the AI gets abstractions, not real write destinations. In this public repository the targets stay abstract; supply them from the active workspace at run time, as `destination-contract.md` requires.

## Version lineage

| Version | Date | What changed | Why |
|---|---|---|---|
| V1 | not recorded | Summarize, pick a top-level target, cross-check GitHub, try a backlink. | Broke: the flat buckets no longer existed, whole threads were dumped, there was no Extracts layer and backlinks mostly failed. |
| Canonical | 2026-06-20 | Added Step 0 context load and Boundary Gate, exhaustive extraction with fidelity rules, Domains routing, two-layer writes, dedupe, GitHub gap table, pending backlink and the 70% archive contract. | Replace V1's flat buckets with a two-layer model that compounds. |
| v2 | 2026-06-21 | Renumbered into seven steps and merged backlink with archive. Confirmed all four data sources live. | Simpler to run; same decisions (over-capture, verbatim fidelity, 70% plus four axes, backlink limitation). |
| V3 | after v2 | Clean and Enhanced variants, hard origin lane, required targets block, dual-domain routing, multi-relation Extracts. | V2 still let employer-adjacent items into the personal Inbox. |
| Current | 2026-06-21 | The System Intake Definition: the seven-step intake routing threads into Chat Threads, Extracts, Domains and Projects, reconciled against the OKHP3 repositories. | The operating definition in use. Inferred: it's the protocol `okhp3-notion-capture-router` packages. |

## Known caveats from validation

- Validation passes ran across ChatGPT and Perplexity re-invocations.
- A SQL-style data-source query wasn't available on the workspace plan, so the passes used fetch plus search.
- The GitHub gap for the protocol itself stayed open. The current record flagged 25 nuggets as not in GitHub and named this repository or a future dedicated intake-protocol repository as the best home. This reference closes part of that gap.
