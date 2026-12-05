#!/usr/bin/env bash
# One AthenaK run of the C2 tests (tracks/core/JOURNAL-delta-c2.md).
#
#   run_case.sh <outdir> <exe> <deck> [key=value ...]
#   NP=4 LANE=<jobid> run_case.sh ...     the same on NP MPI ranks of the lane (/usr/bin/srun: the
#                                         registration wrapper puts a refusing srun first in PATH);
#                                         CPUS=<comma list> binds rank i to the i-th core of the list
#   RST=<file.rst> run_case.sh ...        restart: -r <file.rst> instead of -i <deck> (deck ignored)
#
# Runs in <outdir> (created), log in athena.log, wall time and peak memory of GNU time in time.txt.
# The exit status is that of AthenaK. No core dumps (ulimit -c 0).
set -uo pipefail
ulimit -c 0
out=${1:?outdir}; exe=${2:?exe}; deck=${3:?deck}; shift 3
mkdir -p "$out"; cd "$out"
export OMP_NUM_THREADS=1 MPICH_GPU_SUPPORT_ENABLED=0   # the login environment sets 1; a processor build has no GTL library
if [[ -n ${RST:-} ]]; then in=(-r "$RST"); else in=(-i "$deck"); fi
bind=(-c 1)   # with a cpu list the step asks for all 64 cores of the lane (a mask outside the step's cores is refused)
if [[ -n ${CPUS:-} && -n ${NP:-} ]]; then bind=(-c $((64/NP)) --cpu-bind=map_cpu:"$(cut -d, -f1-"$NP" <<< "$CPUS")"); fi
if [[ -n ${NP:-} ]]; then
  /usr/bin/time -v -o time.txt /usr/bin/srun --jobid="${LANE:?LANE}" --overlap -N1 -n "$NP" --mem=${MEMG:-16}g \
      "${bind[@]}" --mpi=cray_shasta --kill-on-bad-exit=1 "$exe" "${in[@]}" "$@" -d "$out" > athena.log 2>&1 < /dev/null
else
  /usr/bin/time -v -o time.txt "$exe" "${in[@]}" "$@" -d "$out" > athena.log 2>&1 < /dev/null
fi
rc=$?
echo "run_case exit $rc" >> athena.log
exit $rc
