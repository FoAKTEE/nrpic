#!/usr/bin/env bash
# Test CT2 (batch 63; predictions CT2.a-CT2.c, JOURNAL 2026-12-02): test CT of batch 60 (ct_test.sh) at
# 50, 100 and 150 M instead of t = 0: the deposited source and the constraints of the 0.56 member on
# mesh A (G3A-56, C-20261128-140309-671b7ff: cc.00005, 00010, 00015) and on mesh B (G3M16-56,
# C-20261201-175551-8a611f0: cc.00005, 00011, 00016; file times read from the binary headers), one cycle
# each on the threaded core-v0.10 processor build with double-precision dumps of tmunu and con.
# Output OUTDIR/t<T>/{A,B}, read by ct_read.py --ct OUTDIR/t<T> (ct2_read.sh). Six one-thread cases at once.
#   ct2_test.sh OUTDIR
set -euo pipefail
OUT=$1
EXE=${CT_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/athena_cpu_omp}
export OMP_NUM_THREADS=1 OMP_PROC_BIND=false
S=/data/haiyangw/nrpic/scratch/C-sidm
A=$S/C-20261128-140309-671b7ff; B=$S/C-20261201-175551-8a611f0
echo "ct2_test start $(date -u); exe $EXE ($(sha256sum "$EXE" | cut -c1-12))"
run() {  # label rundir rst time cycles_per_M
  local d="$OUT/t$4/$1" n=$(( $4 * $5 + 1 )); mkdir -p "$d"
  ( cd "$d" && "$EXE" -r "$2/rst/$3" -d "$d" time/nlim=$n time/tlim=$(( $4 + 1 )) output2/dt=1e9 \
      fastflow/find_every=100000000 output9/file_type=bin output9/variable=tmunu output9/dcycle=1 \
      output9/double_precision=true output8/file_type=bin output8/variable=con output8/dcycle=1 \
      output8/double_precision=true > athena.log 2>&1; echo "t$4 $1 rc=$?" )
}
run A "$A" cc.00005.rst 50 32 &
run B "$B" cc.00005.rst 50 64 &
run A "$A" cc.00010.rst 100 32 &
run B "$B" cc.00011.rst 100 64 &
run A "$A" cc.00015.rst 150 32 &
run B "$B" cc.00016.rst 150 64 &
wait
echo "ct2_test end $(date -u)"
