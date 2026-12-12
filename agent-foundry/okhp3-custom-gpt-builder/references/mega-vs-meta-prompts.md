# Mega-Prompts vs Meta-Prompts

This reference preserves the mega-prompt versus meta-prompt comparison: what each is, how they differ, when to use which, and how to migrate from one to the other. Load it when an instruction set has grown into one wall of text, or when deciding whether a builder should ship a task prompt or a prompt-design system.

Sources: two private Notion capture records (title only), "Thread Archive: Mega vs Meta" and "Thread Archive: Mega vs Meta Prompts". Both thread rows were empty and pointed to a canonical archive page, "Mega vs Meta Prompts" (dated 2026-01-25, status canonical), which a second thread was merged into in 2026-06 through a pointer page, "Mega vs Meta: Difference-Page Rewrite". The definitions and examples come from the side-by-side page that archive names as canonical, "What's the Difference Between a Mega-Prompt and What Is a Meta-Prompt?". The two duplicate captures are merged here into one reference.

## Definitions

**Mega-prompt.** A big, self-contained instruction block aimed at producing a direct answer. One long blob pasted into the model that mixes identity, goals, rules, style, examples and edge cases. The prompt itself does the work. Think of it as one giant spell cast on the model. The archive also describes mega-prompts as large, structured, reusable "playbook" prompts that run a recurring task.

**Meta-prompt.** A prompt about prompts. It tells the model how to design, adapt and manage other prompts. It operates one level up, describes how to think rather than just what to say, and encodes rules, patterns and validation for promptcraft. Think of it as the operating manual for building and running prompts.

## The level difference

| Level | Example |
|---|---|
| Base prompt | "Write a product description for this shoe." |
| Mega-prompt | A huge prompt that says who the model is, how to write, what to avoid, with examples, then: "Now write the product description." |
| Meta-prompt | Instructions that tell the model how to build the best prompt for product descriptions, how to adapt it by context, and how to self-check the result. |

A mega-prompt tells the model what to do, in detail. A meta-prompt tells the model how to design the prompts that tell it what to do.

## Anatomy

| Mega-prompt part | Holds |
|---|---|
| Role and identity | Who the model "is" |
| Objectives | What success looks like |
| Inputs and assumptions | What context it can rely on, and what to ask for if missing |
| Style and tone rules | Voice, reading level, formatting, rhythm |
| Content constraints | Length, do and don't lists, legal or safety notes |
| Examples | Positive and negative examples |
| Refusal and safety notes | What to avoid or escalate |

All of it is written once, as one monolithic block. An earlier version of the thread used a shorter mega anatomy: role, scope, input contract, output contract, examples, constraints and style.

| Meta-prompt element | Holds |
|---|---|
| Prompt pattern library | Named patterns: analysis, rewrite, generation, critique, planning |
| Assembly rules | How to combine role, objectives, constraints, examples and tools into a working prompt |
| Adaptation rules | How to change prompts when the goal, brand, risk tolerance or channel shifts |
| Validation and self-correction | How the model inspects its output, detects issues and regenerates |
| Governance hooks | Where brand standards, safety policies and guardrails plug in |

The archive's meta-only page framed the anatomy as: goal and context, audience and stakes, constraints and guardrails, prompt-design tasks, and an evaluation loop.

## Strengths and weaknesses

| | Mega-prompt | Meta-prompt |
|---|---|---|
| Strengths | Fast to write and share; good for experiments and one-off tasks; drops into any chat box | Modular and composable; scales across brands, products and workflows; supports governance, testing and versioning; evolves over time |
| Weaknesses | A wall of text that's hard to read or debug; fragile, since small edits quietly break assumptions elsewhere; not modular; hard to maintain across products, brands or teams | More upfront design; less intuitive for people who think in one big prompt; requires treating prompting as system design |

## Side by side

| Dimension | Mega-prompt | Meta-prompt |
|---|---|---|
| Core idea | One massive instruction blob that directly guides the task | Instructions for how to design, adapt and manage prompts |
| Level | Talks to the model about this task | Talks to the model about how to create prompts for tasks |
| Structure | Mostly linear text, maybe lightly sectioned | Modular patterns, rules, flows and checks |
| Primary output | The final answer to a user request | A well-structured prompt, or prompt plan, for another run |
| Best for | One-off tasks, demos, quick experiments | Serious systems, reusable GPTs, brand-grade governance |
| Maintenance | Manual, brittle, high risk of contradictions | Change by module; easier to version and test |
| Risk profile | Higher drift, inconsistency and surprise behavior | Designed for alignment, repeatability and stress-testing |

