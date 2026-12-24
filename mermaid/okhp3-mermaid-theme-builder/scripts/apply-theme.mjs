/**
 * apply-theme.mjs
 * Apply a palette or app theme to Mermaid diagram code.
 * Usage: node scripts/apply-theme.mjs <theme id or .theme.json> <diagram file> [renderer]
 */

import { readFileSync } from "node:fs";
import { isMain } from "./lib/cli.mjs";
import { detectDiagram, parseThemeImport } from "./lib/theme-core.mjs";
import { builtinTheme, readThemeSettings, themedCode, toTheme } from "./lib/theme.mjs";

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
      throw new Error(`applyTheme: palette is missing required variable "${name}"`);
    }
  }
  if (readThemeSettings(code).unreadable) {
    throw new Error(
      "applyTheme: the diagram has front matter or an init directive that cannot be read. Fix it first, or its settings would be lost."
    );
  }
  return themedCode(code, theme, detectDiagram(code).family, options);
}

if (isMain(import.meta.url)) {
  const [themeArg, file, renderer] = process.argv.slice(2);
  if (!themeArg || !file) {
    console.error("Usage: node apply-theme.mjs <theme id or .theme.json> <diagram> [renderer]");
    process.exit(2);
  }
  let theme = builtinTheme(themeArg);
  if (!theme) {
    const parsed = parseThemeImport(readFileSync(themeArg, "utf8"));
    if (!parsed.ok || parsed.themes.length !== 1) {
      console.error(parsed.ok ? "The file must hold one theme." : parsed.error);
      process.exit(2);
    }
    theme = parsed.themes[0];
  }
  console.log(applyTheme(readFileSync(file, "utf8"), theme, { renderer }));
}
