#!/usr/bin/env bash
# Batch 49 (decision 0061 item 7; CHECK.md 2.6; predictions periodic_threshold JOURNAL 2026-12-01 09:22 PST):
# the Newtonian control of P0's spherical peak at higher resolution or in a larger box, release core-v0.10 threaded
# processor build, Fourier Poisson (a2_newton.athinput), to eta = 7.0 (N-P0 crossed in eta (6.3, 6.4]), and the
# crossing reader a2_crossing.py.
#   res_newton.sh N2 <outdir> <particles.nrp of ID2>   twice the particles per direction (128^3) and twice the mesh (256^3)
#   res_newton.sh NB <outdir>                           box 40 at P0's lattice spacing (128^3 particles, 256^3 mesh)
set -uo pipefail
MODE=$1; OUT=$2
HERE=$(cd "$(dirname "$0")" && pwd)
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp
DECK=$HERE/../inputs/a2_newton.athinput
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-2} OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_PROC_BIND=false
rc=0
NPART=128; MESH=256; TLIM=7.0
case $MODE in
  N2) SRC=$3; BOX=20; BAND="3.85 4.35" ;;
  # batch 56 (periodic_threshold JOURNAL 2026-12-01, lead of batch 56): the two halves of N2 separately.
  NP) SRC=$3; BOX=20; MESH=128; BAND="3.95 4.45" ;;   # ID2's 128^3 particles on N-P0's 128^3 mesh (particles only)
  NM) SRC=$3; BOX=20; NPART=64; BAND="4.60 5.10" ;;   # P0's 64^3 particles on a 256^3 mesh (mesh only)
  # batch 62 (periodic_threshold JOURNAL 2026-12-02 03:02 PST): the Newtonian twins of the root-capped GR deposit.
  N64) SRC=$3; BOX=20; NPART=64; MESH=64; TLIM=8.0; BAND="5.40 6.70" ;;    # P0's 64^3 particles on a 64^3 mesh (h_m = h_p = h_root)
  NP64) SRC=$3; BOX=20; MESH=64; TLIM=8.0; BAND="5.40 6.70" ;;             # ID2's 128^3 particles on a 64^3 mesh (P2p's twin)
  NB) BOX=40; BAND="4.80 5.10"
      OPENBLAS_NUM_THREADS=$OMP_NUM_THREADS python -I "$HERE/make_peak_ic.py" --mu 0.3 --e 0.0 --p 0.0 --eps-i 1 \
          --boxk 40 --n 128 --nfilter 2 --compensate --out "$OUT/NB_data" > "$OUT/NB_data.log" 2>&1 || exit 1
      tail -n 5 "$OUT/NB_data.log"
      SRC=$OUT/NB_data/particles.nrp ;;
  *) echo "mode N2, NB, NP, NM, N64 or NP64" >&2; exit 2 ;;
esac
H=$(python -I -c "print($BOX/2)")
python "$HERE/a2_newton_ic.py" --src "$SRC" --out "$OUT/ic" --box "$BOX" --n "$NPART" || exit 1
mkdir -p "$OUT/$MODE"
( cd "$OUT/$MODE" && /usr/bin/time -v "$EXE" -i "$DECK" particles/particle_file="$OUT/ic/N-z.nrp" \
    mesh/nx1=$MESH mesh/nx2=$MESH mesh/nx3=$MESH meshblock/nx1=$((MESH/4)) meshblock/nx2=$((MESH/4)) meshblock/nx3=$((MESH/4)) \
    mesh/x1min=-$H mesh/x1max=$H mesh/x2min=-$H mesh/x2max=$H mesh/x3min=-$H mesh/x3max=$H time/tlim=$TLIM \
    > athena.log 2> time.log ) || rc=$?
tail -n 3 "$OUT/$MODE/athena.log"
python "$HERE/a2_crossing.py" --run "$OUT/$MODE" --out "$OUT/$MODE/a2" --clock newton --label "$MODE" \
  --box "$BOX" --n "$NPART" --reference 3.716 --band $BAND > "$OUT/$MODE/a2.log" 2>&1 || rc=$?
tail -n 15 "$OUT/$MODE/a2.log"
exit $rc
