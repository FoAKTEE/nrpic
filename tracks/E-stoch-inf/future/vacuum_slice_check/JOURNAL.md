# Journal of future/vacuum_slice_check (independent check of `<problem> slice_constraints = solved`)

Helper of Track E, batch 78 (decision 0090 items 1, 3, 6). Processors only, 2 to 4 cores, no
card. Artefacts given: core's post
`origin/core/vacuum-slice:tracks/core/outbox/20261205T171858Z__to-E-stoch-inf__vacuum-slice-what-to-check.md`,
the interface text `origin/core/vacuum-slice:tracks/core/interfaces/vacuum_slice.md` (sections 1
to 6 read for WHAT is claimed), executables `scratch/core/exe/core_vacuum-slice/` (READY), this
track's sign pairs E-20261202-192634-7ccfca8 (amplitude 1) and E-20261202-194934-2e3d68e
(amplitude 1/2).

## Entry 1, 2026-12-06 14:39 UTC (commit bfc40c9db): predictions, before any number of this package

**What I have seen before writing this.** The task told me to read core's post and sections 1
to 6 of the interface text; both quote core's numbers (odd part rounding at t = 0, 0.989 to
0.9997 of M^2 during the run, 0.996 above |n| = 8; H rms 2.1e-6 -> 1.2e-13; the box mean
-3.708e-7; the shift of K_0 -3.77e-7 and -6.01e-6, ratio 15.97), and so does decision 0090.
I did NOT open sections 7 to 13 of the interface text, core's journal
`tracks/core/JOURNAL-vacuum-slice.md`, core's scripts (`cause.py`, `sf_vacuum.py`,
`sf_kick2.adm_constraints`) or core's run directories. The predictions below come from my own
derivation (written in this entry) and fix in advance what would refute core's claims; the
K_0 prediction is computed from the mode file by my own script, whose formula is fixed here.

### Derivations used (mine)

D1. Linear slice on the mesh. Today's slice has gt_ij = delta_ij, At_ij = 0, delta K = 12 pi
Pi_b delta phi cell by cell. The linear part of M_a = D_b K^b_a - D_a K - 8 pi S_a is
-(2/3) D_a delta K + 8 pi Pi_b D_a delta phi = D_a(-8 pi Pi_b delta phi + 8 pi Pi_b delta phi)
= 0 for the SAME first-difference operator D. So the first-order M of the slice vanishes cell
by cell up to rounding. The linear H is R_1 + (4/3) K_0 delta K - 16 pi delta E with R_1
built from the second differences of chi; Psi = -eps1 H B/q^2 with q^2 the symbol of the
second difference makes it vanish mode by mode.

D2. Slicing freedom at first order (my convention: T_m = displacement of the slice to LATER
time along the background flow, a = 1 at t*, K = -3H, K_ij = -nabla_i n_j). For the slice
t = t* + T_m(x) the future normal has n^i = +d_i T_m/a^2, so
    delta phi -> delta phi + Pi_b T_m,   delta Pi -> delta Pi + (dPi_b/dt) T_m,
    Psi -> Psi - H T_m,                  delta K -> delta K + 3 eps1 H^2 T_m - (nabla^2 T_m)/a^2,
    At_ij -> At_ij - (d_i d_j - delta_ij nabla^2/3) T_m/a^2.
