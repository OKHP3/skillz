# Solution patterns

| Question | Diagram |
|---|---|
| What talks to what? | Flowchart, or architecture for infrastructure |
| In which order do they talk? | Sequence diagram |
| Where does the data go? | Flowchart with data stores |
| Who may talk to whom? | Flowchart with one subgraph per trust zone |

## A call between services

Use a sequence diagram when order, answers or failures matter. Show the failure, because that is what the reader is looking for.

```mermaid
sequenceDiagram
  participant W as Web app
  participant A as Order API
  participant P as Payment provider
  W->>A: POST /orders
  A->>P: Charge the card
  alt accepted
    P-->>A: 200
    A-->>W: 201 created
  else refused or no answer in 5 s
    P-->>A: 402 or timeout
    A-->>W: 409, order kept as draft
  end
```

`->>` is a call, `-->>` an answer, and `-)` a message that nobody waits for.

## Events and queues

Draw the queue as its own node. Dotted arrows mean that the sender does not wait. Name the event in the past tense.

```mermaid
flowchart LR
  api["Order API"] -.->|"OrderPlaced"| q[["orders queue"]]
  q -.-> bill["Billing"]
  q -.-> ship["Shipping"]
  bill -->|"writes"| db[("Invoices")]
```

Say what happens to a message that fails. If the source does not say, list it as an open question.

## Data flow

Data stores are cylinders, and the arrow points where the data goes, not who starts the call. Label it with the data ("invoices, nightly") and not with the action.

```mermaid
flowchart LR
  erp[("ERP")] -->|"stock levels, hourly"| lake[("Data lake")]
  crm[("CRM")] -->|"customers, nightly"| lake
  lake -->|"daily sales"| bi["Report"]
```

Do not mix data flow and control flow in one diagram. If both are needed, draw two.

## Too dense

Split when there are more than about 20 nodes, when arrows cross a group that they do not belong to, or when one node has more than seven connections. Split by domain, and keep one overview in which each domain is a single box. A hub that touches everything, such as logging or sign-in, belongs in a sentence below the diagram.
