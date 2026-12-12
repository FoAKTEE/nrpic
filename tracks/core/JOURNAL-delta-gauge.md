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

## 2026-12-11 20:14 CST, entry 3: outcome of P-c

**P-c HOLDS, 46 of 46** (run orch-20261212-020759-0923158, `t_c.sh`, 20:08 to 20:13; base and new each one
MPI rank through a wrapper that starts `srun -n 1 --mpi=cray_shasta` pinned to a free core of the pool):
eight set-ups two at a time, REGRESSION PASS: geo 2/2, boris 2/2, jeans 5/5, c1 5/5, c2 3/3, c3 14/14, c4
4/4, c5 10/10 identical; binary alone (60 GB a step; 43 s and 42 s), REGRESSION PASS, 1/1 identical. No
item of class a, b or other; every run exit 0. The same 46 items as `JOURNAL-delta-c1.md` entry 7 with
the serial executables. The tail of `t_c.sh` printed an error of `tail` (an option form that GNU tail
refuses with two files) after the work was done; fixed in the script (`tail -n 15`), no effect on the
test.
