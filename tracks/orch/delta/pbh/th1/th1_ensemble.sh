#!/bin/bash
# An ensemble of plain NR members (serial release processor build by default; ATHENA_EXE = the card build on a card), NPAR at a time,
# each reduced to mode coefficients (th1_reduce.py); the dumps are kept (registered run outputs are never deleted):
#   th1_ensemble.sh OUT NPAR DECK "SEED[:tag[:extra overrides,comma separated]] ..." [athena overrides...]
# A member directory is OUT/<tag or s<seed>>.  The script's status is the number of failed members.
set -u
HERE=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
EXE=${ATHENA_EXE:-/work/hdd/bfvt/hwang57/nrpic/.work/build_cpu_v13/src/athena}
PY=${TH1_PY:-/work/hdd/bfvt/hwang57/nrpic/.venv/bin/python3}
OUT=$1; NPAR=$2; DECK=$(realpath "$3"); MEMBERS=$4; shift 4
mkdir -p "$OUT"; OUT=$(realpath "$OUT")
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
ulimit -c 0
# Output budget (50 GB for TH-1). Dumps are no longer deleted after reduction, and a 128-cell dump is
# 65 MB: only the first card ensemble (P_max = 1e-3, plain seeds from 20270001) keeps the 30-dump cadence
# (8 GB); every other 128-cell ensemble writes 8 dumps (2.3 GB per 4 members). The last override wins.
CAD=()
if [[ $DECK == *_n128.athinput && " $* " != *" mesh/nx1="* ]]; then
  if ! [[ $DECK == *p1e-3_n128* && $MEMBERS == "20270001 "* ]]; then CAD=(scalar_field/dump_dt=0.8951225); fi
fi
one() {
  local spec=$1; shift
  local seed=${spec%%:*} rest=${spec#*:} tag extra
  if [[ $rest == "$spec" ]]; then tag=s$seed; extra=; else tag=${rest%%:*}; extra=${rest#*:}; [[ $extra == "$rest" ]] && extra=; fi
  local d=$OUT/$tag; mkdir -p "$d"
  local ov=("$@" job/rng_seed=$seed ${extra//,/ } ${CAD[@]+"${CAD[@]}"})
  local t0=$(date +%s)
  "$EXE" -i "$DECK" -d "$d" "${ov[@]}" > "$d/athena.log" 2>&1; local st=$?
  local t1=$(date +%s)
  echo "$tag seed=$seed exit=$st wall=$((t1-t0)) overrides: ${ov[*]}" > "$d/member.txt"
  if [[ $st -eq 0 ]]; then
    "$PY" "$HERE/th1_reduce.py" "$d" "$DECK" "${ov[@]}" ${TH1_REDUCE_FLAGS:-} > "$d/reduce.log" 2>&1 || st=90
  fi
  echo "$tag exit=$st wall=$((t1-t0)) reduce_wall=$(( $(date +%s) - t1 ))"
  return $st
}
fail=0; running=0
for m in $MEMBERS; do
  one "$m" "$@" & running=$((running+1))
  if (( running >= NPAR )); then wait -n || fail=$((fail+1)); running=$((running-1)); fi
done
while (( running > 0 )); do wait -n || fail=$((fail+1)); running=$((running-1)); done
echo "ensemble done, failed=$fail"
exit $fail
