# Build and Slurm helpers

Machine: `anta` (2x A100 80 GB, reachable only through Slurm partition `preempt`:
1 h limit, 4 CPUs in total, preemption cancels jobs). Processor runs: serial
(`build_cpu.sh`) or threaded with OpenMP (`build_cpu_omp.sh`, section "Threaded processor
runs"); several MPI ranks with Open MPI 5.0.1 (`mpi_run.sh`). Every default of the scripts
is `anta`'s; what another machine needs is set in the environment: sections "Options of
the batch system" and "Other machines" (NCSA Delta).

| Script | Purpose |
|---|---|
| `build_gpu.sh [dir]` | Kokkos CUDA build for one A100 (sm_80), default `build_gpu/` |
| `build_cpu.sh [dir]` | serial CPU build, `-O2 -g`, asserts on, default `build_cpu/` |
| `build_cpu_omp.sh [dir]` | threaded CPU build (Kokkos OpenMP), `-O3 -DNDEBUG -g`, default `build_omp/` |
| `cpu_run.sh <rundir> <athinput or .rst> [args]` | one threaded processor run with placement and a log |
| `omp_places.py N` | `OMP_PLACES` of the N least busy cores of one NUMA node |
| `gpu_run.sh <rundir> <athinput or .rst> [args]` | one GPU run through `srun` (blocking) or `sbatch` |
| `gpu_batch.sh <listfile>` | several short GPU runs one after another in one job |
| `submit_chain.sh <rundir> <athinput> [args]` | self-resubmitting run across the time limit of a partition |
| `mpi_run.sh <rundir> <athinput or .rst> [args]` | one run on several MPI ranks, with `mpirun` or with `srun`; one card per rank for a card build |
| `_build.sh`, `_athena_job.sh` | internals of the scripts above |

## Building

```
scripts/build_gpu.sh                                  # built-in pgens -> build_gpu/src/athena
PROBLEM=z4c/z4c_one_puncture scripts/build_gpu.sh     # -> build_gpu-z4c_one_puncture/
DEBUG=1 scripts/build_cpu.sh                          # bounds checking -> build_cpu-debug/
scripts/build_cpu.sh                                  # -> build_cpu/src/athena (gdb-friendly)
```

- Toolchain: CUDA 12.6 (`CUDA_HOME` overrides), host `g++` 11.4, `Kokkos_ARCH_AMPERE80`
  and `Kokkos_ARCH_ICX` (Xeon 8360Y). Kokkos 4.7.02 also accepts CUDA 13.0
  (`CUDA_HOME=/usr/local/cuda-13.0` builds cleanly). 12.6 stays the default because it
  is the toolkit all the smoke tests were run with, and it needs no minor-version
  compatibility with the 580 driver (CUDA 13.0). `/usr/local/cuda-12.8` has no nvcc. The build directory gets a small compiler wrapper,
  `nvcc_wrapper_pinned`, that pins the toolkit, so a bare `make` in the build directory
  never picks up the default `nvcc` (13.2) from `PATH`.
- Re-running a script is an incremental rebuild (`cmake --build -j16`). cmake is re-run
  only when the options change; edits to `athenak/src/CMakeLists.txt` are picked up by
  make itself. Inside a build directory, `make -j16` works as well.
- `PROBLEM` and `DEBUG` select separate default directories, because `config.hpp`
  (included by every source file) changes with `PROBLEM`, and so does Kokkos's
  configuration with `DEBUG`.
- Other knobs: `JOBS` (capped at 16), `HOST_ARCH`, `CMAKE_EXTRA`, `RECONFIGURE=1`, and
  `ATHENAK_SRC` (build another source tree, e.g. a `git archive` snapshot).
- For another machine (all unset on `anta`; with none of them set the cmake argument list
  is what it was, so no existing build directory is configured again: run
  core-20261204-120445-173fb13, 44 stamps): `GPU_ARCH` (Kokkos card architecture, default
  `AMPERE80`; `HOPPER90` for an H200), `MPI=1` (`-DAthena_ENABLE_MPI=ON`; a GPU build in a
  Cray programming environment, where `PE_MPICH_GTL_DIR_nvidia80` and
  `PE_MPICH_GTL_LIBS_nvidia80` exist, also gets the linker flags of the card-aware MPI
  library; `GTL_ACCEL` names another accelerator target than `nvidia80`), and `CUDA_HOME`
  taken from the `nvcc` on `PATH` where `/usr/local/cuda-12.6` does not exist.
  `ARGS_ONLY=1 scripts/build_gpu.sh <dir>` prints the cmake argument list and creates,
  configures and builds nothing.
- The last line printed is the executable path. The full log is `<dir>/build.log`.
- A full GPU build takes about 190 s at `-j16`; a CPU build takes about 60 s.

Problem generators: a file compiled with `-DPROBLEM=<path under src/pgen>` defines
`ProblemGenerator::UserProblem()`, and `<problem>/pgen_name` is then ignored. A
built-in pgen is listed in `src/CMakeLists.txt`, declared in `src/pgen/pgen.hpp`, and
dispatched by name in `ProblemGenerator::CallProblemGenerator()` in `src/pgen/pgen.cpp`.
Every pgen must return early when `restart == true`, after re-enrolling its function
pointers; otherwise it overwrites the state just read from the restart file (the stock
`z4c_one_puncture.cpp` does exactly that).

## Single GPU runs

```
scripts/gpu_run.sh runs/test1 problems/foo/foo.athinput time/nlim=100
scripts/gpu_run.sh runs/test1 runs/test1/rst/foo.00002.rst          # restart
BATCH=1 TIME=00:50:00 scripts/gpu_run.sh runs/test2 foo.athinput    # sbatch, returns
```

- athena runs with its working directory set to `<rundir>` and with `-d <rundir>`, so
  all outputs land there. Relative paths in the input file are relative to `<rundir>`.
- The log is `<rundir>/athena.<timestamp>.log` (`athena.log` links to the latest). It
  starts with a header (host, job, GPU) and ends with a footer giving the exit status,
  the baseline GPU memory and the peak GPU memory (sampled every 0.5 s into
  `*.gpumem.csv`). The input file is copied into `<rundir>`.
- `ATHENA_EXE` selects the executable (default `build_gpu/src/athena`). With `BATCH=1`
  the executable is first copied into `<rundir>`, so rebuilding while the job waits in
  the queue does not change what runs.
- Inside an existing allocation that already sees a GPU, the script runs athena
  directly without a new `srun`.
- One job takes 1 GPU and 1 CPU; up to 4 such jobs fit the partition's CPU limit.

## Options of the batch system (one way, every script)

Every script that submits reads the same variables, and nothing else decides what the
batch system is asked for:

| Variable | Meaning | Default (`anta`) | Read by |
|---|---|---|---|
| `PARTITION` | partition of a card job | `preempt` | `gpu_run.sh`, `gpu_batch.sh`, `submit_chain.sh`, `mpi_run.sh` (card run) |
| `CPUS` | cores of the job (`-c`; per rank in `mpi_run.sh`) | 1 | the same four |
| `TIME` (`SLURM_TIME` in a chain) | time limit of the job | 00:30:00 (`gpu_batch.sh` 00:45:00, chain 00:59:00) | the same four, `cpu_run.sh` |
| `JOB_NAME` | job name | per script | all |
| `GPU_REQUEST` | the card request, words split at blanks; `none`: no card option | `--gres=gpu:1` (`mpi_run.sh`: `--gpus-per-task=1` under `srun`, `--gres=gpu:NP` under `mpirun`) | the same four |
| `SLURM_EXTRA` | every further option of a card job, split at blanks: `--account=`, `--mem=`, `--qos=`, `-N 1`, ... | empty | the same four |
| `CPU_PARTITION`, `CPU_SLURM_EXTRA` | the same two for a processor job (its own partition and, on Delta, its own account) | `cpu`, empty | `cpu_run.sh` with `CPU_LAUNCH`, `mpi_run.sh` (processor run) |

- Account and memory go into `SLURM_EXTRA` (`CPU_SLURM_EXTRA`), not into `SBATCH_ACCOUNT`,
  `SBATCH_MEM_PER_NODE` and the like: `submit_chain.sh` removes every `SLURM_*` and
  `SBATCH_*` variable before each `sbatch` (a job's own would otherwise shape its
  successor), so what travels in `SBATCH_*` never reaches a chain. `gpu_run.sh` and
  `gpu_batch.sh` leave `SBATCH_*` to `sbatch` as before; do not rely on it.
- A chain records `PARTITION`, `CPUS`, `SLURM_TIME`, `JOB_NAME`, `SLURM_EXTRA` and (when
  given) `GPU_REQUEST` in `chain/config.sh` at start, and every hand-over from inside a job
  asks with the recorded values, whatever the job's environment holds. A resume (the start
  command again) writes `config.sh` anew from the environment of that call.
