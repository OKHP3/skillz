# History Salvage, Local LLM Refinery and Governed Memory

This reference preserves the doctrine for turning years of chat history into governed knowledge: inventory before migrating, refine locally, publish curated packets, and keep stale ideas from steering current work. Load it when a migration covers a whole account history rather than one project, or when designing local RAG or profile files from old conversations.

Source: private Notion capture record (title only): "ChatGPT History Salvage, Local LLM Refinery & Memory". ChatGPT thread, 2026-06-14, status Extracted. Its eight suggested extracts are listed at the end. It overlaps with `ai-conversation-export-vault.md` in this package; that file covers export tooling, this one covers salvage doctrine and memory governance.

## Framing

The history is hundreds of rented storage units: some full of junk, some holding valuable artifacts, most never inventoried. The problem isn't storage or note-taking. It's salvage: finding which prompts, responses, frameworks, rabbit holes and dead ends still have value, and migrating only the refined material.

> Chat history is raw ore, not finished knowledge. Notion is the curated operating layer, not the landfill.

| Storage-unit term | System equivalent |
|---|---|
| Raw storage facility | The ChatGPT export |
| Unit registry | Thread Inventory Manifest |
| Labeled moving box | Salvage packet |
| Curated operating warehouse | Notion |
| Raw archive and processing substrate | GitHub and local storage (possibly Replit) |
| Future consumers | MCP-enabled tools |

Projects stay useful as active working spaces, but not as the archive of record. Don't do manual thread-by-thread archaeology; build an inventory and salvage pipeline. Everything should become discoverable; only high-value material should become operational.

## Thread Inventory Manifest

The first mandatory ledger. It makes the archive searchable and governable before any large migration.

| Field | Field |
|---|---|
| Thread title | Contains reusable prompt |
| Thread ID | Contains canon decision |
| Created and updated dates | Contains publishable prose |
| Turn count | Contains technical architecture |
| Primary and secondary domain | Migration status |
| Value score | Destination Notion page |
| Salvage tier | Destination GitHub path |
| Privacy risk | Summary |
| | Extracted assets |

## Salvage tiers

| Tier | Name | Treatment |
|---|---|---|
| 0 | Junk | Transient, duplicated, expired or low quality. Keep only in the raw archive if needed. |
| 1 | Reference | Index, don't migrate to full pages. Useful for explaining how a decision evolved. |
| 2 | Useful | Summarize into Notion: partial frameworks, strategy fragments, draft language, recurring patterns. |
| 3 | Canonical | Must join the working system: doctrine, project canon, prompt architecture, governance rules, operating principles. |
| 4 | Artifact | Immediately reusable or publishable: prompts, essays, diagrams, templates, deck logic, fiction segments, schemas. |

## Salvage packet

The unit of curated migration, so a recovered thread is portable and reviewable without dragging the full conversation into every tool.

Fields: source system, export batch, thread ID, original title, related project, executive summary, why the content still matters, extracted decisions, reusable assets, canon impact, recommended Notion or GitHub destination, next action.

## Notion structure

Separate databases rather than one giant page:

| Database | Role |
|---|---|
| AI Source Thread Inventory | Master index of every thread. |
| Salvage Packets | Curated extractions from valuable threads. |
| Canonical Knowledge | Current rules, principles and frameworks. |
| Reusable Artifacts | Prompts, drafts, diagrams, posts, schemas, templates. |
| Projects / Workstreams | Routing layer tying material to projects. |

The existing Chat Threads and Extracts structure already approximates this; this thread adds the governance needed for stale-context quarantine.

## Local refinery

A local workstation (a Mac in the thread) can process the export privately before anything reaches Notion.

| Component | Role |
|---|---|
| Ollama (or LM Studio, MLX) | Local model serving |
| Python | Parsing, batching, scoring and Notion API calls |
| SQLite or DuckDB | Staging |
| Local embeddings | Clustering and deduplication |
| Notion API | Deterministic upload |
| Notion MCP | Downstream retrieval |

```text
ChatGPT export -> local parse -> local LLM triage -> local database and files
  -> Notion API upload -> Notion MCP reuse
```

### Model roles

| Model | Jobs |
|---|---|
| Fast classifier | Domain tagging, tier scoring (junk to artifact), privacy flagging, duplicate detection |
| Better summarizer | Salvage packets, decision extraction, prompt extraction, canon candidates |
| Embedding model | Clustering, deduplication, related-thread discovery, semantic search |

Local models are strong interns, not the editorial board. They sort and summarize; they don't become the final authority for canon.

### API versus MCP

| Notion API | Notion MCP |
|---|---|
| Bulk structured ingestion | Interactive cross-tool retrieval |
| Creating pages and updating records | Assistants reading curated context |
| Replayable migration jobs | Later reuse from ChatGPT, Claude, Replit and others |
| Deterministic property assignment | |

MCP is a retrieval and use layer, not the best primary bulk migration interface.

## Source material, not training data

