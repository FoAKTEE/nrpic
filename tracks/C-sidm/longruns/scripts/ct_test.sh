#!/usr/bin/env bash
# Test CT (batch 60; predictions CT.a-CT.c, JOURNAL 2026-12-02T09:52Z): the deposited source and the
# constraints at t = 0 of the 0.56 member on mesh A and mesh B, from their t = 0 restart files,
# one cycle on the threaded core-v0.10 processor build with a double-precision dump of tmunu and con.
#   ct_test.sh OUTDIR [THREADS]   (threads per case, 3 when absent; 1 when the load is above 110)
set -euo pipefail
OUT=$1; TH=${2:-3}
EXE=${CT_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp}
export OMP_NUM_THREADS=$TH OMP_PROC_BIND=false
S=/data/haiyangw/nrpic/scratch/C-sidm
echo "ct_test start $(date -u); exe $EXE ($(sha256sum "$EXE" | cut -c1-12))"
run() {  # name rundir cycles_per_M
  local d="$OUT/$1"; mkdir -p "$d"
  ( cd "$d" && "$EXE" -r "$2/rst/cc.00000.rst" -d "$d" time/nlim=1 time/tlim=1 output2/dt=1e9 \
      fastflow/find_every=100000000 output9/file_type=bin output9/variable=tmunu output9/dcycle=1 \
      output9/double_precision=true output8/file_type=bin output8/variable=con output8/dcycle=1 \
      output8/double_precision=true > athena.log 2>&1; echo "$1 rc=$?" )
}
run A "$S/C-20261128-140309-671b7ff" 32 &
run B "$S/C-20261201-175551-8a611f0" 64 &
wait
ls -R "$OUT" | head -40
echo "ct_test end $(date -u)"
