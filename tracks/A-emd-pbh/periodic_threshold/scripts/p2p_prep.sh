#!/usr/bin/env bash
# Batch 49: the data of the card member P2p (P0's spherical peak at twice the particles per direction on P0's 64^3
# mesh, ppc 2 staggered so that a particle sits on the peak), its tracked ordering, and the processor smoke test with
# the t = 0 deposit comparison (smoke_p2p.sh). res_id.sh builds the same data again later (same inputs: the files
# must be identical; a reproducibility check).   p2p_prep.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
python -I "$HERE/make_peak_ic.py" --mu 0.3 --e 0.0 --p 0.0 --eps-i 1 --n 64 --ppc 2 --stagger yes --nfilter 2 \
    --compensate --out "$OUT/P2p_mu0.3" > "$OUT/P2p.log" 2>&1 || exit 1
python -I "$HERE/track_select.py" --data "$OUT/P2p_mu0.3" >> "$OUT/P2p.log" 2>&1 || exit 1
tail -n 8 "$OUT/P2p.log"
bash "$HERE/smoke_p2p.sh" "$OUT/smoke" "$OUT/P2p_mu0.3"