In Fourier space delta K -> delta K + (3 eps1 H^2 + k^2/a^2) T_m. Check: the linear H changes by
4 nabla^2(-H T_m) + (4/3)(-3H)(3 eps1 H^2 T_m - nabla^2 T_m) - 16 pi Pi_b (dPi_b/dt + V') T_m
= -12 eps1 H^3 T_m + 48 pi H Pi_b^2 T_m = 0 (Klein-Gordon dPi_b/dt = -3 H Pi_b - V', eps1 =
4 pi Pi_b^2/H^2); the linear M changes by -(2/3) d_i nabla^2 T_m + (2/3) d_i nabla^2 T_m
- 2 eps1 H^2 d_i T_m + 8 pi Pi_b^2 d_i T_m = 0. Both constraints are preserved, and the sign of
the nabla^2 term of delta K is tied to that of the shear by K_ij = -nabla_i n_j. In core's
convention (section 3: delta phi -> delta phi - Pi_b T, Psi -> Psi + H T, so T = -T_m) this
reads delta K -> delta K - (3 eps1 H^2 + k^2/a^2) T and At_ij -> At_ij - (k_i k_j -
delta_ij k^2/3) T/a^2. Core's section 3 prints delta K -> delta K - (3 eps1 H^2 - k^2/a^2) T
(the opposite sign of the k^2 term) and leaves the sign of the shear open; it then states that
the uniform-K slicing has a pole at k = sqrt(3 eps1) a H. With my sign there is NO pole
(the denominator 3 eps1 H^2 + k^2/a^2 is positive). Invariants: R = Psi + H delta phi/Pi_b is
unchanged by any T; so is zeta. So the choice of slicing changes no first-order invariant.

D3. Box mean of M on the torus. With the background Killing vector xi = d_a (constant
components), integrate M_a = D_b pi^b_a - 8 pi S_a (pi^b_a = K^b_a - delta^b_a K) with sqrt(g):
int sqrt(g) D_b pi^b_a = int d_b(sqrt(g) pi^b_a) - int sqrt(g) pi^bc Gamma_{bca}... =
-(1/2) int sqrt(g) pi^bc d_a g_bc (the divergence integrates to zero on the torus). At second
order: background pi^bc times second-order d_a g_bc gives -(1/3)K_0... a total derivative
(d_a ln det g), zero; background d_a g_bc = 0. So
    <sqrt(g) M_a> = -8 pi <S_a> - (1/2) <pi_1^bc d_a g_1bc>  + third order,
with S_a = -Pi d_a phi. NO second-order datum (chi_2, K_2, At_2, gt_2) enters: the box mean is
fixed by the first-order data. For today's zero-shear slice (g_1ij = -2 Psi delta_ij, pi_1^bc
= -(2/3)(delta K + 2 K_0 Psi) delta^bc) the geometric part is -2 <(delta K + 2 K_0 Psi) d_a Psi>
= -2 <delta K d_a Psi> (the Psi d_a Psi part is a total derivative; on the mesh <f D f> = 0 for
the antisymmetric stencil). Its size against 8 pi <delta Pi d_a delta phi> is of order
eps1 (aH/k)^2. On the mesh the same holds with D the first-difference stencil because
summation by parts is exact for an antisymmetric stencil on a periodic mesh.

D4. Shift of K_0. The solve keeps <chi> and removes the box mean of H with K_0 alone:
(2/3)((K_0 + dK_0)^2 - K_0^2) = -<H_slice>, so dK_0 = -(3/(4 K_0)) <H_slice> to second order,
with <H_slice> = <R_2> + (2/3)<delta K^2> - 16 pi <E_2> and, per mode of the hemisphere with
transfer functions T^X (L^-3/2 sum 2 Re[T^X alpha e^{ikx}]), <X Y> = L^-3 sum 2 Re(T^X T^Y*)
|alpha|^2:
    <E_2> = (1/2)<delta Pi^2> + (1/2)<(D delta phi)^2> + (1/2) V'' <delta phi^2>   (D: symbol kappa),
    <R_2> = -16 <Psi (-Lap2) Psi> + 6 <(D Psi)^2>   (from R = -2 chi^2 Lap2 f + (3/2) chi^3 (D f)^2, f = 1/chi),
with Psi = -eps1 H B/q^2, delta phi = (Pi_b/H)(A - Psi), delta Pi = (Pi_b/H) B - Pi_b(eps1 +
eps2/2)(A - Psi), delta K = 12 pi Pi_b delta phi, A = W R, B = W' R + W R' (scalar_field_2.md
section 2, continuum k in the window). Expectation: |alpha|^2 -> 1; the realisation: the draws
of the deck's seed (one draw per pair).

