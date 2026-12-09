# Handoff to NCSA Delta: migration and production runs

Written 2026-12-04 on `anta` by the orchestrating session, for a reader with no memory of
this project: the user, or a new session started on Delta. First written at the tag
`delta-handoff-20261204`; later corrections are on `main`, which is what to clone. Decision `coord/DECISIONS/0087-migration-to-delta.md` holds the
rulings made here. `CLAUDE.md` stays the first file to read; on Delta its section "Machine
(`anta`)" and its absolute paths `/data/haiyangw/nrpic/...` do not apply: sections 3 to 5 of
this file replace them, and every path is taken relative to the clone.

Labels: [VERIFIED] run or read on `anta`; [DOC] Delta's public documentation, read
2026-12-04 (URLs in section 10); [TO VERIFY] written from the documentation or from
experience elsewhere and NOT run on Delta by anyone of this program; [ESTIMATE].
**Nothing in this file has been run on Delta.**

## 1. State at the handoff

| Item | State |
|---|---|
| Repository | `https://github.com/FoAKTEE/nrpic.git`; 52 branches and 35 tags on the remote; no commit exists only on `anta` (`git rev-list --branches --not --remotes` is empty; every worktree clean) [VERIFIED 2026-12-04 03:30 PST] |
| Size | 513 MiB packed, 6200 tracked files, one submodule (`athenak/kokkos`, 4.7.02, commit 6739bc62) |
| Code | AthenaK with Z4c and the NRPIC particle module, scalar fields and stochastic sources: release `core-v0.14` on `main` (tag `core-v0.14` on 1dd5d86c, merged 2026-12-04; table "What exists" of `CLAUDE.md`; `tracks/core/CHANGELOG.md`, `tracks/core/RELEASE-v0.14.md`; known defects `tracks/core/stage/G2/OPEN.md`). New in it: the scalar field and its stochastic module on several MPI ranks, byte-identical to one rank on processors with `<scalar_field> box_sums = ordered`; card check held as written; with its option absent every output keeps the bytes of `core-v0.13`. Still stopping on several ranks: the consistent kicks, the mesh mode equation and noise level 2, refined meshes |
| Run scripts for another machine | on `main` since the same merge (decision 0088 item 7), NOT part of what the release tested: `GPU_REQUEST`, `CPUS`, `SLURM_EXTRA` in every card script, `MPI=1` and `GPU_ARCH` in the build, `scripts/mpi_run.sh` for mpirun or srun, `CPU_LAUNCH` for processor jobs (`scripts/README.md`, section "Other machines"; `coord/INTERFACES/run_scripts.md`). Tested here against a fake Slurm and a fake cmake: with nothing new set they emit what they emitted before. Nothing of them has run on a second machine |
| Gates | A: G0, G1 passed, G2 not passed. B, C, D: G0 to G2 passed, G3 open. E: G0, G1, G2, G2T, G3 signed, G4 (paper) not started. F: G0, G1 passed, G2 open. core: G2 open. kb: KB-G0 to KB-G3 signed (`coord/GATES.md`) |
| Per owner | `tracks/<ID>/STATUS.md` and `HANDOFF.md` on the owner's branch (`git show <branch>:tracks/<ID>/HANDOFF.md`; branches in `CLAUDE.md`) |
| Plan for a larger machine | `coord/PLAN-cluster-stochastic-inflation.md` (findings, programs P1 to P4, source items S1 to S5). Its section 6 is superseded by this file |
| On `anta` now (2026-12-09) | nothing of this program is queued or running (173 queue entries done; every worktree clean and pushed). No session has run since 2026-12-06: the system volume `/` is full, the usage guard ended on it, and no round starts until it runs again; the queue's dispatcher is stopped because `/data` is below 3000 GiB free (decision 0092). Not yet done here: release `core-v0.15` (the constraint-solved slice, decision 0091 item 5) and the round of decision 0091 item 11 |

## 2. What travels by git and what does not

