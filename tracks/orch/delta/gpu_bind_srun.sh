#!/usr/bin/env bash
# One card per MPI rank under srun on Delta, for the card MPI build (Cray MPICH with GTL):
#
#   srun -n N --gpus=N --gpu-bind=none --export=ALL,MPICH_GPU_SUPPORT_ENABLED=1 \
#        tracks/orch/delta/gpu_bind_srun.sh <athena> -i <deck> ...
#
# Every card of the step stays visible to every rank (Cray GTL opens CUDA IPC handles of the other
# ranks' cards; with --gpu-bind=per_task:1 it fails with cuIpcOpenMemHandle CUDA_ERROR_INVALID_VALUE
# and the run hangs: journal entry 4). The list is rotated so that the rank's own card is device 0,
# the device that MPI_Init (gtl_init) and Kokkos (KOKKOS_DEVICE_ID=0) both use; without the rotation
# Kokkos picks device SLURM_LOCALID after GTL has initialised on device 0 ("This process is not
# using the same device it did during gtl_init").
set -euo pipefail
l=${SLURM_LOCALID:?not under srun}
IFS=, read -ra d <<< "${CUDA_VISIBLE_DEVICES:?no cards visible}"
n=${#d[@]}
order=()
for ((i = 0; i < n; i++)); do order+=("${d[(l + i) % n]}"); done
CUDA_VISIBLE_DEVICES=$(IFS=,; echo "${order[*]}")
export CUDA_VISIBLE_DEVICES KOKKOS_DEVICE_ID=0
[[ ${GPU_BIND_VERBOSE:-0} == 1 ]] && echo "gpu_bind_srun: rank ${SLURM_PROCID:-?} local $l CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES" >&2
exec "$@"
