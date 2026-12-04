# Interface: the scalar field and its stochastic sources on several MPI ranks

Owner: core. RELEASED in `core-v0.14` (batch 75, 2026-12-04; `tracks/core/RELEASE-v0.14.md`, changelog section
core-v0.14): branch `core/sf-mpi` (source item S1 of `coord/PLAN-cluster-stochastic-inflation.md` section 5,
decision 0085 item 3(a), batch 74) merged into `core/nrpic` at 1dd5d86ce, athenak/src tree 69166a4d. For Track E
(boxes larger than one card: programmes P2 and P3 of the plan; on Delta, decision 0087 item 3, every box above
about 38 GB on one A100 of 40 GB). Journal with the design, the predictions and the outcomes:
`tracks/core/JOURNAL-sf-mpi.md` (entries 1 to 7). Executables: `scratch/core/exe/core_nrpic_v14/` (READY there;
its texts also under `tracks/core/analysis/release_v14/`).

Labels: [VERIFIED] read in the source of this branch or measured in a registered run (run id
given); [JUDGEMENT] a design choice; [TO VERIFY] not checked.

## 1. In one paragraph

Before this branch the whole `<scalar_field>` block stopped on several MPI ranks. Now the field,
its coupling to Z4c, the initial slice `<problem> id = stochastic` and the stochastic sources of
noise levels 0 and 1 (scalar sector, tensor sector, two draws, two to four fields, the power
model) run on any number of ranks, with one MeshBlock per rank at least. A run on N ranks is the
computation of one rank: the same MeshBlocks, the same random keys, the same arithmetic in every
cell. Its output files are single files in the formats of one rank. With `<scalar_field>
box_sums = ordered` on the one-rank run every output of 1, 2, 4 and 8 ranks is the same, byte for
byte [VERIFIED, section 6]. On one rank without that line the bytes are those of release
core-v0.13 [VERIFIED].

## 2. What is local to a rank and what is global

| Piece | Where it lives | On several ranks |
|---|---|---|
| Mode synthesis (slice and kicks; scalar, tensor, several fields, two draws) | per MeshBlock: three one-dimensional sums over the global mode set with tables built from the global cell index | unchanged, rank-local, no communication |
| Mode list, amplitudes, polarisation factors | host and device tables, built from the deck and counter-based keys `(seed, dof, wave vector, epoch)` | every rank builds its own identical copy; nothing is sent |
| Mode files (`noise_mode_file`, `noise_tensor_mode_file`), potential tables | text files | read by every rank |
| Lockstep data (background, mode functions, tensor block, mode matrices) | host vector `y0`, integrated stage by stage | every rank integrates its own copy from identical inputs; `MpiLockstepSame` compares the copies bit for bit at every history record and stops the run if they differ (ranks on different processors or libraries) |
| Box means of the mesh (`MeshMeans`: alpha_b in every stage; phi_b, Pi_b, K, chi at level 1; `MultiMeans`) | sums over all cells | sums in a fixed nested order (section 3), gathered over the ranks |
| History sums and maxima (`.sf.hst`, `.sf.con.hst`, `.sf.tens.hst`) | sums over all cells | fixed nested order; maxima by `MPI_MAX` |
| Ghost cells of the field | Z4c flavour of the cell-centred exchange | upstream MPI code, unchanged |
| Time step | minimum over the mesh | upstream, exact |

## 3. `<scalar_field> box_sums = legacy | ordered`

Read only if the deck has it (on a fresh start the line must be in the deck; the command line
refuses an unknown name there).

- `legacy`: the reductions of release core-v0.13, one reduction of the execution space over all
  cells of the rank. Default on ONE rank: bytes of core-v0.13. Refused on several ranks.
- `ordered`: every sum over the mesh is formed in a fixed nested order: the cells of a row (x1),
  the rows of a plane (x2), the planes of a MeshBlock (x3), then the MeshBlocks in their global
  order. The first three are sequential loops inside kernels (no reduction of the execution
  space), the per-MeshBlock sums of all ranks are gathered (`MPI_Allgatherv`) and added by every
  rank in the same order. Always used on several ranks; selectable on one rank, where it is the
  reference of a byte comparison between rank counts.

What this gives and what it does not [VERIFIED where a run is named in section 6]:

- With `ordered` no sum depends on the number of ranks. All outputs of 1, 2, 4, 8 ranks are
  identical for the same division into MeshBlocks.
