/**
 * validate-theme.mjs
 * Check the theme settings of a themed diagram, from an init directive or front matter.
 * Usage: node scripts/validate-theme.mjs <file>
 */

import { isMain, readText, runScript } from "./lib/cli.mjs";
import {
  BUILTIN_PALETTES,
  contrastRatioOf,
  detectDiagram,
  DIAGRAM_CAPABILITIES,
  generateThemedCode,
  KNOWN_COLOR_KEYS,
} from "./lib/theme-core.mjs";
import { readThemeSettings } from "./lib/theme.mjs";

const HEX_RE = /^#([A-Fa-f0-9]{3}|[A-Fa-f0-9]{6}|[A-Fa-f0-9]{8})$/;
const PX_RE = /^\d+(\.\d+)?px$/;
const COLOR_NAME =
  /(?:Color|Colour|Bkg|Fill|Stroke|Border|Background|Palette)\d*$|^(?:background|pie\d+|git\d+|cScale\d+|fillType\d+)$/;

let emitted;

/** Every variable the app can write, so this list cannot fall behind the app. */
function emittedVariables() {
  if (emitted) return emitted;
  emitted = new Set([...KNOWN_COLOR_KEYS, "fontSize"]);
  for (const { id } of DIAGRAM_CAPABILITIES) {
    for (const configTarget of ["any-version", "legacy", "mermaid-13"]) {
      for (const look of ["classic", "neo", "handDrawn"]) {
        const code = generateThemedCode("flowchart TD", {
          palette: BUILTIN_PALETTES[0],
          diagramFamily: id,
          configTarget,
          look,
          includeMetaComments: false,
          includeBadge: false,
        });
        for (const path of readThemeSettings(code).values.keys()) {
          const [root, name] = path.split(".");
          if (root === "themeVariables") emitted.add(name);
        }
      }
    }
  }
  return emitted;
}

/**
 * @param {string} input - Themed Mermaid code
 * @returns {{ valid: boolean, errors: string[], warnings: string[] }}
 */
export function validateTheme(input) {
  const errors = [];
  const warnings = [];
  if (!input || typeof input !== "string") {
    return { valid: false, errors: ["No code provided"], warnings };
  }
  const code = input.replace(/\r\n?/g, "\n");

  const { values, unreadable } = readThemeSettings(code);
  if (unreadable) errors.push("Front matter or %%{init}%% settings cannot be read");
  if (values.size === 0) {
    errors.push("No %%{init}%% block or front matter theme found in code");
    return { valid: false, errors, warnings };
  }

  // Anchored to a line start: a front matter comment may mention the directive.
  const before = code.slice(0, Math.max(0, code.search(/^[ \t]*%%\{\s*init(?:ialize)?\s*:/m)));
  const preamble = before.replace(/^\s*---\n[\s\S]*?\n---/, "").replace(/^%%(?!\{).*$/gm, "");
  if (preamble.trim()) {
    errors.push("%%{init}%% block must be on line 1, or directly after front matter");
  }

  const theme = values.get("theme");
  if (theme === undefined) errors.push('theme key is missing - must be "base" or "neo"');
  else if (theme !== "base" && theme !== "neo") {
    errors.push(`theme must be "base" or "neo" - found "${theme}"`);
  }

  for (const [path, value] of values) {
    if (!path.startsWith("themeVariables.")) continue;
    const [, key, nested] = path.split(".");
    const name = nested ?? key;
    if (name === "fontFamily") {
      if (!String(value ?? "").trim()) errors.push("fontFamily must be a non-empty font stack");
    } else if (/fontSize$|TextSize$/i.test(name)) {
      if (!PX_RE.test(value)) errors.push(`${name} must end in "px" - found "${value}"`);
    } else if (COLOR_NAME.test(name)) {
      const colors = String(value)
        .split(",")
        .map((part) => part.trim());
      if (!colors.every((color) => color === "transparent" || HEX_RE.test(color))) {
        errors.push(`Invalid hex value "${value}" for variable "${name}"`);
      }
    }
    if (!emittedVariables().has(key)) {
      warnings.push(`themeVariable "${key}" is not one the Theme Builder writes. Check the name.`);
    }
  }

  // Mermaid writes the words on a flowchart's arrows in the color of the words in its shapes.
  const colorOf = (name) => values.get("themeVariables." + name);
  const ink = colorOf("nodeTextColor") ?? colorOf("primaryTextColor");
  const behind = colorOf("edgeLabelBackground");
  if (detectDiagram(code).family === "flowchart" && ink && behind) {
    const ratio = contrastRatioOf(String(ink), String(behind));
    if (ratio !== null && ratio < 4.5) {
      warnings.push(
        `Words on arrows are hard to read: ${ink} on edgeLabelBackground ${behind} is ${ratio.toFixed(2)}:1. Aim for 4.5:1.`
      );
    }
  }
  return { valid: errors.length === 0, errors, warnings };
}

if (isMain(import.meta.url)) {
  const [file] = process.argv.slice(2);
  if (!file) {
    console.error("Usage: node validate-theme.mjs <file>");
    process.exit(2);
  }
  runScript(() => {
    const result = validateTheme(readText(file));
    console.log(JSON.stringify(result, null, 2));
    process.exitCode = result.valid ? 0 : 1;
  });
}
