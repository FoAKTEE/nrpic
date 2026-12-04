# Journal of the source item "delta-port" (branch `core/delta-port`, slot `wt/core-s2`)

Batch 75, 2026-12-04, one Fable session. Task: machine-neutral run scripts for the port to
NCSA Delta (`HANDOFF-DELTA.md` sections 3, 5 and 8 items 2 to 5; decision 0087 item 6). No
change under `athenak/src/`; processors only; nothing is run on Delta from here. Labels:
[VERIFIED] read at the locator or measured in the run named, [DOC] Delta's documentation as
the handoff quotes it, [JUDGEMENT], [TO VERIFY ON DELTA] what only Delta can test.

## Entry 0 (11:50Z): state

`git switch -c core/delta-port origin/core/nrpic` (d11bfcf64), then `git merge --no-edit
origin/main` (b141e3e07): clean, merge commit 5189a5176. The slot was on `core/noise-level2`,
clean; nothing was renamed. `git rev-parse HEAD:athenak/src` = `main:athenak/src` =
`core-v0.13:athenak/src` = 08f070fa: the source tree is that of release core-v0.13, so no
executable is built here (CLAUDE.md: "If you change no source, do not build"); the tests use
`scratch/core/exe/core_nrpic_v13/athena_cpu_mpi` and the fake programs of the tests. No pause
flag at 11:49Z.

What the scripts do today [VERIFIED by reading, at 5189a5176]:

| Script | Call it emits | Options of the batch system it reads |
|---|---|---|
| `gpu_run.sh` (BATCH=1) | `sbatch --parsable -p P --gres=gpu:1 -c CPUS -t TIME -J NAME -o <rundir>/slurm-%j.out <SLURM_EXTRA> _athena_job.sh ...` (line 69) | PARTITION, CPUS, TIME, JOB_NAME, SLURM_EXTRA |
| `gpu_run.sh` (blocking) | `srun -p P --gres=gpu:1 -c CPUS -t TIME -J NAME <SLURM_EXTRA> _athena_job.sh ...` (line 81) | the same |
| `gpu_batch.sh` | `sbatch --parsable -p P --gres=gpu:1 -c 1 -t TIME -J NAME -o <list>.slurm-%j.out --export=ALL,ATHENA_EXE=..,NRPIC_SCRIPTS=.. gpu_batch.sh <list>` (line 28) | PARTITION, TIME, JOB_NAME; no SLURM_EXTRA, `-c 1` fixed |
| `submit_chain.sh` | `env -u SLURM_* -u SBATCH_* -u NRPIC_QUEUE_* sbatch --parsable -p P --gres=gpu:1 -c CPUS -t SLURM_TIME -J NAME -o chain/slurm-%j.out <SLURM_EXTRA> submit_chain.sh --job <rundir>` (lines 84 to 93) | PARTITION, CPUS, SLURM_TIME, JOB_NAME, SLURM_EXTRA, all kept in `chain/config.sh` |
| `cpu_run.sh` | none (runs where it is called) | none |
| `_build.sh` | `cmake` with `-DAthena_ENABLE_MPI=OFF`, `-DKokkos_ARCH_AMPERE80=ON` fixed, `CUDA_HOME` default `/usr/local/cuda-12.6` | - |

So on Delta, where every job needs `--account` and `--mem` [DOC, handoff section 3]:
`gpu_batch.sh` can take them only from `SBATCH_ACCOUNT`, `SBATCH_MEM_PER_NODE`; a chain only
from `SLURM_EXTRA` (it removes `SBATCH_*`); `--gres=gpu:1` may be refused (handoff section 5,
likely failure (c)); a card build for an H200 needs `CMAKE_EXTRA` with two flags; MPI programs
have no launcher script at all.

## Entry 1 (11:55Z): design, and predictions before any test

Design. ONE set of variables in every script that submits (`gpu_run.sh`, `gpu_batch.sh`,
`submit_chain.sh`, and new Slurm modes of `cpu_run.sh` and `mpi_run.sh`): `PARTITION`, `CPUS`,
`TIME` (`SLURM_TIME` in a chain), `JOB_NAME`, `GPU_REQUEST` (new; default `--gres=gpu:1`,
`none` for no card option) and `SLURM_EXTRA` (account, memory, anything else). `SBATCH_*`
variables are not the way: a chain removes them (kept), so account and memory in `SBATCH_*`
would be lost at the first hand-over. A chain records `GPU_REQUEST` in `chain/config.sh` only
when it was set at start (as `KEEP_RST`), so that config.sh of a chain started as today has
today's bytes.

Tests, each a registered run, with a figure:

