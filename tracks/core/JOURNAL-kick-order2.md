# JOURNAL of the source item kick-order2 (core, batch 56)

Branch `core/kick-order2` (worktree `wt/core-s7`), from main 9b2798c76 merged with
`origin/core/multi-field` (2bbc068b2). Task: decisions 0064 item 2(d) and 0065 items 2
and 3: the second-order residual of the constraints left by the first-order stochastic
kicks and the first-order initial slice. Deliverable: `tracks/core/interfaces/
kick_second_order.md`, the reference `python/nrpic/sf_kick2.py`, the analysis scripts in
`tracks/core/analysis/kick_order2/`.

## Entry 0 (2026-12-01 21:34 to 22:10 PST): what was read, the derivation in short, predictions

Read: CLAUDE.md; CHARTER to "Owners"; brief 493-553, 688-706, 834-860; decisions 0010,
0064, 0065; Track E's post `20261202T000626Z__to-core__measured-momentum-field-u32to.md`,
`stage/G2T/verifier/VERIFIER.md` and `stage/G2T/GATE_REVIEW.md` (through git);
`noise_tensor.md`; the source `scalar_field_noise.cpp` (Kick), `scalar_field_noise_tensor.cpp`
(NoiseTensorKick, NoiseTensorSlice, NoiseTensorGamma), `z4c_calcrhs.cpp:440-700` (the
right-hand sides), `z4c_adm.cpp:252-528` (ADMConstraints: what Mx, My, Mz of a dump are);
the papers at `kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex:375-395` and
`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex:575-584, 672-692, 734-782`.

What the papers say [VERIFIED at the lines]: the sources are built from the linearised
equations, "Our approach for defining these stochastic source terms satisfies the
constraints at first order in perturbation theory by construction" (PRD_v2.tex:389) and
the initial-value picture holds "here up to O(S_R^2)" (Stochastic_Inflation.tex:682). So a
residual of second order is what the formalism leaves; neither paper gives it.

Honest statement of what I had seen before predicting: the verifier's and the review's
numbers (0.254 to 0.271, no mesh or step dependence, "rises to t ~ 2 and decays", q =
0.394 at t = 0), and, while finding out which variables a dump holds, the box rms of M of
each of the 21 dumps of U32TO (4.6e-12 at t = 0, 4.8e-11 at t = 2.01, 1.2e-13 at t = 5.01).
I had not compared any field cell by cell, and the reference did not exist.

### Derivation in short (every step: `interfaces/kick_second_order.md`)

Code variables: chi = (det gamma)^(-1/3), gt_ij = chi gamma_ij, At_ij = chi (K_ij -
gamma_ij K/3), K = Khat + 2 Theta, Lam^i = Gam^i - Gamtd^i (Gamtd^i = -D_j gt^ij). The
decks: alpha = 1, beta = 0, damp_kappa1 = damp_kappa2 = 0, no dissipation. D_a is the
centred first difference of the mesh (6th order, nghost = 4).

(1) The diagnostic `Z4c::ADMConstraints` computes the covariant M_a = D^c K_ac - D_a K -
8 pi S_a from the physical metric and K_ab with first differences. Expanded to second
order for a slice whose first-order part is a tensor field (gt = delta + H + ..., At =
a + ..., chi, K, phi, Pi uniform at first order; H, a transverse to the stencil vector and
trace-free):

    M_a = Q_a[H, a] + D_c A2TF_ac - (2/3) D_a K2 - 8 pi S2_a,
    Q_a[H, a] = -H_cd D_d a_ac + H_bc D_a a_bc + (1/2) a_bc D_a H_bc - (2/3) D_a (H_bc a_bc)

(continuum: -H_cd d_d a_ac - (1/2) a_bc d_a H_bc + (1/3) d_a (H_bc a_bc)); A2TF, K2, S2 the
second-order parts of At (trace-free), K and the momentum density. The (1/3) delta_ij
H_kl a_kl in At comes from the algebraic constraint gt^ij At_ij = 0.

(2) Initial slice (tensor part): `NoiseTensorSlice` sets gt = (delta + H) det^(-1/3), At =
a - (1/3) gt (gt^kl a_kl), nothing else. So A2TF = K2 = S2 = 0 and M_a(t = 0) = Q_a[H(0),
a(0)], H = field of W h, a = -(1/2) field of (W h)'.

(3) Kick: d_t At_ij += s_ij, s = -(1/2) alpha_b T^h (transverse and trace-free with delta);
the trace with gt is removed by the algebraic projection of Z4c. Every other term of the
right-hand sides is Einstein's (Z4c), which propagates the constraints homogeneously. So
the kick is a source of the constraint subsystem: J_a = Q_a[H, s], J_H = -2 a_ij s_ij.

(4) Constraint subsystem of this Z4c linearised about the Friedmann background (alpha =
1, beta = 0; K_b = -3 H_b, chi_b = a^-2; derived from the right-hand sides of
`z4c_calcrhs.cpp`, with momentum and energy conservation of the field):

    d_t H     = -2 chi_b D_a M_a + 2 K_b H + (4/3) K_b chi_b D_a Lam_a - 4 K_b k1 (1 + k2) Theta + J_H
    d_t M_a   = -(1/2) D_a H + K_b M_a + (chi_b/2)(D.D Lam_a - D_a D_b Lam_b) + 2 k1 (1 + k2) D_a Theta + J_a
    d_t Theta = (1/2) H + (chi_b/2) D_a Lam_a - k1 (2 + k2) Theta
    d_t Lam_a = 2 M_a + 2 D_a Theta - 2 k1 Lam_a

(k1, k2 = damp_kappa1, damp_kappa2; zero in the decks). Start: Theta = Lam = 0, M_a of
(2), H = the second-order (even) part of the Hamiltonian constraint of the slice.

(5) Consequences for (b), with k1 = 0: a transverse mode obeys the damped wave equation
of a massless field, Lam'' + 3 H_b Lam' + (q/a)^2 Lam = 2 J: M = Lam'/2 falls as a^-3
(homogeneous part) and then as a^-2 (driven by the frozen Lam). In the longitudinal
sector H falls as a^-6 by itself, Theta freezes at the time integral of H/2, Lam_L grows
linearly in time (2 D Theta), and H and M_L are then driven at the rate a^-2 times t.
So the ADM residuals decay by the expansion (a^-2 to a^-3 per e-fold: rates 1.9 to 2.9 at
H_b = 0.95), nothing grows exponentially, and what stays is a frozen Theta and a frozen
or linearly growing Gam^i - Gamtd^i: the violation is stored in the Z4 variables, where
no damping acts in the decks.

(6) Tensors decouple: (H, M_a, Theta, Lam_a) are scalar and vector quantities at second
order, so on the homogeneous background they do not source the transverse-traceless part
of gt_ij or At_ij at second order (only at third). The second-order TT field of a run is
fixed by the quadratic terms of Einstein's equations and by the convention that the kick
is transverse and trace-free with respect to delta_ij, not by the constraint residual.

### Predictions (written before the reference was run on any dump)

P1 (slice, dump 0 of U32TO, run E-20261201-211309-cf82fa8). With H, a from my own
synthesis (mode file, keys, window; no field of the dump): M_a(dump) = Q_a[H, a] cell by
cell: correlation >= 0.9999 and rms(pred - meas)/rms(meas) <= 3e-3 (limits: rounding of
the diagnostic, about 1e-15 against 4.6e-12, and third-order terms of relative size 3e-6).
Refuted: relative difference above 3e-2 or correlation below 0.999. The continuum form of
Q (product rule applied) is predicted to be worse than the discrete form, by how much I
do not know (the stencil does not obey the product rule; modes reach |n| = 8 on 32 cells).

P2 (kicks and propagation, the ten dumps 0.54 <= t <= 5.01). M_a(x, t) from system (4)
with the sources J of (3) built from the linear mode functions (SciPy reference, own
synthesis) and the start values of (2): at every one of these dumps correlation >= 0.98
and rms(pred)/rms(meas) within [0.90, 1.10]. Refuted: any correlation below 0.90 or any
ratio outside [0.80, 1.25]. Limits I expect: the lattice symbols of the propagation (I use
the first-difference symbol for every gradient; the code mixes first and second
differences: a few per cent for |n| near 8), the step error of the code's first-order
field against the SciPy mode functions (1.6e-4, `noise_tensor.md` section 7).
P2b: the same with the sources switched off after the slice (J = 0) must fail P2 from
t = 1 on (ratio below 0.5): otherwise the test does not distinguish slice from kicks.
P2c: with K_b M_a as the only homogeneous term (no coupling to H, Theta, Lam) the ratio
leaves [0.80, 1.25] at some dump: otherwise the propagation part of the derivation is not
tested.

P3 (b), a processor run that could refute (5): the deck of U32TO with damp_kappa1 = 1
(k2 = 0). The reference with k1 = 1 gives rms M at each dump; the run must agree with it
as in P2 (correlation >= 0.98, ratio within [0.90, 1.10] for 0.54 <= t <= 5.01), and the
ratio rms M(k1 = 1)/rms M(k1 = 0) of the runs must equal the reference's within 10 per
cent at each of these dumps. The reference's numbers go into entry 2 before the run.

P4 (c), the second-order TT field is not touched by the residual at second order: even
part of the TT coefficients of gt_ij (pairs noise_tensor_scale = +1, -1) of the run with
k1 = 1 against the run with k1 = 0: relative rms difference over the modes |n|^2 <= 64,
at each dump 0.54 <= t <= 5.01, at most 1e-3 (third order is 3e-6; the bound leaves room
for rounding of a field of size 1e-11), while rms M differs by the factor of P3 (which
must differ from one by more than 20 per cent at some dump, or the test is empty).
Refuted: a relative difference above 1e-2.

P5 (f), scalar kick: the same structure with J_a = -g_jk D_j s_ki - s_ki D_j g_jk -
(3/2) s_ki D_k chi1/chi_b - (1/2) s_jk D_i g_jk + (1/3) D_i (g_kl s_kl) - (2/3) D_i (0) +
8 pi sPi D_i phi1 and J_H = (4/3) K1 sK - 2 a_ij s_ij - 16 pi Pi1 sPi (first-order fields
g, a, chi1, K1, phi1, Pi1; kicks s = alpha_b eps1 (delta I/3 - T), sK = -alpha_b eps1 I,
sPi = alpha_b (Pi_b/H) I). Size: slow-roll suppressed, of order eps1 R^2. Tested only if
time allows (it needs the first-order scalar fields at every step).

Correction of the heading of entry 0: it was written between 21:34 and 21:47 PST (commit
e50f6f922 at 21:47), not until 22:10.

## Entry 1 (2026-12-01 21:47 to 22:03 PST): outcome of P1, P2, P2b, P2c

Reference `python/nrpic/sf_kick2.py` and script `analysis/kick_order2/k2_tensor.py`
committed (1fc89ba6a) before their first run. Run core-20261202-055055-1fc89ba (one core,
about 1.5 min) on the dumps of member U32TO of E-20261201-211309-cf82fa8; result
`k2_u32to.json`, figures `fig_k2_u32to_time.png` and `fig_k2_u32to_maps.png` in the run
directory, both looked at (the derivation's curve passes through the run's points, the
two controls leave it; the maps of M_x at t = 0 and t = 2.01 show the same pattern cell
by cell and the scatter lies on the diagonal).

