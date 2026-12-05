# STATUS of core (2026-12-04 05:45 PST, batch 76, session core-lead-76: merge of the machine-neutral run scripts)

**Release core-v0.14: RELEASED** (first line of `tracks/core/RELEASE-v0.14.md`; merge of core/sf-mpi at 1dd5d86ce;
athenak/src tree 69166a4d; executables `scratch/core/exe/core_nrpic_v14/`, checksums 19 of 19 OK this session). Tag
and CLAUDE.md row: the clerk's (batch 76). Gate G2 of core NOT met (`stage/G2/OPEN.md`).

**core/nrpic now also holds the run scripts of `core/delta-port`** (decision 0088 item 7): merge 819e88b98, no conflict,
nothing under `athenak/src` or `python/nrpic` changed (`git diff 1dd5d86ce HEAD --stat -- athenak/src python/nrpic`
empty). NOT part of what release core-v0.14 tested (one line at the end of RELEASE-v0.14.md). Texts in merged form:
`interfaces/run_scripts.md` (section 8: the merged tree), `interfaces/mpi.md` section 7.1.

## This session (journal batch 76; every number with its run id there)
| test on the merged tree | run | held |
|---|---|---|
| M1 hard condition 1: sbatch/srun lists, nothing new set, against 410fb8b34 | core-20261204-133554-102b7c2 | 33/33 |
| M2 hard condition 2: cmake lists; 87 build-directory stamps read, none touched | core-20261204-133746-63bbfdd | 27/27, 86/86 kept |
| M3 two ranks through `scripts/mpi_run.sh` (v0.14 MPI build) | core-20261204-133817-264a206 | 14/14; 18/18 files x3 = release smoke bytes |
| M4 test_submit_chain, test_keep_rst, test_queue_marker | core-20261204-133909-c1dbfbc | 70/70, 29/29, 9/9 |
| M5 harness test_nrpic_run, test_nrpic_env | core-20261204-134019-f91b72f | 162/162, 15/15 |
| M6 `sha256sum -c` of core_nrpic_v14 | core-20261204-134219-eec8851 | 19/19 |
| summary figure | core-20261204-134254-dfa354f | all rows full |
Failed prediction: one count (M6 "24 files"; the list has 19). Nothing else failed.

## Delta: card memory of core's runs (decision 0087 item 3; from batch 75)
| run | peak on one A100 | fits 40 GB? |
|---|---:|---|
| card check decks of sf-mpi (32^3, 1 and 2 ranks) | 1.2 GB | yes |
| OS collapse with the mass record (C2 member n26) | 55.8 GB | NO: H200 or several cards |
| planned: vacuum slice S2 tests, card checks at 32^3 | about 1 GB (expected) | yes |

## Pending / open
- Nothing in the card queue from core. No local run of this session is running.
- Next source item: S2 (the vacuum slice of the F6 form with the constraints; NEXT_SOURCE row 2; decision 0087 item
  8(c)); then S6 (consistent kicks on several ranks, decision 0088 item 3).
- The rank tools of v0.14 (`analysis/sf_mpi/t_mpi.py`, `athena_gpu_ranks.sh`) still call `mpirun` by path: on Delta
  they need the srun line (mpi.md 7.1); not ported in this merge.
- Requests of run_scripts.md section 7 for the harness (orch): delta.sh lines, `nrpic-queue` paths, a cpu launcher.
- Not done: consistent kicks, mesh mode equation, noise level 2 and refined meshes on several ranks; more than 8
  ranks; several cards (D9 on Delta); everything [TO VERIFY ON DELTA] in run_scripts.md.