- A sum does depend on the division into MeshBlocks (as the legacy reduction does), so two
  runs with different MeshBlock sizes agree to rounding only wherever a box mean enters.
- `ordered` against `legacy` on one rank: the same N terms in another order. Where does the
  difference reach the evolution?
  - The initial slice at noise level 0: no sum enters; its fields on N ranks are those of the
    legacy one-rank run bit for bit.
  - Every later time, at every noise level: alpha_b, the box mean of the lapse, multiplies the
    lockstep equations and the kicks. With geodesic slicing the lapse is uniform but NOT exactly
    1 after the first steps (the low-storage Runge-Kutta update of a constant returns it with a
    few rounding errors: alpha - 1 = -2.0e-14 at cycle 15 in every cell, run
    core-20261203-225806-d937d0b), so its mean depends on the order of the sum in the last
    digit, and the fields of N ranks then differ from the LEGACY one-rank run by a few rounding
    errors that grow slowly: after 50 steps at most 2.6e-07 of the rms of a field at level 0
    and 3.7e-07 at level 1 (the means of phi, Pi, K, chi enter there too). Judged against the
    two yardsticks of decision 0083 item 5 (a second step realisation, at level 1 1.2e-05; a
    build without floating-point contraction, 4.8e-07): the difference is at most 0.66
    (level 0) and 1.04 (level 1) times the larger yardstick at cycles 25 and 50, against the factor ten. At the slice of level 1 the difference is one unit in the last place of phi, chi and K (4.4e-16, 2.2e-16, 4.4e-16) where both yardsticks are zero: the rule as written fails there (section 6.1). My
    prediction that level 0 with geodesic slicing would be identical to the legacy run was
    wrong for this reason (journal entry 4).
  - N ranks do not differ from the one-rank run with `ordered`: every file identical.
  - History columns of N ranks against the legacy run: the volume-weighted means differ by 6.4e-13 relative, the constraint norms by up to 1.5e-3 relative (less than the yardsticks move them); section 6.1.
- Not built with `ordered` (stop with a message, on one rank too): `noise_kick_consistent`,
  `noise_mode_eq = mesh`, `noise_level = 2`.

The same order on a card: the three inner levels are loops inside kernels, so a card forms the
sums in the order of the processors. Two ranks sharing one card write the bytes of one rank on
the card: clause K1 of the card check held (section 7).

## 4. What stops on several ranks (message at start-up)

| Option | Why | What a port needs |
|---|---|---|
| `noise_kick_consistent = true, k, pi, time, flow` | the correction is a mixed-radix transform of the whole mesh held as one array on one rank (`scalar_field_kick2.cpp`) | the lines of the transform across ranks (a distributed transform) |
| `noise_mode_eq = mesh`, `noise_level = 2` | the projections of the mesh fields on every mode are sums over all cells of one rank; `.rmodes`, `NoiseMeshExchange` | the projections through the ordered sums (one sum per mode); not in this item |
| refined meshes (static refinement) with `<scalar_field>` | never run on several ranks | a test; the tensor sector and two draws need a uniform mesh on one rank already |
| `box_sums = legacy` | the reduction of one rank | (none) |

Everything else of `<scalar_field>` runs: `couple`, every potential kind and `potential =
table`, `noise = power` (frozen and markov), `noise = mukhanov_sasaki` with `noise_level = 0, 1`,
`noise_background_eq = constraint | evolved`, `noise_kick_pi/k/a`, `noise_projector`,
`noise_tensor` (shells and lattice), `noise_draws = pair | independent | equal`, `nfields = 2..4`
with `v_int`, every dump layout (`NRSFDMP1`, `NRSFDMP2`, `dump_vars`), `con_dcycle`,
`con_signed`, restart. Tested ones: section 6; the others of this list are run by nobody on
several ranks (section 8).

## 5. Files

One file per kind, as on one rank, written by rank 0; no file per rank.

- Text records (`.sf.hst`, `.sf.con.hst`, `.sf.tens.hst`, `.modes`, `.tmodes`): rank 0. Their
  numbers are global sums or host data that are the same on every rank.
- Dumps (`<basename>.sf.NNNNN.dump`, layouts `NRSFDMP1`, `NRSFDMP2`, lean): unchanged layout;
  the header field nmb is the number of MeshBlocks of the whole mesh and the MeshBlocks follow
  in their global order. Ranks other than 0 write their MeshBlocks through the unchanged writer
  into memory and hand the bytes to rank 0. Memory: a rank holds its part of one dump twice for
  the time of the write (plus the host copies the writer made before); rank 0 passes the bytes
  through in pieces of 256 MiB.
