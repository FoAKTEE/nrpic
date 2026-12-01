#!/usr/bin/env bash
# Spherical pair of condition (c) (DERIVATION_C.md step 6; predictions periodic_threshold JOURNAL 2026-12-01 04:52 PST):
# (1) P0L's first crossing from its existing snapshots (A-20261122-235305-4ea0aa5: spherical peak mu = 0.3, release
#     v0.6, one segment, never continued) with the shift-invariant reader a2_invariant.py;
# (2) N-P0, the Newtonian control of P0's own particles (equal masses, Zel'dovich momenta; a2_newton_ic.py) on the
#     128^3 Fourier mesh, release v0.10 serial processor build, to eta = 8.5, and the crossing reader on it.
#   p0_pair.sh <outdir>
set -uo pipefail
OUT=$1
HERE=$(cd "$(dirname "$0")" && pwd)
EXE=/data/haiyangw/nrpic/.work/build_cpu_v10/src/athena
DECK=$HERE/../inputs/a2_newton.athinput
P0L=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261122-235305-4ea0aa5
SRC=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3/particles_track.nrp
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
rc=0
python "$HERE/a2_invariant.py" --run "$P0L" --out "$OUT/P0L_inv" --label P0L --reference 3.79 --band 3.4 4.2 \
  > "$OUT/P0L_inv.log" 2>&1 || rc=$?
tail -n 15 "$OUT/P0L_inv.log"
python "$HERE/a2_newton_ic.py" --src "$SRC" --out "$OUT/ic" || exit 1
mkdir -p "$OUT/N-P0"
( cd "$OUT/N-P0" && /usr/bin/time -v "$EXE" -i "$DECK" particles/particle_file="$OUT/ic/N-z.nrp" \
    mesh/nx1=128 mesh/nx2=128 mesh/nx3=128 meshblock/nx1=32 meshblock/nx2=32 meshblock/nx3=32 time/tlim=8.5 \
    > athena.log 2> time.log ) || rc=$?
tail -n 3 "$OUT/N-P0/athena.log"
python "$HERE/a2_crossing.py" --run "$OUT/N-P0" --out "$OUT/N-P0/a2" --clock newton --label "N-P0" \
  > "$OUT/N-P0/a2.log" 2>&1 || rc=$?
tail -n 15 "$OUT/N-P0/a2.log"
exit $rc
