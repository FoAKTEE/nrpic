# Journal of source item C2 on Delta: the lapse ladder as `<z4c_amr> method = lapse_ratio`

Core-role agent (AGENT_RULES.md "Core role on Delta"; orchestrator journal entries 44 and 45), worktree
`wt/core-c2`, branch `delta/core-c2` from `delta/port` at release core-v0.14 (7b8daa8dc). Owner id of
the runs: orch (the Delta harness registers every run under it). Work order: `tracks/orch/delta/pbh/
outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md`, section C2, and the orchestrator's brief of
2026-12-04 (four tests a to d, an interface note, a proposed F6 variant deck). Predictions are written
here BEFORE a test runs; outcomes follow, failed ones included; a prediction is never rewritten.
Interface text: `tracks/core/interfaces/delta_c2_lapse_ratio.md`. Tools and decks:
`tracks/core/analysis/delta_c2/`. Source files of the item: `athenak/src/z4c/z4c_amr.hpp`,
`athenak/src/z4c/z4c_amr.cpp`, and no other.

## 2026-12-04 18:13 CST, entry 0: what was read, and what the draft and the F6 deck get wrong

The session was stopped by a usage limit between 12:50 and 18:00; the source below was written and the
serial build made (12:51 to 13:04) before the stop, nothing was run. Headings carry the time of writing.

Read: AGENT_RULES.md, CLAUDE.md (home), the draft (C2 and C1), `tracks/core/interfaces/cosmo_amr.md`
(all), `collapse/README.md`, `collapse/decks/f6_peak.athinput`, techpaper section 09, tracks/core/
HANDOFF.md and RELEASE-v0.14.md, decisions 0010 and 0083, `coord/INTERFACES/sf_mpi.md` sections 1 to 5,
the Delta journal entries 23, 26, 30, 31, 33, 35 to 47, the C1 journal entries 0 to 5. Source at
core-v0.14: `z4c/z4c_amr.{hpp,cpp}`, `particles/nrpic_refine.cpp`, `pgen/nrpic/nrpic_cosmo.cpp`,
`mesh/mesh_refinement.cpp:40-520`, `mesh/meshblock_tree.cpp:95-300`, `mesh/build_tree.cpp:44-230`,
`driver/driver.cpp:552-660`, `z4c/z4c_calcrhs.cpp:40-72, 680-712`, `scalar_field/scalar_field_sums.hpp`,
`scalar_field/scalar_field_mpi.cpp:113-143`, `outputs/history.cpp:170-260`.

Findings before any run (each a reading of the source; the ones marked TEST get a run below):

1. **The premise "the ladder needs the particle module" looks wrong for `nrpic_cosmo`** (TEST, P-pamr).
   `nrpic::CosmoRefine` (`nrpic_refine.cpp:269-416`) reads the particle module only for the
   particles-per-cell criterion (`use_ppc`, line 292); the lapse and chi ladders use the Z4c state
   alone, and `nrpic_cosmo` enrols the function whether or not `<particles>` exists
   (`nrpic_cosmo.cpp:82-83`). So `<particles_amr> lapse_ratio_<n>` should already run without particles
   in the generator the collapse leg uses. What C2 then adds is: (a) a box mean that does not depend
   on the number of ranks (the released one is a plain sum per rank and `MPI_Allreduce`, lines 335-349);
   (b) the ladder in every generator that calls `Z4c_AMR::Refine` (eleven of them), not in
   `nrpic_cosmo` alone; (c) a record of every flag (`verbose`). If P-pamr holds, the released ladder is
   also an independent implementation to compare mine against.
2. **The static levels of the proposed F6 deck are not read** (TEST, P-f6mesh). The mesh takes static
   regions from blocks whose name begins `refined_region` (`build_tree.cpp:81`); the deck
   `collapse/decks/f6_peak.athinput` names them `<refinement1>` to `<refinement4>`. The parameter reader
   accepts unknown blocks, so the deck would run on the 64 root blocks alone, without a message.
   For the collapse agent and C1; the proposed variant deck of this item uses the right name.
3. **The scalar-field generator has no refinement function** (`pgen/nrpic/scalar_field_tests.cpp`;
   `user_ref_func` is set in `nrpic_cosmo.cpp:82` and `nrpic_cf.cpp:400` only among the nrpic
   generators). An adaptive mesh with `<amr_criterion0> method = user` there calls a null pointer, as
   `nrpic_cosmo` did before core-v0.5. The brief's "scalar-field kination deck" cannot carry test (b)
   without a change outside this item; test (b) is therefore the vacuum case in `nrpic_cosmo`.
4. **`lapse_kdriver` takes its reference values per rank** (`z4c_calcrhs.cpp:49-70`): the mean of Khat
   and the largest lapse come from one `Kokkos::parallel_reduce` over the cells of the rank, with no
   reduction over ranks. On several ranks every rank would drive towards its own mean. The F6 gauge uses
   this driver. Not in this item's files; named in the report and in the interface text as a stop for
   several ranks. (Its sum is also a reduction of the execution space, so its last digits depend on the
   back end.)