| Layer | Becomes |
|---|---|
| Raw chat history | Source material only |
| Distilled profile files | Standing context |
| Curated canon | RAG memory |
| Carefully selected examples | Fine-tuning candidates, later |

Order of work: profile prompt or Modelfile first, local RAG second, true fine-tuning later. Raw history carries obsolete assumptions, hallucinations, abandoned frameworks and old tool limits, so it shouldn't be baked into weights.

Profile files the thread recommended (the original names carried the owner's name as a prefix; `owner_` stands in here):

- `owner_profile.md`
- `owner_style_guide.md`
- `owner_project_map.yaml`
- `owner_response_rules.md`
- `owner_public_private_boundaries.md`
- `owner_known_frameworks.md`
- `owner_disallowed_drift.md`

### RAG before fine-tuning

Facts change, canon evolves and old ideas get superseded. RAG sources can be replaced, reclassified or removed; fine-tuned knowledge is harder to inspect and undo. Fine-tune later only for style, formatting habits, classification consistency, packet generation, Notion-ready Markdown, and public and private boundary recognition.

## Governed memory

Old mistakes aren't bad history. They become dangerous when they stay eligible for default retrieval: stale context with authority leakage.

> Yesterday's learning scaffold can become tomorrow's hallucination substrate.

Contaminants: deprecated assumptions, abandoned frameworks, partial theories, old tech limits, failed naming schemes, early prompt logic, overfit metaphors and contextual ghosts.

> History is not canon.

| Zone | Holds |
|---|---|
| Archive | What happened |
| Lessons | What was learned |
| Canon | What is currently valid |

### Lifecycle states

| State | Meaning | Retrieval rule |
|---|---|---|
| Active Canon | Current operating truth | Allowed in default context |
| Working Hypothesis | Plausible but unsettled | Allowed with caution |
| Historical Context | Explains how we got here | Only when historically relevant |
| Deprecated | Formerly useful, now replaced | Not allowed to steer output |
| Rejected | Actively wrong or harmful | Only as a cautionary example |
| Dormant / Revivable | Not useful now, may matter later | Only when explicitly requested |

### Negative canon (the boneyard)

Preserve the mistake without letting the mistake steer the machine. Candidate names from the thread: Negative Canon, Deprecated Canon, Canon Graveyard, Anti-Ledger, The Boneyard, or a `canon_boneyard.md` file.

A deprecated-idea record holds: former belief, why it made sense then, why it's deprecated now, salvageable lesson, current replacement, retrieval rule.

### Chunk metadata for local RAG

A naive vector store retrieves by similarity, not truth status. Tag every chunk:

| Field | Purpose |
|---|---|
| `status` | Lifecycle state |
| `ecosystem` | Which project or brand |
| `valid_from`, `valid_until` | Time bounds |
| `supersedes`, `superseded_by` | Lineage |
| `retrieval_allowed` | Whether it can be retrieved at all |
| `default_context_allowed` | Whether it can appear without an explicit request |

Default retrieval includes only Active Canon and Working Hypothesis. Everything else needs an explicit request.

### Notion properties

Lifecycle Status, Canon Authority, Superseded By, Supersedes, Use in AI Context, Publication Safe, Confidence, Last Reviewed, Review Reason. These keep Notion from becoming another uncontrolled archive with better icons.

Keep employer-sensitive, family and private material, and public material in separate lanes; never blend them automatically.

## Decisions

- Don't inspect every thread by hand.
- Export and preserve raw history locally.
- Build the manifest before migrating anything.
- Don't dump raw history into Notion.
- Don't treat raw history as local LM training data.
- Use local LLMs for classification, summarization, privacy flagging and packetization.
- Use the Notion API for deterministic upload and Notion MCP for downstream retrieval.
- Build profile files and local RAG before fine-tuning; fine-tune only on curated examples.
- Separate archive, lessons and active canon.
- Exclude deprecated, rejected and historical material from default retrieval.
- Keep dead ends as negative canon.
- Require retrieval-permission metadata before any recovered thread becomes active context.

## Open questions

- Should the lifecycle model become a formal property schema in Chat Threads and Extracts?
- Should a separate Canon Boneyard database exist?
- Should the export vault concept include lifecycle governance by default?
- SQLite, DuckDB, Qdrant or a hybrid for staging?
- Which local model should do first-pass triage: Qwen, Gemma, Llama, Phi or a mix?
- Should negative-canon examples feed a later fine-tune for classification behavior?

## Suggested extracts (from the record)

1. Chat history is raw ore, not finished knowledge.
2. Local LLMs are a private refinery for archive triage and packetization.
3. Raw conversation history is source material, not training data.
4. RAG should precede fine-tuning for personal memory because canon evolves.
5. History is not canon; archive, lessons and current truth must be separated.
6. Deprecated rabbit holes become context contamination while still eligible for retrieval.
7. Negative canon preserves mistakes without letting them steer future output.
8. Every recovered thread needs lifecycle status, authority level, privacy level and AI retrieval permission before becoming active context.
