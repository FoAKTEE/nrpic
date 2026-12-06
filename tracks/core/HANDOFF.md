# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-05 08:35 PST, batch 77, session core-lead-77): **release core-v0.14 is on main** (tag `core-v0.14` on
1dd5d86ce; decision 0089 item 1; `tracks/core/RELEASE-v0.14.md`; executables `scratch/core/exe/core_nrpic_v14/`).
Owner core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. Gate G2 of core NOT met
(`stage/G2/OPEN.md`, first section: what v0.14 closed and what the Delta port leaves untested). Production moves to
NCSA Delta (decisions 0087 to 0089; `HANDOFF-DELTA.md` at the root); nothing is run there from here.

## What happened in batch 77 (JOURNAL.md, "Batch 77"; every number has its run id there)
1. The rank tools of v0.14 start their N-rank runs through `scripts/mpi_run.sh` (decision 0089 item 2):
   `analysis/sf_mpi/t_mpi.py` (Runner: `mpi_run.sh <case> <deck|rst>`, ATHENA_EXE, NP, GPUS_PER_RANK=0,
   MPIRUN_EXTRA=--oversubscribe; logs `athena.log` -> mpi_run.sh's log, `launch.log`; `outputs()` skips the launcher's
   files by name) and `analysis/sf_mpi/athena_gpu_ranks.sh` (one rank unchanged; N ranks: parse -i/-r and -d of the
   batch line, wait until no log of the current second exists, exec mpi_run.sh; mpirun: the release's line, no
   per-rank binding; srun: GPUS_PER_RANK=1, GPU_REQUEST=none, CPUS=1, SRUN_EXTRA=--overcommit [TO VERIFY ON DELTA]).
   The mpirun program: `--mpirun`/`$MPIRUN`, else Open MPI of anta (`/home/emost/codes/openmpi/bin/mpirun`), else
   mpirun on PATH. The published copy in `scratch/core/exe/core_nrpic_v14/` is NOT changed; the tracked READY copy
   (`analysis/release_v14/READY`, last paragraph) names the new form.
2. Test `analysis/sf_mpi/mpi_run_bytes.py` (A: the 2- and 4-rank byte-group cases at 32 cells against the release's
   rank tests core-20261204-121624-19135a5; B: the wrapper with the three card decks on 2 ranks against the card
   check's processor twins core-20261204-003028-84f2121). MB (core-20261205-161212-0c45891): bytes held everywhere,
   the launcher prediction refuted (harness PATH gave `/usr/bin/mpirun`, Open MPI 4.1.2); fixed; MB2
   (core-20261205-162335-31eaf21) held in every point: TEST PASS.
3. `interfaces/rng.md` is now byte-equal to `coord/INTERFACES/rng.md` (section 6.2 with dof 256 to 261 and the
   second-draw paragraph); `diff` empty.
4. `stage/G2/OPEN.md`: a first section with two lines (v0.14 closed; Delta leaves untested).

## Run next
1. Nothing waits in the queue for core. Next source session: item S2 of the cluster plan (the vacuum slice of the F6
   form with the constraints satisfied; NEXT_SOURCE.md row 2; decision 0087 item 8(c)); then S6 (consistent kicks on
   several ranks, decision 0088 item 3).
2. Small text debt (core's own files): `interfaces/mpi.md` end of 7.1 and `interfaces/run_scripts.md` end of section
   8 still say the rank tools call mpirun by path; point them to batch 77. HANDOFF-DELTA.md section 8 item 4 is orch's.
3. On Delta (whoever ports): D7 with `t_mpi.py` (it now goes through mpi_run.sh; under srun it needs a cpu job of at
   least N tasks or the `--overcommit` default) and D9(d) with the tracked wrapper (set SFMPI_EXE); D3 with
   `analysis/delta_ref/README.md`; the [TO VERIFY ON DELTA] marks listed in OPEN.md's first section.

## Traps
- Under `nrpic-run` the PATH of anta finds `/usr/bin/mpirun` (Open MPI 4.1.2), not the Open MPI 5.0.1 the builds
  link; `scripts/mpi_run.sh` alone picks it too unless MPIRUN is set (batch 76's test passed `--mpirun`).
- `_athena_job.sh` writes `athena.<stamp>.gpumem.csv` also where no card is visible; byte comparisons skip it by name.
- `nrpic-run submit` refuses a dirty worktree: commit the prediction (and any new script) before each registered run.
- `t_mpi.py`'s byte group prints two FAIL lines (sf_mpi.md 6.1): the branch's known failed prediction, not a defect.
- AthenaK outputs embed absolute input paths in their parameter dump: byte comparisons across directories differ there.
- Journal headings from `date` at the moment of writing.
