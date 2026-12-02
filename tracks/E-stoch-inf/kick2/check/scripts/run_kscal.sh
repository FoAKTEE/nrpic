#!/bin/bash
# kick2/check part 3: scalar pair predictor, variants full, nosrc, nocoup (one after the other, one core).
# usage: run_kscal.sh RUNS32_DIR OUTDIR
set -e
R=$1; OUT=$2
D=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for v in full nosrc nocoup; do
  python3 "$D/kscal.py" --plus "$R/SRp" --minus "$R/SRm" --out "$OUT" --variant $v > "$OUT/kscal_$v.log" 2>&1
done
