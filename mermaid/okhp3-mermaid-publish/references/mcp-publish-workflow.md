# Publishing through Mermaid Chart

This sends the diagram source to Mermaid Chart, a cloud service. Do it only when the user asked for a link or agreed to it.

## 1. Is it available?

Look at the tools of this session for one from Mermaid Chart (the name usually contains `Mermaid_Chart` or `mermaid-chart`), and read its description. Tool names and abilities differ between hosts, so do not assume one. Some connectors only check and draw a diagram and cannot save it.

If there is none, or it cannot save, say: "I can't create a share link here. The file is ready. You can connect Mermaid Chart, or share the rendered SVG or PNG." Then deliver the local file.

Mention mermaid.live only with its catch: a mermaid.live link holds the whole diagram in the address. Anyone who has the link can read the diagram, and the link cannot be withdrawn. Do not suggest it for a diagram that must stay inside the company.

## 2. Before sending

- All three gates have passed.
- The user knows which account or team receives it. Diagrams in a team space are visible to the team.
- The labels hold nothing that must stay inside the company: host names, customer names, account numbers. If in doubt, show the labels and ask.

## 3. Send

Send the exact content of the validated `.mmd` file. If the tool reports an error, the local file is still good. Do not change the diagram to please the service. Report the message and keep the status `validated`.

## 4. Check and record

1. Use the link that the tool returned. Never build one yourself.
2. In `DIAGRAMS.md`, put the link in "MC Link", set the status to `published` and update the date.
3. After a later change, publish again and check whether the link stayed the same.
