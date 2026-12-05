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
