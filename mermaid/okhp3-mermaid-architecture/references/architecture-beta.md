# Architecture diagrams

For cloud and infrastructure: groups, services with icons, and lines from a chosen side. Needs Mermaid 11.1. Write `architecture-beta`, which every version since then draws. Mermaid 13 also accepts `architecture`.

## Parts

| Part | Write |
|---|---|
| Group | `group vpc(cloud)[Private network]` |
| Group in a group | `group data(database)[Data] in vpc` |
| Service | `service api(server)[Order API] in vpc` |
| Line | `api:R -- L:db` |
| Arrow | `api:R --> L:db` |
| Line from the edge of a group | `api{group}:B --> T:db{group}` |
| Four-way split | `junction j1 in vpc` |

The letter is the side of the service where the line starts or ends: `T`, `B`, `L` or `R`. It also decides placement. `api:R --> L:db` puts `db` to the right of `api`.

## Icons

Without setup, Mermaid has five: `cloud`, `database`, `disk`, `internet`, `server`. Others need an icon pack that the host page registers. GitHub and most hosts register none, and draw a question mark in its place. Use the five, and put the product name in the label.

## Example

```mermaid
architecture-beta
  group edge(internet)[Public]
  group vpc(cloud)[Private network]
  service gw(internet)[Gateway] in edge
  service api(server)[Order API] in vpc
  service db(database)[Orders] in vpc
  service files(disk)[Invoices] in vpc
  gw:R --> L:api
  api:R --> L:db
  api:B --> T:files
```

## Traps

- **Services on top of each other.** Services with the same connections can land on the same spot. From 11.16, add `align column db1 db2 db3` when they share a left or right side, or `align row a b c` when they share a top or bottom. In older versions, use different sides.
- **Contradictions.** Two lines that ask for different positions give a tangled layout. Draw the main path first, then add lines one by one.
- **No text on lines.** When the protocol matters, use a C4 container diagram.
- **Distances.** `architecture.idealEdgeLengthMultiplier` in the front matter changes the space between services.

More than about 12 services is hard to read. Split by group and give each its own diagram.
