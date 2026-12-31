# Renderer profiles

There are 8 profiles. Print the current matrix, which comes from the app, instead of copying it here:

```bash
node scripts/detect-diagram.mjs --list
```

Notes for each renderer are in `assets/renderer-profiles.json`.

| Level | What to do |
|---|---|
| `full` | Use it |
| `partial` | Use it and state the caveat. Ask the user to check in the target |
| `none` | Leave it out and say why |
| `unknown` | Nobody has tested it there. Say so, and ask the user to check in the target |

`mermaid-live` gets Mermaid 13 output. Every other profile gets output that Mermaid 10 to 13 can all read: the same theme, plus the few names that only older versions know. Text outside the shapes uses one color that reads on a light and a dark page, because the reader of a host such as GitHub chooses the page.
