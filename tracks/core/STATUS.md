# STATUS of core (2026-12-04 05:30 PST, batch 75, session core-lead-75: release session of core-v0.14)

**Release core-v0.14: RELEASED** (first line of `tracks/core/RELEASE-v0.14.md`): the scalar field and its stochastic
module on several MPI ranks (branch core/sf-mpi, merged into core/nrpic at 1dd5d86ce; athenak/src tree 69166a4d).
Published `scratch/core/exe/core_nrpic_v14/` (athena_cpu, athena_cpu_mpi, athena_cpu_omp, athena_gpu_mpi,
athena_gpu, athena_gpu_ranks.sh; READY, COMMIT, SHA256SUMS, examples; the three texts also tracked in
`analysis/release_v14/`). Tag and CLAUDE.md row: the clerk's. Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## This session (journal batch 75; every number with its run id there)
- q0176 card check: K1, K2, K3 HELD as written (judge core-20261204-114835-c4949e4); no standing rule needed.
- R1 75/75 identical to core-v0.13 (core-20261204-115541-61a0cc9); R2 180/180, R3 restart, MPI smoke, chains, twins
  (core-20261204-120457-48946e9, stopped by me in its 64-cell part, recorded failed); R4 rank tests at 32 cells, merged
  MPI build = branch MPI build in 160 files (core-20261204-121624-19135a5). One rank: nothing changes without an
  option; several ranks: `<scalar_field>` runs instead of stopping.
- q0173 (OS with the mass record) read: OS-M (a), (d) held; (b), (c), (e) refuted (core-20261204-120106-cd3929e).
- Delta D3 reference set made: core-20261204-130354-7ffe92b (outputs `scratch/core/delta_ref/`, 7.5 GB), table and
  figure core-20261204-131923-ec501d3, records in `analysis/delta_ref/` (README says how to use it on Delta).
- Predictions failed: P75-2's range (low end), OS-M (b), (c), (e), DR3 (both ends); DR4 held in data only (paths).

## Delta: card memory of core's runs (decision 0087 item 3; peak from the athena.*.log footers)
| run | peak on one A100 | fits 40 GB? |
|---|---:|---|
| card check decks of sf-mpi (32^3, 1 and 2 ranks) | 1.2 GB | yes |
| OS collapse with the mass record (C2 member n26, `release_v13/os_mass`) | 55.8 GB | NO: H200 or several cards |
| planned: vacuum slice S2 tests, card checks at 32^3 | about 1 GB (expected) | yes |
Any repeat of the C2 Oppenheimer-Snyder series on Delta needs more than 38 GB.

## Pending / open
- Nothing in the card queue from core. No local run of this session is running.
- Next source item: S2 (the vacuum slice of the F6 form with the constraints; NEXT_SOURCE row 2; decision 0087 item 8(c)).
- Machine-neutral run scripts (0087 item 8(a), second half): not this session's.
- Not done: consistent kicks, mesh mode equation, noise level 2 and refined meshes on several ranks; more than 8 ranks;
  several cards (D9(d) on Delta); a fresh-card-build card run.
