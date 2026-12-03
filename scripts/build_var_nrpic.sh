#!/usr/bin/env bash
# Incremental CMake configure + parallel build for Variational NRPIC:
#   target = b200 (default: CUDA 12.8.1 + BLACKWELL100 + CUDA-aware OpenMPI 4.1.6 + GCC 12.3.0)
#   target = cpu  (GCC 12.3.0 + OpenMPI 4.1.6 + Kokkos Serial)
#   target = both (builds b200 and cpu sequentially)
#
# MUST be executed on a Slurm compute node (e.g., srun -p highmem --cpus-per-task=16 --mem=64G),
# NEVER directly on a shared login node.

set -euo pipefail

if [[ -z "${SLURM_JOB_ID:-}" ]] && [[ "$(hostname -s)" == login* ]]; then
  echo "ERROR: Refusing to compile on login node $(hostname -s). Offload via srun -p highmem." >&2
  exit 1
fi

TARGET="${1:-both}"
JOBS="${JOBS:-16}"
RECONFIGURE="${RECONFIGURE:-0}"

REPO="/home/schmidt/ssci-haiyangw/nrpic/variational-nrpic"
SRC="${ATHENAK_SRC:-${REPO}/athenak}"
SCRATCH_ROOT="/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv"
BUILD_B200="${SCRATCH_ROOT}/build_var_nrpic_b200"
BUILD_CPU="${SCRATCH_ROOT}/build_var_nrpic_cpu"

CMAKE_BIN="/weka/apps/software/spack/gcc/12.3.0/cmake/3.30.2-humeipmg6xokqiehtg54xp6sf3geaorc/bin/cmake"
GCC_DIR="/apps/software/spack/gcc/9.3.0/gcc/12.3.0-ad6neh67rioem57tvoynxt24r4yfg354"
CUDA_HOME="/apps/software/extern/cuda/12.8.1"
if [[ ! -x "${CUDA_HOME}/bin/nvcc" ]]; then
  CUDA_HOME="/usr/local/cuda-12.8"
fi
MPI_DIR="/apps/software/spack/gcc/9.3.0/openmpi/4.1.6-mjusq5awkdnfalojjpppfbob3ksbvibx"

export PATH="$(dirname "${CMAKE_BIN}"):${CUDA_HOME}/bin:${MPI_DIR}/bin:${GCC_DIR}/bin:${PATH}"
export LD_LIBRARY_PATH="${CUDA_HOME}/lib64:${MPI_DIR}/lib:${GCC_DIR}/lib64:${LD_LIBRARY_PATH:-}"
export OMPI_CC="${GCC_DIR}/bin/gcc"
export OMPI_CXX="${GCC_DIR}/bin/g++"

