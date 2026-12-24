/** How the skill turns a theme into app export options, and reads a theme back. */

import {
  BUILTIN_PALETTES,
  completeThemeToPalette,
  createGovernanceProfile,
  frontmatterEnd,
  generateThemedCode,
  getRendererDefaultOutputFormat,
  paletteToCompleteTheme,
  readDiagramSource,
  RENDERER_PROFILES,
} from "./theme-core.mjs";

const METADATA = /^%% Created with: Mermaid Theme Builder/m;
const BADGE = /^\s*(?:MTB_ATTR|_mtb_attr)\s*[([]/m;

export function builtinTheme(id) {
  const palette = BUILTIN_PALETTES.find((entry) => entry.id === id);
  return palette ? paletteToCompleteTheme(palette) : null;
}

/** Accept a palette id, a skill palette (`themeVariables`) or an app theme. */
export function toTheme(input, caller) {
  if (typeof input === "string") {
    const theme = builtinTheme(input);
    if (!theme) throw new Error(`${caller}: palette ID "${input}" not found in palettes.json`);
    return theme;
  }
  if (input?.typography && Array.isArray(input.colors)) return input;
  const variables = input?.themeVariables;
  if (!variables || typeof variables !== "object") {
    throw new Error(`${caller}: palette must have a themeVariables object`);
  }
  return createGovernanceProfile({
    id: input.id ?? "custom",
    name: input.display ?? input.name ?? "Custom",
    colors: Object.entries(variables).map(([key, value]) => ({ key, label: key, value })),
  });
}

// A theme file can hold anything under these three keys.
function advancedConfig(config = {}) {
  const safe = {};
  for (const key of ["htmlLabels", "deterministicIds"]) {
    if (typeof config[key] === "boolean") safe[key] = config[key];
  }
  const seed = config.deterministicIDSeed;
  if (typeof seed === "string") safe.deterministicIDSeed = seed;
  return safe;
}

function hasSettings(code) {
  const { config, replaced } = readDiagramSource(code).settings;
  return Object.keys({ ...config, ...replaced }).length > 0;
}

/** The options the app would use to export `source` with `theme`. */
export function exportOptions(theme, family, { renderer, source = "" } = {}) {
  const rendererTarget = renderer ?? theme.rendererTarget;
  const profile = RENDERER_PROFILES.find((entry) => entry.id === rendererTarget);
  let outputFormat = theme.outputFormatOverridden
    ? theme.outputFormat
    : getRendererDefaultOutputFormat(rendererTarget);
  // Keep the format the diagram already uses.
  if (hasSettings(source.slice(0, frontmatterEnd(source)))) outputFormat = "frontmatter";
  else if (hasSettings(source)) outputFormat = "init-directive";
  if (profile?.initDirectiveSupport === "partial") outputFormat = "init-directive";
  return {
    palette: completeThemeToPalette(theme),
    customThemeName: theme.name,
    diagramFamily: family,
    look: theme.look,
    fontSize: theme.fontSize || undefined,
    typography: theme.typography,
    strokeWidth: theme.strokeWidth,
    advancedMermaidConfig: advancedConfig(theme.advancedMermaidConfig),
    rendererTarget,
    outputFormat,
    // Refresh what an earlier export added. Never add it to a diagram that lacks it.
    includeMetaComments: METADATA.test(source),
    includeBadge: BADGE.test(source),
  };
}

export function themedCode(source, theme, family, settings) {
  return generateThemedCode(source, exportOptions(theme, family, { ...settings, source }));
}

function flatten(value, path, into) {
  if (value && typeof value === "object" && !Array.isArray(value)) {
    for (const [key, child] of Object.entries(value)) flatten(child, `${path}.${key}`, into);
  } else into.set(path, value);
}

/** The theme settings a diagram carries, by path, merged in Mermaid's order. */
export function readThemeSettings(code) {
  const { replaced, unreadable } = readDiagramSource(code).settings;
  const values = new Map();
  for (const [path, value] of Object.entries(replaced)) flatten(value, path, values);
  return { values, unreadable };
}
