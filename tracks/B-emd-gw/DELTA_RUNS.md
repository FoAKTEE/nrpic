# Track B on Delta: which card each planned member needs (batch 77, 2026-12-05)

Rule (decision 0087 item 3, `HANDOFF-DELTA.md` section 2 and rows 5-6 of its run table): Delta's A100
hold 40 GB; a run above about 38 GB on one card goes to an A40 (48 GB) when it is below about 45 GB,
to an H200 (141 GB, charge factor 3.0), or to several cards with MPI. Nothing is run on Delta from
here; every number below is from a run on `anta` (A100 80 GB PCIe) with its run id, or marked as an
estimate with the arithmetic shown. A comparison never mixes releases.

## Measured on anta (peak card memory = `gpu_mem_peak_MiB` of the job logs)

| Member | Mesh, particles per cell | Peak | Card-h to t = 21.9 (a = 143) | Disk | Run |
|---|---|---:|---:|---:|---|
| population 128^3, Gamma driver | 128^3, 1 | 5533 MiB | 0.185 (666 s) | 44 GiB | B-20261124-210431-6bf48af (mem_fit B-20261128-030350-19295a4) |
| population 128^3 | 128^3, 8 | 6653 MiB | 0.774 (q0107) | 82 GiB | B-20261124-223926-33194d9; q0107 B-20261128-034731-640f4f4 |
| q0060 (gd256) | 256^3, 1 | 31593 MiB (30.9 GiB) | 3.74 (13481 s) | 261 GiB (27 restart files, 161.6 GiB) | B-20261126-105021-6343c13 |
| M8 (q0127) | 256^3, 8 | 40553 MiB (39.6 GiB) | 13.82 (17 segments) | 863 GiB (restart files 557.6 GiB) | B-20261201-143118-79d4c7a |
| first source, e1_p1_n128 | 128^3, 1 | 6315 MiB (batch peak) | 0.38 (1362 s to t = 21.66) | 31 GiB | B-20261119-153655-2deca0a |

Linear fit to the two 256^3 members [arithmetic, this session]: 80 bytes per particle; 1833 bytes per
cell with the 987 MiB constant of mem_fit B-20261128-030350-19295a4. One deck family, MeshBlock 64^3
(the port test D10 re-measures on Delta).

## Where each planned member goes

| Planned member | Peak (one card) | Delta card | Why |
|---|---:|---|---|
| A3 (0.056, 128^3, 1 ppc; scope step 7, only if its data converge) | about 5.5 GiB (as B-20261124-210431-6bf48af) | one A100 | far below 38 GB |
| seeds, gauge or slicing legs at 128^3 (1 or 8 ppc) | 5.5-6.7 GiB | one A100 | measured |
| F256 (first source, 256^3, 1 ppc; scope item 8, step 6) | 31-36 GiB [ESTIMATE] | one A100 only if a first segment measures below 37 GiB; else one A40 | 30.9 GiB for the population deck at the same mesh and particles (q0060); the first-source deck took 1.14 times the population deck at 128^3 (6315/5533 MiB), which gives 35 GiB |
| M8b (0.028, 256^3, 8 ppc; scope step 8, only if 20 card-h remain) | 39.6 GiB (as M8) | one A40 (48 GB) or one H200 | does not fit a 40 GB A100 |
| a repeat of M8 (not planned; M8 is read) | 39.6 GiB | A40 or H200 | as M8b |
| P512 (the 512^3 member, below) | 240 GiB at 1 ppc, 310 GiB at 8 ppc [ESTIMATE] | several cards | no single Delta card holds it |

[TO VERIFY on Delta, D10] The A40's double-precision rate is far below the A100's (vendor sheet, not
read here); the card-hours of an A40 member must be measured on a short segment before a long chain
is planned. An H200 member costs three times its hours in allocation.

## F256 as a run list (not entered here: it would write more than this batch's disk rule allows)

| Field | Value |
|---|---|
| Deck | `tracks/B-emd-gw/first_source/inputs/conv.athinput` with `mesh/nx1..3=256`, `meshblock/nx1..3=64`, `particles/traj_ntrack=382`, `output2/dt=0.2`, `output3/dt=2.0`, particle and field files of a 256^3 first-source data set (the overrides of e1_p1_n128, B-20261119-153655-2deca0a) |
| Data first | the first-source generator at 256^3 (B-20261119-142435-275bd43 made 64^3 and 128^3); a processor run, cost not measured at 256^3 |
| End | a = 140 (t = 21.66), as e1_p1_n128 |
| Memory | 31-36 GiB [ESTIMATE above]; measure the first segment |
| Card-h | 6-9 on an A100 (scope item 8: 0.38 card-h of e1_p1_n128 times 16 = 6.0, times the population's 256/128 ratio 20 = 7.6, plus restarts) [ESTIMATE] |
| Disk | 0.26 TiB with every restart file (gd256: 261 GiB; e1_p1_n128 31 GiB times 8 = 248 GiB [arithmetic]); about 0.12 TiB with `--keep-rst 3` (DISK.md) |
| Chain | priority 5, `--keep-rst 3`, `--keep-rst-list` with the first and last restart; segments of one hour (7-10 segments) |
| Predictions | F1, F2 of scope/SCOPE_G3.md section 8 (written 2026-11-28) |
| Release | the release of the 64/128 members' comparison build or a newer one with the two 128/64 members rerun on it (no mixing of releases) |

## P512 as a run list (not planned in SCOPE_G3; the third mesh of G3-2 and C7 if the gate review asks)

| Field | 1 ppc | 8 ppc |
|---|---|---|
| Deck | `population/inputs/pop_gr_run.athinput` with q0060's Gamma-driver overrides, `mesh/nx1..3=512`, `meshblock/nx1..3=64` (512 blocks) | same |
| Data first | the constraint-solved data of `cosmo/ic` at 512^3 (the 256^3 solve, B-20261128-030420-33ccdca, was estimated at 30-55 h on one core in the scope; its wall time is not read here; 512^3 not measured; Delta `cpu` partition) | same, 8 ppc particle file |
| Memory | 240 GiB in all [ESTIMATE, fit above]; 30.9 GiB per card on 8 cards (one 256^3 piece each) plus MPI buffers (not measured) | 310 GiB; 39.6 GiB per card on 8 cards does not fit an A100 |
| Cards | 8 A100 (one `gpuA100x8` node or two `gpuA100x4`) or 2-4 H200 | 16 A100, 8 A40, or 4 H200 (78 GiB each) |
| Card-h (one-card equivalent) | 60-75 (q0060's 3.74 times 16-20: 8 times the cells, twice the cycles; 20 is the measured 256/128 ratio) [ESTIMATE]; MPI losses not measured | 221-276 (M8's 13.82 times 16-20) [ESTIMATE] |
| Disk | 2.0 TiB with every restart file (gd256 261 GiB times 8); 0.92 TiB with `--keep-rst 3` [arithmetic] | 6.7 TiB; 2.7 TiB with `--keep-rst 3` (M8 863 GiB times 8) [arithmetic] |
| Before it | the population deck has never run on several ranks: a two-rank processor test of `pop_gr_run` at 64^3 against one rank (bytes or round-off of the band strain, `pop.cstat.hst` and the guard on rank 0) [TO VERIFY]; its options are not in the list that stops on several ranks (`coord/INTERFACES/mpi.md`: pusher midpoint, no collisions, no `id_solve`, no `deposit_fine_shape`) but the cosmology diagnostics and the guard are "not tested on several ranks" there | same |