- Changes against the scripts of release core-v0.13 (branch `core/delta-port`, batch 75;
  `tracks/core/interfaces/run_scripts.md`): `GPU_REQUEST` is new
  everywhere; `gpu_batch.sh` now passes `CPUS` (it asked a fixed `-c 1`) and `SLURM_EXTRA`
  (it passed none). With `GPU_REQUEST` unset, and for `gpu_batch.sh` also `CPUS` and
  `SLURM_EXTRA` unset, every `sbatch` and `srun` argument list is string for string the old
  one (run core-20261204-120254-2334028: eleven cases, the scripts of 5189a5176 against the
  changed ones in one directory, and a mutant as control).
- Test without Slurm or AthenaK: `python3 scripts/tests/test_batch_options.py --base REV
  --out DIR` (argument lists before and after, the new variables),
  `scripts/tests/test_mpi_run.py --out DIR` (launcher lines of `mpi_run.sh`),
  `scripts/tests/test_build_args.py --base REV --out DIR --stamps '<glob of build
  directories>'` (cmake argument lists).

## Several MPI ranks: `mpi_run.sh`

```
ATHENA_EXE=<MPI build> NP=4 scripts/mpi_run.sh runs/x problems/tests/mpi_cluster.athinput \
    particles/particle_file=/abs/path/cluster.nrp problem/comp0_file=/abs/path/cluster.tab
```