Everything needed to build, test and start production travels by `git clone`: source,
decks (`problems/`), initial-data and mode-file generators (`problems/ic/`, `cosmo/ic/`,
`python/nrpic/`), analysis scripts, the harness, every run's manifest
(`tracks/<ID>/runs/<run_id>/manifest.json`: command, commit, inputs with checksums), notes,
decisions, and (new) the orchestrator's session records under `tracks/orch/records/`.
[VERIFIED on `anta`, `tracks/orch/delta/JOURNAL.md` entries 1 to 3: a fresh clone of the tag
`delta-handoff-v0.14` builds the serial processor executable with nothing from outside the
clone, and that executable writes the bytes of the release build of `core-v0.14` on a
puncture deck with restart output (6 of 6 files) and on a stochastic scalar-field deck (4 of
4); run orch-20261204-142103-2fcbb90. The same held for the first handoff tag against
`core-v0.13`; the first form of the check failed as written (its vacuum deck writes no file).
Not tested this way: the card, threaded and MPI builds, and decks that need generated data.]

Not in git, staying on `anta` unless copied by hand:

| Path on `anta` | Size | Needed on Delta? |
|---|---|---|
| `scratch/<ID>/` run outputs | several TB (D 1.1 TB, F 2.6 TB, core 2.3 TB, B's M8 alone 0.86 TB; per owner in `tracks/<ID>/DISK.md`) | No, to start. A note's figures are rebuilt from these, so notes are rebuilt on `anta` until their runs exist on Delta. To CONTINUE a run instead of starting it again: copy its newest restart file with companions (`.prt`, `.prt.nwt`, `.sf`, `.amr`) and its `chain/` directory; this crossing of machines is untested (test D6b) |
| `scratch/core/exe/`, `.work/` | 24 GB and more | No: executables are rebuilt. Their `READY`, `COMMIT`, `SHA256SUMS` texts are now tracked (`tracks/orch/records/exe/`) |
| `kb-data/` (knowledge base: third-party papers) | 30 GB | No. Never public, never committed. The knowledge base stays on `anta`; arXiv is fetched from ONE machine only (the fetch tool's lock is per machine) |
| `refs/arxiv_2611.12831/` (the source paper) | 82 MB | Only for reading; `refs/fetch.sh`. Never redistributed |
| `locks/` (queue state, usage log) | 18 MB | No: a new queue starts on Delta |
| `~/.claude/` (session memory, transcripts) | - | No: the user's standing instructions are in section 4 |

Copying, if wanted, is the user's step (Delta's login needs their second factor), from
`anta`: `rsync -a --info=progress2 <dir> <user>@login.delta.ncsa.illinois.edu:/work/hdd/<alloc>/<user>/nrpic/<same relative path>/`.
Nothing on `anta` is deleted by the migration; the lists in `tracks/*/DISK.md` still wait
for the user's word.

## 3. Delta in facts [DOC], and what they mean for us

| Fact | Consequence |
|---|---|
| `gpuA100x4`: 100 nodes, four A100 of **40 GB**, 64 cores (AMD EPYC 7763), 256 GB. `gpuA40x4`: 100 nodes, four A40 of 48 GB. `gpuH200x8`: 8 nodes, eight H200 of 141 GB, 96 cores (Xeon 8558), 2 TB. `gpuA100x8`: 6 nodes, eight A100 40 GB, 2 TB. `cpu`: 132 nodes, 128 cores, 256 GB | `anta`'s cards are A100 of **80 GB** [VERIFIED]. A run above about 38 GB on the card does not fit one Delta A100. MEASURED on `anta` (decision 0088 item 2): a stochastic scalar-field box takes 1057 MiB + 1139 bytes per cell (Track E, run E-20261204-120352-9b9e4da, fitted on 128^3 to 256^3), so 256^3 is 18.8 GiB, 320^3 is 35.8 GiB (the largest box on one A100), 384^3 is 61 GiB, 512^3 is 143 GiB (NO single card of Delta holds it; the largest box on one H200 is about 500^3) and 1024^3 is 1140 GiB [the last three extrapolated from the fit]. Track F's pair and passage decks take 57 to 119 GiB (none fits one A100; the finest fits one H200); core's Oppenheimer-Snyder deck with the mass record 55.8 GB; Track B's 256^3 member at eight particles per cell 39.6 GiB; every planned run of Track A 10 to 15 GB. What does not fit goes to an H200, to an A40 if below about 45 GB, or to several cards with MPI |
| 48 hours per job on every batch partition; `*-interactive` 1 hour, one job per user; `gpuA100x4-preempt` and `gpuA40x4-preempt` | Most chains become ONE job. `scripts/submit_chain.sh` still serves longer runs and the preempt partitions |
| Preemption: at least 10 minutes of run time, then SIGTERM and 5 minutes of grace; no requeue unless `--requeue` | Executables from `core-v0.7` on finish their cycle and write a restart file on SIGTERM (30 s sufficed on `anta`), and the chain resubmits itself: no `--requeue` |
| Charge factors per card-hour: A100x4 1.0, A40x4 0.5, A100x8 1.5, H200x8 3.0; preempt partitions half (A100x4 0.5, A40x4 0.25) | Runs that fit 40 GB: A100x4, or its preempt partition for chains. Memory-bound runs: one H200 costs three A100; four A100 with MPI hold 160 GB for 4.0 |
| Accounts end in `-delta-gpu` and `-delta-cpu`; the command `accounts` lists them; every job names one. Defaults: 1000 MB of memory per core, 30 minutes | Every submission needs `--account` and `--mem`. On `anta` neither existed in our scripts |
| `/u/$USER` 100 GB, not for job I/O; `/projects/<alloc>` 500 GB; `/work/hdd/<alloc>/<user>` 1 TB by default, 1 to 100 TB on request, not purged, no backup; `/tmp` on GPU nodes 1.5 TB, per job | Clone and run under `/work/hdd`. One 512^3 lean dump is 18 GB; Track E's first two run sets alone write 0.26 TB and 1.69 TB: ask for 10 TB or more before production |
| Cray programming environment: `PrgEnv-gnu`, `gcc-native/13.2`, `cudatoolkit/25.3_12.8`, `cray-mpich`, `craype-accel-nvidia80` by default. No `mpirun`: MPI programs start with `srun`. Card-aware MPI needs `MPICH_GPU_SUPPORT_ENABLED=1` (without it a segfault); check `ldd <exe> \| grep gtl` | `anta`: g++ 11.4, CUDA 12.6, Open MPI 5.0.1 with `mpirun`, Ice Lake. Another compiler and architecture: NO output of `anta` is expected byte for byte on Delta (section 6). Our MPI notes say `mpirun` and `gpu_bind.sh`; on Delta `srun --gpus-per-task=1` gives each rank its card [TO VERIFY] |
| Login nodes `dt-login01` to `04`: 16 cores and 37 GB (62 GB hard) per user, no cards, automatic removal of processes that look like applications; `tmux` allowed (reattach on the same node by its name) | The harness's "local" runs (processor tests, analysis with up to six cores) must not run on a login node: they go to the `cpu` partition (section 8, item 7) |
| Not stated in the documentation: per-user job limits ("TBD"), outbound network from compute nodes, `cron` | Clone, `uv` and `git push` from login nodes. The five-job cap of section 4 stays |

## 4. Rules on Delta

`CLAUDE.md` holds the rules of every session (ownership of paths, registration of every
run, prediction before a test, figures looked at, second agent for results that matter).
What differs or must be restated on Delta:

1. **The user's standing instructions** (they live in a memory directory on `anta` that does
   not travel): Fable at the highest effort for derivations, design and production source,
   Opus at the highest effort for the rest, Opus when Fable is used up; work in parallel
   workflows; everything tracked in git, committed and pushed promptly; do not ask for
   permission (the orchestrator decides gates, criteria and allotments and records them in
   `coord/DECISIONS/`); pause every workflow at 95 per cent of the weekly usage (watcher and
   resume timer of `coord/RUNBOOK.md`); everything is built on this repository's AthenaK
   (decision 0010); nothing on disk is deleted without the user's explicit word; nobody
   outside is contacted; third-party sources are never committed; no personal detail goes
   into a request to an outside service. The user wants the tensor modes of stochastic
   inflation with everything else, the published state of the art reproduced, and the
   papers' "future work" done.