### Predictions and refutations

**Check 1 (cause; pairs at amplitudes 1 and 1/2, 32 cells, my own M from the dumps with the
6th-order stencils of `athenak/src/utils/finite_diff.hpp`).**
- C1a. Dump 0 (t = 0): odd part of M_i is rounding, rms(M_odd)/rms(8 pi Pi_b D delta phi)
  <= 1e-9 at both amplitudes (D1). Refuted if >= 1e-6.
- C1b. Dump 1 (t = 1.78, inside ultra slow roll): the odd part carries > 0.9 of the box sum of
  M^2, and rms(M_odd) scales by 2.00 +- 0.02 between amplitudes 1 and 1/2, rms(M_even) by 4.0
  +- 0.1. Refuted (for "first order") if the share is < 0.5 or the odd ratio is outside
  1.9..2.1. Later dumps (t = 3.57, 5.35, 7.13): no prediction of the share; the scalings as
  above.
- C1c. At dump 1 more than 0.95 of the odd power of M lies in |n| > 8 (k dx > pi/2). Refuted if
  below 0.5.
- C1d. Band-limited reading: per shell the ratio r(n) = sqrt(P[M_odd](n)/P[8 pi Pi_b D
  delta phi_odd](n)) is <= 1e-2 for |n| <= 6 (3/8 of Nyquist at 32 cells) and >= 0.1 for
  |n| >= 12 at dump 1. If the claim is right the violation lives in the high shells only.
  Refuted if r(|n| <= 6) > 5e-2.

**Check 2 (the solve; core's published athena_cpu, our F6 deck at 32 cells, then 64; option
off and solved, one and two draws per pair; cycle-0 dumps; my own evaluator).**
- C2a. My evaluator, first tested on an analytic slice (my own closed form, sympy): error
  against the closed form falls by 2^6 = 64 (40 to 90) per doubling of the mesh; on the linear
  single-mode slice its residual equals the stencil-symbol mismatch I compute by hand.
- C2b. On today's slice (option off) my H and M agree with the code's dumped H and M_i to
  <= 1e-12 absolute (if my operator choice is the code's: second derivatives Dxx/Dxy of
  g_ij = gt_ij/chi, first derivatives Dx of K_ij); if not, the difference is a truncation
  term and I say so. rms H of today's slice is second order: 1e-6 to 1e-5 at 32 cells.
- C2c. Option solved: rms H (mine) <= 1e-11 (against terms (2/3) K_0^2 = 6): rounding.
  Refuted if rms H > 1e-9.
- C2d. Option solved: M after removing k = 0 and the seven Nyquist corners (wave vectors with
  every component 0 or N/2, not all 0, where every first-difference symbol vanishes) is
  rounding (rms <= 1e-12); the k = 0 part equals -8 pi <S_a> + the geometric term of D3 to
  rounding; the geometric term is below 1e-2 of the momentum term. With two draws per pair
  the box mean is of order 1/sqrt(number of pairs) of the one-draw value's relative size.
- C2e. phi, Pi, gt_ij bit-identical between off and solved (same draws); K_solved - K_off is
  one constant up to <= 1e-15; chi differs at second order; At_ij is new (second order,
  longitudinal).

**Check 3.**
- C3a. (Derivation D2.) The sign of the k^2/a^2 term in core's delta K rule is wrong, and the
  uniform-K slicing has no pole. Test: a single-mode linear slice displaced by T with each
  sign, evaluated with my evaluator (and per mode in sympy): with my sign the linear H and M
  stay at the stencil mismatch level; with core's sign H gets a first-order residual
  8 H (k^2/a^2) T against the terms. Refutation of my D2: the reverse. Core's sizes eps1 aH/k
  (4e-3 at the lowest mode, 3e-4 at the window): I recompute eps1 from the deck.