- Builds: `MPI=1 scripts/build_cpu.sh <dir>` (processors), `MPI=1 scripts/build_gpu.sh
  <dir>` (cards). What runs on several ranks and what stops there:
  `tracks/core/interfaces/mpi.md`.
- The ranks start with `mpirun --bind-to none -np NP [MPIRUN_EXTRA] <exe> ...` (Open MPI,
  `anta`) or, where the program `MPIRUN` (default `mpirun`) does not exist or with
  `MPI_LAUNCH=srun`, with `srun -n NP -c CPUS [SRUN_EXTRA] <exe> ...` (Cray MPICH has no
  `mpirun`). With `mpirun`, `NP=2` and nothing else set the line is that of the releases'
  MPI smoke test and the run writes the same bytes (run core-20261204-120501-e7a0c8a: 18 of
  18 output files, with the smoke line run twice as control).
- Card build: `GPUS_PER_RANK=1` gives each rank one card. Under `mpirun` every rank starts
  through `tracks/core/analysis/mpi/gpu_bind.sh` (rank r sees the r-th card of the job);
  under `srun` the step asks `GPU_REQUEST` (default `--gpus-per-task=1`) and
  `MPICH_GPU_SUPPORT_ENABLED=1` is exported. A processor run under `srun` exports
  `MPICH_GPU_SUPPORT_ENABLED=0`.
