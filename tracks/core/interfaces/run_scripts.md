# Run and build scripts on a machine other than `anta` (source item delta-port)

Branch `core/delta-port` (batch 75, 2026-12-04; decision 0087 item 6; `HANDOFF-DELTA.md`
section 8 items 2 to 4). No change under `athenak/src/`: the source tree is that of release
core-v0.13 (tree 08f070fa), so the executables are the release's. What changed is
`scripts/`. Users' text: `scripts/README.md`, sections "Options of the batch system",
"Several MPI ranks" and "Other machines: NCSA Delta". Journal with predictions and
outcomes: `tracks/core/JOURNAL-delta-port.md`.

Labels: [VERIFIED] by the run named; [TO VERIFY ON DELTA] nothing here was run on Delta, and
the tests of `scripts/tests/` see only the argument lists the scripts emit, against a fake
Slurm, a fake cmake and Open MPI on `anta`.

## 1. One way to pass options of the batch system

| Variable | Default | `gpu_run.sh` | `gpu_batch.sh` | `submit_chain.sh` | `mpi_run.sh` | `cpu_run.sh` |
|---|---|---|---|---|---|---|
| `PARTITION` | `preempt` | read | read | read, kept in `chain/config.sh` | card run | - |
| `CPUS` | 1 | read | **new** (was a fixed `-c 1`) | read, kept | per rank | (`THREADS`) |
| `TIME` / `SLURM_TIME` | per script | read | read | `SLURM_TIME`, kept | read | with `CPU_LAUNCH` |
| `JOB_NAME` | per script | read | read | read, kept | read | with `CPU_LAUNCH` |
| `GPU_REQUEST` | `--gres=gpu:1` | **new** | **new** | **new**, kept when given | **new** (`--gpus-per-task=1` under `srun`, `--gres=gpu:NP` under `mpirun`) | - |
| `SLURM_EXTRA` | empty | read | **new** (passed none) | read, kept | card run | - |
| `CPU_PARTITION`, `CPU_SLURM_EXTRA` | `cpu`, empty | - | - | - | processor run | **new**, with `CPU_LAUNCH=srun\|sbatch` |

- `GPU_REQUEST`: the card request in place of the fixed `--gres=gpu:1`; split at blanks;
  `none` gives no card option. Delta's examples use `--gpus-per-node=1` [TO VERIFY ON DELTA
  whether `--gres=gpu:1` is refused there].
- Account and memory travel in `SLURM_EXTRA`. `submit_chain.sh` still removes every
  `SLURM_*` and `SBATCH_*` variable before each `sbatch` (unchanged; its header now says
  so): `SBATCH_ACCOUNT`, `SBATCH_MEM_PER_NODE` never reach a chain. `gpu_run.sh` and
  `gpu_batch.sh` leave `SBATCH_*` to `sbatch`, as before.
- A chain writes `GPU_REQUEST=...` into `chain/config.sh` only when the variable was set at
  start (as `KEEP_RST`), so the config of a chain started as before has the bytes it had;
  in a job the value comes from `config.sh` alone (the job's environment is ignored, as for
  `KEEP_RST`). A chain started by an earlier script (no such line) asks `--gres=gpu:1`.
- Processor jobs have their own two variables because their partition and, on Delta, their
  account (`<alloc>-delta-cpu`) differ from the card jobs' (`<alloc>-delta-gpu`): the card
  job's `SLURM_EXTRA` is deliberately not reused for them.

HARD CONDITION of the task, [VERIFIED] run core-20261204-120813-b220f2a (33 of 33 checks;
figure `t1/fig_batch_options.png`, looked at): with none of the new variables set
(`GPU_REQUEST`; for `gpu_batch.sh` also `CPUS` and `SLURM_EXTRA`; `CPU_LAUNCH`) the scripts
of the base commit 5189a5176 and the changed ones, run in the same directory against the
fake Slurm of `harness/tests/rc_fixture.py`, emit the same 16 `sbatch` and `srun` calls in
eleven cases, argument list for argument list as strings, with the same `SBATCH_*`
variables visible to each call, and write the same `chain/config.sh` (two chains). Control:
a mutant whose default card request is `--gpus-per-node=1` differs in every case that
submits. New variables: 18 calls in twelve cases equal the lists written in the test
beforehand.

One expectation of mine was wrong and is corrected in the test (journal entry 2): the step
a run opens inside `gpu_batch.sh`'s job does not carry `SLURM_EXTRA` under the fake Slurm,
because the fake `sbatch` drops every `SLURM_*` variable from the job's environment,
`SLURM_EXTRA` among them (the recorder shows the variable at `sbatch` and not in the job).
A real `sbatch` hands the caller's environment on [TO VERIFY ON DELTA; it matters only for
a job that sees no card].

