#!/usr/bin/env bash
# Initial data of the MPI-reduction tests (tracks/core/JOURNAL-delta-gauge.md).
#
#   make_data.sh <outdir>
#
# g32.nrcosmo2       bench profile G (Ning), zeta = 0.8 exp(-r^2/r_m^2), r_m = 10, box 92, 32^3, eps 0.1
#                    (bench/scripts/make_bench_data.py; g32.json holds the printed record and "hubble")
# g32_off.nrcosmo2   the same moved by (5, 11, 3) cells (roll_data.py): the peak off the corner that all
#                    eight MeshBlocks of 16^3 share
# lat/particles.nrp  dust lattice of problems/cosmo_amr/flrw_tracker.athinput (24^3, one per cell, box
#                    [-3, 3)) with position noise 0.01 and velocity noise 0.001 (cosmo/ic/make_lattice.py)
set -uo pipefail
ulimit -c 0
out=${1:?outdir}
S=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
WT=$(cd "$S/../../../../.." && pwd)
PY=/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3
mkdir -p "$out/lat"
"$PY" "$WT/tracks/orch/delta/pbh/bench/scripts/make_bench_data.py" "$out/g32.nrcosmo2" --profile G --amp 0.8 \
    --n 32 --rm 10 --box 92 --eps 0.1 --workers 4 > "$out/g32.json" || exit 1
cat "$out/g32.json"
"$PY" "$S/roll_data.py" "$out/g32.nrcosmo2" "$out/g32_off.nrcosmo2" 5 11 3 || exit 1
(cd "$WT/cosmo/ic" && "$PY" make_lattice.py --n 24 --ppc 1 --L 6 --xmin -3 --noise-x 0.01 --noise-u 0.001 \
    --out "$out/lat") > "$out/lat/make_lattice.txt" 2>&1 || exit 1
ls -la "$out" "$out/lat"
sha256sum "$out"/*.nrcosmo2 "$out"/lat/*
