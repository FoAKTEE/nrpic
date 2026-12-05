#!/usr/bin/env bash
# Unit test (a) of source item C2: a frozen lapse dip refines exactly the predicted blocks.
#
#   run_unit.sh <outdir> <serial exe> [<MPI exe> [<lane job id> [<cpu list>]]]
#
# Cases (deck decks/unit_dip.athinput; prediction predict.py, written before each run):
#   a1  ladder 0.9, 0.75, 0.6, hysteresis 0.1, three levels
#   a2  the same with <z4c_amr> max_level = 2 (the ladder cut)
#   a3  over-refined start (static level 1 over 48 root blocks): derefinement with hysteresis
#   a4  no dip (amplitude 0): nothing is flagged
#   a5  a1 on a mesh that allows two refined levels only (<mesh_refinement> num_levels = 3)
# With an MPI executable: a1 and a3 on 1 and 4 ranks (LANE from scratch/orch/alloc/current.env);
# the criterion's lines of 1 and 4 ranks, and of the serial executable, must be the same text.
# Writes <outdir>/RESULT. Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2; mpi=${3:-}; lane=${4:-}; export CPUS=${5:-}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
{ echo "run_unit $(date -Is) on $(hostname -s)"; echo "worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16)"; [[ -n $mpi ]] && echo "mpi $mpi $(sha256sum < "$mpi" | cut -c1-16)"; } > "$res"
geo=(--n 48 --nb 8 --box 0.0 6.0)
dip=(0.5 0.5 0.45 3.3 2.6)
python3 "$here/make_id.py" "$out/unit_dip.bin" --kind flat --n 48 --box 0.0 6.0 --dip "${dip[@]}" >> "$res"
python3 "$here/make_id.py" "$out/unit_nodip.bin" --kind flat --n 48 --box 0.0 6.0 --dip 0.0 0.5 0.45 3.3 2.6 >> "$res"
cat "$here/decks/unit_dip.athinput" <(grep -v '^#' "$here/decks/unit_dip_static.athinput") > "$out/unit_dip_static.athinput"
ok=1
case_pred() {  # <case> <predict args...>
  local c=$1; shift
  python3 "$here/predict.py" predict "$out/pred_$c.json" "${geo[@]}" --check 1 --interval 2 --cycles 12 "$@" > "$out/pred_$c.txt" || ok=0
  { echo "--- prediction $c"; cat "$out/pred_$c.txt"; } >> "$res"
}
case_run() {  # <case> <label> <exe> <deck> [athena args]   (NP, LANE from the environment)
  local c=$1 lab=$2 x=$3 deck=$4; shift 4
  "$here/run_case.sh" "$out/$lab" "$x" "$deck" "$@"; local rc=$?
  { echo "--- run $lab: exit $rc, $(grep -c '^Z4c_AMR lapse_ratio:' "$out/$lab/athena.log") checks, $(grep -E 'Elapsed|Maximum resident' "$out/$lab/time.txt" | tr -s ' \t' ' ' | paste -sd';')"
    python3 "$here/predict.py" compare "$out/pred_$c.json" "$out/$lab/athena.log"; } >> "$res" 2>&1 || ok=0
  [[ $rc -eq 0 ]] || ok=0
}
D=$here/decks/unit_dip.athinput
case_pred a1 --dip "${dip[@]}" --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4
case_run  a1 a1 "$exe" "$D" problem/id_file="$out/unit_dip.bin"
case_pred a2 --dip "${dip[@]}" --ladder 0.9 0.75 --hyst 0.1 --levels 4
case_run  a2 a2 "$exe" "$D" problem/id_file="$out/unit_dip.bin" z4c_amr/max_level=2
case_pred a3 --dip "${dip[@]}" --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4 --static 1 0.1 2.9 1.1 4.9 1.1 4.9
case_run  a3 a3 "$exe" "$out/unit_dip_static.athinput" problem/id_file="$out/unit_dip.bin"
case_pred a4 --dip 0.0 0.5 0.45 3.3 2.6 --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 4
case_run  a4 a4 "$exe" "$D" problem/id_file="$out/unit_nodip.bin"
case_pred a5 --dip "${dip[@]}" --ladder 0.9 0.75 0.6 --hyst 0.1 --levels 3
case_run  a5 a5 "$exe" "$D" problem/id_file="$out/unit_dip.bin" mesh_refinement/num_levels=3
if [[ -n $mpi ]]; then
  if [[ -z $lane ]]; then source "$wt/../../scratch/orch/alloc/current.env"; lane=${LANE_cpuint:?no processor lane}; fi
  export LANE=$lane
  for c in a1 a3; do
    deck=$D; [[ $c == a3 ]] && deck=$out/unit_dip_static.athinput
    NP=1 case_run $c ${c}_np1 "$mpi" "$deck" problem/id_file="$out/unit_dip.bin"
    NP=4 case_run $c ${c}_np4 "$mpi" "$deck" problem/id_file="$out/unit_dip.bin" mesh_refinement/max_nmb_per_rank=500
    for pair in "${c}_np1 ${c}_np4" "${c} ${c}_np1"; do
      set -- $pair
      if cmp -s <(grep '^Z4c_AMR lapse_ratio' "$out/$1/athena.log") <(grep '^Z4c_AMR lapse_ratio' "$out/$2/athena.log"); then
        echo "criterion lines of $1 and $2: identical text ($(grep -c '^Z4c_AMR lapse_ratio' "$out/$1/athena.log") lines)" >> "$res"
      else echo "criterion lines of $1 and $2: DIFFER" >> "$res"; ok=0; fi
    done
    for f in unit.z4c.hst; do
      if cmp -s "$out/${c}_np1/$f" "$out/${c}_np4/$f"; then echo "$f of ${c}_np1 and ${c}_np4: identical bytes" >> "$res"
      else echo "$f of ${c}_np1 and ${c}_np4: differ (history sums are reductions over the cells of a rank; not a clause)" >> "$res"; fi
    done
  done
fi
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$res"; else echo "VERDICT: FAILS" >> "$res"; fi
grep -E "^---|UNIT COMPARE|criterion lines|identical bytes|differ|VERDICT" "$res"
[[ $ok -eq 1 ]]
