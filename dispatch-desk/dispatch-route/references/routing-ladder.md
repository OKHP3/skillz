# Routing ladder

Ask the four questions in order and stop at the first yes.

| # | Question | Tier |
|---|---|---|
| 1 | Is the next action a gated act, or does it need the owner's presence, judgment or sign-in? | Owner only |
| 2 | Can a local or free executor do it well enough, and hasn't already failed at it? | Local first |
| 3 | Can a frontier assistant do it without something only one platform has? One on the roster is enough. | Any frontier |
| 4 | Does it need something only one platform has? | Frontier required |

A person other than the owner, such as a printer or a bookkeeper, has no tier.
Propose them when the step is theirs to do, leave Capability tier empty and give
the reason in Routing note. If they aren't on the roster, ask the owner to add
them, and leave Proposed executor empty until then.

If all four answers are no and no such person can do it, nothing on the roster
can do the step. Say what's missing and don't route it.

## When local is enough

Answer yes to question 2 when all of these hold:

- The inputs are already on disk or in the hub.
- No live sign-in is needed.
- The output is a draft or a transformation, such as a summary, a
  classification, an extract, a rename, a reformat, a first draft or a routine
  code edit with tests.
- It fits the local model's context window.

Missing hub access isn't a reason to say no. A Dispatch card carries the brief in
and the report out.

Material the owner wants kept off outside platforms stays local or with the
owner, whatever the other answers are.

## Choosing between executors

The tier comes first. A Local first step goes to a local or free executor, even
when the category's default is a frontier assistant. If none is free to take it,
use the next tier up and say why.

Among the executors that fit the tier, use these in order. Go to the next only
when the one before leaves a tie.

1. **Capability:** it can do this step at the quality the Done when checks need.
2. **Access:** it holds the connector, files or runtime the step needs, or a
   Dispatch card can carry what's missing.
3. **Privacy:** the owner's rules let it hold this material.
4. **Category rule:** default before fallback, and never one marked never.
5. **Cost:** the least costly of those left.
6. **Allowance:** the most known headroom. An unknown reading ranks after a known
   one. Never use zero or a guess in its place.

An executor that has reached its cap can't do the step until it resets. Unused
allowance is never a reason to move work off a cheaper executor.

## Moving a task up or down

- **Up one tier** after a failed local attempt or a failed quality check. Write
  in Routing note which one it was.
- **Down one tier** when a recurring task has passed its checks on a local run
  twice. Propose it as a rule change and let the owner confirm.
- **Frontier required** always names the capability, such as a connector, a
  context length or a builder runtime. "Better" isn't a capability.

## Routing note format

```text
Rule: <category row, or none>. Tier: <tier>, because <reason>. Allocation: <reading, unit and date read, unknown, or not needed>.
```

When allowance broke a tie, give both readings.
