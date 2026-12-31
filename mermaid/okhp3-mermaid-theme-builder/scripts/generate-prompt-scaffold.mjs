/**
 * generate-prompt-scaffold.mjs
 * Write a prompt scaffold that asks a model for consistently themed Mermaid.
 * Usage: node scripts/generate-prompt-scaffold.mjs <theme id or .theme.json> [renderer] [A|B|C]
 */

import { isMain, runScript, UsageError } from "./lib/cli.mjs";
import {
  generatePromptScaffoldWithFormat,
  generateThemedCode,
  rendererToScaffoldSection,
  sanitizeMdText,
} from "./lib/theme-core.mjs";
import { exportOptions, hostProfile, loadTheme, toTheme } from "./lib/theme.mjs";

/**
 * @param {Object|string} palette - Palette ID, palette with themeVariables, or app theme
 * @param {Object} [options]
 * @param {string} [options.targetModel] - Renderer profile ID
 * @param {string} [options.targetRenderer] - Alias for targetModel
 * @param {'A'|'B'|'C'} [options.format] - A directive only, B with renderer notes, C full (default)
 * @param {string} [options.family] - Diagram family ID, default flowchart
 * @returns {string} Markdown
 */
export function generatePromptScaffold(palette, options = {}) {
  const { targetModel, targetRenderer, format = "C", family = "flowchart" } = options;
  if (!["A", "B", "C"].includes(format)) {
    throw new UsageError('Unknown format "' + format + '". Use A, B or C');
  }
  const theme = toTheme(palette, "generatePromptScaffold");
  const renderer = hostProfile(theme, targetModel ?? targetRenderer);
  const settings = exportOptions(theme, family, { renderer: renderer?.id });

  if (format === "C") {
    return generatePromptScaffoldWithFormat(settings.palette, settings, "formatA");
  }

  // Some hosts get the directive on several lines.
  const [directive] = /^%%\{init[\s\S]*?\}%%/m.exec(
    generateThemedCode("flowchart TD", { ...settings, outputFormat: "init-directive" })
  );
  const heading = format === "A" ? "Mermaid Styling Rules" : "Mermaid Theme";
  const target = renderer ? `\n**Target renderer:** ${renderer.displayName}` : "";
  const notes =
    format === "B" && renderer ? `\n${rendererToScaffoldSection(renderer.id, theme.look)}\n` : "";
  const name = sanitizeMdText(theme.name);
  return `## ${heading} - ${name}

**Palette:** ${name}${target}

\`\`\`
${directive}
\`\`\`
${notes}`;
}

function main() {
  const [palette, renderer, format] = process.argv.slice(2);
  if (!palette) {
    throw new UsageError(
      "Usage: node generate-prompt-scaffold.mjs <theme id or .theme.json> [renderer] [A|B|C]"
    );
  }
  const options = { targetRenderer: renderer, format: format?.toUpperCase() || undefined };
  console.log(generatePromptScaffold(loadTheme(palette), options));
}

if (isMain(import.meta.url)) runScript(main);
