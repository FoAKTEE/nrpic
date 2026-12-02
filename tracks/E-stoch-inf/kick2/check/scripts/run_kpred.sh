#!/bin/bash
# kick2/check part 2: the four variants of the U32TO predictor, one process each (2 threads each).
# usage: run_kpred.sh OUTDIR [TEND]
set -e
OUT=$1; TEND=${2:-5.5}
RUN=/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-211309-cf82fa8/U32TO
D=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p "$OUT"
for v in full formula nosrc nocoup; do
  python3 "$D/kpred.py" --run "$RUN" --out "$OUT" --variant $v --tend "$TEND" > "$OUT/kpred_$v.log" 2>&1 &
done
wait
