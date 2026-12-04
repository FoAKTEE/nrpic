# Journal of the phase-A analysis code (DESIGN.md section 7.2)

Worktree `wt/pbh-analysis`, branch `delta/pbh-analysis` (from `delta/port` 8cb7350e3). Owner id of the
runs: orch (branch `delta/*`). Every test has its prediction and pass criterion here BEFORE it runs;
outcomes follow, failures included. Labels as in DESIGN.md.

## 2026-12-04 07:41 CST, entry 0: set-up and sources

- Modules in this directory: `compaction.py`, `ricci_compaction.py`, `peaks.py`, `threshold.py`,
  `make_shift.py`, `weights.py`, `abundance.py`; the test cases as functions in `cases.py` (the tests
  assert on them, `scripts/make_figures.py` draws the same numbers); tests in `tests/`.
  `onepatch_table.py` is another agent's and is not written here.
- Track E's code, copied through git (`git show <commit>:<path>`), never edited on its branch:
  source commit cd43d9e9d0267a36d8502e830c61795787618d5b of `origin/track/E-stoch-inf`; files under
  `track_e/` (`g3/zeta_table.py`, `g3/zeta_verify/scripts/{zv_lib,test_closed,analyse_pairs,compare_lead,
  large_amp}.py`, `langevin/sdn/*.py`), each with a three-line header naming its source, bytes below the
  header unchanged. The phase-A tests run on analytic fields and do not call them yet.
- Environment: `harness/bin/nrpic-env create --no-kokkos` in this worktree (Python 3.10.22, numpy 2.2.6,
  scipy 1.15.3, pytest 9.0.2). Nothing was computed on the login node; all runs are steps of the
  processor lane (`srun --jobid=$LANE_cpuint --overlap -c 16 --mem=30g`).
- Not used: any web source. Thresholds and the peak-density formula are from memory and labelled.

## 2026-12-04 07:41 CST, entry 1: independent check of (2.3), (2.6), (3.3) while implementing (by hand; numerical tests below)

