#!/bin/bash
# Initial slices holding the WHOLE band (noise_sigma = 100, nlim = 0) of the 128^3 deck at P_max = 1e-2 for
# given seeds, serial processor build, one core each, all at once; then sign_check.py slice.
#   slice_run.sh OUTDIR STRATA_FULL_JSON SEED [SEED ...]
set -u
ulimit -c 0
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
ROOT=$(cd "$HERE/../../../../../.." && pwd)
EXE=${ATHENA_CPU:-/work/hdd/bfvt/hwang57/nrpic/.work/build_cpu_v13/src/athena}
OUT=$1; STRATA=$2; shift 2
cd "$ROOT" || exit 1
args=()
for s in "$@"; do
  d="$OUT/slice_$s"; mkdir -p "$d"
  "$EXE" -i tracks/orch/delta/pbh/m1/inputs/pbh_caseI_p1e-2_n128.athinput -d "$d" job/rng_seed=$s \
     time/nlim=0 scalar_field/noise_sigma=100.0 > "$d/athena.log" 2>&1 &
  args+=("$d=$s")
done
wait
for s in "$@"; do tail -n 2 "$OUT/slice_$s/athena.log"; ls "$OUT/slice_$s" | tr '\n' ' '; echo; done
.venv/bin/python "$HERE/sign_check.py" "$OUT" slice "$STRATA" "${args[@]}"
