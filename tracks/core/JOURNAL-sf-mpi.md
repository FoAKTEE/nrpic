# Journal of source item sf-mpi: the scalar field and its stochastic module on several MPI ranks

Owner: core, branch `core/sf-mpi` (worktree `wt/core-s1`), batch 74, 2026-12-03. Source item S1
of `coord/PLAN-cluster-stochastic-inflation.md` section 5 (decision 0085 item 3(a)). Base: release
`core-v0.13` (`origin/core/nrpic` d11bfcf6 merged with `main` 791ba29c). Interface text:
`tracks/core/interfaces/sf_mpi.md`.

Labels: [VERIFIED] read in the source of this tree at the base commit, or measured in a
registered run (run id given); [JUDGEMENT] a design choice; [TO VERIFY] not checked.

## Entry 1 (2026-12-03 14:20 PST): what assumes one rank, and the design, before any code

### 1.1 What exists [VERIFIED by reading at 718288f7]

- The whole `<scalar_field>` block stops on several ranks, with or without noise
  (`scalar_field.cpp` 68-71). Beside it three options carry their own stop:
  `noise_tensor` (`scalar_field_noise_tensor.cpp` 125), `noise_draws`
  (`scalar_field_draws.cpp` 137), `noise_kick_consistent` (`scalar_field_kick2.cpp` 122).
- What several MeshBlocks on ONE rank already do, and what is tested there (item 6 of the
  task): the synthesis (`NoiseSynthesize`, `NoiseTensorSynthesize`, `MultiSynthesize`, the
  two-draw forms in `scalar_field_draws.cpp`) loops over the MeshBlocks of the pack and
  evaluates three one-dimensional sums with tables of cos and sin built from the GLOBAL
  cell index of the block (`NoiseSetup` 416-444, `rng::CellOffsets` reads
  `lloc_eachmb[gids + m]`). Every cell sums the same terms in the same order whatever the
  division of the mesh. The amplitudes are counter-based: a pure function of (seed,
  degree of freedom, wave vector, epoch) (`NoiseDrawAlpha` 524-549; `utils/rng_mesh.hpp`).
  The ghost exchange of the field is the Z4c flavour of `MeshBoundaryValuesCC`, which
  carries MPI code upstream. Nothing of this knows how many ranks there are.
- What does assume one rank:
  (a) global sums over the cells of the pack: `MeshMeans` (box means of phi, Pi, K, chi,
  alpha: read by `NoiseBackground` in EVERY stage for alpha_b, and at noise level 1 for the
  whole background), `MultiMeans`, the sums and maxima of `WriteHistory`,
  `WriteConstraintHistory`, `ConstraintSignedMeans`, `NoiseTensorHistory` (which also
  divides by the cell number of the pack);
  (b) files: `.sf.hst`, `.sf.con.hst`, `.sf.tens.hst`, `.modes`, `.tmodes`, the dumps
  (`NRSFDMP1`, `NRSFDMP2`) and `<rst>.sf`: every rank would open the same name and write
  its own part;
  (c) global transforms: `noise_kick_consistent` (mixed-radix transform of the whole
  mesh held as one array, `k2_w`), `noise_mode_eq = mesh` and `noise_level = 2` (projection
  of mesh fields on every mode: sums over all cells per mode; `prj_re`).

### 1.2 Design, piece by piece (the six points of the task)

Rules [JUDGEMENT]: R1 with one rank and the new option absent, no new line computes
anything: the bytes of core-v0.13. R2 new code in two new files
(`scalar_field/scalar_field_mpi.cpp`, `scalar_field/scalar_field_sums.hpp`), shared files
get hooks of one to three lines. R3 a run on N ranks is the same computation as on one:
same MeshBlocks, same keys, same per-cell arithmetic; the only thing that can differ is
the order of additions in a global sum, and that order is made a property of the mesh,
not of the rank count (below). R4 the host state (lockstep data y0, amplitudes, mode
tables, counters) is the same on every rank at all times, so any rank can write it and a
restart needs no merge. R5 files keep their formats and are one file per kind, written
by rank 0 with the MeshBlocks in their global order: a file of an N-rank run is compared
byte by byte with that of a one-rank run and a restart file is read on any rank count.

