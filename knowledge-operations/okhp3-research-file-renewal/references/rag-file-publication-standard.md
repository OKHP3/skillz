# RAG File Publication Standard

This reference preserves a standard for turning conversational work into RAG-ready knowledge files: how to get a long, well-formed draft out of a chat, how to hold it to a length target honestly, and what header, footer, citation and attribution a publication-grade file carries. Load it when packaging a renewed research file for a retrieval corpus, alongside this skill's own checks.

Source: private Notion capture record (title only): "RAG File Publication Standard: Chat-to-Canvas, Length Control, Citations & Attribution". ChatGPT thread, 2026-06-21, Origin OKH, status Extracted. The thread record itself is short; the substance is in its 18 extracts, which this file consolidates. Confidence ratings from those extracts are kept where they weren't High.

The record notes partial overlap with three earlier captures: "RAG Framework Design: Chunk Size, Overlap & Precision", "Citation Anchor Protocol for Cross-Platform Grounding" and "ChatGPT History as Raw Ore, Not Finished Knowledge". Its new contribution is the integrated standard: article generation, length enforcement, Canvas workflow, citation and attribution, and packaging.

## Principles

- A chat thread is a draft surface, not a knowledge artifact.
- RAG-worthiness beats raw length. A long file that retrieves badly is worse than a short one that retrieves well. This skill's own rule agrees: a length target can't substitute for substance.

## Pipeline

| Stage | What happens |
|---|---|
| Capture | Get the material out of the conversation. |
| Normalize | Put it into a consistent structure and voice. |
| Harden | Add evidence and provenance: sources, anchors, dates. |
| Package | Add header, footer, chunk map and citation infrastructure. |

Canvas works as the bridge from conversation to a durable document: an editable surface where the draft can be shaped before export. Caveat from the record: Canvas is not a substitute for citation review or legal review.

## Prompt structure: the sandwich

| Layer | Holds |
|---|---|
| Top bread | Meta-wrapper: role, capability checks, research and formatting rules |
| Filling | The actual request |
| Bottom bread | Output contract and acceptance tests |

## Length control

"Make it as long as possible" doesn't work. Near-max output needs a numeric target and a compliance test:

1. Confirm which model is running.
2. Confirm its maximum output tokens from official documentation.
3. Compute 90% and 95% of that maximum.
4. Set the target length from those numbers.
5. Define a continuation protocol for when output stops short.
6. Ask the model to self-report its count at the end.

The record's continuation marker is `[CONTINUE: next section = X, starting line = Y]`.

## The MetaMegaPrompt wrapper

The record's wrapper asks the model to:

- confirm its output capability from official docs, and compute the 90% and 95% figures;
- produce Canvas-ready Markdown with a title, front matter, table of contents, numbered sections, glossary, chunk map, FAQ, citations and references;
- use web search for time-sensitive claims;
- use the continuation marker if it runs out of room.

Two findings about the wrapper itself:

- Legacy "you are a world-class expert" preambles are optional. Constraints are mandatory.
- Tone and personality settings are style biases, not capability modes. (Medium confidence.)

## Header fields

| Field | Notes |
|---|---|
| `doc_id` | Stable identifier |
| `title`, `subtitle` | |
| `version`, `status` | |
| `created`, `last_updated` | |
| Authors and roles | Who is accountable |
| Contributors | |
| AI assistance disclosure | See below |
| `license` | See license separation |
| `tags` | |
| Canonical citation | How this file should be cited |

## Footer

- How to cite
- Change log
- Attribution and licensing notes
- References

## Citations

Use numbered references and stable anchors, extending the Citation Anchor Protocol: every borrowed claim carries a reference number, and every section has an anchor that survives re-chunking. For third-party material, record TASL: Title, Author, Source, License, Changes.

## Authorship and AI disclosure

- Credit a Compiler or Author role for the human who shaped and is accountable for the file.
- Record AI assistance in metadata as `ai_assistance: tool, model, disclosure`.
- The AI is not an accountable author.
- Keep license separation: the license on original synthesis is stated separately from the terms of any third-party material.

## Chunk acceptance test

For each section or chunk, ask:

1. Does this chunk identify its topic without relying on the previous section?
2. Does it preserve key terms, numbers, dates and caveats?
3. Does it say whether claims are original synthesis or sourced?
4. Does it carry citations or source anchors for borrowed claims?
5. Does it map cleanly to one retrieval intent?

If a chunk can't stand alone, rewrite it before uploading to a RAG corpus. The extract's next action was to add this test to a RAG QA harness.

## Citation-grade files (Medium confidence)

For files meant to be cited by others: a `CITATION.cff`, explicit versioning, an optional DOI, and a "How to cite" section.

## How this fits the renewal skill

`okhp3-research-file-renewal` already requires citations beside claims, a closed bibliography, honest metadata and self-contained retrieval units. Inferred: this standard supplies the concrete header, footer, disclosure and chunk test those steps can use. It doesn't change the skill's rule that unknown authors or dates stay unknown.
