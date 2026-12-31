/**
 * normalize-mermaid.mjs
 * Strip Markdown code fences and prose wrappers from Mermaid code.
 * Usage: node scripts/normalize-mermaid.mjs <file>
 */

import { isMain, readText, runScript } from "./lib/cli.mjs";
import { dedent, findDiagrams, findFences, splitLines } from "./lib/markdown.mjs";
import { detectDiagram, DIAGRAM_CAPABILITIES, frontmatterEnd } from "./lib/theme-core.mjs";

// What may follow the keyword on a declaration line. Prose goes on differently.
const DECLARATION_TAIL =
  /^(?:-v2)?(?:\s*(?:TD|TB|BT|LR|RL|[<>^v]|title\b.*|showData\b.*|horizontal|vertical))?\s*:?\s*(?:;.*)?$/;

function startsDiagram(line) {
  if (/^%%|^pie\s+(?:title|showData)\b/.test(line)) return true;
  return DIAGRAM_CAPABILITIES.some((cap) => {
    const match = line.match(cap.declarations);
    if (!match || match.index !== 0) return false;
    const tail = line.slice(match[0].length);
    return !tail.startsWith(":") && DECLARATION_TAIL.test(tail);
  });
}

/** The line where a diagram starts, its front matter included, or -1. */
function findStart(text) {
  const lines = text.split("\n").map((line) => line.trim());
  return lines.findIndex(
    (line, i) =>
      startsDiagram(line) ||
      (line === "---" && /^(?:title|config|displayMode):/.test(lines[i + 1] ?? ""))
  );
}

/** True when the text is a diagram from its first line, whatever its front matter holds. */
function begins(text) {
  const settingsEnd = frontmatterEnd(text);
  return (
    findStart(text) === 0 || (settingsEnd > 0 && findStart(text.slice(settingsEnd).trim()) === 0)
  );
}

/**
 * @param {string} input - Raw input, possibly wrapped in fences or prose
 * @returns {string} Clean Mermaid code, settings included
 */
export function normalizeMermaid(input) {
  if (!input || typeof input !== "string") return "";
  const code = input.replace(/\r\n?/g, "\n").trim();

  const lines = splitLines(code);
  const fences = findFences(lines, { mdx: true }).map((fence) => ({
    ...fence,
    text: lines
      .slice(fence.start, fence.end)
      .map(({ text }) => dedent(text, fence.lead))
      .join("\n")
      .trim(),
  }));
  // Notebook cells and YAML files can begin like a diagram, so the type must be known too.
  const isDiagram = ({ label, text }) =>
    (!label || begins(text)) && detectDiagram(text).family !== "unknown";
  const start = findStart(code);
  const fence =
    fences.find(({ mermaid }) => mermaid) ??
    fences.find(isDiagram) ??
    fences.find(({ label, text }) => !label && (start === -1 || findStart(text) !== -1));
  if (fence) return fence.text;

  const page = fences.find(({ text }) => findDiagrams(splitLines(text), { mdx: true }).length > 0);
  if (page) return normalizeMermaid(page.text);
  if (begins(code)) return code;

  return start > 0 ? code.split("\n").slice(start).join("\n").trim() : code;
}

if (isMain(import.meta.url)) {
  const [file] = process.argv.slice(2);
  if (!file) {
    console.error("Usage: node normalize-mermaid.mjs <file>");
    process.exit(2);
  }
  runScript(() => console.log(normalizeMermaid(readText(file))));
}
