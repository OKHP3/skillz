# Output format contract

The scripts produce these shapes. Do not assemble them by hand.

## Themed code (formats A, B and E)

Directive form:

```
---
title: Present only when the author wrote front matter
---
%%{init: {"theme": "base", ...author settings, "themeVariables": {...}}}%%
<diagram>
```

Front matter form:

```yaml
---
title: ...
config:
  theme: base
  themeVariables:
    primaryColor: "#..."
---
<diagram>
```

Rules:

- One theme source per diagram. Old theme settings are removed from both forms.
- `theme` is `base`, or `neo` for the Neo look on Mermaid 13.
- Hand-Drawn on Mermaid 13 is `handDrawn: true`. Legacy output uses `look`.
- Author settings stay. Values Mermaid reads only from the host page, such as `securityLevel`, are dropped.
- Colors are hex. `fontSize` ends in `px`.
- Variables differ by family and by renderer, so the same theme gives different blocks.

## Format C: prompt scaffold

`generatePromptScaffold` with format `C` returns the app's scaffold document. `A` is the directive alone, `B` adds renderer notes.

## Format D: Markdown page

A heading with the theme name, the themed code in a `mermaid` fence, the renderer caveats that apply.

## Format F: compatibility answer

Renderer, diagram family, support for init directives, theme variables, classDef, CSS, fonts and looks, then caveats and a recommendation. Take the values from `detect-diagram.mjs --list`.
