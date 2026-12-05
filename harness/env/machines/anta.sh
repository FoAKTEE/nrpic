# Machine file of anta (brief section 11.4): read by harness/lib/nrpic_harness.py as KEY=VALUE
# lines (nothing is executed; ${VAR} refers to earlier keys or to HOME, USER, NRPIC_HOME, NRPIC_WT,
# NRPIC_TRACK). Its sha256 is part of the environment hash recorded in every run manifest.
# Shell-compatible, so `source` also works for a quick look.
NRPIC_HOST=anta
# toolchain (scripts/README.md): CUDA 12.6 pinned, host g++ 11.4, Kokkos 4.7.02 submodule
CUDA_HOME=/usr/local/cuda-12.6
NRPIC_PYTHON=/usr/bin/python3
PATH=${HOME}/.local/bin:/usr/local/cuda-12.6/bin:/usr/local/bin:/usr/bin:/bin
# shared download cache of uv (content-addressed; the venvs are copies, UV_LINK_MODE=copy)
UV_CACHE_DIR=${NRPIC_HOME}/cache/uv
# release executables of the main checkout, built from main after the merge of core-v0.14
# (CLAUDE.md); read-only for everyone. Older: core-v0.13 .work/build_gpu_v13, .work/build_cpu_v13;
# core-v0.12 .work/build_gpu_v12, .work/build_cpu_v12;
# core-v0.11 .work/build_gpu_v11, .work/build_cpu_v11;
# core-v0.10 .work/build_gpu_v10, .work/build_cpu_v10;
# core-v0.9 .work/build_gpu_v09, .work/build_cpu_v09; core-v0.8 .work/build_gpu_v08, .work/build_cpu_v08;
# core-v0.7 .work/build_gpu_v07, .work/build_cpu_v07; core-v0.6 .work/build_gpu_v06, .work/build_cpu_v06;
# core-v0.5 .work/build_gpu_v05, .work/build_cpu_v05; core-v0.4 .work/build_gpu_v04,
# .work/build_cpu_v04; core-v0.3 .work/build_gpu_v03, .work/build_cpu_v03; core-v0.2
# .work/build_gpu_c3, .work/build_cpu_c1
NRPIC_GPU_EXE=${NRPIC_HOME}/.work/build_gpu_v14/src/athena
NRPIC_CPU_EXE=${NRPIC_HOME}/.work/build_cpu_v14/src/athena
# Slurm: two A100, partition preempt, 1 h per job, 4 cores in the partition
NRPIC_PARTITION=preempt
NRPIC_GPU_NAME=NVIDIA A100 80GB (Slurm partition preempt)
NRPIC_SLURM_MAX_TIME=01:00:00
NRPIC_CHAIN_SEGMENT=00:59:00
