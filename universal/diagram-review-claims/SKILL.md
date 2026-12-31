---
name: diagram-review-claims
description: Check whether a process diagram, flowchart or workflow tells the truth before people rely on it. Follows every "no" to its end, names who makes each decision, and finds the exception the picture leaves out. Use for "review my diagram", "is this flowchart right", "what's missing from this process map", or "check this Mermaid". Reads Mermaid, BPMN, images or a described flow. Reports findings and questions, and doesn't redraw unless asked.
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
  in_scope: "Read-only review of one diagram that shows steps and decisions, against its source or its owner's answers."
  out_of_scope: "Styling, syntax repair, redesigning the process, inventing a missing route or owner, or approving the diagram on the owner's behalf."
---

# Diagram claim review

**OverKill Hill P³** · [overkillhill.com](https://overkillhill.com) · [github.com/OKHP3](https://github.com/OKHP3)

A diagram is a claim about how something works. Every arrow says that one thing leads to another. Every missing exception promises that nothing goes wrong there. A clean render proves only that the syntax is valid.

## Before you start

Read the diagram's own source when there is one, not only the picture. Then find out two things:

- **What it's for:** who will use it, and what they must decide or do with it.
- **What it's checked against:** a written procedure, notes, or the person who does the work.

If you have neither a source nor a person to check against, say so. You can still test whether the diagram holds together, but not whether it's true.

## The three tests

### 1. Follow every "no"

List every decision. For each one, write down every way out and where it ends.

- A decision with one way out isn't a decision. The other answer goes nowhere.
- An unlabeled way out is a guess. Don't fill in "yes" or "no" yourself.
- A "no" that returns to an earlier step needs a way to stop. Ask what happens the third time.
- A way out that stops on an ordinary step, not an end, was probably left unfinished.
- One diamond that asks two questions hides at least one answer.

### 2. Name who decides

For each decision, name the role that makes it and what that role goes by. Take both from the diagram or its source.

- A lane or a label next to the diamond counts. The role on the step before it doesn't.
- "The system" decides only by a rule that somebody wrote. Name the rule or ask for it.
- If nobody is named, write "owner needed". Never pick whoever sounds likely.
- Ask who decides when that person is away.

### 3. Find the exception

Look for the case that people explain in a meeting and that never reaches the picture. Walk these through the diagram one at a time, and record the step where each one gets stuck:

- Something required is missing or wrong.
- The person who decides isn't available.
- The request is over somebody's limit.
- The work was already done, or arrives twice.
- Somebody changes their mind halfway.

Leave out a case that can't happen here, and say why. Then ask the person who does the work: "What do you always have to explain about this?"

## Report

Lead with the finding that would send somebody the wrong way. Point to the exact step or arrow by its label.

```text
Verdict: <holds together | has open claims | sends people the wrong way>
Checked against: <source, person, or nothing but the diagram itself>

| Where | What the diagram says | What's missing or wrong | Who can answer |

Decisions
| Decision | Ways out, and where each ends | Who decides, by what rule |

Questions for the owner, most important first
1. <one question, about one route>
```

Keep these apart: what the diagram shows, what its source says, and what you suspect. Mark a suspicion as one.

If the diagram passes all three tests, say so plainly and list what you couldn't check. Don't invent a finding to fill the table.

## If they ask you to fix it

Change only what the source or the owner has settled. Where a route is still unknown, draw it to a step labeled "Owner to decide", so the gap stays visible. After a redraw, run the first test again on the new version: a revision can tidy the layout and drop a route that the old one had.

## Example

```mermaid
flowchart LR
  A[Request arrives] --> B{Evidence complete?}
  B -->|Yes| C{Approve?}
  C -->|Yes| D([Order placed])
```

- **Evidence complete?** has no "no". A request without evidence stops here.
- **Approve?** has no "no" either, and nobody is named. Owner needed.
- **Approver away:** the diagram has no route. Ask the process owner. A deputy sounds sensible, but it's a new rule until the owner says so.

## Never

- Call a diagram correct because it renders or looks tidy.
- Add a route, a deadline or an approver that no source gives.
- Settle a disagreement about the process by majority. The source or the owner does.
- Send, publish or approve anything.

## Where this comes from

The three tests are drawn from [The First Diagram Is Usually a Liar](https://overkillhill.com/writings/first-diagram-is-a-liar/), where a revision that looked better had lost the "no" route its first version had. To capture a whole process rather than check one picture of it, use the process-capture skills in this library.

## About

Built by [Jamie Hill](https://overkillhill.com) · [OverKill Hill P³](https://overkillhill.com)
Published at [github.com/OKHP3](https://github.com/OKHP3)
Part of the [OKHP3/skillz](https://github.com/OKHP3/skillz) Agent Skill library.
MIT License -- free to use, fork, and adapt. A nod to the source is appreciated.
