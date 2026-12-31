/** Find Mermaid diagrams in Markdown without changing a byte of what surrounds them. */

const OPENING = /^((?:[ \t]*(?:>|(?:[-*+]|\d{1,9}[.)])(?=[ \t])))*[ \t]*)(`{3,}|~{3,}|:{3,})(.*)$/;
// What can hold an indented fence: a list item, or an MkDocs admonition or tab.
const HOLDER = /^\s*(?:(?:[-*+]|\d{1,9}[.)])\s|!!! ?[\w-]|\?\?\?\+? ?["\w]|===[!+]?\s+")/;

export function splitLines(text) {
  const parts = text.split(/(\r\n|\n|\r)/);
  const lines = [];
  for (let i = 0; i < parts.length; i += 2) lines.push({ text: parts[i], eol: parts[i + 1] ?? "" });
  return lines;
}

const indentOf = (text) => text.length - text.trimStart().length;

/** Four or more spaces make a code block, unless something holds the fence. */
function isHeld(lines, index, indent) {
  for (let i = index - 1; i >= 0; i--) {
    const { text } = lines[i];
    if (!text.trim() || indentOf(text) >= indent) continue;
    if (HOLDER.test(text)) return true;
    if (indentOf(text) === 0) return false;
  }
  return false;
}

/** Split one content line into the fence's indentation and the diagram text. */
export function dedent(text, lead) {
  let rest = text;
  for (let i = (lead.match(/>/g) ?? []).length; i > 0; i--) {
    rest = rest.replace(/^[ \t]*>[ \t]?/, "");
  }
  // The space after a quote marker went with the marker.
  const indent = lead.replace(/^.*>[ \t]?/, "").length;
  let cut = 0;
  while (cut < indent && (rest[cut] === " " || rest[cut] === "\t")) cut++;
  return rest.slice(cut);
}

/**
 * Fenced blocks in the given lines. `start` and `end` bound the content lines,
 * `lead` is what precedes each of them, `line` is the opening fence (1 based).
 * MDX has no code blocks made by indentation, so there an indented fence counts.
 */
export function findFences(lines, { mdx = false } = {}) {
  const found = [];
  for (let i = 0; i < lines.length; i++) {
    const { text } = lines[i];
    if (/^\s*<!--(?!.*-->)/.test(text)) {
      while (i + 1 < lines.length && !lines[i].text.includes("-->")) i++;
      continue;
    }
    const open = text.match(OPENING);
    if (!open) continue;
    const [, prefix, fence, info] = open;
    const lead = prefix.replace(/[^>\t ]/g, " ");
    if (fence[0] === "`" && info.includes("`")) continue;
    if (!mdx && indentOf(prefix) >= 4 && !isHeld(lines, i, indentOf(prefix))) continue;
    const mermaid = /^\s*\{?\.?mermaid(?![\w-])/i.test(info);
    // A bare `:::` closes a container, and other container names hold ordinary Markdown.
    if (fence[0] === ":" && !mermaid) continue;
    const closing = new RegExp(`^[ \\t]*${fence[0]}{${fence.length},}[ \\t]*$`);
    let end = i + 1;
    while (end < lines.length && !closing.test(dedent(lines[end].text, lead))) end++;
    const label = info.trim();
    found.push({
      line: i + 1,
      start: i + 1,
      end,
      lead,
      closed: end < lines.length,
      label,
      mermaid,
    });
    i = end;
  }
  return found;
}

/** The fenced blocks that are labeled as Mermaid. */
export function findDiagrams(lines, options) {
  return findFences(lines, options).filter(({ mermaid }) => mermaid);
}