2. **Queue cap.** The user's guardrail of 2026-11-24, at most FIVE jobs of the account
   queued or running at once, was set on `anta`. It is kept on Delta until the user names
   another number there (`QUEUE_CAP` in `harness/lib/nrpic_harness.py`). With 48-hour jobs
   and run lists inside one job (`scripts/gpu_batch.sh`) five jobs carry much: one A100
   job holds about 600 members of a 128^3 deck [ESTIMATE from 0.08 card-hours each].
3. **Card runs** reach Slurm through the shared queue (`harness/bin/nrpic-queue`), as on
   `anta`, once section 8 items 1 to 3 are done; until then by hand with the commands of
   section 5, each run still registered (`harness/bin/nrpic-run`, or a hand-written
   manifest, said so).
4. **Processor work** heavier than a minute runs in a job on the `cpu` partition, never on a
   login node. The rule "at most 6 cores per session" of `anta` becomes "what the job asked
   for".
5. **Restart outputs**: at least every 30 minutes of wall time on the batch partitions, at
   least every 10 minutes on the preempt partitions.
6. **Step limit, finder settings, restart exactness**: the paragraphs of `CLAUDE.md` hold
   unchanged; they are properties of the code.
7. **Criteria are fixed before the deciding run.** Section 6 is fixed now, before any run
   on Delta; a clause that fails as written is recorded as failed and ruled on, never
   re-normalised (decisions 0063, 0083).

