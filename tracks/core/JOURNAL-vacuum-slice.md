# Journal of source item S2: the vacuum slice with the constraints

Owner core, branch `core/vacuum-slice` (worktree `wt/core-s2`), batch 77, 2026-12-05.
Task: `coord/PLAN-cluster-stochastic-inflation.md` section 5 item S2; decisions 0077 item 4,
0078 item 3, 0088 item 3. Clock times are from `date` (PST). Every number carries a run
id; a number marked [LOOK] was read before a registered run existed and is not quoted
anywhere else.

## Entry 0 (08:03 to 08:12): state

`git switch -c core/vacuum-slice origin/core/nrpic`, `git merge --no-edit origin/main`
(fast-forward to 9451d6dc6). Pause flag absent. Baseline processor build started
(`.work/build_cpu_vs`). Read: CLAUDE.md, charter to "Owners", plan section 5, decisions
0010, 0076 to 0078, 0088, `coord/INTERFACES/scalar_field_2.md`,
`athenak/src/scalar_field/scalar_field_slice.cpp`, `python/nrpic/sf_kick2.py`, Track E's
`future/sigw_prep/README.md` and its deck `sigw_largeNG_f6_n32.athinput` (copied with its
table and mode file into `tracks/core/analysis/vacuum_slice/inputs/`, sha256 of the table
equal to the blob on `origin/track/E-stoch-inf`).

What today's slice is (read from the source, [VERIFIED] at
`scalar_field_slice.cpp` lines 15 to 36 and `scalar_field_2.md` section 6 row 2): the
hypersurface of the longitudinal gauge at t*, conformally flat, At_ij = 0, with
delta K = 12 pi Pi_b delta phi for EVERY mode of the mode set. Its discrete linearised
constraints vanish to rounding for any pair (A, B) per mode (run
core-20261115-154907-eb68eaa: odd part of M_i 1.06e-15). So the metric part that belongs
to each field mode at first order is already built, for all modes, and the task's
premise "the slice violates the momentum constraint at first order" cannot be a
statement about t*: this is what test (a) must decide.

[LOOK] at Track E's records (runs E-20261202-192634-7ccfca8 and E-20261202-194934-2e3d68e,
`sigw.sf.con.hst` of `largeNG_f6_p` and `largeNG_f6_h_p`): at t = 0 the box mean of |M| is
6.2e-7 at amplitude 1 and 1.56e-7 at 1/2 (factor 4.0, second order; the signed mean of M_x
is -3.7e-7, a homogeneous part); at t = 0.49 it is 4.45e-6 and 2.22e-6 (factor 2.0, first
order) and then FALLS; the ratio <|M|/[M]> peaks at t = 2.5 because [M] falls faster
(1.3e-4 to 3.9e-6 as Pi_b falls from 2.2e-2 to 4.9e-4).

## Entry 1 (08:12): prediction of test (a), the cause, written before the runs

Three candidates. (S) a metric part or a coefficient missing in the slice: the part of M
odd in the amplitude is non-zero AT t*. (T) truncation during the evolution: the slice is
right; the evolution with second differences in the Ricci tensor and in the field's
Laplacian, and products of first differences in the mixed derivatives and in the
momentum constraint, does not keep the linear momentum constraint for modes whose
k dx is not small (1 - kappa^2/q^2 = 0.60 at k dx = 3 pi/4, 0.11 at pi/2, 2.5e-3 at
pi/4 for the stencils of nghost = 4; kappa and q^2 the symbols of the first and the
second difference). (N) a second-order part that the ratio hides because [M] is itself
second order near the end of ultra slow roll.

Mechanism of (T), derived before the run: in geodesic slicing the only Laplacian in
d_t M_i comes from d_t At_ij (the trace-free second derivatives of chi and gt in the
Ricci tensor, D2 on the diagonal and D1 D1 off it), and the Hamiltonian constraint that
removes it holds with D2. What is left is
d_t M_i ~ D1_i sum_{j != i} (D1_j^2 - D2_jj) (metric potential), so (T) predicts ZERO for
a wave vector along an axis and the largest values for oblique wave vectors of the top
shells.

PREDICTION (T holds):
- P-a1. At t* the odd part of M_i (half the difference of the +s and -s members) is
  rounding: its rms below 1e-9 of the rms of the largest linear term of M at both
  amplitudes. The even part scales as s^2 (factor 4.0 +- 0.1 from s = 1 to 1/2).
- P-a2. At the dumps t = 1.8 and 3.6 of Track E's members the odd part carries more than
  90 per cent of rms M at s = 1 and at s = 1/2 and scales as s (factor 2.00 +- 0.02).
- P-a3. Per shell at t = 1.8: more than 90 per cent of the power of the odd part of M lies
  in shells with |n| > 8 (k dx > pi/2 at 32 cells).
- P-a4. Direction: the odd part of M at wave vectors along an axis, relative to the
  largest term of M there, is below 1e-3 of the same ratio for oblique wave vectors of
  the same shells.
- P-a5. Mesh ladder at a FIXED band (|n| <= 6, no window, amplitude 1e-3 so that M is
  linear; 16, 32, 64 cells: k_max dx = 3 pi/4, 3 pi/8, 3 pi/16): the maximum over
  0.2 <= t <= 3 of <|M|>/<[M]> falls by more than 10 per doubling of the mesh (from the
  symbols: about 24 and 50 for the top shell). At 16 cells it is above 0.05.
REFUTED IF: the odd part at t* is above 1e-6 of the linear terms (then S: a defect of the
slice, and (b) has work to do at first order); or the even part carries more than half
of rms M at t = 1.8 (then N); or the ladder falls by less than 4 per doubling (then the
first-order part is not truncation: a coefficient of the evolution or of the linear
solution, to be found before any design).

Consequence if (T) holds, stated before the run: no initial slice removes the first-order
violation of the F6 form; it is the price of populating modes up to 3/4 of the Nyquist
wave number in a finite-difference evolution, and what a slice CAN remove is the part
present at t* (second order: the momentum density delta Pi d delta phi of the vacuum
modes, the homogeneous residual of the net momentum, and the Hamiltonian constraint).