- **P1 held.** Slice, t = 0: correlation 0.99999998, rms ratio 1.0000003, rms(pred -
  meas)/rms(meas) = 2.1e-4 (predicted <= 3e-3). The continuum form of Q gives 2.1e-4 too:
  my expectation that the product rule of the stencil would show failed (at t = 0 only
  the low modes are inside the window; the two forms differ by less than the rounding of
  the diagnostic). The synthesised slice equals the dump's: gt within 4.4e-16, At within
  6.2e-16 of its rms.
- **P2 held.** Ten dumps 0.54 <= t <= 5.01: correlation 0.98915 (t = 2.50) to 0.99999,
  rms ratio 0.9678 to 1.0456, rms difference over rms 1.4e-3 to 9.2e-3 for t <= 1.52,
  6.4e-2 at t = 2.01, 0.157 at t = 2.50, 7.4e-2 to 8.3e-2 for 3.04 <= t <= 5.01. Bounds
  were correlation >= 0.98 and ratio within [0.90, 1.10]. Beyond the window: t = 5.55
  0.994/0.973, t = 6.04 0.985/0.920, t = 6.53 0.913/0.878, where the dump's own field is
  no longer reproduced by the clone of the diagnostic from the dump's state variables
  (2.6e-2, 5.0e-2, 0.12: rounding of a field of 1e-14 formed from a physical metric of
  size 1/chi = 4e4 to 3e5).
- **P2b held**: without the kick source the ratio is 0.070 at t = 0.54 and below 0.01
  from t = 1.03 on. The slice's own residual decays; what is measured after t = 0.5 is
  the kicks (without the slice term the ratio is 1.015 at t = 0.54 and 1.000 from 1.03).
- **P2c held**: with K_b M_a as the only homogeneous term the ratio is 1.02 to 1.03 up to
  t = 2.01 and then 0.772, 0.471, 0.289, 0.165, 0.091, 0.049 (t = 2.50 to 5.01), with
  correlations falling to 0.42. So the rise is the accumulated source (insensitive to
  the couplings), the decay after t = 2 is the coupled system: without the coupling to
  H, Theta and Gam^i - Gamtd^i the residual would fall as a^-3, it falls more slowly.
- Clone of the diagnostic against the dump's own H and M (not a prediction, a check of
  my reading of `z4c_adm.cpp`): M within 2.7e-5 to 9e-4 for t <= 3.5, H within 4e-8 from
  t = 0.5 on (6.7e-4 at t = 0, where H is 3e-11).
- The reference's Theta freezes: rms 1.280e-11 at t = 2.01, 1.357e-11 at 2.50, 1.358e-11
  from 3.04 on; rms of Gam^i - Gamtd^i grows linearly, 6.09e-11 (3.04) to 1.24e-10
  (6.53). Neither is in a dump; untested directly.
- Not explained: the 6 to 16 per cent of rms difference from t = 2.0 on. Candidates: the
  lattice symbols of the propagation (the modes that enter at t = 2 have |n| = 8, a
  quarter of the mesh; the code's operators do not close on the constraints there: the
  term (chi_b/2)(D.D - Dxx-sum) D_j gt_ij is left), or a term missing in the derivation.
  Entry 2 tests it (N16).

## Entry 2 (2026-12-01 22:04 PST): predictions for five processor runs, before they start

Runs: `analysis/kick_order2/k2_runs.py` (the deck of U32TO, release executable
`scratch/core/exe/core_nrpic_v11/athena_cpu`, 32^3, to t = 6.6, one core each): K0M
(noise_tensor_scale = -1), K1P and K1M (damp_kappa1 = 1, scale +1 and -1), NK
(noise_kick_tensor = false), N16 (noise_nmax2 = 16 with the first 14 shells of both mode
files). Reference numbers written before: core-20261202-055747-6938015 (k1 = 1),
core-20261202-055852-367cbf7 (no kick), core-20261202-055908-d4883af (nmax2 = 16),
core-20261202-060002-50fd61e (the member itself).

P3 (damping, K1P). The reference with k1 = 1 gives rms M = 9.130e-12, 1.656e-11,
3.180e-11, 4.793e-11, 6.941e-12, 1.964e-12, 8.228e-13, 5.702e-13, 4.084e-13, 2.829e-13,
1.846e-13, 1.239e-13 at the dumps t = 0.54 to 6.04, that is 0.811, 0.598, 0.629, 1.012,
1.600, 2.399, 3.656, 5.359 times the reference without damping at t = 2.50, 3.04, 3.53,
4.03, 4.52, 5.01, 5.55, 6.04 (equal within 1 per cent before). So the damping makes the
ADM residual smaller for a while and LARGER later: Theta no longer freezes, it decays at
the slow rate of the pair (H, Theta), d_t H = -6 H_b H + 12 H_b k1 Theta, d_t Theta = H/2 -
2 k1 Theta, eigenvalue -0.83 at k1 = 1, H_b = 0.95 (for small k1: -k1; never the 2 k1 of
Theta alone), and drags H and M with it. Prediction: K1P against the reference with
k1 = 1: correlation >= 0.98 and ratio within [0.90, 1.10] at the ten dumps 0.54 <= t <=
5.01; rms M(K1P)/rms M(U32TO) within 10 per cent of the eight factors above at t = 2.50
to 5.01 (six dumps), and above 1.5 at t = 5.01. Refuted: the run's ratio at t = 5.01
below 1.5 (the damping would then simply damp), or a correlation below 0.90.

P4 (second-order TT field). Even part of gt_ij - delta_ij from the pairs (K1P, K1M) and
(U32TO, K0M), TT coefficients of the 1054 modes |n|^2 <= 64: relative rms difference
between k1 = 1 and k1 = 0 at most 1e-3 at each dump 0.54 <= t <= 5.01, while rms M
differs by the factors of P3. Refuted: above 1e-2. Also stated before the run: the even
TT part is not small against rounding (expected size: h^2 = 6e-12 against 1e-16).

P6 (slice alone, NK). With noise_kick_tensor = false the residual is the slice's,
propagated: the reference without source gives rms M = 6.40e-13, 1.36e-13, 9.49e-14,
5.84e-14, 3.18e-14, 1.51e-14 at t = 0.54 to 3.04. Prediction: correlation >= 0.95 and
ratio within [0.85, 1.15] at t = 0.54, 1.03, 1.52, 2.01 (later dumps are within a factor
ten of the rounding floor of the diagnostic, about 3e-15, and are not judged). This is
the test of the homogeneous system alone, from start values that are not small at the
high wave numbers. Refuted: a ratio outside [0.7, 1.4] or a correlation below 0.8 at one
of the four dumps.

P7 (cause of the 6 to 16 per cent, N16). If the lattice symbols are the cause, the run
with modes |n| <= 4 only must agree better: rms difference over rms at most 2e-2 at
every dump 0.54 <= t <= 4.03 (reference rms 9.13e-12, 1.65e-11, 8.92e-12, 2.47e-12,
1.01e-12, 4.19e-13, 2.02e-13, 9.9e-14). If it stays at 6 per cent or more after the modes
have entered (t >= 1.52), the cause is not the lattice and a term is missing.

P8 (even part of H, pairs). The even part of the Hamiltonian diagnostic, (H(+) + H(-))/2
of (U32TO, K0M), against the reference's H: correlation >= 0.95 and ratio within [0.85,
1.15] at 0.54 <= t <= 3.04 (reference rms 1.305e-11, 1.094e-11, 1.350e-11, 1.114e-11,
1.326e-12, 5.38e-13). Less sure than P2: the even part of the diagnostic also holds the
second-order part of its own stencil mismatch.

## Entry 3 (2026-12-01 22:04 to 22:17 PST): outcomes of P3, P4, P6, P7, P8 and of the unit tests

Runs: simulations core-20261202-060423-4badb3e (five members, 364 s each on one core,
closed and checksummed before any reading); analyses core-20261202-061040-c3a29dd (K1P),
core-20261202-061145-f018a5f (NK), core-20261202-061207-69adb7a (N16),
core-20261202-061334-e67d32b and core-20261202-061506-51185a7 (pairs); unit tests
core-20261202-060705-251159e (failed on a bound of mine) and core-20261202-060731-9fc10c6.
Figures looked at: `fig_k2_k1p_time.png` (the derivation with k1 = 1 passes through the
thirteen points of the run, the bend at t = 4 included), `fig_k2_pairs.png` (left: the TT
difference stays at 1e-4 while the difference of M rises from 6e-2 to 6; middle: the even
TT part of both runs on one curve, 2e-12 against 3e-6 of the first order; right: the even
H without its mean on the derivation's line; defect: the y label of the left panel was
cut, shortened in the script afterwards).

- **Unit tests.** U4: the four equations of the constraint subsystem follow symbolically
  (sympy, one Fourier mode, damping included) from the linearised right-hand sides of Z4c
  and energy-momentum conservation: all eight residuals are identically zero. U1 clone on
  a Friedmann slice 6e-15; U3 the kick correction cancels arbitrary sources to 4e-16; U5
  integrator against the wave solution 1e-10. U2 failed as first written: I had asked
  that the even part of M of the clone equal Q within 1e-5 at amplitude 2e-4 and it is
  2.1e-5; the orders are right (M - Q falls by 8.0005 on halving, its even part and the
  remainder of the even H by 16.000), and the test now judges the orders. In U2 the
  continuum form of Q differs from the mesh form by 8.5 per cent (16 cells, modes to
  |n| = 3): the product rule of the stencil matters once the modes are not low.
- **P3 held.** K1P against the reference with k1 = 1: correlation 0.98385 to 1.00000 and
  rms ratio 0.9494 to 1.0435 at the ten dumps 0.54 <= t <= 5.01 (bounds 0.98 and [0.90,
  1.10]); at t = 5.55 and 6.04 0.9988/0.9999 and 0.9985/0.9968. rms M(K1P)/rms M(U32TO) =
  0.813, 0.618, 0.632, 0.980, 1.554, 2.356 at t = 2.50 to 5.01 against the predicted
  0.811, 0.598, 0.629, 1.012, 1.600, 2.399 (largest deviation 3.4 per cent; bound 10),
  and 3.56, 4.95 at t = 5.55, 6.04 against 3.66, 5.36. So with damp_kappa1 = 1 the
  momentum residual is 2.4 times LARGER at t = 5 than without damping, as derived.
- **P4 held.** Even TT part of gt, 1054 modes: relative rms difference between k1 = 1 and
  k1 = 0 of 7.7e-5 to 1.5e-4 at 0.54 <= t <= 5.01 (bound 1e-3), 1.6e-4 to 5.8e-4 for all
  modes to |n|^2 = 225, 3.5e-5 to 1.7e-4 for the even TT part of At; the even part of M
  of the same pairs differs by 5 to 6 per cent before t = 2 and by 0.37 to 3.2 of its rms
  after (ratio 0.618 to 2.36). The difference of 1e-4 is rounding (gt is stored near
  one: 2e-16 against an even part of 2e-12), not a third-order effect, which would be
  3e-6. Size of the second-order TT part: 4.2e-13 at t = 0.54 rising to 2.0e-12, frozen
  from t = 4, against 3.3e-6 of the first order.
