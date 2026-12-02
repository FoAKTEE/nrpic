#!/usr/bin/env bash
#SBATCH --job-name=emv_ext_gpu_v
#SBATCH --partition=b200
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=24G
#SBATCH --time=00:25:00
#SBATCH --gres=gpu:1
#SBATCH --output=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_ext_gpu_v_%j.log
#SBATCH --error=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_ext_gpu_v_%j.log

set -euo pipefail

REPO="/home/schmidt/ssci-haiyangw/nrpic"
SCRATCH_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv"
BUILD_B200="${SCRATCH_ROOT}/build_emv_gpu_b200"
CMAKE_BIN="/weka/apps/software/spack/gcc/12.3.0/cmake/3.30.2-humeipmg6xokqiehtg54xp6sf3geaorc/bin/cmake"
GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
CUDA_HOME="/apps/software/extern/cuda/12.8.1"
if [[ ! -x "${CUDA_HOME}/bin/nvcc" ]]; then
  CUDA_HOME="/usr/local/cuda-12.8"
fi
export PATH="$(dirname "${CMAKE_BIN}"):${CUDA_HOME}/bin:${GCC_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CUDA_HOME}/lib64:${GCC_DIR}/lib64:${LD_LIBRARY_PATH:-}"

JOBS="${SLURM_CPUS_PER_TASK:-16}"
if (( JOBS > 16 )); then JOBS=16; fi

echo "=== [GPU Build B200] $(hostname -s) job=${SLURM_JOB_ID} JOBS=${JOBS} ==="
nvidia-smi --query-gpu=name,compute_cap,memory.total --format=csv
if [[ ! -x "${BUILD_B200}/src/athena" ]]; then
  "${CMAKE_BIN}" --build "${BUILD_B200}" --parallel "${JOBS}"
fi
ls -lh "${BUILD_B200}/src/athena"

PY="/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3"
RUNNER="/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/f6282844-13d0-4ddd-8b6e-432cec1518d1/scratch/run_emv_verification.py"

echo "=== [Gate 1 GPU Suites 1-5] Zero-regression + EMV benchmarks ==="
"${PY}" -u "${RUNNER}" \
  --backend gpu \
  --only-suites 1,2,3,4,5 \
  --exe "${BUILD_B200}/src/athena" \
  --ref-exe "${SCRATCH_ROOT}/build_omp/src/athena" \
  --out-dir "${SCRATCH_ROOT}/runs/emv_ext_verify_gpu" \
  --json-out "${REPO}/extremal_bh_study/data/gate1_gpu_all.json"

echo "=== B200 BUILD & GATE 1 (16/16) PASSED ==="
