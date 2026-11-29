#!/usr/bin/env bash
# Offline horizon search on restart files of G3A-60 (batch 45; JOURNAL 2026-11-29T09:10Z, O.1-O.6;
# ruling 0056 item 4). Each case continues one restart file for one cycle with the processor build
# of core-v0.9 and the finder searching every cycle; no restart file is written.
#   offline_finder.sh OUTDIR RUNDIR
set -euo pipefail
OUT=$1; RUN=$2
EXE=${OFF_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp}
export OMP_NUM_THREADS=${OMP_NUM_THREADS:-3} OMP_PROC_BIND=false
SCAN="fastflow/ah_found_a0_0=false fastflow/start_scan_0=24 fastflow/start_scan_rmin_0=0.1 fastflow/start_scan_rmax_0=4.0 fastflow/verbose=true"
# case  restart-file  time  extra parameters; OFF_SET=angular: the follow-up of O.7 (JOURNAL 2026-11-29T09:03Z)
if [[ "${OFF_SET:-first}" == angular ]]; then CASES=(
  "e340 cc.00040.rst 340 $SCAN fastflow/trapped_tol_0=0.05 fastflow/ntheta=13 fastflow/lmax=12"
  "f340 cc.00040.rst 340 $SCAN fastflow/trapped_tol_0=0.05 fastflow/ntheta=17 fastflow/lmax=16"
); else CASES=(
  "a340 cc.00040.rst 340"
  "b340 cc.00040.rst 340 $SCAN fastflow/trapped_tol_0=0.05"
  "c340 cc.00040.rst 340 $SCAN fastflow/trapped_tol_0=0.01"
  "d340 cc.00040.rst 340 $SCAN fastflow/trapped_tol_0=0.05 fastflow/ntheta=9 fastflow/lmax=8"
  "b230 cc.00027.rst 230 $SCAN fastflow/trapped_tol_0=0.05"
  "b240 cc.00029.rst 240 $SCAN fastflow/trapped_tol_0=0.05"
  "b600 cc.00070.rst 600 $SCAN fastflow/trapped_tol_0=0.05"
); fi
run_case() {
  local name=$1 rst=$2 t=$3; shift 3
  local n=$(( t * 32 + 1 ))
  mkdir -p "$OUT/$name"
  ( cd "$OUT/$name" && "$EXE" -r "$RUN/rst/$rst" -d "$OUT/$name" time/nlim=$n time/tlim=$((t + 1)) \
      output2/dt=1e9 fastflow/find_every=1 "$@" > athena.log 2>&1; echo "$name rc=$?" )
}
# two cases at a time, three threads each (six cores)
i=0
for c in "${CASES[@]}"; do
  run_case $c &
  i=$((i + 1))
  if (( i % 2 == 0 )); then wait; fi
done
wait
for c in "${CASES[@]}"; do
  set -- $c
  echo "== $1"; grep -E "added on restart|cycle=|Terminating" "$OUT/$1/athena.log" | head -12 || true
  tail -2 "$OUT/$1/cc.horizon_status_0.txt" 2>/dev/null || echo "no status file"
done
