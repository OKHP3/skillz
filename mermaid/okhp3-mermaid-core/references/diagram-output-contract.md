# Diagram Output Contract

These rules apply to every diagram produced by any skill in the `mermaid/` family. They are non-negotiable output constraints, not style preferences.

---

## Output Structure

**One Mermaid block per response when a diagram is requested.**
Never split a diagram across multiple fenced blocks. Never produce a partial diagram followed by "here's the rest." One request, one complete block. The exception is a repair that comes with other requested changes: that is two complete blocks, the repair alone and then the changed diagram.

**No stray prose inside the fenced block.**
The block contains only valid Mermaid syntax. Comments (`%%`) are allowed. Explanatory text belongs outside the block.

**One block of explanatory text is permitted after the diagram, not before.**
If context is needed, deliver the diagram first. The diagram is the deliverable; the explanation is the appendix.

---

## Node and Edge Rules

**Use stable short IDs.**
Node identifiers must be short (2-5 characters or a compact camelCase token), stable across diagram versions, and semantically meaningful. Do not use auto-generated sequential IDs (A, B, C, D) when a meaningful token exists. Stable IDs survive copy/paste and diff review.

**Quote labels that contain spaces, special characters, or punctuation.**
```
A["Approve Request"] --> B["Send Notification"]
```
Unquoted labels with spaces or punctuation will cause parse failures or render incorrectly. Quote them.

**No semicolons.**
Mermaid does not require or want semicolons after statements. They cause inconsistent parse behavior across versions. Omit them entirely.

**Do not use a reserved word as a node ID.**
In a flowchart, `end`, `style`, `class`, `classDef`, `subgraph`, `graph`, `flowchart`, `linkStyle` and `interpolate` fail as a node ID. `call`, `href` and `click` fail where the ID stands without its label, as in `a --> call`. Use `endNode`, `finish`, `phoneCall` or another token. The word `end` inside a flowchart label is fine.

---

## Style Rules

**No HTML in node labels unless the renderer explicitly supports it.**
The `<br>` tag and HTML-style formatting in labels (`<b>`, `<i>`, `<span>`) render inconsistently across Mermaid versions and export targets. Use plain text. If line breaks are needed, split into multiple nodes.

**Do not invent classDef names.**
Apply only `classDef` names that are defined within the current diagram. Applying an undefined class results in silent failure - the style is not applied and no error is raised.

**A `classDef` that sets a color must set `fill`, `stroke`, AND `color`.**
Omitting one of them causes dark/light-mode rendering failures. A class that sets only a line width or dash needs no color.

---

## Update and Repair Rules

**Preserve existing style when updating a diagram.**
When an existing `.mmd` file is modified, the front matter, the `%%{init}%%` config block and all `classDef` declarations must be carried forward unchanged unless the update explicitly targets them. Style drift on update is a defect.

**Repair minimally.**
Syntax repair means fixing the broken syntax and nothing else. Do not reorganize, relabel, restyle, or restructure during a repair pass. The minimum change that makes the diagram parse is the correct change.

**Re-run the gates that the change can affect.**
After an update, run all three: Gate 1 (syntax), Gate 2 (semantic) and Gate 3 (audience fit). After a repair that changed only syntax, run Gate 1. Renaming an ID everywhere it is used changes only syntax. If the repair changed the text of a label or a link, or split one ID into two, run all three, because a repaired diagram that no longer represents the process has failed Gate 2.

---

## Publishing Rules

**The rendered file is the deliverable. Never delete it.**
A PNG, SVG, or `.mmd` source file produced as output is the artifact the user requested. It is not scratch space. It is not temporary.

**Do not route diagram source through third-party public APIs without explicit user consent.**
No Kroki. No remote rendering APIs. Diagram content may be proprietary. Local rendering is the default path.
