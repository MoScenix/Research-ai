#!/bin/sh
# Run from the root of the project. Override LEAN with a path to Lean 4.36.0.
set -eu
LEAN=${LEAN:-lean}
build=$(mktemp -d "${TMPDIR:-/tmp}/round-cost.XXXXXXXX")
echo "Build directory: $build"
uname -sm
python3 --version
"$LEAN" --version > "$build/version.txt"
cat "$build/version.txt"
grep -q 'version 4\.36\.0,' "$build/version.txt"
for file in lean/BatchedReadOnceDNF*.lean
do
  echo "$LEAN -DwarningAsError=true $file"
  "$LEAN" -DwarningAsError=true "$file" > "$build/axioms.txt" || {
    cat "$build/axioms.txt"
    exit 1
  }
  cat "$build/axioms.txt"
  if grep -q 'sorryAx' "$build/axioms.txt"; then exit 1; fi
done
for file in check_observations check_stopped_transcripts check_two_round_sweep check_batched_bellman check_residual_partition_dp
do
  echo "python3 -B checks/$file.py"
  python3 -B "checks/$file.py" > "$build/$file.txt"
  case "$file" in
    check_batched_bellman) baseline=batched_bellman_results ;;
    check_residual_partition_dp) baseline=residual_partition_results ;;
    check_stopped_transcripts) baseline=stopped_transcript_results ;;
    *) cat "$build/$file.txt"; continue ;;
  esac
  # Platform and elapsed time vary. Compare all numeric rows.
  sed '1d;$d' "checks/$baseline.txt" > "$build/expected"
  sed '1d;$d' "$build/$file.txt" > "$build/actual"
  diff -u "$build/expected" "$build/actual"
  tail -1 "$build/$file.txt"
done
echo 'Compiling manuscript/round-cost-v2.tex'
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir="$build" manuscript/round-cost-v2.tex > "$build/build.log" || {
  tail -50 "$build/build.log"
  exit 1
}
if grep -E 'Warning|Overfull|Underfull|^!' "$build/round-cost-v2.log"; then exit 1; fi
pdfinfo "$build/round-cost-v2.pdf" | grep -E 'Title:|Pages:|Page size:'
echo "All checks passed."
