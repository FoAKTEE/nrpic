# Journal: a global reduction for the reference values of `lapse_kdriver` (branch delta/core-gauge)

Core-role task of the orchestrator (2026-12-11, after `tracks/orch/delta/JOURNAL.md` entry 56). Worktree
`wt/core-gauge`, branched from delta/port at 09398b1f7. Scripts: `tracks/core/analysis/gauge/mpi/`.
Times are CST (the clock of the machine).

## 2026-12-11 19:58 CST, entry 0: the defect, where it is, and the change

**The term.** `coord/INTERFACES/cosmo_gauge.md` section 1: `- lapse_kdriver alpha_ref alpha (Khat -
Khat_ref)`, with `alpha_ref` the largest lapse and `Khat_ref` the proper-volume mean of Khat, "both from
the state of each Runge-Kutta stage". The program's cosmological lapse
d_t alpha = -(1/3) alpha^2 Khat - mu alpha_max alpha (Khat - <Khat>_V) is `<z4c> lapse_harmonic = 1/3`,
`lapse_oplog = 0`, `lapse_kdriver = mu` (e.g. `tracks/orch/delta/pbh/bench/decks/bench_*.athinput`).
The term is on when `lapse_kdriver` is not 0 (read in `z4c.cpp` line 153, default 0); nothing else
switches it.

**Where the reference values are made** (delta/port 09398b1f7, all in `athenak/src/z4c/`):
- `z4c_calcrhs.cpp` lines 48-72: at the top of `Z4c::CalcRHS`, if `lapse_kdriver != 0`, one Kokkos
  `parallel_reduce` over the interior cells of the pack's MeshBlocks gives `vol` = sum of dx1 dx2 dx3
  chi^(-3/2), `kvol` = sum of the same weight times Khat, `amax` = largest alpha (all from `u0`, the stage
  state); if `vol > 0`, both finite and `amax > 0`, `opt.lapse_ref_alpha = amax`,
  `opt.lapse_ref_khat = kvol/vol`. No MPI call: the values are the rank's own.
- used in the same file, lines 707-710 (the term), and in `z4c_newdt_gauge.cpp` line 221 (the gauge
  step limit, f0 = ... + lapse_kdriver alpha_ref). Initial values `z4c.cpp` lines 154-155 (1 and 0).
So on several ranks each rank evolves its own lapse condition, and the step limit of each rank uses its
own alpha_ref (the step itself is the minimum over ranks, `mesh.cpp` line 674).

**Where CalcRHS runs, and why a collective there is safe** (read, not yet run):
- One MeshBlockPack per rank: `mesh/build_tree.cpp` line 266 sets `nmb_packs_thisrank = 1`, and
  `Driver::ExecuteTaskList` (`driver/driver.cpp` lines 443-462) runs the list of `pm->pmb_pack` alone. So the
  pack's reduction is the rank's, and a reduction over ranks is the mesh's.
- `Z4c_CalcRHS` is a task of the list `stagen` (`z4c_tasks.cpp` lines 48-61), run once in every stage of
  every step, on every rank: it returns `TaskStatus::complete` unconditionally (no early return before the
  reduction), and it depends only on `Z4c_CopyU` and, when the fluid or the scalar field exist, on
  `MHD_SetTmunu` and `SF_SetTmunu`, which depend only on the copy tasks (`dyn_grmhd/dyn_grmhd.cpp` lines
  199-200, `scalar_field/scalar_field.cpp` lines 200-201). None of these waits for a message. So in
  `TaskList::DoAvailable` (`tasklist/task_list.hpp` lines 146-160) every rank reaches CalcRHS in the first
  pass over the list, after the same tasks in the same order whatever its messages do.
