#!/usr/bin/env bash
# The card executable of core/sf-mpi (MPI build) on ONE card with one or several ranks:
# the executable of a batch list (scripts/gpu_batch.sh, nrpic-run --launcher batch --exe).
# An argument sfmpi_np=N anywhere on the line sets the number of MPI ranks (1 when absent)
# and is not passed on; the ranks share the card of the job (decks of at least N
# MeshBlocks).  One rank is started without mpirun.
E=/data/haiyangw/nrpic/scratch/core/exe/core_sf-mpi/athena_gpu_mpi
MPIRUN=/home/emost/codes/openmpi/bin/mpirun
np=1
args=()
for a in "$@"; do
  case $a in
    sfmpi_np=*) np=${a#sfmpi_np=} ;;
    *) args+=("$a") ;;
  esac
done
if (( np <= 1 )); then exec "$E" "${args[@]}"; fi
exec "$MPIRUN" --bind-to none --map-by :OVERSUBSCRIBE -np "$np" "$E" "${args[@]}"
