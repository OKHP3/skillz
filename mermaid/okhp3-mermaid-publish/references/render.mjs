/**
 * Draws one Mermaid file as SVG, PNG or text. render-pipeline.sh starts it, with the tools on the PATH.
 *
 *   node render.mjs --packages <input.mmd> <output>             the npm packages that are still missing, one on each line
 *   node render.mjs <input.mmd> <output> [--live-colors]        the drawing
 *
 * Exit codes: 0 = written, 2 = a tool is missing, 3 = could not draw.
 */
import { existsSync, readFileSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { delimiter, dirname, join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

/** What a diagram can ask for that Mermaid itself does not hold. A word in a label costs a download, nothing else. */
const EXTRAS = [
  ["@okhp3/mermaid-diagram-bpmn", /^\s*(process-map|bpmn-beta)\b/m],
  ["@mermaid-js/layout-elk", /\belk\b/],
  ["@mermaid-js/plugin-hand-drawn", /\bhandDrawn\b/],
  ["@mermaid-js/plugin-math", /\$\$/],
];
const PNG = "@resvg/resvg-js";
/** Pixels for each unit of the drawing, so that text stays sharp in print. */
const SCALE = 2;
/** The longest side that the converter is asked for. */
const LONGEST = 12000;

const SKILL = join(dirname(fileURLToPath(import.meta.url)), "..");
const pins = JSON.parse(readFileSync(join(SKILL, "package.json"), "utf8")).devDependencies;

class Problem extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}

const extrasFor = (source) => EXTRAS.filter(([, sign]) => sign.test(source));

/** The folders that can hold the tools: the skill's own, then the one that npx put on the PATH. */
const folders = [
  join(SKILL, "node_modules"),
  ...(process.env.PATH ?? "").split(delimiter).filter((entry) => /node_modules[\\/]\.bin$/.test(entry)).map(dirname),
];

/** The folder that holds a package at the pinned version. Another version doesn't count. */
const folderOf = (name) =>
  folders.find((folder) => {
    const manifest = join(folder, name, "package.json");
    return existsSync(manifest) && JSON.parse(readFileSync(manifest, "utf8")).version === pins[name];
  });

const warn = (message) => console.error(`Warning: ${message}`);

async function load(name) {
  const folder = folderOf(name);
  if (!folder) throw new Problem(2, `${name} ${pins[name]} is not installed. Start this through render-pipeline.sh.`);
  return import(pathToFileURL(entryOf(folder, name)).href);
}

/** The file that import() would pick, which it cannot find itself from another folder. */
function entryOf(folder, name) {
  const { exports, main } = JSON.parse(readFileSync(join(folder, name, "package.json"), "utf8"));
  const pick = (target) => (target && typeof target === "object" ? pick(target.import ?? target.default) : target);
  return join(folder, name, pick(exports?.["."]) ?? main ?? "index.js");
}

const FONT_PROBE =
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 40 40"><text x="8" y="30" font-size="24" font-family="\'trebuchet ms\', verdana, arial, sans-serif">A</text></svg>';

async function picture(svg, file) {
  const { Resvg } = await load(PNG);
  const font = { loadSystemFonts: true };
  // Without a font, the converter leaves the words out and reports nothing.
  if (new Resvg(FONT_PROBE, { font }).render().pixels.every((value) => value === 0))
    throw new Problem(2, "This computer has no font for the labels, so the picture would have no words. Install one, such as Liberation Sans or Arial.");

  const [width, height] = /viewBox="[^"]*?([\d.]+)[ ,]+([\d.]+)"/.exec(svg).slice(1).map(Number);
  const zoom = Math.min(SCALE, LONGEST / Math.max(width, height));
  if (zoom < 1) warn("The drawing is too long for a PNG at full size, so its text can be hard to read. Use SVG, or turn the diagram.");
  // The converter fetches nothing, and would look for a file in the current folder instead of the diagram's.
  const linked = [];
  const closed = svg.replace(/(<image\b[^>]*?)\s(?:xlink:)?href="(?!data:)([^"]*)"/g, (_, start, link) => {
    linked.push(link);
    return start;
  });
  const drawing = new Resvg(closed, { background: "white", fitTo: { mode: "zoom", value: zoom }, font });
  if (linked.length) warn(`The PNG leaves out linked pictures: ${linked.join(", ")}. Use SVG in a browser to see them.`);
  writeFileSync(file, drawing.render().asPng());
}

async function main() {
  const args = process.argv.slice(2).filter((arg) => !arg.startsWith("--"));
  const has = (flag) => process.argv.includes(flag);
  const [input, output] = args;
  const source = readFileSync(input, "utf8");
  const extras = extrasFor(source);
  const isPng = output.endsWith(".png");
  if (has("--packages")) {
    const names = ["mermaid", ...extras.map(([name]) => name), ...(isPng ? [PNG] : [])];
    for (const name of names) if (!folderOf(name)) console.log(`${name}@${pins[name]}`);
    return;
  }

  const { default: mermaid } = await load("mermaid");
  for (const [name] of extras) {
    const { default: extra } = await load(name);
    if (Array.isArray(extra)) mermaid.registerLayoutLoaders(extra);
    else await mermaid.registerPlugins([extra]);
  }
  // Mermaid writes colors as CSS variables unless it is told not to. Only browsers read those.
  mermaid.initialize({ startOnLoad: false, output: { cssVariables: !isPng && has("--live-colors") } });

  const partial = `${output}.${process.pid}.partial`;
  try {
    const result = await mermaid.render("diagram", source, output.endsWith(".txt") ? { format: "ascii" } : {});
    for (const warning of result.warnings ?? []) warn(warning.message ?? warning);
    if (isPng) await picture(result.svg, partial);
    else writeFileSync(partial, output.endsWith(".txt") ? `${result.text}\n` : result.svg);
    // Through a second file, so that a failure keeps an earlier render.
    renameSync(partial, output);
  } catch (error) {
    rmSync(partial, { force: true });
    throw error;
  }
}

try {
  await main();
} catch (error) {
  console.error(error instanceof Problem ? `ERROR: ${error.message}` : error.message);
  process.exitCode = error instanceof Problem ? error.code : 3;
}
