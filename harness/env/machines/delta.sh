# Machine file of NCSA Delta. Read by harness/lib/nrpic_harness.py as KEY=VALUE lines (nothing
# is executed; ${VAR} refers to earlier keys or to HOME, USER, NRPIC_HOME, NRPIC_WT, NRPIC_TRACK).
# Its sha256 is part of the environment hash recorded in every run manifest.
#
# STATE: written on anta on 2026-12-04 from Delta's public documentation, BEFORE anyone of this
# program ran anything on Delta. Every line marked SET-ON-DELTA holds a placeholder: fill it on
# the first day (HANDOFF-DELTA.md section 5 gives the command for each), run the checks of that
# section, and commit the corrected file. Until then `nrpic-run` and `nrpic-env` on Delta use
# placeholders and must not be relied on.
NRPIC_HOST=delta

# --- toolchain (documentation: PrgEnv-gnu, gcc-native/13.2, cudatoolkit/25.3_12.8, cray-mpich,
# craype-accel-nvidia80 loaded by default; no mpirun, MPI programs start with srun)
# SET-ON-DELTA: the directory that holds bin/nvcc:   dirname "$(dirname "$(command -v nvcc)")"
CUDA_HOME=/SET-ON-DELTA/cudatoolkit
# SET-ON-DELTA: a Python 3.10 (harness/env/pyproject.toml asks for 3.10; `uv python install 3.10`
# gives one where the module system has none):       uv python find 3.10
NRPIC_PYTHON=/SET-ON-DELTA/python3.10
# SET-ON-DELTA: the PATH and LD_LIBRARY_PATH of a login shell after `module reset` (the harness
# builds the environment of a run from this file, never from the caller's shell):
#   echo "$PATH";  echo "$LD_LIBRARY_PATH"
PATH=${HOME}/.local/bin:/SET-ON-DELTA/path
LD_LIBRARY_PATH=/SET-ON-DELTA/ld_library_path
# card-aware MPI of Cray MPICH: without it an MPI call on a device buffer ends in a segfault
MPICH_GPU_SUPPORT_ENABLED=1
# host architecture of the A100 and A40 nodes (AMD EPYC 7763): Kokkos_ARCH_ZEN3. The H200 nodes
# (Intel Xeon Platinum 8558) need their own build with HOST_ARCH=SPR and Kokkos_ARCH_HOPPER90.
HOST_ARCH=ZEN3
UV_CACHE_DIR=${NRPIC_HOME}/cache/uv

# --- release executables, built on Delta from the tag core-v0.13 (HANDOFF-DELTA.md section 5)
NRPIC_GPU_EXE=${NRPIC_HOME}/.work/build_gpu_v13/src/athena
NRPIC_CPU_EXE=${NRPIC_HOME}/.work/build_cpu_v13/src/athena

# --- Slurm. Partitions gpuA100x4 (A100 40 GB, four per node, 64 cores, 256 GB), gpuA40x4
# (A40 48 GB), gpuH200x8 (H200 141 GB), gpuA100x8, cpu; 48 hours per job; *-interactive 1 hour;
# gpuA100x4-preempt and gpuA40x4-preempt at half the charge. Jobs need an account.
NRPIC_PARTITION=gpuA100x4
NRPIC_GPU_NAME=NVIDIA A100 40GB (Slurm partition gpuA100x4)
NRPIC_SLURM_MAX_TIME=48:00:00
NRPIC_CHAIN_SEGMENT=47:45:00
# read by the scripts of scripts/ (gpu_run.sh, gpu_batch.sh, submit_chain.sh) when they are
# started with this environment
PARTITION=gpuA100x4
# SET-ON-DELTA: the allocation, as `accounts` prints it under "Project" (the card account ends
# in -delta-gpu). One card with a quarter of an A100 node: 16 cores, 60 GB of host memory (the
# default is 1000 MB per core, too little for the restart output of a 256^3 run).
# gpu_batch.sh reads the account and the memory from SBATCH_*; submit_chain.sh removes SBATCH_*
# before it submits and takes them from SLURM_EXTRA, which it keeps in chain/config.
CPUS=16
SBATCH_ACCOUNT=SET-ON-DELTA-delta-gpu
SLURM_ACCOUNT=SET-ON-DELTA-delta-gpu
SBATCH_MEM_PER_NODE=60G
SLURM_EXTRA=--account=SET-ON-DELTA-delta-gpu --mem=60g
