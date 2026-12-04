#!/bin/bash
# Homogeneous runs of the M1 decks with the release processor build (prediction P-M1-3):
#   bg_run.sh OUTDIR [amps...]      (run from anywhere; one core per run, up to MAXJ at once)
# Each 128^3 deck is run on a 16^3 mesh with noise_mode_scale = 0 at the time step of the 128^3 deck
# (cfl 0.25 x 16/128) and of the 256^3 deck (cfl 0.25 x 16/256): the homogeneous background of the code
# in the deck's table. Output: OUTDIR/p<amp>_dt<N>/pbh.sf.hst.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$HERE/../../../../../.." && pwd)
EXE=${ATHENA_CPU:-/work/hdd/bfvt/hwang57/nrpic/.work/build_cpu_v13/src/athena}
OUT=$1; shift
AMPS=${*:-1e-3 2e-3 5e-3 1e-2}
MAXJ=${MAXJ:-8}
mkdir -p "$OUT"
cd "$ROOT" || exit 1
sha256sum "$EXE" > "$OUT/exe.sha256"
fail=0
pids=()
for a in $AMPS; do
  for n in 128 256; do
    d="$OUT/p${a}_dt${n}"
    mkdir -p "$d"
    cfl=$(python3 -c "print(0.25*16/$n)")
    "$EXE" -i tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p${a}_n128.athinput -d "$d" \
      mesh/nx1=16 mesh/nx2=16 mesh/nx3=16 meshblock/nx1=16 meshblock/nx2=16 meshblock/nx3=16 \
      time/cfl_number=$cfl scalar_field/noise_nmax2=16 scalar_field/noise_mode_scale=0.0 \
      scalar_field/dump_dt=-1.0 scalar_field/hist_dcycle=1 > "$d/athena.log" 2>&1 &
    pids+=($!)
    while [ "$(jobs -rp | wc -l)" -ge "$MAXJ" ]; do sleep 1; done
  done
done
for p in "${pids[@]}"; do wait "$p" || fail=1; done
for a in $AMPS; do for n in 128 256; do
  d="$OUT/p${a}_dt${n}"; echo "$d: $(tail -n 3 "$d/athena.log" | tr '\n' ' ')"; done; done
exit $fail