**(2.3) holds.** Conformally flat slice gamma = a^2 e^{2 zeta} delta: R3 = -(2/a^2) e^{-2 zeta}
(2 zeta'' + 4 zeta'/r + zeta'^2) (the flat case of (2.2), R = -e^{-2Z}[4 lap Z + 2 |grad Z|^2]). With
R = a r e^{zeta}, dR = a e^{zeta}(1 + r zeta') dr: R3 R^2 dR/dr = -2a e^{zeta} r^2 (1 + r zeta')(2 zeta'' +
4 zeta'/r + zeta'^2), and d/dr[e^{zeta} r^2 zeta'(2 + r zeta')] expands to the same five terms
(4 r z' + 5 r^2 z'^2 + r^3 z'^3 + 2 r^2 z'' + 2 r^3 z' z''), so (f/2R) Int R3 R^2 dR = -f r zeta'(2 + r zeta')
= (2/3)[1 - (1 + r zeta')^2] at f = 2/3. Prefactor: dM = 4 pi rho_b Int delta R^2 dR with delta = f R3/(6 H^2)
and 4 pi rho_b = (3/2) H^2 gives (f/4) Int R3 R^2 dR; C = 2 dM/R. (2.4) follows with C_l = -(4/3) r zeta'.
Numerical check that can fail: T-a4 (the geometric integral of the finite-difference Ricci scalar against
the spectral C).

**(2.6) holds.** Angular mean of e^{ik.x} on a sphere is j0(kr); -(4/3) r d/dr j0(kr) = (4/3) kr j1(kr);
(3/r^3) Int_0^r (4/3) k r' j1(k r') r'^2 dr' = 4 (kr)^-3 [y^3 j2(y)]_0^{kr} = 4 j2(kr), by d/dy[y^3 j2] = y^3 j1.
Also G = (4/9) y^2 W_TH(y) with W_TH = 3 j1/y. A form used in the code and the tests: Cbar_l = 4 (volume
mean of zeta inside r minus its mean on the sphere). Numerical check that can fail: T-a3 (quadrature that
knows no Bessel function).

**(3.1), (3.2) hold.** With A = (a1 + i a2)/sqrt2, B = (b1 + i b2)/sqrt2 and c_n = Re X A + i Im X B:
Re c_n = (Re X a1 - Im X b2)/sqrt2, so Y(0) = L^(-3/2) Sum sqrt2 K [Re X a1 - Im X b2], variance
L^-3 Sum 2 K^2 |X|^2, and z -> z + s u_0 is A += s a_q, B += -i s b_q with Sum_H 2(a_q^2 + b_q^2) = 1.

**(3.3) holds, with two qualifications the design does not state.** The conditional replacement along
u_x has density q_x(z) = p(z) g(nu_x(z))/phi(nu_x(z)); the mixture over the N_x cell translates gives
p/q_mix = (3.3), and E_{q_0}[wF] = E_{q_mix}[wF] for translation-invariant F. But
E_{q_mix}[wF] = E_p[F 1{q_mix > 0}], so:
1. **E_q[w] = P_p(some x has nu_x in the support of g), not 1**, unless g > 0 everywhere. With strata
   alone ("g = Sum_s (n_s/n) U[nu_s, nu_s + 1]", section 3.3) the I0 test "sum of weights E_q[w] = 1"
   cannot hold; it holds exactly when a share of the members is unconditioned
   (g = Sum_s (n_s/n) U_s + (n_b/n) phi), and then the estimator is unbiased for every F (no truncation
   argument needed) with w <= n/n_b. `weights.TargetDensity` has that option (n_bulk).
2. The x of the mixture are the translates of the conditioning centre x_c by whole cells. With S6's
   default centre (the lower corner) these are cell CORNERS, not cell centres: the nu field for the
   weight must be synthesised at x_c + j h. `weights.nu_field` does that (index 0 is x_c).
3. The plain weight phi(nu_0)/g(nu_0) is unbiased only if g > 0 everywhere; with strata alone it is biased
   low (no member has its peak away from the centre) and its sample n_eff does not show it.

**(2.8), a convention to settle (K7).** (2.8) divides the PBH mass by the radiation energy of the box at
the REFERENCE time a_*; PBHs redshift as matter, so this is the fraction "scaled to a_*" as the text says.
The usual beta at formation of a peak re-entering at a_m is larger by a_m/a_* = k_* r_m e^{zeta_bar}
= sqrt(M_H(r_m)/M_H*). The conversion f_PBH = 3.8e8 beta (M/M_sun)^(-1/2) of section 2.6 is for beta at
formation; applied to (2.8) as written it is off by that factor per bin. `abundance.peak_contribution`
offers both; the default is (2.8) as written.

**delta_c(q), a stable form (still [TO VERIFY K5]).** From gamma(a, x) = x^a e^{-x} Sum_n x^n/(a..(a+n)) with
a = 5/2q, x = 1/q the powers of q cancel: delta_c(q) = (4/15) / Sum_{n>=0} Prod_{m=0..n} (5/2 + m q)^-1.
q -> 0: geometric series 2/3, delta_c = 2/5; q -> infinity: 2/5, delta_c = 2/3. So the limits of the formula
as printed are right; whether the formula is the published one is K5.

## 2026-12-04 07:41 CST, entry 2: predictions and pass criteria, written before any test has run

Copied from DESIGN.md 7.2 / 3.5 / 6.2 with their tolerances; what I add or sharpen is marked [mine].
Meshes 64^3 and 128^3; box side 1 (T-a1, 2, 4, 5) or 2 pi (T-a3, T-a6, I0).

- **T-a1** (design: zeta = mu exp(-r^2/2s^2) on 64^3, 128^3 periodic, s << L: C(r) against (2.3) analytic to
  1e-6 off-lattice-centre). Cases: (N, s) = (64, 4 cells), (64, 2 cells), (128, 8 cells), mu = 0.5, centre at
  N/2 + (0.37, -0.21, 0.13) cells, 61 radii in [0.25 s, 4 s]. Pass: max |C - C_exact| < 1e-6; [mine] the same
  bound for C_l, Cbar_l, zeta_bar differences, the non-linear volume average Cbar against direct quadrature,
  and the FFT maps at a lattice centre. Prediction: about 1e-13 for s >= 4 cells (the route is exact for a
  band-limited field); about 1e-8 at s = 2 cells (power beyond Nyquist of relative size e^-19.7 = 3e-9).
  Refuted by any error above 1e-6.
- **T-a2** (design: mu scanned through type II: C_l > 4/3 detected, C decreasing). Exact: max C_l = (8/3) mu/e
  at r = sqrt2 s, type II iff mu > e/2 = 1.3591. Pass [mine]: the flag (max C_l > 4/3) and the geometric
  flag (1 + r zeta' < 0 somewhere) equal the exact one for all 33 amplitudes in [0.2, 3] (two of them at
  1.3591 and 1.3592); C_l at r_shell within 1e-9 of exact; r_shell/s = sqrt2 within 1e-8; C(r_shell)
  increasing below e/2, decreasing above, never above 2/3; C_l increasing throughout.
- **T-a3** (design: single plane wave: kernels j0, G, Gbar to 1e-12). zeta = 0.7 cos(k.x + 0.4), n = (3,-2,5),
  32^3 and 64^3. Pass: maps at all centres and the profile at an off-lattice centre within 1e-12 of
  A cos(k.x_c + p) K(kr) with K from closed forms in sin and cos; [mine] the meaning of the kernels by
  quadrature without Bessel functions: angular mean within 1e-12 of j0, (3/r^3) Int C_l r^2 dr within 1e-12
  of Gbar, -(4/3) r d/dr of the angular mean within 1e-8 of G (finite difference); dC_l/dr, d2C_l/dr2 within
  1e-11, 1e-10 of closed forms.
- **Design arithmetic** [mine]: max of y j1 = 1.0631 at 2.744; (4/3 x that)^2 = 2.009; max of j2 at 3.342;
  183 patches at n_p = 4. Pass: to the digits quoted.
- **T-a4** (design: ricci_compaction equals compaction.py on T-a1 data to the stencil's order, 4th: ratio
  16 between meshes). Data: mu = 0.5, s = N/16 cells (same physical field on 64^3 and 128^3), the same
  physical off-lattice centre, radii r >= s up to 4 s. Pass: max |C_R - C_spectral| at 64^3 over that at
  128^3 between 12 and 20; [mine] the same for C_W (13.4), for the Ricci scalar itself against the exact
  one (general-metric route and the closed form (2.2)); errors at 128^3 below 1e-3; the two discretisations
  of (2.2) differ from each other at 4th order (ratio above 12). Prediction: ratios 15 to 16.5; error of C_R
  about 1e-3 at 64^3 and 6e-5 at 128^3 [ESTIMATE (h/s)^4 times a number below one]. Risk named now: the
  quintic spline onto the spheres or the radial Chebyshev quadrature could set a floor and spoil the ratio.
  Tensor diagnostic (13.4, no criterion): C_R - C and C_W - C with a TT wave of amplitude 0, 0.01, 0.02,
  0.04; expectation: both differences vanish at zero amplitude to the error above and grow with it.
- **T-a5** (design: two planted Gaussian peaks at known positions and scales recovered to 0.1 cell, 1 per
  cent in r_m). Peaks (mu, s, x) = (0.6, 2.5, (16.3, 20.7, 18.1)) and (0.45, 4.0, (44.6, 40.2, 47.9)) in cells
  of 64^3, doubled on 128^3; ladder 3 cells to L/4, ratio 1.1; candidates above 1e-3. The exact r_m is the
  maximum of the analytic Cbar_l of a Gaussian, r_m/s computed by root finding. Pass: exactly two accepted
  peaks; each within 0.1 cell and 1 per cent in r_m with the quadratic fit alone; [mine] after the polish on
  the exact Fourier sum 0.01 cell and 0.1 per cent, Cbar_l at the maximum within 1e-6 relative; r_shell =
  sqrt2 s within 1e-4; q within 1e-3 of the analytic q of the Gaussian; type I; q -> 1 at mu = 1e-4 within
  1e-3. Prediction: fit errors of order 0.01 cell and 0.1 to 0.5 per cent. Risk: spurious weak maxima of
  Cbar_l(x, r) off the peaks (the count of two then fails).
- **T-a6** (design: Gaussian random field: number density of maxima of Cbar_l above nu against the Bardeen
  et al. peak density within 3 s.e.). Field: Cbar_l(x; r_0) of a zeta with the idealised Case I shape
  (k^4 below n_p = 4, k^-1 above), r_0 = 3.342/k_p, band |n| <= 16, 48 realisations; maxima = strict maxima
  over 26 neighbours; heights in units of the exact sigma_0; moments from the discrete mode sum. The formula
  is from memory [BACKGROUND]; its integral over all heights must equal the closed-form total
  0.016 R_*^-3 (pass: 1e-6 relative, for gamma = 0.3, 0.6, 0.85). Pass [mine, sharpened]: on 128^3 (8 cells
  per shortest wavelength) the counts above nu = 1, 2, 3 within 3 s.e. (scatter over realisations) of
  the theory. Recorded without criterion: all maxima and nu = 0, and the same modes on 64^3 (4 cells per
  shortest wavelength), where I expect a deficit of a few per cent from the lattice (sanity bound 0.8 to 1.1).
  Refuted by a pull beyond 3 on the fine mesh.
- **T-a7** (design: delta_c(q) limits 0.4 and 2/3; published profiles later, K5). Pass: delta_c(1e-7) = 0.4
  and delta_c(1e9) = 2/3 within 1e-6; monotonic between; the series form equals the printed gamma-function
  form within 1e-10 for q in [0.05, 50]; C_l,c = 0.490, 0.667, 0.872, 0.912 for delta_c = 0.4, 0.5, 0.587, 0.6.
- **T-a8** (design: synthetic p_coll sigmoid: recovers Q(nu_c/sqrt(1 + w_c^2)) within errors; zero-event
  bound). nu_c = 8, w_c = 0.1, 0.2, 0.3; p_coll = Phi((nu - nu_c)/w_c) (the form for which the formula is
  exact); six strata [5, 11) x 32 members, weight phi/g. Pass: |estimate - exact| < 3 s.e. on one fixed
  seed per w_c; [mine] mean over 200 replicas within 3 standard errors of the mean of the exact value
  (unbiasedness, the sharper test); the strata's range holds the integrand (exact truncated/exact < 1e-6
  off); lowest stratum at w_c = 0.1 has no event and returns 3/32; (1 - 3/n)^n < 0.05. Recorded: coverage of
  3 s.e. over the replicas, scatter of log10, probit fit of (nu_c, w_c). Prediction: the per-seed s.e. is
  itself noisy because w falls by e^-8 across a stratum, so coverage of 3 s.e. may sit below 99.7 per cent
  (I expect 93 to 99); design's "error of log10 beta 0.1 to 0.15" is for 10 x 32 and w_c <= 0.2.
