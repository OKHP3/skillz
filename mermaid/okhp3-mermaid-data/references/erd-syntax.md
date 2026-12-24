# ER diagrams

## Relationships

Read each end on its own. The mark next to an entity says how many of that entity there are.

| Left | Right | Meaning |
|---|---|---|
| `\|\|` | `\|\|` | Exactly one |
| `\|o` | `o\|` | Zero or one |
| `}\|` | `\|{` | One or more |
| `}o` | `o{` | Zero or more |

`CUSTOMER ||--o{ ORDER : places` means that a customer places zero or more orders, and an order belongs to exactly one customer.

- `--` draws a solid line: the child cannot be identified without its parent. `..` draws a dashed line: it can.
- Use the symbols. The words (`one or more`) work too, but few readers know them.
- Read the relationship aloud in both directions. If one direction sounds wrong, it is.

| Source says | Write |
|---|---|
| Foreign key, NOT NULL | `\|\|` at the parent |
| Foreign key, nullable | `\|o` at the parent |
| Foreign key with a unique constraint | `o\|` at the child |
| Join table | Draw the table with two relationships. In an analyst diagram, `}o--o{` without the table |

A schema rarely proves "one or more", because databases seldom enforce it. Use `o{` unless a business rule says otherwise, and name the rule.

## Attributes

`type name key "comment"`, one per line. Keys are `PK`, `FK` and `UK`, or several with commas: `PK, FK`.

```mermaid
erDiagram
  CUSTOMER ||--o{ ORDER : places
  ORDER ||--|{ ORDER_LINE : contains
  PRODUCT ||--o{ ORDER_LINE : "is sold in"
  CUSTOMER {
    int customer_id PK
    string email UK
  }
  ORDER {
    int order_id PK
    int customer_id FK
    date ordered_on "local time"
  }
  ORDER_LINE {
    int order_id PK, FK
    int line_no PK
    int product_id FK
    int quantity
  }
  PRODUCT {
    int product_id PK
    string name
  }
```

- Types are plain words. Write `decimal(10,2)` and similar as they are in the schema, and test the result, because older versions refuse some characters.
- An entity name with spaces needs quotes, or an alias: `ol["Order line"]`.
- Names are singular.

## By audience

| Audience | Show |
|---|---|
| Executive | Rarely an ER diagram. Offer a C4 context diagram or a simple flowchart. |
| Analyst | Entities and relationships in business words, no attributes |
| Technical | Attributes with types and keys, names exactly as in the database |