## 2. `scripts/_build.sh`

| Variable | Effect | Default |
|---|---|---|
| `CUDA_HOME` unset | `/usr/local/cuda-12.6` where that directory exists (`anta`); else two levels above `command -v nvcc`; else the build stops | as before on `anta` |
| `GPU_ARCH` | `-DKokkos_ARCH_<GPU_ARCH>=ON` of the GPU build | `AMPERE80` (was fixed); `HOPPER90` for an H200 |
| `MPI=1` | `-DAthena_ENABLE_MPI=ON` in place of `OFF`; for a GPU build, when `PE_MPICH_GTL_DIR_<accel>` and `PE_MPICH_GTL_LIBS_<accel>` exist (`<accel>` = `GTL_ACCEL`, default `nvidia80`), also `-DCMAKE_EXE_LINKER_FLAGS="<dir> <libs>"`, placed before `CMAKE_EXTRA` | off |
| `ARGS_ONLY=1` | print the cmake argument list (the lines of `.configure_args`) and stop; nothing is created | off |

HARD CONDITION, [VERIFIED] run core-20261204-120957-5f99f1b (27 of 27 checks; figure
`t2/fig_build_args.png`, looked at): (a) base and changed script give a fake `cmake` the
same calls in ten cases (gpu, cpu, omp; default directory, DEBUG, PROBLEM, CMAKE_EXTRA,
HOST_ARCH, CUDA_HOME, OMP_OPT; a second call builds without configuring); (b) 45 stamps
`.configure_args` of existing build directories were copied and read, none touched (19
processor, 24 card, 2 threaded; `.work/build_*` of the main checkout with every release
directory `build_{gpu,cpu}_v03` to `_v13`, the trial clone of release v0.13 with its MPI and
contraction-off builds, `wt/core-s3`): for 44 of them the changed script prints, for that
very directory, the lines of the stamp, and a scratch directory seeded with the stamp is
not configured again (only `cmake --build`). The 45th, `.work/build_gpu_dev`, carries a
line of an older `_build.sh` (`-DKokkos_ENABLE_DEBUG_DUALVIEW_MODIFY_CHECK=OFF`); the base
script configures it again too. (c) Twelve cases of the new variables equal the lists
written beforehand (H200; MPI on processors and cards with and without the Cray variables;
another accelerator target; `CMAKE_EXTRA` last; the toolkit from `PATH`; `CUDA_HOME` wins;
refusals).

Not verified: that these arguments build on Delta (gcc 13.2, cudatoolkit 12.8, Cray MPICH;
whether CMake finds MPI under the `nvcc_wrapper` without `-DMPI_CXX_COMPILER`; the layout of
the cudatoolkit module; the name of the accelerator target on the H200 nodes)
[TO VERIFY ON DELTA]. `HOST_ARCH` keeps its default `ICX`: on Delta it must be set (`ZEN3`,
`SPR`).

## 3. `scripts/mpi_run.sh` (new)

`scripts/mpi_run.sh <rundir> <athinput | file.rst> [athena args]`; variables and the two
launcher lines: `tracks/core/interfaces/mpi.md` section 7.1 and the script's header.

[VERIFIED] run core-20261204-121018-1e81eb4 (14 of 14 checks; figure `t3/fig_mpi_run.png`,
looked at): with Open MPI's `mpirun`, two ranks, `athena_cpu_mpi` of release core-v0.13 and
the deck of the MPI smoke test, the script's run writes the 18 output files of the smoke
test's own command line byte for byte (logs and restart files apart, as the smoke test
compares; six restart files each); the smoke line run a second time is the control and also
equals the first in 18 of 18 files; the launcher line in the script's log is the smoke
line. Wall time 9.4, 9.6 and 9.5 s. Against the fake Slurm: the `srun` step inside a job
and outside one, processor and card run, the job of `BATCH=1` with its step, the `mpirun`
line with `gpu_bind.sh`, a restart input, three refusals; `MPICH_GPU_SUPPORT_ENABLED` is 1
in the step of a card run and 0 in that of a processor run.

Deviation from the task's wording, deliberate: the task says "MPICH_GPU_SUPPORT_ENABLED=1
exported under srun"; the script exports 1 for a card run (`GPUS_PER_RANK=1`) and 0 for a
processor run, because Cray MPICH stops an executable without the card-aware library at
start-up when the variable is 1 [BACKGROUND, not from a source of this repository;
TO VERIFY ON DELTA], and `harness/env/machines/delta.sh` sets it to 1 for every run.

