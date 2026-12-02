#!/usr/bin/env bash
# Test FM, the scan part, repeated (batch 56): the first run C-20261202-054027-d9e087b refused the
# scan cases at start-up ("<fastflow> polish_iterations_0 must be at least 0 and below
# flow_iterations_0 (1)"). Same cases with flow_iterations_0 = 2 and polish_iterations_0 = 0 (the scan
# is printed before the flow; the flow readings are those of OA.2 and OB.7).
#   fm_scan.sh OUTDIR
set -euo pipefail
OUT=$1
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
S=/data/haiyangw/nrpic/scratch/C-sidm
A=$S/C-20261128-155317-6cf328f; B=$S/C-20261129-140759-a5946b3
FINE="fastflow/ah_found_a0_0=false fastflow/start_scan_0=48 fastflow/start_scan_rmin_0=1.1 fastflow/start_scan_rmax_0=1.8 fastflow/verbose=true"
EXTRA="fastflow/flow_iterations_0=2 fastflow/polish_iterations_0=0"
export OMP_NUM_THREADS=1 OFF_NOA=1
echo "fm_scan start $(date -u)"
OFF_SCAN="$FINE" OFF_EXTRA="$EXTRA" bash "$H/offline_grid.sh" "$OUT/A340" "$A" cc.00040.rst 340 32 "16 32" > "$OUT/log_A340.txt" 2>&1 &
OFF_SCAN="$FINE" OFF_EXTRA="$EXTRA" bash "$H/offline_grid.sh" "$OUT/B290" "$B" cc.00031.rst 290 64 "16 32" > "$OUT/log_B290.txt" 2>&1 &
OFF_SCAN="$FINE" OFF_EXTRA="$EXTRA" OFF_PAR=1 bash "$H/offline_grid.sh" "$OUT/B340" "$B" cc.00037.rst 340 64 "32" > "$OUT/log_B340.txt" 2>&1 &
wait
for f in "$OUT"/log_*.txt; do echo "=== $f"; cat "$f"; done
echo "fm_scan end $(date -u)"
