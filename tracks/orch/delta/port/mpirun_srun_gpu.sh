#!/usr/bin/env bash
# Card version of mpirun_srun.sh (port test D9(c)): accepts `mpirun [--bind-to X] [--oversubscribe]
# [--map-by X] -np N <program> [args]` and starts the program as a step of the GPU job D9_JOBID on ONE
# node, one card per rank through tracks/orch/delta/gpu_bind_srun.sh, card-aware Cray MPICH on (the
# card MPI build links GTL). --mpi=cray_shasta for the reason given in mpirun_srun.sh.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
np=1
while [[ $# -gt 0 ]]; do
  case $1 in
    --bind-to|--map-by) shift 2 ;;
    --oversubscribe) shift ;;
    -np|-n) np=$2; shift 2 ;;
    *) break ;;
  esac
done
w=(); [[ -n ${D9_NODE:-} ]] && w=(-w "$D9_NODE")   # pin the node (journal entry 26)
exec /usr/bin/srun --jobid="${D9_JOBID:?D9_JOBID}" --overlap --mpi=cray_shasta --kill-on-bad-exit=1 "${w[@]}" -N1 -n "$np" --gpus="$np" --gpu-bind=none \
  -c 4 --mem=$((np * 30))g --export=ALL,MPICH_GPU_SUPPORT_ENABLED=1 "$here/../gpu_bind_srun.sh" "$@"