5. **How the driver treats flags** (needed for the predictions): `CheckForRefinement` zeroes every flag,
   increments a per-block counter every cycle, calls the criteria on check cycles
   (`ncycle % ncycle_check == 0`, after the outputs of the cycle), then drops refinement at the mesh's
   finest level, derefinement at the root, and every flag of a block whose counter is below
   `refinement_interval`. A group of eight siblings is derefined only if all eight are flagged -1 and no
   neighbour's adjacent child is refined (`MeshBlockTree::Derefine`); refining a block makes all 26
   neighbours of its level exist (`Refine`, `AddNode`). Blocks refined for that balance count as changed.
6. The existing methods assign flags (chi, dchi, lohner where they have an opinion; tracker everywhere);
   the last criterion wins. `CosmoRefine` then takes the larger of that and the `<particles_amr>` flag.

## 2026-12-04 18:13 CST, entry 1: the implementation as first written (before any run of it)

`z4c_amr.hpp`: one more value of the enum (`LapseRatio`), one method, three members (the ladder, the
hysteresis, the verbosity). `z4c_amr.cpp`: a branch of the constructor, one line in `Refine`, the new
function `RefineLapseRatio` (154 lines added with comments and the start-up line; the draft's "about 80"
counted the kernel and the flags).

- Options, read only when `method = lapse_ratio`: `lapse_ratio_1`, `lapse_ratio_2`, ... (read until one
  is missing; at least one, else a stop), `hysteresis` (default 0.1, negative: stop), `max_level`
  (default: the length of the ladder; the ladder is cut there), `verbose` (0, 1, 2).
- Rule, r = min(alpha over the active cells of the block)/<alpha>: level l-1 -> l where r < ratio_l; a
  block of level l >= 1 is kept where r <= (1 + hysteresis) ratio_l and flagged for derefinement above;
  blocks above the ladder are flagged for derefinement; a ratio that is not a number changes nothing.
  The flag of every block is assigned (as `tracker` does); the radii of `<z4c_amr>` act afterwards.
- **The mean in a fixed order.** Per block one kernel thread adds the cells of a row (x1), the rows of a
  plane (x2), the planes of the block (x3) with sequential loops: no reduction of the execution space,
  the order of `scalar_field_sums.hpp`, the same on a card. The block sums and minima of every rank are
  gathered (`MPI_Allgatherv`, the pattern of `refine_flag` in `CheckForRefinement`), and every rank adds
  the block sums in global order, each multiplied by 8^-level with `std::ldexp`. The weights are exact
  powers of two, so the products are exact and a fused multiply-add cannot change a digit; the divisor
  is the same sum of 8^-level times the cells of a block, which is exact (it is the number of root
  cells). The cell volume of the root cancels: this is the coordinate-volume mean.
  I did not call `scalarfield::SfOrderedSums`: it returns totals, and the flags and the record need the
  numbers per block; a module of Z4c should also not depend on the scalar field.
