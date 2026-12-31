# Sub-process patterns

| Situation | Pattern | Write |
|---|---|---|
| The steps matter, but not here | Collapsed sub-process | `p1[["Check supplier (PROC-014)"]]` |
| The steps are few and belong here | Expanded sub-process | A nested `subgraph` |
| Several processes use the same steps | Call activity | `c1[["Calls: Run credit check (PROC-002)"]]` |
| Something can happen at any time during the process | Event sub-process | A `subgraph` with its own start event and no arrow into it |

The ID in brackets is the row in `DIAGRAMS.md`. A reader has to be able to find the other diagram without a link, because a link in a diagram does not work everywhere: not in an exported picture or on paper. Where the diagram is read on GitHub, add one as well, with `click p1 href "https://..."`. GitHub makes the box a link (checked in December 2026).

These patterns are for flowcharts, where a sub-process is either closed or open. In a `process-map` diagram, drawn by the BPMN for Mermaid plugin, one text can be both: fold it with `check@{ view: collapsed }`. Use `okhp3-visual-process-modeling` for that.

BPMN: sub-processes in clause 10.3.5, call activities in clause 10.3.6.

## Collapsed

```mermaid
flowchart LR
  s1(("Supplier proposed")) --> p1[["Check supplier (PROC-014)"]]
  p1 --> g1{"Accepted?"}
  g1 -->|"yes"| t1("Service: add supplier")
  g1 -->|"no"| t2("Send: refusal")
```

A collapsed sub-process has one way in and one way out. If the result matters, follow it with a gateway that asks about it.

## Expanded

```mermaid
flowchart LR
  s1(("Order received")) --> t0("Confirm the order")
  t0 --> t1
  subgraph pack ["Pack the order"]
    t1("Pick the items") --> t2("Check the count") --> t3("Close the box")
  end
  t3 --> e1(("Order shipped")):::endEvent
  classDef endEvent stroke-width:4px
```

Expand when there are five steps or fewer and the diagram stays within the limit for its audience. Otherwise collapse.

## Repetition

BPMN marks a loop with a symbol on the task. A flowchart has none, so say it in the label: `Check each item`, or `Retry until sent, 3 times at most`. Always write the limit. Draw the loop as an arrow back only when the steps in between matter.

## Making a second diagram

1. Give both diagrams a row in `DIAGRAMS.md` and name each in the other's "Related" column.
2. Use the same words: the label of the collapsed box is the title of the second diagram.
3. The second diagram starts with what the box receives and ends with what it returns.
4. When one of them changes, check the other.
