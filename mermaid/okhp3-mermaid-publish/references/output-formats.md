# Output formats

| The user wants | Deliver |
|---|---|
| Nothing special | A `.mmd` file, named as in `okhp3-mermaid-core/references/naming-conventions.md` |
| "Embed it", "add it to the docs", or the target is a `.md` file | A fenced `mermaid` block at the place where the text refers to it |
| A diagram that is edited later and also read on GitHub | Both. The `.mmd` file is the source, and the block says so in a comment: `%% Source: diagrams/orders.mmd` |
| A slide, Word file or PDF | PNG. See the notes below. |
| A website, or a drawing that stays sharp at any size | SVG |
| A web page that changes the colors of its diagrams | SVG with `--live-colors` |
| A terminal, a commit message or a code comment | Text (`.txt`) |

A picture is always an extra. Deliver the source with it, or nobody can change the diagram.

## SVG from Mermaid 13

Mermaid 13, and its `mermaid render` command, write colors as CSS variables. Browsers draw them. LibreOffice, `rsvg-convert` and resvg show solid black shapes instead, and other programs that are not browsers can do the same.

`render-pipeline.sh` writes plain colors, and so does the SVG download in [Mermaid Theme Builder](https://okhp3.github.io/mermaid-theme-builder/). LibreOffice, `rsvg-convert` and resvg draw those files correctly. Word and Inkscape were not tested, so PNG is the safe choice for a document.

To check an SVG from elsewhere, search it for `var(--`. If that is there, draw it again with the script.

## PNG

- Twice the size of the drawing, on white. The longest side stops at 12,000 pixels, and the script warns when that makes the text small.
- Three things differ from a browser: soft shadows are left out, emoji have one color, and linked pictures are missing. The script warns about the pictures.
- It uses the fonts of the computer that draws it. Without any font, the script stops and says so. A character that no font has becomes an empty box, so look at the picture.

## In Markdown

- Three backticks and `mermaid`, nothing else on that line.
- One sentence above or below that says what the diagram shows. Screen readers and hosts without Mermaid have only that.
- Azure DevOps wikis use `::: mermaid` and `:::` in place of the backticks.
- Check the diagram type against the version that the host runs. `okhp3-mermaid-core/references/type-selection-matrix.md` lists the oldest version for each type.

Publishing a link through Mermaid Chart is a separate step. It does not replace the file.
