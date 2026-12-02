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