## Worked examples

A mega-prompt:

```txt
You are an expert marketing strategist for premium outdoor brands.

Your goals:
- Analyze the user's product description.
- Identify the core audience and emotional hooks.
- Rewrite the description in a clear, energetic, benefit-driven way.

Rules:
- Use direct, concrete language.
- Avoid hype and empty buzzwords.
- Write at an 8th-grade reading level.
- Make the product feel aspirational but grounded.

Format:
1. Quick diagnosis (2 to 3 bullet points).
2. Rewritten description (3 to 5 sentences).
3. Optional tagline (1 line).

Now ask the user: Paste your current product description.
Then follow the steps above.
```

A meta-prompt for the same job:

```txt
You are a prompt designer inside a larger system.

Your job is NOT to write the final marketing copy.
Your job is to design the best possible task-specific prompt for another model.

When the user provides a goal and some context, follow this process:

1. Classify the task into one of these patterns:
   - Analysis
   - Rewrite / Refine
   - New Content Generation
   - Planning / Roadmapping

2. For the chosen pattern, build a structured prompt with these parts:
   - ROLE: who the model should act as, tuned to the user's domain.
   - OBJECTIVES: 2 to 3 clear, outcome-focused success criteria.
   - INPUT CONTRACT: what the model can rely on from the user, and what to ask for if missing.
   - CONSTRAINTS: style, length, tone, legal or brand "do/don't" rules.
   - FORMAT: explicit sections or bullet structures for the output.

3. Return ONLY the designed prompt text, clearly delimited, ready to be handed to another model.

4. Before finalizing, quickly self-check:
   - Is the task pattern clear?
   - Are the objectives unambiguous?
   - Would another model know exactly what to do?

   If not, refine and simplify once, then return the improved prompt.
```

The archive also kept three meta-prompt skeletons by name: design a workflow prompt, diagnose a weak prompt, and build an instruction spine for a Custom GPT or agent. Their full text wasn't in the archive record.

## When to use each

| Use a mega-prompt when | Use a meta-prompt when |
|---|---|
| You're exploring or prototyping | You're building a system, not a single conversation |
| The task is narrow, low-risk and human-supervised | Multiple prompts, lenses or workflows live under one roof |
| You want something to paste into any chat box now | You care about brand, governance or safety across many interactions |
| | You want to evolve promptcraft without rewriting giant blocks |

## Migrating from mega to meta

1. **Extract modules.** Pull roles, rules, examples and constraints into named chunks.
2. **Define patterns.** Identify the repeatable shapes of work the mega-prompt covered.
3. **Write assembly rules.** Describe how to combine chunks for each pattern and context.
4. **Add validation hooks.** Say how outputs are checked and what happens when checks fail.
5. **Iterate.** Use the meta-prompt to upgrade the system instead of growing one big block.

## Lesson from the source thread: patch, don't replace

The original thread refactored one page three times (meta-only, then mega-only, then meta-only again) by replacing all content each time. Later versions showed template contamination: stray lines from one skeleton turning up inside another, such as a "No buzzwords." line or a half-sentence step in the wrong template. Repeated replace-all edits cause this. Patch sections instead, and do a cleanup pass on any template that's been rewritten wholesale.

## Recommended page structure for a difference write-up

Purpose, Core definitions, Level-difference model, Anatomy (mega vs meta), Side-by-side table, Worked examples, When to use which, Migration path, Direct answer.

## Direct answer

A mega-prompt is a large, all-in-one instruction block that tells the model what to do for a specific task. A meta-prompt is a higher-level instruction that tells the model how to design, adapt and evaluate prompts for many tasks. If you care about scalability, brand fidelity and repeatability, meta-prompt systems become the default, and mega-prompts turn into ingredients, not the whole recipe.

## Relation to this package

`references/instruction-architecture.md` gives this package's layered instruction template. Inferred: a meta-prompt is the design layer that produces instructions in that shape, and the migration recipe above is how a legacy GPT's single instruction blob gets broken into those layers.
