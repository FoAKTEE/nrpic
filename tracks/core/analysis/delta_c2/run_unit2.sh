#!/usr/bin/env bash
# Unit cases a6, a7, a8 of source item C2 (journal entries 5 and 6), serial, side by side.
#
#   run_unit2.sh <outdir> <serial exe>
#
#   a6  minimum level about the origin (radius_0) with a static start and the ladder
#       (decks/unit_origin.athinput)
#   a7  the over-refined start of a3 with the ladder cut at level 1 (z4c_amr/max_level=1):
#       the groups the hysteresis band keeps
#   a8  a7 with hysteresis 0: those groups go
# Prediction of each (predict.py) is written before its executable starts.  Writes
# <outdir>/RESULT.  Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_unit2 $(date -Is) on $(hostname -s)"; echo "worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; } > "$res"
python3 "$here/make_id.py" "$out/unit_origin.bin" --kind flat --n 48 --box -3.0 3.0 --dip 0.5 0.5 0.0 0.0 0.0 >> "$res"
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 >> "$res"
cat "$here/decks/unit_dip.athinput" <(grep -v '^#' "$here/decks/unit_dip_static.athinput") > "$out/unit_dip_static.athinput"
common=(--n 48 --nb 8 --check 1 --interval 2 --cycles 12 --levels 4)
ok=1
python3 "$here/predict.py" predict "$out/pred_a6.json" "${common[@]}" --box -3.0 3.0 --dip 0.5 0.5 0.0 0.0 0.0 --ladder 0.9 0.75 0.6 --hyst 0.1 \
    --static 1 -1.9 1.9 -1.9 1.9 -1.9 1.9 --radii 1.5 1 > "$out/pred_a6.txt" || ok=0
python3 "$here/predict.py" predict "$out/pred_a7.json" "${common[@]}" --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 --ladder 0.9 --hyst 0.1 \
    --static 1 0.1 2.9 1.1 4.9 1.1 4.9 > "$out/pred_a7.txt" || ok=0
python3 "$here/predict.py" predict "$out/pred_a8.json" "${common[@]}" --box 0.0 6.0 --dip 0.5 0.5 0.45 3.3 2.6 --ladder 0.9 --hyst 0.0 \
    --static 1 0.1 2.9 1.1 4.9 1.1 4.9 > "$out/pred_a8.txt" || ok=0
"$here/run_case.sh" "$out/a6" "$exe" "$here/decks/unit_origin.athinput" problem/id_file="$out/unit_origin.bin" mesh_refinement/max_nmb_per_rank=1100 & p6=$!
"$here/run_case.sh" "$out/a7" "$exe" "$out/unit_dip_static.athinput" problem/id_file="$out/unit_dip.bin" z4c_amr/max_level=1 mesh_refinement/max_nmb_per_rank=600 & p7=$!
"$here/run_case.sh" "$out/a8" "$exe" "$out/unit_dip_static.athinput" problem/id_file="$out/unit_dip.bin" z4c_amr/max_level=1 z4c_amr/hysteresis=0.0 mesh_refinement/max_nmb_per_rank=600 & p8=$!
wait $p6; r6=$?; wait $p7; r7=$?; wait $p8; r8=$?
echo "exit status: a6 $r6, a7 $r7, a8 $r8" >> "$res"
[[ $r6 -eq 0 && $r7 -eq 0 && $r8 -eq 0 ]] || ok=0
for c in a6 a7 a8; do
  { echo "--- prediction $c"; cat "$out/pred_$c.txt"
    echo "--- run $c: $(grep -c '^Z4c_AMR lapse_ratio:' "$out/$c/athena.log") checks, $(grep -E 'Elapsed|Maximum resident' "$out/$c/time.txt" | tr -s ' \t' ' ' | paste -sd';')"
    python3 "$here/predict.py" compare "$out/pred_$c.json" "$out/$c/athena.log"; } >> "$res" 2>&1 || ok=0
done
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$res"; else echo "VERDICT: FAILS (see the flag clause of journal entry 4)" >> "$res"; fi
grep -E "^---|UNIT COMPARE|VERDICT|^predict cycle (1|3|5|12):" "$res" | cut -c1-260
[[ $ok -eq 1 ]]
