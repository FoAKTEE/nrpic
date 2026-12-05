#!/usr/bin/env bash
# Dynamic test (b) and restart test (c) of source item C2 (decks/dyn_dip.athinput).
#
#   run_dyn.sh <outdir> <exe> <stage>      stage: UA | S | R | all
#
# UA  U (uniform root mesh, the criterion records the ratio: z4c_amr/max_level=0) and A (the
#     ladder), side by side.
# S   the static-level equivalent of A: static levels over the boxes that hold A's final levels
#     (make_static.py reads A's log), <z4c_amr> method = trivial.  Needs A in <outdir>.
# R   restarts of A from its restart files number 2 (t = 0.4, inside a stretch without a
#     regrid on a refined mesh) to the end.  Needs A in <outdir>.
# Then dyn_analyse.py on what exists.  Writes <outdir>/RESULT.  Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2; stage=${3:-all}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_dyn $stage $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; } >> "$res"
D=$here/decks/dyn_dip.athinput
dip=(0.25 6.0 30.9 38.7 33.6)
id=$out/dyn_dip.bin
[[ -f $id ]] || python3 "$here/make_id.py" "$id" --kind kasner --n 48 --box 0.0 72.0 --dip "${dip[@]}" >> "$res"
note() { echo "--- $1: exit $2, $(grep -c '^Z4c_AMR lapse_ratio:' "$out/$1/athena.log") checks, $(grep -E 'Elapsed|Maximum resident' "$out/$1/time.txt" | tr -s ' \t' ' ' | paste -sd';')" >> "$res"; }
if [[ $stage == UA || $stage == all ]]; then
  "$here/run_case.sh" "$out/U" "$exe" "$D" problem/id_file="$id" z4c_amr/max_level=0 & pu=$!
  "$here/run_case.sh" "$out/A" "$exe" "$D" problem/id_file="$id" & pa=$!
  wait $pu; note U $?; wait $pa; note A $?
fi
if [[ $stage == S || $stage == all ]]; then
  { cat "$D"; python3 "$here/make_static.py" "$out/A/athena.log" --n 48 --nb 8 --box 0.0 72.0; } > "$out/dyn_static.athinput"
  "$here/run_case.sh" "$out/S" "$exe" "$out/dyn_static.athinput" problem/id_file="$id" \
      mesh_refinement/refinement=static z4c_amr/method=trivial
  echo "--- S: exit $?, $(grep -E 'Elapsed|Maximum resident' "$out/S/time.txt" | tr -s ' \t' ' ' | paste -sd';')" >> "$res"
  grep -h "MeshBlocks\|Physical level" "$out/S/athena.log" | head -8 >> "$res"
fi
if [[ $stage == R || $stage == all ]]; then
  rst=$out/A/rst/dyn.00002.rst
  ls -l "$rst" "$rst.amr" >> "$res" 2>&1
  RST=$rst "$here/run_case.sh" "$out/R" "$exe" unused; note R $?
fi
python3 "$here/dyn_analyse.py" "$out" --dip "${dip[@]}" >> "$res" 2>&1
tail -n 60 "$res"
