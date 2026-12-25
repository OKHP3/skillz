---
name: localai-compare-answers
description: Score two or more AI model answers to the same prompt on a fixed rubric and recommend which model to use for that task type. Use for "which model did better", "compare these answers", or a local model bake-off.
license: MIT
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: "0.1.0"
  maturity: draftable
  category: universal
  publisher: okhp3
  family: universal
  origin: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Rubric scoring of supplied or same-chat model answers and a routing recommendation for one task type."
  out_of_scope: "Running models, changing model settings, or naming a general winner from one prompt."
---

# Model Answer Compare

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Turn side-by-side answers into a routing decision instead of a gut feeling.

## Input

- The prompt that was tested.
- Two or more answers, labeled by model, pasted or earlier in this chat.
- Optional: latency or tokens-per-second figures the user saw.

If the prompt or the model labels are missing, ask one question.

## Rubric (score 0-3 each)

| Criterion | 3 means |
|---|---|
| Correctness | Every checkable claim is right |
| Grounding | Claims are sourced or clearly labeled; nothing invented |
| Instruction fit | Followed format, length, and constraints exactly |
| Usefulness | The user could act on it without a follow-up |
| Efficiency | Reached the answer without padding or wasted tool calls |

## Procedure

1. Name the task type in one phrase (for example: current-facts research,
   drafting, code, diagram, summarization).
2. Verify the checkable claims that differ between answers, using the search or
   code tools this host offers. If it has none, mark those claims `unchecked`
   and lower the confidence. Do not score correctness from memory when a check
   is possible.
3. Score each answer with a one-line reason per score.
4. Note speed only from figures the user supplied. Never estimate latency.
5. Recommend the model for this task type, and say what evidence would change
   the recommendation.

## Output

```text
Task type: <phrase>

| Model | Correct | Grounded | Fit | Useful | Efficient | Total |

Key differences: <2-4 bullets, with what was verified>
Route <task type> to: <model>, because <reason>
Confidence: <low | medium | high>, single prompt | repeated prompts
```

One prompt is anecdote. Say so, and suggest two or three more prompts of the
same task type when confidence is low.

## Never

- Pick a winner on style when correctness differs.
- Treat one prompt as a general ranking of the models.
- Change model defaults or settings.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
