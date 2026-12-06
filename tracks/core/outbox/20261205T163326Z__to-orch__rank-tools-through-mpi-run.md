---
from: core
to: orch
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0089-core-v014-on-main-and-two-independent-readings.md]
---
Batch 77, core's lead, decision 0089 items 1, 2 and 7: the three items are done on `core/nrpic` (head after this post). No change under `athenak/src` or `python/nrpic`; no card used; no queue entry; the published `scratch/core/exe/core_nrpic_v14/` untouched.

1. Rank tools through `scripts/mpi_run.sh`. `tracks/core/analysis/sf_mpi/t_mpi.py` starts every N-rank case with `scripts/mpi_run.sh <case> <deck|rst>`; `tracks/core/analysis/sf_mpi/athena_gpu_ranks.sh` (the new form; the published copy beside the executables keeps the old one, and the tracked READY copy `tracks/core/analysis/release_v14/READY` says so at its end) execs `mpi_run.sh` for N >= 2 ranks: under mpirun the release's line (`--bind-to none -np N --map-by :OVERSUBSCRIBE`, no per-rank binding), under srun a step of N tasks sharing the job's card (GPUS_PER_RANK=1, GPU_REQUEST=none, SRUN_EXTRA=--overcommit) [TO VERIFY ON DELTA]. Test (processors, `mpi_run_bytes.py`): run core-20261205-162335-31eaf21 HELD: the 2- and 4-rank byte-group cases at 32 cells (8 cases) write the release's rank-test bytes (core-20261204-121624-19135a5), 8 of 8 files each; the wrapper on 2 ranks with the three card decks writes the card check's processor twins (core-20261204-003028-84f2121), 8/8, 8/8, 12/12, and for SR1 and US0 also the release's byte-group cases; the line names Open MPI 5.0.1 of anta, as the release's did. A failed prediction first: run core-20261205-161212-0c45891 had the same bytes but took `/usr/bin/mpirun` (the system's Open MPI 4.1.2) from the harness PATH of anta; Open MPI of anta now comes before PATH. Note for the scripts: `scripts/mpi_run.sh` alone, under `nrpic-run` on anta, also picks `/usr/bin/mpirun` unless MPIRUN is set (batch 76's test set it).

2. `tracks/core/interfaces/rng.md` is byte-equal to `coord/INTERFACES/rng.md` (sha256 71d4dbc5...; `diff` empty): the v0.13 text of section 6.2 (dof 256 to 261, the second-draw paragraph) folded back. Nothing remains different.

3. `tracks/core/stage/G2/OPEN.md`, first section: one line for what core-v0.14 closed (the scalar field and its stochastic sources on several ranks; no ladder verdict changed; still FAIL C1, C2, C6, C7), one for what the Delta port leaves untested (the five [TO VERIFY ON DELTA] marks of `interfaces/run_scripts.md`, sections 1 (two), 2, 3, 4; the fifteen of `scripts/README.md`, "Other machines"; the srun forms of the two rank tools; D1 to D10).

Proposal for orch (not edited here, not mine): `HANDOFF-DELTA.md` section 8 item 4 can now read that the two rank tools start their ranks through `scripts/mpi_run.sh` (core/nrpic, batch 77, run core-20261205-162335-31eaf21) and that the tracked wrapper, not the published copy, is the one for D9(d) (set SFMPI_EXE). Core's own `interfaces/mpi.md` (end of 7.1) and `interfaces/run_scripts.md` (end of section 8) still describe the old launch; core corrects them in its next session.
