---
family: context-extraction
display_name: Context Extraction
skill_count: 12
generated_by: okhp3-skill-cataloger v1.7.0
generated_at: 2026-12-10T02:05:21Z
---

# context-extraction

**Status: active.** Eleven distribution packages cover supplied AI conversations,
staged conceptual transfers, continuation handoffs, and project migration. The broader source types below
remain candidate directions rather than claims of shipped capability.

The context-extraction family is the mining, extraction, and refinement layer for source material. Its purpose is to identify the valuable information present in a source, pull that information out with evidence and provenance intact, and refine it into a useful downstream product.

The family is intentionally source-agnostic. Candidate inputs include databases, files, images, conversation threads, and transcripts. The recurring shape is:

```text
source material
→ inspect and profile
→ extract valuable evidence
→ validate and preserve provenance
→ normalize and refine
→ deliver a fit-for-purpose product
```

## Scope boundary

In scope:

- Finding high-value facts, claims, entities, events, decisions, relationships, and signals in source material.
- Separating source evidence from interpretation, inference, and unresolved uncertainty.
- Producing structured extracts, normalized records, summaries, briefs, datasets, or other explicitly requested outputs.
- Making extraction coverage, confidence, provenance, and loss visible to downstream consumers.

Out of scope:

- Replacing source-specific access or rendering skills for databases, documents, PDFs, images, email, chat, or transcripts.
- Inventing facts, silently filling gaps, or presenting interpretation as if it were source evidence.
- Making the family a general-purpose research, writing, or decision-making category without an extraction or refinement step.

## Candidate skill directions

These names are provisional and should be confirmed through the Skill Foundry architecture phase before scaffolding individual skills:

- `okhp3-context-source-profiling`: inspect a source and choose an extraction strategy.
- `okhp3-context-evidence-extraction`: pull target information into a traceable intermediate representation.
- `okhp3-context-normalization`: reconcile extracted material into consistent fields, entities, and records.
- `okhp3-context-refinement`: transform validated extracts into a requested downstream artifact.
- `okhp3-context-provenance-and-quality`: assess coverage, confidence, uncertainty, and semantic loss.

Do not begin scaffolding sub-skills until a concrete recurring workflow, input contract, output contract, and quality gate have been selected. The family should compose with source-access skills upstream and domain or artifact skills downstream.

<!-- FAMILY_SUMMARY_START -->
The context-extraction family is the mining, extraction, and refinement layer for source material. Its purpose is to identify the valuable information present in a source, pull that information out with evidence and provenance intact, and refine it into a useful downstream product.
<!-- FAMILY_SUMMARY_END -->

## Skills (12)

<!-- FAMILY_INVENTORY_START -->
*12 skills &nbsp;·&nbsp; inventory last updated: **December 10, 2026 at 02:05 UTC***

| Skill | Description | Version |
|---|---|---|
| [okhp3-chatgpt-project-migration](okhp3-chatgpt-project-migration/SKILL.md) | OverKill Hill P³ ChatGPT project migration. Use when migrating, preserving, extracting, inventory... | 1.1.0 |
| [okhp3-context-transfer](okhp3-context-transfer/SKILL.md) | Receive or prepare a staged conversation-context transfer and verify the destination read-back. U... | 0.1.0 |
| [okhp3-human-ideation-distillation](okhp3-human-ideation-distillation/SKILL.md) | Run an ideation session where only the human's turns count as source, with a truth gate on every ... | 0.1.0 |
| [okhp3-session-handoff](okhp3-session-handoff/SKILL.md) | Create a durable session handoff or exact-thread closeout receipt. Use when work pauses, crosses ... | 0.3.0 |
| [okhp3-thread-context-extraction](okhp3-thread-context-extraction/SKILL.md) | Extract pasted or uploaded AI chat threads into standalone, actionable Markdown. Use when the use... | 2.1.0 |
| [okhp3-thread-extract-chatgpt](okhp3-thread-extract-chatgpt/SKILL.md) | Extract manually supplied ChatGPT conversations into standalone, actionable Markdown. Use when th... | 2.1.0 |
| [okhp3-thread-extract-claude](okhp3-thread-extract-claude/SKILL.md) | Extract manually supplied Claude conversations into standalone, actionable Markdown. Use when the... | 2.1.0 |
| [okhp3-thread-extract-copilot-m365](okhp3-thread-extract-copilot-m365/SKILL.md) | Extract manually supplied Microsoft Copilot and Microsoft 365 Copilot chats into standalone, acti... | 2.0.0 |
| [okhp3-thread-extract-gemini](okhp3-thread-extract-gemini/SKILL.md) | Extract manually supplied Google Gemini conversations into standalone, actionable Markdown. Use w... | 2.0.0 |
| [okhp3-thread-extract-grok](okhp3-thread-extract-grok/SKILL.md) | Extract manually supplied xAI Grok conversations into standalone, actionable Markdown. Use when t... | 2.0.0 |
| [okhp3-thread-extract-mistral-vibe](okhp3-thread-extract-mistral-vibe/SKILL.md) | Extract manually supplied Mistral Vibe or former Le Chat conversations into standalone, actionabl... | 2.0.0 |
| [okhp3-thread-extract-perplexity](okhp3-thread-extract-perplexity/SKILL.md) | Extract manually supplied Perplexity conversations into standalone, actionable Markdown. Use when... | 2.0.0 |
<!-- FAMILY_INVENTORY_END -->
