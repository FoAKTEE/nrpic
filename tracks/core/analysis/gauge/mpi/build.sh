#!/usr/bin/env bash
# One build of the MPI-reduction work (tracks/core/JOURNAL-delta-gauge.md) on the processor lane.
#
#   build.sh <cpu|gpu> <build dir> [<copy to>]
#
# Both kinds with MPI (Cray MPICH 9.1.0), host ZEN3: cpu as wt/core-c1/.work/build_cpu_mpi_c1
# (RelWithDebInfo -O2 -g), gpu as .work/build_gpu_mpi_v14 (A100, -O3, card-aware MPICH). The build runs
# scripts/build_<kind>.sh of this worktree in one step of 16 cores of the lane (no binding: the lane binds
# overlapping steps to its first cores). With <copy to>, src/athena is copied there and its sha256, the
# source commit and `git status --short athenak` are written beside it. Log: <build dir>.log.
# The step is opened over the whole allocation without binding and the build is confined with taskset to
# the last 16 cores the step may use (CORES=n for another count).
set -uo pipefail
ulimit -c 0
kind=${1:?cpu|gpu}; bdir=${2:?build dir}; copy=${3:-}
WT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd)
source /work/hdd/bfvt/hwang57/nrpic/scratch/orch/alloc/current.env
[[ -n ${LANE_cpuint:-} ]] || { echo "no processor lane" >&2; exit 3; }
mpicxx=/opt/cray/pe/mpich/9.1.0/ofi/gnu/11.2/bin/mpicxx
cd "$WT"
echo "== $(date -Is) build $kind $bdir lane $LANE_cpuint commit $(git rev-parse HEAD)" >> "$bdir.log"
srun --jobid="$LANE_cpuint" --overlap -N1 -n1 -c 64 --cpu-bind=none --mem=48g \
     --export=ALL,MPI=1,HOST_ARCH=ZEN3,JOBS=16,CMAKE_EXTRA=-DMPI_CXX_COMPILER=$mpicxx \
     bash -c "ulimit -c 0; c=\$(/usr/bin/python3 -c 'import os; c = sorted(os.sched_getaffinity(0)); print(\",\".join(map(str, c[-${CORES:-16}:])))'); echo cores \$c; exec taskset -c \$c scripts/build_$kind.sh '$bdir'" >> "$bdir.log" 2>&1 < /dev/null
rc=$?
echo "== $(date -Is) exit $rc" >> "$bdir.log"
if [[ $rc -eq 0 && -n $copy ]]; then
  mkdir -p "$(dirname "$copy")"
  cp -p "$bdir/src/athena" "$copy"
  { echo "source $(git rev-parse HEAD)"; git status --short athenak; sha256sum "$copy"; } > "$copy.info"
fi
exit $rc
