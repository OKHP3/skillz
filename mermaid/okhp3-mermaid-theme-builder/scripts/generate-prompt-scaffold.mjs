/**
 * generate-prompt-scaffold.mjs
 * Write a prompt scaffold that asks a model for consistently themed Mermaid.
 * Usage: node scripts/generate-prompt-scaffold.mjs <theme id> [renderer] [A|B|C]
 */

import { isMain } from "./lib/cli.mjs";
import {
  generatePromptScaffoldWithFormat,
  generateThemedCode,
  rendererToScaffoldSection,
  RENDERER_PROFILES,
} from "./lib/theme-core.mjs";
import { exportOptions, toTheme } from "./lib/theme.mjs";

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
  const theme = toTheme(palette, "generatePromptScaffold");
  const id = targetModel ?? targetRenderer;
  const renderer = RENDERER_PROFILES.find((entry) => entry.id === id);
  const settings = exportOptions(theme, family, { renderer: renderer?.id });

  if (format === "C") {
    return generatePromptScaffoldWithFormat(settings.palette, settings, "formatA");
  }

  const directive = generateThemedCode("flowchart TD", {
    ...settings,
    outputFormat: "init-directive",
  })
    .split("\n")
    .find((line) => line.startsWith("%%{init"));
  const heading = format === "A" ? "Mermaid Styling Rules" : "Mermaid Theme";
  const target = renderer ? `\n**Target renderer:** ${renderer.displayName}` : "";
  const notes =
    format === "B" && renderer ? `\n${rendererToScaffoldSection(renderer.id, theme.look)}\n` : "";
  return `## ${heading} - ${theme.name}

**Palette:** ${theme.name}${target}

\`\`\`
${directive}
\`\`\`
${notes}`;
}

if (isMain(import.meta.url)) {
  const [palette, renderer, format] = process.argv.slice(2);
  if (!palette) {
    console.error("Usage: node generate-prompt-scaffold.mjs <theme id> [renderer] [A|B|C]");
    process.exit(2);
  }
  console.log(generatePromptScaffold(palette, { targetRenderer: renderer, format }));
}
