---
name: dispatch-route
description: >
  Route a captured task to an executor by category, capability tier and access,
  local or free first. Use for "who should do this", "route my inbox", "what can
  run locally", or moving the next task into Now. Recommends and records;
  doesn't execute, hand off running work, or close. For planning a whole build
  across tools, use okhp3-token-aware-routing.
license: MIT
compatibility: >
  Works in any Agent Skills host. Live updates need read and write access to the
  hub, for example a Notion connector or MCP server. Without it, the skill works
  from pasted text.
metadata:
  author: Jamie Hill (OverKill Hill P³)
  version: 0.1.3
  maturity: draftable
  category: personal-operations
  publisher: okhp3
  family: dispatch-desk
  origin: okhp3/skillz
  homepage: https://overkillhill.com
  author-github: https://github.com/OKHP3
  in_scope: "Choosing and recording the executor for a hub row's next action, and promoting a row to Now on the owner's yes or a standing rule."
  out_of_scope: "Writing routing rules, running the work, handing off work already under way and closing rows."
---

# Dispatch route

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Pick who should do a row's next action, local or free first when that's good
enough, and write down why. This skill proposes. The owner or a standing rule
assigns.

## Scope

Run by the coordinator. Before the first write, read the
[hub contract](references/hub-contract.md). Read the
[routing ladder](references/routing-ladder.md) before you set a tier.

**Inputs:** one row or the whole Inbox, the routing rules page with its executor
roster, the latest allocation snapshot if there is one, and any standing rule.
With no roster, ask the owner which executors they have, and write nothing until
they answer. When the owner only asks who should do something, recommend, and
offer to record it.

## Procedure

1. **Check that it's ready.** Route rows in Inbox, Next or Parked, and Waiting
   rows whose wait is over. For a row in Handoff pending with no receiver,
   recommend one and leave the rest to `dispatch-handoff`. A row in Now needs that
   skill too, unless the owner parks or swaps it. Every row needs a Next action
   and a Done when check. If either is missing, send it back to
   `dispatch-capture` and name the gap.
2. **Route the next action only.** When later steps need someone else, note that
   in the brief and leave them unrouted.
3. **Check the gate.** If the next action is itself a gated act, or needs the
   owner's presence, judgment or sign-in, propose the owner with tier Owner only
   and skip to step 6. If somebody could prepare it first, suggest that as the
   Next action and route it on the owner's yes. Split a step that mixes both, such
   as "write the notice and post it". The Next action is then the writing.
4. **Set Capability tier** with the ladder. Start at Local first and move up only
   for a reason you can name.
5. **Choose the executor.** Local first beats a frontier default when a local
   executor can meet the checks. Otherwise start from the category's default, then
   its fallback. Drop every executor that can't do the step, lacks the
   access or connector it needs, may not hold this material, is marked never for
   the category, or has no allowance left. If neither the default nor the fallback
   remains, take the least costly executor that does. Unused allowance only breaks
   a tie.
6. **Record it.** Write Capability tier, Proposed executor, Routing note (rule
   used, tier reason, allocation reading and its date, or unknown) and Status
   Next. Replace a Progress / blocker line that no longer holds. If the row still
   names another Current executor, clear that field so the old one can't start it.
   A Waiting row keeps its status and Current executor until step 7. If nothing
   can do the step, leave the row where it is and say what's missing.
7. **Promote to Now** only on the owner's yes in this conversation or a standing
   rule that covers the category. Look for another row in Now first. If there is
   one, offer to park it, swap, wait or, when it looks finished or stale, record
   it as finished. The contract's One Now part says what to tell the owner with
   them. Show the new row's Done when checks in the same message. Until the owner
   picks, write "ready, waits for the Now slot" in Progress / blocker.

   Once the slot is free, set Current executor, clear Proposed executor, add this
   executor and date to Executor history, set Started on if it's empty, Progress /
   blocker to "assigned to `<name>`, `<date>`" and Status Now. Log the move and read
   the row back to verify it.

When the owner parks or swaps a row out of Now, log it with `paused` as the
contract's One Now part says, before the next row goes to Now.

If a default comes from a rule still marked Proposed, say so. It can inform a
recommendation but never an automatic assignment.

## Output

Per row: proposed executor, tier, the rule or reason that decided it, and
whether it's in Now. For a batch, one table sorted by Intent (Need to first),
then Review by.

For an executor that can't write to the hub, also fill in a
[Dispatch card](references/dispatch-card.md) once the row is assigned, and log the
claim that goes with it. Name the executor to the owner by the name the owner
uses.

## Limits

- Never sets Current executor without the owner's yes or a standing rule.
- Never starts the executor. When the owner says "start", say that the row is
  assigned and how to start it: tell that executor, or paste its card.
- Records an allocation reading in the platform's own units, or unknown. Never
  estimates one, and never treats unknown as zero or as plenty.
- Never sends work to a paid platform to use up an allowance.

## Validation

Development cases are in [evals/evals.json](evals/evals.json). Version 0.1.3 is
draftable. No benchmark or unseen holdout has been run.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
