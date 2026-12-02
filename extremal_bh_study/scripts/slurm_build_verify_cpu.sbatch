#!/usr/bin/env bash
#SBATCH --job-name=emv_ext_cpu_v
#SBATCH --partition=highmem
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
#SBATCH --mem=48G
#SBATCH --time=00:25:00
#SBATCH --output=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_ext_cpu_v_%j.log
#SBATCH --error=/home/schmidt/ssci-haiyangw/nrpic/.cache_slurm_logs/emv_ext_cpu_v_%j.log

set -euo pipefail

REPO="/home/schmidt/ssci-haiyangw/nrpic"
SCRATCH_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv"
BUILD_CPU="${SCRATCH_ROOT}/build_emv_cpu"
CMAKE_BIN="/weka/apps/software/spack/gcc/12.3.0/cmake/3.30.2-humeipmg6xokqiehtg54xp6sf3geaorc/bin/cmake"
GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
export PATH="$(dirname "${CMAKE_BIN}"):${GCC_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${GCC_DIR}/lib64:${LD_LIBRARY_PATH:-}"

JOBS="${SLURM_CPUS_PER_TASK:-16}"
if (( JOBS > 16 )); then JOBS=16; fi

echo "=== [CPU Build] $(hostname -s) job=${SLURM_JOB_ID} JOBS=${JOBS} ==="
"${CMAKE_BIN}" --build "${BUILD_CPU}" --parallel "${JOBS}"
ls -lh "${BUILD_CPU}/src/athena"

PY="/home/schmidt/ssci-haiyangw/venvs/viz/bin/python3"
RUNNER="/home/schmidt/ssci-haiyangw/.gemini/antigravity/brain/f6282844-13d0-4ddd-8b6e-432cec1518d1/scratch/run_emv_verification.py"

echo "=== [Gate 1 CPU Suite 5] Zero-regression vs build_omp ==="
export OMP_NUM_THREADS="${JOBS}"
"${PY}" -u "${RUNNER}" \
  --backend cpu \
  --only-suites 5 \
  --exe "${BUILD_CPU}/src/athena" \
  --ref-exe "${SCRATCH_ROOT}/build_omp/src/athena" \
  --out-dir "${SCRATCH_ROOT}/runs/emv_ext_verify_cpu_s5" \
  --json-out "${REPO}/extremal_bh_study/data/gate1_cpu_s5.json"

echo "=== CPU BUILD & GATE 1 SUITE 5 PASSED ==="
