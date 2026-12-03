# Journal of the package tracks-acf (core, branch core/tracks-acf)

Source session of batch 62 (2026-12-02), rows 5, 4 and 3 of the table "ONE ORDER after
release core-v0.12" of `tracks/core/NEXT_SOURCE.md` on `origin/core/nrpic` (items 14, 9 and
0 of that file; decision 0072 item 7). Worktree `wt/core-s6`, branch `core/tracks-acf`
created from `main` at 7e506fca (release core-v0.12 merged). Times are from `date` (PST,
UTC-8). Labels: [VERIFIED] by a run named here or by reading the source at the line given,
[BACKGROUND], [JUDGEMENT], [TO VERIFY].

## Entry 1, 2026-12-02 02:53 to 03:10 PST: state, reading, the design of (A) checked before writing it

State. `git merge --no-edit main` (fast-forward to 7e506fca), `git switch -c
core/tracks-acf`. Worktree clean, nothing stranded; the build directories `.work/build_*_dr*`
are the previous occupant's (core-v0.10 source) and are not used.

Read [VERIFIED by reading at 7e506fca]: `particles/nrpic.cpp` `NrpicDepositSources`
(759-1160): a cloud lives on the lattice of its deposition level `ldep` (cell size h); a
lattice cell whose block is finer by kd levels gives every one of its 2^kd leaf cells per
direction the same density (1054-1058, 1140-1155), or with `deposit_fine_shape` a first-order
profile (1073-1139). `z4c/fastflow.cpp` 58-61, `z4c/z4c.cpp` 231-287, `z4c/z4c_tasks.cpp`
(task list, 60-118), `geodesic-grid/spherical_grid.cpp`, `driver/driver.cpp` 463-520,
`z4c/compact_object_tracker.cpp` 85-160 (how a continued run appends).

### (A) The lead's design, checked [my derivation; the B-spline identities are BACKGROUND]

Notation: nb = cells per direction of the cloud (2 cic, 3 tsc, 4 pcs); B_n the centred
B-spline of degree n with unit knot spacing; the assignment function of the lattice is
W = B_{nb-1}, the cloud shape S = B_{nb-2}, W = S * B_0; F_n(t) the integral of B_n from
minus infinity to t. Per direction the lattice weight of cell c = [a_c, a_c + 1] (lattice
units, relative to the particle) is w_c = F_{nb-2}(a_c + 1) - F_{nb-2}(a_c) [checked against
the three weight formulas of nrpic.cpp 986-1023: cic a_0 = -1/2 - sd gives 1 - sd; tsc a_0
= -3/2 - dd gives (1/2 - dd)^2/2; pcs a_0 = -3/2 - sd gives (1 - sd)^3/6].

Design "shape": leaf cell s of 2^kd in lattice cell c gets F(a_c + (s+1)/2^kd) - F(a_c +
s/2^kd) per direction, product over the three directions, divided by the leaf volume.

1. Conservation per lattice cell: the sum over s telescopes to w_c, exactly up to the
   rounding of two evaluations of F (no correction pass). HOLDS by construction.
