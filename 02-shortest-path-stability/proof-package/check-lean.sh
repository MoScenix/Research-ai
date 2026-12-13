#!/bin/sh
set -eu

cd "$(dirname "$0")/lean"

lean_bin=${LEAN_BIN:-lean}
build_dir=$(mktemp -d "${TMPDIR:-/tmp}/shortest-path-lean.XXXXXX")
trap 'rm -rf "$build_dir"' EXIT
mkdir -p "$build_dir/ShortestPath"
export LEAN_PATH="$build_dir"

"$lean_bin" --version
printf '\n%s\n' 'ShortestPath/GroupCost.lean'
"$lean_bin" -DwarningAsError=true -o "$build_dir/ShortestPath/GroupCost.olean" \
    ShortestPath/GroupCost.lean
for module in ForwardDetour MaxCut FrontierCut; do
    printf '\nShortestPath/%s.lean\n' "$module"
    "$lean_bin" -DwarningAsError=true "ShortestPath/$module.lean"
done
