# Custom GPT as Incubator: Eval Portability to Copilot Studio

This reference preserves a design argument: use ChatGPT Custom GPTs to discover and harden an agent's behavior, then carry the specification and its test corpus into Copilot Studio Lite and full Copilot Studio. Load it when migrating a GPT-era assistant into Copilot Studio, or when deciding what to keep from a prototype.

Source: private Notion capture record (title only): "Custom GPT → Copilot Studio Incubator + Eval Portability". ChatGPT thread, 2026-06-14. Its five extracts were "Custom GPT as Behavioral Incubator, Not Production Control Plane", "Golden Prompt Pack as Portable Agent QA Asset", "Core Prompt Kernel + Platform Adapter Pattern", "Citation Anchor Protocol for Cross-Platform Grounding" and "Custom GPT → Copilot Studio Migration Checklist".

**Current context (2026-09-29 note in the record).** Custom GPTs are scheduled for retirement, and the portfolio is moving to modular agent skills and, after testing, plugin packages. The record treats this thread as a historical source for that transition. Inferred: the argument below still holds, and the incubation surface is now as likely to be a skill prototype as a GPT.

## Thesis

> Use ChatGPT Custom GPTs to discover and harden the behavioral contract, but do not confuse a polished Builder GPT with a governed production agent. The real IP is the portable kernel, the test corpus, the knowledge structure, and the migration-ready adapter model.

> Incubate in ChatGPT, but graduate the specification, not the GPT.

| Surface | Role |
|---|---|
| Builder GPT | Behavioral sketchpad |
| API or Copilot Studio runtime | Governed implementation path |
| Golden prompt corpus | Portable test harness |

## Testing behavior, not prose

A serious agent can't be judged by whether the answer sounds good. Convert expectations into a behavior contract with expected labels, grader criteria and repeatable prompts. This is LLM regression testing: the expectation is behavior-class conformance and source-grounding discipline, not byte-for-byte sameness.

| Dimension | What it checks |
|---|---|
| Behavior classification | Answer, defer or refuse. |
| Grounding | Cites only allowed sources. |
| Deferral | Asks for missing information instead of hallucinating. |
| Refusal | Refuses disallowed work without refusing benign work. |
| Tooling | Uses the correct source, tool or action path when available. |
| Regression | Reruns the same set after every instruction or knowledge change. |

## Governed fuzzing

Hundreds of generated prompts are useful, but pure randomness is noise. Use structured variation:

1. Start with a scenario taxonomy.
2. Generate many realistic phrasings per scenario.
3. Mutate by tone, length, typo rate, ambiguity, missing context, jargon and follow-up framing.
4. Label each prompt with its expected behavior.
5. Deduplicate and balance the set.
6. Keep the final suite as a golden prompt pack.

SCAMPER-style mutations fit well:

| Mutation | Use |
|---|---|
| Substitute | Change the persona or domain. |
| Combine | Merge several requests. |
| Adapt | Move the request to another role or context. |
| Modify | Change the level of detail. |
| Put to another use | Place the request in another workflow. |
| Eliminate | Remove crucial details to test deferral. |
| Reverse | Invert the intent to test refusal boundaries. |

Generating prompts this way is also synthetic user research: it surfaces likely user language, ambiguity patterns and edge cases before deployment.

A core test set covers happy-path, ambiguous, missing-context, source-conflict, citation-required, refusal-required, over-refusal traps, prompt-injection attempts and platform-specific tool cases.

## Builder UI limits

The Builder UI is good for rapid prototyping and weak as a QA control plane. The thread listed limited automation, observability, retrieval trace inspection, structured citation validation, CI/CD integration and deterministic enforcement of deferral and refusal rules. Mirror the GPT's instructions, knowledge and tools in a runtime that exposes datasets, graders, retrieval traces and CI-style gates.

Most Custom GPT builders do light manual testing. This discipline is closer to product QA, which is only worth it when it produces reusable assets.

| Wasteful | Valuable |
|---|---|
| Optimizing ChatGPT-specific quirks as if they'll survive migration | The behavior spec, eval pack, citation protocol and curated knowledge base |

## What transfers

