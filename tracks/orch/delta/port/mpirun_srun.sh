#!/usr/bin/env bash
# Stand-in for anta's OpenMPI mpirun on Delta (port test D7): accepts `mpirun [--bind-to X]
# [--oversubscribe] [--map-by X] -np N <program> [args]` and starts the program with Slurm's srun as
# a step of the job D7_JOBID (the processor lane), processor MPI build, card-aware MPI off (the
# processor build has no GTL library; MPICH_GPU_SUPPORT_ENABLED=1 of the machine file would stop it).
# --mpi=cray_shasta: the login environment sets SLURM_MPI_TYPE=cray_shasta, nrpic-env removes it, and
# the cluster default (pmix) leaves each rank of Cray MPICH a singleton (journal entry 9).
set -euo pipefail
np=1
while [[ $# -gt 0 ]]; do
  case $1 in
    --bind-to|--map-by) shift 2 ;;
    --oversubscribe) shift ;;
    -np|-n) np=$2; shift 2 ;;
    *) break ;;
  esac
done
exec /usr/bin/srun --jobid="${D7_JOBID:?D7_JOBID}" --overlap --mpi=cray_shasta -N1 -n "$np" -c 1 --mem=8g \
  --export=ALL,MPICH_GPU_SUPPORT_ENABLED=0 "$@"
