# C4 patterns

C4 shows one system at up to four zoom levels. Each level is its own diagram for its own reader.

| Level | Shows | Audience | First line |
|---|---|---|---|
| Context | The system as one box, its users, the systems around it | Executive | `C4Context` |
| Container | What runs separately inside it: apps, services, databases | Analyst | `C4Container` |
| Component | The parts inside one container | Technical | `C4Component` |
| Code | Classes in one component | Technical | Use a class diagram from `okhp3-mermaid-data` |

`C4Dynamic` (numbered steps) and `C4Deployment` (where containers run) add to these. Most systems need only Context and Container.

"Container" here means something that has to run for the system to work. It does not mean Docker.

## C4 syntax or a flowchart

| Use C4 syntax | Use a flowchart with subgraphs |
|---|---|
| Readers know C4 | Readers do not |
| Type and technology on every box matter | Layout matters: C4 places boxes in rows, in source order |
| Fewer than about 12 boxes | Many arrows. C4 draws them straight across boxes and labels |

C4 text is hard to theme before Mermaid 13. Versions 10 to 12 write it in fixed white and gray.

## Context

```mermaid
C4Context
  title Context: order portal
  Person(buyer, "Buyer", "Places and tracks orders")
  System(portal, "Order portal", "Takes orders and shows their status")
  System_Ext(pay, "Payment provider", "Charges cards")
  System_Ext(erp, "ERP", "Owns stock and invoices")
  Rel(buyer, portal, "Orders with", "HTTPS")
  Rel(portal, pay, "Charges through", "HTTPS")
  Rel(portal, erp, "Sends orders to", "Queue")
  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

## Container

```mermaid
C4Container
  title Containers: order portal
  Person(buyer, "Buyer", "Places and tracks orders")
  System_Boundary(portal, "Order portal") {
    Container(web, "Web app", "React", "Order forms and status")
    Container(api, "Order API", "Node.js", "Checks and stores orders")
    ContainerDb(db, "Order database", "PostgreSQL", "Orders and their history")
  }
  System_Ext(erp, "ERP", "Owns stock and invoices")
  Rel(buyer, web, "Orders with", "HTTPS")
  Rel(web, api, "Calls", "JSON over HTTPS")
  Rel(api, db, "Reads and writes", "SQL")
  Rel(api, erp, "Sends orders to", "Queue")
```

`UpdateRelStyle(from, to, $offsetX="40", $offsetY="-20")` moves an arrow label that lands on a box.

## Do the levels agree

1. The system on the Context diagram is the boundary on the Container diagram, with the same name.
2. Every person and outside system on the Context diagram appears on the Container diagram, or you can say why not.
3. Every arrow into the system on one level reaches a named box on the next.
4. Every arrow has a verb. From Container down it also has a protocol, if the source states one. If it does not, leave the protocol out and list the arrow as an open question. Do not fill in the usual one.
5. Boxes that do not exist yet say `(planned)`.
