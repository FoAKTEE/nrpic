#!/usr/bin/env bash
# Verified CUDA-aware OpenMPI 4.1.6 launcher for 1..8 NVIDIA B200 GPUs on gb211.
# Usage:
#   scripts/mpirun_b200.sh <nranks> <rundir> <exe> [athena args...]
#
# Uses intra-node CUDA IPC + shared memory (pml=ob1, btl=self,vader,smcuda) with
# PMIX_MCA_psec=native (avoiding gb211's 8 MiB ulimit -l IB registration failure)
# and maps MPI rank r -> GPU r cleanly via --kokkos-map-device-id-by=mpi_rank while
# keeping peer GPUs visible in CUDA_VISIBLE_DEVICES for direct NVLink IPC.

set -euo pipefail

if [[ $# -lt 3 ]]; then
  echo "Usage: $0 <nranks> <rundir> <exe> [athena args...]" >&2
  exit 2
fi

NRANKS="$1"
RUNDIR="$2"
EXE="$3"
shift 3

GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
CUDA_HOME="/apps/software/extern/cuda/12.8.1"
if [[ ! -d "${CUDA_HOME}/lib64" ]]; then
  CUDA_HOME="/usr/local/cuda-12.8"
fi
MPI_DIR="/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx"

export PATH="${CUDA_HOME}/bin:${MPI_DIR}/bin:${GCC_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CUDA_HOME}/lib64:${MPI_DIR}/lib:${GCC_DIR}/lib64:${LD_LIBRARY_PATH:-}"
export OMP_NUM_THREADS=1
export OMP_PROC_BIND=false
export PMIX_MCA_psec=native
export OMPI_MCA_pml=ob1
export OMPI_MCA_btl="self,vader,smcuda"
export OMPI_MCA_btl_smcuda_use_cuda_ipc=1
export OMPI_MCA_mpi_common_cuda_stage_buffer_size=0
export OMPI_MCA_opal_warn_on_missing_libcuda=0
export OMPI_MCA_orte_base_help_aggregate=1

mkdir -p "${RUNDIR}"
cd "${RUNDIR}"
ulimit -c 0

LOG="${RUNDIR}/stdout.log"
GPUMEM="${RUNDIR}/gpumem.csv"

{
  echo "# host=$(hostname -s) slurm_job=${SLURM_JOB_ID:-none} nranks=${NRANKS} CUDA_VISIBLE_DEVICES=${CUDA_VISIBLE_DEVICES:-all} start=$(date -Is)"
  echo "# exe=${EXE} args=$*"
  nvidia-smi --query-gpu=index,name,memory.total,memory.used --format=csv 2>/dev/null | sed 's/^/# /' || true
} >> "${LOG}"

if [[ ! -f "${GPUMEM}" ]]; then
  echo "# timestamp, gpu_index, memory_used_MiB, utilization_gpu_pct" > "${GPUMEM}"
fi
if [[ -n "${GPU_IDS:-}" ]]; then
  nvidia-smi -i "${GPU_IDS}" --query-gpu=timestamp,index,memory.used,utilization.gpu \
    --format=csv,noheader,nounits -lms 1000 >> "${GPUMEM}" 2>/dev/null &
elif [[ "${NRANKS}" -eq 1 ]]; then
  nvidia-smi -i "${SINGLE_GPU_ID:-0}" --query-gpu=timestamp,index,memory.used,utilization.gpu \
    --format=csv,noheader,nounits -lms 1000 >> "${GPUMEM}" 2>/dev/null &
else
  nvidia-smi --query-gpu=timestamp,index,memory.used,utilization.gpu \
    --format=csv,noheader,nounits -lms 1000 >> "${GPUMEM}" 2>/dev/null &
fi
MON_PID=$!

cleanup() {
  if [[ -n "${MON_PID:-}" ]]; then
    kill "${MON_PID}" 2>/dev/null || true
    wait "${MON_PID}" 2>/dev/null || true
  fi
}
trap cleanup EXIT

t0=$(date +%s.%N)
set +e
if [[ -n "${GPU_IDS:-}" ]]; then
  (
    for v in $(compgen -e | grep -E '^(SLURM_|PMIX_|PMI_)' || true); do
      unset "$v"
    done
    export CUDA_VISIBLE_DEVICES="${GPU_IDS}"
    exec "${MPI_DIR}/bin/mpirun" --oversubscribe --bind-to none -np "${NRANKS}" \
      -x PATH -x LD_LIBRARY_PATH -x CUDA_VISIBLE_DEVICES -x OMP_NUM_THREADS \
      "${EXE}" --kokkos-map-device-id-by=mpi_rank "$@" -d "${RUNDIR}"
  ) >> "${LOG}" 2>&1
  rc=$?
elif [[ "${NRANKS}" -eq 1 ]]; then
  GPU_ID="${SINGLE_GPU_ID:-0}"
  env -u PMIX_NAMESPACE -u PMIX_RANK -u PMIX_SERVER_URI -u PMIX_SERVER_URI2 \
      -u PMIX_SERVER_URI3 -u PMIX_SERVER_URI21 -u PMIX_SECURITY_MODE -u PMIX_GDS_MODULE \
      -u SLURM_PMIX_MAPPING_SERV -u SLURM_PMIXP_ABORT_AGENT_PORT \
      -u SLURM_STEP_ID -u SLURM_STEPID -u SLURM_NTASKS -u SLURM_NPROCS \
      -u PMI_FD -u PMI_JOBID -u PMI_RANK -u PMI_SIZE \
      CUDA_VISIBLE_DEVICES="${GPU_ID}" \
      "${MPI_DIR}/bin/mpirun" --bind-to none -np 1 \
      -x PATH -x LD_LIBRARY_PATH -x CUDA_VISIBLE_DEVICES -x OMP_NUM_THREADS \
      "${EXE}" --kokkos-device-id=0 "$@" -d "${RUNDIR}" >> "${LOG}" 2>&1
  rc=$?
else
  "${MPI_DIR}/bin/mpirun" --bind-to core --map-by slot:OVERSUBSCRIBE -np "${NRANKS}" \
    -x PATH -x LD_LIBRARY_PATH -x CUDA_VISIBLE_DEVICES -x OMP_NUM_THREADS \
    "${EXE}" --kokkos-map-device-id-by=mpi_rank "$@" -d "${RUNDIR}" >> "${LOG}" 2>&1
  rc=$?
fi
set -e
t1=$(date +%s.%N)

cleanup
MON_PID=""

echo "# exit=${rc} end=$(date -Is) t0=${t0} t1=${t1}" >> "${LOG}"
exit "${rc}"
