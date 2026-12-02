#!/usr/bin/env bash
# Batch 56: reader of RR1 (q0124 + q0138, run A-20261201-123639-06316f0, S1L-F again on core-v0.10, to t = 205);
# predictions periodic_threshold JOURNAL 2026-12-01 04:35 PST, RR1 (i)-(iv).
#   (i)-(iii): f_read.py on the run (found rows only from horizon_status_0.txt; region ratio outside the horizon)
#   (iv): the deck's search rule on the restart file at t = 180.004 (peak.00007.rst) continued one cycle on the
#         release v0.10 threaded processor build, on the deck grid (16, 8) and on (17, 16) and (32, 16).
#   rr1_read.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
RUN=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-123639-06316f0
REF=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261123-025907-97bab8d
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
rc=0
python "$HERE/f_read.py" --run "$RUN" --ref "$REF" --out "$OUT/f_read" > "$OUT/f_read.log" 2>&1 || rc=$?
tail -n 30 "$OUT/f_read.log"
for g in 16:8 17:16 32:16; do
  python "$HERE/finder_probe_box.py" --exe "$EXE" --out "$OUT/grid_${g/:/_}" --set RR1 --flow shear --grid "$g" \
    --threads "${THREADS:-3}" --jobs 1 "$RUN/rst/peak.00007.rst" > "$OUT/grid_${g/:/_}.log" 2>&1 || rc=$?
  tail -n 12 "$OUT/grid_${g/:/_}.log"
done
exit $rc
