#!/usr/bin/env bash
# The renderer picks the pinned tool for each format, and passes a browser config only to mermaid-cli.
# Needs no network: a stand-in for npx records its arguments.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_DIR="$(mktemp -d)"
trap 'rm -rf "$TEST_DIR"' EXIT
mkdir -p "$TEST_DIR/package/references" "$TEST_DIR/bin"
cp "$PACKAGE_DIR/package.json" "$TEST_DIR/package/package.json"
cp "$PACKAGE_DIR/references/render-pipeline.sh" "$TEST_DIR/package/references/render-pipeline.sh"
printf 'flowchart LR\n  A --> B\n' > "$TEST_DIR/input.mmd"
printf '%s\n' '{"args":["--no-sandbox"]}' > "$TEST_DIR/puppeteer-config.json"

cat > "$TEST_DIR/bin/npx" <<'SH'
#!/usr/bin/env bash
printf '%s\n' "$@" > "$RENDER_ARGS_FILE"
[[ -z "${RENDER_FAILS:-}" ]] && echo drawn
SH
chmod +x "$TEST_DIR/bin/npx"

export RENDER_ARGS_FILE="$TEST_DIR/args.txt"
export PATH="$TEST_DIR/bin:$PATH"
PIPELINE="$TEST_DIR/package/references/render-pipeline.sh"
pin() { node -p 'require(process.argv[1]).devDependencies[process.argv[2]]' "$PACKAGE_DIR/package.json" "$1"; }
fail() { echo "$1" >&2; exit 1; }
has() { grep -Fxq -- "$1" "$RENDER_ARGS_FILE" || fail "Missing argument: $1"; }
hasnt() { if grep -Fxq -- "$1" "$RENDER_ARGS_FILE"; then fail "Unexpected argument: $1"; fi; }

bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.svg" "$TEST_DIR/puppeteer-config.json" >/dev/null
has "--package=mermaid@$(pin mermaid)"
has svg
hasnt -p
grep -q drawn "$TEST_DIR/output.svg" || fail 'The SVG was not written'

bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.txt" >/dev/null
has ascii

bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.png" >/dev/null
has "--package=@mermaid-js/mermaid-cli@$(pin @mermaid-js/mermaid-cli)"
hasnt -p
hasnt --no-sandbox

bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.png" "$TEST_DIR/puppeteer-config.json" >/dev/null
has -p
has "$TEST_DIR/puppeteer-config.json"
if grep -Fq -- '--no-sandbox' "$RENDER_ARGS_FILE"; then fail 'The browser config leaked into the arguments'; fi

status=0
RENDER_FAILS=1 bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.svg" >/dev/null 2>&1 || status=$?
[[ $status == 3 ]] || fail "A failed render exited with $status, not 3"
grep -q drawn "$TEST_DIR/output.svg" || fail 'A failed render destroyed the earlier one'

status=0
bash "$PIPELINE" "$TEST_DIR/input.mmd" "$TEST_DIR/output.gif" >/dev/null 2>&1 || status=$?
[[ $status == 1 ]] || fail 'An unknown format was accepted'
echo 'render-pipeline: all checks passed'
