import { readFileSync, realpathSync } from "node:fs";
import { pathToFileURL } from "node:url";

/** True when the module was run as a script, including through a symlinked install. */
export function isMain(moduleUrl) {
  if (!process.argv[1]) return false;
  try {
    return pathToFileURL(realpathSync(process.argv[1])).href === moduleUrl;
  } catch {
    return false;
  }
}

/** Wrong input from the caller. A script reports it in one line and exits with code 2. */
export class UsageError extends Error {}

// File names and values are untrusted. A line break could forge CI log commands.
export const printable = (value) =>
  String(value).replace(/[\u0000-\u001f\u007f\u2028\u2029]/g, "?");

/** Read a text file without its byte order mark. */
export function readText(path) {
  try {
    return readFileSync(path, "utf8").replace(/^\uFEFF/, "");
  } catch {
    throw new UsageError("Cannot read the file: " + path);
  }
}

/** Run a script's body, and turn wrong input into a message and exit code 2. */
export function runScript(body) {
  try {
    body();
  } catch (error) {
    if (!(error instanceof UsageError)) throw error;
    console.error(printable(error.message));
    process.exitCode = 2;
  }
}