- **P6 held.** NK (slice alone): correlation 0.9985, 0.9891, 0.9904, 0.9887 and ratio
  0.9985, 0.9892, 0.9905, 0.9891 at t = 0.54 to 2.01 (bounds 0.95 and [0.85, 1.15]); the
  rms difference is 5 to 15 per cent, and the clone of the diagnostic from the dump's own
  variables already differs from the dump by 0.2 to 2.2 per cent there (rounding of a
  field of 1e-13).
- **P7 failed as written, held for t <= 3.04.** N16: rms difference over rms 3.8e-3,
  1.4e-3, 6.2e-3, 5.8e-3, 7.1e-3, 1.3e-2 at t = 0.54 to 3.04, then 2.5e-2 and 4.9e-2 at
  t = 3.53 and 4.03, above my bound 2e-2. I had not counted that the low-mode run's
  residual falls 30 times lower: from t = 3.5 the difference doubles each time the field
  halves (2.5e-2, 4.9e-2, 0.10, 0.19, 0.42), and the clone from the dump's own variables
  misses the dump by 6.0e-3, 1.4e-2, 2.8e-2, 5.2e-2, 0.13 at the same dumps: a floor of
  the measured field. What the run decides: with modes |n| <= 4 the difference is 0.6 to
  1.3 per cent after the modes have entered (1.52 <= t <= 3.04), against 6 to 16 per cent
  with |n| <= 8. The alternative "a term is missing" (6 per cent or more at t >= 1.52) is
  refuted; that the remainder is the lattice symbols of the propagation is consistent
  with it and not separated further [JUDGEMENT].
