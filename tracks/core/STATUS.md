# STATUS of core (2026-12-05 08:35 PST, batch 77, session core-lead-77: two small items of the lead)

**Release core-v0.14: RELEASED** and on main (tag `core-v0.14` on 1dd5d86ce; decision 0089 item 1). Gate G2 of core
NOT met (`stage/G2/OPEN.md`: still FAIL C1, C2, C6, C7). Production moves to NCSA Delta (decisions 0087 to 0089).

## This session (journal batch 77; every number with its run id there)
| item | what | run | outcome |
|---|---|---|---|
| 1 | `analysis/sf_mpi/t_mpi.py` and `athena_gpu_ranks.sh` start their N-rank runs through `scripts/mpi_run.sh` (mpirun, Open MPI of anta first; srun where no mpirun) | MB core-20261205-161212-0c45891 | bytes held, line REFUTED: the harness PATH gave the system's Open MPI 4.1.2; fixed |
| 1 | the same after the fix (Open MPI of anta before PATH) | MB2 core-20261205-162335-31eaf21 | HELD: A 8 cases x 8/8 files, B 8+8, 8+8, 12/12; release's line |
| 2 | `interfaces/rng.md` = `coord/INTERFACES/rng.md` (section 6.2: dof 256 to 261, second draws) | none (`diff`, sha256 71d4dbc5) | equal; nothing remains different |
| 3 | `stage/G2/OPEN.md`: one line for what v0.14 closed, one for what the Delta port leaves untested | none | written |
The published directory `scratch/core/exe/core_nrpic_v14/` is unchanged (its wrapper still calls mpirun by path); the
new wrapper is `analysis/sf_mpi/athena_gpu_ranks.sh`, named in the tracked READY (`analysis/release_v14/READY`, end).

## Delta: card memory of core's runs (decision 0087 item 3; from batch 75)
| run | peak on one A100 | fits 40 GB? |
|---|---:|---|
| card check decks of sf-mpi (32^3, 1 and 2 ranks) | 1.2 GB | yes |
| OS collapse with the mass record (C2 member n26) | 55.8 GB | NO: H200 or several cards |
| planned: vacuum slice S2 tests, card checks at 32^3 | about 1 GB (expected) | yes |
Planned runs above 38 GB on one card: the Oppenheimer-Snyder members of C2 (n26 measured 55.8 GB; h7 modelled
about 59 GB; h8 about 125 GB, several cards).

## Pending / open
- Nothing in the card queue from core. No local run of this session is running after the close.
- Texts that still say the rank tools call mpirun by path (core's own, not named in this task, left for the next
  session): `interfaces/mpi.md` end of 7.1, `interfaces/run_scripts.md` end of section 8; orch's
  `HANDOFF-DELTA.md` section 8 item 4 (proposal in the post to orch).
- Next source item: S2 (the vacuum slice of the F6 form with the constraints; decision 0087 item 8(c)); then S6
  (consistent kicks on several ranks, decision 0088 item 3).
- Not done: consistent kicks, mesh mode equation, noise level 2 and refined meshes on several ranks; more than 8
  ranks; several cards (D9 on Delta); every [TO VERIFY ON DELTA] (OPEN.md, first section).