- `verbose = 1`: one line per check from rank 0 (cycle, time, blocks, mean and smallest ratio with 17
  digits, number of blocks flagged up and down by the criterion, before the driver's limits);
  `verbose = 2`: also one line per MeshBlock of the whole mesh (level, logical location, ratio, flag).
  Rank 0 has the minima of every block, so the record is complete on any number of ranks.
- Start-up line on rank 0 with the ladder, and a note when (1 + hysteresis) ratio_l >= 1 for a level
  (such blocks are derefined only where the lapse exceeds the mean by that factor).

Not built: sub-cycling, a criterion on chi, anything in the particle module's function.

## 2026-12-04 18:13 CST, entry 2: predictions before the first runs

Executables: NEW = `wt/core-c2/.work/build_cpu_c2/src/athena` (serial, sha256 9186249a..., built 13:04
from the source of entry 1), NEWMPI = `.work/build_cpu_mpi_c2` (to be built), REL = the release
executable `.work/build_cpu_v14/src/athena` of the main checkout (sha256 0ff1d963..., Delta journal
entry 40).

**P-B (bytes with the option absent).** `run_bytes.sh`: NEW against REL on
`problems/tests/adm_mass_puncture.athinput` as it stands, `problems/puncture/by_eta.athinput` for 32
cycles (adaptive, `method = tracker`), and the same with `z4c_amr/method=chi`. Every output file
identical, the same number of files on both sides, in all three. The two adaptive cases regrid at
cycles 8, 16, 24, 32 (`ncycle_check = 4`, `refinement_interval = 8`) or not at all if the tracker radius
asks for nothing; I do not know which, and it does not enter the clause. Refuted by one differing or
missing file. If it fails only in the adaptive cases the cause is my edit of `Refine` or the changed
class layout; if in the first too, the two builds differ for another reason and I say so.

**P-f6mesh.** AthenaK's mesh-only mode (`-m 1`) on `collapse/decks/f6_peak.athinput` as it stands
reports 64 MeshBlocks, all on the root level; with the four blocks renamed `<refined_region1..4>` it
reports the 687 of the deck's own comment (root 56, then 37, 189, 189, 216). Refuted if the deck as it
stands gives more than 64, i.e. if `<refinement1>` is read somewhere I did not find.

**P-pamr.** REL with `decks/unit_dip.athinput`, `z4c_amr/method=trivial` and a block `<particles_amr>`
with the same ladder (0.9, 0.75, 0.6, hysteresis 0.1, verbose), no `<particles>` block: it runs to
cycle 12 with status 0 and refines. Its lines "NRPIC refine: cycle c ... blocks n flagged +u -d ... min
lapse ratio r" agree with the lines of NEW's case a1 below at every cycle: n, u, d equal, r within
1e-13 relative (the two means add the same numbers in another order). Refuted by a crash without
particles (then the draft's premise is right), or by a differing count.

**P-a (unit test, `run_unit.sh`).** Box [0, 6)^3, root 48^3, MeshBlocks 8^3 (216 root blocks of side 1),
flat initial slice, the lapse 1 - 0.5 sum_images exp(-r^2/(2 0.5^2)) about (0.45, 3.3, 2.6), which lies
0.45 from the periodic face x1 = 0; every lapse coefficient zero, so the lapse keeps its values (to the
rounding of the Runge-Kutta registers, about 1e-14). Ladder 0.9, 0.75, 0.6, hysteresis 0.1,
`ncycle_check = 1`, `refinement_interval = 2`, 12 cycles, `verbose = 2`. The prediction of each case is
the file `pred_<case>.json` that `predict.py` writes before the executable runs: the analytic lapse at
the cell centres of every leaf, the rule of entry 1 written a second time in `c2lib.flag_of`, and my
emulation of the driver from its source (entry 0, finding 5; `c2lib.Tree`). Clauses:
- (i) at every check cycle 1 to 12 the set of MeshBlocks (level and logical location) of the run equals
  the predicted set, and the flag of every block equals the predicted flag (cases a1 to a5);
- (ii) the ratios differ from the analytic ones by at most 1e-3 (blocks created by the code hold
  prolonged values, not analytic ones; I estimate the fourth-order interpolation error of this dip at
  one or two 1e-4 at the root spacing), and by at most 1e-12 while the mesh is the root mesh (cycles 1
  and 2 of a1, a2, a4, a5; there the file holds the analytic values);
- (iii) by hand, before the predictor has run: regrids at cycles 2, 4, 6 and none after in a1; between
  600 and 1100 blocks at the end of a1; no block of level 3 in a2 (ladder cut) and in a5 (mesh limit),
  where the criterion keeps flagging level-2 blocks up (+n in every line) and the driver drops it; a4
  (no dip): 216 blocks, mean and smallest ratio exactly 1, no flag at any cycle; a3 (static level 1 over
  48 root blocks at the start, 552 blocks): the groups with all eight ratios above 0.99 are derefined at
  cycle 2, those holding a ratio between 0.9 and 0.99 stay to the end although a1 never creates them
  (the hysteresis band), and levels 2 and 3 arrive at cycles 2 and 4 (level 1 exists from the start);
- (iv) NEWMPI on 1 and on 4 ranks (a1 and a3): the criterion's lines (every block line and every
  summary line, 17 digits) are the same text on 1 and 4 ranks, and the same text as NEW's. This is the
  clause on the ordered mean. The history file may differ between rank counts (its sums are reductions
  per rank, upstream); not a clause.
Refuted by any differing set or flag, a ratio error above 1e-3, or one differing character in (iv).
If the predictor's smallest margin (distance of a ratio from a deciding threshold) is below 1e-3 in a
case, that case cannot be predicted to the block and I say so instead of calling it held.

## 2026-12-04 18:31 CST, entry 3: two runs lost to memory limits; a second look at the static levels of the F6 deck

The processor lane came up at 18:23 (job 24996087, node cn137, 64 of its 128 cores). Two findings on
the lane itself: an overlapping step of n cores is given the first n cores of the allocation, where
every agent's steps then run on top of each other, and a mask outside them is refused ("CPU binding
outside of job step allocation"); a step that asks for all 64 cores accepts the mask. `reg.sh` does
that, and my steps sit on cores 96 to 103 and 112 to 119.

**Runs that tested nothing** (both registered, both failed for memory, no prediction touched):
- `orch-20261205-002747-c2aa9bd` (P-B): `adm_mass_puncture` ran and held (6 files identical); both
  `by_eta` cases were killed in both executables (status 137) under the step's 8 GB: the deck reserves
  room for 2048 MeshBlocks of 16^3 cells, about 34 GB. It has 428 blocks at the start. The driver
  now passes `mesh_refinement/max_nmb_per_rank=640` to both executables.
- `orch-20261205-002736-1da0062` (P-a): every case killed at start-up (status 137) under 6 GB: room
  for 1400 blocks of 8^3 cells is 6.2 GB at the least. Repeated with 20 GB.

**P-f6mesh, an addition before the run** (entry 2 predicted 687 blocks for the renamed deck, taking the
count from the deck's comment; that stands as written and may now fail). Reading `build_tree.cpp`
again for the proposed variant deck: a region of level l is turned into the range of level-l block
indices it overlaps, the lower end is rounded down to an even index and the upper end up to an odd one,
and nodes are added in steps of two. So a region refines every block of level l-1 it touches, whole;
it cannot make 6 blocks of level l per direction about a point that is a block corner on every level,
which is what the comment's "216 leaves" per level assumes. With the F6 regions (half widths 22.9,
17.15, 8.525, 4.2125 about the origin; level-1 blocks 11.5 wide) I expect instead 8 blocks per
direction on every refined level: 512 blocks on levels 2, 3 and 4 before leaves are counted, the level-2
cube reaching +-23, which makes every root block a neighbour of level 2 and so refines the whole root:
levels 0 to 4 with 0, 448, 448, 448, 512 leaves, 1856 blocks, 7.6e6 cells, 2.7 times the deck's
estimate. Refuted (and entry 2's number confirmed) if the mesh-only run reports 687. C1's working deck
has the blocks renamed since about 18:25 and still expects 687 (its P-F6s).

## 2026-12-04 18:39 CST, entry 4: first outcome of the unit test (case a1), and what I state before looking further

Run `orch-20261205-003201-f4c41bf` (serial, cases a1 to a5 in turn; a1 has finished, 5 min 38 s, 10.7 GB).
Case a1 against `pred_a1.json` (written 18:32:07, before the executable started):

| Clause | Prediction | Outcome |
|---|---|---|
| (i) MeshBlocks | the predicted set at every check | **held**: 216, 216, 328, 328, 566, 566, then 846 at cycles 7 to 12, the same set as predicted at all 12 checks |
| (i) flags | every flag equal | cycles 1 to 6: all equal (+16 -0, +23 -18, +30 -106). **Cycles 7 to 12: 2 flags of 846 differ** (run +0 -197, predicted +0 -195) |
| (ii) ratio, refined mesh | within 1e-3 of the analytic value | held: at most 3.9e-5 |
| (ii) ratio, root mesh | within 1e-12 (cycles 1, 2) | **failed**: 9.7e-7 at cycle 1, 1.9e-6 at cycle 2 |
| (iii) regrids | cycles 2, 4, 6, none after; 600 to 1100 blocks | held (846) |

The failed clause (ii) is my error about the deck, not about the criterion: the lapse is not frozen.
Every lapse coefficient is zero, but the Kreiss-Oliger dissipation (`diss = 0.5`) acts on the lapse
like on every field, and on a Gaussian of width one third of a root block it moves the minimum by 1e-6
per step (the difference doubles from cycle 1 to cycle 2). The mean agrees to 1.7e-15 at cycle 1, which
is the order of the sum; that part of the clause was right.

The two differing flags: the predictor reported, before the run, a smallest margin of 3.5e-6 at
cycles 7 to 12 (distance of a predicted ratio from a threshold that decides its flag), which is below
the 3.9e-5 by which the fields of prolonged blocks differ from the analytic dip. Entry 2 said that
such a case cannot be predicted to the block. **Stated now, before I have seen which two blocks they
are:** both are blocks whose predicted ratio lies within 1e-4 of the threshold that decides the flag
(the derefinement threshold 1.1 ratio_l of their level, since the count of -1 flags is what differs),
and the run's ratio lies on the other side of it. Refuted if either block is farther than 1e-4 from
every deciding threshold: then the rule in the source and the rule in `c2lib.flag_of` differ and
one of them is wrong. `predict.py compare` now prints the differing blocks.

For the remaining cases and for every later comparison the flag clause is therefore read as: the
MeshBlock sets are equal, and every flag is equal except on blocks whose predicted ratio is within 1e-4
of a deciding threshold (counted and listed). The comparison tool still prints FAIL for any differing
flag; I do not change that.

**Deck change for the cases still to run (a6, the restart test, the card test):** none; the drift by
dissipation is part of what the prediction must absorb, and 1e-6 per step is far inside the band. The
clause "1e-12 on the root mesh" is dropped as wrong.

## 2026-12-04 18:50 CST, entry 5: the two differing flags; predictions for the dynamic test (P-b), the restart (P-c) and unit case a6

**The two flags of a1** (statement of entry 4, checked 18:41 with the extended `predict.py compare` on
the registered output): the blocks are (level 3; 3, 22, 21) and (level 3; 7, 26, 21), mirror images
about the dip. Predicted ratio 0.659996540, which is 3.5e-6 below the derefinement threshold
1.1 x 0.6 = 0.66; the run has 0.660005527, 5.5e-6 above it. The statement held: both lie within 1e-4
of the deciding threshold and on the other side of it. Neither flag changes the mesh (their siblings
are not all flagged). Case a2 (ladder cut at 2): held at all 12 checks, no differing flag, 566 blocks.

Also seen while reading another run: C1's start of the F6 deck with the renamed blocks
(`orch-20261205-004458-9d282e7`) reports 1856 MeshBlocks, the number of entry 3, not 687. My own
mesh-only run is under way.

**P-b, the dynamic test** (`decks/dyn_dip.athinput`, `run_dyn.sh`; MPI executable, U on 2 ranks, A on
8). Vacuum Kasner universe with exponents (0, 0, 1), K = -3 on the initial slice, zero shift,
d_t alpha = -(1/3) alpha^2 K; box 72^3, root 48^3, blocks 8^3; initial lapse 1 - 0.25 exp(-r^2/(2 6^2))
about (30.9, 38.7, 33.6). Where gradients do not matter every point keeps alpha/a_local = c, with
a_local^2 = 1 + 2 c t, so alpha = c sqrt(1 + 2 c t) and the ratio at the dip falls from c towards
c^(3/2). Gauge signals travel 0.17, 0.44, 0.81 by t = 0.26, 0.6, 1.0 against the width 6. Ladder
0.9, 0.72, 0.70, hysteresis 0.05, check every cycle, `refinement_interval = 2`, `cfl_number = 0.04`
(root step 0.06), to t = 1. Hand numbers (root cell nearest the dip c = 0.750858, box mean of c
0.997721): ratio 0.75257 at t = 0, 0.72092 at 0.25, 0.70217 at 0.55, 0.70001 at 0.60, 0.68776 at 1.0;
it passes 0.72 at t = 0.261 and 0.70 at t = 0.600 on root cells.
- (U1) Uniform mesh against the closed form evaluated on the root cells (`dyn_analyse.py`):
  |difference| below 1e-4 for t <= 0.3 and below 1e-3 to t = 1, U above the closed form (the Laplacian
  of the lapse at a minimum drives K down there, which lets the lapse recover a little). Refuted by a
  difference above 3e-3 anywhere: then the closed form or my reading of the gauge is wrong.
- (A1) Level 1 exists from cycle 3 (flagged at the first check, refined when the blocks are 2 cycles
  old). Level 2 is first listed at t = 0.285 (flagged at the check of t = 0.27; finer cells sit nearer
  the minimum and lower the ratio by 5e-4, which moves the crossing from 0.261 to 0.255); window
  0.27 to 0.32. Level 3 is first listed between t = 0.58 and 0.63 (crossing 0.600 on root cells, 0.017
  earlier on level-2 cells, 0.007 later by the recovery). Refuted outside the windows.
- (A2) No flicker: the number of MeshBlocks never falls, no group of eight is merged back, no block
  location is created twice, over the whole run. Refuted by one such event.
- (A3) 300 to 700 MeshBlocks at t = 1; the level-1 region is the root blocks within about 8 to 9 of
  the dip (at most 12 of them), level 2 within about 2.9, level 3 within about 1.8.
- (S1) Constraint norms (proper-volume rms of H and of M from the history file): A within a factor 3
  of S (static levels over the boxes of A's final mesh, from t = 0) for t >= 0.7, in both. Refuted by
  a factor above 3 either way at any record after t = 0.7.
- (S2) A and S lie ABOVE U in rms H at t = 1: the dip is 4 root cells wide per sigma, the sixth-order
  stencils leave about 1e-5 relative there, and level boundaries (prolongation of lower order) cost
  more than that. A guess with a sign; refuted if A is below U at t = 1.

**P-c, restart.** (c1, `run_rst_unit.sh`, serial, the unit deck with a restart file every cycle):
restarts from the files of cycle 5 (between two regrids) and cycle 6 (written before the regrid of its
cycle) give, at every later check, the MeshBlock sets and flags of the uninterrupted run and ratios
within 1e-12; I expect the criterion's lines to be the same text but do not claim the last digit
(the interface of the cosmology generator says values agree to rounding after a restart inside a
stretch on a refined mesh). (c2, `run_dyn.sh R`) restart of A at t = 0.4 on the same ranks: the same
schedule of mesh changes at the same cycles to t = 1, flags equal, ratios within 1e-10. Refuted by a
mesh change at another cycle or a differing flag away from a threshold.

**P-a6, minimum levels with the ladder** (`decks/unit_origin.athinput`; the combination the proposed F6
variant uses). Box [-3, 3)^3, the same dip at the origin (a block corner on every level), static level 1
over the 64 root blocks with |x_i| < 2, `radius_0_rad = 1.5`, `radius_0_reflevel = 1`, ladder 0.9, 0.75,
0.6. By hand, before the predictor has run for this case: 664 blocks at cycles 1 and 2 (152 + 512);
at cycle 2 the eight root blocks at the corners of the cube (nearest corner 1.73 from the origin, so
not held by the radius, ratio above 0.99) are merged back, and 32 level-1 blocks (the 8 at the origin
and the 24 sharing a face with them; nearest cell 0.533 < 0.583) go to level 2: 832 blocks at cycles 3
and 4; at cycle 4 the 32 level-2 blocks nearest the origin (0.267 < 0.329) go to level 3: 1056 blocks
(160, 416, 224, 256 on levels 0 to 3) from cycle 5 to 12, no change after. The 56 held root blocks keep
their level-1 children although the ladder flags most of them for derefinement. Refuted by any other
count. The block-by-block clause is that of entry 4.

## 2026-12-04 18:56 CST, entry 6: outcomes of the small checks and of cases a3, a4; two more unit cases on the hysteresis

**P-f6mesh** (run `orch-20261205-004731-9b1bf37`). The deck as it stands does not give 64 blocks: it
**stops at once** ("Allowed <input_block> names in input file are: ...", `parameter_input.cpp:126`,
status 134). My statement in entry 0 that the reader accepts unknown blocks was wrong; the prediction
"64 MeshBlocks" of entry 2 failed, in the safe direction (the deck cannot run unrefined by accident).
With the blocks renamed: **1856 MeshBlocks, levels 0 to 4 with 0, 448, 448, 448, 512**. Entry 2's 687
failed; entry 3's 1856 with that split held to the block. A static region refines whole parent blocks.
For the collapse agent and C1 (C1's own start run shows the same 1856): the mesh of the F6 deck is 2.7
times the size its header states (7.6e6 cells), level 2 fills the cube of half width 23 and the root
level has no leaf left.

**P-pamr** (same run): held. The release executable with the ladder under `<particles_amr>`, no
`<particles>` block and `<z4c_amr> method = trivial` runs the unit deck to cycle 12 with status 0, and
at all 12 checks its line agrees with the new method's line of case a1: the same number of blocks
(216, 216, 328, 328, 566, 566, 846...), the same number flagged up, the same number flagged down once
the 189 to 216 root blocks are counted (the released function reports -1 for a root block, the new one
0), and the smallest ratio to the seven digits it prints (largest relative difference 9.9e-8). So the
draft's reason for C2 ("`<particles_amr>` needs the particle module") does not hold in `nrpic_cosmo`;
what the new method adds is the list in entry 0, finding 1, and the two implementations, written
independently, agree on this case.

**Case a3** (over-refined start, serial): the MeshBlock set is the predicted one at all 12 checks
(552, 552, 538, 538, 846 from cycle 5); 30 of the 48 start groups are merged back at cycle 2, as
predicted by the tool; flags all equal at cycles 1 to 4, and from cycle 5 the same two blocks as in a1
differ (the final mesh is a1's; ratio error up to 2.9e-4 here, since values pass through restriction
and prolongation). **My hand clause for a3 was not tested by it**: I wrote that groups in the band stay
"although a1 never creates them", but the final level counts of a3 and a1 are the same (189, 183, 234,
240): the groups the band keeps are also the ones the 2:1 rule needs once levels 2 and 3 exist. The
case shows derefinement of the groups outside the band, not the band itself.
**Case a4** (no dip): held; 216 blocks, no flag at any check, mean and ratio 1 to 2e-14.

**Two more cases for the band** (`run_unit2.sh`), by hand before the predictor runs for them:
- a7: the start of a3 with the ladder cut at level 1 (`z4c_amr/max_level=1`), hysteresis 0.1. No finer
  level, so nothing is needed for balance. At cycle 2 the 30 groups go and the 5 root blocks beyond
  the periodic face that the ladder flags are refined; 18 start groups stay, of which 11 hold a ratio
  below 0.9 and 7 only a ratio between 0.9 and 0.99. **23 refined root blocks, 377 blocks, from cycle 3
  to 12.**
- a8: the same with `z4c_amr/hysteresis=0.0`: the 7 go as well. **16 refined root blocks, 328 blocks**
  (the level-1 mesh of a1 at cycles 3 and 4), no change after cycle 2, no block created again.
Refuted by other counts (the count 7 rests on my reading of the tool's a3 output: 24 flagged up at
cycle 1 = 5 root blocks + 19 level-1 blocks).

## 2026-12-04 19:00 CST, entry 7: restart of an adaptive run without particles loses the counters; a second source file

Found while preparing the restart of the dynamic run (the restart test c1, launched 18:57 with the
executable of entry 1, is still running; **I have not seen its result**): run A wrote `dyn.0000N.rst`
and no `dyn.0000N.rst.amr`. The counters of the adaptive driver (cycles since a block last changed)
and the mark "the regrid of this cycle is still due" are written next to a restart file by
`nrpic::CosmoRefineWriteRestart`, but `outputs/restart.cpp:641-644` calls it only inside
`if (ppart != nullptr && ppart->is_nrpic)`: with the particle module. Without it (vacuum, scalar
field, and the radiation fluid of C1, which is the case C2 exists for) the restarted run prints "no
... .amr (restart file of an earlier executable): the refinement counters start at zero", so
(1) every flag is dropped until `refinement_interval` cycles have passed, and (2) a regrid due in the
cycle of the file is not made. On Delta a lane lasts an hour, so every long run is a chain of restarts.

**What this does to P-c, stated before reading the result of the run under way:** it fails. Restart
from the file of cycle 3: counters zero, the regrid of cycle 4 is dropped (counter 1 < 2) and made at
cycle 5; level 2 is listed from cycle 6 instead of 5 and level 3 from cycle 8 instead of 7. Restart
from the file of cycle 4: its pending regrid is lost, the next is made at cycle 6; level 2 from cycle 7
instead of 5, no level 3 by cycle 8. If instead the restarts reproduce the uninterrupted run, my
reading of `restart.cpp` is wrong.

**The second file, and why** (the brief: "If you need another file, say why in your journal first").
The counters belong to the mesh, not to `z4c_amr.*`; nothing in my two files can write them at the
right moment (the restart output, after the outputs of a cycle and before its regrid). The change is
in `athenak/src/outputs/restart.cpp`: the call `nrpic::CosmoRefineWriteRestart(pm, fname + ".amr")`
moves out of the particle condition, nothing else. The function already returns at once unless the
generator is `nrpic_cosmo` and the mesh is adaptive, and the reading side (`CosmoRefineInit`,
`Driver::Initialize` taking the pending regrid) does not depend on particles. Effect on existing
decks: none on any file written before; a run of `nrpic_cosmo` on an adaptive mesh without particles
now also writes `<file>.rst.amr` (20 + 20 bytes per MeshBlock), and its restart continues the
schedule instead of starting the counters at zero. With particles nothing changes (same two files in
the same order). Other generators: nothing (they never enrol). The byte regression P-B is repeated
with the changed executable (the run under way tests the executable before this change).
Prediction for the restart tests after the change: c1 as written in entry 5.

## 2026-12-04 19:06 CST, entry 8: the restart test failed as stated; the changed executable; prediction for its repeat

Run `orch-20261205-005744-d45f9ef` (c1 with the executable of entry 1, sha 9186249a): the restart from
the file of cycle 3 gives the uninterrupted run's lines at cycle 4 and other MeshBlocks from cycle 5 on;
the restart from the file of cycle 4 differs from cycle 5 on. Both as stated in entry 7 before the
result was read. No `.rst.amr` file exists next to any restart file of that run. P-c (entry 5) failed
on the released writing of the counters, not on the criterion.

`outputs/restart.cpp` changed as announced (commit 0814b01ca, 3 lines in, 1 out); serial executable
rebuilt 19:05 (sha cc4fdf3a...); the card executable is being rebuilt; the MPI executable is rebuilt
after run S, which uses the old one (sha 69fa557d; S has no adaptive mesh, so the change cannot touch it).

**Predictions for the repeat with the changed executable.**
- c1 again (`run_rst_unit.sh`): every restart file has its `.amr` file; both restarted runs print
  "refinement counters of N MeshBlocks read", the one from cycle 4 with "the regrid of this cycle
  follows"; at every later check the MeshBlocks and flags of the uninterrupted run. Lines the same text
  expected, not claimed.
- c2 (`run_rst_dyn.sh`, replacing the 8-rank restart of entry 5: the brief asks for one rank): the
  dynamic deck on one rank to t = 0.33 (12 cycles: level 1 at the end of cycle 2, one more block at
  cycle 3, level 2 at the end of cycle 8, as in run A), restart files at cycles 2, 6, 11; restarts from
  the file of cycle 2 (regrid pending) and of cycle 6. Same clause. Here the lapse evolves, so a
  restart that changed a field in the last digits would show in the 17-digit ratios.
- Refuted by a MeshBlock set or a flag that differs at any check after the restart.

## 2026-12-04 19:10 CST, entry 9: outcomes of the unit cases on ranks and of a5 to a8, of the dynamic runs U and A; prediction for the card

**Clause (iv), 1 and 4 ranks** (run `orch-20261205-004450-56940e7`, MPI executable sha 69fa557d; two
earlier starts, `004133-557ff8f` and `004306-cb4a62d`, ran nothing: a refusing `srun` wrapper inside
the registration, then `MPICH_GPU_SUPPORT_ENABLED=1` from the login environment): **held**. The
criterion's lines, every block and every summary with 17 digits, are the same text on 1 rank, on 4
ranks and from the serial executable: 7308 lines for a1, 8960 for a3. The history files of 1 rank,
4 ranks and serial are also the same bytes (checked with `cmp` on `unit.z4c.user.hst`; the driver
looked for another file name and printed "differ", which was wrong, as was my remark in entry 2 that
they might differ).

**Case a5** (mesh allows two refined levels): held at all 12 checks; the criterion flags +30 at every
check from cycle 5 and the driver drops it; 566 blocks.
**Case a6** (minimum level about the origin; run `orch-20261205-005644-3fd4bd0`): the MeshBlock sets
are the predicted ones at all 12 checks: 664, 664, 832, 832, then 1056 with 160, 416, 224, 256 on
levels 0 to 3; my hand numbers of entry 5 and the tool agree. The comparison prints 24 differing
flags at every check: these are the level-1 blocks that the ladder flags -1 (ratio 0.9975) and the
radius holds; the run's line shows the ladder's flag (it is printed before the radii act) and the
tool compared the flag after the radii. Not a difference of the code; the tool now keeps both
(`predict.py`) and the comparison is repeated below.
**Case a7** (ladder cut at level 1, over-refined start, hysteresis 0.1): held, 377 blocks from cycle 3,
23 refined root blocks, hand and tool and run. **Case a8** (hysteresis 0): the tool predicted 342 blocks
(18 refined root blocks) and the run has 342, every flag equal; **my hand number 328 failed**. I took
the groups kept without hysteresis to be the 16 root blocks the ladder flags; but a level-1 block looks
at cells nearer the dip than its parent's cells, so two root blocks whose own ratio is just above 0.9
hold a child below 0.9 and stay. The band is what the difference shows: 23 groups with it, 18 without.

**P-b, U and A** (run `orch-20261205-005114-e799220`, U 2 ranks 2 min 13 s, A 8 ranks 8 min 11 s; its
own analysis step did not run because I edited the driver script while it was running; the numbers
are from `orch-20261205-010303-9a87c9a`, the same script on its output):
- (U1) partly failed. U lies above the closed form at every time (sign as predicted), by 3.0e-5 at
  t = 0.12, 1.0e-4 at 0.22, 2.2e-4 at 0.32, 5.7e-4 at 0.50, 8.1e-4 at 0.58, 1.2e-3 at 0.70, 2.8e-3 at
  1.0. My bounds were 1e-4 to t = 0.3 and 1e-3 to t = 1: the recovery of the dip is about three times
  what I estimated. It stays under the 3e-3 at which I would have called the closed form wrong, and
  grows as t^2, as a gradient term should.
- (A1) held: level 1 from cycle 3; level 2 flagged at the check of t = 0.2710 (ratio 0.71875; 0.72080
  one check earlier) and first listed at t = 0.2853 (predicted 0.285, window 0.27 to 0.32); level 3
  first listed at t = 0.6062 (window 0.58 to 0.63). The step is not the constant 0.04 dx I assumed:
  it is limited cell by cell by the coordinate speed of light (alpha here), so the times of the
  checks are not multiples of 0.03; the agreement of 0.2853 with 0.285 is partly luck.
- (A2) held: 12 changes of the mesh, all refinements; no group merged back, no block location
  created twice, the number of blocks never falls (216, 286, 293, 300, 314, 363, 440, 517, 559, 566,
  573, 580, 587).
- (A3) 587 blocks at t = 1 (300 to 700: held). "At most 12 refined root blocks" **failed as a
  statement about the mesh**: the ladder flags 12 (by cycle 14), but 27 root blocks are refined at
  the end, the others by the 2:1 rule around levels 2 and 3, which I left out. Level 3 is 8 parent
  blocks (64 blocks), added one at a time between t = 0.61 and 0.89 as the dip deepens.
- A's smallest ratio lies 6e-4 (level 1) to 1.0e-3 (level 3) below U's: finer cells sit nearer the
  minimum (5e-4 and 8e-4 expected from that alone).
- The static equivalent S (run `orch-20261205-010153-ce5ad1d`, under way): its mesh, from the boxes
  of A's last check, is exactly A's final mesh (587 blocks: 189, 198, 136, 64).

**P-d, the card** (`run_card.sh`, queue task `12-c2-card`, one A100, executable `build_gpu_c2` sha
d83b99c2, the source of commit 0814b01ca). (d1) unit case a1 on the card: at all 12 checks the
MeshBlocks and flags of the serial processor run (`orch-20261205-003201-f4c41bf`), ratios within 1e-13.
(d2) the dynamic run A on the card to t = 1: at every check the MeshBlocks and flags of the processor
run A, ratios within 1e-10; the times of the checks agree to 1e-12. The floors are stated, not measured
(decision 0083 allows a stated floor): a card differs from a processor by contraction of products and
sums in the right-hand side, 1e-16 per stage, which 48 stages (d1) leave below 1e-13 and 400 stages
of a smooth, non-chaotic evolution (d2) below 1e-10; the mean itself is added in the same order with
exact weights on both. Flags are integers: a flag can differ only if a ratio lies within the floor of
a threshold at a check, and the smallest margins are 3.5e-6 (d1) and about 1e-4 (d2, the ratio moves
1e-3 per check near a crossing). Refuted by a differing MeshBlock set or flag at any check, or a ratio
beyond the floor. If the card lane does not come before I report, the task stays in the queue and the
report says so.
