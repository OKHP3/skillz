# Prompt scaffolds

Generate scaffolds from the engine so the directive inside them cannot drift:

```bash
node scripts/generate-prompt-scaffold.mjs <theme id or .theme.json> [renderer] [A|B|C]
```

| Format | Contents | Use when |
|---|---|---|
| `A` | The directive | The model already knows the rules |
| `B` | Directive and renderer notes | One destination matters |
| `C` | The app's full scaffold: rules, classDefs, restore and repair prompts | Setting up a project or a long thread |

Module callers can pass `family` (default `flowchart`) so the scaffold fits the diagram type.

Add task rules under the scaffold in plain words, such as audience, label length or which families to use. Do not edit the directive.
