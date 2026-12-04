#!/usr/bin/env bash
# One AthenaK run of the C1 tests (tracks/core/JOURNAL-delta-c1.md).
#
#   run_case.sh <outdir> <exe> <deck> [key=value ...]
#   NP=8 LANE=<jobid> run_case.sh ...      the same on NP MPI ranks of the lane (srun, cray_shasta)
#
# Runs in <outdir> (created), log in athena.log, wall time and peak memory of GNU time in time.txt.
# The exit status is that of AthenaK. No core dumps (ulimit -c 0).
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; deck=${3:?deck}; shift 3
mkdir -p "$out"; cd "$out"
export OMP_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=${MPICH_GPU_SUPPORT_ENABLED:-0}
if [[ -n ${NP:-} ]]; then
  /usr/bin/time -v -o time.txt srun --jobid="${LANE:?LANE}" --overlap -N1 -n "$NP" -c 1 --mem=${MEMG:-32}g \
      --mpi=cray_shasta "$exe" -i "$deck" "$@" -d "$out" > athena.log 2>&1 < /dev/null
else
  /usr/bin/time -v -o time.txt "$exe" -i "$deck" "$@" -d "$out" > athena.log 2>&1 < /dev/null
fi
rc=$?
echo "run_case exit $rc" >> athena.log
exit $rc
