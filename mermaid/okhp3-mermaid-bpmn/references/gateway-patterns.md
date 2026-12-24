# Gateway patterns

A gateway does no work and makes no decision. The task before it finds the answer, and the gateway sends the work along. If the diagram has a decision and no task that could make it, ask who decides.

## Which gateway

| What the source says | Gateway | Write | Join with |
|---|---|---|---|
| One of these happens, depending on a fact | Exclusive (XOR) | `g1{"Approved?"}` | Nothing, or another exclusive gateway |
| All of these happen, in any order | Parallel (AND) | `g2{"+"}` | A parallel gateway |
| One or more of these happen | Inclusive (OR) | `g3{"O"}` | An inclusive gateway |
| Whatever happens first decides | Event-based | `g4{"Wait"}`, then only events or receive tasks | Nothing, or an exclusive gateway |

Phrases that settle it: "either, or" and "if" mean exclusive. "At the same time" and "meanwhile" mean parallel. "Any that apply" means inclusive. "Unless we hear back within" means event-based. "And/or" settles nothing, so ask.

Source: BPMN 2.0.2, clauses 10.6.2 (exclusive), 10.6.3 (inclusive), 10.6.4 (parallel) and 10.6.6 (event-based).

## Labels

- Put the question on the gateway and the answers on the arrows.
- The answers must cover every case. Mark the rest as `otherwise`.
- Two answers must not both be true on an exclusive gateway. `over 1,000` and `over 5,000` overlap.
- A parallel gateway has no labels on its arrows, because there is nothing to choose.
- Executive audience: three words at most. Analyst: the real condition, with its number.

## Exclusive

```mermaid
flowchart LR
  t1("Check the amount") --> g1{"Amount?"}
  g1 -->|"up to 10,000"| t2("Manager approves")
  g1 -->|"otherwise"| t3("Finance approves")
  t2 --> t4("Service: create order")
  t3 --> t4
```

## Parallel

```mermaid
flowchart LR
  t1("Accept the offer") --> g1{"+"}
  g1 --> t2("Set up accounts")
  g1 --> t3("Order a laptop")
  t2 --> g2{"+"}
  t3 --> g2
  g2 --> t4("Welcome the new colleague")
```

## Inclusive

```mermaid
flowchart LR
  t1("Assess the claim") --> g1{"O"}
  g1 -->|"injury"| t2("Get a medical report")
  g1 -->|"damage"| t3("Get a repair estimate")
  t2 --> g2{"O"}
  t3 --> g2
  g2 --> t4("Decide the claim")
```

## Event-based

```mermaid
flowchart LR
  t1("Send: quote") --> g1{"Wait"}
  g1 --> i1((("Message: accepted")))
  g1 --> i2((("Timer: 14 days")))
  i1 --> t2("Plan the work")
  i2 --> t3("Call the customer")
```

## Mistakes to look for

| Pattern | What really happens | Fix |
|---|---|---|
| Parallel split, exclusive join | Everything after the join runs once per branch | Join with a parallel gateway |
| Exclusive split, parallel join | The process waits forever for a branch that was not taken | Join without a gateway |
| Two arrows out of a task | BPMN reads this as parallel, and most readers do not | Draw the gateway |
| One gateway that joins and splits | Nobody can tell which rule applies | Use two gateways |
| No `otherwise` | A case that fits no answer is stuck | Add it, or show that the answers cover everything |

## Fewer crossings

Write the branches in the order in which they should appear. Keep the normal path straight and put exceptions to one side. When a gateway has more than four answers, a decision table says it better than the diagram.