- **T1 (argument lists, before against after).** `scripts/tests/test_batch_options.py --base
  5189a5176`: the scripts of the base commit and the changed ones run one after the other in
  the same directory (same absolute paths, fake `date` for the one time stamp that enters a
  file name), against the fake Slurm of `harness/tests/rc_fixture.py`; a recorder in front of
  `sbatch` and `srun` writes every argument list and the `SBATCH_*` names it sees.
  PREDICTION P1: with none of the new variables set (`GPU_REQUEST`; for `gpu_batch.sh` also
  `CPUS` and `SLURM_EXTRA`; `CPU_LAUNCH`), in every case (defaults; today's variables
  PARTITION, CPUS, TIME, JOB_NAME, SLURM_EXTRA set; a restart input; a chain with its
  hand-over; `SBATCH_ACCOUNT` in the caller's environment) the recorded lists are equal
  string for string, and so is `chain/config.sh`. REFUTED by one list or one config that
  differs. Control P1c: a mutant of the new scripts whose default card request is
  `--gpus-per-node=1` must be reported as different (otherwise the test cannot fail).
  PREDICTION P2 (new variables, new scripts only): the lists are exactly the ones written in
  the test beforehand: `GPU_REQUEST=--gpus-per-node=1` replaces `--gres=gpu:1` in place in
  all three scripts and in a chain's hand-over (read from config.sh, not from the job's
  environment); `gpu_batch.sh` passes `-c $CPUS` and the words of `SLURM_EXTRA` before
  `--export`; `GPU_REQUEST=none` gives no card option; a chain's sbatch sees no `SBATCH_*`
  with or without the new variables, while `gpu_run.sh` and `gpu_batch.sh` leave them (as
  today). REFUTED by any list that differs from the written one.
- **T2 (build arguments).** `scripts/tests/test_build_args.py`: (a) base and changed
  `_build.sh` with a fake `cmake` that records its arguments, kinds gpu, cpu, omp, with
  DEBUG, PROBLEM, CMAKE_EXTRA, HOST_ARCH, CUDA_HOME: PREDICTION P3: equal lists; (b) copies
  of `.configure_args` of the release directories `.work/build_gpu_v13` and
  `.work/build_cpu_v13` of the main checkout (read, not touched) against the list the
  changed script prints for those directories with `ARGS_ONLY=1`: PREDICTION P4: equal, 20
  and 18 lines; and a scratch build directory seeded with such a stamp is not configured
  again (the fake cmake sees only `--build`). REFUTED by a differing line or a configure
  call. (c) new: `GPU_ARCH=HOPPER90` changes one line; `MPI=1` turns `-DAthena_ENABLE_MPI`
  to ON in place and, for a card build with `PE_MPICH_GTL_DIR_nvidia80` and
  `PE_MPICH_GTL_LIBS_nvidia80` set, adds one `-DCMAKE_EXE_LINKER_FLAGS=` line, none for a
  processor build; without `/usr/local/cuda-12.6` (simulated by `CUDA_DEFAULT` pointing to a
  directory that does not exist) `CUDA_HOME` is two levels above the `nvcc` on PATH.
