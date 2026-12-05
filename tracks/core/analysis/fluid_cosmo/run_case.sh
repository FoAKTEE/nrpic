#!/usr/bin/env bash
# One AthenaK run of the C1 tests (tracks/core/JOURNAL-delta-c1.md).
#
#   run_case.sh [--np N --lane JOBID [--cpus LIST]] <outdir> <exe> <deck> [key=value ...]
#
# With --np the run uses N MPI ranks of the lane's allocation (srun, cray_shasta), bound one each to
# the cores of LIST if given; the registration
# wrapper removes the SLURM variables, so the job id is passed here. Runs in <outdir> (created), log
# in athena.log, wall time and peak memory of GNU time in time.txt (with --np: of srun, so the memory
# there is not the ranks'). The exit status is that of AthenaK. No core dumps (ulimit -c 0).
set -uo pipefail
ulimit -c 0
np=""; lane=""; cpus=""
while [[ ${1:-} == --* ]]; do
  case $1 in
    --np) np=$2; shift 2;;
    --lane) lane=$2; shift 2;;
    --cpus) cpus=$2; shift 2;;
    *) echo "run_case.sh: unknown option $1" >&2; exit 2;;
  esac
done
out=${1:?outdir}; exe=${2:?exe}; deck=${3:?deck}; shift 3
mkdir -p "$out"; cd "$out"
export OMP_NUM_THREADS=1
# processor builds of Cray MPICH stop at start-up when card support is requested
[[ $exe == *build_gpu* ]] || export MPICH_GPU_SUPPORT_ENABLED=0
if [[ -n $np && -n $cpus ]]; then
  # one listed core per rank: the step is opened over the whole allocation, each rank pins itself
  /usr/bin/time -v -o time.txt /usr/bin/srun --jobid="${lane:?--lane}" --overlap -N1 -n "$np" -c $((64/np)) \
      --mem="${MEMG:-32}"g --cpu-bind=none --mpi=cray_shasta --kill-on-bad-exit=1 \
      bash -c 'IFS=, read -ra C <<< "$0"; exec taskset -c "${C[$SLURM_PROCID]}" "$@"' "$cpus" \
      "$exe" -i "$deck" "$@" -d "$out" > athena.log 2>&1 < /dev/null
elif [[ -n $np ]]; then
  /usr/bin/time -v -o time.txt /usr/bin/srun --jobid="${lane:?--lane}" --overlap -N1 -n "$np" -c 1 --mem="${MEMG:-32}"g \
      --mpi=cray_shasta --kill-on-bad-exit=1 "$exe" -i "$deck" "$@" -d "$out" > athena.log 2>&1 < /dev/null
else
  /usr/bin/time -v -o time.txt "$exe" -i "$deck" "$@" -d "$out" > athena.log 2>&1 < /dev/null
fi
rc=$?
echo "run_case exit $rc" >> athena.log
exit $rc
