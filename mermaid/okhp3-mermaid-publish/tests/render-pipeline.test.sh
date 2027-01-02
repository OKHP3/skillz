#!/usr/bin/env bash
# The renderer asks npm only for what a diagram needs, at the pinned versions, and keeps files safe.
# Needs no network: a stand-in for npx records its arguments. render.test.mjs draws for real.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TEST_DIR="$(mktemp -d)"
trap 'rm -rf "$TEST_DIR"' EXIT
mkdir -p "$TEST_DIR/package/references" "$TEST_DIR/bin"
cp "$PACKAGE_DIR/package.json" "$TEST_DIR/package/"
cp "$PACKAGE_DIR/references/render-pipeline.sh" "$PACKAGE_DIR/references/render.mjs" "$TEST_DIR/package/references/"

cat > "$TEST_DIR/bin/npx" <<'SH'
#!/usr/bin/env bash
printf '%s\n' "$@" > "$RENDER_ARGS_FILE"
[[ -n "${RENDER_FAILS:-}" ]] && exit "$RENDER_FAILS"
while [[ "$1" != *render.mjs ]]; do shift; done
echo drawn > "$3"
SH
chmod +x "$TEST_DIR/bin/npx"

export RENDER_ARGS_FILE="$TEST_DIR/args.txt"
# Without the folders where a package script would find installed tools.
export PATH="$TEST_DIR/bin:$(tr ':' '\n' <<<"$PATH" | grep -v 'node_modules/\.bin$' | paste -sd:)"
PIPELINE="$TEST_DIR/package/references/render-pipeline.sh"
pin() { node -p 'require(process.argv[1]).devDependencies[process.argv[2]]' "$PACKAGE_DIR/package.json" "$1"; }
fail() { echo "$1" >&2; exit 1; }
has() { grep -Fxq -- "$1" "$RENDER_ARGS_FILE" || fail "Missing argument: $1"; }
packages() {
  local want="$1" got
  got="$(grep -c '^--package=' "$RENDER_ARGS_FILE")"
  [[ "$got" == "$want" ]] || fail "Asked npm for $got packages, not $want"
}
render() {
  printf -- "$1" > "$TEST_DIR/my diagram.mmd"
  shift
  bash "$PIPELINE" "$TEST_DIR/my diagram.mmd" "$@" >/dev/null 2>"$TEST_DIR/errors.txt"
}
# exits <code> <command...>
exits() {
  local want="$1" status=0
  shift
  "$@" || status=$?
  [[ $status == "$want" ]] || fail "Exit code $status, not $want: $*"
}
PLAIN='flowchart LR\n  A --> B\n'

render "$PLAIN"
has "--package=mermaid@$(pin mermaid)"
packages 1
grep -q drawn "$TEST_DIR/my diagram.svg" || fail 'The SVG was not written next to its source'

render "$PLAIN" "$TEST_DIR/out.png"
has "--package=@resvg/resvg-js@$(pin @resvg/resvg-js)"
packages 2

render 'process-map LR\nstart s1\n' "$TEST_DIR/out.svg"
has "--package=@okhp3/mermaid-diagram-bpmn@$(pin @okhp3/mermaid-diagram-bpmn)"
packages 2

render '---\nconfig:\n  layout: elk\n  look: handDrawn\n---\nflowchart LR\n  A["$$x$$"] --> B\n' "$TEST_DIR/out.svg"
has "--package=@mermaid-js/layout-elk@$(pin @mermaid-js/layout-elk)"
has "--package=@mermaid-js/plugin-hand-drawn@$(pin @mermaid-js/plugin-hand-drawn)"
has "--package=@mermaid-js/plugin-math@$(pin @mermaid-js/plugin-math)"
packages 4

render "$PLAIN" "$TEST_DIR/out.svg" --live-colors
has --live-colors

# Earlier versions took a browser config here.
render "$PLAIN" "$TEST_DIR/out.png" old-config.json
grep -q 'ignoring old-config.json' "$TEST_DIR/errors.txt" || fail 'The old third argument was dropped without a note'

echo earlier > "$TEST_DIR/out.svg"
RENDER_FAILS=1 exits 3 render "$PLAIN" "$TEST_DIR/out.svg"
grep -q earlier "$TEST_DIR/out.svg" || fail 'A failed render destroyed the earlier one'
RENDER_FAILS=2 exits 2 render "$PLAIN" "$TEST_DIR/out.svg"

exits 1 render "$PLAIN" "$TEST_DIR/out.gif"
exits 1 render "$PLAIN" --unknown
exits 1 render "$PLAIN" "$TEST_DIR/no such folder/out.svg"
ln -s "$PIPELINE" "$TEST_DIR/link.sh"
exits 2 bash "$TEST_DIR/link.sh" "$TEST_DIR/my diagram.mmd" 2>/dev/null
cp "$TEST_DIR/my diagram.mmd" "$TEST_DIR/source.txt"
exits 1 bash "$PIPELINE" "$TEST_DIR/source.txt" "$TEST_DIR/source.txt" 2>/dev/null
grep -q flowchart "$TEST_DIR/source.txt" || fail 'The source was overwritten'
echo 'render-pipeline: all checks passed'
