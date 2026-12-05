#!/usr/bin/env bash
# The card executable of release core-v0.14 (MPI card build) on ONE card with one or several ranks:
# the executable of a batch list (scripts/gpu_batch.sh, nrpic-run --launcher batch --exe).
# An argument sfmpi_np=N anywhere on the line sets the number of MPI ranks (1 when absent)
# and is not passed on; the ranks share the card of the job (decks of at least N
# MeshBlocks).  One rank is started without a launcher.
#
# Several ranks start through scripts/mpi_run.sh (batch 77, decision 0089 item 2; the form
# published with release core-v0.14 in scratch/core/exe/core_nrpic_v14/ called Open MPI's
# mpirun by its path):
#   - mpirun where the program exists (MPIRUN, else Open MPI of anta, else mpirun on PATH):
#     GPUS_PER_RANK=0 and MPIRUN_EXTRA="--map-by :OVERSUBSCRIBE", so the line is the release's
#     "mpirun --bind-to none -np N --map-by :OVERSUBSCRIBE <exe> -i <deck> -d <run> ..."; no
#     per-rank binding: every rank sees the job's card, as before;
#   - srun where it does not (Cray MPICH, NCSA Delta): a step of N tasks inside the job with
#     no card request of its own (GPU_REQUEST=none, so the tasks share the job's card),
#     GPUS_PER_RANK=1 (MPICH_GPU_SUPPORT_ENABLED=1: device buffers in MPI calls), CPUS=1 and
#     SRUN_EXTRA="--overcommit" (N tasks in a job of fewer cores) [TO VERIFY ON DELTA: all of it].
# Environment: SFMPI_EXE the MPI card build (default: the release's on anta; on another machine
# set it); NRPIC_SCRIPTS the scripts/ directory (scripts/gpu_batch.sh sets it in the job; else
# the scripts/ of the repository that holds this file); MPI_LAUNCH, MPIRUN, MPIRUN_EXTRA,
# SRUN_EXTRA as in scripts/mpi_run.sh.
# Logs of a line with N >= 2: the batch line's own log (athena.<stamp>.log of gpu_run.sh: header,
# the launcher's last lines, footer with exit status and the card's peak memory) and that of
# mpi_run.sh (athena.<later stamp>.log: athena's whole output; athena.log points to it). The
# wrapper waits until no log of the current second exists, so the two never share a name.
E=${SFMPI_EXE:-/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v14/athena_gpu_mpi}
np=1
args=()
for a in "$@"; do
  case $a in
    sfmpi_np=*) np=${a#sfmpi_np=} ;;
    *) args+=("$a") ;;
  esac
done
if (( np <= 1 )); then exec "$E" "${args[@]}"; fi

# the athena arguments of the batch line: -i <deck> | -r <rst>, -d <run>, the rest in order
input=; rundir=; rest=()
i=0
while (( i < ${#args[@]} )); do
  case ${args[i]} in
    -i|-r) input=${args[i+1]}; i=$((i + 2)) ;;
    -d)    rundir=${args[i+1]}; i=$((i + 2)) ;;
    *)     rest+=("${args[i]}"); i=$((i + 1)) ;;
  esac
done
[[ -n $input && -n $rundir ]] || {
  echo "athena_gpu_ranks.sh: sfmpi_np=$np needs -i <deck> (or -r <rst>) and -d <run>" >&2; exit 2; }

SCRIPTS=${NRPIC_SCRIPTS:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../scripts" 2>/dev/null && pwd)}
[[ -x $SCRIPTS/mpi_run.sh ]] || {
  echo "athena_gpu_ranks.sh: no scripts/mpi_run.sh under '$SCRIPTS' (set NRPIC_SCRIPTS)" >&2; exit 2; }

# the launcher, by the rule of mpi_run.sh; the program: MPIRUN, else Open MPI of anta (the MPI
# the release's builds link; the harness PATH of anta finds the system's Open MPI 4.1.2 in /usr/bin
# first, run core-20261205-161212-0c45891), else mpirun on PATH
if [[ -z ${MPI_LAUNCH:-} ]]; then
  if [[ -z ${MPIRUN:-} ]]; then
    if [[ -x /home/emost/codes/openmpi/bin/mpirun ]]; then
      MPIRUN=/home/emost/codes/openmpi/bin/mpirun
    else
      MPIRUN=$(command -v mpirun 2>/dev/null || true)
    fi
  fi
  if [[ -n ${MPIRUN:-} ]] && command -v "$MPIRUN" >/dev/null 2>&1; then MPI_LAUNCH=mpirun; else MPI_LAUNCH=srun; fi
fi
export MPI_LAUNCH
[[ -n ${MPIRUN:-} ]] && export MPIRUN
if [[ $MPI_LAUNCH == mpirun ]]; then
  export GPUS_PER_RANK=0 MPIRUN_EXTRA=${MPIRUN_EXTRA:---map-by :OVERSUBSCRIBE}
else
  export GPUS_PER_RANK=1 GPU_REQUEST=none CPUS=1 SRUN_EXTRA=${SRUN_EXTRA:---overcommit}
fi
export ATHENA_EXE=$E NP=$np BATCH=0

# the batch line's log is athena.<stamp>.log of the second it started in: mpi_run.sh names its
# own log by the second it starts in, so wait until the current second has no log
while [[ -e $rundir/athena.$(date +%Y%m%d-%H%M%S).log ]]; do sleep 0.2; done
exec "$SCRIPTS/mpi_run.sh" "$rundir" "$input" "${rest[@]}"
