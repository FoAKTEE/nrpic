#!/usr/bin/env bash
# Batch 42, core G2 item C2 (three-way convergence on ONE coupled set-up): the
# Oppenheimer-Snyder dust collapse of ladder row 2 (deck problems/os/os_amr.athinput,
# exact solution), first job. Writes the particle data of three lattices (nlat 16, 26,
# 41: N/4, N, 4N with N = 9328 of regression O), a card list c2_os.list and a processor
# smoke test of every line (two cycles each, release core-v0.9 processor build).
#   make_c2.sh <outdir>
# Lines (all to t = 25 M, the horizon forms near 16-20 M; restart output off):
#   n16, n26, n41   particle number at the deck's mesh (num_levels 8) and gauge
#   l7              N, one refinement level fewer (finest cells twice as large)
#   eta1            N, shift damping eta = 1 instead of 2 (gauge leg)
set -euo pipefail
OUT=$1
ROOT=/data/haiyangw/nrpic/wt/core
DECK=$ROOT/problems/os/os_amr.athinput
CPU=/data/haiyangw/nrpic/.work/build_cpu_v09/src/athena
export OMP_NUM_THREADS=1
mkdir -p "$OUT/ic"
for n in 16 26 41; do
  python3 "$ROOT/problems/ic/make_ic.py" os --nlat $n --sampler lattice \
      --lattice-surface-correction --prefix os_nlat$n --out "$OUT/ic" > "$OUT/ic/make_nlat$n.log" 2>&1
done
COMMON="time/tlim=25.0 particles/deposit_adaptive=false output2/dt=1.0e6"
ic() { echo "particles/particle_file=$OUT/ic/os_nlat$1.nrp problem/comp0_file=$OUT/ic/os_nlat$1.tab"; }
LIST=$OUT/c2_os.list
{
  echo "# C2 on the Oppenheimer-Snyder collapse, first job (batch 42); run directories are"
  echo "# are names under the card run's own directory (nrpic-run, launcher batch)."
  echo "n16 $DECK $COMMON $(ic 16)"
  echo "n26 $DECK $COMMON $(ic 26)"
  echo "n41 $DECK $COMMON $(ic 41)"
  echo "l7 $DECK $COMMON $(ic 26) mesh_refinement/num_levels=7"
  echo "eta1 $DECK $COMMON $(ic 26) z4c/shift_eta=1.0"
} > "$LIST"
# smoke test: every line two cycles on processors
grep -v '^#' "$LIST" | while read -r dir deck args; do
  name=$(basename "$dir")
  d=$OUT/smoke/$name; mkdir -p "$d"
  # shellcheck disable=SC2086
  "$CPU" -i "$deck" -d "$d" $args time/nlim=2 > "$d/athena.log" 2>&1
  echo "smoke $name exit $? $(grep -E 'cycle=' "$d/athena.log" | tail -1)"
  grep -h "particles\b.*read\|NRPIC: read" "$d/athena.log" | head -1
done
grep -h "N =\|particles" "$OUT"/ic/make_nlat*.log | head -6
exit 0
