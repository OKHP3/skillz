---
name: dispatch-handoff
description: >
  Hand a task off between AI platforms, local agents or people through a personal
  task hub: checkpoint the releasing session, package the context, have the
  receiver read it back, then transfer assignment. Use for "move this to
  ChatGPT", "finish this locally", "I'm out of messages here", or when Claim ends
  needs_handoff.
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
  in_scope: "Moving live work from one executor to another with a packet, a read-back and a single recorded transfer."
  out_of_scope: "Choosing the receiver, finishing the work, widening its scope and lifting a gate."
---

# Dispatch handoff

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

Move live work from one executor to another without two copies running and
without losing the trail.

## Scope

Three sides take part. Work out which one you are and do that side.

| Side | You are this side when |
|---|---|
| Release | Current executor names you, or the owner asks you to move work you hold |
| Receive | Status is Handoff pending and Proposed executor names you |
| Coordinator | The owner named you coordinator, asks you to complete a handoff, takes the row over themselves, or wants work moved off an executor that can't respond |

One session may release and coordinate. It never releases and receives.

Before the first write, read the [hub contract](references/hub-contract.md).

**Inputs:** the row, the receiver (from the owner or `dispatch-route`), and the
reason in one word: capacity, capability, access or preference, or "not given".
With no receiver named, do the release side with Proposed executor blank, then
ask the owner or run `dispatch-route`. Don't pick one yourself.

## Release side

1. Finish or undo the step in hand, so that nothing is half done. Stop there.
2. Fill in the [handoff packet](references/handoff-packet.md) and put it in the
   Handoff log, below its table. Add the table's row too, with "pending" as its
   date. Name files and links. Never paste a secret.
3. Copy the Gate field exactly as it stands.
4. Add a Progress log entry that starts with `needs_handoff`, which ends your
   claim, and start Progress / blocker the same way. Set Next action to the
   packet's, Proposed executor to the receiver and Status Handoff pending. Link
   the packet in Evidence / handoff only when that field is empty. Leave Current
   executor alone. It's still the record of who held the work.
5. Do no more of the work, even when asked for one last bit. Offer to withdraw the
   handoff or to wait. Write nothing more as the releasing side except a
   correction to the packet.

If the releasing executor can't take part, for example because it's out of
messages, the coordinator does steps 2 to 4 from what the row and its files show,
marks anything it couldn't confirm as open, and logs that the owner ended the old
session.

## Receive side

1. Check that Status is Handoff pending and Proposed executor names you.
   Otherwise report `not_assigned`.
2. Read the packet and open the files you'll need.
3. Write a read-back in your own words in the Handoff log: the goal, the next
   action, the gates it runs into and one risk. Copying the packet's sentences
   isn't a read-back.
4. If you can't do the step or open a file, log that and leave the row pending.
5. If you can't write to the hub, or were asked not to, change nothing there. Give
   the read-back, or what's stopping you, in this chat for the owner to pass on.
6. Wait. Don't start until Current executor names you and Status is Now. Then
   continue with `dispatch-claim`.

## Coordinator side

1. Compare the packet's gates with the row's. If the packet is missing one,
   correct the packet, log it, leave the row pending and give a new read-back
   request as step 2 says.
2. Compare the read-back with the packet: same goal, same next action, same gates
   for that action. On a mismatch, log it, say what differs and leave the row
   pending. In the same reply, give the owner a new read-back request. Its
   Constraints line says that it replaces the earlier one and what was wrong.
3. Look for another row in Now, since a pending handoff frees the slot. If there
   is one, stop and offer the choices under One Now in the contract.
4. On a match, make the transfer in one pass: Current executor to the receiver,
   clear Proposed executor, add the receiver and date to Executor history (and the
   first executor, if it's missing), put the reason in Routing note and the note
   it replaces in the Progress log, set Capability tier to fit the receiver (leave
   it alone when the owner takes the row), set Progress / blocker to "handed over
   from `<name>`, `<date>`" and Status Now, and put the date in the Handoff log's
   pending row.
5. Read the row back to verify the transfer before you say the handoff is done.

When the owner is the receiver, their own word is the receipt. Skip the read-back.
If the receiver can't do the step, ask the owner for another receiver or to
withdraw.

If the owner withdraws the handoff, put the row back in the status it had, check
the one Now rule first, clear Proposed executor, set Progress / blocker to
"handoff withdrawn, `<date>`", mark the pending Handoff log row "withdrawn" and log
it.

## Receiver that can't write to the hub

This covers a receiver with no access, one that can only read, and one that was
asked not to edit. The coordinator side does the hub writes for them. If the
releasing session is the one with hub access, it can take that side too. The
release side comes first.

1. Give the owner the read-back request from the
   [Dispatch card reference](references/dispatch-card.md) to paste.
2. Log the pasted answer and do the coordinator side.
3. Then give the owner the full Dispatch card, with "Handed over from" and "Done
   so far" filled in from the packet, and log the claim that goes with it. The
   card is the receiver's signal to start. Until the owner pastes it, nothing
   tells the receiver that it holds the row.
4. When the owner brings the Report block back, record it the way that reference
   says.

Each time, open with the plain words that the reference asks for: what this is
for, where to paste it and what to bring back.

## Output

One handoff record: from, to, reason, packet link, read-back matched, mismatched
or awaited, and the new status. A message that was sent isn't a handoff that was
received, so report it as pending.

## Limits

- Never two active executors.
- Never widens the scope or drops a gate. When two gate lists differ, the stricter
  one holds, and you report the difference.
- Only the coordinator side or the owner changes Current executor.

## Validation

Development cases are in [evals/evals.json](evals/evals.json). Version 0.1.3 is
draftable. No benchmark or unseen holdout has been run.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