(1) Mode synthesis: RANK-LOCAL, no change. Mode tables, amplitudes and the lockstep mode
functions: every rank computes its own copy, with no communication. Why not rank 0 and a
broadcast: the amplitudes are counter-based (no state to hand over), the mode files are
small text read once, the lockstep update is host arithmetic on identical inputs, and a
broadcast would be a second code path that one rank never runs. What it assumes: every
rank runs the same executable on the same processor type (the lockstep uses exp, log,
tanh, cosh of the C library). That assumption is CHECKED, not trusted: at every history
record the lockstep vector is compared over the ranks (minimum and maximum of every entry
by `MPI_Allreduce`, bit for bit) and a difference stops the run with a message
(`MpiLockstepSame`). On a cluster with mixed nodes the remedy would be the broadcast.

(2) Box means and every other global sum. A sum over cells cannot keep the order of the
one-rank reduction of core-v0.13 on several ranks (on the serial backend that order is
one running sum over all cells of all MeshBlocks; its continuation across ranks would be a
chain rank by rank, serial in the rank count, and on cards the one-rank order is the
reduction tree of the device, which no division reproduces). So:
- New option `<scalar_field> box_sums = legacy | ordered`, read only if present.
  `legacy` (default on one rank): the reductions of core-v0.13, bytes unchanged.
  `ordered` (the only value on several ranks, and selectable on one): every sum is formed
  in a FIXED NESTED ORDER: cells of a row (x1), rows of a plane (x2), planes of a
  MeshBlock (x3), then the MeshBlocks in their global order. The first three levels are
  sequential loops inside kernels over rows, planes and blocks (no device reduction, so
  the same order on the serial backend, with threads and on a card); the per-block sums
  of every rank are gathered (`MPI_Allgatherv`, blocks of a rank are contiguous in the
  global order) and every rank adds them in the same order. Maxima are reduced with
  `MPI_MAX` (exact).
- Consequence, and the statement asked for, per quantity: with `ordered` EVERY box sum
  (alpha_b, the level-1 background phi_b, Pi_b, K, chi, the means of several fields, all
  history columns) is INDEPENDENT of the rank count, bit for bit, for a given division
  into MeshBlocks. It depends on that division (as the legacy order does) and differs from
  the legacy order at rounding: both are sums of the same N terms, each with an error
  bound (N - 1) u sum|x| (legacy) and about 3 N^(1/3) u sum|x| (nested), u = 1.1e-16; for
  the means of smooth positive fields the realised difference is a few u times sqrt(N) at
  most, 3e-14 relative at 64^3 [JUDGEMENT, measured below].
- Which runs can a rounding difference of the means reach at all: with geodesic slicing
  (lapse 1 in every cell, the decks `sr_stochastic`, `usr_stochastic`) alpha_b =
  sum(vol)/sum(vol) = 1 exactly in ANY order, so at noise level 0 no sum enters the
  evolution: fields and lockstep data of N ranks must equal those of the legacy one-rank
  run BIT FOR BIT, and only the mean columns of the histories differ at rounding. At noise
  level 1 (and with any evolving lapse) the means enter the kicks and the mode equation:
  N ranks = one rank `ordered` bit for bit; against one rank `legacy` the difference is
  rounding, judged by the two yardsticks of decision 0083 item 5 (two step realisations,
  a build without floating-point contraction), factor ten, with an absolute floor.
- Tests therefore: T-B one rank `ordered` against 2, 4, 8 ranks: every output file
  identical (dumps, modes, histories, restart); T-L one rank `legacy` against N ranks:
  level 0 with geodesic slicing fields identical, level 1 within ten times the yardstick.

(3) Global transforms. `noise_kick_consistent` (every member): STOPS on several ranks, as
before (a distributed form needs the lines of the transform across ranks: not in this
item). `noise_mode_eq = mesh` and `noise_level = 2`: STOP on several ranks with a message
(the projections are sums over all cells per mode and would run through the ordered sums;
the record `.rmodes` and `NoiseMeshExchange` are not ported). Refined meshes on several
ranks: STOP (never run). No other option uses a transform of the whole box.