## 5. First day on Delta: commands, each with its check [TO VERIFY, every line]

```sh
# --- on a login node, inside tmux (note the node's name to reattach)
accounts                     # the allocation; card account <alloc>-delta-gpu, processor account <alloc>-delta-cpu
module reset; module list    # expect PrgEnv-gnu, gcc-native/13.2, cudatoolkit/25.3_12.8, cray-mpich, craype-accel-nvidia80
hostname -s                  # must match harness/env/machines/ALIASES (dt-login##)
cd /work/hdd/<alloc>/$USER
git clone --recurse-submodules https://github.com/FoAKTEE/nrpic.git && cd nrpic
git checkout -b delta/port main                         # the first handoff state is the tag delta-handoff-20261204
git submodule status         # athenak/kokkos at 6739bc62 (4.7.02)

# --- the placeholders of harness/env/machines/delta.sh (marked SET-ON-DELTA)
dirname "$(dirname "$(command -v nvcc)")"                        # CUDA_HOME
echo "$PATH"; echo "$LD_LIBRARY_PATH"                             # PATH, LD_LIBRARY_PATH
curl -LsSf https://astral.sh/uv/install.sh | sh; uv python install 3.10; uv python find 3.10   # NRPIC_PYTHON
# the account in SLURM_EXTRA and CPU_SLURM_EXTRA; then commit the file

# --- builds, on a compute node (a full build takes minutes on 16 cores)
srun -A <alloc>-delta-cpu -p cpu-interactive -c 16 --mem=32g -t 01:00:00 --pty bash
export HOST_ARCH=ZEN3 JOBS=16                                      # EPYC 7763 of the A100 and A40 nodes
scripts/build_cpu.sh .work/build_cpu_v14                           # serial: tests, byte comparisons
CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off" scripts/build_cpu.sh .work/build_cpu_nofma_v14   # yardstick build
scripts/build_cpu_omp.sh .work/build_omp_v14                       # threaded
scripts/build_gpu.sh .work/build_gpu_v14                           # A100 or A40; CUDA_HOME from the nvcc on PATH
MPI=1 scripts/build_cpu.sh .work/build_cpu_mpi_v14                 # several ranks, processors
MPI=1 scripts/build_gpu.sh .work/build_gpu_mpi_v14                 # several cards
ldd .work/build_gpu_mpi_v14/src/athena | grep gtl                  # expect libmpi_gtl_cuda.so
ARGS_ONLY=1 MPI=1 scripts/build_gpu.sh .work/build_gpu_mpi_v14     # prints what cmake would be given, builds nothing
# H200 (on an H200 node): HOST_ARCH=SPR GPU_ARCH=HOPPER90 scripts/build_gpu.sh .work/build_gpu_h200_v14

# --- first card job (20 cycles of a vacuum puncture), a run list, a chain, a processor job
export PARTITION=gpuA100x4 CPUS=16 SLURM_EXTRA="--account=<alloc>-delta-gpu --mem=60g"
export CPU_PARTITION=cpu CPU_SLURM_EXTRA="--account=<alloc>-delta-cpu --mem=32g"
BATCH=1 TIME=00:20:00 ATHENA_EXE=.work/build_gpu_v14/src/athena \
  scripts/gpu_run.sh scratch/orch/first_card problems/tests/z4c_bench.athinput time/nlim=20
TIME=47:45:00 ATHENA_EXE=.work/build_gpu_v14/src/athena scripts/gpu_batch.sh <listfile>
SLURM_TIME=47:45:00 ATHENA_WALL=47:15:00 KEEP_RST=3 ATHENA_EXE=.work/build_gpu_v14/src/athena \
  scripts/submit_chain.sh <rundir> <deck with a restart output block>
scripts/submit_chain.sh --status <rundir>
CPU_LAUNCH=srun THREADS=16 TIME=01:00:00 ATHENA_EXE=.work/build_omp_v14/src/athena \
  scripts/cpu_run.sh <rundir> <deck>

# --- four cards of one node (no mpirun on Delta: the script takes srun)
BATCH=1 GPUS_PER_RANK=1 NP=4 TIME=00:30:00 SLURM_EXTRA="--account=<alloc>-delta-gpu --mem=240g -N 1" \
  SRUN_EXTRA="--gpu-bind=verbose,per_task:1" ATHENA_EXE=.work/build_gpu_mpi_v14/src/athena \
  scripts/mpi_run.sh scratch/orch/mpi4 problems/tests/z4c_bench.athinput time/nlim=20
```

