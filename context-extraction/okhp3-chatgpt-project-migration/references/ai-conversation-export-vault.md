# AI Conversation Export Vault

This reference preserves a product-discovery capture: what to do with an AI conversation export too large to open, and whether a local-first archive tool is a real product. Load it when a migration source is a multi-gigabyte account export, or when planning tooling to parse, normalize and search conversation history across providers.

Source: private Notion capture record (title only): "AI Conversation Export Vault: Local-First Archive Tool". ChatGPT thread, 2026-06-14, Origin OKH, status Extracted. The record lists 21 key extracts; its six suggested extract titles appear at the end of this file.

## The problem

The ChatGPT account export produced `conversations.json` and `chat.html`, each larger than 1.5 GB.

- The HTML file isn't operationally useful at that size; browsers hang or crash.
- The JSON file is structurally useful but still needs streaming, splitting, indexing or transformation.
- The export is technically portable but not practically usable without tooling.

> Data portability is not data usability.

## First idea: shard into Custom GPTs or Projects

Splitting the export into themed shards and loading them as Custom GPT Knowledge or Project files was workable but suboptimal.

| Finding | Detail |
|---|---|
| Custom GPT Knowledge | Useful retrieval, but limited file count and text or token constraints. |
| Projects | More generous file limits on the Pro plan, so themed Projects are viable as archive shards. |
| Raw JSON | Uploadable only after splitting, and semantically inefficient. |
| Clean Markdown or plain text | Retrieves better than JSON. |
| Layout | One index file plus many corpus files per theme. |

## The stronger architecture: ETL

This is a data engineering pattern, not a file conversion problem.

| Stage | What happens |
|---|---|
| Extract | Read `conversations.json` as source data. |
| Transform | Normalize conversations into Markdown or another readable or interchange format. |
| Load | Place the result in Projects, Notion, Obsidian, GitHub, a local search index, or a vector or RAG store. |

### Lineage fields to keep

- conversation id
- title
- create and update timestamps
- platform or source
- message order and speaker roles
- derived tags and topic classification
- output file or chunk location

Lineage is what makes auditability, deduplication, retrieval confidence and later Notion or GitHub routing possible. This package's `references/source-manifest-schema.md` is where those fields land in a migration.

## Product concept: a local-first conversation vault

| Characteristic | Detail |
|---|---|
| Runs | Locally on Windows and macOS first; desktop, not mobile. |
| Data | Never uploaded to a third-party service. |
| Imports | Large ChatGPT exports first; Claude and Perplexity later. |
| Model | A normalized internal schema for every provider. |
| Use | Search, filter, browse, export and copy. |
| Exports | Markdown, JSONL, CSV, Notion-ready Markdown, Obsidian vault format, and possibly RAG-ready chunks. |
| Scale | Multi-gigabyte archives through streaming parsers and local indexes. |
| Baseline | 10 GB+ free disk, 16 GB+ RAM preferred, technically comfortable early adopters. |

Hardware was judged less limiting than adoption. The real gate is whether users feel enough archive pain to install a local tool. The name wasn't settled; the working territory was an AI Conversation Vault, Archive or Portability Workbench.

### Why local-first is mandatory

AI conversations can hold personal, business, financial, medical or proprietary material. A SaaS version would make the builder a data custodian with the trust and compliance burden that brings. Local processing improves the adoption story, and the UX has to say plainly that data stays on the device. Local-first is a product differentiator, not just an implementation detail.

## Cross-provider portability (as discussed in the thread)

| Provider | Finding |
|---|---|
| ChatGPT | Account export with `conversations.json` and `chat.html`. |
| Claude | Export paths and community tooling exist. |
| Perplexity | Export or data-download options, plus third-party tools. |
| Gemini, Copilot | Weaker for full-history export; often manual or per-response. |

A universal viewer could normalize every vendor into one UI even where no destination platform can import another's history. These were the thread's findings on that date; check each provider's current export before relying on them.

## Market and white space

The problem isn't unique to one user. Existing repositories, browser extensions, forum complaints, Obsidian workflows and export-to-Markdown tools show recurring demand, and simple JSON-to-Markdown conversion is already crowded.

| Category | Description |
|---|---|
| Commodity converters | One-off scripts that turn ChatGPT JSON into Markdown. |
| Extension and scraper tools | Browser tools that export conversations and break when the UI changes. |
| Product-grade local archive | A durable importer, indexer, viewer, search engine and exporter built for large archives and multiple providers. |

The white space is the third category. Differentiation would come from reliable multi-gigabyte handling, local-first UX, cross-provider normalization, fast search, and downstream export and RAG readiness. The real opportunity is archive orchestration: import, normalize, classify, index, inspect, export and reuse.

## Themes

- Data portability is not data usability.
- Conversation history is an emerging personal knowledge asset: accumulated reasoning, design decisions, project memory, prompt patterns and creative scaffolding.
- Local-first is a product differentiator.
- Retrieval quality depends on transformation quality. Semantic retrieval prefers clean text, metadata, headings, summaries and lineage over raw JSON.
- The real opportunity is archive orchestration.

## Decisions

- Don't rely on opening `chat.html` directly at multi-gigabyte size.
- Treat `conversations.json` as the canonical source of truth.
- Don't upload raw giant JSON to GPTs or Projects unless there's no alternative.
- Prefer streaming ETL into retrieval-friendly records.
- Preserve lineage metadata rigorously.
- Use Projects only as one possible consumption layer, not the archive engine.
- Build local-first for privacy and trust.
- Treat a Windows and macOS desktop app as the likely product shape.
- Position it as a local AI conversation vault or portability workbench, not "just a converter".

## Open questions

- What should the product be called?
- Should the MVP be a CLI, a VS Code extension, an Electron or Tauri desktop app, or a local web UI?
- Which export schemas come first: ChatGPT only, or ChatGPT plus Claude and Perplexity?
- Should output target Notion, Obsidian, GitHub Markdown, RAG JSONL, or all of them?
- Should the MVP include local vector search, lexical search or hybrid search?
- Should the archive become part of the broader local AI and RAG stack? See `history-salvage-refinery-memory.md`.

## Related

The record links a companion artifact: a redacted Claude extract on the local-first context pipeline, kept in the OKHP3 infusing-a-soul repository under its context threads folder. It covers the local-first division of labor, historical archive versus active workspace, lightweight Notion ingestion and a recovery-over-perfection rule. Not verified in this pass.

## Suggested extracts (from the record)

1. Large AI exports create a new portability and usability gap.
2. Raw JSON is a source format, not an ideal retrieval format.
3. AI conversation archives need lineage-preserving ETL.
4. Local-first architecture is mandatory for trust.
5. Cross-provider conversation normalization is a product white space.
6. A product-grade archive tool must be more than JSON-to-Markdown conversion.
