# Output formats

| The user wants | Deliver |
|---|---|
| Nothing special | A `.mmd` file, named as in `okhp3-mermaid-core/references/naming-conventions.md` |
| "Embed it", "add it to the docs", or the target is a `.md` file | A fenced `mermaid` block at the place where the text refers to it |
| A diagram that is edited later and also read on GitHub | Both. The `.mmd` file is the source, and the block says so in a comment: `%% Source: diagrams/orders.mmd` |
| A slide, Word file or PDF | PNG. See the note on SVG below. |
| A website or a design tool that supports CSS variables | SVG |
| A terminal, a commit message or a code comment | Text (`.txt`) |

A picture is always an extra. Deliver the source with it, or nobody can change the diagram.

## SVG from Mermaid 13

Mermaid 13 writes colors as CSS variables. Browsers draw them. Word, Inkscape, `rsvg-convert` and most PDF converters show solid black shapes instead. For those, use PNG, or the SVG download in [Mermaid Theme Builder](https://okhp3.github.io/mermaid-theme-builder/), which writes plain colors.

## In Markdown

- Three backticks and `mermaid`, nothing else on that line.
- One sentence above or below that says what the diagram shows. Screen readers and hosts without Mermaid have only that.
- Azure DevOps wikis use `::: mermaid` and `:::` in place of the backticks.
- Check the diagram type against the version that the host runs. `okhp3-mermaid-core/references/type-selection-matrix.md` lists the oldest version for each type.

Publishing a link through Mermaid Chart is a separate step. It does not replace the file.