The same lines, each with its reason and marked [TO VERIFY ON DELTA], are in
`scripts/README.md`, section "Other machines". Likely first failures and where to look: (a)
CMake does not find MPI under `nvcc_wrapper`: add `CMAKE_EXTRA="-DMPI_CXX_COMPILER=$(command
-v mpicxx)"`; `MPI=1` already adds the card-aware library's linker flags when the variables
`PE_MPICH_GTL_DIR_nvidia80` and `PE_MPICH_GTL_LIBS_nvidia80` exist; (b) gcc 13 refuses
something gcc 11 accepted: the change goes to core as a patch of `athenak/src/` (only core
changes it), with the byte regression on `anta` after it; (c) `--gres=gpu:1`, the scripts'
default, is refused: `export GPU_REQUEST=--gpus-per-node=1`; (d) `scripts/_build.sh` says "no
nvcc": the module's layout differs, set `CUDA_HOME` by hand; (e) a processor run with MPI
stops at start-up: `MPICH_GPU_SUPPORT_ENABLED` must be 0 for an executable without the
card-aware library (`scripts/mpi_run.sh` sets it per run; do not export it globally).

## 6. Tests of the port (decision 0087; fixed before any run on Delta)

Prediction, recorded now: with another compiler (gcc 13.2 against 11.4), another host
architecture and another MPI, text and integer outputs of the processor build equal
`anta`'s, and floating-point fields differ at the size of the contraction yardstick
(decision 0083: 1e-16 to 1e-9 relative at first records, growing with the number of steps).
A byte-identical output across the two machines is NOT required anywhere.

