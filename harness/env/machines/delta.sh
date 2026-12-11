# Machine file of NCSA Delta. Read by harness/lib/nrpic_harness.py as KEY=VALUE lines (nothing
# is executed; ${VAR} refers to earlier keys or to HOME, USER, NRPIC_HOME, NRPIC_WT, NRPIC_TRACK).
# Its sha256 is part of the environment hash recorded in every run manifest.
#
# STATE: written on anta on 2026-12-04 from Delta's public documentation; the five SET-ON-DELTA
# placeholders filled on Delta (dt-login04) on 2026-12-04 from the commands of HANDOFF-DELTA.md
# section 5 [VERIFIED on the login node]. Nothing has yet been built or run with it (test D1).
NRPIC_HOST=delta

# --- toolchain. `module reset` on 2026-12-04 (after the RH9.6 rollout, module default-rh96)
# loads PrgEnv-gnu/8.7.0, gcc-native/14 (g++ 14.2.1), cudatoolkit/26.5_13.2 (nvcc 13.2.78),
# cray-mpich/9.1.0, craype-accel-nvidia80, craype-x86-milan: NOT the gcc-native/13.2 and
# cudatoolkit/25.3_12.8 the documentation named (both gone). Kokkos 4.7.02 lists CUDA 13 support.
# Fallbacks if D1 fails: cudatoolkit/26.5_12.9-unsupported or cuda/12.9, gcc-native/13-unsupported.
# No mpirun: MPI programs start with srun.
CUDA_HOME=/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2
# uv 0.13.12 in ~/.local/bin; `uv python install 3.10` gave 3.10.22 (minor-version link)
NRPIC_PYTHON=${HOME}/.local/share/uv/python/cpython-3.10-linux-x86_64-gnu/bin/python3.10
# the PATH and LD_LIBRARY_PATH of a login shell after `module reset` (user-specific editor and
# shell-history entries left out); the harness builds the environment of a run from this file
PATH=${HOME}/.local/bin:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2/compute-sanitizer:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2/bin:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/profilers/Nsight_Compute:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/profilers/Nsight_Systems/bin:/opt/cray/pe/mpich/9.1.0/ofi/gnu/11.2/bin:/opt/cray/pe/mpich/9.1.0/bin:/opt/cray/pe/craype/2.7.36/bin:/opt/rh/gcc-toolset-14/root/usr/bin:/opt/cray/libfabric/2.3.1/bin:/sw/rh9.4/user/scripts:/sw/user/scripts:${HOME}/bin:/usr/local/bin:/usr/bin:/usr/local/sbin:/usr/sbin:/opt/cray/pe/bin
LD_LIBRARY_PATH=/opt/cray/pe/lib64:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/math_libs/13.2/lib64:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2/extras/CUPTI/lib64:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2/nvvm/lib64:/opt/nvidia/hpc_sdk/Linux_x86_64/26.5/cuda/13.2/lib64:/opt/cray/libfabric/2.3.1/lib64
# card-aware MPI of Cray MPICH: without it an MPI call on a device buffer ends in a segfault
MPICH_GPU_SUPPORT_ENABLED=1
# scripts/mpi_run.sh (main, decision 0088 item 7) sets MPICH_GPU_SUPPORT_ENABLED itself per run
# (1 for a card run, 0 for a processor run); the 1 above stays for the Delta scripts under
# tracks/orch/delta/ that start card MPI runs with srun (merge of core-v0.14, Delta journal entry 36).
# host architecture of the A100 and A40 nodes (AMD EPYC 7763): Kokkos_ARCH_ZEN3. The H200 nodes
# (Intel Xeon Platinum 8558) need their own build with HOST_ARCH=SPR and Kokkos_ARCH_HOPPER90.
HOST_ARCH=ZEN3
UV_CACHE_DIR=${NRPIC_HOME}/cache/uv

# --- release executables, built on Delta from main at or after the tag core-v0.14 (HANDOFF-DELTA.md section 5).
# Kept at the v13 builds at the merge of core-v0.14 (Delta journal entry 36) until the v14 builds exist
# and hold their port check; switched then in a commit of its own.
NRPIC_GPU_EXE=${NRPIC_HOME}/.work/build_gpu_v14/src/athena   # v14 since P-v14 held on a card (orch-20261205-003037-ee52306); M1 ensembles stay on v13 via run_member.sh
# Processor default moved to v14 after P-v14 held (Delta journal entry 46, run orch-20261204-182123-eaa6a8c);
# the card default moves after the same check on a card (queue task 13-port-p-v14-card).
NRPIC_CPU_EXE=${NRPIC_HOME}/.work/build_cpu_v14/src/athena

# --- Slurm. Partitions gpuA100x4 (A100 40 GB, four per node, 64 cores, 256 GB), gpuA40x4
# (A40 48 GB), gpuH200x8 (H200 141 GB), gpuA100x8, cpu; 48 hours per job; *-interactive 1 hour;
# gpuA100x4-preempt and gpuA40x4-preempt at half the charge. Jobs need an account.
NRPIC_PARTITION=gpuA100x4
NRPIC_GPU_NAME=NVIDIA A100 40GB (Slurm partition gpuA100x4)
NRPIC_SLURM_MAX_TIME=48:00:00
NRPIC_CHAIN_SEGMENT=47:45:00
# read by the scripts of scripts/ (gpu_run.sh, gpu_batch.sh, submit_chain.sh, cpu_run.sh,
# mpi_run.sh; scripts/README.md, section "Other machines") when they are started with this
# environment.
# The allocation (`accounts`, 2026-12-04): card account bfvt-delta-gpu (3918 of 7001 hours left);
# processor jobs (builds, processor tests, analysis) go to bbgx-delta-cpu on the cpu partitions.
# One card with a quarter of an A100 node: 16 cores, 60 GB of host memory (the
# default is 1000 MB per core, too little for the restart output of a 256^3 run).
PARTITION=gpuA100x4
CPUS=16
# cores at a time per owner for local runs of nrpic-run (replaces anta's 6 of decision 0006; on Delta
# a local run uses what its Slurm job asked for, HANDOFF-DELTA.md section 4 item 4)
NRPIC_CORES_PER_OWNER=512
SBATCH_ACCOUNT=bfvt-delta-gpu
SLURM_ACCOUNT=bfvt-delta-gpu
SBATCH_MEM_PER_NODE=60G
SLURM_EXTRA=--account=bfvt-delta-gpu --mem=60g
CPU_PARTITION=cpu
CPU_SLURM_EXTRA=--account=bbgx-delta-cpu --mem=32g
# If Delta refuses the scripts' default card request --gres=gpu:1, uncomment:
# GPU_REQUEST=--gpus-per-node=1