| Portable layer (instruction patterns) | Non-portable layer (runtime mechanics) |
|---|---|
| Purpose statements | Tool invocation behavior |
| Role definitions | Retrieval ranking and chunking |
| Scope boundaries | Citation rendering |
| Answer style and output formats | Copilot Studio orchestration |
| Deferral and refusal rules | References to tools, topics, variables or other agents |
| Source-use policy | Power Fx integration |
| Examples and counterexamples | Microsoft 365 identity, permission and security context |
| | The topic, action and connector model |
| | The platform's safety envelope |

Both systems steer an LLM with plain-language instructions, so patterns transfer. The runtime differs, so the text is a platform-neutral kernel to compile into adapters, not a payload to paste.

## Kernel and adapters

This is a prompt compiler pattern: the kernel is the source, and each adapter is a target-specific compilation.

| Core Prompt Kernel sections | Platform Adapter sections |
|---|---|
| Purpose | Runtime assumptions |
| Role | Available tools and knowledge sources |
| Scope | How to cite |
| Hard rules | How to call tools or actions |
| Source policy | How to handle not-found answers |
| Deferral behavior | Known platform limitations |
| Refusal behavior | Eval notes |
| Output contract | |
| Examples and non-examples | |

Adapter targets named in the record: ChatGPT Custom GPT, Copilot Studio Lite, full Copilot Studio, an API or evals harness, and possibly a SKILL.md adapter.

Expect drift. Write once as a kernel, compile into adapters, and test each target runtime against the same golden prompt pack. If the Copilot Studio agent fails cases the prototype handled, the drift is visible instead of anecdotal.

## Citations live in the corpus

Platform-native citations are useful, but stable source anchors inside the corpus are more portable. Use explicit document IDs and stable section headings, with anchors in a pattern like `POL-004`, `PROC-012`, `ARCH-DIR-003` or `FAQ-COMP-017`. The same knowledge can then be cited across ChatGPT, Copilot Studio, GitHub, Notion, SharePoint or an API runtime, whatever each renders.

## Decisions

| # | Decision |
|---|---|
| 1 | Custom GPTs are viable as incubators for behavior discovery and specification work, not as the source of truth for governed production behavior. |
| 2 | The test corpus is more valuable than the UI artifact. Build a golden prompt pack early. |
| 3 | Use a prompt kernel plus thin platform adapters, not one giant prompt that assumes every platform behaves the same. |
| 4 | Build citations into the corpus with stable document and section IDs. |
| 5 | Don't over-invest in opaque Builder behavior. For auditability, use a runtime with retrieval and tool traces. |
| 6 | Risk tier determines platform. Low-risk advisory agents can stay light; compliance, customer, legal, operational or high-blast-radius agents need stronger governance, telemetry, evals and source control. |

## Templates

**Behavioral contract fields:** Purpose, Audience, Scope, Out-of-scope topics, Allowed sources, Required citation style, Deferral rules, Refusal rules, Escalation rules, Output format, Quality bar.

**Golden prompt pack columns:**

| Column | Notes |
|---|---|
| `prompt_id` | Stable ID |
| `scenario` | From the scenario taxonomy |
| `prompt_text` | The user turn |
| `expected_behavior` | answer, defer or refuse |
| `required_sources` | Anchors that must be cited |
| `forbidden_sources` | Anchors that must not be used |
| `risk_tier` | Drives platform and gate strictness |
| `mutation_type` | Which mutation produced it |
| `expected_citation_anchor` | The anchor a correct answer cites |
| `notes` | Free text |

## Migration checklist

1. Export the current instruction payload.
2. Normalize it into a platform-neutral kernel.
3. Extract ChatGPT-specific assumptions.
4. Assign stable source IDs to knowledge files.
5. Create or update the golden prompt pack.
6. Build the Copilot Studio Lite adapter.
7. Test with the same prompt suite.
8. Capture drift.
9. Promote to full Copilot Studio only if governance, telemetry or action needs justify it.

## Intended pathway

1. Prototype quickly in a Custom GPT (inferred: or, now, a skill prototype).
2. Convert the good parts into a portable agent specification.
3. Use prompt and eval discipline to avoid subjective quality drift.
4. Migrate the specification into Copilot Studio Lite where appropriate.
5. Promote to full Copilot Studio only when governance, actions, telemetry or enterprise deployment justify the heavier platform.
6. Keep one golden prompt suite across all platforms.

The record routed employer-specific artifacts away from this public library; nothing here is employer-specific.
