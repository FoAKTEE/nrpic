#!/usr/bin/env bash
# Test FV (batch 56; JOURNAL 2026-12-02T05:50Z): the finder with the settings of the G3 decks on a known
# horizon (Track D's vacuum unit-mass punctures, read-only) on an M/16 level (V-1L16) and on M/8 (V-1L),
# one cycle from each restart file at 200 M, threaded core-v0.10 processor build.
#   fv_test.sh OUTDIR
set -euo pipefail
OUT=$1
H=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
D=/data/haiyangw/nrpic/scratch/D-bh-dress
V16=$D/D-20261121-203151-37e7b2d; V8=$D/D-20261121-203124-a34cf1f
G3="fastflow/flow=shear fastflow/mass_tol_0=1.0e-5 fastflow/polish_iterations_0=100 fastflow/flow_iterations_0=400 fastflow/diagnostics=true fastflow/start_time_0=0 fastflow/stop_time_0=1.0e4 time/nlim=-1 time/tlim=200.001"
export OMP_NUM_THREADS=1 OFF_NOA=1
echo "fv_test start $(date -u)"
OFF_EXTRA="$G3" OFF_PAR=3 bash "$H/offline_grid.sh" "$OUT/V16" "$V16" v1l16.00006.rst 200 64 "8 16 32" > "$OUT/log_V16.txt" 2>&1 &
OFF_EXTRA="$G3" OFF_PAR=1 bash "$H/offline_grid.sh" "$OUT/V8" "$V8" v1l.00005.rst 200 32 "32" > "$OUT/log_V8.txt" 2>&1 &
wait
for f in "$OUT"/log_*.txt; do echo "=== $f"; cat "$f"; done
echo "fv_test end $(date -u)"
