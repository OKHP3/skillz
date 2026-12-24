# Theme variables

Which variables a diagram needs depends on its family and on the renderer. Do not keep a list by hand. Apply a theme to see the exact set:

```bash
node scripts/apply-theme.mjs ocean-depth diagram.mmd
```

- A palette supplies the base colors. The engine derives the family variables from them, and a palette value wins over a derived one.
- Mermaid ignores variables that no diagram reads, without a warning. `validate-theme.mjs` warns about names the Builder never writes.
- On a Mermaid 13 page, each variable is also a CSS variable, `--mermaid-<camelCaseName>`, such as `--mermaid-primaryColor`. A host page can set it and mounted diagrams recolor without a re-render. Kebab-case names do nothing.
- Official reference: https://mermaid.js.org/config/theming.html
