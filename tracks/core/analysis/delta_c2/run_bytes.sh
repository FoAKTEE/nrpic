#!/usr/bin/env bash
# Byte regression of source item C2: with the option absent the serial executable of this
# branch writes the bytes of release core-v0.14 (.work/build_cpu_v14 of the main checkout).
#
#   run_bytes.sh <outdir> <release exe> <new exe>
#
# Decks: problems/tests/adm_mass_puncture.athinput as it stands (Z4c_AMR constructed, no
# adaptive mesh); problems/puncture/by_eta.athinput for 32 cycles (adaptive mesh,
# <z4c_amr> method = tracker); the same with z4c_amr/method=chi; both with room for 640
# MeshBlocks instead of the 2048 of the deck (34 GB of memory otherwise).  Each through
# tracks/orch/delta/compare_deck.sh. Writes <outdir>/RESULT.
set -uo pipefail
out=$(mkdir -p "$1" && cd "$1" && pwd); ref=$2; new=$3
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
wt=$(cd "$here/../../../.." && pwd)
ulimit -c 0
cmpd=$wt/tracks/orch/delta/compare_deck.sh
{ echo "run_bytes $(date -Is) on $(hostname -s); worktree $wt at $(git -C "$wt" rev-parse HEAD)"
  echo "ref $ref $(sha256sum < "$ref" | cut -c1-16)"; echo "new $new $(sha256sum < "$new" | cut -c1-16)"; } > "$out/RESULT"
ok=1
"$cmpd" "$out/adm" "$ref" "$new" "$wt/problems/tests" adm_mass_puncture.athinput > "$out/adm.txt" 2>&1 &
"$cmpd" "$out/bye_tracker" "$ref" "$new" "$wt/problems/puncture" by_eta.athinput time/nlim=32 mesh_refinement/max_nmb_per_rank=640 > "$out/bye_tracker.txt" 2>&1 &
"$cmpd" "$out/bye_chi" "$ref" "$new" "$wt/problems/puncture" by_eta.athinput time/nlim=32 mesh_refinement/max_nmb_per_rank=640 z4c_amr/method=chi > "$out/bye_chi.txt" 2>&1 &
wait
for c in adm bye_tracker bye_chi; do
  { echo "--- $c"; cat "$out/$c/RESULT"; grep -h "MeshBlocks\|nmb\|Number of MeshBlocks" "$out/$c/new.log" | tail -2; } >> "$out/RESULT"
  grep -q "VERDICT: HOLDS" "$out/$c/RESULT" || ok=0
done
n=$(grep -c "^identical" "$out/RESULT"); d=$(grep -c "^DIFFERS" "$out/RESULT")
echo "total: $n files identical, $d differ" >> "$out/RESULT"
if [[ $ok -eq 1 ]]; then echo "VERDICT: HOLDS" >> "$out/RESULT"; else echo "VERDICT: FAILS" >> "$out/RESULT"; fi
tail -n 3 "$out/RESULT"
[[ $ok -eq 1 ]]