| # | Test | How | Holds if |
|---|---|---|---|
| D1 | Builds | section 5 | all build from the tag without a change under `athenak/src/` (a needed change: stop, patch through core) |
| D2 | Determinism | `python3 tracks/core/analysis/release/regress_v04.py --base E --new E --out DIR --cores N` with the same serial executable E twice | 75 of 75 items identical |
| D3 | Against `anta` (not blocking) | the same script's set-ups against reference outputs brought from `anta`; yardstick Y = Delta's default build against Delta's `-ffp-contract=off` build | recorded per item; holds where D <= 10 Y or below 1e-13 relative (decisions 0083 item 5, 0086 item 2). The reference set of `anta` exists (run core-20261204-130354-7ffe92b): copy `scratch/core/delta_ref/core-20261204-130354-7ffe92b/default/` and `inputs/` (3.8 GB) from `anta`, check them against `tracks/core/analysis/delta_ref/SHA256SUMS.reference`, then `delta_ref.py run` and `compare` as `tracks/core/analysis/delta_ref/README.md` says (on `main` after the merge of `core-v0.14`) |
| D4 | Exact solutions | `python/tests/`, `tracks/core/analysis/release/quick_v07.py`, `docs/TESTLOG.md` (Kerr geodesics to the published digits, linear waves, Oppenheimer-Snyder) | each test's own criterion, unchanged |
| D5 | Python twins | the twin part of `tracks/core/analysis/release_v14/cand_tests.sh` (C++ against `python/nrpic/` references: second-order kick, table potential, second draw, random numbers) | as on `anta`: they are independent of the machine |
| D6 | Restart | (a) a periodic deck cut and continued with `-r` against the uninterrupted run, on Delta; (b) one restart file of `anta` continued on Delta against its continuation on `anta` | (a) identical bytes; (b) recorded, judged as D3 |
| D7 | MPI on processors | `tracks/core/analysis/release/mpi_smoke_v08.py`; the rank tests of `tracks/core/analysis/release_v14/rank_tests.sh` (`coord/INTERFACES/sf_mpi.md`; they call mpirun: section 8 item 4) | one rank equals the serial build; two ranks equal one rank (0.0); 2, 4, 8 ranks byte-identical with `box_sums = ordered` |
| D8 | Card against processor | the card list of `core-v0.14` (under `tracks/core/analysis/sf_mpi/`) and the five card lists of `core-v0.13` (`tracks/core/analysis/{kick_order2,kick_family,tracks_acf,defects,noise_draws}/card.list`) judged by their scripts against processor twins made on Delta, with both yardsticks made on Delta first (`release_v13/judge_yardstick.sh`, `yardsticks.py`) | every clause as written, or D <= 10 Y by the standing rule; a failed clause is reported as failed |
| D9 | Several cards (first time in this program beyond two cards) | (a) `z4c_bench` on 1, 2, 4 cards of one node; (b) `ldd \| grep gtl`; (c) `problems/tests/mpi_two_card_triple.athinput` and `mpi_cluster.athinput` on two cards; (d) after `core-v0.14`: a 64^3 stochastic deck on 1, 2, 4 cards | (a), (c), (d): fields agree within the yardstick of D8; no run on more than one node before one node holds |
| D10 | Measurements (no criterion) | seconds per cycle and peak card memory of Track E's G3 deck at 128^3 and 256^3 on A100, A40, H200; the largest box per card; Z4c weak scaling on 1, 2, 4, 8 cards | compared with `anta`: 0.08 and 0.6 to 0.72 card-hours per member |

Production of a capability may start when D1, D2, D4, D5, D6(a) hold and D8 holds for the
card lists that cover it; production on several cards after D9. Each test is a registered
run with a figure, journalled with its outcome under `tracks/orch/delta/` (to be created
there), failed predictions included.

## 7. Production on Delta, in order

Card-hours are of an 80 GB A100 on `anta` [ESTIMATE, plan section 4] until D10 gives
Delta's numbers. "Fits" means one A100 of 40 GB.

