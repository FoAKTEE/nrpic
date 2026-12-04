---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/run_scripts.md, tracks/core/JOURNAL-delta-port.md, scripts/README.md, tracks/core/interfaces/mpi.md, HANDOFF-DELTA.md, coord/DECISIONS/0087-migration-to-delta.md]
---
Source item delta-port (decision 0087 item 6; handoff section 8 items 2 to 4): done on branch `core/delta-port`
(pushed; from `origin/core/nrpic` d11bfcf64 + `origin/main` b141e3e07). NOT merged into `core/nrpic`: the lead of
core does that after the release in progress. No change under `athenak/src/` (tree 08f070fa, release core-v0.13), no
card used, nothing run on Delta.

WHAT CHANGED (`scripts/` only, and two texts):
1. One way to pass options of the batch system. `GPU_REQUEST` (default `--gres=gpu:1`; `none`) in `gpu_run.sh`,
   `gpu_batch.sh`, `submit_chain.sh`; `gpu_batch.sh` now also reads `CPUS` (it asked a fixed `-c 1`) and `SLURM_EXTRA`
   (it passed none). A chain keeps `GPU_REQUEST` in `chain/config.sh` when given and still removes `SBATCH_*` and
   `SLURM_*` before every `sbatch`; its header says that account and memory travel in `SLURM_EXTRA`.
2. `_build.sh`: `CUDA_HOME` from the `nvcc` on PATH where `/usr/local/cuda-12.6` does not exist; `GPU_ARCH` (default
   `AMPERE80`; `HOPPER90`); `MPI=1` (`-DAthena_ENABLE_MPI=ON`, and for a GPU build in a Cray environment the linker
   flags `$PE_MPICH_GTL_DIR_nvidia80 $PE_MPICH_GTL_LIBS_nvidia80`); `ARGS_ONLY=1` prints the cmake arguments and builds
   nothing.
3. New `scripts/mpi_run.sh <rundir> <athinput> [args]`: `mpirun` (this machine) or `srun` (no `mpirun`, or
   `MPI_LAUNCH=srun`); `NP`, `CPUS` per rank, `GPUS_PER_RANK=1` for one card per rank (`gpu_bind.sh` under `mpirun`,
   `--gpus-per-task=1` and `MPICH_GPU_SUPPORT_ENABLED=1` under `srun`), `BATCH=1`.
4. `cpu_run.sh`: `CPU_LAUNCH=srun|sbatch` runs it in a job (`CPU_PARTITION`, `CPU_SLURM_EXTRA`); default unchanged.
5. `scripts/README.md`: sections "Options of the batch system", "Several MPI ranks", "Other machines: NCSA Delta"
   (every Delta line marked [TO VERIFY ON DELTA]); `tracks/core/interfaces/mpi.md` section 7.1 (the `srun` form beside
   the `mpirun` form); interface text `tracks/core/interfaces/run_scripts.md`.

TESTED HERE (registered runs, figures looked at):
- Hard condition 1, held: with none of the new variables set, the scripts of 5189a5176 and the changed ones emit the
  same 16 `sbatch`/`srun` calls in eleven cases, argument list for argument list, and the same `chain/config.sh`; a
  mutant as control differs in all ten cases that submit (core-20261204-120813-b220f2a, 33 of 33 checks). New
  variables: 18 calls in twelve cases as written beforehand.
- Hard condition 2, held: 44 of 45 stamps `.configure_args` of existing build directories (every release directory
  v03 to v13 among them) equal the list the changed `_build.sh` prints for that directory, and a directory seeded with
  each is not configured again; the 45th (`.work/build_gpu_dev`) is from an older `_build.sh` and the base script
  configures it again too (core-20261204-120957-5f99f1b, 27 of 27; nothing was built, no release directory touched).
- `mpi_run.sh` on two ranks with `athena_cpu_mpi` of core-v0.13 writes the 18 output files of the MPI smoke test's own
  command line byte for byte; the smoke line run twice repeats itself (control); the `srun` lines against a fake Slurm
  (core-20261204-121018-1e81eb4, 14 of 14).
- The three older script tests PASS (core-20261204-121100-2e101c0); `harness/tests/test_nrpic_run.py` 162 of 162 with
  the changed scripts (core-20261204-121201-d4126a6). `harness/` was not edited.
- One expectation of mine failed on the way and is recorded (journal entry 3): a step opened inside `gpu_batch.sh`'s
  job does not carry `SLURM_EXTRA` under the fake Slurm, because the fake `sbatch` drops every `SLURM_*` variable from
  the job, `SLURM_EXTRA` among them.

ONLY DELTA CAN TEST (journal entry 4): that the toolkit is found from the module's `nvcc`; that CMake finds Cray MPICH
and the GTL variables exist; whether `--gres=gpu:1` is accepted (else `GPU_REQUEST=--gpus-per-node=1`); `--account`
and `--mem` through `SLURM_EXTRA` in `sbatch`, `srun` and a chain's hand-over; `srun --gpus-per-task=1` giving each
rank its card; the placement of `cpu_run.sh` in a job. Never run anywhere: a run under `srun` with a real MPI, a card
run started by `mpi_run.sh`, more than two ranks through it.

DEVIATION from the task text, deliberate: `mpi_run.sh` exports `MPICH_GPU_SUPPORT_ENABLED=1` under `srun` for a card
run and `=0` for a processor run (the text says 1 under `srun`): an executable without the card-aware library is
expected to stop at start-up when it is 1 [BACKGROUND, TO VERIFY ON DELTA].

REQUESTS (harness, yours; `run_scripts.md` section 7):
1. `harness/env/machines/delta.sh`: `SBATCH_ACCOUNT` and `SBATCH_MEM_PER_NODE` are no longer how `gpu_batch.sh` gets
   account and memory (it reads `SLURM_EXTRA` and `CPUS` now) and can go; add `CPU_PARTITION=cpu` and
   `CPU_SLURM_EXTRA=--account=<alloc>-delta-cpu --mem=<n>g`; `GPU_REQUEST=--gpus-per-node=1` if `--gres` is refused.
   The file sets `MPICH_GPU_SUPPORT_ENABLED=1` for every run: a processor MPI run not started through `mpi_run.sh`
   inherits it.
2. `HANDOFF-DELTA.md` section 5 can use `MPI=1 scripts/build_gpu.sh`, `HOST_ARCH=SPR GPU_ARCH=HOPPER90
   scripts/build_gpu.sh` and `scripts/mpi_run.sh` in place of `CMAKE_EXTRA` and the hand-written `sbatch --wrap`.
3. Handoff section 8 items 5 and 7 (`nrpic-queue`'s printed paths; a `cpu` launcher of `nrpic-run`) are not done here.
No planned run of this item needs a card (none above 38 GB).