Not verified: any run under `srun` with a real MPI; a card run started by this script
(under either launcher); more than two ranks through the script; a job of `BATCH=1` on a
real Slurm. Not done: chains of MPI runs; threads inside ranks.

## 4. `scripts/cpu_run.sh` through the batch system (new mode)

`CPU_LAUNCH=srun` (blocking) or `sbatch` (returns): the script runs itself in a job of
`THREADS` cores; in the job `PLACES` defaults to `cores` with `OMP_PROC_BIND=close`.
`CPU_LAUNCH` unset: the script of release core-v0.13 (no `sbatch`, no `srun`: case K of
run core-20261204-120813-b220f2a). Tested against the fake Slurm only (cases N11, N12).
[TO VERIFY ON DELTA]: the placement inside a real job; `sbatch` running the spooled copy
(the script then finds its directory through `NRPIC_SCRIPTS`, which the fake does not
exercise).

## 5. Nothing else broke

[VERIFIED] run core-20261204-121100-2e101c0: `scripts/tests/test_submit_chain.py`,
`test_keep_rst.py --base 7a8da8c8a` (new script against the one before `KEEP_RST`: same
statuses, jobs, files, `config.sh` and events with the option absent) and
`test_queue_marker.py` (control: the scripts of 367021876) each end `TEST PASS`.
Run core-20261204-121201-d4126a6: `python3 -I harness/tests/test_nrpic_run.py`, 162 of 162
(it launches `gpu_batch.sh` and `submit_chain.sh` of this checkout through its fixture).

## 6. Lines of shared files touched (for the merge into `core/nrpic`)

New files: `scripts/mpi_run.sh`, `scripts/tests/test_batch_options.py`,
`test_build_args.py`, `test_mpi_run.py`, this file, `tracks/core/JOURNAL-delta-port.md`,
`tracks/core/HANDOFF-delta-port.md`. Changed (line ranges of the new files, `first,count`):
`scripts/gpu_run.sh` 2; 21,9; 50,6; 82; 94. `scripts/gpu_batch.sh` 2; 12,9; 36,11.
`scripts/submit_chain.sh` 2; 8; 65,12; 99,2; 102; 298,3; 317,3. `scripts/cpu_run.sh` 2,2;
13,8; 25,6; 44,3; 50; 61,20. `scripts/_build.sh` 10,14; 42; 44,3; 68,8; 83; 94,13; 115; 135;
150; 154,9; 198,5. `scripts/build_gpu.sh` 12,3; `build_cpu.sh` 12,2; `build_cpu_omp.sh` 12.
`scripts/README.md` (first paragraph, the table of scripts, "Building", two new sections
before "Long runs", one line in it, one item in "Threaded processor runs", the new last
section). `tracks/core/interfaces/mpi.md` 274,35 (new subsection 7.1). `_athena_job.sh`,
`omp_places.py` and the three older tests are unchanged.

## 7. For the harness (owner orch; not edited here)

1. `harness/env/machines/delta.sh`: with this branch `gpu_batch.sh` reads `CPUS` and
   `SLURM_EXTRA`, so its lines `SBATCH_ACCOUNT`, `SBATCH_MEM_PER_NODE` are no longer the
   way for that script and can go; add `CPU_PARTITION=cpu` and
   `CPU_SLURM_EXTRA=--account=<alloc>-delta-cpu --mem=<n>g`; add
   `GPU_REQUEST=--gpus-per-node=1` if `--gres=gpu:1` is refused there.
2. The same file sets `MPICH_GPU_SUPPORT_ENABLED=1` for every run: a processor MPI run
   started otherwise than through `scripts/mpi_run.sh` inherits it (section 3).
3. `HANDOFF-DELTA.md` section 5 can use `MPI=1`, `GPU_ARCH=HOPPER90` and
   `scripts/mpi_run.sh` in place of `CMAKE_EXTRA` and the hand-written `sbatch --wrap`
   (`scripts/README.md`, "Other machines", has the lines).
4. Section 8 item 5 of the handoff (`harness/bin/nrpic-queue` prints `/data/haiyangw/nrpic`)
   and item 7 (a launcher of `nrpic-run` that wraps a local command in a `cpu` job) are the
   harness's and are not done here; `CPU_LAUNCH` of `cpu_run.sh` is the script-side piece
   for item 7, for threaded AthenaK runs only.