- Restart `<rst>.sf`: layout `NRSFRST1` unchanged; the first extent is the number of MeshBlocks
  of the whole mesh, the blocks (with ghost cells) follow in global order, then the dump counter
  and the lockstep data. A file written on N ranks is read on M, by the MPI build and by the
  serial build, and a file of release core-v0.13 is read on several ranks (every rank reads its
  own blocks at their offset). The mesh file `<rst>` is AthenaK's.
- A reader of the dumps needs no change (`tracks/core/analysis/sf_mpi/t_mpi.py: read_dump`
  assembles the mesh from the block headers).

## 6. Tests (processor MPI build; every number from a registered run)

Decks of `problems/scalar/`, MeshBlocks of 16^3 (eight at 32 cells, 64 at 64 cells), 50 steps,
dumps at cycles 0, 25, 50, histories every cycle; "one rank" is the MPI build with `box_sums =
ordered` unless "legacy" is said. Script `tracks/core/analysis/sf_mpi/t_mpi.py`, figures
`fig_mpi.py` (in the run directories, looked at).

| Test | Outcome | Run |
|---|---|---|
| serial build against release core-v0.13: 75 regression items; scalar-field regression | 75 of 75 and 180 of 180 files identical | core-20261203-223317-3f320f0, core-20261203-223927-ed7488c |
| MPI build on one rank against the serial build, legacy sums (32 cells, both decks, levels 0 and 1) | 4 of 4 cases: every file identical | core-20261203-231011-a506b19 |
| 2, 4, 8 ranks against one rank (`ordered`): slow-roll and inflection decks, 32 and 64 cells, levels 0 and 1; slice, 50 steps, dumps, `.modes`, both histories | 24 of 24 comparisons: every file identical | core-20261203-231011-a506b19 |
| initial slice, 4 ranks against the LEGACY one-rank run (fields phi, Pi, chi, K, gxx, Axx) | largest absolute difference 4.4e-16 over the 8 cases | core-20261203-231011-a506b19 |
| after 50 steps, 4 ranks against the LEGACY one-rank run, level 0 | largest difference 2.6e-07 of the rms of a field (sr32L0 2.6e-07, sr64L0 2.5e-07, usr32L0 2.0e-07, usr64L0 1.2e-07) | core-20261203-231011-a506b19 |
| after 50 steps, 4 ranks against the LEGACY one-rank run, level 1 | largest difference 3.7e-07 of the rms of a field (sr32L1 3.7e-07, sr64L1 3.0e-07, usr32L1 2.6e-07, usr64L1 2.3e-07) | core-20261203-231011-a506b19 |
| history columns, 4 ranks against the LEGACY one-rank run, per column against the two yardsticks (32 cells, both decks, levels 0 and 1) | FAILS as written in the volume-weighted mean columns (D = 6.4e-13 relative, yardsticks 1e-15 to 3e-14 in the slow-roll deck, D/Y up to 51) and in the e-fold column of `.sf.con.hst` at the record of cycle 0 (a value at rounding); the constraint norms hold (largest D 1.5e-3 relative in max|H|, yardsticks 4.3e-3 and 5.3e-3); section 6.1 | core-20261204-011026-c0ac11e |
| restart at cycle 25 of the level-1 slow-roll run: written on 2 ranks, continued on 1, 2, 4, 8 ranks and by the serial build; written on 1 rank, continued on 4 | 6 of 6 continuations: every file equals the uninterrupted 2-rank run; `<rst>.sf` of 2 ranks has the bytes of that of 1 rank | core-20261203-225806-d937d0b |
| sign pair (`noise_mode_scale = +1, -1`, inflection deck) on 4 ranks against one rank | both members every file identical; odd part of phi identical bit for bit (rms 5.10e-07, even part 7.4e-12) | core-20261203-225806-d937d0b |
| two ensembles (`noise_draws = pair, independent`) on 4 ranks against one rank; signed box mean of the momentum constraint at cycle 50 | every file identical; <M_x> = -8.17e-13 (pair) and -2.9e-16 (independent), the same bits on 1 and 4 ranks | core-20261203-225806-d937d0b |
| sectors, 30 steps at 32 cells: tensor, tensor with two draws, two fields (`mf_double_quadratic`), `noise_background_eq = evolved` on 4 ranks, `noise = power` on 2 ranks, against one rank | 5 of 5: every file identical (not counted: lapse, a deck that stops with the guard's status 3 on one rank too; its `guard.txt` differs between rank counts) | core-20261203-225806-d937d0b |
| options not ported: `noise_kick_consistent` and `noise_level = 2` on 2 ranks, `box_sums = legacy` on 2 ranks, `noise_kick_consistent` with `ordered` on one rank | 4 of 4 stop at start-up with the message | core-20261203-225806-d937d0b |
| sr32L0: 4 ranks against the LEGACY one-rank run, judged against the two yardsticks (decision 0083 item 5), dumps at cycles 0, 25, 50, eight fields | holds; after 50 steps D = 2.6e-07 of the rms, Y1 (step 1 + 1e-12) = 1.2e-05, Y2 (no contraction) = 5.0e-07; largest D/Y over all dumps and fields 0.59 | core-20261204-003028-84f2121 |
| sr32L1: 4 ranks against the LEGACY one-rank run, judged against the two yardsticks (decision 0083 item 5), dumps at cycles 0, 25, 50, eight fields | FAILS as written at the slice (section 6.1), holds at cycles 25 and 50; after 50 steps D = 3.7e-07 of the rms, Y1 (step 1 + 1e-12) = 1.2e-05, Y2 (no contraction) = 4.8e-07; largest D/Y over all dumps and fields inf | core-20261204-003028-84f2121 |
| usr32L0: 4 ranks against the LEGACY one-rank run, judged against the two yardsticks (decision 0083 item 5), dumps at cycles 0, 25, 50, eight fields | holds; after 50 steps D = 2.0e-07 of the rms, Y1 (step 1 + 1e-12) = 6.5e-06, Y2 (no contraction) = 3.0e-07; largest D/Y over all dumps and fields 0.66 | core-20261204-003028-84f2121 |
| usr32L1: 4 ranks against the LEGACY one-rank run, judged against the two yardsticks (decision 0083 item 5), dumps at cycles 0, 25, 50, eight fields | FAILS as written at the slice (section 6.1), holds at cycles 25 and 50; after 50 steps D = 2.6e-07 of the rms, Y1 (step 1 + 1e-12) = 6.5e-06, Y2 (no contraction) = 3.1e-07; largest D/Y over all dumps and fields inf | core-20261204-003028-84f2121 |
| processor twins of the card check (SR1, US0, UT0): 2 ranks against one rank | 3 of 3: every file identical; yardsticks Y1, Y2 of the card check stored | core-20261204-003028-84f2121 |
| an evolving lapse (`sr_stochastic_gauge`, `lapse_harmonic = 0.05`, level 0), 50 steps: 4 ranks against one rank, and against the LEGACY run with the yardsticks | every file identical and within the yardsticks; lapse between 1.568339 and 1.568340 at the end; D = 5.3e-07 of the rms, largest D/Y 0.71 | core-20261204-010707-12b191e |
| wall time, 64 cells in 64 MeshBlocks, 20 steps, one run at a time | 402, 205, 101, 70 s on 1, 2, 4, 6 ranks; speed-up 1.96, 3.99, 5.74 | core-20261204-004225-b52fb4d |

Release tests of the merged tree (batch 75, `tracks/core/RELEASE-v0.14.md`): the merged serial build writes the bytes
of core-v0.13 (75 of 75, run core-20261204-115541-61a0cc9; 180 of 180, core-20261204-120457-48946e9); the byte,
restart, pair, draws, sectors and stops groups at 32 cells with the merged builds repeat every identity above
(core-20261204-121624-19135a5), and the merged MPI build writes the bytes of the branch's MPI build (160 files).

### 6.1 What failed as written, and why [VERIFIED by the runs named]

- Prediction "at noise level 0 with geodesic slicing N ranks equal the LEGACY one-rank run bit for bit":
  FAILED (four cases of run core-20261203-231011-a506b19; first seen in run
  core-20261203-225806-d937d0b). The lapse of geodesic slicing is uniform but not 1 after the first
  steps: alpha - 1 = -2.0e-14 at cycle 15 and -4.3e-14 at cycle 30 in every cell (dumps of that run),
  so alpha_b depends on the order of its sum in the last digit. The slice itself is identical.
- Fields at level 1 against the legacy run, rule "D <= 10 max(Y1, Y2) or D <= 1e-13 of the rms": FAILS
  at the slice in 3 of 24 parts per deck (phi, chi, K: one unit in the last place, 0.67 to 1.0 times
  2^-52 max|field|; both yardsticks are exactly zero at cycle 0, since neither a changed step nor a
  build without contraction changes the order of a sum). At cycles 25 and 50 it holds (largest D/Y
  0.80 and 1.04). With an absolute floor of 4 x 2^-52 max|field| beside the rule every part holds
  (run core-20261204-011026-c0ac11e). The floor is a proposal of this session, not a ruling.
- History columns against the legacy run, the same rule per column: FAILS in the volume-weighted
  means (<phi>, <Pi>, <K>, <E>, <[H]> and their copies in `.sf.con.hst`): D = 6.4e-13 relative in
  each of them, the yardsticks 1e-15 to 3e-14 in the slow-roll deck. The common value is the error of
  the LEGACY sum of the cell volumes: a running sum of 32768 equal volumes against the nested order
  differs by 6.3e-13 relative (computed in double precision for the 32-cell box; it reproduces the 6.4e-13). <alpha>, where the
  same error is in numerator and denominator, differs by 6.1e-14. So the box means of a legacy
  one-rank run (release core-v0.13 and before) carry a common relative offset of this size, 6.4e-13 at
  32 cells in MeshBlocks of 16^3; the ordered sums do not. The e-fold column fails at the record of
  cycle 0 (0 against 5e-17). Every constraint norm holds.
- None of this touches the statement that matters for several ranks: N ranks and one rank with
  `box_sums = ordered` write the same bytes.

## 7. Card check q0176: held as written

`tracks/core/analysis/sf_mpi/card.list`, queue entry q0176 (label `core-sfmpi-card`, priority
2, 0.2 card-hours asked): three decks (SR1 slow-roll level 1, US0 inflection level 0, UT0
inflection with both sectors and two draws) at 32 cells, each on one rank and on two MPI ranks
SHARING the one card of the job (wrapper `athena_gpu_ranks.sh`, MPI card build). Clauses and
the judging rule were written before the entry (journal entry 3): K1 two ranks = one rank on the
card, every file byte for byte; K2 card against the processor twin within ten times the larger
of the two yardsticks (step changed by 1e-12; processor build without contraction), absolute
floor 1e-13 of the rms; K3 status 0. Amended before the card ran (journal entry 5): at the slice of the twins Y1 is zero and Y2 is 3.3e-12 to 8.0e-10 of the rms, below one unit in the last place of phi (about 8e-10 of its rms), so `card_judge.py` reports K2 as written and with an absolute floor of 4 x 2^-52 max|field| beside it. Twins and yardsticks: run core-20261204-003028-84f2121. Judge:
`card_judge.py <card run dir> scratch/core/core-20261204-003028-84f2121 <out>`.

Outcome (batch 75; card run core-20261204-013510-aa2eb3b, job 6177, 30 s of card; judged by run
core-20261204-114835-c4949e4, figure `fig_card.png` looked at) [VERIFIED]: every clause holds AS
WRITTEN; no standing rule was needed. K1: two ranks on the card write the 8 (SR1, US0) and 12 (UT0)
files of one rank byte for byte. K2: 72 of 72 field parts and every history column within ten
times the larger yardstick; at the slice the card equals the processor twin bit for bit in SR1 and
US0 (UT0: gxx 4.0e-10 of the rms against Y2 = 8.1e-10); after 50 steps D/Y from 0.0013 to 1.11
(fields) and at most 1.75 (history columns, US0 `.sf.con.hst` column 14). K3: six runs status 0.

Several CARDS (one rank per card) are tested by nobody: the partition gives this program one
card per job. The MPI card build exists and links (section 9); the exchange of device buffers
between two cards was exercised by the particle package on Z4c (job 4733, `mpi.md` section 8),
not with the scalar field.

## 8. Not tested, not done

- More than 8 ranks; more than 64 MeshBlocks; meshes above 64 cells on several ranks; a run on
  several NODES (every test is one node: the lockstep check for mixed processors has never
  fired and never been made to fire).
- Several CARDS (one rank per card): tested by nobody. Two ranks sharing one card: held (section 7).
- On several ranks, run by nobody: `potential = table`, three and four fields, `noise_tensor_mode_eq
  = lattice`, `noise_draws = equal`, the lean dump `dump_vars`, `dump_magnitudes`, layout
  `NRSFDMP1`, the `<z4c_guard>` stop (its record is that of rank 0), a restart on the signal.
- The 8-rank runs of this session ran on 6 cores (the session's limit): correct bytes, no timing.
- `noise_kick_consistent`, `noise_mode_eq = mesh`, `noise_level = 2`, refined meshes: stopped.
- The reductions of `legacy` and `ordered` are two copies of the per-cell expressions of the
  history records (`scalar_field_mpi.cpp` beside `scalar_field_io.cpp`, `_diag.cpp`,
  `_noise_tensor.cpp`, `_multi.cpp`): a column added to one must be added to the other. The
  byte group guards the fields; the history columns of the two agree as section 6.1 says.
- Memory of the dump on a rank other than 0 (its part of the file in memory) has not been
  measured at 512 cells.

## 9. How to run; executables

    mpirun --bind-to none -np 4 athena_cpu_mpi -i problems/scalar/sr_stochastic_mpi.athinput -d RUN
    mpirun --bind-to none -np 2 athena_cpu_mpi -r RUN/rst/srm.00001.rst -d RUN2     # any rank count

- At least one MeshBlock per rank; the deck needs no line for several ranks. Put `box_sums =
  ordered` into a deck whose one-rank run is to be compared byte for byte with several ranks.
- Mode files and tables with absolute paths, or run from their directory.
- Example decks: `problems/scalar/sr_stochastic_mpi.athinput` (64 cells in eight MeshBlocks of
  32^3, level 1), `problems/scalar/usr_stochastic_tensor_draws_mpi.athinput` (32 cells, both
  sectors, two draws).
- Release executables `scratch/core/exe/core_nrpic_v14/` (READY, COMMIT, SHA256SUMS; texts also in
  `tracks/core/analysis/release_v14/`): `athena_cpu` (serial; the byte reference), `athena_cpu_mpi`,
  `athena_cpu_omp` (threaded, run in no test), `athena_gpu_mpi` (card with MPI: the machine's Open MPI 5.0.1
  with CUDA support; the executable of the card check q0176, one and two ranks on one card), `athena_gpu`
  (card without MPI, one rank only, same tree; run in no test of this release), `athena_gpu_ranks.sh` (N
  ranks sharing ONE card in a batch list; give its line `sfmpi_np=N`). The branch's scouting executables
  `scratch/core/exe/core_sf-mpi/` stay as they were.
- Cost on processors (64 cells in 64 MeshBlocks of 16^3, 50 steps, one run at a time, machine
  shared): wall time of 20 steps 402 s on 1 rank, 205 s on 2, 101 s on 4, 70 s on 6 (speed-up 1.96, 3.99, 5.74); 8 ranks pinned to 6 cores 108 s (not a scaling point); run core-20261204-004225-b52fb4d. Each stage does one gather of the per-MeshBlock sums (eight numbers per MeshBlock) and the ghost exchange of 64 MeshBlocks of 16^3 with four ghost layers (the ghost layers hold 2.4 times the cells of the interior): the exchange, not the sums, is what a larger MeshBlock would cut.

## 10. Lines of shared files touched (for the merge)

New files: `athenak/src/scalar_field/scalar_field_mpi.cpp`, `scalar_field_sums.hpp`. Hooks, each
marked "several ranks" in a comment (line numbers of this branch):

| File | Lines |
|---|---|
| `athenak/src/CMakeLists.txt` | 238 |
| `scalar_field/scalar_field.hpp` | 574-595 (one block at the end of the public part) |
| `scalar_field/scalar_field.cpp` | 68 (stop removed), 175 (`MpiInit`) |
| `scalar_field/scalar_field_io.cpp` | 95-96, 170-172, 224-230, 295-305, 344, 354-355, 381-382 |
| `scalar_field/scalar_field_diag.cpp` | 276-278, 318-325, 371-372, 559-565, 575, 610 |
| `scalar_field/scalar_field_noise_tensor.cpp` | 125 (stop removed), 682-685, 708, 756 |
| `scalar_field/scalar_field_multi.cpp` | 375-376, 797 |
| `scalar_field/scalar_field_draws.cpp` | 137 (stop removed) |
| `scalar_field/scalar_field_noise.cpp` | 936-937 |

Merge rule [JUDGEMENT]: a branch that adds a sum over the cells of the mesh or a file to the
scalar field adds its ordered form (`SfOrderedSums`) and writes on rank 0, or is added to the
stops of `MpiInit` (`scalar_field_mpi.cpp`).