- **P8 failed as written; holds once the box mean is removed.** The even part of the
  Hamiltonian diagnostic is 2e-7 to 1e-6, uniform in space: the homogeneous background's
  own violation (the s = 0 part that Track E's amendment A4 subtracts), which I had not
  thought of. Without the box mean (reading added after the result, run
  core-20261202-061506-51185a7): correlation 0.9967 to 1.0000, ratio 0.9933 to 1.0016,
  rms difference 0.5 to 1.6 per cent to t = 2.01 and 4.6 to 8.1 per cent to t = 5.01. So
  the Hamiltonian residual is predicted as well as the momentum residual. Its mean at
  t = 0 is -3.2e-11: the energy of the tensor field that the slice leaves out of the
  Friedmann constraint.

## Entry 4 (2026-12-01 22:20 PST): prediction P5' for the scalar kick, before its runs

P5 of entry 0 needed the first-order scalar fields at every step. They are taken from the
run itself: two scalar-only runs SP, SM (`k2_runs.py`: the deck of U32S, noise_mode_scale =
+1 and -1, no tensor sector, dump_dcycle = 1 with dump_noise = true, to t = 1.26: 26
cycles), release executable. Analysis `k2_scalar.py` (to be written before the dumps are
read): at every cycle the kick increments sA_ij = fa (delta_ij I/3 - T_ij), sK = fk I,
sPi = fpi I from the dumped fields I_R, T_ij and the factors of the `.modes` header;
J_a = the momentum operator of the diagnostic applied to the increment (clone, with sA
made trace-free with gt and the momentum density -sPi D_a phi), J_H = (4/3) K sK -
2 At^ab sA_ab - 16 pi Pi sPi; even parts over the pair (the first-order parts are odd and
cancel); the constraint subsystem with K_b, chi_b the box means, started from the even
parts of M and of H (mean removed) of dump 0, Theta = Lam = 0 (the scalar slice has gt =
delta and Gam = 0), Runge-Kutta steps of two cycles.

Prediction: the even part of M of the pair, at every even cycle with 0.2 <= t <= 1.0,
agrees with this: correlation >= 0.98 and rms ratio within [0.90, 1.10]. The control
without sources leaves [0.80, 1.25] by t = 1.0 (otherwise the scalar kick is not tested,
only the propagation of the slice's residual). Refuted: a correlation below 0.90 or a
ratio outside [0.80, 1.25] at an even cycle in 0.2 <= t <= 1.0. What I do not know in
advance: the size of the scalar residual against the tensor one (the estimate is eps1 R^2
against h^2, of the same order since h^2 = 2 eps1 R^2 per polarisation pair), and how
much of the even part is slice and how much kick.

## Entry 5 (2026-12-01 22:18 to 22:23 PST): outcome of P5' (scalar kick)

Runs: core-20261202-061837-d1bf596 (failed at start: the deck has no `dump_dcycle` to
override on the command line; kept), core-20261202-061933-73ab34b (SP, SM with dump_dt =
0.02, 66 s each, 27 dumps each, closed), analysis core-20261202-062047-27c0b2b
(`k2_scalar.json`, `fig_k2_scalar.png`, looked at: the derivation's line passes through
the fourteen points, the slice-only control falls away from t = 0.3, the scatter at the
last time lies on the diagonal).

- **P5' held.** Even part of M of the pair against the constraint subsystem driven by the
  scalar kicks, twelve even cycles 0.098 <= t <= 1.178: correlation 0.99999 to 1.00000,
  rms ratio 0.9995 to 1.0005, rms difference over rms 1.3e-3 to 4.3e-3 (bounds 0.98 and
  [0.90, 1.10]). The last point (t = 1.260, a shortened last step that my uniform-step
  integrator does not allow for) has 1.6e-2 and is not judged.
- Control without sources: ratio 0.94 at t = 0.10, 0.66 at 0.29, 0.31 at 0.49, 0.057 at
  0.98 (correlation below 0.1 from t = 0.39): what is measured after t = 0.3 is the kick,
  not the slice. Without the couplings: ratio 0.72 to 0.94, correlation 0.93 to 0.997.
- Sizes (32^3, nmax2 = 64, inflection deck): even part of M 8.1e-12 at t = 0 (the scalar
  slice's own second-order residual; the tensor slice has 4.6e-12) and 1.0e-11 to 1.5e-11
  for 0.4 <= t <= 1.2; the odd part of M of one run is 2e-12 to 5e-12 (the first-order
  truncation of the evolution, zero at t = 0: 1.3e-15). The source J_a of the scalar kick
  is 2.3e-11 to 8.6e-11 per unit time; its first-order (odd) part at t = 0 is 6.7e-19:
  the scalar kick is consistent at first order to rounding and not at second.
- The better agreement than in the tensor test (1e-3 against 6e-2 at t = 2) has two
  reasons that this run does not separate: the first-order fields are those of the run
  itself, not continuum mode functions, and the window has let in only modes |n| <= 3 by
  t = 1.2.

Correction of locators in entry 0: the sentence of P1 on the first order is on line 392
of `PRD_v2.tex` (not 389), "linearized noise" on line 394; the assembly of the right-hand
sides is `z4c_calcrhs.cpp:629-688`.

## Entry 6 (2026-12-01 22:26 to 22:33 PST): the option is written after all; predictions before its first run

The document as pushed at 22:25 (commit before this entry) said the option of its section
8.4 was left to a ruling. Re-reading the task: it names the very choice (longitudinal
At_ij from the momentum constraint, Khat from the Hamiltonian constraint) and asks for
the option if it exists and is cheap; the non-uniqueness is a caveat to document, not a
reason to wait. So it is written: `athenak/src/scalar_field/scalar_field_kick2.cpp` (new
file: option `<scalar_field> noise_kick_consistent`, read only when present; work array
of the whole mesh, the momentum operator of the diagnostic applied to the increment,
line transforms copied from `particles/nrpic_newton_fft.cpp`, corrections cK and cA_ij
added in `ScalarField::Kick`). Hooks: `scalar_field.hpp` (one block of members after the
tensor block), `scalar_field.cpp` (one line after `NoiseInit(pin)`),
`scalar_field_noise.cpp` (one line in `Kick`), `CMakeLists.txt` (one line). No state, so
nothing in a restart file.

Predictions for the processor tests (32^3, the decks of entries 2 and 4 with the line
`noise_kick_consistent = true`; new executable; written before the build has finished):

Q0 (neutral). Option absent, new executable: the dumps of the tensor-only member (K0P,
t <= 6.6) have the bytes of Track E's U32TO dumps (release core-v0.11 executable), all
fourteen; and the regression of 75 items against the release processor build passes.

Q1 (the kick's residual is gone, tensor). Tensor-only run with the option (CKP): M of
the dumps is the slice's residual propagated without source: against the reference
without kick source (run core-20261202-055852-367cbf7: rms 6.40e-13, 1.36e-13, 9.49e-14,
5.84e-14 at t = 0.54 to 2.01) correlation >= 0.95 and ratio within [0.85, 1.15] at these
four dumps, that is rms M 14 to 800 times below the run without the option (9.13e-12,
1.66e-11, 3.17e-11, 4.80e-11). Refuted: rms M at t = 2.01 above 5e-13 (the correction
would then remove less than 99 per cent of the kick's part), or a correlation below 0.8.

Q2 (first order unchanged). Odd parts over the pairs (CKP, CKM) and (U32TO, K0M): TT
coefficients of gt_ij (1054 modes) equal within 1e-8 relative at every dump to t = 5.01
(the correction is second order and even; it reaches an odd part at third order, 1e-10).

Q3 (second-order TT field with and without). Even TT part of gt_ij of (CKP, CKM)
against (U32TO, K0M): relative rms difference at most 1e-3 at 0.54 <= t <= 5.01, as in
P4 (rounding 1e-4). Refuted: above 1e-2.

Q4 (a second-order scalar quantity does change). Even part of K minus its box mean, same
pairs: relative rms difference above 0.1 at one dump at least in 0.54 <= t <= 2.50. If
it is below 1e-2 everywhere, my statement that the correction moves second-order scalar
quantities by order one of the tensor-induced part is wrong.

Q5 (scalar kicks). Scalar-only pair with the option (SKP, SKM; dumps with the kick
fields at every cycle as SP, SM): the even part of M follows the source-free propagation
of its own slice residual: correlation >= 0.95 and ratio within [0.85, 1.15] at the even
cycles 0.1 <= t <= 1.0 (the column "no kicks" of `k2_scalar.py`, which for SP, SM gave
0.057 at t = 0.98). And the odd parts of phi and K of (SKP, SKM) equal those of (SP, SM)
within 1e-8.

Q6 (second-order scalar change, scalar sector). Even part of phi minus its box mean,
(SKP, SKM) against (SP, SM), at t = 0.98: relative rms change between 1e-4 and 0.3 (my
estimate is of order eps1 = 0.02; outside this bracket the estimate of section 8.3 of the
document is wrong by more than a factor ten).

## Entry 7 (2026-12-01 22:33 to 22:46 PST): first outcomes of the option; a step test before it runs

Build: `scripts/build_cpu.sh .work/build_cpu_nt` (incremental, RECONFIGURE=1, no warning
from the new file). Runs core-20261202-063108-8c3774b (N0P, CKP, CKM, SKP, SKM; closed),
analyses core-20261202-063807-e05edb4 (CKP against the source-free reference),
core-20261202-064107-ae576a1 (`k2_option.py`), core-20261202-064242-c237907 (`k2_scalar.py`
on SKP, SKM), core-20261202-064402-6f9db1a (`k2_left.py`).

- **Q0 (first half) held**: the 14 dumps of N0P have the bytes of Track E's U32TO.
- **Q1 failed.** With the option rms M of the tensor-only run is 1.10e-12, 1.14e-12,
  1.69e-12, 4.11e-12 at t = 0.54 to 2.01: 0.120, 0.069, 0.053, 0.086 of the run without
  it, not the slice's residual alone (6.4e-13 to 5.8e-14); correlation with the
  source-free reference 0.68, 0.24, 0.09, 0.02. My bound (rms at t = 2.01 below 5e-13)
  is missed by a factor 8. Later 0.23 (t = 2.50) and 0.11 to 0.15 (t >= 3.04).
- What is removed and what is left (`k2_left.py`, kick part = M minus the slice's part of
  the reference): the even part of H (box mean removed) falls from 6.60e-12 to 1.040e-12
  at t = 0.54 and equals the source-free reference (1.038e-12; correlation 0.9988), and
  0.4434e-12 against 0.4434e-12 at t = 1.03: the Hamiltonian source is cancelled. The
  longitudinal part of the kick part of M falls from 3.82e-12 to 2.6e-14 (t = 0.54) and
  6.83e-12 to 1.8e-14 (t = 1.03): cancelled within 0.7 per cent. The TRANSVERSE part
  falls from 8.44e-12 to 8.1e-13 and 1.51e-11 to 1.11e-12: a tenth of it stays. From
  t = 2.0 both parts stay at 5 to 20 per cent (the modes |n| = 8 are in).
- **Q2 held**: odd TT coefficients of gt change by 2.7e-11 to 8.1e-11 relative (bound
  1e-8). **Q3 held**: even TT part of gt changes by 0.9e-4 to 1.9e-4 (bound 1e-3; the
  rounding level of P4).
- **Q4 held, and with the opposite sign of what I pictured**: the even part of K (box
  mean removed) is 1.28e-13 without the option and 1.67e-12 with it at t = 0.54 (relative
  change 13; 6.8 to 8.5 at t = 1.03 to 2.01, about 1.1 from t = 3): the uncorrected run
  has almost no second-order K at all, the corrected one has the value the Hamiltonian
  constraint asks for. chi/<chi>: 4.4e-14 against 4.3e-13 (t = 0.54), 2.9e-13 against
  1.24e-12 frozen at late times. So a second-order scalar quantity of a tensor-only run
  changes by a factor 4 to 13 with the option.
- **Q5 held to t = 0.59, failed after.** Scalar pair with the option against the
  source-free propagation of its slice residual: correlation 0.999, 0.998, 0.996, 0.992,
  0.983, 0.962 and ratio 0.997 to 0.954 at t = 0.10 to 0.59; then 0.924, 0.871, 0.800,
  0.709 (t = 0.69 to 0.98). The even M falls from 1.20e-11 to 0.99e-12 at t = 0.98 (a
  factor 12), not to the 0.69e-12 of the slice alone. Odd parts: phi 0.7e-10 to 1.2e-10,
  K 0.4e-8 to 1.3e-8 relative: the K clause of my bound 1e-8 is missed at the first
  dumps by a factor 1.3 (the odd K is small against the uniform K, and the dump holds
  K, not its perturbation: rounding of 1e-16 on 3 against an odd part of 1e-8).
- **Q6: outside my bracket at most times.** Even part of phi (box mean removed) changes
  by 4.1e-2 at t = 0.10, 0.12 at 0.49, 0.46 at 0.88, 0.26 at 0.98, 0.09 at 1.18: at
  t = 0.98 it is inside [1e-4, 0.3], but it reaches 0.46: the estimate "order eps1" of
  section 8.3 of the document is too low by an order of magnitude; the second-order
  scalar field changes by ten to fifty per cent. Even K changes by a factor 1.5 to 6.7,
  even chi by 3 to 13.
- Cost on a processor, 32^3 with dumps: 386 s against 365 s (6 per cent).

Cause of the transverse remainder: not known. Not a wrong sign or factor of the solve
(the longitudinal part and H cancel within a per cent, through the same transforms). The
continuum subsystem (4.1) has no term that would regenerate a transverse M once its
source is cancelled, and the mesh's non-closing term is 4e-4 of the operator at the wave
numbers present at t = 0.54. Candidates: an effect of the step (the correction is formed
per stage from the stage's state; the trace of At is removed once per step), or a term
of the evolution of a vector-type second-order perturbation that I have not derived.

Step test, prediction before the run (members CD1, CD2: tensor only with the option,
Courant number 0.25 and 0.125, dumps every 0.09 to t = 0.62): leftover = rms of (M minus
the source-free reference) at the common dump times t = 0.098, 0.196, 0.295. If it is a
first-order effect of the step the ratio CD2/CD1 is 0.5 (within 0.1); of the scheme's
order, below 0.1; not a step effect, 1.0 (within 0.1). I do not know which; I guess 1.0.

Outcome of the step test (runs core-20261202-064647-28b2611, analyses
core-20261202-064810-a260536, core-20261202-064819-6b5a65e): rms M 3.270e-12, 2.393e-12,
1.784e-12 at Courant 0.25 and 3.269e-12, 2.393e-12, 1.784e-12 at 0.125 (t = 0.098, 0.196,
0.295); the remainder over the reference 0.1163, 0.2340, 0.3551 against 0.1165, 0.2343,
0.3555: ratio 1.00. Not a step effect (my guess held). Pattern (run
core-20261202-064944-875ef37): the remainder is transverse (3.8e-13 against 3.2e-14
longitudinal at t = 0.098; 8.2e-13 at t = 0.59) and its correlation with the transverse
parts of J[H, s], of Q[H, a], of the uncorrected kick part, of the slice part and of
Gam - Gamtd of the references is 0.05 to 0.30: a field of its own.

## Entry 8 (2026-12-01 22:52 PST): is the code's correction the reference's? prediction

Added `<scalar_field> noise_kick_consistent_report = N` (a log line with the rms of J_H,
cK, J_a - (2/3) D_a cK and cA_ij for the first N calls). Test: one cycle of the
tensor-only deck with the option (member CR1) and `k2_report.py`, which recomputes the
four numbers of the first call (t = 0) with `sf_kick2.py` from the t = 0 dump and the
reference's kick field. Prediction: all four agree within 1e-6 relative (the kick field
of the code equals the reference's synthesis to 1e-15, the operators are the same); if
one differs by a per cent or more, `scalar_field_kick2.cpp` has an error in that
quantity and the transverse remainder is probably that error.

## Entry 9 (2026-12-01 22:52 to 22:57 PST): the code is the reference; the remainder is the box mean of M

- **Entry 8's prediction held**: the report line of the first call (t = 0) of member CR1
  (run core-20261202-065158-fcc39b6) against `k2_report.py` (run
  core-20261202-065205-a66d959): rms J_H 1.583890691e-10, cK 3.959726726e-11, J_a - (2/3)
  D_a cK 1.772208534e-11, cA 1.499676520e-11, each within 3e-10 relative of the Python
  reference. `scalar_field_kick2.cpp` computes the reference's correction.
- The same run of the reference showed what I had missed: the full momentum operator
  applied to kick plus correction leaves 4.49e-12 (a quarter of 1.77e-11), and it is the
  wave vector zero. A divergence of a tensor field of a periodic box has no box mean, so
  no correction of At_ij can cancel the box mean of J_a; and J_a has one: for a tensor
  kick <J_a> = (1/2) <H_bc D_a s_bc> up to the product rule, the rate at which the
  realised wave field gains momentum. This is the integrability condition of the momentum
  constraint on the torus. My split into longitudinal and transverse parts had put the
  wave vector zero into "transverse".
- With the box mean separated (run core-20261202-065301-b45b446): |<M_a>| = 8.131e-13,
  1.114e-12, 1.659e-12, 2.686e-12 at t = 0.54 to 2.01, the same with and without the
  option to four digits, then 1.416e-12, 3.089e-13, 7.603e-14, 1.872e-14 (t = 2.50 to
  4.03): after the modes have entered it falls at the rate 2.86 = 3 H_b, as a^-3. The
  kick part at the other wave vectors: transverse 8.40e-12 without and 1.07e-14 with the
  option at t = 0.54 (0.13 per cent), 1.51e-11 and 7.8e-15 at t = 1.03 (0.05 per cent),
  2.89e-11 and 6.9e-14 at t = 1.52; longitudinal 3.82e-12 and 2.6e-14, 6.83e-12 and
  1.8e-14, 1.30e-11 and 2.8e-13.
- **Q1 judged again without the box mean** (reading added after the result; run
  core-20261202-065350-3897a46): rms M 6.341e-13 against the source-free reference
  6.332e-13 at t = 0.54 (correlation 0.9985, ratio 0.9986) and 1.362e-13 against 1.342e-13
  at t = 1.03 (0.985, 0.986): held at these two dumps. At t = 1.52 3.0e-13 against
  9.5e-14 (correlation 0.31) and at t = 2.01 3.11e-12 against 5.8e-14: failed. What is
  left there, as a fraction of the run without the option: 0.9 per cent (1.52), 6.5
  (2.01), 15 (2.50), 5.8 (3.04), 12 (3.53), 15 (4.03). These are the fractions by which
  the derivation missed the run WITHOUT the option at the same dumps (entry 1: 0.9, 6.4,
  15.7, 7.4, 7.9, 8.3 per cent), which entry 3 traced to the mesh (P7).
- So Q1 as written failed twice over: through the box mean, which I had forgotten, and
  after t = 1.5 through a remainder of 6 to 15 per cent that looks like the mesh
  remainder of P2 [JUDGEMENT until the run below].

Prediction for one more run (member C16: tensor only, modes |n| <= 4, with the option;
against the source-free reference with the same modes, box mean removed): if the later
remainder is the mesh's, then with low modes the inhomogeneous M follows the slice's
propagation: correlation >= 0.95 and ratio within [0.85, 1.15] at t = 0.54, 1.03, 1.52,
2.01 (the reference is 6e-13 to 6e-14 there; later it nears the rounding floor).
Refuted: a remainder of 5 per cent or more of the run without the option (N16: 8.9e-12
at t = 1.52, 2.47e-12 at t = 2.01) at t = 1.52 or 2.01.

## Entry 10 (2026-12-01 22:59 PST): the example deck, both sectors at once (prediction)

No test so far has run the option with the scalar and the tensor kicks together, and the
example deck of READY (`problems/scalar/usr_stochastic_consistent.athinput`) has not been
run at all. One pair with the final processor build: the example deck and its twin
without the option (`usr_stochastic_tensor.athinput`), to t = 1.26, a dump every 0.1
(`k2_example.py`). One run, not a pair of signs: M then holds its first-order part (the
discretisation error of the first-order kicks; in the scalar pair the odd part of M is
2.7e-12 to 4.9e-12 with and without the option), the second-order parts and the cross
terms.

Prediction: both runs end with status 0 and finite fields. rms M with the option over rms
M without: between 0.2 and 0.6 at t = 0.5 and between 0.1 and 0.45 at t = 1.0 (estimate
from the separate sectors: about 5e-12 against 1.4e-11 at t = 0.5 and 4.3e-12 against
2.0e-11 at t = 1.0; the first-order part 4e-12 is what limits the ratio). The first-order
fields differ by less than 1e-6 of their perturbation (phi and gt_xy); K and chi differ
by more, as second-order scalars against a first-order perturbation, below 1e-3.
Refuted: a ratio of 0.8 or more at t = 0.5 or t = 1.0 (the option does nothing when both
sectors run), a stop, a field that is not finite, or phi or gt_xy changed by 1e-4 or
more.

## Entry 11 (2026-12-01 23:03 PST): outcomes of entries 9 (C16) and 10 (example deck)

**C16** (run core-20261202-065503-ed3a6a1, tensor only, modes |n| <= 4, with the option;
analysis core-20261202-070121-7af6ac3, box mean removed, against the source-free
propagation of the slice's residual; `fig_k2_c16_nomean_time.png`, looked at):

| t | rms M of the run | reference | correlation | ratio |
|---|---|---|---|---|
| 0.54 | 6.341e-13 | 6.332e-13 | 0.9985 | 0.9986 |
| 1.03 | 1.362e-13 | 1.342e-13 | 0.9853 | 0.9858 |
| 1.52 | 1.077e-13 | 9.475e-14 | 0.8797 | 0.8799 |
| 2.01 | 5.927e-14 | 5.843e-14 | 0.9863 | 0.9858 |
| 2.50 | 3.292e-14 | 3.179e-14 | 0.9667 | 0.9658 |
| 3.04 | 1.625e-14 | 1.510e-14 | 0.9288 | 0.9294 |

- The prediction as written (correlation >= 0.95 and ratio in [0.85, 1.15] at the four
  dumps 0.54 to 2.01) **failed at one dump of four**: t = 1.52, correlation 0.88 (ratio
  0.88, inside). Held at 0.54, 1.03, 2.01.
- The refutation I had named (a remainder of 5 per cent or more of the run without the
  option) is **not met**: the difference from the reference is 5.1e-14 at t = 1.52 and
  9.8e-15 at t = 2.01, that is 0.6 and 0.4 per cent of the run without the option (N16:
  8.9e-12, 2.47e-12). With the modes |n|^2 <= 64 the same quantity is 0.9 per cent at
  t = 1.52 (2.9e-13 of 3.2e-11) and 6.5 per cent at t = 2.01. So what the option leaves
  from t = 2 on in the 64-shell run belongs to the modes |n| > 4 on 32 cells: this run
  could have shown the same 6 per cent and did not. Which property of those modes
  (truncation of the sixth-order differences at four to five cells per wavelength,
  aliasing of the products) is not separated.
- From t = 3.5 on the run sits on a floor of 5e-15 (rounding, as in P7) and the reference
  goes below it; the comparison ends there.
- At t = 1.52 both runs show an excess over the reference (C16 5.1e-14, CKP 2.9e-13);
  its cause is not looked into.

**Example deck, both sectors** (run core-20261202-065910-c91c748, `fig_k2_example.png`,
looked at): both runs exit 0, 73 s and 68 s for 26 cycles with a dump every second cycle,
every field finite.

| t | rms M with | without | ratio | rms H - <H> with | without | change of phi | gt_xy | K | chi |
|---|---|---|---|---|---|---|---|---|---|
| 0.15 | 9.633e-12 | 9.621e-12 | 1.001 | 3.44e-11 | 3.41e-11 | 1.3e-9 | 2.4e-7 | 4.3e-6 | 1.9e-7 |
| 0.54 | 5.473e-12 | 1.457e-11 | 0.376 | 2.21e-11 | 2.83e-11 | 1.9e-8 | 2.3e-6 | 7.6e-6 | 2.3e-6 |
| 1.03 | 4.961e-12 | 2.065e-11 | 0.240 | 2.84e-11 | 3.03e-11 | 5.8e-8 | 2.9e-6 | 5.2e-6 | 7.4e-6 |
| 1.23 | 5.145e-12 | 2.800e-11 | 0.184 | 7.41e-11 | 7.48e-11 | 7.2e-8 | 3.1e-6 | 5.7e-6 | 1.1e-5 |

- Ratio of M: 0.376 at t = 0.54 (predicted 0.2 to 0.6) and 0.240 at t = 1.03 (predicted
  0.1 to 0.45): **held**. The level 5e-12 that stays is what I had estimated from the
  first-order part of M (4e-12).
- phi within 7.2e-8 (below 1e-6): held. K and chi within 1.1e-5 (below 1e-3): held.
- gt_xy changes by 2.3e-6 to 3.1e-6 from t = 0.5 on, above the 1e-6 I had written and
  below the 1e-4 that would refute: **failed as written**. The measure was badly chosen:
  gt_xy of the run holds the longitudinal second-order part that the correction cA_ij
  feeds, relative to a first-order field that is of the order of the amplitude; the
  transverse-traceless first-order coefficients are the quantity of Q2 (2.7e-11 to
  8.1e-11) and were not recomputed for this pair.
- Not predicted: the Hamiltonian diagnostic of a single run with both sectors hardly
  changes (0.78 to 1.02 of the run without the option, 0.54 at one dump): it is
  dominated by a part that is first order in the amplitude (3.8e-11 at t = 0 on the
  slice, rising to 7.4e-11), the discretisation error of the first-order fields, which
  the option does not touch. The gain of the option in H is visible only in the even
  part of a pair (entry 9).

## Entry 12 (2026-12-01 23:05 PST): the final build without the option

- Regression of the final processor build (sha256 ce42dee0..., the source with
  `noise_kick_consistent_report`) against `core_nrpic_v11/athena_cpu`: REGRESSION PASS,
  75 of 75 items identical (run core-20261202-065741-454610c). The run of entry 6
  (core-20261202-063803-6da0635) had tested the build before the report line.
- The regression items hold no scalar-field deck. Prediction for one more comparison
  (`k2_neutral.py`): the member `without` of entry 10 (deck usr_stochastic_tensor.athinput,
  both sectors, option absent, final build) has the bytes of the same deck run with the
  release executable, every output file but the log. Refuted by one file that differs.

## Entry 13 (2026-12-01 23:12 PST): close of the item

- **Entry 12's prediction held**: the final build without the option writes 42 of 42
  output files of `usr_stochastic_tensor.athinput` (both sectors, t = 1.26, 13 dumps) with
  the bytes of `core_nrpic_v11/athena_cpu` (run core-20261202-070349-9bf5e47).
- Published: `scratch/core/exe/core_kick-order2/` (`athena_cpu` sha256 ce42dee0...,
  `athena_gpu` sha256 1c79b176..., COMMIT, SHA256SUMS, READY, `examples/`). The card
  executable compiled (nvcc, exit 0) and has run on no card: no card time was named for
  this item and no card run was queued.
- Posts: to E-stoch-inf and to orch (outbox, slug kick-second-order).
- Interface text `tracks/core/interfaces/kick_second_order.md` rewritten for the option
  (sections 0, 8, 10, 11); the version pushed at 22:25 said the option was not written.

Failed as written, in one list: U2's absolute bound (orders right); P7 after t = 3
(rounding floor); P8 with the box mean of H in; Q1 (the box mean of M, which I had
forgotten, and the remainder from t = 1.5); Q5 with the box mean in after t = 0.6; the
estimate "order eps1" of Q6 (too low by ten); C16 at one dump of four (correlation 0.88
at t = 1.52); the bound on gt_xy of the example pair (2.3e-6 to 3.1e-6 against 1e-6).

Not done: a corrected initial slice; anything about the box mean of M; the option on a
card, with several MeshBlocks, with noise_level 1 or 2, with lattice mode functions,
after a restart, on a mesh other than 32^3; the gauge formula (9.1) against a source and
as an analysis tool; the second-order TT reference; the effect of the option on Track
E's delta N statistics; a check by a second agent.

Disk (from the run manifests; nothing deleted; `tracks/core/DISK.md` is the lead's file
and was not touched): 36 run directories of this item under `scratch/core/`, 18.47 GB.

| run directory | size | what |
|---|---|---|
| core-20261202-060423-4badb3e | 0.62 GB | K0M K1P K1M NK N16 (dumps) |
| core-20261202-061933-73ab34b | 0.45 GB | scalar pair SP SM (a dump per cycle) |
| core-20261202-063108-8c3774b | 0.82 GB | N0P CKP CKM SKP SKM (dumps) |
| core-20261202-063803-6da0635 | 8.02 GB | regression of the build before the report line (both executables' outputs) |
| core-20261202-064647-28b2611 | 0.15 GB | CD1 CD2 (step test) |
| core-20261202-065158-fcc39b6 | 0.04 GB | CR1 (report line) |
| core-20261202-065503-ed3a6a1 | 0.12 GB | C16 |
| core-20261202-065741-454610c | 8.02 GB | regression of the final build |
| core-20261202-065910-c91c748 | 0.15 GB | example deck and its twin |
| core-20261202-070349-9bf5e47 | 0.08 GB | release executable on the twin deck |
| 26 analysis and reference runs (JSON, figures) | 9.1 MB together | two of them failed runs kept on record (core-20261202-060705-251159e, -061837-d1bf596) |

Also: `scratch/core/exe/core_kick-order2/` 0.40 GB; build trees `.work/build_cpu_nt` and
`.work/build_gpu_nt` of the worktree (not in git); `scratch/core/tmp/` three logs and two
post drafts. The two regression directories hold the outputs of both executables for 75
items and are the first candidates if space is needed (16.0 GB; their verdict is in
`summary.json`, their checksums in the manifests).

## Entry 14 (2026-12-02 00:57 to 01:03 PST, second round): merge, plan, predictions before any run

Session of batch 59 (task: continue without new derivation). `git merge --no-edit main`
(15abbe339): release core-v0.12 is on main; `git diff core-v0.12 -- athenak` shows only
`scalar_field/scalar_field_kick2.cpp` (new, 604 lines) and the hook lines of entry 6:
`CMakeLists.txt` (+1), `scalar_field.cpp` (+1), `scalar_field.hpp` (+18),
`scalar_field_noise.cpp` (+1). Fresh builds from the merged tree: `.work/build_cpu_k2b`
(done, no warning from the new file) and `.work/build_gpu_k2b` (running). New scripts:
`analysis/kick_order2/k2b_runs.py` (cases below); `k2_tensor.py` takes `--nroot`, `--modes`,
`--save-fields`; trimmed mode files `inputs/modes_{,tensor_}usr_n48.txt` (the 41 shells
n2 <= 48 of the n64 files, rows unchanged).

R1 (regression). `regress_v04.py --base .work/build_cpu_v12/src/athena --new
.work/build_cpu_k2b/src/athena`: REGRESSION PASS, 75 of 75 identical. Refuted by one item
that differs (the merge would then have changed what the option-free path computes).

Item (3), the remainder of 6 to 16 per cent (entries 1, 9, 11). Two causes are on the
table, both properties of the modes |n| > 4 on 32 cells: (T) truncation of the differences
(the code's first and second differences against the first-difference symbol that the
reference uses everywhere, and the code's own dispersion of the first-order modes at
k h up to pi/2), smooth in k h; (N) the products at the Nyquist plane: two first-order
modes with a component 8 (only the shell n2 = 64 has one; n2 = 49 to 63 reach 7) give
second-order content with a component 15 or 16, where the first difference vanishes and
the second does not. A third, (X) a term missing in the derivation, was refuted for the
run without the option by N16 (entry 3) and is tested again here. Runs (one core each,
release-merged processor build): R64N (64 cells, the same 54 shells n2 <= 64, option
absent, to t = 3.1), R64C (the same with the option), R32T (32 cells, the 41 shells
n2 <= 48, option absent, to t = 3.6), R32TC (the same with the option). Quantity: rel =
rms(prediction - run)/rms(run) of M_a, against `k2_tensor.py` (full prediction, box mean
in) for the runs without the option; against the source-free propagation of the slice
(`--no-kicks --demean`) for the runs with it, as a fraction of the rms of M of the run
without the option at the same dump (entry 9's measure).

- P10 (R64N, mesh against a missing term): the largest rel over the dumps 2.0 <= t <= 3.1
  is at most 3e-2 (32 cells: 6.4e-2, 0.157, 7.4e-2 at t = 2.01, 2.50, 3.04). Both (T) and
  (N) predict this; my estimate under (T): a factor 2^-3.4 = 0.1 from the exponent that
  C16 against the full run suggests (0.6 against 6.5 per cent with the top wave number
  halved), so 0.6 to 1.5 per cent. Refuted, and (X) back on the table: rel >= 6e-2 at any
  of these dumps.
- P11 (R32T, truncation against the Nyquist products): no second-order content reaches a
  component above 12, so (N) predicts the low-mode level of N16 and C16: largest rel over
  1.5 <= t <= 3.6 at most 1.5e-2. (T) predicts a reduction by the ratio of top wave
  numbers to the power 3.4, (48/64)^1.7 = 0.61: largest rel between 2.5e-2 and 1.2e-1.
  Decision: in [2.5e-2, 1.2e-1] -> (T), (N) not needed; at most 1.5e-2 -> (N); between
  -> not separated; above 1.2e-1 -> neither as stated.
- P12 (R64C, R32TC: the same with the option): the inhomogeneous M follows the
  slice's source-free propagation, correlation >= 0.95 and ratio in [0.85, 1.15], at the
  first two dumps (t near 0.5 and 1.0) of both runs; the fraction of what is left (run
  minus reference, over the rms of M of the twin without the option) at 2.0 <= t <= 3.1
  is at most 2e-2 on 64 cells (32 cells, 54 shells: 6.5, 15, 5.8 per cent) and for R32TC
  follows P11's verdict (the same bracket as R32T's rel, within a factor 2).
- What I do not know: whether the reference's own synthesis on 64 cells keeps its 1e-4
  agreement with the slice (P1 analogue; it will be printed and is a precondition: if the
  synthesised slice misses the dump by more than 1e-3, P10 to P12 are not judged).

Predictions for the cases of item (2) and for the card check follow in entry 15 before
those runs start.

## Entry 15 (2026-12-02 01:04 to 01:06 PST): predictions for the cases of item (2), before their runs

All 32^3 with the merged processor build, the deck of entry 2 (`k2b_runs.py`); runs of
both sectors set noise_mode_scale = 1. A dump holds one record per MeshBlock, so "the
same bytes" for two decompositions means: every field of every dump, assembled on the
mesh, equal value for value (64-bit patterns); the files themselves differ by their
headers. Reading: `k2b_cases.py`.

- Q7 (several MeshBlocks). MB1 (one MeshBlock of 32^3) against MB8 (eight of 16^3), both
  sectors with the option, to t = 1.03, dumps every 0.25: every field of every dump
  identical. The same for MB1N against MB8N (option absent), which I have not seen
  tested for this deck either: the kicks and the correction are pointwise or read the
  mesh array through the offsets of the MeshBlocks, the box mean that enters the
  lockstep at level 0 is that of a lapse equal to one, and sums of ones do not depend on
  the order. The records (`.sf.hst`, `.sf.con.hst`, `.sf.tens.hst`) hold box sums over
  MeshBlocks and may differ in the last bits: reported, not judged. Refuted: one field of
  one dump of MB1/MB8 that differs while MB1N/MB8N agree (a defect of the offsets). If
  MB1N/MB8N already differ, the option is judged by its largest difference not exceeding
  ten times theirs.
- Q8 (restart). RSA (both sectors, option, to t = 1.03, restart files every 0.5) and RSB
  (continued with `-r` from RSA's restart file of t = 0.5): every dump RSB writes equals
  RSA's dump of the same number in every field, and the `.modes` and `.tmodes` files of
  those dumps are identical byte for byte. The option holds no state (its tables are built
  at the first call). Refuted by one value or one byte that differs.
- Q9 (`noise_tensor_mode_eq = lattice`). CL (tensor only, option) and NL (without), to
  t = 2.1: (a) the slice (dump 0) of CL equals that of CKP (round 1, shells, run
  core-20261202-063108-8c3774b) in every field: the mode equation changes the lockstep
  after t = 0 only; (b) rms of M without its box mean, CL over NL: at most 0.12 at the dump
  near t = 0.5 and at most 0.02 near t = 1.0 (shells, round 1: 6.34e-13 against the run
  without the option, i.e. 0.07 and 0.008); (c) CL's dumps at t > 0 differ from CKP's (the
  lattice kicks differ from the shell kicks at first order by the stencil's dispersion, up
  to 1.8 per cent in k^2 at the top shell). Refuted: (a) any difference, (b) a ratio above
  0.3 at either dump.
- Q10 (`noise_level = 1`, scalar pair with the option, S1P and S1M, dumps at every cycle to
  t = 1.26): judged as Q5 without the box mean (`k2_scalar.py S1P S1M`): the even part of
  M follows the source-free propagation of its own slice residual, correlation >= 0.95
  and ratio in [0.85, 1.15] at every even cycle with 0.1 <= t <= 1.0. Level 1 changes the
  kick factors through box means of the mesh (uniform), which the option reads per stage.
  Refuted: a correlation below 0.9 or a ratio outside [0.8, 1.25] at one such cycle.
- Q11 (64 cells): R64C of entry 14 (P12).
- Q12 (both sectors, a pair of signs: BP, BM with the option; BNP, BNM without; both
  noise_mode_scale and noise_tensor_scale flipped together; to t = 1.26, dumps every
  0.1): (a) rms of the even part of M without its box mean, with over without: at most
  0.15 at the dump near t = 0.5 and at most 0.1 at the dumps from t = 1.0 on (the even part
  holds the scalar x scalar, tensor x tensor and scalar x tensor terms; the correction is
  built from the whole state, so it removes all three); (b) the odd parts (first order) of
  phi and gt_xy change by at most 1e-8 relative, the odd part of M by at most 1e-3 (it is
  the discretisation error of the first-order fields; the correction is even); (c) the
  even part of K without its box mean changes by more than a factor 2 at t = 0.5 (Q4 and
  Q6: second-order scalars move by order one). Refuted: (a) a ratio above 0.3 at t >= 1.0,
  or (b) an odd change above ten times its bound.
- Rounding realisations for the card check (item 4): BPu, BPd, BMu, BMd (the pair with
  `cfl_number` 0.25 (1 +- 1e-12)) and C64u, C64d (64 cells, tensor only with the option,
  to t = 1.55, the base being R64C). Expected: every dump after t = 0 differs from its
  base in the last bits (the step enters every stage); rms of (M - M_base) over rms M_base
  between 1e-14 and 1e-2 at every dump (the v0.11 record: 0.39 for M at t = 5.7 where M
  sits near its rounding floor; here M is far above the floor at t <= 1.55).

## Entry 16 (2026-12-02 01:20 to 01:23 PST): the card check, its clauses written before the entry is queued

One queue entry (label core-k2-card, priority 2, from this worktree), list
`analysis/kick_order2/card.list`, executable `scratch/core/exe/core_kick-order2b/athena_gpu`
(published only if R1 holds), three labels in one job: C_BP and C_BM (both sectors with the
option, the pair of signs, 32^3, to t = 1.26, a dump every 0.1: the processor members BP, BM
of entry 15) and C_64 (tensor only with the option, 64^3, to t = 1.55: the processor member
R64C of entry 14, compared where both have dumps, t near 0.5, 1.0, 1.5). Request 0.25
card-hours, wall 30 min; expected use a few card-minutes (32^3 cases of 26 cycles, one 64^3
case of about 63 cycles). Disk: C_BP and C_BM 13 dumps of 7.1 MB each, C_64 four of 57 MB:
about 0.45 GB. Reader `k2b_card.py` (committed e4c60a3, before any card output exists).

Clauses, card against processor (decision 0063 item 2); every quantity that rounding moves
is judged against two processor realisations with `cfl_number` 0.25 (1 +- 1e-12), BPu, BPd,
BMu, BMd (32^3) and C64u, C64d (64^3), which run now on processors (decisions 0067, 0068):

- K1 (first-order fields): phi and gt_xy (C_64: gt_xy and At_xy), rms(card - processor) over
  the rms of the processor's field without its mean, at every common dump: at most three
  times the larger of the two realisations' value (floor 1e-12), and at most 1e-8 in any
  case.
- K2 (the momentum constraint field, which the option makes small and rounding moves): d =
  rms(M - M_proc)/rms(M_proc) over all common dumps of the three labels; (i) the median of
  d(card) at most three times the median of the larger realisation's d; (ii) the largest
  d(card) at most three times the largest realisation's d.
- K3 (the records `.sf.con.hst`, columns rms(H) and rms|M|, every common cycle, each label):
  the same two parts (i) and (ii) for the relative difference from the processor run.
- K4 (the option does on the card what it does on the processor): q = rms of the even part
  of M without its box mean of the card pair over that of the processor pair without the
  option (BNP, BNM); at every common dump after t = 0, |q_card/q_proc - 1| at most three
  times the larger realisation's deviation, floor 1e-6.
- K5: every label reaches its tlim with finite fields.

Expectation, written so that it can fail: all five hold. The v0.11 card check had the
transverse-traceless coefficients within 1e-10 and the constraint records within the
processor's own spread (`noise_tensor.md`, card row); the option adds a reduction-free
transform (no atomics, no sums whose order the card changes, except the report line, which
is off here), so I expect the card's differences to be of the realisations' size. What
could fail: K2/K3 if the card's transforms round differently in a way that accumulates
(the mixed-radix kernel on the card is the processor's code under Kokkos CUDA, with fused
multiply-adds that the processor build does not use), K1's absolute bound 1e-8 if the card's
first-order fields drift more than the v0.11 record. If any clause fails, the release line
reads HELD FOR RULING and the difference is searched as a defect.

## Entry 17 (2026-12-02 01:33 PST): R1, Q7 outcomes; publication; the card entry queued

- **R1 held.** Regression of `.work/build_cpu_k2b` (option absent) against
  `.work/build_cpu_v12`: REGRESSION PASS, 75 of 75 items identical (run
  core-20261202-092303-b6d2e0d, 2 cores, 8.0 GB of outputs of both executables).
- **Q7 held.** One MeshBlock against eight (both sectors, t <= 1.03, five dumps; run
  core-20261202-090655-8f44089, read by core-20261202-091213-48985bc, figure
  `fig_k2b_cases.png` looked at: both comparisons on the line "fraction identical = 1"):
  with the option every field of every dump identical (5 of 5 dumps, largest difference
  0), the `.modes` and `.tmodes` files identical (10 of 10); without the option the same.
  The record files differ in every row (0 of 22 equal in `.sf.hst`, `.sf.con.hst`,
  `.sf.tens.hst`): box sums over MeshBlocks in another order, as written beforehand; their
  size is in the second reading (entry 18).
- Failed run on record: core-20261202-091208-e4c60a3 (RSB, CL, NL): the directory of RSA
  was handed to `k2b_runs.py` in an environment variable that `nrpic-run` does not pass;
  RSB stopped at start, CL ran, NL was cancelled. Rerun with `--rsa` as
  core-20261202-092300-06ccb87 (all three exit 0).
- Published `scratch/core/exe/core_kick-order2b/` (athena_cpu sha256 7fca989e..., athena_gpu
  b85c633f..., COMMIT, SHA256SUMS, examples; READY follows with the outcomes).
- **Card entry queued: q0156** (label core-k2-card, priority 2), list `card.list`, 0.25
  card-hours requested (a few card-minutes expected), about 0.45 GB of outputs. Eight
  entries wait ahead of it (seven at priority 2); not waited for.

## Entry 18 (2026-12-02 01:35 PST): outcomes of Q8, Q9, Q12

Readings: core-20261202-093347-76f0ab0 (bytes and lattice; figure `fig_k2b_cases.png`
looked at: MeshBlocks and restart on the line "all identical", the lattice run with the
option falls to 6.3e-13 and 1.4e-13 and rises again at t = 2 while the run without rises
steadily), core-20261202-093423-1bc9618, core-20261202-093454-d53726f (pair, with the absolute changes) and core-20261202-093511-3acf28a (pair; see below), the failed reading
core-20261202-093501-2a11deb (time tolerance 1e-12 too tight for the step realisations,
whose times differ by 1e-12 relative; loosened to 1e-9 and rerun).

- **Q7 records.** One against eight MeshBlocks: `.sf.hst` and `.sf.tens.hst` rows differ by
  at most 1.1e-14 and 1.3e-14 relative, `.sf.con.hst` by 5.3e-3 relative in its worst
  column, with and without the option alike (5.32103582830635e-3 both): the signed box
  means of H and M_a, sums of terms of both signs near zero. Not judged (as written).
- **Q8 held.** RSB, continued with `-r` from RSA's restart file of t = 0.5 (run
  core-20261202-092300-06ccb87): its two dumps (t = 0.785, 1.03) equal RSA's in every field,
  their `.modes` and `.tmodes` files are identical (4 of 4), and the 10 record rows after
  the restart are identical in all three record files.
- **Q9 held.** (a) the slice of CL equals CKP's in 27 of 27 fields; (b) rms M without box
  mean, CL over NL: 0.0698 at t = 0.54 (bound 0.12) and 0.0082 at t = 1.03 (bound 0.02),
  then 0.0095 (1.52) and 0.065 (2.01); (c) CL's later dumps differ from CKP's (largest
  field difference 4.3e-12 at t = 0.54 growing to 8.1e-8 at t = 2.01). Not predicted:
  CL's rms M without box mean equals CKP's (shells) to four digits at t = 0.54, 1.03, 1.52,
  2.01 (6.341e-13, 1.362e-13, 3.017e-13, 3.121e-12 against 6.341e-13, 1.362e-13, 3.0e-13,
  3.11e-12): the remainder at t = 2 does not come from the dispersion of the shell mode
  functions (which `lattice` removes) [measured; what it says about item (3) waits for
  P10, P11].
- **Q12: (a) failed as written at t = 0.54, held from t = 1.0; (b) failed as written for the
  odd part of M, held for phi and gt_xy; (c) held.** Both sectors, pairs of signs (run
  core-20261202-092323-2023478): rms of the even part of M without box mean, with over
  without the option: 0.995 (t = 0.15), 0.722, 0.429, 0.316, **0.219 at t = 0.54 (bound
  0.15)**, 0.151, 0.096, 0.058, 0.040, 0.029 (t = 1.03; bound 0.1), 0.019, 0.013 (t = 1.23).
  The fall is slower than I assumed at t = 0.5: the even part at t = 0.54 is 3.0e-12
  against the 1.4e-11 without, i.e. what is left is the slice's residual (1.05e-11 at
  t = 0) still decaying, not the kicks. The odd parts: phi 9.4e-11 to 1.2e-10, gt_xy 1.0e-10
  to 3.3e-10 relative (bound 1e-8: held); **M 3.9e-3 to 2.1e-2 relative (bound 1e-3; above
  the refuting ten times at t = 0.15 to 0.34)**, i.e. 1.8e-14 to 4.3e-14 absolute against an
  odd M of 1.8e-12 to 5.1e-12. Even K without box mean: 3.2e-12 to 6.2e-12 with against
  4.6e-13 to 1.7e-12 without (factor 2.2 to 7 at t <= 0.54; (c) asked for more than 2 at
  t = 0.5: held).
- **The odd change of M is rounding, tested.** The pair whose step differs by 1e-12
  (BPu, BMu against BP, BM, run core-20261202-093511-3acf28a) changes the odd part of M by 3.7e-3
  to 2.0e-2 relative (1.7e-14 to 4.1e-14 absolute), phi by 1.0e-10 to 1.2e-10 and gt_xy by
  3.9e-11 to 3.0e-10: the same sizes as the option's changes at every dump. This run
  could have shown an option-made change above the rounding spread and did not. My bound
  1e-3 was written without knowing that the odd part of M is a field of 2e-12 to 5e-12
  computed as differences of a metric of size 1/chi (rounding 2e-14 to 4e-14).

## Entry 19 (2026-12-02 01:36 PST): prediction for one more neutrality run

The regression items hold no scalar-field deck; round 1 compared the option-free path on
`usr_stochastic_tensor.athinput` against core-v0.11. Now against core-v0.12: BNPv12, the
deck and overrides of BNP (both sectors, option absent, 32^3, to t = 1.26, 13 dumps) run
with `.work/build_cpu_v12`. Prediction: every field of every dump identical to BNP's, the
`.modes` and `.tmodes` files identical, and every record row identical (same
decomposition, same executable source but for the option's file). Refuted by one value.

## Entry 20 (2026-12-02 01:39 PST): outcomes of Q10 and of entry 19

- **Q10 held.** Scalar pair with the option at `noise_level = 1` (S1P, S1M, run
  core-20261202-093414-734bd7a, read by core-20261202-093719-6618e87, `fig_k2_scalar.png`
  looked at: the even part of M lies on the source-free line until t = 0.7 and then on the
  plateau of its box mean, 7e-13; the derivation with the kick sources climbs away from
  it). Without the box mean: ratio 0.9989 to 0.9998 and correlation 0.9997 to 1.0000 at the
  even cycles 0.1 <= t <= 1.0 (bounds 0.95 and [0.85, 1.15]); 0.9981/0.9981 at t = 1.18 and
  0.9933/0.9935 at t = 1.26. The box mean of the even M is 6.3e-13 to 8.4e-13, as at level 0.
- **Entry 19 held.** BNP (merged branch, option absent) against BNPv12 (release core-v0.12,
  run core-20261202-093747-2deba0b), read by core-20261202-093909-bfeebdf (k2b_cases bytes): 13 of 13
  dumps identical in every field (dump 12 identical as a file, `cmp`), 26 of 26 `.modes`
  and `.tmodes` files identical, 27 of 27 rows of each record file identical.

## Entry 21 (2026-12-02 01:46 PST): P11 and the 41-shell part of P12

Runs: R32T, R32TC (core-20261202-093414-734bd7a, 32 cells, the 41 shells n2 <= 48, 207 s
and 226 s on one core); readings core-20261202-094420-5fa6f85 (R32T against the full
derivation, `--nmax2 48 --modes ...n48`, fields saved) and core-20261202-094534-8a7f779
(R32TC against the source-free propagation, box mean removed). The baseline of the 54
shells was read again with the same script (core-20261202-093600-4272be1, U32TO): rel
6.4e-2, 0.157, 7.4e-2, 7.85e-2 at t = 2.01, 2.50, 3.04, 3.53, as in entry 1. Precondition
held: the synthesised slice equals R32T's within 4.4e-16 (gt) and 5.7e-16 (At); P1 analogue
2.1e-4.

- **P11: (T), not (N).** R32T against the derivation, rel = rms(pred - run)/rms(run):
  3.8e-3, 1.4e-3, 9.1e-3 at t = 0.54, 1.03, 1.52; **6.26e-2, 6.79e-2, 3.94e-2, 3.88e-2 at t =
  2.01, 2.50, 3.04, 3.53**; correlation >= 0.9978, ratio 0.987 to 1.012. Largest rel over
  1.5 <= t <= 3.6: 6.79e-2, inside the bracket [2.5e-2, 1.2e-1] I gave to (T); (N) had
  predicted at most 1.5e-2 and is refuted as the cause of the remainder: with no
  second-order content above a component of 12 (Nyquist 16) the remainder stays at 4 to 7
  per cent. Removing the 13 top shells halves the peak (0.157 -> 0.068 at t = 2.50) and
  leaves t = 2.01 unchanged (6.4e-2 -> 6.3e-2).
- **P12, R32TC:** the first clause held (correlation 0.9984, 0.9850 and ratio 0.9985, 0.9855
  at t = 0.54, 1.03); what is left from t = 1.5 on, rms(run - reference) over the rms of
  M of R32T: 0.95, 6.2, 4.4, 5.9, 9.2 per cent at t = 1.52, 2.01, 2.50, 3.04, 3.53 (54
  shells, entry 9: 0.9, 6.5, 15, 5.8, 12): inside the (T) bracket, but the clause "within a
  factor 2 of R32T's rel" **fails at t = 3.53** (9.2 against 3.9 per cent; factor 2.4).
- Whether the remainder is the mesh at all (against a missing term, X) is P10: R64N.

## Entry 22 (2026-12-02 01:52 PST): the card reader tested; clause K1's absolute cap dropped before any card output exists

Test of `k2b_card.py` with processor realisations standing in for the card (C_BP = BPd, C_BM
= BMd; run core-20261202-095204-1b9f396): K2, K3, K4, K5 hold, as they must; **K1 fails**,
on its absolute cap: the step change of 1e-12 alone moves phi by 3.9e-8 to 7.2e-8 of its
perturbation (gt_xy by 2.4e-10 to 4.3e-10), above the cap of 1e-8 that entry 16 wrote "in
any case". That cap was a guess of mine, not a measured spread, and the realisations show
it is below the processor's own rounding: the lesson of decisions 0067 and 0068 applied to
my own clause. Restated now, dated 2026-12-02 01:52 PST, while q0156 is still waiting (state
"waiting"; no card output exists): **K1 = at every common dump, rms(card - processor) over
rms of the processor's field without its mean at most three times the larger realisation's
value (floor 1e-12)**; the absolute cap is dropped. The other clauses stand as written in
entry 16. Reader changed accordingly (this commit).

## Entry 23 (2026-12-02 01:58 PST): P10 held: the remainder is the mesh; per-shell reading

- **P10 held.** R64N (64 cells, the same 54 shells, option absent; run
  core-20261202-090410-9302835, 2841 s on one core) against the derivation on 64 cells
  (core-20261202-095150-59d2a8a; precondition held: synthesised slice within 4.4e-16 and
  6.2e-16, P1 analogue 4.2e-4): rel = 2.5e-3, 7.9e-3, 6.7e-3 at t = 2.01, 2.50, 3.02 (bound
  3e-2; the refutation, 6e-2, is not met), against 6.4e-2, 0.157, 7.4e-2 on 32 cells: a
  factor 26, 20, 11 on halving the cell, i.e. an order of 3.5 to 4.7. A term missing in the
  derivation (X) would have left 6 to 16 per cent on 64 cells; it is refuted for the second
  time. My estimate under (T) (0.6 to 1.5 per cent, from an order 3.4) was close, a little
  high at t = 2.01.
- Not predicted: at t = 0.52 the 64-cell rel is 2.1e-2 (32 cells: 3.8e-3 at t = 0.54),
  falling to 7.5e-3 and 2.4e-3 at t = 1.01, 1.52; correlation 0.9998. Its size, 1.9e-13
  absolute, is that of the odd rounding floor of M on 64^3 that Track E measured (4.7 to 6.4
  times the 32^3 floor of up to 2.3e-14, `noise_tensor.md`, constraints row) [JUDGEMENT; not
  tested].
- **Per shell** (`k2_shells.py`, run core-20261202-095738-b6fea6a, `fig_k2_shells.png` looked
  at): the relative remainder per shell of the second-order field rises steeply with k h
  (from 1e-2 at k h = 1.2 to 0.3 at k h = 2.6 at t = 2.50; slope about 4) and the three runs,
  32 cells with 54 and with 41 shells and 64 cells with 54 shells, lie on one curve against
  k h where they overlap (k h = 1.2 to 1.6); on 64 cells the second-order content ends at
  k h = 1.6, so its remainder stays small. The share of the difference's power next to the
  Nyquist plane (a component >= N/2 - 1) is 0.1 to 1.0 per cent on 32 cells. Shells above
  the second-order content (the run has no power there) read 1 and mean nothing. This
  reading was not predicted; it agrees with P10 and P11 and is reported, not judged.
- **Cause, named after P10 and P11 could have failed and did not:** the remainder of 6 to 16
  per cent is truncation of the mesh's differences acting on the second-order field at
  k h above 1 (on 32 cells the products of the modes |n| = 6 to 8 reach k h = 2 to 3), not
  the products at the Nyquist plane and not a missing term. Which differences (the code's
  second differences against the first-difference symbol of the reference, or the
  dispersion of the first-order fields) is not separated; with the option the remainder is
  the same with `lattice` mode functions, which remove the first-order dispersion (entry 18)
  [JUDGEMENT: so the first-order dispersion is not the main part]. No new derivation was
  made.
- Cost of the option at 64^3: R64C 3189 s against R64N 2841 s for the same run to t = 3.1
  (12 per cent; both on one core, side by side, load 40 to 55).

## Entry 24 (2026-12-02 02:01 PST): P12 on 64 cells

R64C (64 cells, 54 shells, with the option; run core-20261202-090410-9302835) against the
source-free propagation of the slice, box mean removed (core-20261202-095809-9d6d1cd):
correlation and ratio 0.9636/0.9636 at t = 0.52 (held), **0.751/0.751 at t = 1.01 (failed
as written)**, then 0.77, 0.44, 0.55, 0.54. The rms of the run is 7.2e-13, 1.85e-13,
1.23e-13, 1.32e-13, 5.8e-14, 2.9e-14 at t = 0.52 to 3.02; the difference from the
reference 1.9e-13 at t = 0.52 and 1.2e-13 at t = 1.01, i.e. the same 1e-13 to 2e-13 that R64N
left at t = 0.52 without the option (entry 23): on 64 cells the option takes M down to the
level where this floor dominates [JUDGEMENT; a pair of signs at 64^3 would test whether it
is odd, i.e. rounding; not run]. **The clause on the remainder held**: rms(run -
reference) over the rms of M of R64N at the same dump is 0.25, 0.59, 0.69 per cent at
t = 2.01, 2.50, 3.02 (bound 2 per cent; 32 cells: 6.5, 15, 5.8). So P12 as written failed
at one dump of four on 64 cells and at one dump on 41 shells (entry 21), and held where it
decides the cause: the remainder falls with the mesh as the truncation does.

## Entry 25 (2026-12-02 02:02 PST): the 64^3 rounding spread; the floor of entry 24 is rounding

C64u, C64d (R64C's deck to t = 1.55 with the step x (1 +- 1e-12); run
core-20261202-093249-a65b0c2, 1681 s and 1713 s) read with `k2b_card.py`, C64d standing in
for the card (run core-20261202-100206-00b3c13; all five clauses hold on all three labels,
as they must): the step change of one part in 1e12 moves M of the 64^3 run with the option
by **23, 15 and 6.5 per cent** of its rms at t = 0.52, 1.01, 1.52 (gt_xy by 3e-10 to 8e-10,
At_xy by 1.4e-9 to 1.9e-9). So the M that the option leaves on 64^3 before t = 1.5 is
dominated by rounding (1e-13 to 2e-13 of a field computed from a metric of size 1/chi); the
failed first clause of P12 at t = 1.01 (entry 24) sits on it. This run could have shown a
stable M and did not; the judgement of entry 24 is now measured. It also means the card's
M on 64^3 can only be compared through the spread (K2), as entry 16 does.

## Entry 26 (2026-12-02 02:04 PST): close of round 2

Done: (1) merge of core-v0.12, fresh builds, R1 PASS 75 of 75, the option-free path equal to
core-v0.12 on a scalar-field deck, executables published in `scratch/core/exe/core_kick-order2b/`
(COMMIT, SHA256SUMS checked, READY with every option, the example deck, what is and is not
tested); (2) the untested cases on processors: MeshBlocks (Q7), restart (Q8), lattice (Q9),
level 1 (Q10), 64 cells (P12), both sectors as a pair (Q12); (3) the remainder named as
truncation of the differences after two runs that could have refuted it (P10, P11) and a
per-shell reading; (4) one card queue entry, q0156 (state "waiting" at close), clauses
written first (entry 16, K1 restated in entry 22 before any card output), rounding
realisations run, reader tested; (5) `tracks/core/RELEASE-v0.13.md` (first line NOT
RELEASED: CARD CHECK MISSING; TRACK E CHECK PENDING) with the draft of the changelog
section, the interface text (sections 0, 8.2, 8.7, 10, 11), posts to E-stoch-inf and orch.

Failed as written in round 2, in one list: Q12 (a) at t = 0.54 (0.219 against 0.15); Q12 (b)
for the odd part of M (rounding, tested); P12's early-dump clause on 64 cells at t = 1.01
(rounding floor, tested in entry 25); P12's factor-2 clause on 41 shells at t = 3.53 (2.4);
the card clause K1's absolute cap (fails for a processor realisation; dropped before any
card output); the first RSB run (an argument in the environment that nrpic-run does not
pass) and the first yardstick reading (a time tolerance too tight).

Not done: the card check (q0156 waits behind eight entries); Track E's check (theirs); which
differences carry the truncation; nghost 2 or 3; a production deck; a pair of signs on 64^3;
the effect on delta N statistics. No source was changed in this round.

Pending for whoever reads q0156: `k2b_card.py '$NRPIC_RUN_DIR' --card <card run> --proc
scratch/core/core-20261202-092323-2023478 scratch/core/core-20261202-090410-9302835
scratch/core/core-20261202-093249-a65b0c2`; judge K1 to K5 as written in entries 16 and 22;
a failed clause: HELD FOR RULING in the release file's first line.

Disk of this round (nothing deleted): run directories under `scratch/core/` about 11.6 GB
(core-20261202-092303-b6d2e0d regression 7.5 GB; -090410-9302835 R64N/R64C 1.1 GB;
-092323-2023478 pairs and realisations 0.89 GB; -093249-a65b0c2 C64u/C64d 0.71 GB;
-093414-734bd7a 0.58 GB; -090655-8f44089 0.33 GB; -092300-06ccb87 0.14 GB; -093747-2deba0b
0.11 GB; -091208-e4c60a3 (failed) 0.06 GB; analyses about 0.2 GB); executables 0.38 GB; build
trees `.work/build_cpu_k2b` 1.1 GB and `.work/build_gpu_k2b` 0.28 GB (not in git). The card
entry will write about 0.45 GB.

## Entry 27 (2026-12-02 19:00 PST, release session of batch 72): the card check q0156 judged as written

q0156 (job 6091, COMPLETED, three labels rc=0) closed as run core-20261202-160340-5b5772c;
judged with `k2b_card.py` against the processor bases and realisations named in entry 26
(run core-20261203-025714-ea49928; figure `fig_k2b_card.png` looked at: the card's M
differences at t > 0 lie on the dashed step realisations, at t = 0 the card differs by 1.4e-4
(32^3) and 4.0e-4 (64^3) of rms M where the realisations are identical by construction; the
right panel shows the card above the grey spread at cycle 21). Clauses of entries 16 and 22:

- K1 HELD (first-order fields at every common dump within three times the realisations).
- K2 HELD: median d(card) 6.10e-3 against 3 x 7.05e-3; max 0.210 against 3 x 0.228.
- **K3 FAILED as written.** rms(H) of C_BP part (ii): max card 1.56e-6 against 3 x 2.05e-9;
  rms(H) of C_BM part (ii): max card 5.42e-7 against 3 x 1.91e-9; rms|M| of C_64 part (i):
  median card 1.52e-4 against 3 x 3.91e-5. The other parts hold (C_64 rms(H) max 0.1809 on
  both, C_BP/C_BM rms|M| both parts, medians of rms(H)).
- **K4 FAILED as written** at one dump of twelve: cycle 21, |q_card/q_proc - 1| = 1.04e-5
  against max(3 x 2.33e-6, 1e-6) = 6.98e-6; the other eleven hold.
- K5 HELD (every label reached its last dump with finite fields).

My expectation of entry 16 ("all five hold") is refuted on K3 and K4. Under decision 0063
item 2 the branch is HELD FOR RULING and is left out of release core-v0.13 with every branch
that stands on it (core/kick-family, core/noise-draws). No cause is named: no run has yet been
made in which one could fail. [JUDGEMENT, untested] the largest K3 differences may sit at the
first cycles, where a step change of 1e-12 cannot yet move the record but the card's initial
slice already differs (the t = 0 points of the figure).