(4) Tensor sector: the synthesis is rank-local (as 1); `NoiseTensorGamma` uses the ghost
exchange of Z4c; `NoiseTensorHistory` gets ordered sums and the cell number of the whole
mesh; its stop is removed. Two-draw ensemble: second amplitudes per rank from their keys,
syntheses rank-local, `DrawsTensorRealised` host arithmetic: stop removed. Several fields:
`MultiMeans` through the ordered sums; the mode matrices are host data like the mode
functions. Order of work: scalar sector levels 0 and 1, tensor and two draws, several
fields.

(5) Outputs. One file per kind as today, written by rank 0: text records by rank 0 alone
(the sums are global); binary dumps (`NRSFDMP1`, `NRSFDMP2`, lean) and `<rst>.sf` hold the
MeshBlocks of all ranks in global order: ranks other than 0 write their blocks into a
memory stream (`open_memstream`) through the unchanged writer code and hand the bytes to
rank 0, which appends them rank by rank. Header field nmb = MeshBlocks of the whole mesh.
`<rst>.sf` keeps the layout NRSFRST1 (extents of u0 with the first = all MeshBlocks, u0
with ghost cells block by block, dump counter, lockstep data), so a file written on N
ranks is read on M (every rank reads its own blocks at their offset) and by the serial
build, and the other way round.

(6) What several MeshBlocks on one rank already do is the base: the N-rank run uses the
same per-block code; the one-rank run with `box_sums = ordered` and the same MeshBlocks is
the reference of every byte comparison.

### 1.3 What stops on several ranks after this item (to be stated in the interface text)

`noise_kick_consistent` (all members), `noise_mode_eq = mesh`, `noise_level = 2`, refined
meshes. Runs: plain scalar field, `noise = power`, `noise = mukhanov_sasaki` at levels 0
and 1 (`noise_background_eq` both values), `id = stochastic`, `noise_tensor`,
`noise_draws`, `nfields = 2..4`, every dump layout, restart.

### 1.4 Predictions (written before the first build), what refutes them

- P0 (bytes of the release): the serial build of this branch writes the 75 regression
  items and the 180 scalar-field files of `.work/build_cpu_v13` byte for byte; the MPI
  build started on one rank writes the files of the serial build. Refuted by any
  differing file. Risk I see: the hooks sit inside functions with reductions; if the
  compiler contracts a product differently there, a history column changes in the last
  digit, and the hook has to move into a function of its own.
- P1 (slice): fields of the initial slice (cycle-0 dump: phi, Pi, chi, K, gt, At) on 2, 4,
  8 ranks identical to one rank, `legacy` and `ordered`, at 32 and 64 cells, slow-roll and
  inflection decks, noise level 0. Refuted by one differing byte in a field column.
- P2 (level 0, geodesic slicing, 50 steps): dumps and `.modes` on 2, 4, 8 ranks identical
  to one rank `ordered` AND to one rank `legacy`; `.sf.hst` and `.sf.con.hst` identical to
  `ordered`, and against `legacy` equal to 1e-12 relative in every column (sums of the
  same terms in another order; constraint norms are sums of squares of residuals, well
  conditioned). Refuted by a differing field byte, or a history column beyond 1e-12.
