#!/usr/bin/env bash
# Batch 49 (decision 0061 item 7; CHECK.md 2.6 test (ii); predictions periodic_threshold JOURNAL 2026-12-01 09:22 PST):
# initial data of P0's spherical peak (mu = 0.3, e = p = 0, eps_i = 1, CIC, two binomial passes, compensation)
#   ID2: at twice the mesh (n = 128: psi on 128^3, 128^3 particles), no evolution;
#   P2p: at twice the particles per direction on P0's 64^3 mesh (ppc 2, staggered so that a particle sits on the
#        peak), the data of the card member P2p;
# the tracked-particle ordering of both (track_select.py), and the exact LTB crunch of every tracked shell of P0, ID2
# and P2p from the slice (id_slice.py, the slice part of the checker's p0l_check.py).
#   res_id.sh <outdir>
set -euo pipefail
OUT=$1
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=${OMP_NUM_THREADS:-2} MKL_NUM_THREADS=${OMP_NUM_THREADS:-2}
P0=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3
python -I "$HERE/make_peak_ic.py" --mu 0.3 --e 0.0 --p 0.0 --eps-i 1 --n 128 --nfilter 2 --compensate \
    --out "$OUT/ID2_mu0.3" > "$OUT/ID2.log" 2>&1
python -I "$HERE/track_select.py" --data "$OUT/ID2_mu0.3" >> "$OUT/ID2.log" 2>&1
tail -n 6 "$OUT/ID2.log"
python -I "$HERE/make_peak_ic.py" --mu 0.3 --e 0.0 --p 0.0 --eps-i 1 --n 64 --ppc 2 --stagger yes --nfilter 2 \
    --compensate --out "$OUT/P2p_mu0.3" > "$OUT/P2p.log" 2>&1
python -I "$HERE/track_select.py" --data "$OUT/P2p_mu0.3" >> "$OUT/P2p.log" 2>&1
tail -n 6 "$OUT/P2p.log"
python "$HERE/id_slice.py" --id "P0=$P0" --id "ID2=$OUT/ID2_mu0.3" --id "P2p=$OUT/P2p_mu0.3" --out "$OUT/slice" \
    2>&1 | tee "$OUT/slice.log"
