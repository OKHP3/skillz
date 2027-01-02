#!/usr/bin/env bash
#
# OKHP3 Mermaid render pipeline
# Usage: render-pipeline.sh [--live-colors] <input.mmd> [output.svg|output.txt|output.png]
#
# Draws with Mermaid itself. No format needs a browser.
#   .svg   Plain colors, which programs other than browsers can read. With
#          --live-colors, colors are CSS variables that a web page can change.
#   .png   The same drawing at double size, on white.
#   .txt   Characters, for a terminal or a commit message.
#
# The npm packages come from the versions that ../package.json pins, and only
# those that the diagram needs. Input and output are never deleted.
# Exit codes: 0 = success, 1 = bad usage, 2 = missing dependency, 3 = could not draw.

set -euo pipefail

FLAGS=()
FILES=()
for arg in "$@"; do
  case "$arg" in
    --live-colors) FLAGS+=("$arg") ;;
    --*)
      echo "ERROR: unknown option: $arg" >&2
      exit 1
      ;;
    *) FILES+=("$arg") ;;
  esac
done
INPUT="${FILES[0]:-}"
OUTPUT="${FILES[1]:-${INPUT%.mmd}.svg}"

if [[ -z "$INPUT" ]]; then
  echo "Usage: render-pipeline.sh [--live-colors] <input.mmd> [output.svg|output.txt|output.png]" >&2
  echo "  Without an output, it writes <input-basename>.svg next to the input." >&2
  exit 1
fi
if [[ ! -f "$INPUT" ]]; then
  echo "ERROR: input file not found: $INPUT" >&2
  exit 1
fi
if [[ ! "$OUTPUT" =~ \.(svg|txt|png)$ ]]; then
  echo "ERROR: the output must end in .svg, .txt or .png: $OUTPUT" >&2
  exit 1
fi
if [[ ! -d "$(dirname -- "$OUTPUT")" ]]; then
  echo "ERROR: the output folder does not exist: $(dirname -- "$OUTPUT")" >&2
  exit 1
fi
if [[ -d "$OUTPUT" ]]; then
  echo "ERROR: the output is a folder: $OUTPUT" >&2
  exit 1
fi
if [[ "$INPUT" -ef "$OUTPUT" ]]; then
  echo "ERROR: the output would overwrite the diagram source: $OUTPUT" >&2
  exit 1
fi
if [[ -n "${FILES[2]:-}" ]]; then
  echo "Note: ignoring ${FILES[2]}. PNG no longer needs a browser, so it has no browser config." >&2
fi

if ! command -v node >/dev/null 2>&1 || ! command -v npx >/dev/null 2>&1; then
  echo "ERROR: Node.js and npx are required for local rendering." >&2
  echo "Install Node.js, or check the diagram at https://mermaid.live and note that in DIAGRAMS.md." >&2
  exit 2
fi

RENDER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/render.mjs"
if [[ ! -f "$RENDER" || ! -f "${RENDER%/*}/../package.json" ]]; then
  echo "ERROR: render.mjs or package.json is missing. Run the script from its own skill folder, not from a copy or a link to the file." >&2
  exit 2
fi
MISSING="$(node "$RENDER" --packages "$INPUT" "$OUTPUT")"
RUN=(node "$RENDER")
if [[ -n "$MISSING" ]]; then
  PACKAGES=()
  while IFS= read -r package; do PACKAGES+=("--package=${package%$'\r'}"); done <<<"$MISSING"
  RUN=(npx --yes "${PACKAGES[@]}" -- node "$RENDER")
  echo "Using npm packages (the first run downloads them):" $MISSING
fi

echo "Rendering $INPUT -> $OUTPUT ..."
status=0
"${RUN[@]}" "$INPUT" "$OUTPUT" ${FLAGS[@]+"${FLAGS[@]}"} || status=$?

if [[ $status == 0 ]]; then
  echo "OK: $OUTPUT written. Input preserved at $INPUT."
  echo "Next: view $OUTPUT and check it against the audience profile (Gate 3)."
  exit 0
fi
echo "FAILED: $OUTPUT was not written. The error is above." >&2
[[ $status == 2 ]] && exit 2
echo "For a syntax error, return to okhp3-mermaid-core Gate 1. For a download" >&2
echo "error, repair the tool and leave the diagram as it is." >&2
exit 3