build_b200() {
  mkdir -p "${BUILD_B200}"
  local wrap="${BUILD_B200}/nvcc_wrapper_pinned"
  cat > "${wrap}.tmp" <<EOF
#!/bin/sh
CUDA_ROOT=${CUDA_HOME}
NVCC_WRAPPER_DEFAULT_COMPILER=${GCC_DIR}/bin/g++
export CUDA_ROOT NVCC_WRAPPER_DEFAULT_COMPILER
exec "${SRC}/kokkos/bin/nvcc_wrapper" "\$@"
EOF
  if [[ -f "${wrap}" ]] && cmp -s "${wrap}" "${wrap}.tmp"; then
    rm -f "${wrap}.tmp"
  else
    mv "${wrap}.tmp" "${wrap}"
    chmod +x "${wrap}"
  fi

  local rpath="${CUDA_HOME}/lib64;${MPI_DIR}/lib;${GCC_DIR}/lib64"
  local log="${BUILD_B200}/build.log"
  echo "=== [$(date -Is)] Building B200 CUDA+MPI in ${BUILD_B200} on $(hostname -s) (job=${SLURM_JOB_ID:-none}, jobs=${JOBS}) ===" | tee -a "${log}"

  if [[ ! -f "${BUILD_B200}/Makefile" || "${RECONFIGURE}" == "1" ]]; then
    "${CMAKE_BIN}" \
      -S "${SRC}" \
      -B "${BUILD_B200}" \
      -G "Unix Makefiles" \
      -DPROBLEM=built_in_pgens \
      -DAthena_ENABLE_MPI=ON \
      -DAthena_ENABLE_OPENMP=OFF \
      -DCMAKE_CXX_COMPILER="${wrap}" \
      -DCMAKE_C_COMPILER="${GCC_DIR}/bin/gcc" \
      -DMPI_CXX_COMPILER="${MPI_DIR}/bin/mpicxx" \
      -DMPI_C_COMPILER="${MPI_DIR}/bin/mpicc" \
      -DCUDAToolkit_ROOT="${CUDA_HOME}" \
      -DCMAKE_BUILD_RPATH="${rpath}" \
      -DKokkos_ENABLE_SERIAL=ON \
      -DKokkos_ENABLE_CUDA=ON \
      -DKokkos_ARCH_BLACKWELL100=ON \
      -DCMAKE_BUILD_TYPE=Release \
      -DCMAKE_CXX_FLAGS_RELEASE="-O3 -DNDEBUG" \
      2>&1 | tee -a "${log}"
  fi

  local extra_make=()
  if [[ "${KEEP_GOING:-0}" == "1" ]]; then extra_make=(-- -k); fi
  "${CMAKE_BIN}" --build "${BUILD_B200}" --parallel "${JOBS}" "${extra_make[@]}" 2>&1 | tee -a "${log}"
  ls -lh "${BUILD_B200}/src/athena" 2>/dev/null || true
}

build_cpu() {
  mkdir -p "${BUILD_CPU}"
  local rpath="${MPI_DIR}/lib;${GCC_DIR}/lib64"
  local log="${BUILD_CPU}/build.log"
  echo "=== [$(date -Is)] Building CPU+MPI in ${BUILD_CPU} on $(hostname -s) (job=${SLURM_JOB_ID:-none}, jobs=${JOBS}) ===" | tee -a "${log}"

  if [[ ! -f "${BUILD_CPU}/Makefile" || "${RECONFIGURE}" == "1" ]]; then
    "${CMAKE_BIN}" \
      -S "${SRC}" \
      -B "${BUILD_CPU}" \
      -G "Unix Makefiles" \
      -DPROBLEM=built_in_pgens \
      -DAthena_ENABLE_MPI=ON \
      -DAthena_ENABLE_OPENMP=OFF \
      -DCMAKE_CXX_COMPILER="${MPI_DIR}/bin/mpicxx" \
      -DCMAKE_C_COMPILER="${MPI_DIR}/bin/mpicc" \
      -DMPI_CXX_COMPILER="${MPI_DIR}/bin/mpicxx" \
      -DMPI_C_COMPILER="${MPI_DIR}/bin/mpicc" \
      -DCMAKE_BUILD_RPATH="${rpath}" \
      -DKokkos_ENABLE_SERIAL=ON \
      -DKokkos_ENABLE_CUDA=OFF \
      -DCMAKE_BUILD_TYPE=RelWithDebInfo \
      -DCMAKE_CXX_FLAGS_RELWITHDEBINFO="-O3 -DNDEBUG -g -march=x86-64-v3" \
      2>&1 | tee -a "${log}"
  fi

  local extra_make=()
  if [[ "${KEEP_GOING:-0}" == "1" ]]; then extra_make=(-- -k); fi
  "${CMAKE_BIN}" --build "${BUILD_CPU}" --parallel "${JOBS}" "${extra_make[@]}" 2>&1 | tee -a "${log}"
  ls -lh "${BUILD_CPU}/src/athena" 2>/dev/null || true
}

case "${TARGET}" in
  b200) build_b200 ;;
  cpu)  build_cpu ;;
  both) build_b200; build_cpu ;;
  *) echo "Unknown target '${TARGET}' (expected b200|cpu|both)" >&2; exit 2 ;;
esac
echo "=== [$(date -Is)] Build '${TARGET}' completed successfully ==="