- **I0 / P-0** (design 3.5: Gaussian random fields with the model's spectrum on 64^3 and 128^3; collapse =
  Cbar_l > c; estimator (2.8)+(3.3) against E[number of cells with Cbar_l > c] = N_x Q(nu) at nu = 4 (also
  brute force), 6, 8; sum of weights E_q[w] = 1; pass: within 3 standard errors on all, n_eff/n > 0.2; the
  plain weight phi/g(nu_0) shown to fail by its variance. P-0: N_x Q(nu) at nu = 4, 6, 8 within 3 s.e. with
  320 fields; the plain weight's n_eff/n below 0.01; refuted by a bias beyond 3 s.e.)
  Set-up [mine; the real M1 spectrum does not exist yet (design step 3)]: idealised Case I shape, n_p = 4,
  n_max = N/4, complex shell factors with a shell-dependent phase so that both draws matter, r_0 = 3.342/k_p,
  shift table from `make_shift.py`, draws from numpy (the twin is checked separately for its mode set and
  unit variance), 320 members per ensemble, stratified standard errors. Ensembles:
  W: seven strata [3, 10) x 40 + 40 unconditioned; F4, F6, F8: one stratum [nu, nu+1) x 280 + 40
  unconditioned; S: five strata [5, 10) x 64, none unconditioned; B: 320 unconditioned (brute force).
  Criteria:
  1. W and F: estimate of N_x Q(nu) within 3 s.e. at nu = 4, 6, 8, both meshes. (Design, P-0.)
  2. W and F: mean weight within 3 s.e. of 1. (Design; holds only because of the unconditioned share, entry 1.)
  3. B: nu = 4 within 3 s.e.
  4. n_eff/n > 0.2: **predicted to FAIL as written for W** and to hold for F. Arithmetic done before the run:
     near threshold the count grows as (nu_t - nu)^1.5 and the weight falls as e^{-nu (nu_t - nu)}, so within
     the one stratum that carries the estimate n_eff/n_s is about (Gamma(5/2)/nu^2.5)^2/(Gamma(4)/(2nu)^4)
     = 0.59; over seven strata plus the unconditioned members that is 0.59 x 40/320 = 0.07. For F:
     0.59 x 280/320 = 0.5, minus scatter; I expect 0.2 to 0.5. The clause should read "n_eff over the members of
     the strata that carry the estimate".
  5. Plain weight: **P-0's clause "n_eff/n below 0.01" predicted to FAIL as written** at nu = 6, 8. With 40
     unconditioned members none holds a cell above 6 (expected number of such boxes about 1e-4), so the sample
     consists of the conditioned members alone, whose plain weights are as well behaved as the mixture's; the
     estimate is then E_p[F; peak through the centre], low by about the ratio of the correlation volume to
     the box (I expect a factor 30 to 1000), with an ordinary n_eff. The failure is a silent bias, which is
     worse than a large variance. Test: at nu = 6, 8 the plain estimate is off by more than 3 of its own s.e.,
     or below 0.1 of the truth, or has n_eff/n < 0.01.
  6. S: estimates at nu = 6, 8 within 3 s.e. (support [5, 10) holds every contributing box); mean weight
     far below 1 (< 0.5), equal to P(max nu_x >= 5), which for rare maxima is the expected number of maxima above
     5 in the box: ratio to the Bardeen et al. number for the nu field between 0.6 and 1.05 (the lattice at 4
     cells per shortest wavelength clips peak tops, so below 1; no sharper prediction).
  7. Shift algebra (I1 in miniature, 32^3 and 64^3): (3.2) applied to the draws equals nu + s kappa to 1e-12; the
     host sum equals the FFT at the centre to 1e-12; the constrained member has nu = nu_t to 1e-12; mode set
     equals `python/nrpic/scalar_field.py mode_set`; twin draws have unit variance within 5 per cent.
  The pytest suite marks 4 (W) and 5 (as written) as expected failures; whatever happens is recorded here.

## 2026-12-04 07:44 CST, entry 3: first (unregistered) pass of T-a1 to T-a3, T-a7, T-a8; T-a8 FAILS at w_c = 0.3; a variant, predicted before it runs

Iteration run on the lane (step of job 24974003, cache `scratch/orch/tmp/pbh-analysis/it1`; not registered,
numbers are re-made by the registered suite). T-a1, T-a2, T-a3, design arithmetic, T-a7: all pass.
**T-a8 as written fails**: at w_c = 0.3 the fixed-seed estimate is 1.89e-15 +- 0.97e-15 against the exact
9.11e-15, a pull of -7.5 (w_c = 0.1: -1.3; 0.2: -2.6). Over 200 replicas the estimator IS unbiased (mean/exact
1.000 +- 0.030, 0.94 +- 0.07, 0.97 +- 0.11 for w_c = 0.1, 0.2, 0.3), so the bookkeeping of `abundance.py` holds;
what fails is the ERROR BAR: the 3 s.e. interval covers the truth in 91.5, 79.5 and 53.5 per cent of the
replicas, the scatter of log10 beta is 0.19, 0.33, 0.48 dex, the median estimate is 0.92, 0.69, 0.41 of the
truth, and n_eff is 4 to 5 members of 192. My prediction of 93 to 99 per cent coverage is refuted, and so is
the design's estimate "0.1 to 0.15 in log10 beta with 10 x 32 and w_c <= 0.2" (3.3) for this allocation.
Reading (not yet tested by a run in which it could fail): two effects. (a) Within a unit stratum the weight
phi/g falls by e^-nu = e^-8, so a stratum is worth about 1/nu of its members. (b) The integrand phi p_coll
peaks at nu* where p_coll is small (0.21, 0.062, 0.014: table of 3.3), so the estimate hangs on rare
collapses of heavy members; the sample s.e. is blind to events it did not see. The test stays as written
(it fails for w_c = 0.3) and is split per w_c so that the three outcomes show separately.

Variant, as a measurement with its prediction now (`cases.ta8v`): strata of width 0.25 on [6.5, 9.5) (12
strata), 16 members each (192, the same budget) and 64 each (768); 200 replicas. Prediction: (a) is cured, so
at w_c = 0.1 coverage of 3 s.e. rises above 0.95 with 192 members; (b) is not: at w_c = 0.3 coverage stays below
0.9 with 192 members (12 x 16 x 0.014 is a few events near nu*) and improves with 768; log10 scatter at
w_c = 0.2 with 768 members below 0.15. Refuted if narrowing the strata does not improve coverage at
w_c = 0.1, or if w_c = 0.3 is already fine with 192.

## 2026-12-04 07:51 CST, entry 4: first (unregistered) pass of T-a4 to T-a6, the T-a8 variant and I0; three clauses fail; an explanation with its own test

Iteration steps of lane job 24974003 (cache `scratch/orch/tmp/pbh-analysis/it1`; the registered suite re-makes
every number). Outcomes against entry 2:

- T-a4 passes: error ratios 64^3/128^3 of 15.7 (C_R), 16.2 (C_W), 13.9 (Ricci scalar, general route), 15.4
  (closed form (2.2)); errors at 128^3: 6.0e-5 (C_R), 2.1e-5 (C_W). The spline and the radial quadrature set no
  floor. Tensor diagnostic: C_R - C at r = sqrt2 s does not move with the TT amplitude at the 1e-4 level;
  C_W - C grows as the SQUARE of the amplitude (2.4e-5, 9.8e-5, 3.9e-4 at 0.01, 0.02, 0.04, after the zero-amplitude
  value is subtracted): no linear response to a TT wave, as symmetry suggests. Not a criterion.
- T-a5 passes: two peaks, none spurious; fit alone 0.002 to 0.004 cell and 0.02 to 0.3 per cent in r_m;
  polished 1e-6 cell, 1e-8 in r_m; q = 2.2975, 1.7916 (exact the same to 5 digits); q -> 1.0001 at mu = 1e-4.
- T-a6 passes on 128^3: pulls -1.2, -0.6, -2.3 at nu = 1, 2, 3 (counts 165.1, 72.5, 10.8 per box against 167.0,
  73.0, 11.9). The differential formula integrates to the closed-form total to 1e-6. **On 64^3 (4 cells per
  shortest wavelength, the ratio of the production decks, n_max = N/4) the lattice loses 8 to 16 per cent of
  the maxima** (pulls -12, -6.6, -4.1; all maxima: -12 per cent): more than the "few per cent" I expected.
  The sanity bound held. Consequence for production: a threshold must never be applied to lattice values of
  Cbar_l; the sub-cell polish recovers the height (T-a5), but a candidate must first exist as a lattice maximum.
- T-a8 variant (prediction of entry 3): see the registered numbers below (entry 5).
- I0, criterion 1 (unbiased): holds on both meshes. 128^3, W: pulls -0.88, -0.15, +0.96 at nu = 4, 6, 8 (estimate
  1.54e-9 +- 0.24e-9 against 1.305e-9 at nu = 8); F4, F6, F8: -0.83, -1.40, -0.08. 64^3: F4 -2.56, others below 1.
  Criterion 3 (brute force, nu = 4): +0.22 and +0.77.
- Criterion 4: as predicted. W: n_eff/n = 0.22, 0.095, 0.080 at 128^3 (I wrote 0.07); F: 0.67, 0.39, 0.31.
- Criterion 5: as predicted in kind, stronger in size: the plain weight's n_eff/n is 0.013 to 0.045 at nu = 6, 8
  (not below 0.01), and its estimate is 1.6e-4 and 5.0e-5 of the truth (I wrote a factor 30 to 1000; it is
  6e3 to 2e4), with a small error bar: a silent bias.
- **Criterion 2 FAILS as written for F6** (both meshes): mean weight 1.0000549 +- 0.0000099 (64^3) and
  1.0000421 +- 0.0000078 (128^3), 5 nominal standard errors from 1. W holds (1.037 +- 0.046).
- **Criterion 6 FAILS as written at 128^3**: mean weight of S 0.0068 +- 0.0020 against 0.0132 expected maxima
  above 5 (ratio 0.52, below my bound 0.6); 64^3: 0.0108 +- 0.0061 against 0.0113. Estimates at nu = 6, 8 hold.
- **Criterion 7 FAILS as written at 32^3**: the twin's cross-correlation |<A B*>| is 0.065 with 1054 modes
  (standard error 0.031); my 5 per cent bound ignored the sample size. Restated as 4/sqrt(M) (a mistake of the
  criterion, not of the twin; at 64^3: 0.014 with 8538 modes). The algebra clauses hold at 2e-15.

Reading of the two failures of the weight sum, and a test in which it can fail. In F6 every unconditioned
member has weight exactly n/n_b = 8 unless its box holds a cell in [6, 7); none of the 40 does, so their
share is exactly 1 with zero sample variance, and the conditioned members add their own share on top. E[w] = 1
is restored by unconditioned boxes that reach the stratum, with probability of order 1e-4 each: the sample
error bar cannot see them. So the conditioned members' share of the weight sum should equal
P_p(the box reaches the stratum), which for a rare level is the expected number of LATTICE maxima above its
lower edge. T-a6 says the lattice clips peak tops; estimate (`peaks.lattice_clip_dnu`): the largest lattice
value sits below the top by dnu = gamma^2 nu/(8 R_*^2) (R_* in cells) on average, so the level is effectively
nu + dnu. Predictions (`test_i0_weight_sum_is_reach_probability`), fixed now:
(a) F6 and F8: the conditioned share (5.5e-5 and 4.2e-5 measured for F6) equals the Bardeen et al. number of
maxima above nu + dnu in the box within 3 s.e. plus 25 per cent (the clipping estimate is crude);
(b) a new ensemble `i0_reach`: eight strata of width 0.25 on [5, 7), 40 members each, no unconditioned
member (narrow strata so that the error bar is honest): mean weight equals the same number for nu = 5 within
3 s.e. plus 25 per cent, on both meshes; its estimate at nu = 6 within 3 s.e.
If these hold, "E_q[w] = 1" is replaced by "the weight sum equals the reach probability", which is a sharper
test of the weights than the design's and uses the peaks module as the independent side. The as-written
tests stay in the suite and fail there.

## 2026-12-04 08:02 CST, entry 5: the registered suite, run orch-20261204-135344-db43c2e; figures looked at

Run `orch-20261204-135344-db43c2e` (scouting, G0, 16 cores, code at db43c2e4d, 364 s; command
`bash tracks/orch/delta/pbh/analysis/scripts/run_suite.sh '$NRPIC_RUN_DIR'`; output
`scratch/orch/orch-20261204-135344-db43c2e/`: `pytest.log`, `junit.xml`, `numbers.txt`, `cases/`, `fig/`;
copies of the six PNG, of `numbers.txt` and of `pytest.log` in `fig/` here). pytest: **38 passed, 4 failed,
4 expected failures**. Every number of entries 3 and 4 was reproduced to the digit (fixed seeds).

| Test | Outcome | Numbers |
|---|---|---|
| T-a1 | holds | max error of C: 1.9e-16 (64^3, s = 4), 6.6e-10 (64^3, s = 2), 2.2e-16 (128^3, s = 8); non-linear Cbar 0.304050 against quadrature to 1e-16 (2e-11 at s = 2); maps 1e-15 |
| T-a2 | holds | flags right at all 33 amplitudes incl. 1.3591 / 1.3592; C_l to 1e-9; C rises to 2/3 then falls |
| T-a3 | holds | maps 1e-14, profile 3e-15; quadrature: j0 4e-15, Gbar 5e-15, G 5e-11 |
| design arithmetic | holds | 2.74371, 1.0631, 2.0092, 3.34209, 183.5 |
| T-a4 | holds | ratios 15.7 (C_R), 16.2 (C_W), 13.9 and 15.4 (Ricci, two routes); 6.0e-5 and 2.1e-5 at 128^3 |
| T-a5 | holds | 2 peaks; fit: <= 0.004 cell, <= 0.31 per cent; polish: 1e-6 cell, 1e-8; q exact to 5 digits |
| T-a6 | holds on 128^3 | pulls -1.24, -0.60, -2.31 (nu = 1, 2, 3); 64^3: deficit 10, 8, 16 per cent (recorded) |
| T-a7 | holds | 0.4 and 2/3 to 1e-6; series = gamma form to 1e-10; delta_c(1) = 0.4892 [TO VERIFY K5] |
| T-a8, one seed | **fails at w_c = 0.3** (pull -7.5); holds at 0.1 (-1.3), 0.2 (-2.6) | entry 3 |
| T-a8, unbiased over 200 replicas | holds | mean/exact within 3 s.e.m. at all three w_c |
| T-a8 zero-event bound | holds | 3/32 returned for the empty strata |
| I0 unbiased (crit. 1), brute force (3) | holds | entry 4 |
| I0 weight sum = 1 (crit. 2) | **fails as written for F6** on both meshes | 1.0000549 +- 0.0000099; 1.0000421 +- 0.0000078 |
| I0 n_eff (crit. 4) | W fails as predicted (0.08 to 0.22), F holds (0.29 to 0.67) | expected failure |
| I0 plain weight (crit. 5) | fails by bias as predicted (5e-5 to 1.6e-4 of the truth at nu = 6, 8; n_eff/n 0.013 to 0.045, not < 0.01) | expected failure of P-0's clause |
| I0 strata alone (crit. 6) | estimates hold; **ratio bound fails at 128^3** (0.52 +- 0.15) | entry 4 |
| I0 shift algebra (crit. 7) | holds at 2e-15; twin statistics hold with the restated 4/sqrt(M) bound | entry 4 |
| weight sum = reach probability (entry 4) | **holds** | below |

Outcome of the two predictions made after the first pass:
- Entry 4 (reach probability): holds. `i0_reach`: mean weight 0.0090 +- 0.0025 (64^3) and 0.0121 +- 0.0044
  (128^3) against 0.0092 and 0.0125 expected lattice maxima above 5 (0.0113 and 0.0132 without the clipping);
  its estimate at nu = 6: pulls -1.5 and -0.7. Conditioned share of F6: 5.5e-5 +- 1.0e-5 and 4.2e-5 +- 0.8e-5
  against 5.0e-5 and 7.1e-5; of F8: 5.8e-11 +- 0.9e-11 and 6.7e-11 +- 1.5e-11 against 5.8e-11 and 9.9e-11. All
  inside "3 s.e. plus 25 per cent"; the 128^3 values sit low by 30 to 40 per cent, at the edge. So the weight sum
  measures P_p(box reaches the support), and criterion 6's failure at 128^3 was its own heavy-weighted error
  bar (unit strata), not the weights.
- Entry 3 (T-a8 variant): partly refuted. Strata of width 0.25 with the same 192 members raise the coverage
  of 3 s.e. only from 0.915, 0.795, 0.535 to 0.93, 0.83, 0.625 (I predicted above 0.95 at w_c = 0.1): the
  fall of the weight inside a stratum is the minor effect. With 768 members: 0.97, 0.925, 0.78 and a scatter of
  0.066, 0.12, 0.25 dex (0.14, 0.22, 0.37 with 192). The rare heavy collapses near nu* dominate, as the table of
  section 3.3 says they would (5, 16, 70 members per event).

Figures (Read as PNG, run directory `fig/`):
- `fig_compaction.png`: lattice points of C, C_l, Cbar_l lie on the exact curves; the error panel shows the
  round-off floor at s = 4 cells and a flat 1e-9 at s = 2 cells, three decades under the criterion; the scan
  shows C_l straight through 4/3 at mu = e/2 while C turns over at 2/3 and goes negative near mu = 3; the three
  kernels lie on their closed forms over two periods. (The legend of the first panel overlaps the curves.)
- `fig_ricci_compaction.png`: C_R and C_W on the exact curve; the 128^3 errors times 16 fall on the 64^3
  errors over the whole radial range, for both forms (fourth order everywhere, not only in the maximum);
  C_W is the more accurate at large r. Tensor panel: C_R flat, C_W rising with slope 2 in the log.
- `fig_peaks.png`: 128^3 counts on the Bardeen et al. curve; 64^3 counts 8 to 16 per cent under it at every nu.
- `fig_threshold.png`: a monotonic sigmoid in log q between 2/5 and 2/3, half way near q = 2.
- `fig_weights.png`: mixture estimates scatter about 1 inside their bars at nu = 4, 6, 8; plain weight at 1e-3
  to 5e-5; the mixture weights of the conditioned members run one to two decades under the bound
  N_x phi/g and fall by 20 decades from nu_t = 3 to 10. (The third panel's title is cut at the edge.)
- `fig_abundance.png`: the sampled p_coll points follow the three sigmoids; the replica histograms are skewed
  to low estimates, most at w_c = 0.3 (mode near -0.5 dex, tail to +0.8); the coverage panel shows all three
  allocations below the nominal 0.997.

What this changes for the design (for the orchestrator; nothing in DESIGN.md was edited):
1. I0's "sum of weights = 1" should read "the weight sum equals P_p(the box reaches the support of g)", or g
   should carry an unconditioned share; the n_eff clause should count the members of the carrying strata;
   P-0's clause on the plain weight should read "biased low by orders of magnitude", since its n_eff looks fine.
2. The member counts of P1 and X1 (12 strata x 16 or 32, unit width) do not give an honest error bar if
   w_c is 0.2 or more: the standard error and the bootstrap both miss the unseen heavy events. Remedies to
   test before P1 (none tested here): allocate members in proportion to phi(nu) p_coll(nu) once the pilot has
   a first p_coll; quote the model-assisted number Int phi p_coll(fit) beside the direct sum; set the lower
   strata by the rule-of-three bound times their weight (`abundance.beta_upper_zero`).
3. Peak finding at the production ratio n_max = N/4 loses about 10 per cent of the lattice maxima of Cbar_l and
   clips heights by dnu about gamma^2 nu/(8 R_*^2): never threshold lattice values; use the polished maximum.
4. (2.8) against the f_PBH conversion (entry 1); the lattice of the translation mixture (entry 1).

## 2026-12-04 08:14 CST, entry 6: allocation study (orchestrator's task after phase A): the scheme and its predictions, before any run

Task (orchestrator, journal entry 22 of `tracks/orch/delta/JOURNAL.md`; `delta/port` merged at 7b6d96450):
a strata layout and member count with +-3 s.e. coverage of at least 95 per cent over 200 replicas at
w_c = 0.1, 0.2, 0.3 on the T-a8 sigmoid and the I0 set-up, or another interval that reaches it; member counts
per amplitude; what changes in DESIGN 6.1.

Scheme (`allocation.py`; reasons in its header): (1) tail strata of width 0.25 on [5, 11) plus [11, inf), the
target nu_t drawn from the Gaussian tail INSIDE each stratum, so that g/phi is constant on a stratum and a
single patch has one weight per stratum (beta = Sum_s P_s k_s/n_s, a sum of binomials); (2) members steered by
Neyman allocation n_s ~ P_s sqrt(p_s(1 - p_s)) on a probit fit of the members so far (2 scouting members per
stratum, then batches of 48, refit each batch, width inflated by 1.5 with a floor of 0.15 for the allocation
only); (3) four intervals compared: plain +-3 s.e.; log-normal; "Jeffreys" (Beta(k + 1/2, n - k + 1/2) per
stratum, no model); "anchored" (Beta with one pseudo-observation at the fitted probability of the stratum,
event sizes resampled, 99.73 per cent central range). The estimator is always the direct sum.

Arithmetic done by hand before the run (no machine): with the sigmoid known the best possible relative
variance is R/n, R = (Int phi sqrt(p(1 - p)))^2/beta^2. In the variable t = (nu - nu_c)/w_c with a = nu_c w_c the
integrand of the numerator peaks near t = -a/(w_c^2 + 1/2), where sqrt(p) is about e^(-t^2/4): members must sit
where p_coll is 1e-2 to 1e-4 at w_c = 0.3. My estimate: **R about 5, 30, 150 at w_c = 0.1, 0.2, 0.3, within a
factor 2** [ESTIMATE, asymptotics pushed outside their range]; a standard error of 0.15 dex (design P-4) needs
n = R/0.119, about 40, 250, 1300 members per amplitude, more with the inflated allocation.

Predictions (tests in `tests/test_allocation.py`; cases `alloc_oracle`, `alloc_sigmoid`, `alloc_lattice`):
- **A-1 (oracle).** R as above; equal filling of the same strata costs more than 3 times the Neyman R.
- **A-2 (unbiased).** Adaptive allocation does not bias the direct sum: mean over 200 replicas within
  3 s.e.m. + 2 per cent of the exact value at every (w_c, n) of n = 192, 384, 768, 1536. Refuted by a larger
  offset (adaptive stopping bias).
- **A-3 (plain s.e.).** The plain +-3 s.e. interval does NOT reach 95 per cent at w_c = 0.3 for n <= 384 even
  with this layout (strata without an event still carry zero variance); it may at w_c = 0.1.
- **A-4 (Jeffreys).** Covers (>= 95 per cent) but is useless: the scouting members of the low strata, where
  P_s is 1e7 times beta, make the upper end many decades wide.
- **A-5 (anchored, the candidate).** Coverage >= 95 per cent of 200 replicas at every (w_c, n) above; misses
  split on both sides; median width shrinking as n^-1/2.
- **A-6 (precision).** Scatter of log10 beta <= 0.15 dex at n = 192 (w_c = 0.1), 384 (0.2), 1536 (0.3); at
  w_c = 0.3 with 384 members I expect about 0.3 dex. These three counts are the "recommended" ones the test
  `test_sigmoid_coverage_anchored` judges; they may be revised ONCE after this scan, in entry 7, before the
  lattice run.
- The lattice part (I0 set-up, mixture weight, 64^3) gets its prediction in entry 7, after the scan fixes n.
What would send me back: A-5 refuted (then the interval is not honest and the scheme is not ready), or A-2
refuted.

## 2026-12-04 08:22 CST, entry 7: outcome of the first scan (scheme of entry 6 REJECTED); revised scheme and its predictions, before its run

Iteration step of lane job 24976152 (cache `scratch/orch/tmp/pbh-analysis/al1`, not registered; 94 s).
- **A-1: my estimate of R refuted at w_c = 0.3.** Exact Neyman factors on the strata of entry 6: R = 4.9, 52.6,
  652 at w_c = 0.1, 0.2, 0.3 (I wrote 5, 30, 150 within a factor 2); 1.8 at 0.05, 6851 at 0.4. Equal filling: 54,
  322, 2828 (4 to 11 times worse; that clause holds). A standard error of 0.15 dex with the ideal
  allocation therefore needs 41, 441, 5470 members per amplitude. **The model-free direct sum is unaffordable
  at w_c = 0.3 whatever the allocation**: this is a property of the estimand (the integrand phi p_coll lives where
  p_coll is 1e-2 to 1e-4), not of the layout.
- Inflating the width of the allocation by 1.5 was a mistake: the factor becomes 8.4, 280, 9187.
- A-2 refuted: mean/exact = 1.42 +- 0.10, 1.39 +- 0.10, 1.39 +- 0.09, 1.84 +- 0.27 at w_c = 0.2 (n = 192 to 1536),
  1.68 +- 0.17 at w_c = 0.3, n = 1536; medians 1.02 to 1.08 (0.2) and 0.50 to 0.86 (0.3); realised
  n var/beta^2 of 420 to 22000. The mean is carried by rare giant events: a collapse of a member in a low
  stratum, where P_s/n_s is tens to thousands of beta. Whether part of the excess is a bias of the adaptive
  steering this run cannot say (the distribution is too heavy-tailed for 200 replicas).
- A-3 holds: plain +-3 s.e. covers 0.54, 0.58, 0.70, 0.79 at w_c = 0.3 and 0.90 to 0.96 at 0.2; 0.99 to 1.0 at 0.1.
- A-4 refuted in its first half: the Jeffreys interval covers in 0 per cent of replicas (its LOWER end, the
  0.135 per cent quantile, lies above the truth because every empty low stratum adds P_s x 0.5/(n_s + 1)); it is
  2.4 to 2.9 dex wide. Useless, as predicted, but not conservative.
- A-5 refuted at w_c = 0.3: anchored coverage 0.915, 0.94, 0.935, 0.955 (n = 192 to 1536); holds at 0.1 (0.995 to
  1.0) and 0.2 (0.955 to 0.99). Widths 0.2 to 0.6 dex (0.1), 0.9 to 1.1 (0.2), 1.7 to 2.0 (0.3).
- A-6: 0.134 dex at (0.1, 192) holds; (0.2, 384) 0.28 and (0.3, 1536) 0.46 fail.

Revision (the one allowed by entry 6). The strata far below nu* cannot be sampled honestly by anybody: there
P_s is 1e3 to 1e7 times beta and p_coll is below 1e-4. So:
- **Direct above, model below.** The strata that together hold at most tau = 5 per cent of the FITTED sum get
  no members beyond the two scouting ones; their share is taken from the fitted sigmoid and quoted beside the
  direct sum of the strata above (`allocation.hybrid`). tau = 0 is the model-free estimator, tau = 1 the pure fit.
  The model dependence is bounded by tau times the factor by which the true low tail of p_coll differs from
  the probit one.
- No inflation of the width (floor 0.05). Everything else as entry 6.
- Recommended count, by a rule fixed now (`cases.alloc_recommended`): the smallest n of 192, 384, 768, 1536 with
  n >= 2 R_tau/0.119, R_tau the exact Neyman factor of the direct part at tau = 5 per cent (the factor 2 for
  the adaptive steering and the scouting members); if 1536 is not enough the width is declared beyond the bound.
Predictions for the revised scheme:
- **B-1.** R_tau at tau = 5 per cent is below a third of the model-free R at w_c = 0.2 and 0.3 (no number: I got
  the last one wrong by 4).
- **B-2.** Mean over 200 replicas within 3 s.e.m. + 2 per cent of the exact beta at every (w_c, n). Refuted ->
  the steering or the model share biases the estimate.
- **B-3.** Anchored coverage >= 95 per cent at every (w_c, n) of the grid; plain +-3 s.e. still below 95 per cent
  at w_c = 0.3.
- **B-4.** At the recommended count the scatter of log10 beta is <= 0.15 dex.
- **B-5 (lattice, I0 set-up at 64^3, mixture weight, tail strata from the oracle nu_lo, fixed Neyman allocation
  for the true sigmoid, recommended count, 200 replicas, w_c = 0.1 and 0.2; functional = cells above
  max(nu_c + w_c eps, nu_lo) with one normal eps per member, exact by quadrature).** Mean within 3 s.e.m. + 2
  per cent; anchored coverage >= 95 per cent; mean weight of the order of the reach probability N_x Q(nu_lo)
  (within a factor 2: maxima, not cells, set it). The scatter is expected LARGER than in the single patch
  (the mixture weight varies with the number of cells in the top stratum); no number predicted.

## 2026-12-04 08:29 CST, entry 8: outcome of the second scan (single patch); the coordinator's point on the support; prediction for the identity check

Iteration step of lane job 24976152 (cache `scratch/orch/tmp/pbh-analysis/al2`, not registered; 41 s). The
lattice step (B-5) was still running when this was written and is NOT judged here.
- **B-1 holds at w_c = 0.3, refuted at 0.2.** Exact Neyman factor of the direct part at tau = 5 per cent:
  R = 2.6, 28.3, 205 at w_c = 0.1, 0.2, 0.3 (model-free 4.9, 52.6, 652): a third at 0.3, 0.54 at 0.2. At
  tau = 10 per cent: 2.6, 8.3, 66.5. The steps are coarse because the strata are 0.25 wide (the share below
  nu_lo is the largest whole number of strata under tau; realised mean model share 1.1 to 4.2 per cent).
  Truncation edge nu_lo = 7.75, 7.25, 6.75, where p_coll is 9e-2, 9e-4, 8.5e-5.
- **B-2 refuted in one of twelve cells.** mean/exact: w_c = 0.1: 1.018 +- 0.010, 1.014 +- 0.007, 0.999 +-
  0.005, 0.998 +- 0.003 (n = 192, 384, 768, 1536); 0.2: 1.127 +- 0.057, 1.034 +- 0.026, 1.010 +- 0.016, 0.999 +-
  0.010; 0.3: 1.322 +- 0.132, **1.530 +- 0.129 (fails, 4.1 s.e.m.)**, 1.148 +- 0.052, 1.091 +- 0.033. All eight
  cells at w_c >= 0.2 with n <= 768, and both at 0.3 with n >= 768, lie ABOVE 1 while the medians lie below
  (0.79 to 0.98): the distribution is skewed by rare large events and its sample mean over 200 replicas is
  not normal, so I cannot tell a bias of the adaptive steering from the skewness. Stated as open; the
  registered run repeats it with the same seeds (it will reproduce, not resolve). [JUDGEMENT: a steering bias
  would not vanish as n grows at fixed batch size as cleanly as the 0.1 and 0.2 rows do.]
- **B-3 refuted in three cells.** Anchored coverage: 0.1: 1.0, 1.0, 1.0, 0.995; 0.2: **0.935**, 0.985, 0.995,
  0.99; 0.3: **0.865, 0.94**, 0.98, 0.97. Plain +-3 s.e.: 0.1: 0.99 to 1.0; 0.2: 0.915, 0.97, 0.99, 0.99; 0.3:
  0.74, 0.885, 0.93, 0.94 (below 95 per cent at every n, as predicted). Log-normal: 0.94, 0.985, 0.99, 1.0
  (0.2); 0.85, 0.965, 0.975, 0.97 (0.3). Jeffreys now 0.945 to 1.0 at 0.2 and 0.74 to 0.92 at 0.3.
  With 200 replicas a coverage near 0.95 has a binomial error of 0.015: 0.94 and 0.965 are not distinguished.
  All misses of the anchored interval but one are intervals lying BELOW the truth.
- **B-4 holds where the rule gives a count.** Rule: 44 members needed at 0.1 -> 192: 0.062 dex; 476 at 0.2 ->
  768: 0.087 dex, coverage 0.995; 3441 at 0.3 -> beyond the grid (skipped as outside the bound). For the
  record at 0.3: 1536 members give 0.152 dex and coverage 0.97, 768 give 0.19 dex and 0.98.
- Scatter (dex) over the grid: 0.1: 0.062, 0.044, 0.028, 0.019; 0.2: 0.188, 0.118, 0.087, 0.058; 0.3: 0.383,
  0.321, 0.192, 0.152. Realised n var/beta^2: 3 to 4 (0.1), 29 to 125 (0.2), 330 to 1270 (0.3), i.e. 1.1 to 6
  times the ideal R: the adaptive steering costs more than the factor 2 I allowed when n is small.

Coordinator's message (independent check merged, `delta/port` 870570d1f merged here as 7cb9629a3; note
`checks/CHECK-2.3-2.6-3.3.md`; DESIGN section 14): beta is unbiased only if p_coll(nu_lo) = 0 at the lowest
stratum, or with a share of unconditioned members; the scheme must say which it uses and how P1 checks it.
**Answer: neither as stated, and the scheme says so.** The direct strata start at nu_lo where p_coll is NOT
zero (9e-2 to 8.5e-5 above): the direct sum estimates E_p[F; the box reaches nu_lo], and the remainder, at
most tau = 5 per cent of the fitted sum, is added from the fitted sigmoid and quoted separately. A share
of unconditioned members would make the estimator formally unbiased and practically the same number: an
unconditioned box collapses with probability about beta, so no such member ever carries an event and the
missing share shows up nowhere, neither in the estimate nor in its error. That is the silent failure of
T-a8 again, so I do not propose it. Pushing nu_lo down until p_coll(nu_lo) = 0 "by eye" is the model-free
estimator tau = 0, which costs R = 53 and 652 instead of 28 and 205.
How P1 checks it (proposed): (i) the two scouting members per stratum below nu_lo stay in the ensemble; with
the fitted sigmoid the expected number of collapses among them is Sum n_s p_s (to be quoted); any collapse
there with fitted expectation below 0.05 fails the check and moves nu_lo down one stratum; (ii) the model
share is quoted beside beta and must stay below 2 tau; (iii) the support identity of the check,
(1/n) Sum_i w_i N_in,i = N_x Q(nu_lo) within 3 s.e. (open top stratum: Q(nu_hi) = 0), on the realised
members: it tests weight, grid alignment and strata bookkeeping at once and costs nothing; (iv) the bound
w_i <= N_x/c_min for every member.
On the lattice a small double count exists: boxes that reach nu_lo also hold lower peaks, counted directly
AND by the model share. Its size is the reach probability N_x Q(nu_lo) times the model share, below 1e-6
of beta here; ignored.

Prediction before the run that computes it (case `alloc_lattice` now records w N_in and the largest
weight; test `test_lattice_support_identity_and_bound`): **B-6.** mean over 200 replicas of
(1/n) Sum w N_in / (N_x Q(nu_lo)) = 1 within 3 s.e.m., at w_c = 0.1 (192 members, nu_lo = 7.75) and 0.2 (768,
nu_lo = 7.25); the largest weight never exceeds N_x/min_s c_s. Refuted -> the tail-strata density or the
nu grid of `weights.nu_field` is misaligned (the check's +4 per cent case).

## 2026-12-04 08:55 CST, entry 9: registered run of the allocation study; lattice outcomes; figures; what it means for DESIGN

Registered run **orch-20261204-143645-77ba97d** (scouting, G0, code 77ba97d, lane job 24976152, 771 s of
pytest): 67 passed, 8 failed, 1 skipped, 4 xfailed. The four old failures are those of entry 5 (on record).
The four new ones are the cells of entry 8, reproduced with the same seeds: `test_sigmoid_unbiased[384-300]`
(1.530 +- 0.129) and anchored coverage at (0.2, 192) 0.935, (0.3, 192) 0.865, (0.3, 384) 0.94. They stay failing
as written: the scheme is NOT honest at those member counts. Table: `fig/alloc_orch-20261204-143645-77ba97d.txt`.
Single-patch numbers identical to entry 8.

Lattice (I0 set-up, 64^3, mixture weight, fixed Neyman allocation for the true sigmoid, 200 replicas):
- **B-5 holds in its judged clauses.** w_c = 0.1, 192 members (nu_lo = 7.75): mean/exact 1.005 +- 0.007,
  anchored coverage 0.995, plain 1.0, scatter 0.041 dex. w_c = 0.2, 768 members (nu_lo = 7.25): 0.998 +- 0.010,
  anchored 0.985, plain 0.975, 0.063 dex. My side expectation "scatter larger than in the single patch" is
  REFUTED (0.041 against 0.062, 0.063 against 0.087): the allocation here is the ideal one and a member
  carries several cells per event. The clause "mean weight within a factor 2 of N_x Q(nu_lo)" is REFUTED
  as I wrote it in the journal: 4.09e-10 against 1.20e-9 and 1.62e-8 against 5.46e-8, a factor 0.34 and 0.30
  (a box that reaches nu_lo holds about three cells above it; the test's looser bound passed, the journal's
  did not).
- **B-6 holds.** (1/n) Sum w N_in / (N_x Q(nu_lo)) = 0.9998 +- 0.0005 and 1.0004 +- 0.0010; largest weight
  0.826 and 1.000 of the bound N_x/min c_s. The tail-strata density and the nu grid are aligned.
- The probit fit of "member has an event" against nu_t on the lattice gives widths 0.16 and 0.29 where the
  functional's own width is 0.1 and 0.2: the rest of the box widens the curve. On the lattice the fit in
  nu_t is therefore NOT the single-patch p_coll, and the model share must be fitted on the same quantity it
  is applied to. Not tested further here.

Figures (run's cache; `fig_weights` and `fig_allocation` redrawn after the run from the same cache by an
unregistered step, legends and one title only). Looked at:
- `fig/fig_allocation.png`: top left, the members at w_c = 0.2 sit in [7.25, 8.0), one stratum BELOW the
  strata that carry beta, and none below the grey line nu_lo; top right, realised cost points sit on or
  just above the "model share <= 5 per cent" line and the cost rises by 2.8 per 0.05 in w_c, crossing 768
  near w_c = 0.25 and 1536 near 0.3; bottom left, anchored coverage above the 0.95 line from 384 members at
  0.2 and from 768 at 0.3, plain +-3 s.e. never at 0.3; bottom right, the 0.3 histogram at 1536 members still
  has a tail to +0.5 dex.
- `fig/fig_compaction.png`: legend of the first panel now clear of the curves. `fig/fig_weights.png`:
  third title now inside the panel. (Left panel of fig_weights: legend still touches two error bars; not
  one of the two listed, left.)

What the study establishes, and what it does not:
- Scheme: tail strata of width 0.25, nu_t drawn from the Gaussian tail inside a stratum; 2 scouting members
  per stratum on [5, 11]; batches of 48 steered by Neyman allocation on a refitted probit; direct sum from
  nu_lo up, fitted sigmoid below (share <= 5 per cent, quoted); anchored interval.
- Members per amplitude for the anchored interval to cover in >= 95 per cent of 200 replicas AND 0.15 dex:
  w_c = 0.1: 192 (0.062 dex, 1.0); w_c = 0.2: 384 (0.118 dex, 0.985); w_c = 0.3: 1536 (0.152 dex, 0.97; 768 gives
  0.19 dex, 0.98). Plain +-3 s.e. suffices at 0.1 and at 0.2 from 384, never at 0.3.
- NOT established: (a) the mean excess at small n and w_c >= 0.2 (skewness or steering bias, undecided);
  (b) coverage near 0.95 is known to +-0.015 only; (c) the sigmoid is an exact probit and nu_c = 8 only, so
  the model share was tested against its own model; a fatter low tail multiplies the 5 per cent share;
  (d) the adaptive steering was run in the single patch only, the lattice with a fixed ideal allocation, a
  cell-count functional, idealised Case I at 64^3; (e) batches of 48 only; the 256^3 queue gives a handful of
  batches. w_c = 0.25 was not run (ideal R = 79, about 1200 members by scaling, [ESTIMATE]).
- Consequence for DESIGN 6.1 (costs 0.081 and 0.703 card-h per member from its own table): P1 at 4 x 384 =
  1536 members is 124 card-h (now 768, 62); X1 at 3 x 384 = 1152 is unchanged at 810 card-h if w_c <= 0.2, 405
  if w_c <= 0.1 (3 x 192), and 3240 at w_c = 0.3 (3 x 1536), which the allocation does not hold. So P-2(a)'s
  bound for the budgeted X1 is w_c <= 0.2, not 0.3.
