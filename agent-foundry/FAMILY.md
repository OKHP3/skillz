---
family: agent-foundry
display_name: Agent Foundry
skill_count: 5
generated_by: okhp3-skill-cataloger v1.7.2
generated_at: 2026-12-31T06:31:57Z
---

# agent-foundry

The agent-foundry family covers the creation, readiness assessment, and portability planning of AI agents across platform ecosystems. Its scope includes Custom GPTs, Gemini Gems, Copilot declarative agents, OpenClaw agents, and related agent runtimes.

The family keeps platform-specific behavior explicit while preserving reusable product definition, instruction architecture, knowledge design, tool configuration, evaluation, governance, and migration methods.

## Current skills

- `okhp3-custom-gpt-readiness`: assess whether an incomplete Custom GPT concept is ready for build.
- `okhp3-custom-gpt-builder`: design, build, test, and maintain production-quality Custom GPTs.
- `okhp3-gpt-skill-conversion-plan`: plan conversion of a configured Custom GPT into a portable Agent Skill.
- `okhp3-gpt-behavior-baseline`: capture a live Custom GPT configuration and run a scored behavior baseline before migration or conversion.
- `prompt-capture-spec`: save a prompt or chain as an exact copy with a spec, rebuild it, compare versions for drift, or tighten it on request.

Future agent-platform skills should join this family when they govern the creation, assessment, migration, or lifecycle management of an AI agent rather than a general integration or downstream artifact.

<!-- FAMILY_SUMMARY_START -->
The agent-foundry family covers the creation, readiness assessment, and portability planning of AI agents across platform ecosystems. Its scope includes Custom GPTs, Gemini Gems, Copilot declarative agents, OpenClaw agents, and related agent runtimes.
<!-- FAMILY_SUMMARY_END -->

## Skills (5)

<!-- FAMILY_INVENTORY_START -->
*5 skills &nbsp;·&nbsp; inventory last updated: **December 31, 2026 at 06:31 UTC***

| Skill | Description | Version |
|---|---|---|
| [okhp3-custom-gpt-builder](okhp3-custom-gpt-builder/SKILL.md) | Build, audit, and improve OpenAI Custom GPTs with production-grade methodology. Use this skill wh... | 1.3.0 |
| [okhp3-custom-gpt-readiness](okhp3-custom-gpt-readiness/SKILL.md) | Assess an incomplete or newly proposed Custom GPT concept for build readiness. Use when a user ha... | 1.2.0 |
| [okhp3-gpt-behavior-baseline](okhp3-gpt-behavior-baseline/SKILL.md) | Capture a Custom GPT's live configuration and run a scored behavior baseline (on-topic, off-topic... | 1.0.0 |
| [okhp3-gpt-skill-conversion-plan](okhp3-gpt-skill-conversion-plan/SKILL.md) | Plan conversion of an existing Custom GPT into a portable Agent Skill. Use when a GPT already has... | 1.2.0 |
| [prompt-capture-spec](prompt-capture-spec/SKILL.md) | Save an AI prompt or prompt chain as an exact copy plus a spec, rebuild the original from that sp... | 1.0.0 |
<!-- FAMILY_INVENTORY_END -->
