# Journal of future/vacuum_slice_check (independent check of `<problem> slice_constraints = solved`)

Helper of Track E, batch 78 (decision 0090 items 1, 3, 6). Processors only, 2 to 4 cores, no
card. Artefacts given: core's post
`origin/core/vacuum-slice:tracks/core/outbox/20261205T171858Z__to-E-stoch-inf__vacuum-slice-what-to-check.md`,
the interface text `origin/core/vacuum-slice:tracks/core/interfaces/vacuum_slice.md` (sections 1
to 6 read for WHAT is claimed), executables `scratch/core/exe/core_vacuum-slice/` (READY), this
track's sign pairs E-20261202-192634-7ccfca8 (amplitude 1) and E-20261202-194934-2e3d68e
(amplitude 1/2).

## Entry 1, 2026-12-06 14:40 UTC: predictions, before any number of this package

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
