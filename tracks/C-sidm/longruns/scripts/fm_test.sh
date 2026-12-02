#!/usr/bin/env bash
# Test FM (batch 56; JOURNAL 2026-12-02T05:40Z): does the 0.036 by which mesh B's horizon reads below
# mesh A's belong to the finder's flow or to the slice? The finder's start scan reads round coordinate
# spheres (area, mean expansion) without the flow; a fine scan (48 spheres, 1.1-1.8 M, log spaced) at
# lmax 16 and 32 with flow_iterations 1 on A 340 M, B 290 M, B 340 M; the ADM mass in shells on B at
# 290 M (adm_dump.sh); mesh C (OC) at 340 and 600 M with the scan of batch 45 and 400 iterations.
#   fm_test.sh OUTDIR
# Six one-thread cases at a time (the restart read dominates); then C and the ADM dump.
set -euo pipefail
OUT=$1
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
S=/data/haiyangw/nrpic/scratch/C-sidm
A=$S/C-20261128-155317-6cf328f; B=$S/C-20261129-140759-a5946b3; C=$S/C-20261129-104548-586c485
FINE="fastflow/ah_found_a0_0=false fastflow/start_scan_0=48 fastflow/start_scan_rmin_0=1.1 fastflow/start_scan_rmax_0=1.8 fastflow/verbose=true"
export OMP_NUM_THREADS=1 OFF_NOA=1
echo "fm_test start $(date -u)"
OFF_SCAN="$FINE" OFF_EXTRA="fastflow/flow_iterations_0=1" bash "$H/offline_grid.sh" "$OUT/A340" "$A" cc.00040.rst 340 32 "16 32" > "$OUT/log_A340.txt" 2>&1 &
OFF_SCAN="$FINE" OFF_EXTRA="fastflow/flow_iterations_0=1" bash "$H/offline_grid.sh" "$OUT/B290" "$B" cc.00031.rst 290 64 "16 32" > "$OUT/log_B290.txt" 2>&1 &
OFF_SCAN="$FINE" OFF_EXTRA="fastflow/flow_iterations_0=1" OFF_PAR=1 bash "$H/offline_grid.sh" "$OUT/B340" "$B" cc.00037.rst 340 64 "32" > "$OUT/log_B340.txt" 2>&1 &
OFF_NOA=0 OFF_PAR=1 bash "$H/offline_grid.sh" "$OUT/C340" "$C" cc.00034.rst 340 16 "32" > "$OUT/log_C340.txt" 2>&1 &
wait
echo "fm_test scans done $(date -u)"
OFF_NOA=0 bash "$H/offline_grid.sh" "$OUT/C600" "$C" cc.00061.rst 600 16 "32" > "$OUT/log_C600.txt" 2>&1 &
OMP_NUM_THREADS=3 bash "$H/adm_dump.sh" "$OUT/admB" "$B" 64 cc.00031.rst:290 > "$OUT/log_admB.txt" 2>&1 &
wait
for f in "$OUT"/log_*.txt; do echo "=== $f"; cat "$f"; done
echo "fm_test end $(date -u)"