- P3 (level 1, 50 steps): N ranks identical to one rank `ordered` in every file. Against
  `legacy`: fields differ; max |d phi|/rms(phi - <phi>) below ten times the larger
  yardstick (expected 1e-12 to 1e-9 after 50 steps, no growth faster than the
  yardstick's). Refuted by a difference above ten yardsticks, or by ANY difference
  between rank counts with `ordered`.
- P4 (sign pair): a run and its twin with `noise_mode_scale = -1` on 4 ranks: the odd
  part of phi - <phi> equals that of the one-rank pair bit for bit (`ordered`).
- P5 (restart): written on 2 ranks at cycle 25, continued on 1, 2, 4, 8 ranks to cycle
  50: every output identical to the uninterrupted 2-rank run; a file written on 1 rank
  continued on 4 likewise.
- P6 (two draws): the box momentum <Pi d_a phi> of the two ensembles on 4 ranks equals
  that on 1 rank (`ordered`) bit for bit; pair: a net momentum, independent: smaller.
- P7 (wall time, 64 cells, 16^3 blocks, 50 steps): speed-up on 2, 4, 8 ranks 1.8, 3.2,
  5 (this machine is shared: load 13 at 14:19); limited by the ghost exchange of 64
  small blocks and, below that, by the three host-side passes of the ordered sums (one
  gather per stage). Refuted if 8 ranks are slower than 4.

## Entry 2 (2026-12-03 14:44 PST): the source, and P0

Source (commit 3f320f0e; `git diff origin/core/nrpic -- athenak/src`: 11 files, 827 lines added,
19 removed). New files: `scalar_field/scalar_field_mpi.cpp` (666 lines: `MpiInit`, the ordered
forms of every sum, the shared binary file, restart write and read, `MpiLockstepSame`),
`scalar_field/scalar_field_sums.hpp` (82 lines: `SfOrderedSums`). Lines of shared files touched
(line numbers of this branch; every hook has a comment "several ranks"):

| File | Lines | What |
|---|---|---|
| `CMakeLists.txt` | 238 | the new source file |
| `scalar_field.hpp` | 574-595 | one block of members and declarations at the end of the public part |
| `scalar_field.cpp` | 68; 175 | the stop on several ranks removed; `MpiInit(pin)` at the end of the constructor |
| `scalar_field_io.cpp` | 95-96; 170-172; 224-230; 295-305; 344; 354-355; 381-382 | `MeshMeans`; sums of `WriteHistory`; rank 0 writes; dump through `MpiFileOpen/Mark/Close` and nmb of the whole mesh in the header; `WriteRestart`, `ReadRestart` |
| `scalar_field_diag.cpp` | 276-278; 318-325; 371-372; 559-565; 575; 610 | sums of `WriteConstraintHistory`; rank 0 writes; `ConstraintSignedMeans`; extended dump as the dump |
| `scalar_field_noise_tensor.cpp` | 125; 682-685; 708; 756 | stop removed; sums and cell number of `NoiseTensorHistory`; rank 0 writes |
| `scalar_field_multi.cpp` | 375-376; 797 | `MultiMeans`; `MultiHistoryColumns` on a rank that does not write |
| `scalar_field_draws.cpp` | 137 | stop removed |
| `scalar_field_noise.cpp` | 936-937 | `NoiseWriteState`: rank 0 writes |

Form of the hooks inside functions with a reduction: `if (sums_ordered) { Ordered...(); } else`
directly in front of the unchanged `Kokkos::parallel_reduce` statement, so that the legacy
kernel is not re-indented and not moved.

Smoke test before any registered run (not registered; `scratch/core/tmp/sfmpi_smoke`): slow-roll
deck, level 1, 32 cells in 16^3 MeshBlocks, 4 steps: 2 and 4 ranks write the 8 output files of
one rank with `box_sums = ordered` byte for byte.

**P0, outcome: HELD.**
- 75 of 75 regression items of the serial build identical to release core-v0.13
  (`.work/build_cpu_v13`), twelve set-ups: run core-20261203-223317-3f320f0 (`regress_v04.py`,
  REGRESSION PASS). [VERIFIED]
- Scalar-field regression: 180 of 180 files identical to core-v0.13: run
  core-20261203-223927-ed7488c (`noise_tensor/t_regress.py`, total PASS). [VERIFIED]
- The risk named in entry 1 (a hook next to a reduction changing the contraction of the legacy
  kernel) did not materialise: no history column changed.
- The part "MPI build on one rank = serial build" is the first clause of the byte group (entry 4).

Builds of this session (worktree `.work/`): `build_cpu_sfmpi` (serial), `build_cpu_mpi_sfmpi`
(`CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON`, Open MPI 5.0.1 of the machine), `build_cpu_nofma_sfmpi`
(`CMAKE_EXTRA=-DCMAKE_CXX_FLAGS=-ffp-contract=off`: the second yardstick of decision 0083
item 5), `build_gpu_mpi_sfmpi` and `build_gpu_sfmpi` (cards, with and without MPI).

## Entry 3 (2026-12-03 14:44 PST): card check, prediction and judging rule BEFORE the queue entry

One queue entry at priority 2, one card: `tracks/core/analysis/sf_mpi/card.list`, six runs of 50
steps at 32 cells in eight MeshBlocks of 16^3 with `box_sums = ordered`: SR1 (slow-roll, level
1), US0 (inflection, level 0), UT0 (inflection, both sectors, two draws), each on one rank
(`*_r1`) and on two MPI ranks sharing the card (`*_r2`; wrapper `athena_gpu_ranks.sh`, MPI card
build). Two cards are not asked for: the partition gives this program one card per job
(`scripts/gpu_batch.sh`: `--gres=gpu:1`), so several CARDS stay untested by this item.
Processor twins and both yardsticks are runs of the group `twins` of `t_mpi.py` (registered
run named in entry 5), finished BEFORE the entry is added: twin P (MPI processor build, one
rank), Y1 (the same with the step changed by 1e-12: `cfl_number = 0.25000000000025`), Y2 (the
serial processor build without floating-point contraction).

Judged by `card_judge.py` (rule fixed here):
- K1: `*_r2` writes every output file of `*_r1` byte for byte (dumps, `.modes`, `.tmodes`,
  histories). Why I expect it: no reduction of the device enters a sum (loops inside kernels),
  maxima and the step are exact reductions, every kernel acts per cell, ghost cells are copies.
  Refuted by one differing file.
- K2: card (`*_r1`) against P. For every dump (cycles 0, 25, 50) and every field of (phi, Pi,
  chi, K, gxx, gxy, Axx, Axy) D = max |difference| / rms of the field about its mean; holds if
  D <= 10 max(Y1, Y2) with Y formed the same way, or D <= 1e-13 (absolute floor in units of
  the rms: the rounding of one cell value of a field whose perturbation is 1e-5 of its
  background and above). History columns: relative difference at most ten times that of the
  larger yardstick; a column whose values stay below 1e-13 in absolute size is judged in
  absolute difference (decision 0083 item 3(d)), floor 1e-13. Prediction: D/Y between 0.05 and
  5, as in the fifteen parts of the release (D/Y 0.05 to 4.9, `RELEASE-v0.13.md`); D at cycle
  0 is the arithmetic of the synthesis alone (Y1 is zero there, Y2 not). Refuted by a part with
  D above ten yardsticks and above the floor: then this branch stays out of a release until a
  source session has looked at it.
- K3: the six runs end with status 0 (in particular `MpiLockstepSame` finds one lockstep
  state on both ranks).

## Entry 4 (2026-12-03 17:14 PST): outcomes of P1 to P7

Runs (all registered, processor MPI build of commit 3f320f0e, 6 cores): byte group
core-20261203-231011-a506b19; restart, pair, draws, sectors, stops core-20261203-225806-d937d0b;
yardsticks and card twins core-20261204-003028-84f2121; history and field judgement
core-20261204-011026-c0ac11e; evolving lapse core-20261204-010707-12b191e; wall time
core-20261204-004225-b52fb4d; figures core-20261204-010956-f5b5763 (`sheet_0.png`, `sheet_1.png` and
`fig_hist_yard.png` of c0ac11e looked at).

- **P0 (rest): HELD.** The MPI build on one rank writes every file of the serial build (4 of 4
  cases at 32 cells).
- **P1 (slice): HELD at level 0** (difference exactly 0 in all four level-0 cases at 32 and 64
  cells); at level 1 the slice differs from the LEGACY run by one unit in the last place (4.4e-16),
  as entry 1 allowed (a sum of a homogeneous field enters). 2, 4, 8 ranks equal one rank with
  ordered sums in every case.
- **P2 (level 0, 50 steps): the first half HELD, the second FAILED.** 2, 4, 8 ranks write every file
  of one rank with `box_sums = ordered` (12 of 12 comparisons at level 0). Against the LEGACY run the
  fields are NOT identical: they differ by 1.2e-7 to 2.6e-7 of the rms of a field after 50 steps. I
  had argued that alpha_b = 1 exactly. Checked in a run in which it could have failed: the lapse in
  the dumps of run d937d0b is uniform (min = max) but alpha - 1 = -2.0e-14 at cycle 15 and -4.3e-14
  at cycle 30, 0 at cycle 0; and the power model, which does not read alpha_b, shows a difference of
  exactly 0 (same run). So the low-storage update of a constant leaves rounding in the lapse and its
  box mean then depends on the order of the sum. Histories: my bound 1e-12 FAILED for the constraint
  norms (up to 1.5e-3 relative) and held for the means (6.4e-13).
- **P3 (level 1): the first half HELD** (12 of 12 comparisons: every file identical between rank
  counts). **Against the legacy run, as written: FAILED at the slice**, held afterwards: fields D =
  2.3e-7 to 3.7e-7 of the rms after 50 steps; yardsticks at 32 cells Y1 = 1.2e-5 (slow-roll), 6.5e-6
  (inflection), Y2 = 4.8e-7, 3.1e-7; largest D/Y 0.80 and 1.04 at cycles 25 and 50; at cycle 0 D is
  one unit in the last place and both yardsticks are zero (3 of 24 parts per deck). Level 0 judged
  the same way holds everywhere (D/Y 0.59, 0.66). An evolving lapse (`lapse_harmonic = 0.05`, lapse
  1.568 at the end): files identical between 1 and 4 ranks, D/Y 0.71 against the legacy run. My first
  lapse case (`lapse_oplog = 2` on the slow-roll deck) was no test: it ends with the guard's status 3
  on one rank too; it showed that the guard's stop works on four ranks and that `guard.txt` differs
  between rank counts.
- **History columns against the legacy run (not predicted in this form): FAIL as written** in the
  volume-weighted means (D = 6.4e-13, D/Y up to 51) and in one record of the e-fold column; every
  constraint norm holds. A running sum of 32768 equal cell volumes against the nested order differs
  by 6.3e-13 relative (computed in this entry's script): the 6.4e-13 is the error of the LEGACY volume sum, common to every mean of a legacy run; <alpha>, where it cancels, differs by 6.1e-14.
- **P4 (sign pair): HELD.** Both members identical on 4 ranks and one rank; odd part of phi
  identical bit for bit (rms 5.10e-7; even part 7.4e-12).
- **P5 (restart): HELD.** Written on 2 ranks at cycle 25, continued on 1, 2, 4, 8 ranks of the MPI
  build and by the serial build; written on 1 rank, continued on 4: every file of the six
  continuations equals the uninterrupted 2-rank run; `<rst>.sf` of 2 ranks has the bytes of that of
  one rank (1771304 bytes).
- **P6 (two draws): HELD.** Every file identical on 4 ranks and one rank; signed box mean of M_x at
  cycle 50: -8.17e-13 (pair), -2.9e-16 (independent).
- **Sectors: HELD** for tensor, tensor with two draws, two fields, the evolved background (4 ranks)
  and the power model (2 ranks). Stops: 4 of 4 with their message.
- **P7 (wall time): HELD up to 6 ranks, the 8-rank point is not a measurement.** 64 cells in 64
  MeshBlocks, 20 steps, one run at a time: 402, 205, 101, 70 s on 1, 2, 4, 6 ranks (speed-up 1.96,
  3.99, 5.74; I had predicted 1.8, 3.2 and 5 at 8). 8 ranks ran on 6 cores (the session's limit): 108
  s, slower than 4 ranks; by the letter of my refutation clause that is a refutation, but it is an
  oversubscribed run. What limits the scaling was therefore not reached on this machine: the ghost
  exchange and the gather of the per-MeshBlock sums cost less than 5 per cent at 6 ranks.

Figures, what I saw: the maps of phi at 64 cells show a difference of exactly zero between 4 ranks
and one rank with ordered sums, and rounding noise without any feature at MeshBlock or rank faces
against the legacy run (1.6e-8 of the rms of phi at level 1, 4.3e-10 at level 0). The right panel
of `fig_bytes` of run f5b5763 is EMPTY: its axis ends at 1e-6 and the history differences lie above
it (the script is corrected, the figure not remade); the history columns are in `fig_hist_yard`.

## Entry 5 (2026-12-03 17:14 PST): amendment of the card rule K2, before the card ran (q0176 core core-sfmpi-card waiting)

Entry 3 assumed that the yardstick Y2 is not zero at the slice. Read from the twins prepared before
the entry (run core-20261204-003028-84f2121), cycle 0, largest value over the fields: SR1 Y1 0.0e+00 Y2 3.3e-12, US0 Y1 0.0e+00 Y2 5.6e-12, UT0 Y1 0.0e+00 Y2 8.0e-10. Y1 is zero and Y2 is small: one unit in the last place of phi is about 8e-10 of its rms (4.4e-16 against an rms of 5.8e-7, `.sf.hst` column 8 of the same run).
So a card whose slice differs from the processor twin in the last place of phi, chi or K would exceed
ten yardsticks in SR1 and US0 whatever the code does (in the level-1 comparison with the legacy run the
yardsticks of phi, chi and K at the slice are exactly zero, entry 4). Amendment, written while q0176 is still waiting: `card_judge.py` reports K2
as written AND with an absolute floor beside the rule, |difference| <= 4 x 2^-52 max|field| (the
floor under which the level-1 slice of the processors differs from the legacy run: 0.67 to 1.0 of
that unit). Prediction for the card at the slice: within the floor for phi, chi, K (a sum of about
1e3 modes of relative size 1e-7 added to a background of order one); for Pi, gxx, Axx the floor is
relative to their own magnitude and may be exceeded by a card whose sine and cosine tables differ
in the last place: if so, K2 fails in those parts and goes to a ruling. Both verdicts will be
reported.

## Entry 6 (2026-12-03 17:14 PST): what is delivered, what is not, handoff

Delivered: source (entry 2); `tracks/core/interfaces/sf_mpi.md`; example decks
`problems/scalar/sr_stochastic_mpi.athinput`, `usr_stochastic_tensor_draws_mpi.athinput`; tests
`tracks/core/analysis/sf_mpi/` (`t_mpi.py`, `fig_mpi.py`, `hist_yard.py`, `card_judge.py`, `card.list`,
`athena_gpu_ranks.sh`); executables `scratch/core/exe/core_sf-mpi/` (athena_cpu, athena_cpu_mpi,
athena_gpu, athena_gpu_mpi, READY, COMMIT, SHA256SUMS, examples); posts to E-stoch-inf and orch.

Pending: queue entry **q0176** (`core-sfmpi-card`, priority 2, one card, 0.2 card-hours): judge with
`python3 tracks/core/analysis/sf_mpi/card_judge.py scratch/core/<run id of q0176>
scratch/core/core-20261204-003028-84f2121 <out>` (K1, K2 as written and amended, K3; entries 3 and
5). The dispatcher registers the run from worktree `wt/core-s1`: that worktree must be clean and
should still be on `core/sf-mpi` when it does; the list and the executable are absolute paths under
`scratch/core/exe/core_sf-mpi/`, so the job itself does not depend on the branch.

Not done: several CARDS (one rank per card); more than 8 ranks, more than 64 cells or one node on
several ranks; `noise_kick_consistent`, `noise_mode_eq = mesh`, `noise_level = 2` and refined
meshes on several ranks (stopped); the options listed in section 8 of the interface text as run by
nobody; a ruling on the absolute floor (entries 4, 5); the guard's record on several ranks
(`guard.txt` holds the counts of rank 0); `tracks/core/STATUS.md` and `HANDOFF.md` are the lead's
on `core/nrpic` and are not touched from this branch.

## Entry 7 (2026-12-04 03:49 PST, release session of batch 75, written on core/nrpic after the merge): the card check q0176

Card run core-20261204-013510-aa2eb3b (job 6177, 30 s on one A100) judged with `card_judge.py` (run
core-20261204-114835-c4949e4) against the twins and yardsticks of core-20261204-003028-84f2121. **K1, K2, K3 held as
written** (prediction and judging rule in `tracks/core/JOURNAL.md`, batch 75, written before the judge ran):
- K1: two ranks sharing the card write the 8 (SR1, US0) and 12 (UT0) files of one rank byte for byte.
- K2: 72 of 72 field parts and every history column within ten times the larger yardstick. At the slice the card
  equals the processor twin bit for bit in SR1 and US0; UT0 gxx 4.0e-10 of the rms against Y2 = 8.1e-10. After 50
  steps D/Y 0.0013 to 1.11 (fields), at most 1.75 (US0 `.sf.con.hst` column 14). The amended floor of entry 5 was
  not needed by any part.
- K3: six runs status 0.
Entry 5's worry (Pi, gxx, Axx at the slice exceeding 4 ulp because the card's sine and cosine tables differ) did
not materialise: the slice is the processor's to the bit in two of three decks. Released in core-v0.14
(`tracks/core/RELEASE-v0.14.md`).
