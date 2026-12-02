#!/bin/bash
# Gap G-A (JOURNAL entry 1): one pass of repro/figs' dumppass.py (unchanged, Kt version 2) over every
# dump of the level-2 256^3 runs AL2S (original 0-15 + continuation 16-17) and AL2U (0-20).
# Labels in the output: AL2S, AL2Sc, AL2U (one npz per dump). Run inside nrpic-run.
set -eu
OUT="${NRPIC_RUN_DIR:?run inside nrpic-run}"
WT=/data/haiyangw/nrpic/wt/E-stoch-inf
DP=$WT/tracks/E-stoch-inf/repro/figs/figures/dumppass.py
S=/data/haiyangw/nrpic/scratch/E-stoch-inf
W=${PASS_WORKERS:-2}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sha256sum "$DP" > "$OUT/inputs.sha256"
python3 "$DP" --run $S/E-20261123-152119-38957ba --base sr256_l2 --label AL2S --out "$OUT" \
  --workers "$W" --fft-workers 1
python3 "$DP" --run $S/E-20261124-131359-49afe29 --base sr256_l2 --label AL2Sc --out "$OUT" \
  --workers "$W" --fft-workers 1
python3 "$DP" --run $S/E-20261123-153146-d965002 --base usr256_l2 --label AL2U --out "$OUT" \
  --workers "$W" --fft-workers 1
echo "pass done"
