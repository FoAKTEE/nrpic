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
