# Worked Example 002: Two Faults That Parse

**Date:** 2026-12-31
**Skill version:** 0.5.0
**Checked in:** Mermaid 13.0.0 and 11.16.0, by rendering both versions of the diagram

## Task

The user says: "Publish should be in the Ship phase, and the retry arrow should be dashed." The diagram parses without an error.

## Source as received

```mermaid
flowchart TD
    subgraph MAKE["Make"]
        A["Draft the post"] --> B{"Good enough?"}
        B -->|"No"| A
        B -->|"Yes"| P
    end
    subgraph SHIP["Ship"]
        C["Add the code comment"] --> P["Publish"]
    end
    linkStyle 0 stroke-dasharray:5 5
```

## What the picture shows

| Check | Result |
|---|---|
| Every step sits in its own phase | No. Publish is drawn in Make. |
| Every step except an intended ending has a way out | Yes |
| The dashed arrows are the ones meant to be | No. The arrow from "Draft the post" to "Good enough?" is dashed. |

## Diagnosis

1. The "Yes" arrow is written inside `MAKE` and points to `P`. That is the first mention of `P`, so Mermaid draws it in `MAKE`.
2. The arrows as written are: 0 `A --> B`, 1 "No", 2 "Yes", 3 `C --> P`. `linkStyle 0` styles the first arrow, not the retry.

## Repaired source

```mermaid
flowchart TD
    subgraph MAKE["Make"]
        A["Draft the post"] --> B{"Good enough?"}
        B -->|"No"| A
    end
    subgraph SHIP["Ship"]
        C["Add the code comment"] --> P["Publish"]
    end
    B -->|"Yes"| P
    linkStyle 1 stroke-dasharray:5 5
```

## Repair report

- **Changed:** the "Yes" arrow moved to after the last `end`. `linkStyle 0` became `linkStyle 1`.
- **Counted again after the move:** 0 `A --> B`, 1 "No", 2 `C --> P`, 3 "Yes". The retry arrow kept its number. "Yes" went from 2 to 3, so a style on that arrow would have needed a new number.
- **Not changed:** steps, labels, arrow directions, phases, and the dash pattern.
- **Picture after the repair:** Publish is in Ship and the "No" arrow is dashed, in both Mermaid versions.