- C3b. (Derivation D3.) The box mean of M after the solve equals the D3 expression evaluated
  from the first-order fields of the dump, and is unchanged by the solve (off and solved equal
  to rounding). Refutation: a change of <M_a> by the solve larger than rounding, or a mismatch.
- C3c. (D4.) The predicted dK_0 at 32 cells (expectation and realisation) lies within 3 per
  cent of the shift I measure in my own off/solved pair (realisation: within 1e-2), and the
  ratio 64/32 is within 10 per cent of 16 (fourth power of the cut-off: the window doubles
  with the mesh). Then compared with core's two numbers. Refutation: a difference above 3
  per cent between my prediction and the measured shift that I cannot trace to a term of D4.

## Entry 2, 2026-12-06 14:46 UTC (commit 909676b70): evaluator tested; check 1 read; K_0 predicted (before any solved dump is read)

**C2a, the evaluator (run E-20261206-144217-188279d, figure `fig/fig_closed_form.png`, looked
at).** Order-6 stencils against the closed forms: slice A (conformally flat, R non-zero)
max error of H 1.9e-4, 3.3e-6, 5.3e-8 at N = 16, 32, 64 (factors 59.1, 62.1), of M 6.8e-5,
1.3e-6, 2.1e-8 (52.9, 61.0); slice B (flat metric in periodic curvilinear coordinates, all
mixed derivatives, Christoffel terms and a covariantly constant traceless K_ij) H 2.4e-3,
5.6e-5, 9.6e-7 (43.7, 58.4), M 7.2e-5, 1.6e-6, 2.8e-8 (43.7, 58.1). The spectral variant is at
rounding (<= 4e-12 in H, <= 5e-14 in M) once the coordinate map is resolved (N >= 32). Within
the band 40 to 90 of C2a: HELD. Side note: a smoke test of the core executable (32 cells, one
cycle, 3.6 s) wrote athena.log, sigw.* and rst/ into the pre-existing directory
scratch/E-stoch-inf/tmp/smoke (files of 06:42 PST; nothing older was touched or removed).

**Check 1 outcome (run E-20261206-144359-9b7380d, figure `fig/fig_check1_cause.png`, looked
at).** Own M_i from the dumps of the two F6 sign pairs:

| dump t | share of odd in M^2 (amp 1; 1/2) | rms odd ratio 1 : 1/2 | rms even ratio | odd power at rint|n| > 8 | r(n) max for |n| <= 6 | r(n) min for |n| >= 12 |
|---|---|---|---|---|---|---|
| 0 | 0 (odd/T_odd = 2.4e-11; 4.8e-11) | 0.99 (rounding) | 4.00000 | - | 7.7e-12 | - |
| 1.802 | 0.99969; 0.99992 | 2.00000 | 4.00000 | 0.98861 | 9.3e-3 | 0.21 |
| 3.574 | 0.0070; 0.0019 | 7.69 | 4.003 | 0.971 | 1.9e-3 | 1.4e-3 |
| 5.377 | 0.172; 0.448 | 2.036 | 4.020 | 0.997 | 2.1e-5 | 5.0e-4 |
| 7.131 | 0.0155; 0.0055 | 6.78 | 4.022 | 0.962 | 4.2e-5 | 9.9e-5 |

