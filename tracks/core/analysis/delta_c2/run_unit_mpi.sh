#!/usr/bin/env bash
# Unit test (a) of source item C2 on 1 and 4 MPI ranks (clause iv of journal entry 2).
#
#   run_unit_mpi.sh <outdir> <MPI exe> <lane job id> <cpu list, 10 cores> <dir of the serial run>
#
# Cases a1 and a3 of run_unit.sh (same decks, same data, same predictions, computed again
# here before the executable starts), each on 4 ranks and on 1 rank of the MPI executable.
# Clauses: each run against its prediction (predict.py compare); the criterion's lines of
# 1 rank and 4 ranks the same text; the same text as the serial executable's lines in
# <dir of the serial run>.  Writes <outdir>/RESULT.  Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); mpi=$2; export LANE=$3; cpus=$4; ser=$5
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_unit_mpi $(date -Is) on $(hostname -s)"; echo "worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "mpi $mpi $(sha256sum < "$mpi" | cut -c1-16)"; echo "serial run $ser"; } > "$res"
geo=(--n 48 --nb 8 --box 0.0 6.0)
dip=(0.5 0.5 0.45 3.3 2.6)
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip "${dip[@]}" >> "$res"
cat "$here/decks/unit_dip.athinput" <(grep -v '^#' "$here/decks/unit_dip_static.athinput") > "$out/unit_dip_static.athinput"
ok=1
python3 "$here/predict.py" predict "$out/pred_a1.json" "${geo[@]}" --check 1 --interval 2 --cycles 12 --dip "${dip[@]}" --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4 > "$out/pred_a1.txt" || ok=0
python3 "$here/predict.py" predict "$out/pred_a3.json" "${geo[@]}" --check 1 --interval 2 --cycles 12 --dip "${dip[@]}" --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4 --static 1 0.1 2.9 1.1 4.9 1.1 4.9 > "$out/pred_a3.txt" || ok=0
c() { cut -d, -f"$1" <<< "$cpus"; }
deck_a1=$here/decks/unit_dip.athinput; deck_a3=$out/unit_dip_static.athinput
NP=4 CPUS=$(c 1-4) "$here/run_case.sh" "$out/a1_np4" "$mpi" "$deck_a1" problem/id_file="$out/unit_dip.bin" mesh_refinement/max_nmb_per_rank=300 & p1=$!
NP=4 CPUS=$(c 5-8) "$here/run_case.sh" "$out/a3_np4" "$mpi" "$deck_a3" problem/id_file="$out/unit_dip.bin" mesh_refinement/max_nmb_per_rank=300 & p2=$!
wait $p1; r1=$?; wait $p2; r2=$?
NP=1 CPUS=$(c 1) "$here/run_case.sh" "$out/a1_np1" "$mpi" "$deck_a1" problem/id_file="$out/unit_dip.bin" & p3=$!
NP=1 CPUS=$(c 5) "$here/run_case.sh" "$out/a3_np1" "$mpi" "$deck_a3" problem/id_file="$out/unit_dip.bin" & p4=$!
wait $p3; r3=$?; wait $p4; r4=$?
echo "exit status: a1_np4 $r1, a3_np4 $r2, a1_np1 $r3, a3_np1 $r4" >> "$res"
[[ $r1 -eq 0 && $r2 -eq 0 && $r3 -eq 0 && $r4 -eq 0 ]] || ok=0
for cs in a1 a3; do
  for lab in ${cs}_np4 ${cs}_np1; do
    { echo "--- run $lab: $(grep -c '^Z4c_AMR lapse_ratio:' "$out/$lab/athena.log") checks, $(grep -E 'Elapsed|Maximum resident' "$out/$lab/time.txt" | tr -s ' \t' ' ' | paste -sd';')"
      python3 "$here/predict.py" compare "$out/pred_$cs.json" "$out/$lab/athena.log" | grep -v "^cycle .* ok$"; } >> "$res" 2>&1
  done
  for pair in "$out/${cs}_np1 $out/${cs}_np4" "$ser/$cs $out/${cs}_np1"; do
    set -- $pair
    n1=$(grep -c '^Z4c_AMR lapse_ratio' "$1/athena.log"); n2=$(grep -c '^Z4c_AMR lapse_ratio' "$2/athena.log")
    if [[ $n1 -gt 0 ]] && cmp -s <(grep '^Z4c_AMR lapse_ratio' "$1/athena.log") <(grep '^Z4c_AMR lapse_ratio' "$2/athena.log"); then
      echo "criterion lines of $(basename "$(dirname "$1")")/$(basename "$1") and $(basename "$2"): identical text ($n1 lines)" >> "$res"
    else echo "criterion lines of $1 ($n1 lines) and $2 ($n2 lines): DIFFER" >> "$res"; ok=0; python3 "$here/cmp_lines.py" "$1/athena.log" "$2/athena.log" >> "$res" 2>&1; fi
  done
  if cmp -s "$out/${cs}_np1/unit.z4c.hst" "$out/${cs}_np4/unit.z4c.hst"; then echo "history file of ${cs}_np1 and ${cs}_np4: identical bytes" >> "$res"
  else echo "history file of ${cs}_np1 and ${cs}_np4: differ (its sums are reductions per rank; not a clause)" >> "$res"; fi
done
if [[ $ok -eq 1 ]]; then echo "VERDICT (text of the criterion's lines on 1 and 4 ranks and serial): HOLDS" >> "$res"; else echo "VERDICT (text of the criterion's lines on 1 and 4 ranks and serial): FAILS" >> "$res"; fi
cat "$res"
[[ $ok -eq 1 ]]
