# OKHP3 Mermaid design system

Color comes from a theme, not from the diagram. A theme gives all diagrams of a document the same look, and one change updates them all.

## Apply a theme

`okhp3-mermaid-theme-builder` holds the palettes and the scripts:

```
node <path>/okhp3-mermaid-theme-builder/scripts/detect-diagram.mjs --list
node <path>/okhp3-mermaid-theme-builder/scripts/apply-theme.mjs --help
```

The first lists the palettes. The second writes the theme into a diagram and keeps its title and settings. If the user or the repository has a theme, use that one. Otherwise ask, or leave the colors of the host. Without the skill, the app at https://okhp3.github.io/mermaid-theme-builder/ does the same.

Do not copy color values into this file or into a diagram by hand. That is how diagrams drift apart.

## Classes

Use a class when a color or line means something. Three or four classes per diagram are enough.

- A class that sets a color sets `fill`, `stroke` **and** `color`. Without `color`, the text takes the color of the theme and can vanish in dark mode.
- A class that only marks something sets no color: `classDef endEvent stroke-width:4px`. It works with every theme.
- Never let color alone carry the meaning. The label says it too.
- Text needs a contrast of 4.5:1 with its fill. The theme builder measures it.

A set that is readable on light and dark pages, for hosts without a theme:

```
classDef work fill:#5b21b6,stroke:#ddd6fe,stroke-width:2px,color:#ffffff
classDef system fill:#064e3b,stroke:#6ee7b7,stroke-width:2px,color:#d1fae5
classDef decision fill:#1e3a5f,stroke:#93c5fd,stroke-width:2px,color:#e0f2fe
classDef neutral fill:#374151,stroke:#9ca3af,stroke-width:2px,color:#f9fafb
```

## Subgraphs

A theme colors subgraphs. Without one, `style <id> fill:none` lets the page show through, so the title of the subgraph takes the text color of the host.
