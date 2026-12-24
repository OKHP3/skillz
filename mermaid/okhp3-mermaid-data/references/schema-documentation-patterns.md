# Documenting a schema

## First question: does it exist?

| | Existing schema | New design |
|---|---|---|
| Source | DDL, migrations or the database catalog. Ask for it. | Requirements, interviews |
| Names and types | Exactly as in the source | Business words |
| Something is missing | Say so and leave it out | Propose it and mark it as a proposal |
| Below the diagram | "From `schema.sql`, commit `abc1234`, 2026-01-15" | "Proposal, not built" |

Never complete an existing schema from experience. A made-up `created_at` column looks as real as the others.

A foreign key that exists only in the application code is worth showing. Label it: `ORDER }o..|| REGION : "not enforced"`.

## Keeping it true

A schema changes and its diagram does not. Record in `DIAGRAMS.md`:

- **Source of truth**: the file or database that the diagram was made from.
- **How it was made**: generated, or drawn by hand.
- **When to check it**: with every migration if it is generated, at a set date if not.

Generate it if you can. For a large schema, generate the full diagram and draw a small one by hand for each subject that people ask about.

## Large schemas

Above about 15 entities, split by subject (orders, billing, stock):

1. One diagram per subject, with all its attributes.
2. An entity from another subject appears as a name without attributes.
3. One map that shows how the subjects depend on each other.

```mermaid
flowchart LR
  orders["Orders (6 tables)"] -->|"customer_id"| customers["Customers (4 tables)"]
  billing["Billing (5 tables)"] -->|"order_id"| orders
  stock["Stock (7 tables)"] -->|"product_id"| catalog["Catalog (3 tables)"]
  orders -->|"product_id"| catalog
```

Leave out audit columns, log tables and migration tables, and say in one line that you did.