| Step | What | Size | Card | Needs first |
|---|---|---|---|---|
| 1 | Port tests D1 to D10 | about 20 card-hours | A100, one H200 job | this file |
| 2 | P1, the size of the second-order ambiguity: 192^3, 192 members (band at 0.33 of Nyquist, in four lists of 48), and 256^3, 32 members. Run lists, decks, predictions: `tracks/E-stoch-inf/future/delta/PLAN.md` (branch `track/E-stoch-inf`; changed on 2026-12-06 from 128^3 by the band rule of decision 0090) | 54.9 card-hours, 0.52 TB; 9.3 GiB (192^3) and at most 22 GiB (256^3) on the card | A100 (fits) | D8 for the lists `kick_order2`, `kick_family`, `noise_draws`; the owed second-agent checks before a note quotes it |
| 3 | P4, tails: 10080 boxes at 128^3 as run lists (same file) | 354 card-hours, 1.69 TB; 3.3 GiB on the card | A100 or A40, preempt partitions (fits) | as step 2 |
| 4 | Track A: the spherical member at 8, 27 and 64 particles per root cell, one 48-hour job (`tracks/A-emd-pbh/periodic_threshold/lists/delta_spherical_ppc.list`, branch `track/A-emd-pbh`; approved, decision 0088 item 5). Track C: the collapse time against particles per cell, one 48-hour job (`tracks/C-sidm/longruns/lists/delta_ppc.list`, branch `track/C-sidm`; decision 0090 item 9). Track D: by its `stage/G3/OPEN.md` | A: 12 to 40 card-hours, 10 to 14 GB on the card; C: 13 to 17 GiB on the card | A100 (fits) | D8 for the list `tracks_acf`; each lead's prediction and entry |
| 5 | Runs for ONE card that exceed 40 GB: Track B's 256^3 members at 8 particles per cell (39.6 GiB; `tracks/B-emd-gw/DELTA_RUNS.md`), core's Oppenheimer-Snyder series (55.8 GB), Track D's M/12 members (72 to 74 GB), Track F's pair and passage decks (57 to 119 GiB), scalar-field boxes from 320^3 to about 500^3. Track D's M/16 member (about 142 GB, estimated) fits no single card | - | H200 (factor 3.0); an A40 for B's 256^3 | D8 on an H200 build |
| 6 | Runs on several cards: 512^3 stochastic boxes (143 GiB: four A100 by the fit, 36.9 of 39.6 GiB a card, untested and tight; or two H200); Track F's finest pair mesh on four A100 at about 30 GiB each (its decks use none of the eleven options that stop on several ranks); Track F's m/24 member continued through the encounter (73 GiB: one H200; decision 0091 item 7) | - | A100x4 node or H200 | D9; `core-v0.14` for the stochastic module |
| 7 | P2 (back-reaction) and P3 (induced waves) at 512^3; a 1024^3 set (1140 GiB by the fit: more than one H200 node holds) | about 500 card-hours and more [ESTIMATE, to be re-made from D10] | several cards | decisions 0090 and 0091: the band of every member ends at 3/8 of the Nyquist wave number (|n| <= 96 at 512 cells); two draws per pair; the constraint-solved slice (`<problem> slice_constraints = solved`: card check passed as written, checked independently by Track E, release `core-v0.15` pending); its printed shift of the mean expansion stated in every deck (published practice leaves the zero-point energy in the expansion: `tracks/kb/zero_point/ZERO_POINT.md`, branch `kb/main`); the slice solve on several ranks (source item S6, not written); D9 |

Not possible on any machine today: reheating and the radiation era (plan section 3,
limit 3); the consistent kicks, noise level 2 and refined meshes on several ranks. So the
512^3 members of P1 that use `noise_kick_consistent` cannot run anywhere yet: that option
needs one rank, and 512^3 needs several cards (source item S6, decision 0088 item 3).

A limit of resolution found on 2026-12-05 (decision 0090 items 1 and 2), which holds on
every machine: modes above about 3/8 of the Nyquist wave number are not resolved by the
evolution. With a band to 3/4 of Nyquist the momentum constraint is violated by about 0.2
of its terms at first order, whatever the initial slice; at 3/8 by 8e-3, at 3/16 by 2e-4
(runs core-20261205-161446-db7e198, core-20261205-163438-06d3631). A box that must hold
the published band of 0.22 to 45 reference wave numbers therefore needs about 1100 cells
per side, not 512; at 512 cells our band is 0.22 to about 21, which contains the peaks.

## 8. What must change in the repository for Delta (known, by file)

1. `harness/env/machines/delta.sh`: its placeholders (section 5). `harness/env/machines/ALIASES`
   maps Delta's node names to it [TO VERIFY the names]. Both are new and tested only on
   `anta` (the alias with ten names; harness tests 15 of 15 and 162 of 162).