- C1a HELD: at t = 0 the odd part is rounding (2.4e-11 and 4.8e-11 of the odd matter term).
- C1b HELD at t = 1.80: share 0.9997, odd ratio 2.00000, even 4.00000. NEW (not predicted):
  at t = 3.57 and 7.13 the odd part at amplitude 1 is NOT first order: the odd ratio 7.69
  and 6.78 is close to 8, i.e. third order dominates the odd part there (decision 0090 item
  11's correction: the alternative to first order in an exact sign pair is third order); at
  t = 5.38 it is first order again (2.04). The second-order (even) part dominates M^2 after
  ultra slow roll (share of odd 0.007 at t = 3.57).
- C1c HELD in my binning (0.989 > 0.95 at t = 1.80 with rint|n| > 8); the strict count
  n^2 > 64 is added to the script and rerun below.
- C1d HELD at t = 1.80: r <= 9.3e-3 for |n| <= 6, >= 0.21 for |n| >= 12; the per-shell
  ratio rises monotonically from 1e-5 at |n| = 1 to ~0.8 at |n| = 16. The band-limited reading
  shows the first-order violation in the high shells only.

**C3c prediction, from the mode file and deck alone (run E-20261206-144520-d919d9c, figure
`fig/fig_predict_k0.png`, looked at).** Background from my table evaluation: H = 1.000,
K_0 = -3.000, eps1 = 6.050e-3, eps2 = -1.21e-2, V'' = 1.82e-2. dK_0 = -(3/(4K_0))<H_slice>:

| cells | expectation over draws | realisation (pair draws of seed 20261202) | matter part alone (pair) |
|---|---|---|---|
| 32 | -3.8078e-7 | -3.7658e-7 | -3.7658e-7 |
| 64 | -6.0068e-6 | -6.0125e-6 | -6.0125e-6 |
| ratio 64/32 | 15.78 | 15.97 | |

The curvature (-9.3e-11) and (2/3)<dK^2> (+8.3e-11) terms of <H_slice> cancel to 1e-5 of
the matter term -16 pi <E_2> = -1.506e-6 (32 cells); <E_2> is split 54 per cent kinetic, 46
per cent gradient, 6e-5 mass term. The energy per shell peaks just below the window (|n| ~ 10
at 32 cells, ~21 at 64). Predictions for my own off/solved runs: <K_s> - <K_o> equals the
pair-realisation value within 1e-3 relative for pair draws, and lies within 3 per cent of the
expectation for independent draws (a different realisation). I had seen core's two numbers
before writing this (entry 1); the formula and the code that produced these are mine.

## Entry 3, 2026-12-06 14:51 UTC (commit 6878cfcb2): outcomes of check 2, 3a, 3b, 3c (still before reading core's tests)

**Correction to entry 2.** `predict_k0.py` had the second-difference symbol twice too large
(q^2 h^2 = 49/18 - 3 cos + 0.3 cos 2 - cos 3/45, I had multiplied by 2). It enters Psi and
<R_2> only. Rerun E-20261206-144941-06deacb (supersedes E-20261206-144520-d919d9c):
32 cells expectation -3.80792e-7, pair realisation -3.765922e-7; 64 cells -6.00689e-6 and
-6.012510e-6; ratios 15.775 and 15.966. <R_2> = -1.49e-10 against (2/3)<dK^2> = +8.3e-11
and -16 pi <E_2> = -1.506e-6 (32 cells). The prediction table of entry 2 changes in the
fifth digit only.

**Check 2 (runs E-20261206-144314-d1e7135 = core_vacuum-slice athena_cpu, 8 one-cycle
runs; E-20261206-144642-909676b = my reading; figure `fig/fig_check2_solve.png`, looked at).**

| quantity | 32 pair | 32 indep. | 64 pair | 64 indep. |
|---|---|---|---|---|
| phi, Pi, gt_ij off vs solved | bit-identical | bit-identical | bit-identical | bit-identical |
| K_s - K_o | -3.765922e-7, spread 0 | -3.805102e-7, 0 | -6.012504e-6, 0 | -6.016113e-6, 0 |
| <chi> off; solved | 1; 1 | 1; 1 | 1; 1 | 1; 1 |
| rms (chi_s - chi_o); rms At_s | 1.76e-8; 9.2e-8 | 1.23e-8; 7.8e-8 | 1.07e-7; 7.5e-7 | 8.0e-8; 6.4e-7 |
| my rms H off -> solved (terms 12) | 2.116e-6 -> 1.36e-13 | 1.997e-6 -> 1.34e-13 | 3.376e-5 -> 5.43e-13 | 3.160e-5 -> 5.43e-13 |
| max |my H - code's H|, |my M - code's M| | 3.3e-13, 1.1e-14 | 3.4e-13, 1.1e-14 | 1.4e-12, 2.3e-14 | 1.3e-12, 2.3e-14 |
| M solved: rest after mean and 7 corners (per comp.) | 3e-15 | 2e-15 | <= 5e-15 | 5e-15 |
| M box mean x (off; solved) | -3.708471e-7; -3.708471e-7 | 4.96e-10; same | -6.05193e-6; same | -2.31e-8; same |
| M corners max (off = solved) | 4.9e-9 | 4.7e-9 | 3.6e-8 | 2.8e-8 |
| |M_solved| / rms M_off | 0.406 | 0.0109 | 0.411 | 0.0044 |
| of which box mean | 0.406 | 0.0051 | 0.411 | 0.0020 |

- C2a/C2b HELD: my evaluation agrees with the code's dumped H to 3e-13 (32) and 1.4e-12 (64)
  absolute against terms of 12, and with M to 2e-14: my operator choice is the code's, and
  the code's diagnostic is the textbook constraint with these stencils.
- C2c HELD: solved rms H 1.3e-13 (32) and 5.4e-13 (64) against 2e-6 and 3.4e-5 before.
- C2d HELD: after the solve M is the box mean plus the seven Nyquist corners plus rounding
  (<= 5e-15). The box mean equals the unweighted 8 pi <Pi D_a phi> to 6.5e-8 relative (pair,
  32: -3.708471134e-7 against -3.708470895e-7) and does not change under the solve beyond
  that. NEW: with two draws per pair the remainder is mostly the Nyquist corners, not the
  net momentum: the box mean is 0.51 per cent (32) and 0.20 per cent (64) of today's rms M,
  the corners the rest of 1.09 and 0.44 per cent.
- C2e HELD: phi, Pi, gt_ij bit-identical; K_s - K_o exactly one constant (spread 0.0); <chi>
  kept at 1; chi changes at second order; At_ij appears at second order.
- Not predicted, noted: evaluated with SPECTRAL derivatives the solved slice is not at
  rounding (rms H 7.4e-6 at 32, 2.8e-5 at 64), because the first-order slice is built with
  the stencil symbol q^2 (slice_k2 = stencil): "H at rounding" is a statement about the
  code's discrete constraint, which is the one the evolution keeps; the continuum constraint
  carries the truncation error of the first-order slice, the same before and after the solve.

**C3b HELD.** <sqrt(g) M_a> equals -8 pi <sqrt(g) S_a> - (1/2) <sqrt(g) pi^bc D_a g_bc>
to 2.5e-11 of the geometric part in every member (e.g. 32 pair x: -3.7084710928435e-7 both)
and the geometric part is 1.1e-4 (32) and 2.7e-5 (64) of the matter part. The identity holds
far below third order (relative 1e-5 here), so on the mesh it is exact, not only at second
order [VERIFIED numerically; the discrete reason not derived]. The box mean is unchanged by
the solve (6.5e-8 relative): no second-order datum moves it, as D3 says.

**C3c HELD.** Measured shift against the mode-file prediction: pair 32 -3.765922e-7 vs
-3.765922e-7 (2.7e-9 relative); pair 64 -6.012504e-6 vs -6.012510e-6 (9.7e-7, the size of
the (2/3) dK_0^2 term I dropped, dK_0/(2K_0) = 1.0e-6); independent draws 32 -3.8051e-7 and
64 -6.0161e-6 vs the expectation -3.8079e-7 and -6.0069e-6 (0.07 and 0.15 per cent). The
measured shift equals -(3/(4<K>))<H_off> of my own H to 2e-10 (32). Ratio 64/32 15.966
(pair). The shift is the zero-point energy of the populated modes: 54 per cent kinetic, 46
per cent gradient energy, curvature and K^2 terms 1e-4 of it.

**C3a: my D2 HELD, core's printed sign refuted (run E-20261206-145001-17d475d, figure
`fig/fig_check3a_slicing.png`, looked at).** A linear zero-shear slice of the F6 background
displaced by T: with my rule (delta K + (3 eps1 H^2 + k^2/a^2) T_m, shear -(d_i d_j -
delta nabla^2/3) T_m) max|H| / (4 H k^2 tau) = 7.1e-5 (32, n = (1,1,0)), 7.2e-5 (64), 1.4e-4
(64, n = (2,1,1)), the same as the undisplaced slice (second-order remainder); with core's
sign it is 1.99, 2.00, 2.00 (= 8 H k^2 tau, as predicted). M is kept by both (4.9e-11 and
2.9e-10, the undisplaced level). R_c = Psi + H delta phi/Pi_b changes by 7e-21 (rounding)
under either. Consequences: (i) core's delta K rule in section 3 has the wrong sign of the
k^2/a^2 term (with its own signs of delta phi and Psi); (ii) the uniform-K slicing has the
denominator 3 eps1 H^2 + k^2/a^2 > 0 and NO pole (core: a pole at k = sqrt(3 eps1) a H =
0.135, below the lowest box mode 1.61 anyway); (iii) the sign of the shear term is fixed
(K_ij = -nabla_i n_j ties it to the trace). Nothing in the code uses this rule (core: "not
implemented"); it is a text defect. Core's size estimate eps1 a H/k of the zero-shear vs
flat-slicing field difference: measured |Psi|/|A - Psi| per shell 3.2e-3 at the lowest
shell (estimate 3.8e-3) and 3.6e-4 at the window (estimate 3.1e-4): the estimate holds to
a factor 1.2.

**Check 1 strict count (rerun E-20261206-145019-e5f47db):** the odd power with n^2 > 64 is
0.99592 at t = 1.80 (both amplitudes); 0.974 at t = 0 (rounding), 0.988, 0.999, 0.984 at the
later dumps.

## Entry 4, 2026-12-06 14:53 UTC (date): core's tests and journal read; comparison

Read only now: sections 7 to 13 of `vacuum_slice.md` and core's
`JOURNAL-vacuum-slice.md` entries 2 and 4 (origin/core/vacuum-slice). Supplement run
E-20261206-145159-34a6c28 (`fig/fig_ladder_read.png`, looked at): the code's records of
core's fixed-band ladder read with my own reader give max <|M|/[M]> over 0.2 <= t <= 3 of
0.1703, 8.120e-3, 1.882e-4 at 16, 32, 64 cells (factors 20.98, 43.14): core's numbers.

Comparison (details in `CHECK.md`): every number core quotes for the three checks that I
re-measured agrees with mine to the digits quoted (H rms before/after the solve, the box mean
-3.708e-7, the remainders 0.406/0.411/0.0109/0.0044, the K_0 shifts -3.766e-7, -3.805e-7,
-6.0125e-6, the ratio 15.97, the cause numbers at t ~ 1.8). Differences: (i) core's
displacement rule for delta K (section 3) has the wrong sign of k^2/a^2 (my run
E-20261206-145001-17d475d; core's section 9 says it was tested by no run); (ii) after ultra
slow roll the odd part is third order (core reports only that the even part dominates at
t = 3.2); (iii) with two draws the remainder is mostly Nyquist corners. Core's T2 agrees with
my statement that the code's diagnostic is reproduced to 3e-13 by an independent evaluation.

Not done by me: section 5's second-order freedom, T3 order of the solution, T4 evolutions,
T5 to T7, section 13, several ranks or fields, the tensor example, a card. Nothing was run on
a card (0 card-hours). No local run is left writing into the worktree.
