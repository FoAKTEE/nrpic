#!/usr/bin/env bash
# Batch 60 (JOURNAL 2026-12-02T09:25Z, predictions OF56B and AD56B): offline readings of the 0.56
# member on mesh B (G3M16-56, q0132, run C-20261201-175551-8a611f0) at cc.00040.rst (370.000 M,
# about t_H + 100): the horizon finder on the converged angular grid (lmax 32) and one finer (36),
# with the start scan of batch 45 and trapped_tol 0.05, plus case a (the deck's in-run finder as it
# ran); and the ADM mass in shells from a mesh dump of the same file (adm_dump.sh, adm_shell.py).
#   of56b.sh OUTDIR
# Threaded processor build core-v0.10 (offline_grid.sh's default), the build of the series.
# Three one-thread finder cases at a time beside a three-thread dump: six cores.
set -euo pipefail
OUT=$1
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
B56=/data/haiyangw/nrpic/scratch/C-sidm/C-20261201-175551-8a611f0
echo "of56b start $(date -u)"
OMP_NUM_THREADS=1 OFF_PAR=3 bash "$H/offline_grid.sh" "$OUT/B370" "$B56" cc.00040.rst 370 64 "32 36" > "$OUT/log_B370.txt" 2>&1 &
OMP_NUM_THREADS=3 bash "$H/adm_dump.sh" "$OUT/admB56" "$B56" 64 cc.00040.rst:370 > "$OUT/log_admB56.txt" 2>&1 &
wait
for f in "$OUT"/log_*.txt; do echo "=== $f"; cat "$f"; done
echo "of56b end $(date -u)"
