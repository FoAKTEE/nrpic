#!/usr/bin/env bash
#SBATCH --job-name=emv_gpu_cmp
#SBATCH --partition=highmem
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=32G
#SBATCH --time=00:15:00
#SBATCH --output=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_gpu_cmp_%j.log
#SBATCH --error=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_gpu_cmp_%j.log

set -euo pipefail
SCRATCH_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv"
BUILD_B200="${SCRATCH_ROOT}/build_emv_gpu_b200"
CMAKE_BIN="/weka/apps/software/spack/gcc/12.3.0/cmake/3.30.2-humeipmg6xokqiehtg54xp6sf3geaorc/bin/cmake"
GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
CUDA_HOME="/apps/software/extern/cuda/12.8.1"
if [[ ! -x "${CUDA_HOME}/bin/nvcc" ]]; then CUDA_HOME="/usr/local/cuda-12.8"; fi
export PATH="$(dirname "${CMAKE_BIN}"):${CUDA_HOME}/bin:${GCC_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CUDA_HOME}/lib64:${GCC_DIR}/lib64:${LD_LIBRARY_PATH:-}"

echo "=== [GPU Compile on highmem] $(hostname -s) job=${SLURM_JOB_ID} ==="
"${CMAKE_BIN}" --build "${BUILD_B200}" --parallel 16
ls -lh "${BUILD_B200}/src/athena"
echo "=== GPU COMPILE COMPLETE ==="
