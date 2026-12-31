# Swimlane layouts

A lane says who is responsible. It says nothing about time or place. Use one lane per role, team or system, never per person's name. BPMN: clause 10.8.

## Two ways to write lanes

| | `swimlane-beta` | `flowchart` with `subgraph` |
|---|---|---|
| Needs Mermaid | 11.16 or later | 10 or older |
| Draws | Real lanes across the whole diagram | One box per lane, placed by the layout |
| Use when | You know the host is recent enough | You do not know the version |

The body is the same, so changing the first word changes one into the other. Mermaid 13 also accepts `swimlane`. Write `swimlane-beta`, because every version since 11.16 draws it.

```mermaid
swimlane-beta LR
  subgraph requester [Requester]
    s1(("Need identified")) --> t1("Fill in the request")
    t4("Correct the request")
  end
  subgraph manager [Manager]
    t2("Review the request") --> g1{"Approved?"}
  end
  subgraph buying [Purchasing]
    t3("Service: create order") --> e1(("Order sent")):::endEvent
  end
  t1 --> t2
  g1 -->|"yes"| t3
  g1 -->|"no"| t4
  t4 --> t2
  classDef endEvent stroke-width:4px
```

## Direction

Set the direction once, on the first line. `LR` suits long processes with few lanes. `TB` suits many lanes with short steps.

Do not rely on `direction` inside a lane. Mermaid ignores it as soon as one node in that lane links to a node outside, and in a process almost every lane has such a link.

## Order of lanes

Mermaid draws lanes in the order of the source. Put lanes that hand work to each other next to each other. Put the lane that starts the process first and systems last.

## Pools

A pool is one organization. If two organizations take part:

- Draw the other one as a single box, unless its steps are known and matter.
- Use dotted message arrows between them, never solid ones.
- If both sides need their steps, make two diagrams, or use `process-map`, which has pools.

## When to split

Split the diagram when it has more than six lanes, more than about 20 steps, or more arrows between lanes than within them. Split at a handoff, turn the second part into a sub-process, and link both in `DIAGRAMS.md`.

## Before you deliver

- Every step is in exactly one lane. A step that two roles do together belongs to the one who answers for it.
- A lane without steps is removed.
- Every arrow between lanes is a real handoff. Ask what is handed over.
