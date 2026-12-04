#!/usr/bin/env bash
# Test D1 of HANDOFF-DELTA.md section 6: the release builds on Delta, from this tree, with the
# default modules of `module reset`. One build per call, so that several run side by side in
# srun steps of one allocation:
#
#   build_all.sh <name>        name: cpu | cpu_nofma | omp | cpu_mpi | gpu | gpu_mpi | gpu_h200 | gpu_mpi_h200
#
# Build directories .work/build_<name>_${VER:-v13} of the tree the script sits in (VER=v14 for release
# core-v0.14, journal entry 35; a core-role worktree uses its own suffix, e.g. VER=s6); the log of each is <dir>/build.log, written by scripts/_build.sh. JOBS=16 (the
# cap of _build.sh). Toolchain flags only: nothing under athenak/src/ is changed.
#   cpu_mpi, gpu_mpi: MPI_CXX_COMPILER is Cray MPICH's mpicxx. gpu_mpi also links Cray's
#   card-aware library (GTL) with two flags without spaces (CMAKE_EXTRA is split on spaces):
#   CMAKE_EXE_LINKER_FLAGS=<PE_MPICH_GTL_DIR_nvidia80>, CMAKE_CXX_STANDARD_LIBRARIES=<..._LIBS_...>.
#   Without it MPICH_GPU_SUPPORT_ENABLED=1 stops at start-up (handoff section 3).
#   gpu_h200: Hopper code (sm_90) and the host of the H200 nodes (Xeon 8558: SPR). gpu_mpi_h200: the
#   same with MPI and GTL (the GTL library is the one of the nvidia80 target; Cray has one libmpi_gtl_cuda).
set -euo pipefail
name=${1:?usage: build_all.sh <cpu|cpu_nofma|omp|cpu_mpi|gpu|gpu_mpi|gpu_h200|gpu_mpi_h200>}
home=$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)
cd "$home"
module reset >/dev/null 2>&1 || true
export CUDA_HOME=${CUDA_HOME:-$(dirname "$(dirname "$(command -v nvcc)")")}
export HOST_ARCH=${HOST_ARCH:-ZEN3} JOBS=${JOBS:-16}
mpicxx=$(command -v mpicxx)
dir=.work/build_${name}_${VER:-v13}
echo "build_all $name on $(hostname -s) $(date -Is); CUDA_HOME=$CUDA_HOME HOST_ARCH=$HOST_ARCH"
case $name in
  cpu)       scripts/build_cpu.sh "$dir" ;;
  cpu_nofma) CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off" scripts/build_cpu.sh "$dir" ;;
  omp)       scripts/build_cpu_omp.sh "$dir" ;;
  cpu_mpi)   CMAKE_EXTRA="-DAthena_ENABLE_MPI=ON -DMPI_CXX_COMPILER=$mpicxx" scripts/build_cpu.sh "$dir" ;;
  gpu)       scripts/build_gpu.sh "$dir" ;;
  gpu_mpi)   CMAKE_EXTRA="-DAthena_ENABLE_MPI=ON -DMPI_CXX_COMPILER=$mpicxx \
-DCMAKE_EXE_LINKER_FLAGS=${PE_MPICH_GTL_DIR_nvidia80:?} \
-DCMAKE_CXX_STANDARD_LIBRARIES=${PE_MPICH_GTL_LIBS_nvidia80:?}" scripts/build_gpu.sh "$dir" ;;
  gpu_h200)  HOST_ARCH=SPR CMAKE_EXTRA="-DKokkos_ARCH_AMPERE80=OFF -DKokkos_ARCH_HOPPER90=ON" \
               scripts/build_gpu.sh "$dir" ;;
  gpu_mpi_h200) HOST_ARCH=SPR CMAKE_EXTRA="-DKokkos_ARCH_AMPERE80=OFF -DKokkos_ARCH_HOPPER90=ON \
-DAthena_ENABLE_MPI=ON -DMPI_CXX_COMPILER=$mpicxx \
-DCMAKE_EXE_LINKER_FLAGS=${PE_MPICH_GTL_DIR_nvidia80:?} \
-DCMAKE_CXX_STANDARD_LIBRARIES=${PE_MPICH_GTL_LIBS_nvidia80:?}" scripts/build_gpu.sh "$dir" ;;
  *) echo "unknown build $name" >&2; exit 2 ;;
esac
exe=$dir/src/athena
ls -l "$exe"; sha256sum "$exe"
if [[ $name == *mpi* ]]; then echo "ldd (mpi, gtl, cuda):"; ldd "$exe" | grep -E "mpi|gtl|cuda" || true; fi
echo "build_all $name DONE $(date -Is)"
