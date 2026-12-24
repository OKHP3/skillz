# Class diagrams

## Relationships

| Write | Means | Test |
|---|---|---|
| `Animal <\|-- Dog` | Inheritance | A dog is an animal |
| `Shape <\|.. Circle` | Implements an interface | Circle does what Shape promises |
| `Order *-- OrderLine` | Composition | Delete the order and its lines are gone |
| `Team o-- Person` | Aggregation | Delete the team and the people remain |
| `Order --> Customer` | Association | An order holds a reference to a customer |
| `Report ..> Clock` | Dependency | A report uses a clock and does not keep it |

The arrowhead points at the parent, and the diamond sits at the whole. When you cannot tell composition from aggregation, use an association. It claims less.

Numbers go in quotes at each end: `Order "1" *-- "1..*" OrderLine`.

## Members

```mermaid
classDiagram
  class Order {
    +int id
    -OrderStatus status
    +place() void
    +total() Money
  }
  class OrderLine {
    +int quantity
    +subtotal() Money
  }
  class PaymentMethod {
    <<interface>>
    +charge(Money amount) bool
  }
  class CardPayment
  Order "1" *-- "1..*" OrderLine : contains
  Order --> PaymentMethod : paid with
  PaymentMethod <|.. CardPayment
```

- `+` public, `-` private, `#` protected, `~` package.
- `*` after a method marks it abstract, `$` marks it static.
- Generics use tildes: `List~Order~`.
- `<<interface>>`, `<<enumeration>>` and `<<abstract>>` go inside the class.

## Namespaces

`namespace Billing { class Invoice }` draws a box around classes. Use it when the diagram covers more than one package. Before Mermaid 11.15, a namespace cannot hold another one. Relationships go outside the braces.

## By audience

| Audience | Show |
|---|---|
| Analyst | Class names and labeled relationships, no members |
| Technical | The members that matter for the question. Leave out getters, setters and constructors. |

Above about 12 classes, split by package. A class diagram of a whole code base is a list, not a picture.