2. Conservation identity of the deposit (sum of E sqrt(gamma) dV = sum of m W): every
   lattice cell of a cloud lies in one MeshBlock (the code's standing assumption, 1036-1037)
   and receives its lattice weight whether its leaves are finer (the sum above), equal or
   coarser (the unchanged branch 1041-1053). HOLDS; to rounding 1e-16 per particle.
3. Level faces (core-v0.9): the defect cured there came from shares in lattice cells BESIDE
   a linear cloud that only cancel against other clouds of the same lattice
   (`!own && ldep != lcap`, 1064-1072). The design has no shares beside the cloud and no
   negative weights: each lattice cell is closed in itself, so nothing depends on what
   lattice the neighbouring clouds are on. HOLDS.
4. Compensation pass and binomial filter: they act on the summed mesh densities after the
   particle loop (1165-1186 and `NrpicFilterSources`), in flux form on refined meshes;
   they do not see how a cloud was spread. Unchanged, conservative as in core-v0.9.
5. `deposit_fine_shape`: another rule for the same leaf cells; the two are exclusive (the
   run stops when both are set).
6. `deposit_adaptive` and `NRPDEP01`: the caps come from `e_prev`, the E sqrt(gamma) of the
   deposit before, per leaf cell; the block stores that array. Nothing in it knows the
   spread, so a restart stays exact [TO VERIFY by test R below]; the caps themselves change
   with the option because the density they are read from changes.
7. Card kernel: the same `dep.Add` (atomic on a card); per lattice cell only the leaf cells
   under the shape are visited: ((nb-1) r + 1)^3 leaf cells per cloud against nb^3 r^3
   (r = 2^kd): 4913 against 32768 (cic, r = 16), 35937 against 110592 (tsc), 117649 against
   262144 (pcs). Each visited leaf costs two more evaluations of F.
8. Several ranks: the part of a cloud on another rank is deposited by `nrpic_mpi.cpp`
   (its own copy of the spread): not extended; the option stops on several ranks.

**What the lead's entry gets wrong: "continuous across lattice faces".** The deposit of the
design is the leaf-cell average of n * S with n the sum of delta functions of the
particles. That is as smooth as S only if the particles sample the density finely on the
scale of the cloud. With k particles per lattice cell and direction on a lattice compressed
by 1 - eps, the Fourier amplitude of the ripple of sum_j B_n((x - x_j)/h) at the m-th
reciprocal vector is sinc^{n+1}(pi m k (1 + eps)) ~ eps^{n+1}, for all m up to 1/(k eps):
peak ripple about eps^n / k. For the cloud of two cells (S = B_0, a top hat of exactly the
cap's spacing) that is 1/k: neighbouring top hats overlap over the length eps h where the
lattice is compressed (density 2 there, 1 elsewhere at k = 1) and leave gaps where it is
rarefied. Track A's members have k = 1 or 2 and eps = 1 - 1.45^(-1/3) = 0.116 at the peak
(rho = 1.45 rho_m at the peak, JOURNAL.md DS note of 2026-12-01). So with `deposit_shape =
cic` the design replaces the steps of 2.4 and 4.7 per cent at root faces by sheets of order
one at the edges of the clouds, two leaf cells wide: worse, not better. With tsc (S = B_1)
the ripple is about eps/k (bumps at the particle planes), with pcs (S = B_2) eps^2/k, about
1 per cent. [JUDGEMENT until the model run and the test on A's data below.]

Today's rule spreads W = S * B_0 sampled at lattice-cell centres; the alternative of the
lead's first note (batch 52), leaf integrals of W itself, is the design above for the next
cloud (W of cic is S of tsc) and is not conservative per lattice cell of today's weights;
it needs no code of its own: `deposit_shape` one higher with "shape" gives it.

Decision [JUDGEMENT]: implement "shape" as ordered (`<particles> deposit_cap_spread =
shape`; `uniform` or absent: today's rule), because it is the one spread that is exactly
conservative per lattice cell and has no rule at level faces, but state plainly in the
interface text and to Track A that its smoothness is that of the cloud SHAPE, one degree
below the assignment function: it is meant for `deposit_shape = pcs` (or tsc), and with
`cic` at one or two particles per cap cell it is worse than today's rule; the code prints
one line at start-up when the option is set with `cic`.

### Prediction M (model run, before it runs)

`analysis/tracks_acf/spread_model.py`: one dimension, 32 lattice cells, r = 16 leaves, k =
1 and 2 particles per lattice cell on a lattice compressed by eps = 0.116 at the centre
(Gaussian of width 2 cells), deposits "uniform" (today), "shape", "assign" for nb = 2, 3,
4. Expect: (M1) lattice-cell sums of "shape" equal those of "uniform" to 1e-14 for every
nb, k; totals equal the particle sum to 1e-13 in all 18 cases. (M2) largest jump at a
lattice face: uniform 1 to 5 per cent in every case; shape with cic at least 0.4 somewhere
(jump anywhere), i.e. worse than uniform by a factor above 10; shape with tsc between 0.2
and 3 times uniform's face jump; shape with pcs at most 1/5 of uniform's face jump at k = 1
and k = 2. (M3) largest deviation from the exact leaf-cell density: shape with pcs at most
1/3 of uniform with pcs. Refuted if shape with cic has no jump above 0.1 (then my ripple
argument is wrong and the lead's claim stands), or if shape with pcs keeps face jumps above
half of uniform's (then the design does not serve Track A with any cloud).

### Outcome M (03:03 PST), run core-20261202-110235-bc21433 (figure `fig_spread_model.png` looked at)

First attempt core-20261202-110214-b596d2a: my script's error (the displacement is not
periodic and the measures took the seam at the ends of the line); no result taken. Second
attempt, measures on 8 lattice cells either side of the peak:
- **M1 HOLDS**: lattice-cell sums of "shape" equal those of "uniform" to 2.2e-16 in the six
  cases; totals equal the particle sum.
- **M2 HOLDS in its refutation clauses, one range FAILED**: largest jump between leaf cells:
  cic with shape 0.63 (k = 1) and 0.36 (k = 2) against 0.080 and 0.043 of uniform; largest
  deviation from the exact density 78 and 35 per cent against 4.5 and 3.3. The figure shows
  the sheets: density 2 on the overlap of neighbouring top hats, 1 elsewhere. So "continuous
  across lattice faces" is REFUTED for the cloud of two cells at the particle numbers Track A
  runs [VERIFIED in the model]. tsc with shape: no jump at lattice faces at k = 1 (3e-15; my
  range "0.2 to 3 times uniform" FAILED low) and 0.37 of uniform at k = 2, but bumps at the
  particle planes: largest leaf-to-leaf jump 5.3 and 2.6 per cent (uniform 3.6), largest
  deviation 5.8 and 3.1 per cent (uniform 2.5). pcs with shape: face jumps 0.50 and 0.23 per
  cent, 1/7 and 1/16 of uniform's 3.6: held (bound 1/5).
- **M3 not decided**: pcs with shape deviates from my "exact" curve by 1.6 per cent at most
  against 2.4 of uniform (0.68, not the 1/3 predicted), but that curve is a histogram of 64
  samples per leaf cell and carries noise of that size itself (figure: the dashed curve is
  ragged). The rms deviation is 0.57 against 0.82 per cent.
Consequence for the design: as decided in entry 1. The option is written for pcs (or tsc);
with cic it is allowed but the code says at start-up what it does.

## Entry 2, 2026-12-02 03:10 to 03:35 PST: source written; designs of (B) and (C); predictions before any test of the new build

Source (lines of shared files touched; everything else is new functions or files):
- `particles/particles.hpp`: one field `NrpicOptions::deposit_cap_shape` (after `zero_mass_null`'s
  block, before `badmetric_max`).
- `particles/nrpic.cpp`: option read after the read of `deposit_fine_shape` in the
  constructor; new inline function `NrpicShapeCdf` before `NrpicDepositSources`; in the
  kernel one captured flag, one array `acl` set in the three weight branches (three lines),
  and one new branch `if (cap_shape) { ... continue; }` in front of the `fine_shape` branch
  of the finer-leaf case. `particles/nrpic_mpi.cpp`: one entry in the list of options that
  stop on several ranks.
- `z4c/fastflow.cpp`: constructor, around the reads of `ntheta` and `lmax` only.
- `z4c/z4c.hpp`: one block of members and four functions (before "// CCE"); `z4c/z4c.cpp`:
  one call `AdmMassInit(pin)`; `z4c/z4c_tasks.cpp`: one call at the top of `CalcWaveForm`;
  `driver/driver.cpp`: one call in `Driver::Initialize` before step 3; `CMakeLists.txt`: one
  line. New file `z4c/z4c_adm_mass.cpp`.

### (B) design [my derivation]

M_adm(r) = (1/16 pi) oint (d_j gamma_ij - d_i gamma_jj) n^i r^2 dOmega as the list asks, plus
the conformal-factor integral M_psi(r) = -(1/2 pi) oint n^i d_i psi r^2 dOmega with psi =
det(gamma)^(1/12), plus the rest mass of the particles outside r. Why the second integral:
**test T1 of the list is wrong as written.** For gamma_ij = psi^4 delta_ij the ADM integrand is
-8 psi^3 d_i psi, so on the puncture psi = 1 + M/2r the surface integral at finite radius is
M_adm(r) = M (1 + M/2r)^3: 1.1576 M at r = 10 M, 1.0769 at 20, 1.0380 at 40, not M "up to the
stencil error" (these are the O(M^2/r) terms the list names as BACKGROUND). M_psi(r) = M at
every radius outside the matter of a conformally flat slice (psi is harmonic there), which is
what Track C's table mass can be compared with at r = 50; on an evolved slice neither is
gauge invariant and both are written. [BACKGROUND: M_ADM = M_psi + (1/16 pi) oint
Gamma~^i dS_i for unit-determinant conformal metric as r grows.]
- No derivative is stored on the mesh: the list's route (f_i on the mesh, then
  `InterpolateToSphere`) needs the ghost cells of f_i, i.e. a ghost exchange of its own as
  the Weyl scalar has. Instead chi and g~_ij (ghost cells valid at the start and after every
  step) are interpolated with a Lagrange polynomial on `adm_mass_nstencil` cell centres per
  direction and the derivatives are those of the interpolant (order nstencil - 1; default 2 ng).
- Spheres of my own, not `SphericalGrid`: Gauss-Legendre in theta, 2 ntheta points in phi
  (exact for harmonics up to degree 2 ntheta - 1), so that "the number of angular points" is
  one option; a point belongs to the one MeshBlock that contains it (half-open intervals).
- Cadence without memory: a record at the end of a step when floor(t/Dt) changes over the
  step, and one of the initial state of a new run (hook in `Driver::Initialize`); a continued
  run appends after removing records of cycles it writes again (as the tracker file does).
- The particle column uses positions of the start of the step (particles are pushed in the
  task list after the time integrator, the record is taken in the last stage).

### (C) design

As the list says, with one correction: after a restart `DoesParameterExist` is true for both
keys even when the deck never set them, because `GetOrAddInteger` wrote the defaults into the
parameter dump of the restart file. A value the code added carries the comment "Default value
added at run time" in that dump; the constructor scans `ParameterDump` for the two lines of
`<fastflow>` (the block accessor of `ParameterInput` is private; no change of that header).

### Predictions (acf_tests.py; processor build `.work/build_cpu_acf`, one core per run)

- **S** (flat metric, two levels, cap at the root level, 40000 particles): (S1) conservation
  identity |int_E/sum_mW - 1| <= 1e-12 in all nine runs; (S2) sums per root lattice cell of
  shape equal uniform's to 1e-12 of the largest cell, for cic, tsc, pcs, while the leaf
  values differ by more than 1e-2 of the largest; (S3) MeshBlocks of 8 against 16 cells: the
  same leaf cells, values equal to 1e-12 relative to the largest (the order of the sums may
  differ); (S4) no negative E. Refuted by any of them failing: (S2) would mean the
  telescoping is broken, (S3) that a weight depends on the MeshBlock.
- **U** (regular lattice of 2 particles per root cell and direction, cap at the root level):
  E inside |x| < 6 uniform to 1e-12 (max - min over mean) for cic, tsc, pcs with shape, and
  equal to m/a^3 = 6.4e-5.
- **R** (deposit_adaptive, pcs, shape; continued from t = 2): every row of `nrpic.hst` after
  t = 2 identical as text to the straight run's, `NRPDEP01` in the `.prt` file. Refuted by a
  differing row.
- **K** (16^3 leaves per lattice cell, 2000 particles): wall time per deposit of shape over
  uniform: cic below 0.5 (4913 against 32768 leaf cells), tsc below 0.7, pcs below 0.9
  (117649 against 262144, two evaluations of the cubic per visited cell more); pcs with
  shape between 5 and 40 times cic uniform. Refuted by shape costing more than uniform for
  the same cloud.
- **A** (Track A's deck and P0 data, t = 0, x line y = z = 0.001, no filter unless said):
  A_cic_u reproduces D1 of batch 52 (jumps of rho_c 2.42 and 4.73 per cent at +-0.3125 and
  +-0.625, constant inside root cells to 1e-12). A_cic_s: worse than uniform: rho_c differs
  from A_cic_u by more than 30 per cent somewhere inside |x| < 1.25 (the line lies within
  0.001 of the planes y = 0 and z = 0 where the cubes of the particles of neighbouring root
  cells overlap). A_tsc_s: jumps at the two root faces at most 1/2 of A_tsc_u's, largest
  leaf-to-leaf jump inside |x| < 1.25 between 1 and 10 per cent. A_pcs_s: jumps at both root
  faces at most 1/5 of A_pcs_u's and largest leaf-to-leaf jump at most 1 per cent; the
  conservation identity 1e-12 in every variant; A_deck_pcs_s (the deck's filter): largest
  leaf-to-leaf step at most 0.5 per cent. Refuted for the option's purpose if A_pcs_s keeps
  jumps above 1/2 of uniform's.
- **W**: one line "### WARNING fastflow" for the deck as it is (W_a), with only ntheta set
  (W_c), with two horizons (W_d) and after a restart of W_a (W_e); none with both keys in the
  deck (W_b) and after a restart of that run (W_f); a restart of W_a with both keys on the
  command line (W_g): none if the command line replaces the comment of the stored line, else
  one [TO VERIFY]. No line holds a word of LOGKEYS.
- **B** (one puncture, psi = 1 + 1/2r): (B1) M_psi = 1 and M_adm = (1 + 1/2r)^3 at r = 10,
  20, 40; errors with the 8-point stencil below 1e-6 at cell size 2 and falling by more than
  30 per halving of the cell size (order 7 would give 128; rounding may end it near 1e-12);
  with the 4-point stencil falling by 6 to 20 per halving (order 3 to 4). (B2) centre moved
  by (3, 2, 1): error against the quadrature reference falls with ntheta at least by 10 from
  4 to 8 points at r = 10 and is below 1e-7 at 24 points for r = 20 and 40. (B3) a run
  continued from the restart file of cycle 4 leaves a file byte-identical to the straight
  run's (nine records, cycles 0 to 8, one header). Refuted for (B3) by any differing byte:
  then either the trim or the Z4c state after a restart on this mesh is not exact.
- **C** (Track C's table cluster, 10^6 particles, t = 0): M_psi at r = 50, 100, 200 equal to
  one another to 3e-4 and to the table's mass to 5e-4 (C reads 1 to 2e-4 with its shells);
  M_adm/(1 + M_psi/2r)^3 equal to M_psi to 1e-3; m_out equal to the sum over the particle
  file outside r to 1e-12 (zero if the cluster ends inside 25).

### Outcome of groups B, W, U, first run (03:20 PST), run core-20261202-111428-44b5130

- **U HOLDS**: a regular lattice deposits a uniform E inside |x| < 6 (339968 leaf cells of two
  levels): (max - min)/mean = 0 (cic), 1.7e-15 (tsc), 1.7e-15 (pcs) with shape, 0 with pcs
  uniform; mean 6.4e-5 = m/a^3.
- **B1**: M_psi and M_adm against 1 and (1 + 1/2r)^3, errors (M_adm; M_psi is 0.86 of it):
  8-point stencil, cell size 4: -9.6e-2, -7.6e-6, 5.1e-4 at r = 10, 20, 40 (the stencil of
  eight cells of size 4 reaches the puncture from r = 10); size 2: -7.0e-5, 6.8e-7, -2.2e-9;
  size 1: 5.9e-7, -2.4e-9, 2.9e-11. My bound "below 1e-6 at cell size 2" FAILED at r = 10
  (7.0e-5), held at 20 and 40; the fall per halving from 2 to 1 is 119, 285, 75: held (bound
  30). 4-point stencil: size 2: 9.7e-4, 1.9e-4, 4.1e-6; size 1: 2.0e-4, 3.3e-6, 2.5e-7: fall
  4.9, 57, 16 against my range 6 to 20: FAILED as a range (the errors change sign between
  radii; no clean order at two cell sizes). What stands: with the default stencil the error
  is below 1e-6 once the sphere is 10 cells from the puncture.
- **B2 HOLDS**: centre off the puncture by (3, 2, 1), cell size 1: error against the
  quadrature reference at r = 10: 3.2e-4 (4 points in theta), 9.5e-6 (6), 2.8e-6 (8), then
  the floor of the mesh, 0.7 to 2.6e-6 (12 to 24); at 24 points 1.2e-9 at r = 20 and 2.8e-11
  at r = 40.
- **B3 FAILED as written**: the continued run's file has the same header and nine records
  (cycles 0 to 8), the four records it kept are byte-identical, but the four it wrote
  (cycles 5 to 8) differ from the straight run's in the last digits (largest relative
  difference 8.3e-15). So the trim and the append work; either the Z4c state of this deck
  (outflow faces, no refinement) is not bit-exact after a restart, or my record depends on
  something a restart does not restore. Test that separates them, prediction B4 below.
- **W**: my test was wrong: `finder_polish.athinput` needs a particle file I did not make,
  so every run stopped after the finder's constructor (the line counts W_a 1, W_b 0, W_c 1
  were taken before the stop and agree with the prediction; W_d was refused by the parser:
  `num_horizons` is not in that deck; no restart file, so W_e to W_g did not run). The text
  holds no word of LOGKEYS. Group W rewritten on the puncture deck with a `<fastflow>` block.

### Prediction B4 and W again (03:22 PST)

- **B4**: the puncture deck with periodic faces (restarts are exact there, CLAUDE.md), straight
  to cycle 8 against continued from cycle 4: the two files byte-identical. Refuted by a
  differing byte: then my record depends on state a restart does not restore (and the
  difference of B3 is mine, not the Z4c state's).
- **W** as in entry 2, on the puncture deck: W_a 1, W_b 0, W_c 1, W_d (two horizons) 1,
  W_e (restart of W_a) 1, W_f (restart of W_b) 0, W_g (restart of W_a, both keys on the
  command line) 0 or 1 [TO VERIFY].

### Prediction RG (03:25 PST), byte regression

`analysis/release/regress_v04.py`, base `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`
(release core-v0.12), new `.work/build_cpu_acf/src/athena`, 2 workers. No regression deck
names `deposit_cap_spread` or `adm_mass_nrad`; the kernel of the deposit has one more
captured flag and three assignments to an array that the option alone reads; the finder's
warning goes to the log, which is compared by LOGKEYS lines only. Expect 75 of 75 items
identical, classes a, b, a+b and other empty. Refuted by any item in "other": then the
added statements changed the code the compiler makes for the old path (or the task-list
hook or the driver hook acts without the option).

## Entry 3, 2026-12-02 03:25 to 03:50 PST: outcomes of the regression and of the second test run

### Outcome RG (03:31 PST), run core-20261202-112132-473b42e

**RG HOLDS**: 75 of 75 items identical with release core-v0.12 (geo 2, boris 2, dep 1, east 12,
os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty,
verdict PASS. (Taken before the finder's warning was reworded below; rerun on the final
build: RG2.)

### Outcome S, K, A, B4, C, W (03:45 PST), run core-20261202-112116-314c2c7 (figures `fig_acf_trackA.png`, `fig_acf_trackA_deck.png`, `fig_acf_deposit.png`, `fig_acf_adm_mass.png` looked at)

- **S HOLDS** (S1 to S4): conservation identity at most 2.1e-14 with shape (cic 2.1e-14, tsc
  1.9e-14, pcs 1.4e-14) and 1.0 to 2.4e-13 with uniform; sums per root lattice cell of shape
  against uniform 2.0e-15, 3.5e-15, 4.8e-15 of the largest cell while the leaf values differ
  by 34, 24, 20 per cent of the largest; MeshBlocks of 8 against 16 cells: largest
  difference 3.0 to 3.3e-16 of the largest value (716 thousand cells identical in bits); no
  negative E. Threaded build (4 threads, pcs, shape) against the serial one: 6.0e-15.
- **K**: wall time per deposit and particle at 16^3 leaves per lattice cell, one core: cic
  0.50 ms with shape against 2.64 ms uniform (0.19), tsc 2.9 against 8.3 ms (0.35), pcs 8.5
  against 15.1 ms (0.57): the three ratios held (bounds 0.5, 0.7, 0.9). pcs with shape is
  3.2 times cic uniform; my range "5 to 40" FAILED low (it is cheaper than I wrote). The
  conservation identity in these runs: 2.0e-14 to 1.5e-13 with shape, 0.8 to 1.5e-12 uniform.
- **A** (Track A's deck, P0 data, t = 0, x line; rho_c = E chi^(-3/2)):
  A_cic_u: jumps 2.42 and 4.73 per cent at +-0.3125 and +-0.625, constant inside root cells
  to 5.9e-16: D1 of batch 52 reproduced: held. A_cic_s: 47 per cent above uniform at the
  planes of the cube faces (leaf-to-leaf jumps up to 48 per cent), E at the peak 0.156
  against 0.172: held, the option with cic is worse than today's rule, as the model said.
  A_tsc_s: jumps at the two root faces 2.38 and 1.95 per cent against 2.59 and 4.86 uniform
  (0.92 and 0.40): my bound 1/2 FAILED at +-0.3125; the largest leaf-to-leaf jump inside
  |x| < 1.25 is 2.4 per cent (range 1 to 10: held): kinks at the particle planes, no
  staircase (figure, middle). A_pcs_s: jumps 0.15 and 0.46 per cent against 2.47 and 4.80
  uniform (0.062 and 0.095; bound 1/5: held); largest leaf-to-leaf jump 1.04 per cent (my
  bound 1 per cent FAILED by 0.04), median 0.25 per cent; the curve is smooth (figure,
  right) and lies up to 4.1 per cent off the staircase. Conservation identity: shape 1.2 to
  2.7e-13; today's rule 7.8e-14 (cic), 2.1e-12 (tsc), 2.7e-12 (pcs): my bound 1e-12 FAILED
  for the two uniform variants of the release's own rule, not for the option. A_deck_pcs_s
  (the deck's two passes and compensation): jumps 0.15 and 0.46 per cent against 1.21 and
  2.30 of the deck (rho_c; the deck's E jumps are batch 52's 1.12 and 2.04), largest
  leaf-to-leaf step 1.03 per cent: my bound 0.5 FAILED: the filter over leaf cells does not
  touch a ripple that is several leaf cells wide. What stands for Track A: with pcs and the
  option the root-face steps fall by a factor 10 to 16 and what remains is a ripple of
  about 1 per cent of the size the model gives for one particle per root cell (eps^2/k).
- **B4 HOLDS**: with periodic faces the continued run's file is byte-identical to the
  straight run's; with outflow faces (B3 again) the four continued records differ by 8.3e-15:
  the difference is the Z4c state after a restart on outflow faces, not the record.
- **C HOLDS**: Track C's table cluster (M_ADM = 1 in the table's json, rest mass 1.0364,
  outermost particle at 19.25): M_psi = 0.99999999 at r = 25, 50, 100, 200 (1e-8, against
  the 1 to 2e-4 of C's offline shells); M_adm = 1.0612, 1.0303, 1.0151, 1.0075 = (1 +
  1/2r)^3 to 1e-8; m_out = 0 on the four spheres, as the particle file says. The particle
  column was therefore tested only at zero: C2 below.
- **W**: W_a 1, W_b 0, W_c 1, W_d 1, W_e 1, W_f 0 as predicted; W_g 1: a restart with both
  keys on the command line still warned, with the new values labelled as defaults (the
  command line changes the value of the stored line and leaves its comment). And the first
  run's deck (`finder_polish`) showed "ntheta = 16 (default 5)": there the problem
  generator had set 16 and 8, and my text called them defaults. Rule and text changed: the
  line is printed when a value is not the deck's AND the grid is below 17 and 16; it says
  "set by the code", not "default".
- **R**: not judged: my reader looked for the header of `nrpic.hst`, which a continued run
  does not write again. Reader corrected; rerun below.

### Predictions of the third run (03:50 PST)

- **R** as in entry 2 (rows after t = 2 identical as text).
- **W2** (new rule): W_a 1 (5 and 4), W_b 0, W_c 1 (17 from the deck, lmax 4 from the code),
  W_d 1, W_e 1, W_f 0, W_g 0 (17 and 16 on the command line of the restart).
- **C2**: a fifth sphere at r = 10 inside the cluster: m_out equals the sum of the particle
  file outside r = 10 to 1e-12 relative, and is between 0.05 and 0.9 of the rest mass.
- **P**: the puncture deck for 8 cycles with the step changed by one part in 1e12 either
  way: the last record differs from the unchanged run's by less than 1e-9 relative (this
  spread is what the card clause K3 is judged against).
- **RG2**: the byte regression on the final build: 75 of 75 identical.

## Entry 4, 2026-12-02 03:50 to 04:10 PST: third run, final regression, card check entered

### Outcome R, W2, C2, P (03:50 PST), run core-20261202-113643-d613eaa (figure `fig_acf_adm_mass.png` of the second run stands; no new figure needed for these four)

- **R HOLDS**: `deposit_adaptive`, pcs, shape: the 20 rows of `nrpic.hst` after the restart of
  t = 2 are identical as text to the straight run's; `NRPDEP01` is in the `.prt` file;
  conservation identity 2.7e-14.
- **W2 HOLDS**: W_a 1, W_b 0, W_c 1 ("ntheta = 17 (deck), lmax = 4 (set by the code)"), W_d 1,
  W_e 1, W_f 0, W_g 0; no line holds a word of LOGKEYS.
- **C2**: m_out at r = 10 inside Track C's cluster: 0.038309783184679 against 0.038309783184684
  from the particle file (1.4e-13 relative: held); my range for its size FAILED (3.7 per cent
  of the rest mass, not 5 to 90: the cluster is more concentrated than I assumed).
- **P HOLDS**: the puncture run with the step changed by 1e-12 either way: last record (cycle
  8) differs by 7.7e-14 and 7.6e-14 relative. B3 and B4 repeat (8.3e-15; byte-identical).

### Outcome RG2 (04:22 PST), run core-20261202-121135-156e029

**RG2 HOLDS**: the final processor build (the one published) against release core-v0.12: 75 of
75 items identical, classes a, b, a+b, other empty, verdict PASS. (The first attempt of this
run was refused by `nrpic-run` because the worktree held uncommitted files; nothing ran.)

### Prediction K (card check, one queue entry, list `analysis/tracks_acf/card.list`, about 0.1 card-hours; card against processor, the processor twins by `acf_card.py run`)

- **K1** `k1_dcs`, `k1_dcs_u` (flat metric, cap at the root level, pcs, 40 steps): on the card
  |int_E/sum_mW - 1| <= 1e-12 in every row; np, sum_m, sum_mW equal the processor rows to
  1e-12 relative. Refuted by an identity above 1e-10: then the atomic adds of the new
  branch lose or double weight.
- **K2** `k2_adp` (deposit_adaptive, pcs, shape): identity <= 1e-12; `k2_adp_B`, the card
  continuing the PROCESSOR's restart file of t = 2: np, sum_m, sum_mW, int_E equal the
  processor's straight rows to 1e-10 relative.
- **K3** `k3_adm` (puncture, 8 cycles): the record of cycle 0 equals the processor's to 1e-12
  relative; the record of cycle 8 differs by at most 10 times the spread of the two
  processor rounding realisations (7.7e-14 relative, run core-20261202-113643-d613eaa),
  decisions 0063 item 2 and 0068.
- **K4** `k4_fw`: one line "### WARNING fastflow" in the card log.
- **K5** `k5_*` (16^3 leaves per lattice cell, 2000 particles, 40 cycles): time of the deposit
  (run minus `k5_nodep`) with shape below uniform, for cic and for pcs. No bound on the
  ratio: reported.

### Entered and published (04:10 to 04:25 PST)

- Processor twins of the card list: run core-20261202-115215-6906bf3 (k1_dcs, k1_dcs_u, k2_adp,
  k2_adp_B, k3_adm, k4_fw: exit 0 each).
- Card check: queue entry **q0163** (`core-acf-card`, priority 2, batch, 0.25 card-hours asked),
  NOT RUN when this session ended. Judge it with
  `python3 tracks/core/analysis/tracks_acf/acf_card.py judge <card run dir>
  scratch/core/core-20261202-115215-6906bf3 --base scratch/core/core-20261202-113643-d613eaa/B_rst_A
  --plus .../B_cflp --minus .../B_cflm` (the judge was not run on a card directory: the names of
  the card logs are taken by glob; check K4 and K5 by hand if they come back empty).
- Executables: `scratch/core/exe/core_tracks-acf/` (athena_cpu, athena_gpu, COMMIT, SHA256SUMS,
  READY, examples/ with the decks and files of the card list).
- Disk: `tracks/core/disk/DISK-tracks-acf.md` (a file of its own so that the lead's `DISK.md` on
  `core/nrpic` merges without a conflict).

## Handoff (for a reader with no memory)

Done and tested on processors: (A) `<particles> deposit_cap_spread = shape`, (B) `<z4c>
adm_mass_*` with the file `<basename>.adm_mass.txt`, (C) the start-up warning of the finder.
Interface texts: `interfaces/deposit.md` section 8, `diagnostics.md` section 12,
`finder_stop.md` section 9; draft changelog `interfaces/CHANGELOG-tracks-acf-draft.md`.
Two findings against the source list: the spread by the shape is NOT continuous for the
cloud of two cells at Track A's particle numbers (sheets of 47 per cent; use pcs), and the
ADM surface integral of a puncture at finite radius is M (1 + M/2r)^3, not M (the second
column M_psi is what equals M).
Not done: the card check (q0163 pending); the Oppenheimer-Snyder run with the mass record
(T3 of the list); a coupled run with the spread beyond t = 0; eight particles per root cell;
several MPI ranks; the threaded executable is not published; no release file or merge into
`core/nrpic` (the lead's). Failed predictions are recorded in entries 1 to 4 (M2 one range, M3
undecided, B1 two bounds, B3, A three bounds, K one range, C2 one range, W first rule).
Cost of the session: processors only, at most 6 cores; no card time used.

## Entry 5, 2026-12-02 19:05 PST (release session of batch 72): the card check q0163 judged as written

q0163 (job 6110, COMPLETED; eleven cases rc=0) closed as run core-20261202-220625-763932d.
Judged with `acf_card.py judge` as entry 4 names it, the card directory seen through links so
that the closed run is not written (run core-20261203-030013-23ef39b); the judge prints the
maximum over np, sum_m, sum_mW together, so a second reader splits it by column and draws it
(run core-20261203-030149-8212848, `tracks/core/analysis/release_v13/acf_card_fig.py` on
`core/nrpic`; figure `fig_acf_card.png` looked at: the sum_m curve lies on the 1e-12 line in
all three cases, sum_mW at 6e-15, int_E at 1e-15 to 3e-13, np equal; the K3 points lie below
ten times the processor spread in every column).

- **K1 FAILED as written** in its second part: "np, sum_m, sum_mW equal the processor rows
  to 1e-12 relative": sum_m differs by 1.004e-12 in every row of k1_dcs, k1_dcs_u and k2_adp
  (card 4.000000000000000e+00, processor 4.000000000004016e+00 in the history files); np
  equal, sum_mW 6.4e-15. The first part holds: |int_E/sum_mW - 1| <= 2.2e-16 in every row
  (bound 1e-12; refutation at 1e-10 not met).
- K2 HELD: identity of k2_adp 2.2e-16; k2_adp_B (the card continuing the processor's restart
  file) against the processor's straight rows 1.0e-12 (bound 1e-10), identity 2.2e-16.
- K3 HELD: record of cycle 0 against the processor 1.9e-15 (bound 1e-12); last record at most
  0.46 of the processor rounding spread (bound 10).
- K4 HELD, by hand as entry 4 asks: the judge counts 2 lines because `athena.log` is a link to
  `athena.20261202-154620.log` and both are globbed; the log holds one line "### WARNING
  fastflow".
- K5 (reported, no bound): deposit time minus k5_nodep (0.043 s): cic 3.70 s uniform, 0.73 s
  shape; pcs 22.96 s uniform, 14.15 s shape; shape below uniform for both, as predicted.

Under decision 0063 item 2 the branch is HELD FOR RULING and left out of release core-v0.13,
with core/defects, which stands on it. No cause is named for the 1.004e-12: the column is the
sum of the 40000 particle masses, which this branch does not touch [JUDGEMENT: a summation
order; no run has tested it].