- Blocking by default: inside a job that holds NP tasks, or (`mpirun`) on `anta`'s
  unscheduled processors (the caller keeps the limit of six cores); `srun` outside a job
  opens its own allocation with the options of the section above. `BATCH=1` submits a job
  of NP tasks (and the cards) that runs the same script, with the executable copied into
  the run directory first. The log has the header and footer of the other scripts.
- Not there: chains of MPI runs (`submit_chain.sh` starts one process), threads inside
  ranks (`_athena_job.sh` sets `OMP_NUM_THREADS=1`).

## Long runs: `submit_chain.sh`

```
ATHENA_EXE=build_gpu/src/athena scripts/submit_chain.sh runs/os_collapse problems/os/os.athinput
scripts/submit_chain.sh --status runs/os_collapse
scripts/submit_chain.sh --stop   runs/os_collapse      # cancel, never resubmit
```

Each segment is one sbatch job (1 GPU, 1 CPU, Slurm `-t 00:59:00`) that runs
`athena ... -t 00:50:00`. The first segment uses `-i <input>`; later segments use
`-r <newest rst/*.rst>`. Extra arguments are passed to every segment, so for example
`time/tlim=200` extends a run. The chain is driven by AthenaK's own termination
messages:

| Segment ends with | Action |
|---|---|
| `Terminating on time limit` / `... cycle limit` | DONE |
| `Terminating on wall clock limit` (a restart file was written by Finalize) | resubmit |
| SIGTERM: preemption, Slurm time-out, `scancel` | resubmit from the newest restart (not after `--stop`) |
| the executable killed from outside the job: exit 137 or 143, no `Terminating on` line, no signal to the job (another project's `pkill -x athena`) | resubmit from the newest restart, at most `MAX_OUTSIDE_KILLS` (2) times in a row; the count restarts after a segment that ends normally (decision 0021 item 6) |
| restart read error ("restart file is broken", truncated `.prt`, ...) | rename it `*.rst.bad`, retry with the next-newest |
| nonzero exit, no termination message, no progress, NaN/Inf in the last history line, a history `Volume` column below half its initial value, `CHECK_CMD` failing | FAILED, no resubmission |

Requirements and behaviour:
- The input must contain a restart output block, for example
  `<output9>` with `file_type = rst` and `dcycle = 2000` (or `dt = ...`). The script
  refuses inputs without one. On a preemption an executable with the handler of
  `utils/term_signal.cpp` (release v0.7; `core_step-limit`) finishes its cycle and
  writes a restart file inside the 30 s Slurm gives; the job resubmits at once and then
  waits for it. An older executable loses the work since its last dump, as before.
- Segments: `MAX_SEGMENTS` caps the attempts that count. An attempt cut by a signal
  (SIGTERM to the job, a kill from outside) before it has run for `ATHENA_WALL` does not
  count (`chain/uncounted`; `--status` prints both numbers). At most `MAX_TERM_IN_A_ROW`
  (20) attempts in a row may end by SIGTERM. When the last counted segment ends without
  finishing the run the chain is FAILED "MAX_SEGMENTS=N reached" in that job; no job is
  queued only to say so, and the start command is refused until `MAX_SEGMENTS` is raised.
- The executable is copied to `<rundir>/chain/athena` at start, so rebuilding does not
  change the binary that reads the chain's restart files. To change the binary or the
  arguments, `--stop`, then run the start command again: it resumes from the newest
  restart. The same command resumes a FAILED chain after a fix.
- The copy runs as `<rundir>/chain/<PROC_NAME>`, a hard link to `chain/athena`, so the
  process is not named `athena` and a kill by name (`pkill -x athena`, `pkill athena`,
  `killall athena`) does not reach it. `PROC_NAME` defaults to `nrc-<8 hex digits of the
  rundir path>`; a name with `athena` in it is refused. A wrapper script as `ATHENA_EXE`
  that `exec`s another binary runs under that binary's name (the start prints a
  warning): a wrapper should exec a copy or link of the binary with a name of its own.
  Find a chain's process with `pgrep -x nrc-<hash>` (the name is in `chain/config.sh`).