- Other collectives in that list: the scalar field's sums (`scalar_field_mpi.cpp`, in SF tasks that also
  depend only on SF_CopyU when they run in the first pass, fixed order) and, later in the dependency chain
  (after RecvU), the tracker, the horizon finder and the start-up check of `z4c_newdt_gauge.cpp` line 355.
  The receive-dependent tasks listed before CalcRHS (the fluid's RecvFlux chain) contain no collective
  (searched `mhd/`, `dyn_grmhd/`, `eos/`, `coordinates/`, `bvals/` for MPI_Allreduce, MPI_Allgather,
  MPI_Bcast, MPI_Barrier, MPI_Reduce: only `MPI_Wait` in the ClearSend/ClearRecv tasks of the end list).
  So the order of collectives is the same on every rank and no rank can wait for a message that another
  rank sends only after its CalcRHS.
- Particles: their tasks are in `before_timeintegrator` and `after_timeintegrator`
  (`particles/particles_tasks.cpp`), separate task-list executions: no interleaving with CalcRHS.
- Refinement: adaptive refinement and load balancing run between steps, outside the stage lists
  (driver.cpp), so a stage sees one set of leaf MeshBlocks; the volume weight is per MeshBlock
  (`mb_size.dx*`), so refined blocks enter with their own volume and nothing is counted twice. A rank with
  no MeshBlock would still call CalcRHS and give sums 0 and the identity of `Kokkos::Max`. `z4c_amr.cpp`
  (where C2's lapse_ratio criterion lives, on another branch) is not touched.

**The change** (commit 46650797c, `z4c_calcrhs.cpp` only): lines 28-30 include `<mpi.h>` under
`MPI_PARALLEL_ENABLED` (as `z4c_newdt_gauge.cpp` does); lines 74-85, after the unchanged Kokkos reduction
and before the unchanged test of `vol > 0`:

    Real vk[2] = {vol, kvol};
    MPI_Allreduce(MPI_IN_PLACE, vk, 2, MPI_ATHENA_REAL, MPI_SUM, MPI_COMM_WORLD);
    MPI_Allreduce(MPI_IN_PLACE, &amax, 1, MPI_ATHENA_REAL, MPI_MAX, MPI_COMM_WORLD);
    vol = vk[0]; kvol = vk[1];

inside `#if MPI_PARALLEL_ENABLED`, inside `if (lapse_kdriver != 0)` (an input value, the same on every
rank) and outside any branch on the rank's data. The test of `vol`, `kvol`, `amax` now acts on the global
values, so every rank takes the same branch. On one rank an Allreduce with MPI_IN_PLACE leaves its
buffer as it is, and the local summation is the code of before, line for line: the one-rank result is
the same bits (to be shown by test a). Builds without MPI compile the same statements as before.
Datatype and pattern as `particles/nrpic.cpp` line 1747 and `z4c_newdt_gauge.cpp` line 355.

**Builds** (processor lane 25198318, 16 cores; `analysis/gauge/mpi/build.sh`, Cray MPICH 9.1.0, g++ 14.2.1,
ZEN3, RelWithDebInfo -O2 -g as `wt/core-c1/.work/build_cpu_mpi_c1`), one build directory
`wt/core-gauge/.work/build_cpu_mpi_gauge`:
- base: source 09398b1f7 (delta/port), full build 147 s, copied to `.work/exe/athena_cpu_mpi_base`,
  sha256 cce7382f...;
- new: source 46650797c, incremental (z4c_calcrhs.cpp and the link, 19 s), `.work/exe/athena_cpu_mpi_new`,
  sha256 492e1ad5....

## 2026-12-11 19:59 CST, entry 1: predictions for tests a to d (before any run)

Decks (`analysis/gauge/mpi/decks.sh`), both with `lapse_kdriver = 1`:
- **G**: `tracks/orch/delta/pbh/bench/decks/bench_test_cpu.athinput` (radiation fluid, the program's lapse,
  32^3 root in eight MeshBlocks of 16^3, periodic box of 92, cfl 0.05) on the bench profile G at zeta
  amplitude 0.8 (`make_bench_data.py --n 32`), the data moved by (5, 11, 3) cells (`roll_data.py`): at the
  box centre the peak would sit on the corner shared by all eight MeshBlocks, and the eight octants are
  mirror images, so every split into 2 or 8 ranks would give each rank the global mean and maximum up to
  rounding, and the defect would not show. 40 steps; binary dumps of Z4c and of the fluid's primitives
  every 10 cycles; the deck's history (every 0.1, i.e. every step) and tables.
- **A**: `problems/cosmo_amr/flrw_tracker.athinput` (dust particles, conformal-time lapse, adaptive
  refinement to level 1 within 0.3 of a tracker that crosses the face x = 3 at t = 1; 27 root MeshBlocks of
  8^3) with `lapse_kdriver = 1` and a lattice with noise 0.01 in position and 0.001 in velocity, 60 steps
  (refinement checks every 4 cycles); binary dumps of Z4c every 20 cycles. This is the refinement path and
  a run with particles and a tracker (two other collective users).

Initial data of G: K = -3H uniform and alpha = 1 (`collapse/radiation_id.py` lines 25-27), so at cycle 0
the term is zero on every rank whatever the reduction; it acts from the first stage on, as the fluid makes
K non-uniform.

**P-a (bytes, one rank).** G and A, each run with base and new as one MPI rank (`srun -n 1`): every output
file of new is identical to base's, byte for byte (history, tables, binary dumps, particle histories),
except at most the restart files in the 36 never-set header bytes (class a of `regress_v04.py`). Refuted
by any file in the class "other".

**P-b (decomposition).** Measure: for each variable of each binary dump, d = max|x_np - x_1| / max|x_1|
over all cells, MeshBlocks matched by logical location (`cmp_fields.py`); the same per history column.
- base, G: the 2- and 8-rank runs differ from the 1-rank run already in the dump of cycle 10; at cycle 40
  d(alpha) > 1e-6 for both (my estimate 1e-4 to 1e-2: K departs from its mean by O(3 H^2 delta t) near the
  peak, and the means of the ranks differ by a fraction of that set by the peak's share of each rank's
  volume). The cycle-0 dumps are identical.
- base, A: the 8-rank run differs from the 1-rank run with d(alpha) > 1e-8 at cycle 40 (noise of 1e-2:
  smaller departures, and they partly average out on each rank).
- ctl (new, G, `lapse_kdriver = 0`): the dumps of 1, 2 and 8 ranks are identical (d = 0 in every
  variable): the rest of this deck (fluid, Z4c, the global minimum of the step) does not depend on the
  decomposition. If this fails, its level is the floor and the criterion below becomes "within ten times
  the floor".
- new, G and A: **tolerance d <= 1e-12** in every variable of every dump for 2 and 8 ranks against 1 rank.
  Expected 1e-15 to 1e-13: the sums `vol` and `kvol` are added in another order (partial sums per rank),
  a relative change of a few 1e-16 in Khat_ref per stage, carried for 120 stages through a term of rate
  mu alpha_max ~ O(1). For A also the particle deposit is summed across ranks (in any case at rounding).
  All runs end with exit 0 (no hang: each within the wall it takes on one rank).
- History: reported, not part of the criterion (the user history sums over cells are reduced over ranks
  in another order, and signed sums can cancel).

**P-c (release regression).** `regress_v04.py` with base and new as one MPI rank each on geo, boris, jeans,
binary, c1 to c5 (`t_c.sh`; binary alone with 60 GB): REGRESSION PASS in both parts, every item identical
or of class a or b, none "other"; none of the nine sets `lapse_kdriver`, so the new statements are not
reached. Number of items: 46 as in `JOURNAL-delta-c1.md` entry 7 (2+2+5+1+5+3+14+4+10) if the MPI
executable writes the same files as the serial one there.

**P-d (card build).** `build.sh gpu` (MPI=1, A100, card-aware Cray MPICH: `-lmpi_gtl_cuda`, as
`.work/build_gpu_mpi_v14`) of source 46650797c compiles and links without an error; `ldd` shows
`libmpi_gtl_cuda`. Only an MPI card build compiles the new statements (without MPI they are removed by the
preprocessor), so that is the one built. No card run.

## 2026-12-11 20:08 CST, entry 2: outcomes of P-a and P-d

**Data** (run orch-20261212-020014-edb356d): `g32.nrcosmo2` (sha256 ef03dad4..., hubble 1.0, rho_b 0.1194,
psi_max 1.455), `g32_off.nrcosmo2` moved by (5, 11, 3) cells (eb829bc1...; the inverse roll gives the
input back exactly, checked by `roll_data.py`), `lat/particles.nrp` (8c5476ed...).

**P-a HOLDS** (run orch-20261212-020310-21cb108, `t_a.sh`, base and new each one MPI rank via `srun -n 1`
on its own core; G 40 cycles to t = 5.75 in 99 s, A 60 cycles in 154 s, both "Terminating on cycle
limit"): G 70 of 70 files identical (three history files, 54 tables, 6 + 5 binary dumps of Z4c and fluid,
two restart files: these too are the same bytes, the 36 unset bytes included); A 10 of 10 identical (five
binary dumps of Z4c at cycles 0 to 60 with refinement, the tracker file, four history files of Z4c and
particles). No file in class a, b or other. So on one rank the reduction leaves every bit as it was,
with the driver on, with a fluid, and with adaptive refinement, particles and a tracker.

**P-d HOLDS** (`build.sh gpu`, `.work/build_gpu_mpi_gauge`, started 19:55:47 from 46650797c, 330 s on 16
cores of lane 25198318): nvcc 13.2 (host g++ 14.2.1), A100, MPI on, compiled `z4c_calcrhs.cpp` (line 404 of
the build log) and linked without an error; 41 compiler warnings in the log, none in `z4c_calcrhs.cpp`.
`ldd` shows `libmpi_gnu.so.12` and `libmpi_gtl_cuda.so.0`. Copy `.work/exe/athena_gpu_mpi_new`, sha256
d2ab6703...; its `.info` names edb356d14, the HEAD at the time of the copy, which differs from 46650797c
only outside `athenak/` (journal and scripts). Not run on a card.

## 2026-12-11 20:13 CST, entry 3: outcome of P-c

**P-c HOLDS, 46 of 46** (run orch-20261212-020759-0923158, `t_c.sh`, 20:08 to 20:13; base and new each one
MPI rank through a wrapper that starts `srun -n 1 --mpi=cray_shasta` pinned to a free core of the pool):
eight set-ups two at a time, REGRESSION PASS: geo 2/2, boris 2/2, jeans 5/5, c1 5/5, c2 3/3, c3 14/14, c4
4/4, c5 10/10 identical; binary alone (60 GB a step; 43 s and 42 s), REGRESSION PASS, 1/1 identical. No
item of class a, b or other; every run exit 0. The same 46 items as `JOURNAL-delta-c1.md` entry 7 with
the serial executables. The tail of `t_c.sh` printed an error of `tail` (an option form that GNU tail
refuses with two files) after the work was done; fixed in the script (`tail -n 15`), no effect on the
test.

## 2026-12-11 20:37 CST, entry 4: outcome of test b, deck G; deck A did not run on several ranks; predictions P-b2, P-abs

Run orch-20261212-022107-3b2f924 (`t_b.sh`, lane 25199646, 20:24 to 20:35; manifest status "failed"
because of the A runs below). G: nine runs, all exit 0, 1:41 to 1:46 on one rank, about 1:00 on two,
0:28 to 0:36 on eight. d is max|x_np - x_1| / max|x_1| per variable over all cells (`cmp_fields.py`).

**P-b, base, G: HOLDS.** Cycle-0 dumps identical. The lapse:

| ranks | d(alpha) cycle 10 / 20 / 30 / 40 | d(Khat) cycle 40 | largest d at cycle 40 |
|---|---|---|---|
| 2 | 8.0e-5 / 2.0e-4 / 3.4e-4 / 5.2e-4 | 3.7e-4 | Theta 1.2e-2; fluid velz 3.4e-2 |
| 8 | 4.5e-4 / 1.1e-3 / 2.0e-3 / 3.1e-3 | 2.3e-3 | Theta 9.9e-2; fluid velz 1.4e-1 |

Predicted d(alpha) > 1e-6 at cycle 40, estimate 1e-4 to 1e-2: inside. The history shows it too
(`bench.user.hst` alpha-max column d = 4.9e-4 and 3.1e-3). So before the change the result of the
program's deck depends on the decomposition at the per-mille to per-cent level after 40 steps.

**P-b, ctl (new, lapse_kdriver = 0): HOLDS.** Every variable of all 12 dumps (22 of Z4c, 6 of the fluid)
identical between 1, 2 and 8 ranks, d = 0: the rest of this deck does not depend on the decomposition.
The history files differ only in signed sums that cancel (`bench.mhd.hst` momentum columns, d = 0.47 of
their own largest value, which is itself near zero); the Z4c and user histories are identical.

**P-b, new, G: the criterion as written is REFUTED; the lapse is bit-identical.** Between 1, 2 and 8
ranks the dumps of alpha, Khat, chi, gxx, gyy, gzz, beta and of the fluid's density, pressure and
temperature are identical (d = 0) at every cycle. The other variables differ: at cycle 30 Theta
d = 5.6e-8, Gamma_y 2.7e-10, g_yz 7.1e-11, A_ij 1.5e-12 to 2.4e-11; at cycle 40 Theta d = 0, A_yz 1.5e-10;
fluid velocities 1.1e-11 to 4.9e-11; the 2- and 8-rank runs give the same d in most dumps. I had
predicted d <= 1e-12 in every variable, with expected 1e-15 to 1e-13; the largest is 5.6e-8. The
measure is the weak point of the prediction: these are the variables whose own largest value is small
(Theta is a constraint, the off-diagonal metric, A_ij, Gamma and the velocities vanish on the
homogeneous background), so d divides a difference of rounding size by a small number. The control
shows where the difference comes from: with lapse_kdriver = 0 nothing differs, so it enters through
Khat_ref, whose sums are added in another order on several ranks; the global values are now the same on
every rank (else alpha would differ as in base). The absolute size is not yet measured; P-abs below
says what I expect before measuring it.

**Deck A did not run on more than one rank.** a_base np8 and a_new np8 were killed for memory in their
8 GB steps (sacct MaxRSS 1.75 GB per rank at the kill; every rank allocates the MeshBlock arrays of
`max_nmb_per_rank = 256`, the one-rank step had 3.2 GB); a_new np2 stopped at start-up:
`<particles> deposit_fine_shape ... has not been ported to more than one MPI rank` (`nrpic_mpi.cpp`,
`tracks/core/interfaces/mpi.md` section 6). The deck sets `deposit_fine_shape = true`. The one-rank runs
ended normally. A mistake of my test design (I did not check the deck against the MPI port's list); no
statement about the reduction follows from it.

**P-b2 (`t_b2.sh`, deck A with `particles/deposit_fine_shape = false` on every rank count, steps of 8,
16 and 40 GB for 1, 2 and 8 ranks).** All runs exit 0 (no hang, refinement and the tracker crossing the
face included). a_base/np1 and a_new/np1 identical bytes (one rank, this variant). base: d(alpha) of 8
ranks against 1 above 1e-8 at cycle 40 or 60. new: alpha and Khat identical between 1, 2 and 8 ranks, as
for G, or else within d <= 1e-13 (the particle deposit adds its own sums across ranks, which G does not
have).

**P-abs (`analyse_b.py`: A = largest absolute difference over all dumps, S = largest |x| of the one-rank
run, per variable).** For the new runs of G: A <= 1e-13 for every Z4c variable (units G = c = 1,
H_i = 1, where Khat is about -3 and alpha up to about 7) and A <= 1e-13 for the fluid velocities; so
A/S large only where S is small. For base: A(alpha) >= 1e-4. Refuted by an absolute difference above
1e-13 in the new runs, which would point to more than rounding of Khat_ref.

## 2026-12-11 20:49 CST, entry 5: outcome of P-abs; the dumps were single precision; deck A stopped again; predictions P-b3

Run orch-20261212-023855-89ec09a (`t_b2.sh`, 20:41 to 20:47, manifest "failed").

**Deck A stopped again on several ranks**, now at `<particles> region_dcycle (region norms) has not been
ported to more than one MPI rank` (the deck sets `region_dcycle = 1`). The list of options the port
refuses is in `particles/nrpic_mpi.cpp` lines 175-202; of the deck's options only `deposit_fine_shape` and
`region_dcycle` are in it. I should have read that list before entry 4. The one-rank runs ended
normally.

**P-abs as written is REFUTED, and the measure was coarser than I thought.** `analyse_b.py` on the G sets
of entry 4: new, largest absolute differences over all cells and dumps: Theta 1.46e-11 (= 2^-36),
g_yz and Gamma_y 3.64e-12 (2^-38), A_xz, A_yz 9.1e-13 (2^-40), velocities 1.4e-14 to 5.7e-14 (2^-46 to
2^-44); alpha, Khat, chi, g_xx, g_yy, g_zz, density, pressure 0. I had predicted <= 1e-13 for every Z4c
variable. Every one of these differences is a power of two, and the dump header says `size of
variable=4`: AthenaK writes binary dumps in single precision unless `double_precision = true`. So the
numbers above are one-float-rounding flips where the double values differ in their low bits, and "alpha
identical" in entry 4 means identical to float precision, not bit-identical. The base numbers (alpha
3.6e-3 and 2.1e-2 absolute for 2 and 8 ranks; P-abs said >= 1e-4: holds) and the control (no flip
anywhere) stand at that precision. A mistake of the test design: the dumps should have been double.

The tables of Z4c along the three axes (`data_format = %.13e`, 14 digits, same run) give a finer view
for the new runs, d per column over all 13 tables: alpha 6.5e-14 (2 ranks) and 5.0e-14 (8 ranks), Khat
8.4e-14, chi 9.1e-14, g_xx 1.0e-13; the small variables 1e-11 to 8e-10 of their largest value on the
lines (Gamma_z 8.0e-10, A_xx 2.7e-10). The control: 0 in every column. Base, 8 ranks: alpha 1.3e-3,
Khat 2.2e-3, off-diagonal and A_ij of order 10 (relative to a value on the axis that is nearly zero).

**P-b3 (`t_b3.sh`: binary dumps in double precision; G sets new and ctl on 1, 2, 8 ranks; deck A with
`deposit_fine_shape = false` and `region_dcycle = 0`, base on 1 and 8, new on 1, 2, 8 ranks).**
Written after seeing the tables above, so the numbers here are informed by them.
- All runs exit 0, deck A included (refinement, tracker crossing the face, particles on 2 and 8 ranks).
- ctl: every variable of every dump identical, now in double precision (d = 0).
- new, G: A/S <= 1e-12 for alpha, Khat, chi, g_xx, g_yy, g_zz, density, pressure (expected about 1e-13,
  as on the axes); absolute A <= 1e-10 for every other Z4c variable and the velocities (expected up to
  about 2e-11 for Gamma, whose equation takes derivatives of the lapse's low-bit noise); the per-dump A
  of alpha not growing by more than a factor 10 from cycle 10 to cycle 40.
- A: a_base/np1 and a_new/np1 identical bytes; base 8 ranks against 1: A(alpha) > 1e-8 by cycle 60;
  new: the same bounds as for G (the particle deposit adds its own reordered sums).
The criterion for "agree to rounding" is the line for new, G and A: A/S <= 1e-12 in the O(1) fields
and A <= 1e-10 in units G = c = 1, H_i = 1 elsewhere, against differences of 1e-3 to 1e-1 before the
change.

## 2026-12-11 20:50 CST, entry 6: the first start of P-b3 stopped on a command-line parameter

Run orch-20261212-024859-f1feaa7 (manifest "failed"): every AthenaK run stopped at start-up with
`Parameter 'double_precision' in block 'output8' on command line not found`: AthenaK takes a command-line
value only for a parameter that the deck already has. `t_b3.sh` now writes `double_precision = true`
into the two decks after `file_type = bin` (the only binary blocks are the dumps that `decks.sh`
appends). Nothing else changed; P-b3 of entry 5 stands as written.

## 2026-12-11 21:06 CST, entry 7: outcome of P-b3 (double-precision dumps): holds in every line

Run orch-20261212-025046-36466df (`t_b3.sh`, lane 25199646, 20:51 to 21:01, manifest "completed").
All 16 AthenaK runs exit 0: G 1:47 / 1:05 / 0:37 on 1 / 2 / 8 ranks; A 2:30 to 2:35 on one rank, 1:38 on
two, 0:58 to 1:11 on eight, each to cycle 60, t = 1.33, with 14 MeshBlocks created by refinement (27 to
41) and the tracker carried across the face x = 3 (x = -2.835 at the end, `flrw.co_0.txt`). A
(absolute) and S (largest |x|) from `analyse_b.py` over all cells of all dumps (`abs.txt`, `abs.json`).

**ctl (lapse_kdriver = 0), G: HOLDS.** Every variable of every dump identical in double precision between
1, 2 and 8 ranks (A = 0).

**new, G: HOLDS.**

| pair | A/S alpha | A/S Khat | A/S chi, g_ii | A/S dens, press | largest A elsewhere |
|---|---|---|---|---|---|
| 2 against 1 | 3.4e-14 | 2.3e-15 | 2.2e-15, 4.4e-15 | 1.4e-15, 7.8e-16 | g_xz 4.1e-15, Gamma_z 3.3e-15, Theta 8.4e-16, velocities 5.1e-16 |
| 8 against 1 | 2.3e-14 | 1.1e-15 | 1.1e-15, 4.0e-15 | 7.1e-16, 4.0e-16 | g_yz 3.9e-15, Gamma_z 3.0e-15, Theta 6.7e-16, velocities 4.5e-16 |
| 8 against 2 | 4.9e-14 | 1.5e-15 | 1.5e-15, 4.0e-15 | 9.2e-16, 4.9e-16 | g_xz 3.9e-15, Gamma_z 3.3e-15, Theta 7.5e-16, velocities 5.4e-16 |

Bounds: A/S <= 1e-12 in the O(1) fields, A <= 1e-10 elsewhere: met with a margin of 20 to 1e5. The
lapse's A by cycle 10/20/30/40 (8 against 1): 1.8e-14, 3.3e-14, 6.3e-14, 1.6e-13, a factor 8.8 (2
against 1: 3.0; 8 against 2: 4.9), inside the factor 10 of the prediction; it grows with the lapse itself
(alpha_max 1 to 6.8) and with the number of stages. So in double precision every variable, not only
alpha, agrees to rounding; the larger numbers of entries 4 and 5 were the float dumps.

**Deck A: HOLDS.** a_base/np1 and a_new/np1: 9 of 9 files identical (one rank, this variant of the deck).
base, 8 against 1: alpha A = 3.7e-4, 7.9e-4, 1.6e-3 at cycles 20, 40, 60 (> 1e-8: holds); Khat 9.6e-4,
the small fields 5 to 27 per cent of their largest value. new, 2 and 8 against 1 and 8 against 2: A/S
alpha 4.6e-15 to 6.1e-15, Khat 8.6e-15 to 9.2e-15, chi 1.1e-15 to 1.3e-15, g_ii <= 5.6e-15; A elsewhere <=
5.8e-14 (Gamma_z); the particle histories `flrw.nrpic.hst`, `flrw.cstat.hst` within 2.6e-12 and 3.5e-12 of
their columns' largest values, `flrw.z4c.user.hst` identical. Multi-rank runs write `flrw.mpi.hst`, which
one rank does not (listed as missing by `cmp_fields.py`; not a difference).

**Summary of test b.** On the program's deck G after 40 steps the decomposition changed the lapse by
5e-4 (2 ranks) and 3e-3 (8 ranks) of its largest value before the change, and by 2e-14 to 5e-14 after
it; with the driver off the decomposition changes nothing. The same holds with refinement, particles and
a tracker (deck A: 6e-4 before, 6e-15 after). The tolerance I would state for any later check: A/S <=
1e-12 in alpha, Khat, chi, g_ii, density and pressure, and A <= 1e-10 in the other fields (units
G = c = 1, H_i = 1), on double-precision dumps; the measured values are below 5e-14 and 6e-14.
