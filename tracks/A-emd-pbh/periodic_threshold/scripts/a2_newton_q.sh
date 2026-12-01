#!/usr/bin/env bash
# N-q (periodic_threshold JOURNAL 2026-11-28 22:05 PST item 3 and 2026-12-01 04:55 PST): S1L-q's particles (mu = 0.075,
# e = 0.2; data A-20261128-003940-60a3521) in the Newtonian mode on the 128^3 Fourier mesh, as N-z128 for S1L:
# equal masses, Zel'dovich momenta (a2_newton_ic.py), release core-v0.10 serial processor build, to conformal time
# eta = 15 (a = 72.3, 41.8 t_H), snapshots every 0.1; then the first-crossing reader. Replaces the scaled Newtonian
# quarter crossing 28.7-29.8 t_H (8 x N-z128) by a measurement.   a2_newton_q.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
DECK=$HERE/../inputs/a2_newton.athinput
SRC=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-003940-60a3521/S_mu0.075/particles.nrp
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$HERE/a2_newton_ic.py" --src "$SRC" --out "$OUT/ic" || exit 1
rc=0
mkdir -p "$OUT/N-q128"
( cd "$OUT/N-q128" && /usr/bin/time -v "$EXE" -i "$DECK" particles/particle_file="$OUT/ic/N-z.nrp" \
    mesh/nx1=128 mesh/nx2=128 mesh/nx3=128 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 time/tlim=15.0 \
    > athena.log 2> time.log ) || rc=$?
tail -n 3 "$OUT/N-q128/athena.log"
python "$HERE/a2_crossing.py" --run "$OUT/N-q128" --out "$OUT/N-q128/a2" --clock newton --label "N-q128" \
  > "$OUT/N-q128/a2.log" 2>&1 || rc=$?
exit $rc
