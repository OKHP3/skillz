# skillz: Stack Position

`skillz` is the executable agent-skill substrate for the OKHP³ Visual Language Stack.

It packages reusable methods into durable, portable, agent-readable execution contracts. The format is `SKILL.md`. The result is a task that stops needing a human in the loop.

---

## Conceptual Evolution

The progression that produced this repo:

```
mega-prompt
→ reusable prompt kit
→ repo-scoped instruction file (AGENTS.md)
→ SKILL.md
→ portable agent execution contract
→ composable skill family
```

A mega-prompt is authored once, used once, and forgotten.
A SKILL.md is authored once and reused indefinitely.
A skill family is a set of related contracts that compose into a coherent system.

`skillz` is the stable home for that evolution.

---

## Stack Map

The one map of how the OKHP³ projects fit together is the [family map](https://github.com/OKHP3/refoldec/blob/main/ECOSYSTEM.md#the-family-map) in the ReFolDec repository. This page covers only `skillz`.

`skillz` is the public catalog. It packages methods as agent skills. Each skill is edited in the repository that owns it. See [`SKILL-SURFACES.md`](SKILL-SURFACES.md).

Two Mermaid skills draw on sibling projects:

- `okhp3-mermaid-core` pulls its classDef recipes from Mermaid Theme Builder.
- `okhp3-mermaid-bpmn` draws its element patterns from BPMN for Mermaid.

---

## ReFolDec Relationship

ReFolDec names recursive transformations across representation types:

- **Fold** — compress a complex artifact into a more abstract form (idea → diagram, process → SKILL.md)
- **Unfold** — expand an abstract artifact into its primitives (diagram → process narrative, SKILL.md → steps)
- **Refold** — re-express an artifact in a different representation type (diagram → documentation, documentation → SKILL.md)

`skillz` packages these operations as executable contracts.

The `refolddec/` family is the skill home for ReFolDec-native operations.
The `mermaid/` family executes fold/refold operations in the visual domain.
The `process-capture/` family executes fold operations in the process domain.

---

## Mermaid skills: what each one governs

| Skill | What it governs | Where it lives |
|---|---|---|
| okhp3-mermaid-core | Audience, type selection, design system, validation | `mermaid/okhp3-mermaid-core/` |
| okhp3-mermaid-bpmn | BPMN semantics in Mermaid | `mermaid/okhp3-mermaid-bpmn/` |
| okhp3-mermaid-publish | Render, export, MCP publish | `mermaid/okhp3-mermaid-publish/` |

---

## Private / Public Boundary

The OKHP³ Visual Language Stack includes a governance-profile pattern developed through enterprise Mermaid styling work. That work is private provenance.

What is public:

- The governance profile concept (see `mermaid/README.md` — Governance Model section)
- The skill contracts that implement it
- The palette system published via Mermaid Theme Builder

What is not public:

- Any employer-specific color values, system names, or branded artifacts
- Internal process examples tied to identifiable organizations

This boundary is enforced in every skill via the employer-exclusion rule. See `SECURITY.md`.

---

## Why This Architecture

A skill that handles audience adaptation, semantic validation, multi-diagram coherence, and publish routing is not a prompt. It is infrastructure.

`skillz` is the infrastructure layer that makes the Visual Language Stack portable, agent-executable, and durable across runtimes.