- State is in `<rundir>/chain/`: `STATUS`, `events.log`, per-segment athena logs
  `segNNN.job<id>.aN.log` (`latest.log`), `slurm-<id>.out`, `config.sh`.
- Environment at start: `ATHENA_WALL` (default 00:50:00), `SLURM_TIME` (00:59:00),
  `CPUS` (1), `MAX_SEGMENTS` (100), `JOB_NAME`, `PROC_NAME`, `MAX_OUTSIDE_KILLS` (2),
  `MAX_TERM_IN_A_ROW` (20), `KEEP_RST`, `KEEP_RST_LIST`, `GPU_REQUEST`, `SLURM_EXTRA`
  (account and memory travel here: section "Options of the batch system"), and `CHECK_CMD`
  (a shell command run after each normally ended segment, with `$1` = rundir; a
  nonzero exit marks the chain FAILED).
- Test without Slurm or AthenaK: `python3 scripts/tests/test_submit_chain.py --out DIR`
  (fake `sbatch`, a fake executable that kills its own process id or signals the job;
  runs core-20261121-080619-6a0793f and, with the scenarios of preempted attempts,
  core-20261125-000640-5c4b644).
- The marker of the shared card queue (`NRPIC_QUEUE_DISPATCH`, every `NRPIC_QUEUE_*`
  variable) is removed at the top of `gpu_run.sh`, `gpu_batch.sh`, `submit_chain.sh` and
  `_athena_job.sh` (and again in the chain's sbatch call), so no job, srun step or
  executable carries it and no job can pass for the dispatcher (decision 0037 item 4); a
  chain still submits its own next segment. A `--cmd` wrapper of the queue tests its
  dispatch with `harness/bin/nrpic-queue check-dispatch`, never with the variable. Test
  with the fake Slurm of `harness/tests/rc_fixture.py`, the scripts before the change as
  a control: `python3 scripts/tests/test_queue_marker.py --old DIR --out DIR`.
- Z4c NaNs do not show up as `nan` in the history: `HistoryOutput` sums only cells with
  `chi >= excise_chi`, so NaN cells drop out, the norms go to 0, and `Volume` collapses.
  That is why the `Volume` check exists. Use `CHECK_CMD` for anything problem-specific.

## Restart caveats found in the smoke tests (`runs/smoke/`)

- Every wall-clock stop writes all outputs once at the stop time. Up to release
  core-v0.3 this advanced each `dt`-based output's `last_time` by `dt`, so the next
  scheduled output of each kind was skipped after the restart (outputs at t = 34.625
  instead of t = 35, for example). Corrected in `Driver::Finalize` (work package dfix,
  test T2, run core-20261115-154901-d8ad7ec): the extra output leaves the schedule
  unchanged, and the continued run writes every scheduled output.
- History files are appended to. After a preemption, the lines between the last
  restart dump and the kill appear twice, and every restart adds a new header block.
  When analysing, de-duplicate by time and keep the last occurrence.
- The history file of a Z4c run is called `<basename>.z4c.user.hst` (a missing `break`
  in `outputs/history.cpp`).
- A Z4c restart is not bitwise reproducible. It agrees with an uninterrupted run to
  about 1e-12 relative after one cycle. Uninterrupted GPU runs without particle
  deposit are bitwise reproducible; with deposit they are not: the order of the
  atomic additions changes from run to run, and two runs of one executable differ from
  the first step on (1e-16 growing to 1e-13; runs core-20261115-033115-b7b431d and
  core-20261115-033228-b7b431d, and cases c3-c5 of core-20261115-135312-a6e5c46). A
  byte regression on a card therefore compares only runs without deposit, or compares
  the difference between two executables with the scatter between two runs of one.
- Default parameters are stored in the restart file as text with 6 significant digits
  (`ParameterInput::GetOrAddReal`), so a default real with more digits comes back
  rounded after a restart. Put such values in the input file explicitly.

## Threaded processor runs (`build_cpu_omp.sh`, `cpu_run.sh`)

```
scripts/build_cpu_omp.sh                         # -> build_omp/src/athena (Kokkos OpenMP)
OMP_OPT=debug scripts/build_cpu_omp.sh build_omp_o2   # flags of the serial build (-O2 -g)
DEBUG=1 scripts/build_cpu_omp.sh                 # Kokkos debug mode, View bounds checks
THREADS=6 scripts/cpu_run.sh runs/x problems/foo/foo.athinput time/nlim=100
```

- The build is `_build.sh omp`: `Athena_ENABLE_OPENMP=ON`, Kokkos OpenMP as the default
  and host space, Serial not compiled in, g++ 11.4, `-O3 -DNDEBUG -g`, `Kokkos_ARCH_ICX`.
  The serial build (`build_cpu.sh`) is unchanged and stays the reference for byte
  comparisons with earlier processor runs.
- Set the thread count explicitly (`OMP_NUM_THREADS`; the OpenMP default is all 144
  hardware threads) and keep within six cores per session (decision 0019, CLAUDE.md);
  `cpu_run.sh` defaults to `THREADS=6`.
- Through the batch system, where login nodes are not for runs: `CPU_LAUNCH=srun`
  (blocking) or `CPU_LAUNCH=sbatch` (returns) runs `cpu_run.sh` in a job of `THREADS`
  cores on `CPU_PARTITION` (default `cpu`) with `TIME`, `JOB_NAME` and `CPU_SLURM_EXTRA`;
  in the job the threads are bound to the cores Slurm gave it (`PLACES=cores`,
  `OMP_PROC_BIND=close`) unless `PLACES` is set. The default, `CPU_LAUNCH=local`, is the
  script of the earlier releases.
- Placement: `cpu_run.sh` (default `PLACES=auto`) binds the threads to the least busy
  physical cores of one NUMA node, chosen by `omp_places.py` when the run starts
  (`OMP_PROC_BIND=true`). Do not use `OMP_PLACES=cores` with `OMP_PROC_BIND=spread|close`:
  every job of every session is then bound to the same cores. Two runs started at the
  same moment must not each call `omp_places.py` (they pick the same cores): choose 2n
  cores once and split them (`tracks/core/omp/scaling_series.sh`, function `split4`).
- Reproducibility (tracks/core/interfaces/threaded_build.md, section 4): without deposit a
  threaded run repeats itself byte for byte and equals one thread of the same executable
  in every evolved field; with deposit (atomic additions) it repeats only to rounding,
  like a card run; `<particles> deposit_threads = private` makes it repeat byte for byte
  at a fixed thread count. The threaded executable with one thread is a different program
  from the serial build (other flags) and agrees with it to rounding, not byte for byte.
  Restarts are exact under threads: a continued run equals the uninterrupted one datum
  for datum at one thread and with `private` (with atomic additions to rounding). The
  gas multigrid depends on the thread count through the rounding of the plain sum of its
  volume mean (no race); results agree to the solver tolerance.
- Speed (tracks/core/interfaces/threaded_build.md, sections 5 and 6): six threads are 4.4
  to 5.8 times one thread; one A100 is 72 to 90 times six threads for runs with Z4c and
  11.9 times for the periodic Newtonian mode; the Newtonian mode with isolated
  boundaries is 1.6 times faster on six threads than on a card.

## Other machines: NCSA Delta

Nothing below has been run on Delta by anyone of this program (decision 0087;
`HANDOFF-DELTA.md` sections 3 and 5 hold the facts of Delta's documentation and the
commands of the first day). Each line is what the scripts were given for it and is marked
[TO VERIFY ON DELTA]; the tests of `scripts/tests/` cover the argument lists the scripts
emit, with a fake Slurm, not what Delta's Slurm, modules and MPI do with them.

Builds (on a compute node; `module reset` gives PrgEnv-gnu, gcc-native/13.2,
cudatoolkit/25.3_12.8, cray-mpich, craype-accel-nvidia80):

```
export HOST_ARCH=ZEN3 JOBS=16                         # EPYC 7763 of the A100 and A40 nodes
scripts/build_cpu.sh .work/build_cpu_v13               # serial
scripts/build_cpu_omp.sh .work/build_omp_v13           # threaded
scripts/build_gpu.sh .work/build_gpu_v13               # A100 or A40; CUDA_HOME from the nvcc on PATH
MPI=1 scripts/build_cpu.sh .work/build_cpu_mpi_v13     # several ranks, processors
MPI=1 scripts/build_gpu.sh .work/build_gpu_mpi_v13     # several cards
ldd .work/build_gpu_mpi_v13/src/athena | grep gtl      # expect libmpi_gtl_cuda.so
HOST_ARCH=SPR GPU_ARCH=HOPPER90 scripts/build_gpu.sh .work/build_gpu_h200_v13   # on an H200 node
ARGS_ONLY=1 MPI=1 scripts/build_gpu.sh .work/build_gpu_mpi_v13   # what cmake would be given
```

| Setting | Why | Status |
|---|---|---|
| `CUDA_HOME` unset | `/usr/local/cuda-12.6` does not exist there, so `_build.sh` takes the directory two levels above `command -v nvcc` (the cudatoolkit module); if the module's layout has no `bin/nvcc` under it, the script stops with "no nvcc in CUDA_HOME": set `CUDA_HOME` by hand | [TO VERIFY ON DELTA] |
| `HOST_ARCH=ZEN3`; `SPR` on the H200 nodes | the default `ICX` is `anta`'s Ice Lake; code for it may not run on an EPYC | [TO VERIFY ON DELTA] |
| `GPU_ARCH=HOPPER90` for an H200 | the default `AMPERE80` (sm_80) serves A100 and A40 | [TO VERIFY ON DELTA] |
| `MPI=1` | `-DAthena_ENABLE_MPI=ON`; for a GPU build `-DCMAKE_EXE_LINKER_FLAGS="$PE_MPICH_GTL_DIR_nvidia80 $PE_MPICH_GTL_LIBS_nvidia80"` when the two variables exist (craype-accel-nvidia80 loaded). If CMake does not find MPI under the `nvcc_wrapper`: `CMAKE_EXTRA="-DMPI_CXX_COMPILER=$(command -v mpicxx)"` (handoff, likely failure (a)); on an H200 node the accelerator target may have another name: `GTL_ACCEL=<name>` | [TO VERIFY ON DELTA] |
| gcc 13.2 against 11.4 | a refusal of the source goes to core as a patch of `athenak/src/` (handoff, likely failure (b)) | [TO VERIFY ON DELTA] |

Runs:

```
export PARTITION=gpuA100x4 CPUS=16 SLURM_EXTRA="--account=<alloc>-delta-gpu --mem=60g"
export CPU_PARTITION=cpu CPU_SLURM_EXTRA="--account=<alloc>-delta-cpu --mem=32g"
BATCH=1 TIME=00:20:00 ATHENA_EXE=.work/build_gpu_v13/src/athena \
  scripts/gpu_run.sh scratch/orch/first_card problems/tests/z4c_bench.athinput time/nlim=20
TIME=47:45:00 ATHENA_EXE=.work/build_gpu_v13/src/athena scripts/gpu_batch.sh <listfile>
SLURM_TIME=47:45:00 ATHENA_WALL=47:15:00 KEEP_RST=3 ATHENA_EXE=.work/build_gpu_v13/src/athena \
  scripts/submit_chain.sh <rundir> <deck with a restart output block>
CPU_LAUNCH=srun THREADS=16 TIME=01:00:00 ATHENA_EXE=.work/build_omp_v13/src/athena \
  scripts/cpu_run.sh <rundir> <deck>
# four cards of one node (no mpirun on Delta: the script takes srun)
BATCH=1 GPUS_PER_RANK=1 NP=4 TIME=00:30:00 SLURM_EXTRA="--account=<alloc>-delta-gpu --mem=240g -N 1" \
  SRUN_EXTRA="--gpu-bind=verbose,per_task:1" ATHENA_EXE=.work/build_gpu_mpi_v13/src/athena \
  scripts/mpi_run.sh scratch/orch/mpi4 problems/tests/z4c_bench.athinput time/nlim=20
# processor ranks: NP=8 CPU_SLURM_EXTRA="--account=<alloc>-delta-cpu --mem=32g" ATHENA_EXE=<MPI cpu build> scripts/mpi_run.sh ...
```

| Setting | Why | Status |
|---|---|---|
| `SLURM_EXTRA="--account=<alloc>-delta-gpu --mem=60g"` | every job on Delta names an account; the default memory is 1000 MB per core, too little for the restart output of a 256^3 run. One quarter of an A100 node is 16 cores and 60 GB | [TO VERIFY ON DELTA] |
| `PARTITION=gpuA100x4` (`gpuA40x4`, `gpuH200x8`; `gpuA100x4-preempt`, `gpuA40x4-preempt` at half the charge for chains) | 48 hours per job, so most chains of `anta` are one job; a chain still serves longer runs and the preempt partitions (SIGTERM, then five minutes: an executable from core-v0.7 on writes its restart file and the chain resubmits itself; no `--requeue`) | [TO VERIFY ON DELTA] |
| `GPU_REQUEST=--gpus-per-node=1` if `--gres=gpu:1` is refused | Delta's examples use `--gpus-per-node`; the scripts' default is `anta`'s `--gres=gpu:1` (handoff, likely failure (c)) | [TO VERIFY ON DELTA] |
| `SLURM_TIME=47:45:00 ATHENA_WALL=47:15:00` | a chain segment below the 48 hours, the executable's own stop half an hour before | [TO VERIFY ON DELTA] |
| `CPU_PARTITION=cpu`, `CPU_SLURM_EXTRA="--account=<alloc>-delta-cpu ..."` | processor work heavier than a minute runs in a job of the `cpu` partition, never on a login node; processor jobs are charged to the `-delta-cpu` account, so the card job's `SLURM_EXTRA` must not be reused for them | [TO VERIFY ON DELTA] |
| `mpi_run.sh` takes `srun` | no `mpirun` on Delta; `srun --gpus-per-task=1` gives each rank its card (no `gpu_bind.sh`) | [TO VERIFY ON DELTA] |
| `MPICH_GPU_SUPPORT_ENABLED=1` (set by `mpi_run.sh` for `GPUS_PER_RANK=1`) | Cray MPICH passes device buffers only with it; without it a segmentation fault. `mpi_run.sh` sets 0 for a processor run: an executable without the card-aware library is expected to stop at start-up when the variable is 1, as the machine file `harness/env/machines/delta.sh` sets it for every run | [TO VERIFY ON DELTA] |
| `PLACES=cores` inside a job of `cpu_run.sh` | `omp_places.py` looks at the whole node, a job owns only its cores | [TO VERIFY ON DELTA] |
| inside `gpu_batch.sh`'s job each run starts directly | `gpu_run.sh` opens no step when `nvidia-smi -L` sees a card in the job | [TO VERIFY ON DELTA] |

No output of `anta` is expected byte for byte on Delta (another compiler, host architecture
and MPI): the tests of the port are D1 to D10 of `HANDOFF-DELTA.md` section 6.
