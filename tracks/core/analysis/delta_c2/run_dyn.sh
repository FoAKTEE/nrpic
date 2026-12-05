#!/usr/bin/env bash
# Dynamic test (b) and restart (c) of source item C2 (decks/dyn_dip.athinput), MPI executable.
#
#   run_dyn.sh <outdir> <MPI exe> <stage> <lane job id> <cpu list> [<dir that holds A>]
#
# UA  U (uniform root mesh, the criterion only records the ratio: z4c_amr/max_level=0) on the
#     first 2 cores of the list and A (the ladder) on the rest, side by side.
# S   the static-level equivalent of A: static levels over the boxes that hold A's final levels
#     (make_static.py reads A's log), <z4c_amr> method = trivial, on all cores of the list.
# R   restart of A from its restart file number RFILE (default 2, t = 0.4) on the cores of the
#     list (one rank per core), to RTLIM if given (else to the end), with room for RNMB
#     MeshBlocks per rank (default 150).
# Then dyn_analyse.py on what exists (U, A from <dir that holds A> for S and R).
# Writes <outdir>/RESULT.  Removes nothing.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); exe=$2; stage=$3; export LANE=$4; cpus=$5; adir=${6:-$out}
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
res=$out/RESULT
ncpu=$(tr ',' '\n' <<< "$cpus" | wc -l)
{ echo "run_dyn $stage $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD) ($(git -C "$wt" status --porcelain | wc -l) uncommitted paths)"
  echo "exe $exe $(sha256sum < "$exe" | cut -c1-16); cores $cpus; A in $adir"; } >> "$res"
D=$here/decks/dyn_dip.athinput
dip=(0.25 6.0 30.9 38.7 33.6)
note() { echo "--- $1: exit $2, $(grep -c '^Z4c_AMR lapse_ratio:' "$out/$1/athena.log") checks, $(grep -E 'Elapsed' "$out/$1/time.txt" | tr -s ' \t' ' ')" >> "$res"; }
if [[ $stage == UA ]]; then
  id=$out/dyn_dip.bin
  python3 "$here/make_id.py" "$id" --kind kasner --n 48 --box 0.0 72.0 --dip "${dip[@]}" >> "$res"
  NP=2 CPUS=$(cut -d, -f1-2 <<< "$cpus") "$here/run_case.sh" "$out/U" "$exe" "$D" problem/id_file="$id" z4c_amr/max_level=0 mesh_refinement/max_nmb_per_rank=120 & pu=$!
  NP=$((ncpu-2)) CPUS=$(cut -d, -f3- <<< "$cpus") "$here/run_case.sh" "$out/A" "$exe" "$D" problem/id_file="$id" mesh_refinement/max_nmb_per_rank=150 & pa=$!
  wait $pu; note U $?; wait $pa; note A $?
fi
if [[ $stage == S ]]; then
  { cat "$D"; python3 "$here/make_static.py" "$adir/A/athena.log" --n 48 --nb 8 --box 0.0 72.0; } > "$out/dyn_static.athinput"
  NP=$ncpu CPUS=$cpus "$here/run_case.sh" "$out/S" "$exe" "$out/dyn_static.athinput" problem/id_file="$adir/dyn_dip.bin" \
      mesh_refinement/refinement=static z4c_amr/method=trivial mesh_refinement/max_nmb_per_rank=150
  echo "--- S: exit $?, $(grep -E 'Elapsed' "$out/S/time.txt" | tr -s ' \t' ' ')" >> "$res"
  grep -h "Total number of MeshBlocks\|Physical level" "$out/S/athena.log" | head -8 >> "$res"
fi
if [[ $stage == R ]]; then
  rst=$(printf '%s/A/rst/dyn.%05d.rst' "$adir" "${RFILE:-2}")
  ls -l "$rst"* >> "$res" 2>&1
  extra=(mesh_refinement/max_nmb_per_rank="${RNMB:-150}"); [[ -n ${RTLIM:-} ]] && extra+=(time/tlim="$RTLIM")
  echo "restart on $ncpu rank(s) with ${extra[*]}" >> "$res"
  RST=$rst NP=$ncpu CPUS=$cpus "$here/run_case.sh" "$out/R" "$exe" unused "${extra[@]}"; note R $?
fi
python3 "$here/dyn_analyse.py" "$out" --adir "$adir" --dip "${dip[@]}" >> "$res" 2>&1
tail -n 80 "$res"