- **T3 (MPI launcher, real).** `scripts/tests/test_mpi_run.py` with
  `scratch/core/exe/core_nrpic_v13/athena_cpu_mpi` and the deck of the smoke test
  (`problems/tests/restart_outputs.athinput`, two ranks, Open MPI): A and A' the smoke
  test's own command line twice (`mpirun --bind-to none -np 2 exe -i deck -d dir
  particles/particle_file=...`), B `scripts/mpi_run.sh` with NP=2. PREDICTION P5: A = A'
  byte for byte in every output file other than logs and restart files (a two-rank processor
  run repeats itself: the exchanges are ordered; [JUDGEMENT], not tested before in this
  form), and B = A in the same files, the same number of them. REFUTED if B differs from A
  in a file where A' does not. If A' differs from A the test cannot decide and says so.
  PREDICTION P6 (fake Slurm): with `MPI_LAUNCH=srun`, or with no mpirun, the script emits
  `srun -n NP -c CPUS [--gpus-per-task=1] <SLURM_EXTRA> exe ...` inside a job and adds `-p`,
  `-t`, `-J` outside one; `MPICH_GPU_SUPPORT_ENABLED` is 1 in the step's environment for a
  card run and 0 for a processor run; under mpirun with `GPUS_PER_RANK=1` the command is
  `mpirun --bind-to none -np NP tracks/core/analysis/mpi/gpu_bind.sh exe ...`.
- **T4 (nothing else broke).** `scripts/tests/test_submit_chain.py`, `test_keep_rst.py
  --base 1bf92df8^` (the base that test was written against is found from its run
  manifest), `test_queue_marker.py`, and `python3 -I harness/tests/test_nrpic_run.py`:
  PREDICTION P7: PASS, PASS, PASS, 162 of 162. REFUTED by any check that fails with the
  changed scripts and holds with the base scripts.

What only Delta can test is marked [TO VERIFY ON DELTA] in `scripts/README.md`, section
"Other machines", and listed again in the last entry.

## Entry 2 (12:02Z): what was written, and where it departs from entry 1

Scripts at commit 2334028c9 (texts and figure code later, b220f2a6b; no behaviour changed
after 2334028c9):

- `gpu_run.sh`, `gpu_batch.sh`, `submit_chain.sh`: `GPU_REQUEST` in place of the fixed
  `--gres=gpu:1`; `gpu_batch.sh` `-c "${CPUS:-1}"` and the words of `SLURM_EXTRA` before
  `--export`; a chain writes `GPU_REQUEST` into `chain/config.sh` only when given and unsets
  it in a job before reading the config (as `KEEP_RST`); header of `submit_chain.sh`: account
  and memory travel in `SLURM_EXTRA`.
- `_build.sh`: `CUDA_HOME` from the `nvcc` on PATH where `/usr/local/cuda-12.6` is absent
  (`CUDA_DEFAULT` names that directory, a variable only for the test), `GPU_ARCH`, `MPI=1`
  with the linker flags of the card-aware library in a Cray environment (`GTL_ACCEL` for
  another accelerator target than `nvidia80`), `ARGS_ONLY=1`.
- `mpi_run.sh` (new), `cpu_run.sh` with `CPU_LAUNCH=srun|sbatch`.

Departures from the design of entry 1, decided while writing and before the tests ran
[JUDGEMENT]:

1. Processor jobs get their OWN partition and extra options, `CPU_PARTITION` (default `cpu`)
   and `CPU_SLURM_EXTRA`, not `PARTITION` and `SLURM_EXTRA`: on Delta a processor job is
   charged to `<alloc>-delta-cpu` and a card job to `<alloc>-delta-gpu` [DOC, handoff section
   3], and `harness/env/machines/delta.sh` sets `PARTITION=gpuA100x4` and a `SLURM_EXTRA`
   with the card account for every run. The mechanism is one; the values are two.
2. In `mpi_run.sh` the options of an ALLOCATION (`-p`, `-t`, `-J`, `SLURM_EXTRA`) go only to
   the call that opens one (`sbatch`, or `srun` outside a job); a step inside a job gets
   `-n`, `-c`, the card request and `SRUN_EXTRA`. Entry 1's P6 wrote `<SLURM_EXTRA>` into
   the step inside a job; the lists in the test were written to the design as built, before
   the test ran.
3. `MPICH_GPU_SUPPORT_ENABLED` under `srun`: 1 for a card run, 0 for a processor run (the
   task's text says 1 under `srun`). Reason: an executable without the card-aware library is
   expected to stop at start-up under Cray MPICH when the variable is 1 [BACKGROUND, from
   general knowledge of Cray MPICH, no locator in this repository: TO VERIFY ON DELTA], and
   the machine file of Delta sets it to 1 for every run.

## Entry 3 (12:13Z): outcomes of T1 to T4

Development runs, not registered (the tests being written): `scratch/core/tmp/delta_port/
dbg_t1_a` (FAIL in one expectation, below), `dbg_t2_a`, `dbg_t3_a` (fake part). First
registered round at 2334028c9: core-20261204-120254-2334028 (T1), core-20261204-120445-173fb13
(T2), core-20261204-120501-e7a0c8a (T3), all PASS. I looked at the three figures: T2's panel
(b) showed its first column grey for every stamp (the figure code compared a copied
dictionary with the original; the checks were right) and its markers overlapped, T3's axis
label ran into its tick labels. Figure code corrected; final round at b220f2a6b, the one
quoted everywhere:

| Test | Run | Checks | Figure (looked at) |
|---|---|---|---|
| T1 | core-20261204-120813-b220f2a | 33 of 33 | `t1/fig_batch_options.png` |
| T2 | core-20261204-120957-5f99f1b | 27 of 27 | `t2/fig_build_args.png` |
| T3 | core-20261204-121018-1e81eb4 | 14 of 14 | `t3/fig_mpi_run.png` |
| T4 | core-20261204-121100-2e101c0; core-20261204-121201-d4126a6 | three tests `TEST PASS`; 162 of 162 | the three tests' own figures were not opened again (unchanged tests) |

- **P1 HELD.** Eleven cases, 16 calls (`sbatch` and `srun`) before and 16 after, every
  argument list and the `SBATCH_*` names seen by each call equal as strings; `chain/config.sh`
  of both chains identical; a chain's `sbatch` sees no `SBATCH_*` before and after;
  `gpu_run.sh` leaves `SBATCH_ACCOUNT` to `sbatch` before and after. **P1c HELD**: the mutant
  differs in all ten cases that submit (the test requires A, B, F, H).
- **P2 HELD as corrected, one expectation of mine FAILED first.** In `dbg_t1_a` case N5
  failed: I had written that the step a run opens inside `gpu_batch.sh`'s job carries the
  words of `SLURM_EXTRA`; it carried none. Cause, tested in a run where it could fail (the
  recorder now notes whether each call sees the variable; check "P2 N5" of
  core-20261204-120813-b220f2a): the fake `sbatch` of `harness/tests/rc_fixture.py` deletes
  every variable beginning with `SLURM_` from the job's environment, `SLURM_EXTRA` among
  them; `sbatch` itself saw it, the job did not. A real `sbatch` hands the caller's
  environment on [TO VERIFY ON DELTA]; the path is taken only by a job that sees no card. The
  other eleven cases (18 calls in all twelve) equalled the lists as first written.
- **P3 HELD.** Ten cases, the same cmake calls from both scripts; a second call builds
  without configuring, in both.
- **P4 HELD, with a miscount of mine.** I wrote "20 and 18 lines"; the stamp of
  `.work/build_gpu_v13` has 19 lines, that of `.work/build_cpu_v13` 18. The test took every
  stamp it found, 45 (19 processor, 24 card, 2 threaded), copied them and touched none: 44
  equal the list the changed script prints for that directory, and a directory seeded with
  each is not configured again. The 45th, `.work/build_gpu_dev`, has a 20th line of an older
  `_build.sh` (`-DKokkos_ENABLE_DEBUG_DUALVIEW_MODIFY_CHECK=OFF`, read in the copy); the base
  script configures it again as well, so it says nothing about the change.
- **New build variables: as written**, twelve cases.
- **P5 HELD.** The smoke line twice: 18 of 18 output files byte for byte (so a two-rank
  processor run of this deck repeats itself; this was a judgement in entry 1 and is now
  measured). `scripts/mpi_run.sh`: 18 of 18 equal to the smoke line, no further output file,
  six restart files in each run, the launcher line in its log the smoke line. Wall time 9.4,
  9.6, 9.5 s.
- **P6 HELD** as the lists were written (seven cases, eight launcher calls; three refusals),
  with the departure 2 of entry 2 from the wording of entry 1.
- **P7 HELD.** `test_keep_rst.py` ran with `--base 7a8da8c8a`, the base its registered run
  core-20261202-071345-8b0dc5e used (entry 1 guessed another commit before looking it up).

## Entry 4 (12:20Z): what only Delta can test, and where this stops

Nothing was run on Delta. The tests above establish what the scripts ASK the batch system,
cmake and the MPI launcher for; whether Delta grants it is open in every line of
`scripts/README.md`, "Other machines" (each marked [TO VERIFY ON DELTA]). In the order a
first day meets them:

1. `scripts/build_gpu.sh` finds the toolkit from the `nvcc` on PATH (layout of the
   cudatoolkit module); `HOST_ARCH=ZEN3`; gcc 13.2 compiles the source.
2. `MPI=1`: CMake finds Cray MPICH under g++ and under the `nvcc_wrapper`; the two
   `PE_MPICH_GTL_*_nvidia80` variables exist and `ldd | grep gtl` shows the library; the
   target's name on the H200 nodes.
3. `--gres=gpu:1` accepted, or `GPU_REQUEST=--gpus-per-node=1`; `--account` and `--mem` in
   `SLURM_EXTRA` accepted by `sbatch` and `srun`; a chain's hand-over from inside a job.
4. `srun -n NP -c CPUS --gpus-per-task=1` gives each rank its card;
   `MPICH_GPU_SUPPORT_ENABLED` 1 and 0 as `mpi_run.sh` sets them; a job of `BATCH=1`.
5. `cpu_run.sh` with `CPU_LAUNCH`: the placement `PLACES=cores` inside a job; the spooled
   copy under `sbatch`.

Not done, by scope: chains of MPI runs; threads inside ranks; the harness side
(`harness/env/machines/delta.sh`, `nrpic-queue`'s printed paths, a `cpu` launcher of
`nrpic-run`: requests in `tracks/core/interfaces/run_scripts.md` section 7); no card run and
no executable built (source tree unchanged: `scratch/core/exe/core_delta-port/` links the
executables of release core-v0.13). The branch is not merged into `core/nrpic`: the lead of
core does that after the release in progress. No local run of this session is running;
nothing was deleted; no planned run of this item needs a card, so none exceeds 38 GB.