2. DONE on `main` (decision 0088 item 7; tested with a fake Slurm): every card script takes
   `SLURM_EXTRA`, `CPUS` and `GPU_REQUEST`; a chain keeps them in `chain/config.sh`.
3. DONE on `main` (tested with a fake cmake): `scripts/_build.sh` finds `CUDA_HOME` from the
   `nvcc` on the path, takes `GPU_ARCH` and `MPI=1`; the defaults are still those of `anta`
   (`HOST_ARCH=ICX`, `AMPERE80`), so `HOST_ARCH=ZEN3` must be set on Delta.
4. DONE on `main` for the launcher (`scripts/mpi_run.sh`, tested here with mpirun on two
   processor ranks; never run under srun). The rank tests' drivers start their ranks through
   it since 2026-12-05 (`tracks/core/analysis/sf_mpi/t_mpi.py`, `athena_gpu_ranks.sh` there;
   run core-20261205-162335-31eaf21): for D9(d) use that tracked wrapper with `SFMPI_EXE`
   set, not the copy beside the published executables.
5. `harness/bin/nrpic-queue` prints start and stop lines with the path `/data/haiyangw/nrpic`
   (lines 39 to 42, 136, 188 to 191): on Delta use the clone's path; the queue itself finds
   the repository through git.
6. `harness/env/pyproject.toml` asks for Python 3.10; Delta's module is 3.12: `uv python
   install 3.10` (login nodes reach the network [TO VERIFY]).
7. `harness/bin/nrpic-run` with the launcher `local` runs where it is called and its
   environment refuses `srun` and `sbatch` (stubs): on Delta a launcher that wraps the
   command in a job on the `cpu` partition is needed for processor tests and analysis.
8. `CLAUDE.md` and about 2600 tracked records (manifests, journals) name the path
   `/data/haiyangw/nrpic`: records stay as they are; `CLAUDE.md` gets a Delta section once
   the port tests hold.
9. `harness/bin/nrpic-usage` (the 95 per cent pause) calls the `claude` command: it works
   where the sessions run.
10. LaTeX for the notes: `module spider texlive` [TO VERIFY]; otherwise notes compile on `anta`.

## 9. Open for the user

1. The allocation's account names and its size in card-hours, and whether it holds
   processor hours (`-delta-cpu`); without them analysis jobs are charged on card nodes.
2. A larger `/work/hdd` quota (default 1 TB; section 3).
3. The job cap on Delta (kept at five until you say).
4. Where the sessions run. [JUDGEMENT] One orchestrating session on a Delta login node with
   few helpers at a time, its processor work in `cpu` jobs; the knowledge base, the notes
   and the reading of runs already on `anta` stay on `anta`. A dozen sessions with local
   analysis, as on `anta`, would break the login nodes' limits.
5. Which runs of `anta` to continue on Delta rather than start again (section 2).
6. Still waiting from before: the deletion lists (`tracks/*/DISK.md`; `/data` is 97 per cent
   full) and the page published by mistake.

## 10. Pointers

- Rules and capabilities: `CLAUDE.md`; commands: `harness/RULES.md`; driving sessions:
  `coord/RUNBOOK.md`; program: `coord/CHARTER.md`; decisions: `coord/DECISIONS/` (0087 this
  migration; 0083 and 0086 the yardstick rule; 0033 the queue cap; 0010 one code base).
- Releases: `tracks/core/CHANGELOG.md`, `tracks/core/RELEASE-v0.13.md`; interfaces
  `coord/INTERFACES/`; build and run scripts `scripts/README.md`.
- Session records now tracked: `tracks/orch/records/` (reports per owner of wave 3, batch
  results, the release texts of every published executable, the queue at the handoff).
- Delta's documentation, read 2026-12-04:
  `https://docs.ncsa.illinois.edu/systems/delta/en/latest/user_guide/` with the pages
  `architecture.html`, `running_jobs.html`, `data_mgmt.html`, `prog_env.html`,
  `software.html`, `login.html`, `citizenship.html`. Not read: `job_accounting.html`
  (balance and charging). The two pages disagree on home snapshots (14 or 30 days).
