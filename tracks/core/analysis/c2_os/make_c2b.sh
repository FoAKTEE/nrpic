#!/usr/bin/env bash
# Batch 45, core G2 item C2, second job on the Oppenheimer-Snyder collapse (deck
# problems/os/os_amr.athinput), after the first job q0114 (run core-20261129-041101-63301bc,
# reader core-20261129-085040-37eeb02). Writes the particle data of the lattice nlat 33
# (about 2N, N = 9328), a card list c2_os2.list and a processor smoke test of every line
# (two cycles each, release core-v0.9 processor build).
#   make_c2b.sh <outdir>
# Lines (all to t = 25 M, restart output off, same card build as the first job):
#   n33     2N particles at the deck's mesh and gauge: with n26 (N) and n41 (4N) an N
#           sequence with ratio 2 (replaces n16, which stopped on the block limit)
#   l9      N, one refinement level more (finest cells halved): fine half of the mesh leg
#   l9eta1  N, one level more, shift damping eta = 1: does the drift of eta1 fall with
#           the mesh?
# The two lines with num_levels 9 get max_nmb_per_rank 1000 (the deck's 640 stopped n16;
# n26 ended with 456 blocks on 8 levels).
set -euo pipefail
OUT=$1
ROOT=/data/haiyangw/nrpic/wt/core
DECK=$ROOT/problems/os/os_amr.athinput
CPU=/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena
IC1=/data/haiyangw/nrpic/scratch/core/core-20261128-184444-353f6cf/ic
export OMP_NUM_THREADS=1
mkdir -p "$OUT/ic"
python3 "$ROOT/problems/ic/make_ic.py" os --nlat 33 --sampler lattice \
    --lattice-surface-correction --prefix os_nlat33 --out "$OUT/ic" > "$OUT/ic/make_nlat33.log" 2>&1
COMMON="time/tlim=25.0 particles/deposit_adaptive=false output2/dt=1.0e6"
L9="mesh_refinement/num_levels=9 mesh_refinement/max_nmb_per_rank=1000"
ic33="particles/particle_file=$OUT/ic/os_nlat33.nrp problem/comp0_file=$OUT/ic/os_nlat33.tab"
ic26="particles/particle_file=$IC1/os_nlat26.nrp problem/comp0_file=$IC1/os_nlat26.tab"
LIST=$OUT/c2_os2.list
{
  echo "# C2 on the Oppenheimer-Snyder collapse, second job (batch 45); run directories"
  echo "# are names under the card run's own directory (nrpic-run, launcher batch)."
  echo "n33 $DECK $COMMON $ic33"
  echo "l9 $DECK $COMMON $ic26 $L9"
  echo "l9eta1 $DECK $COMMON $ic26 $L9 z4c/shift_eta=1.0"
} > "$LIST"
# smoke test: every line two cycles on processors
grep -v '^#' "$LIST" | while read -r dir deck args; do
  name=$(basename "$dir")
  d=$OUT/smoke/$name; mkdir -p "$d"
  set +e
  # shellcheck disable=SC2086
  "$CPU" -i "$deck" -d "$d" $args time/nlim=2 > "$d/athena.log" 2>&1
  rc=$?
  set -e
  echo "smoke $name exit $rc $(grep -E 'cycle=' "$d/athena.log" | tail -1)"
  grep -h "NRPIC: read\|Total number of MeshBlocks" "$d/athena.log" | head -2
done
sha256sum "$IC1/os_nlat26.nrp" "$IC1/os_nlat26.tab" "$OUT/ic/os_nlat33.nrp" "$OUT/ic/os_nlat33.tab"
grep -h "N =\|particles" "$OUT"/ic/make_nlat33.log | head -4
exit 0
