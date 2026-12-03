#!/usr/bin/env bash
#SBATCH --job-name=var_san_audit
#SBATCH --partition=b200
#SBATCH --reservation=ssci-haiyangw-nov2026
#SBATCH --nodelist=gb211
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --gres=gpu:1
#SBATCH --time=00:25:00
#SBATCH --output=/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/tests/audit_suite/_gpu_audit_runs/slurm_san_%j.log
#SBATCH --error=/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/tests/audit_suite/_gpu_audit_runs/slurm_san_%j.log

set -euo pipefail
mkdir -p /home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/tests/audit_suite/_gpu_audit_runs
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

echo "=== Verifier B200 compute-sanitizer audit on $(hostname -s) job=${SLURM_JOB_ID} ==="
nvidia-smi -L
/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3 /home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/tests/audit_suite/run_b200_sanitizer.py
