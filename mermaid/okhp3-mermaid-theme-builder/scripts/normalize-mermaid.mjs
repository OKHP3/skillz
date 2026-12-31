/**
 * normalize-mermaid.mjs
 * Strip Markdown code fences and prose wrappers from Mermaid code.
 * Usage: node scripts/normalize-mermaid.mjs <file>
 */

import { readFileSync } from "node:fs";
import { isMain } from "./lib/cli.mjs";
import { dedent, findDiagrams, splitLines } from "./lib/markdown.mjs";
import { DIAGRAM_CAPABILITIES } from "./lib/theme-core.mjs";

const UNLABELLED_FENCE = /(?:^|\n)[ \t]*(```|~~~)[ \t]*\n([\s\S]*?)\n[ \t]*\1/;
// What may follow the keyword on a declaration line. Prose goes on differently.
const DECLARATION_TAIL =
  /^(?:\s*(?:TD|TB|BT|LR|RL|title\b.*|showData\b.*|horizontal|vertical))?\s*:?\s*;?$/;

function startsDiagram(line) {
  if (/^%%/.test(line)) return true;
  return DIAGRAM_CAPABILITIES.some((cap) => {
    const match = line.match(cap.declarations);
    if (!match || match.index !== 0) return false;
    const tail = line.slice(match[0].length);
    return !tail.startsWith(":") && DECLARATION_TAIL.test(tail);
  });
}

/**
 * @param {string} input - Raw input, possibly wrapped in fences or prose
 * @returns {string} Clean Mermaid code, settings included
 */
export function normalizeMermaid(input) {
  if (!input || typeof input !== "string") return "";
  const code = input.replace(/\r\n?/g, "\n").trim();

  const lines = splitLines(code);
  const [block] = findDiagrams(lines);
  if (block) {
    return lines
      .slice(block.start, block.end)
      .map(({ text }) => dedent(text, block.lead))
      .join("\n")
      .trim();
  }
  const unlabelled = code.match(UNLABELLED_FENCE);
  if (unlabelled) return unlabelled[2].trim();

  const trimmed = code.split("\n").map((line) => line.trim());
  const start = trimmed.findIndex(
    (line, i) =>
      startsDiagram(line) ||
      (line === "---" && /^(?:title|config|displayMode):/.test(trimmed[i + 1]))
  );
  return start > 0 ? code.split("\n").slice(start).join("\n").trim() : code;
}

if (isMain(import.meta.url)) {
  const [file] = process.argv.slice(2);
  if (!file) {
    console.error("Usage: node normalize-mermaid.mjs <file>");
    process.exit(2);
  }
  console.log(normalizeMermaid(readFileSync(file, "utf8")));
}
