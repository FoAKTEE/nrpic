#!/usr/bin/env bash
# Batch 42, core: diagnosis of Track A's guard stop (RT2a-A, run A-20261128-081045-1e001cd,
# stop at t = 48.140625, cycle 3081). Continues A's restart file at t = 48.0 on the
# threaded processor build of core-v0.9 in three variants and keeps dumps for the reader
# ga_read.py:
#   D1  as A's reproducer (ga_repro.sh) plus double-precision dumps of z4c, tmunu, adm and
#       con every cycle and a particle snapshot every cycle
#   D2  as D1 without dumps, with half the time step (time/cfl_number = 0.125)
#   D3  as D1 without dumps, with particles/alpha_exc = 0.3 from t = 48.0
#   ga_diag.sh <outdir> [threads]
set -uo pipefail
OUT=$1
THR=${2:-3}
EXE=/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/athena_cpu_omp
RST=/data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst
ROOT=/data/haiyangw/nrpic/wt/core
sha256sum "$EXE" "$RST" > "$OUT/inputs.sha256"
DUMPS="output7/file_type=bin output7/variable=z4c output7/dcycle=1 output7/double_precision=true
 output8/file_type=bin output8/variable=tmunu output8/dcycle=1 output8/double_precision=true
 output9/file_type=bin output9/variable=adm output9/dcycle=1 output9/double_precision=true
 output10/file_type=bin output10/variable=con output10/dcycle=1 output10/double_precision=true
 particles/snap_dt=0.015625"
run() {
  local name=$1; shift
  local D=$OUT/$name; mkdir -p "$D"
  echo "== $name $(date +%T) extra: $*"
  ATHENA_EXE=$EXE THREADS=$THR "$ROOT/scripts/cpu_run.sh" "$D" "$RST" time/tlim=48.5 "$@"
  echo "exit $? $(date +%T)"
  grep -h "the run stops\|first such cell\|MeshBlocks\|particles:" "$D"/ball.guard.txt 2>/dev/null
  grep -E "cycle=[0-9]+ time=" "$D"/athena.log | tail -1
}
# shellcheck disable=SC2086
run D1 $DUMPS
run D2 time/cfl_number=0.125
run D3 particles/alpha_exc=0.3
exit 0
