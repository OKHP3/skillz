/**
 * apply-theme.mjs
 * Apply a palette or app theme to Mermaid diagram code.
 * Usage: node scripts/apply-theme.mjs <theme id or .theme.json> <diagram file> [renderer] [Mermaid version there]
 */

import { isMain, readText, runScript, UsageError } from "./lib/cli.mjs";
import { findDiagrams, splitLines } from "./lib/markdown.mjs";
import { describeLongLine, detectDiagram, findLongLine } from "./lib/theme-core.mjs";
import { hostProfile, loadTheme, readThemeSettings, themedCode, toTheme } from "./lib/theme.mjs";

const REQUIRED_VARS = [
  "primaryColor",
  "primaryTextColor",
  "primaryBorderColor",
  "lineColor",
  "background",
  "mainBkg",
  "nodeBorder",
  "titleColor",
];

/**
 * Apply a theme the way the app does. The title, layout and every other setting
 * the author wrote are kept; only theme settings are replaced.
 *
 * @param {string} code - Mermaid diagram code
 * @param {Object|string} palette - Palette ID, palette with themeVariables, or app theme
 * @param {Object} [options]
 * @param {string} [options.renderer] - Renderer profile ID. Omit for code that works on Mermaid 10 to 13.
 * @param {string} [options.hostVersion] - Mermaid version there, for Confluence or self-managed GitLab
 * @returns {string} Themed Mermaid code
 * @throws {Error} If the palette is invalid or the diagram's settings cannot be read
 */
export function applyTheme(code, palette, options = {}) {
  if (!code || typeof code !== "string") {
    throw new Error("applyTheme: code must be a non-empty string");
  }
  const theme = toTheme(palette, "applyTheme");
  for (const name of REQUIRED_VARS) {
    if (!theme.colors.some((color) => color.key === name && color.value)) {
      throw new UsageError('applyTheme: palette is missing required variable "' + name + '"');
    }
  }
  if (readThemeSettings(code).unreadable) {
    throw new UsageError(
      "applyTheme: the diagram has front matter or an init directive that cannot be read. Fix it first, or its settings would be lost."
    );
  }
  return themedCode(code, theme, detectDiagram(code).family, options);
}

function main() {
  const [themeArg, file, renderer, hostVersion] = process.argv.slice(2);
  if (!themeArg || !file) {
    throw new UsageError(
      "Usage: node apply-theme.mjs <theme id or .theme.json> <diagram> [renderer] [Mermaid version there]"
    );
  }
  const theme = loadTheme(themeArg);
  const host = hostProfile(theme, renderer, hostVersion);
  const code = readText(file);
  if (!code.trim()) throw new UsageError("The file is empty: " + file);
  if (/^\s*(?:`{3}|~{3})/.test(code) || findDiagrams(splitLines(code)).length > 0) {
    throw new UsageError(
      "The file is Markdown, not one diagram. Take a diagram out with normalize-mermaid.mjs, or theme them all with check-drift.mjs --fix."
    );
  }
  const themed = applyTheme(code, theme, { renderer, hostVersion });
  if (detectDiagram(code).family === "unknown") {
    console.error("Warning: no known diagram type found. Check that the file holds Mermaid code.");
  }
  const longLine = findLongLine(host, themed);
  if (longLine) console.error("Warning: " + describeLongLine(host, longLine));
  console.log(themed);
}

if (isMain(import.meta.url)) runScript(main);
