# Block and packet diagrams

## Block

A grid that you control. Use it for an overview whose arrangement carries the meaning, such as layers. Needs Mermaid 10.8. Write `block-beta`, which every version since then draws.

```mermaid
block-beta
  columns 3
  web["Web app"] mobile["Mobile app"] partner["Partner API"]
  gateway["API gateway"]:3
  orders["Orders"] billing["Billing"] stock["Stock"]
  db[("Database")]:3
```

- `columns 3` sets the grid, and blocks fill it from left to right.
- `gateway["API gateway"]:3` spans three columns.
- `space` leaves a cell empty.
- Arrows (`orders --> db`) are allowed, but nothing moves to make room for them. With more than a few arrows, use a flowchart.

## Packet

Fields of a protocol header or a fixed-width record, bit by bit. Needs Mermaid 11.0. Write `packet-beta`.

```mermaid
packet-beta
  0-15: "Source port"
  16-31: "Destination port"
  32-47: "Length"
  48-63: "Checksum"
```

- Ranges are in bits, start at 0, include both ends and leave no gaps.
- From 11.7, `+16: "Length"` counts from the previous field.
- A row holds 32 bits. `packet.bitsPerRow` in the front matter changes that.
- Take field sizes from the specification and name it below the diagram.
