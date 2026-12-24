#!/usr/bin/env bash
#
# OKHP3 Mermaid render pipeline
# Usage: render-pipeline.sh <input.mmd> [output.svg|output.txt|output.png] [puppeteer-config.json]
#
#   .svg, .txt  Mermaid's own command. It needs no browser.
#   .png        mermaid-cli, which downloads a browser on first use. The optional
#               third argument is its browser config; the other formats ignore it.
#
# Both tools run at the exact version that ../package.json pins.
# Input and output are never deleted.
# Exit codes: 0 = success, 1 = bad usage, 2 = missing dependency, 3 = could not draw.

set -euo pipefail

INPUT="${1:-}"
OUTPUT="${2:-}"
PUPPETEER_CONFIG="${3:-}"

if [[ -z "$INPUT" ]]; then
  echo "Usage: render-pipeline.sh <input.mmd> [output.svg|output.txt|output.png] [puppeteer-config.json]" >&2
  echo "  Without an output, it writes <input-basename>.svg next to the input." >&2
  exit 1
fi
if [[ ! -f "$INPUT" ]]; then
  echo "ERROR: input file not found: $INPUT" >&2
  exit 1
fi
if [[ -n "$PUPPETEER_CONFIG" && ! -f "$PUPPETEER_CONFIG" ]]; then
  echo "ERROR: Puppeteer config file not found: $PUPPETEER_CONFIG" >&2
  exit 1
fi
OUTPUT="${OUTPUT:-${INPUT%.mmd}.svg}"

case "$OUTPUT" in
  *.svg) PACKAGE="mermaid" COMMAND="mermaid" FORMAT="svg" ;;
  *.txt) PACKAGE="mermaid" COMMAND="mermaid" FORMAT="ascii" ;;
  *.png) PACKAGE="@mermaid-js/mermaid-cli" COMMAND="mmdc" ;;
  *)
    echo "ERROR: the output must end in .svg, .txt or .png: $OUTPUT" >&2
    exit 1
    ;;
esac

if ! command -v node >/dev/null 2>&1 || ! command -v npx >/dev/null 2>&1; then
  echo "ERROR: Node.js and npx are required for local rendering." >&2
  echo "Install Node.js, or check the diagram at https://mermaid.live and note that in DIAGRAMS.md." >&2
  exit 2
fi

PACKAGE_JSON="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/package.json"
VERSION="$(node -p 'require(process.argv[1]).devDependencies[process.argv[2]]' "$PACKAGE_JSON" "$PACKAGE")"
if [[ ! "$VERSION" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
  echo "ERROR: package.json must pin $PACKAGE to an exact version." >&2
  exit 2
fi

RUN=(npx --yes "--package=$PACKAGE@$VERSION" "$COMMAND")
LOCAL="$(dirname "$PACKAGE_JSON")/node_modules/.bin/$COMMAND"
if [[ -x "$LOCAL" ]] && [[ "$("$LOCAL" --version)" == "$VERSION" ]]; then
  RUN=("$LOCAL")
fi

echo "Rendering $INPUT -> $OUTPUT with $PACKAGE $VERSION (the first run may download it)..."

draw() {
  if [[ "$COMMAND" == "mmdc" ]]; then
    local args=(-i "$INPUT" -o "$OUTPUT")
    [[ -n "$PUPPETEER_CONFIG" ]] && args+=(-p "$PUPPETEER_CONFIG")
    "${RUN[@]}" "${args[@]}"
  else
    # Through a second file, so that a failure keeps an earlier render.
    "${RUN[@]}" render "$INPUT" --format "$FORMAT" >"$OUTPUT.partial" && mv "$OUTPUT.partial" "$OUTPUT"
  fi
}

if draw; then
  echo "OK: $OUTPUT written. Input preserved at $INPUT."
  [[ "$OUTPUT" == *.svg ]] && echo "Note: this SVG is for browsers. For Word, slides or PDF, render a .png."
  echo "Next: view $OUTPUT and check it against the audience profile (Gate 3)."
else
  rm -f "$OUTPUT.partial"
  echo "FAILED: $PACKAGE could not draw the diagram. The error is above." >&2
  echo "For a syntax error, return to okhp3-mermaid-core Gate 1. For a browser or" >&2
  echo "download error, repair the tool and leave the diagram as it is." >&2
  exit 3
fi
