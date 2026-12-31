# BPMN elements in a Mermaid flowchart

GitHub, GitLab, Notion and most other hosts draw Mermaid but load no plugins. This table keeps the meaning of BPMN there. It is a reading aid, not BPMN: no BPMN tool can import the result. When the page can load a plugin, use `process-map` from [BPMN for Mermaid](https://github.com/OKHP3/mermaid-diagram-bpmn), 0.4.0 or later, and get the real symbols.

Shapes written with brackets draw in Mermaid 10 and later. The `@{ shape: ... }` form needs 11.3.

## Events

| BPMN | Write | Notes |
|---|---|---|
| Start | `s1(("Order received"))` | Thin ring. Name what happened, not what to do. |
| Intermediate | `i1((("Message: payment arrived")))` | BPMN uses a double ring here, so this does too. |
| End | `e1(("Order shipped")):::endEvent` | BPMN uses a thick ring. The class below draws it. |
| Boundary event | `t1 --- b1((("Timer: 2 days")))` | A line without an arrow means "attached to". Leave from `b1` with a normal arrow. |

The symbol inside the ring is lost in a flowchart, so put the trigger first in the label: `Message:`, `Timer:`, `Error:`, `Signal:`, `Terminate:`. Leave it out when nothing special triggers the event.

A boundary event interrupts its task unless you say so. Add `(task continues)` to the label when it does not.

## Tasks

`t1("Check the order")`, always. In BPMN every task has the same rounded shape and a small symbol says who does it, so different shapes per task type would tell a BPMN reader something false. When it matters who does the work, put the type first: `Service: create purchase order`, `Script:`, `Send:`, `Receive:`, `Manual:`. A lane often says it already.

Name a task with a verb and an object. One task is one person or system, at one place, in one go.

## Data and notes

| BPMN | Write | Needs |
|---|---|---|
| Data object | `d1@{ shape: doc, label: "Purchase order" }` | 11.3. Before that: `d1[/"Purchase order"/]` |
| Data store | `ds1[("Supplier list")]` | 10 |
| Data association | `t1 -.-> d1` | 10. Dotted, in the direction the data moves |
| Text annotation | `n1@{ shape: brace, label: "Legal limit: 30 days" } -.- t1` | 11.3. Before that: a plain box |

## Flows

| BPMN | Write |
|---|---|
| Sequence flow | `t1 --> t2` |
| Conditional flow | `g1 -->\|"over 10,000"\| t2` |
| Default flow | `g1 -->\|"otherwise"\| t3` |
| Message flow | `t1 -.->\|"purchase order"\| t9`, only between organizations |

A sequence flow stays inside one organization (one pool). Work that passes to another organization is a message.

## Example

```mermaid
flowchart LR
  s1(("Request received")) --> t1("Check the request")
  t1 --> g1{"Complete?"}
  g1 -->|"yes"| t2("Service: create ticket")
  g1 -->|"no"| t3("Send: question to customer")
  t3 --> t4("Receive: answer")
  t4 --> t1
  t4 --- b1((("Timer: 5 days")))
  b1 --> e2(("Request closed")):::endEvent
  t2 --> e1(("Ticket created")):::endEvent
  classDef endEvent stroke-width:4px
```

## Traps

- `end` alone as an ID or label breaks the diagram. Write `endEvent` or quote a longer label.
- A node ID that starts with `x` or `o` right before or after a link can be read as a cross or circle arrowhead: `x-->y` fails. Use IDs such as `t1`, `g1`, `e1`.
- `endEvent` sets only a line width, so it keeps the colors of the theme. A class that sets a color must set `fill`, `stroke` and `color`.
