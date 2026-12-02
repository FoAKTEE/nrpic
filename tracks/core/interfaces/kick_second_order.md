# The second-order residual of the constraints left by the first-order stochastic kicks

Source item kick-order2 of core (batch 56, 2026-12-01; decisions 0064 item 2(d) and 0065
items 2 and 3). Branch `core/kick-order2`. Reference: `python/nrpic/sf_kick2.py`; scripts
and inputs: `tracks/core/analysis/kick_order2/`; predictions and outcomes, the failed ones
included: `tracks/core/JOURNAL-kick-order2.md`, entries 0 to 5. No source of
`athenak/src/` is changed by this item (section 8.4 says why and what is specified
instead). Every number below carries the id of a registered run; figures are in
`analysis/kick_order2/fig/` and were looked at.

Papers (read-only, `kb-data/raw/arxiv/`): P0 = arXiv:2401.08530
(`2401.08530/v2/src/Stochastic_Inflation.tex`), P1 = arXiv:2512.14649
(`2512.14649/v2/src/PRD_v2.tex`). Labels: [VERIFIED] read at the locator or measured in
the run named; [BACKGROUND] standard, not checked here; [JUDGEMENT]; [TO VERIFY].

## 0. Answers in one screen

(a) The residual is derived and predicts the measured field. A kick on At_ij that is
transverse and trace-free with respect to delta_ij is not transverse with respect to the
metric it is added to; the momentum constraint of the diagnostic changes at the rate
J_a = Q_a[H, s] (section 3), a quadratic form of the first-order metric H and the kick s.
The Hamiltonian constraint changes at J_H = -2 a_ij s_ij. The slice leaves M_a = Q_a[H, a].
These are sources of the constraint subsystem of Z4c (section 4), which then propagates
them. Evaluated for member U32TO of run E-20261201-211309-cf82fa8 from the mode file, the
keys and the deck alone, the derivation gives M_a cell by cell: at t = 0 within 2.1e-4,
at the ten dumps to t = 5.01 with correlation 0.989 to 1.000 and rms ratio 0.968 to 1.046
(run core-20261202-055055-1fc89ba). The same structure holds for the scalar kick (Pi,
Khat, At_ij): correlation 0.99999 and rms ratio 0.9995 to 1.0005 to t = 1.18 (run
core-20261202-062047-27c0b2b). The papers say as much as "first order": P1 line 392
("satisfies the constraints at first order in perturbation theory by construction"), P0
line 682 ("here up to O(S_R^2)") [VERIFIED at the lines].

(b) With the damping of the decks (damp_kappa1 = damp_kappa2 = 0, geodesic slicing, zero
shift) nothing damps; the expansion does. The ADM residuals H and M_a fall as a^-3
(homogeneous part) and then as a^-2 times a slowly growing factor; Theta freezes and
Gam^i - Gamtd^i freezes or grows linearly in time. Nothing grows exponentially. Switching
the damping on (damp_kappa1 = 1) makes the momentum residual smaller for one e-fold and
then LARGER (2.36 times at t = 5, predicted 2.40; run core-20261202-061040-c3a29dd),
because Theta then decays at the slow rate 0.83 and drags H and M with it.

(c) A kick consistent at second order exists, is not unique, and is cheap on a uniform
periodic mesh (ten transforms of the mesh per stage): one Khat correction from J_H and a
longitudinal At correction from J_a (section 8; Python reference
`consistent_kick_correction`, tested). It is not implemented in the code in this session.
What it would change: the residual falls to third order; the second-order
transverse-traceless field does not change (measured: a run whose residual differs by a
factor 0.62 to 2.4 has the same even TT part within 1.5e-4, which is rounding; run
core-20261202-061506-51185a7); second-order scalar quantities change by a term of order
eps1 zeta^2 [JUDGEMENT]. What a non-linear tensor result can claim today: section 8.5.

(d) The transverse-traceless part of gt_ij in geodesic slicing is gauge dependent at
second order. The published radiation-era kernel is for the tensor of the Poisson gauge
after horizon re-entry; a stochastic-inflation run ends during inflation, so the quantity
it can feed into that formula is its curvature spectrum, not its TT field. The
transformation of the TT field itself is written in section 9 (own derivation, not
checked against a source).

## 1. Setting

Variables of the code: chi = (det gamma)^(-1/3), gt_ij = chi gamma_ij, At_ij = chi (K_ij -
gamma_ij K/3), K = Khat + 2 Theta, Gam^i evolved, Gamtd^i = -D_j gt^ij, Lam^i = Gam^i -
Gamtd^i. The decks: alpha = 1, beta^i = 0, damp_kappa1 = damp_kappa2 = 0, no dissipation
(`analysis/kick_order2/inputs/usr_tensor.athinput`, a copy of Track E's deck). D_a is the
centred first difference of the mesh (sixth order, nghost = 4), Dxx the centred second
difference; a mixed second derivative of the code is D_a D_b (`utils/finite_diff.hpp`).

Kicks, added to the right-hand side of Z4c after `Z4c::CalcRHS` in every stage
(`scalar_field_noise.cpp:863-899`, `scalar_field_noise_tensor.cpp:429-450`,
`scalar_field_rhs.cpp:151`):

    tensor:  d_t At_ij += s_ij,    s_ij = -(1/2) alpha_b T^h_ij
    scalar:  d_t At_ij += sA_ij,   sA_ij = alpha_b eps1 (delta_ij I_R/3 - T_ij)
             d_t Khat  += sK,      sK = -alpha_b eps1 I_R
             d_t Pi    += sPi,     sPi = alpha_b (Pi_b/H) I_R

T^h is transverse and trace-free with delta_ij and the stencil wave vector; T_ij is I_R
with the factor khat_i khat_j of the same vector. Z4c removes the trace of At_ij with
respect to gt_ij at the end of a step.

The diagnostic (`z4c_adm.cpp:252-528`) computes, from the physical metric g_ab = gt_ab/chi
and K_ab = At_ab/chi + g_ab K/3 with first differences,

    H   = R + K^2 - K^a_b K^b_a - 16 pi E
    M_a = g^cd D_d K_ac - Gamma^e K_ae - g^bc D_a K_bc + (1/2) K^bc D_a g_bc - 8 pi S_a   (1.1)

(1.1) is the code's M^a = g^ab g^cd DK(d,b,c) - g^ad g^bc DK(d,b,c), DK(a,b,c) = D_a K_bc -
Gamma^d_ab K_dc - Gamma^d_ac K_bd, lowered with g_ab and reduced with the pointwise
identity Gamma_fda K^fd = (1/2) K^fd D_a g_fd; Gamma^e = g^cd Gamma^e_cd; S_a = -Pi D_a phi.
`sf_kick2.adm_constraints` is a numpy clone of the routine; applied to the state variables
of a dump it returns the dump's M within 2.7e-5 to 9e-4 for t <= 3.5 and H within 4e-8
(run core-20261202-055055-1fc89ba), and it vanishes on a Friedmann slice to 6e-15 (unit
test U1, run core-20261202-060731-9fc10c6).

## 2. The diagnostic at second order about a first-order tensor field

Write gt = delta + H + G2, At = a + A2, chi = chi_b (1 - p2)^-1 (so psi4 = 1/chi =
psi_b (1 + p2)), K = K_b + K2: H, a first order, transverse to the stencil vector and
trace-free; G2, A2, p2, K2 second order (in a tensor-only run chi, K, phi, Pi are uniform
at first order). Insert into (1.1) and keep second order. The four terms:

    g^cd D_d K_ac      = D_c A2_ac - H_cd D_d a_ac + (K_b/3)(D_c G2_ac - H_cd D_d H_ac)
                         + (K_b/3) D_a p2 + (1/3) D_a K2
    -Gamma^e K_ae      = -(K_b/3)(D_c G2_ca - (1/2) D_a G2_cc - H_cd D_d H_ca
                         + (1/2) H_cd D_a H_cd) + (K_b/6) D_a p2
    -g^bc D_a K_bc     = -D_a A2_cc + H_bc D_a a_bc - (K_b/3)(D_a G2_cc - H_bc D_a H_bc)
                         - K_b D_a p2 - D_a K2
    (1/2) K^bc D_a g_bc = (1/2) a_bc D_a H_bc + (K_b/6)(D_a G2_cc - H_bc D_a H_bc)
                         + (K_b/2) D_a p2

(first-order terms D_c a_ac, D_c H_ac, the traces and Gamma^e(1) = chi_b (D_c H_ce -
(1/2) D_e H_cc) vanish). The K_b terms cancel among themselves, the p2 terms cancel
(1/3 + 1/6 - 1 + 1/2 = 0), K2 leaves -(2/3) D_a K2. With the algebraic constraint
gt^bc At_bc = 0, that is A2_cc = H_bc a_bc, and A2TF the trace-free part of A2:

    M_a = Q_a[H, a] + D_c A2TF_ac - (2/3) D_a K2 - 8 pi S2_a                            (2.1)
    Q_a[H, a] = -H_cd D_d a_ac + H_bc D_a a_bc + (1/2) a_bc D_a H_bc - (2/3) D_a (H_bc a_bc)   (2.2)

In the continuum (product rule) Q_a = -H_cd d_d a_ac - (1/2) a_bc d_a H_bc + (1/3) d_a (H_bc
a_bc); on the mesh the two forms differ by the product-rule defect of the stencil (8.5
per cent for modes to |n| = 3 on 16 cells, unit test U2; nothing measurable at t = 0 of
U32TO, where only low modes are inside the window). Check of the expansion: for a
synthetic transverse-traceless slice the clone's M minus (2.2) is third order (it falls
by 8.0005 when the amplitude is halved) and its even part fourth (16.000) (U2, run
core-20261202-060731-9fc10c6). `sf_kick2.momentum_quadratic`.

Likewise H = R + (2/3) K^2 - At^a_b At^b_a - 16 pi E gives at second order, on a slice with
chi, K, E at their background values, H2 = R2[gt/chi_b] - a_ij a_ij (R2 the even part of the
Ricci scalar; U2: remainder fourth order). `sf_kick2.slice_residual`.

## 3. Slice and kick

Slice (`NoiseTensorSlice`): gt = (delta + H) det^(-1/3), At = a - (1/3) gt (gt^kl a_kl), H
the field of W h, a = -(1/2) the field of (W h)'; chi, Khat, phi, Pi untouched, Gam^i =
Gamtd^i. So A2TF = K2 = S2 = 0 and

    M_a(t = 0) = Q_a[H(0), a(0)],     H(t = 0) = R2 - a_ij a_ij,     Theta = Lam = 0.    (3.1)

Kick. Every term of the right-hand sides but the kick is Einstein's equations in the
Z4c form, which propagate the constraints among themselves (section 4). The kick adds
s_ij to d_t At_ij; with the removal of its gt-trace this changes (2.1) at the rate

    J_a = Q_a[H, s]          (tensor kick; H the first-order metric at that time)        (3.2)
    J_H = -2 a_ij s_ij

(H = ... - At^a_b At^b_a: the derivative with respect to At along s). In words: the
increment of At is transverse with respect to delta_ij, the constraint asks for
transversality with respect to gt_ij = delta_ij + H_ij.

General form, any first-order state (scalar and tensor) and any kick (sA_ij, sK, sPi):
the constraint operators are linear in (At, K, S_a) at fixed metric, so

    J_a = M_a of (1.1) evaluated with At -> sA_ij - (1/3) gt_ij gt^kl sA_kl, K -> sK,
          S_a -> -sPi D_a phi, at the metric of the state                               (3.3)
    J_H = (4/3) K sK - 2 At^ab sA_ab - 16 pi Pi sPi

To second order in the continuum: J_a = -g_jk d_j sA_ka - sA_ka d_j g_jk - (3/2) sA_ka
d_k chi1/chi_b - (1/2) sA_jk d_a g_jk + (1/3) d_a (g_kl sA_kl) - (2/3) d_a sK(2) + 8 pi sPi
d_a phi1 (g, chi1, phi1 first order; the first-order part d_j sA_ja - (2/3) d_a sK
vanishes by the construction of the papers: measured 6.7e-19 against a second-order part
of 2.3e-11, run core-20261202-062047-27c0b2b). Size of the scalar sources: sA, sK carry
eps1, sPi carries Pi_b/H and multiplies phi1 = O(Pi_b/H) R, so J = O(eps1 R S_R); with
h^2 = O(eps1 R^2) the tensor and scalar residuals are of the same order, as measured
(even M 1.0e-11 to 1.5e-11 scalar at 0.4 <= t <= 1.2, 0.9e-11 to 1.7e-11 tensor at
0.5 <= t <= 1.0).

## 4. The constraint subsystem of this Z4c on the Friedmann background

Linearise the right-hand sides of `z4c_calcrhs.cpp:629-688` (alpha = 1, beta = 0) about
chi_b(t) = a^-2, K_b(t) = -3 H_b, gt = delta, At = 0, Theta = 0, Gam = 0, for arbitrary
small perturbations dchi, g_ij (trace-free), k (of Khat), theta, A_ij (trace-free), G_i,
with matter perturbations drho, dS_i, dS (trace), sigma_ij (trace-free stress, lower
indices); dK = k + 2 theta; k1, k2 = damp_kappa1, damp_kappa2:

    d_t dchi  = (2/3) chi_b dK + (2/3) K_b dchi
    d_t g_ij  = -2 A_ij
    d_t k     = (2/3) K_b dK + 4 pi (dS + drho) + k1 (1 - k2) theta
    d_t theta = (1/2)(dR + (4/3) K_b dK - 16 pi drho) - k1 (2 + k2) theta
    d_t A_ij  = chi_b (dR_ij - (1/3) delta_ij dR_kk - 8 pi sigma_ij) + K_b A_ij
    d_t G_i   = -(4/3) d_i k - (2/3) d_i theta - 16 pi dS_i - 2 k1 (G_i - d_j g_ij)
    dR_ij = -(1/2) lap g_ij + (1/2)(d_i G_j + d_j G_i) + (1/(2 chi_b))(d_i d_j dchi + delta_ij lap dchi)
    dR    = chi_b dR_kk = chi_b d_i G_i + 2 lap dchi

(the Ricci tensor of Z4c uses the evolved Gam^i). Linearised constraints of the
diagnostic and of Z4:

    H     = chi_b d_i d_j g_ij + 2 lap dchi + (4/3) K_b dK - 16 pi drho
    M_i   = d_j A_ij - (2/3) d_i dK - 8 pi dS_i
    Lam_i = G_i - d_j g_ij,      Theta = theta

so dR = (Ricci scalar of the metric) + chi_b d_i Lam_i. Time derivatives, with the
background relations d_t chi_b = (2/3) K_b chi_b, d_t K_b = K_b^2/3 + 4 pi (S_b + rho_b),
(2/3) K_b^2 = 16 pi rho_b and the conservation laws of the matter d_t drho = K_b drho +
dK rho_b + (K_b/3) dS + (dK/3) S_b - chi_b d_i dS_i, d_t dS_i = K_b dS_i - (1/3) d_i dS -
chi_b d_j sigma_ij:

    d_t H     = -2 chi_b d_i M_i + 2 K_b H + (4/3) K_b chi_b d_i Lam_i - 4 K_b k1 (1 + k2) Theta + J_H
    d_t M_i   = -(1/2) d_i H + K_b M_i + (chi_b/2)(lap Lam_i - d_i d_j Lam_j)
                + 2 k1 (1 + k2) d_i Theta + J_i                                          (4.1)
    d_t Theta = (1/2) H + (chi_b/2) d_i Lam_i - k1 (2 + k2) Theta
    d_t Lam_i = 2 M_i + 2 d_i Theta - 2 k1 Lam_i

Steps for M_i: d_j of the A equation gives chi_b [(1/2) lap Lam_i + (1/6) d_i d.Lam] +
(1/6) d_i (chi_b d_j d_k g_jk + 2 lap dchi) + K_b d_j A_ij - 8 pi chi_b d_j sigma_ij; -(2/3) d_i
(d_t k + 2 d_t theta) gives -(2/3) d_i [2 K_b dK + (Ricci scalar) + chi_b d.Lam + 4 pi dS -
12 pi drho]; the sum is -(1/2) d_i H + K_b M_i + (chi_b/2)(lap Lam_i - d_i d.Lam) plus
matter terms that vanish by momentum conservation. For H the remainder is dK [(4/9) K_b^2
- (32 pi/3) rho_b] = 0 by the background constraint. In flat space with Z_i = Lam_i/2 this
is the constraint subsystem of Z4. Sources J of section 3 enter H and M_i only (the kick
does not touch Theta, Gam^i or gt_ij). The damping terms: d_t K gains -3 k1 (1 + k2) Theta.

The whole of (4.1) is checked symbolically: unit test U4 (sympy, one Fourier mode with a
general wave vector, all perturbations free, damping included) forms the time derivative
of the four constraints from the linearised equations above and subtracts (4.1): all
eight residuals are identically zero (run core-20261202-060731-9fc10c6).
`sf_kick2.ConstraintSystem` integrates (4.1) per wave vector of the mesh with the
first-difference symbol for every gradient (Runge-Kutta, step 0.01).

On the mesh (4.1) does not close exactly: the code takes -(1/2) gt^lm d_l d_m gt_ij with
second differences and d_i G_j with first differences, which leaves (chi_b/2)(D.D - sum
Dxx) D_j gt_ij in d_t M_i, a truncation term that is not a constraint (sixth order; 11 per
cent of the operator at |n| = 8 on 32 cells).

## 5. The prediction against the measured field

Inputs of the reference: the deck's potential and start values, the tensor mode file
(sha256 9ad83b53...), the seed, the window; mode functions and background by SciPy
(`sf_tensor.reference`), amplitudes by the keys (`sf_tensor.amplitudes`); fields H, a, s by
`sf_kick2.TensorField`. From a dump only Mx, My, Mz are read, as the field to predict.
Predictions were committed before each run (journal entries 0, 2, 4).

| Test | Prediction | Outcome (run) | Verdict |
|---|---|---|---|
| P1 slice, t = 0 | M = Q[H, a]: correlation >= 0.9999, rms difference <= 3e-3 | correlation 0.99999998, ratio 1.0000003, difference 2.1e-4 (core-20261202-055055-1fc89ba) | held |
| P2 ten dumps 0.54 <= t <= 5.01 | (4.1) with (3.1), (3.2): correlation >= 0.98, rms ratio in [0.90, 1.10] | correlation 0.98915 to 0.99999, ratio 0.9678 to 1.0456; rms difference 1.4e-3 to 9.2e-3 for t <= 1.52, 6.4e-2 to 0.157 for 2.01 <= t <= 5.01 (same run) | held |
| P2b no kick source | ratio below 0.5 from t = 1 | 0.070 at t = 0.54, below 0.01 from 1.03 | held |
| P2c only K_b M_a, no couplings | ratio leaves [0.80, 1.25] | 1.02 to 1.03 to t = 2.01; 0.772, 0.471, 0.289, 0.165, 0.091, 0.049 for t = 2.50 to 5.01 | held |
| P6 slice alone (`noise_kick_tensor = false`, member NK of core-20261202-060423-4badb3e) | source-free (4.1): correlation >= 0.95, ratio in [0.85, 1.15] at t = 0.54 to 2.01 | correlation 0.9887 to 0.9985, ratio 0.9891 to 0.9985 (core-20261202-061145-f018a5f) | held |
| P7 modes \|n\| <= 4 only (member N16) | rms difference <= 2e-2 at 0.54 <= t <= 4.03 | 1.4e-3 to 1.3e-2 to t = 3.04; 2.5e-2 and 4.9e-2 at t = 3.53, 4.03 (core-20261202-061207-69adb7a) | failed as written at two dumps; holds to t = 3.04 |
| P8 even part of H (pair U32TO, K0M) | correlation >= 0.95, ratio in [0.85, 1.15] at 0.54 <= t <= 3.04 | as written: ratio 0.000 (the even part is the uniform violation of the background, 2e-7); without the box mean (reading added after the result): correlation 0.9967 to 1.0000, ratio 0.9933 to 1.0016 to t = 5.01 (core-20261202-061506-51185a7) | failed as written; holds without the mean |
| P5' scalar kick (pair SP, SM of core-20261202-061933-73ab34b; sources (3.3) from the dumped state and kick fields) | even M: correlation >= 0.98, ratio in [0.90, 1.10] at 0.2 <= t <= 1.0; control without sources fails | correlation 0.99999 to 1.00000, ratio 0.9995 to 1.0005, difference 1.3e-3 to 4.3e-3 at twelve times 0.098 <= t <= 1.178; control 0.66 at t = 0.29, 0.057 at 0.98 (core-20261202-062047-27c0b2b) | held |

What the measured features are, in the derivation's terms (Track E's verifier and gate
review):
- second order in the amplitude: J and (3.1) are bilinear in first-order fields;
- there with the scalar sector off: (3.2) needs only H and s;
- independent of mesh, step and `noise_tensor_mode_eq`: J is a pointwise product of
  band-limited fields, (4.1) has no mesh scale but the truncation term of section 4;
- "rises to t ~ 2 and decays": the window lets the modes |n| <= 8 in between t = 0 and
  ln 8 = 2.1; while it does, M is the accumulated source (P2c: the couplings change the
  rms by 3 per cent before t = 2); afterwards the source stops and (4.1) decays;
- q = 0.394 at t = 0 with equal odd and even parts, in the run with both sectors: the
  slice term (3.1) with H, a the sum of both sectors has scalar x tensor (odd) and
  tensor x tensor (even) parts [JUDGEMENT: not recomputed with both sectors].

The remaining 6 to 16 per cent of rms difference after t = 2 (correlation 0.989 to 0.998)
falls to 0.6 to 1.3 per cent when only modes |n| <= 4 are used (P7, 1.52 <= t <= 3.04), so
no term of that size is missing; that the remainder is the truncation term of section 4
is consistent with it and not separated [JUDGEMENT]. After t = 3.5 (low modes) or t = 5.5
(all modes) the dump's own M is not reproduced by the clone from the dump's state (rounding
of a field of 1e-13 formed from 1/chi = 1e4 to 1e5): the comparison ends there.

Figures: `fig_k2_u32to_time.png` (rms, ratio, correlation, controls), `fig_k2_u32to_maps.png`
(M_x of run and derivation at t = 0 and 2.01, scatter), `fig_k2_nk_time.png`,
`fig_k2_n16_time.png`, `fig_k2_scalar.png`.

## 6. (b) What the evolution does to the residual

From (4.1) with k1 = 0, per wave vector q (physical q/a), H_b the Hubble rate:

- Transverse part: d_t M = -3 H_b M - (q^2/(2 a^2)) Lam + J, d_t Lam = 2 M, the damped wave
  equation of a massless field, Lam'' + 3 H_b Lam' + (q/a)^2 Lam = 2 J. Outside the
  horizon Lam freezes and M = Lam'/2 falls as a^-3 (homogeneous) and then as a^-2 (driven
  by the frozen Lam through the gradient term).
- Longitudinal part: H falls as a^-6 by itself, d_t Theta = H/2 freezes Theta at the time
  integral, Lam_L grows linearly (2 d_i Theta), and through (4/3) K_b chi_b d.Lam and
  -(1/2) d_i H both H and M_L are driven at a^-2 times t.
- So: no growth; ADM residuals decay at rates between 2 H_b and 3 H_b per unit time
  (1.9 to 2.9 at H_b = 0.95), a little slower late because of the linear factor; what
  stays is a frozen Theta and a frozen or linearly growing Gam^i - Gamtd^i, harmless for
  the metric because their couplings carry chi_b = a^-2, and K = Khat + 2 Theta returns to
  the constraint value (d_t k = -2 H_b dK).

Measured: rms M of U32TO 4.80e-11 (t = 2.01), 8.18e-12 (2.50), 3.35e-12 (3.04), 1.35e-12
(3.53), 5.81e-13 (4.03), 2.61e-13 (4.52), 1.20e-13 (5.01): local rates 3.6, 1.65, 1.85,
1.72, 1.63, 1.59 per unit time; the reference gives the same values within the ratios of
P2. Reference only (Theta and Gam^i are not in a dump): rms Theta = 1.280e-11 at t = 2.01
and 1.358e-11 from t = 3.04 on; rms Lam 6.1e-11 (t = 3.04) to 1.24e-10 (6.53).

With damping the pair (H, Theta) outside the horizon obeys d_t H = -6 H_b H + 12 H_b k1 (1
+ k2) Theta, d_t Theta = H/2 - k1 (2 + k2) Theta: eigenvalues -0.83 and -6.87 at k1 = 1,
k2 = 0, H_b = 0.95; for small k1 the slow one is -k1, for large k1 it tends to -3 H_b; it
is never the 2 k1 of Theta alone. So a damping weaker than the expansion makes the ADM
residual decay more slowly than no damping. The run that could refute this, K1P of
core-20261202-060423-4badb3e (the deck of U32TO with damp_kappa1 = 1), predicted first
(reference core-20261202-055747-6938015):

| t | 2.50 | 3.04 | 3.53 | 4.03 | 4.52 | 5.01 | 5.55 | 6.04 |
|---|---|---|---|---|---|---|---|---|
| rms M(k1 = 1)/rms M(k1 = 0), predicted | 0.811 | 0.598 | 0.629 | 1.012 | 1.600 | 2.399 | 3.656 | 5.359 |
| measured | 0.813 | 0.618 | 0.632 | 0.980 | 1.554 | 2.356 | 3.56 | 4.95 |

and K1P against the reference with k1 = 1 cell by cell: correlation 0.98385 to 1.00000,
rms ratio 0.9494 to 1.0435 at the ten dumps to t = 5.01, 0.9968 to 1.0056 from t = 4.03
on (run core-20261202-061040-c3a29dd; `fig_k2_k1p_time.png`). Prediction P3 held. Not
tested: damp_kappa2 other than 0, other lapses (with a lapse that is not geodesic (4.1)
gains terms), a shift.

## 7. What the residual is not

- Not a discretisation error: it has a continuum limit (section 3) and is reproduced by
  a calculation that knows the mesh only through the stencil of the diagnostic.
- Not a property of the tensor sector: the scalar kick has it at the same order (P5').
- Not a first-order defect of either kick: the first-order part of J is rounding.
- The even part of the Hamiltonian diagnostic of a run is mostly something else: the
  uniform violation of the background by the time integration (2e-7 to 1e-6 on 32^3
  against a second-order part of 1e-11; run core-20261202-061506-51185a7). Its mean at
  t = 0 is -3.2e-11, the energy of the tensor field that the slice leaves out of the
  Friedmann constraint.

## 8. (c) A kick consistent at second order

### 8.1 Existence and what is free

Ask that the increment of a stage change the constraints only at third order. Add to the
first-order kick a second-order correction (cK on Khat, cA_ij on At_ij) with the linear
constraint operators of the background:

    (4/3) K cK = -J_H                      (pointwise; K = Khat + 2 Theta, never zero here)
    D_j cA_ij - (2/3) D_i cK = -J_i,       cA_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W
    in Fourier space: -kap^2 W_i - (1/3) kap_i (kap.W) = FT[-J_i + (2/3) D_i cK]         (8.1)
    kap.W = -(3/4) kap.rhs/kap^2,   W_i = -(rhs_i + kap_i (kap.W)/3)/kap^2

with kap the first-difference wave vector. `sf_kick2.consistent_kick_correction`; unit
test U3: for arbitrary sources the operators applied to the correction return -J_a (all
wave vectors where kap is not zero) and -J_H within 4e-16 (run
core-20261202-060731-9fc10c6). The error of using the background operators on a state
with first-order perturbations is third order.

It is not unique, and the constraints cannot make it so. They fix four functions; the
correction has more: (i) the Hamiltonian part may be put into Khat (algebraic, as above),
into chi (a Poisson solve, and it changes the Ricci scalar) or into Pi; (ii) a
transverse-traceless second-order part of the kick is left free entirely (two functions);
(iii) for the scalar kick the split between sA, sK and sPi at second order. Different
choices are different second-order initial data for each stage, all solving the
constraints. Which one is the stochastic source at second order would follow from the
coarse-graining of the second-order equations (mode coupling between the entering mode
and the long field); neither paper derives it (P1 line 394: "linearized noise" approximation; P0 line 61: sub-Hubble scales by linear theory) [VERIFIED at the lines].

### 8.2 Cost

Per stage on a uniform periodic mesh: J_a by (3.3) (the momentum operator on the
increment: about forty first differences per cell), J_H algebraic, three forward and six
inverse transforms of the mesh for (8.1), one more for D_i cK if taken spectrally: ten
transforms and about twenty-five work arrays of the mesh size. The code has line
transforms written with Kokkos (`particles/nrpic_newton_fft.cpp`, lengths with factors 2,
3, 5, 7), today members of the particle module. Against one right-hand side of Z4c with
the synthesis of the noise fields this is a fraction of a stage [JUDGEMENT: not timed].
One rank and uniform mesh only, as the stochastic sources themselves.

### 8.3 What it would change in a second-order observable

- Constraint records: the kick's part of M and H falls to third order (below the
  rounding floor of the diagnostic at these amplitudes); the slice's part (3.1) remains
  unless the slice gets the same correction once (sources H, M of (3.1) instead of J).
- The transverse-traceless field: nothing at second order. The correction is a trace and
  a longitudinal tensor; (H, M_i, Theta, Lam_i) are scalar and vector quantities and do
  not source the TT part of gt_ij or At_ij on a homogeneous background except through
  products with first-order fields (third order). Tested by a run in which the
  constraint sector changes by order one: the pairs with noise_tensor_scale = +1, -1 at
  damp_kappa1 = 0 (U32TO, K0M) and 1 (K1P, K1M), prediction P4 written first. Even part
  of the TT coefficients of gt_ij, 1054 modes: relative rms difference 7.7e-5 to 1.5e-4 at
  0.54 <= t <= 5.01 (1.6e-4 to 5.8e-4 over all modes to |n|^2 = 225; even TT part of At_ij
  3.5e-5 to 1.7e-4), while the even M differs by 5 to 6 per cent before t = 2 and by 0.37
  to 3.2 of its rms after (run core-20261202-061506-51185a7, `fig_k2_pairs.png`). The 1e-4
  is rounding (gt_ij is stored near one; the even part is 4e-13 to 2e-12). P4 held. This
  tests that the constraint sector does not feed the second-order TT field; it does not
  test the correction itself, which does not exist in the code.
- The curvature perturbation at second order (skewness): it changes, by the size of the
  residual. cK = J_H/(4 H_b) shifts the local expansion by terms of order eps1 R S_R
  (scalar) or h S_h (tensor, h^2 = O(eps1 R^2)), so the number of e-folds at second order
  moves by O(eps1 zeta^2): a change of a non-Gaussianity parameter of order eps1 (0.024 at
  t = 1.5 in the inflection deck, far smaller in its ultra-slow-roll phase) [JUDGEMENT:
  an estimate from (3.3), not a run]. The uncorrected run carries the same uncertainty:
  its second-order scalar field is one solution among those of 8.1.

### 8.4 Why it is not in the code after this session

The derivation does not call for it for the transverse-traceless field (8.3), and for
the scalar sector it would replace one unspecified second-order choice by another (8.1)
at a cost of new transforms in the scalar-field module, a card check and a regression.
That choice (Khat or chi; whether to correct the slice) is a specification that Track E
and the orchestrator should rule on before core writes it. What exists: the equations
(8.1), the reference and its test, the statement of what it changes. Specification for a
source session: option `<scalar_field> noise_kick_consistent = true` (off when absent, no
parameter added); in `ScalarField::Kick` after the first-order kicks, gather gt, chi, the
increments and phi into mesh arrays, form (3.3) with periodic differences, solve (8.1)
with the line transforms, add cK and cA to the right-hand side; stop on refined meshes
and several ranks; tests: even M of a pair at full and half amplitude (third order: a
factor 8, or the rounding floor), first-order records unchanged to rounding, P4 repeated
with and without it, the scalar skewness of a slow-roll deck with and without it.

### 8.5 What a non-linear tensor result can claim now

- That the second-order TT field of a run is the response of Einstein's equations to the
  first-order fields under the convention "the kick is transverse and trace-free with
  respect to delta_ij", and that it is insensitive to the constraint residual at second
  order (P4). It cannot claim that this convention is the second-order stochastic source.
- An upper bound or an order of magnitude for scalar-induced or tensor-tensor TT power
  in the gauge of the run, with the lattice leakage separated (Track E's point (c)).
- Not: a comparison with a published second-order spectrum (section 9), a second-order
  scalar statement at a precision of order eps1, or constraint preservation at second
  order.

## 9. (d) Gauge

The runs use geodesic slicing with zero shift: a synchronous gauge whose residual freedom
is fixed by the initial slice. What `sf_tensor.tt_power` reads is the TT part, with the
flat projector of the stencil, of gt_ij - delta_ij. At first order that is the
gauge-invariant tensor. At second order it is not:

1. Conformal against physical metric. gamma_ij = gt_ij/chi, so the TT part of
   gamma_ij/a^2 at second order is TT[gt2_ij] + TT[c1 gt1_ij], c1 = -chi1/chi_b: a product
   of the first-order conformal factor and the first-order metric (zero in a tensor-only
   run, where chi1 = 0).
2. Change of gauge. Under a first-order change x -> x + xi, xi = (T, d_i L), the
   second-order metric changes by the Lie derivative along xi of the mean of the old and
   new first-order perturbations, G2 -> G2 + L_xi (dg_old + dg_new)/2 (from dg2 -> dg2 +
   2 L_xi dg1 + L_xi L_xi g0 [BACKGROUND]); a second-order generator adds only scalar and
   vector parts. From the synchronous form dg_ij = a^2 (-2 psi delta_ij + 2 d_i d_j E +
   h_ij) to the Poisson gauge (E = B = 0): L = -E, T = -a^2 dE/dt, Psi = psi + H a^2 dE/dt,
   Phi = -d(a^2 dE/dt)/dt, and with X_ij the TT part of G2_ij/a^2:

       X(Poisson) = X(synchronous) + TT[ a^2 d_i E' d_j E' - 4 d_(i psi d_j) E - d_i d_k E d_j d_k E ]
                    + TT[ -E' (a^2 h_ij)' - d_k E d_k h_ij - 2 h_k(i d_j) d_k E ]            (9.1)

   (E' = dE/dt; the first bracket is scalar x scalar, the second scalar x tensor; own
   derivation in the journal's working, [TO VERIFY] against arXiv:1912.00785 and the
   second-order gauge literature, which the knowledge base holds at abstract level only).
   In the code's variables: gt1_ij = 2 (d_i d_j - delta_ij lap/3) E + h_ij, so E = (3/4)
   lap^-2 d_i d_j gt1_ij; E' = -(3/2) lap^-2 d_i d_j At1_ij; psi = chi1/(2 chi_b) + lap E/3.
   All are Fourier solves on a dump with `dump_metric = true`. Not implemented.

Which quantity can be compared with the published second-order formulas (the kernel of
arXiv:1804.08577 in the survey `tracks/kb/future_work/SURVEY.md` of `kb/main`, F1: P_h
from P_zeta in the radiation era, late-time average, Omega_GW = (1/24)(k/aH)^2 Pbar_h):

- The kernel is for the Poisson-gauge tensor (its h_ij is twice X) [TO VERIFY at the
  source], sourced by Gaussian zeta after horizon re-entry in radiation domination. A
  stochastic-inflation run ends during inflation. What it can supply to that formula is
  its curvature power spectrum P_zeta(k) at the end (a first-order, super-horizon
  quantity whose gauge is settled by the delta N reading Track E already has); the TT
  field of the run does not enter. That is the comparison this program can make now.
- The TT field of the run itself compares with a second-order calculation DURING
  inflation in the same gauge, or in the Poisson gauge after (9.1) and item 1. No source
  of the corpus gives such a kernel (survey F1, F6). A like-for-like reference is the
  second-order TT equation in the code's variables: X'' + 3 H_b X' - (lap/a^2) X = -2
  TT[S2], S2 = chi_b R2_ij(quadratic) + chi1 R1_ij - 8 pi chi_b d_i phi1 d_j phi1 + K1 a_ij -
  2 a_ik a_kj, with the first-order fields of the same realisation; it is not written.
- A later-time reading (through reheating into radiation domination, sub-horizon, where
  the scalar source decays) would make the comparison with the kernel possible in the
  Poisson gauge; the synchronous TT field needs (9.1) even there, because E and E' of the
  synchronous gauge do not decay with the potentials [BACKGROUND, TO VERIFY: the
  literature disagrees on the synchronous gauge]. No run of this kind exists.

## 10. Not done, not tested

- The option of 8.4 in `athenak/src/`; no executable is published by this item (the
  release executables were used unchanged: `scratch/core/exe/core_nrpic_v11/athena_cpu`).
- The run with both sectors (U32T): the odd, scalar x tensor part of M is covered by
  (3.3) and not evaluated; q = 0.394 at t = 0 is not recomputed.
- Sixty-four cells: no tensor-only member exists at 64^3; the mesh independence is the
  verifier's measurement, the derivation's reason for it is section 5.
- Theta and Gam^i - Gamtd^i of a run (not in a dump): the reference's values are untested
  directly; they are tested through M and H, which they drive after t = 2.5 (P2c, P3).
- Lapses other than geodesic, a shift, damp_kappa2, level 2 of the noise, refined meshes.
- The separation of the truncation term of section 4 from the 6 to 16 per cent.
- (9.1) against a source; the transformation as an analysis tool; the second-order TT
  reference of section 9.
- The size estimate of 8.3 for the skewness by a run.
- The card build: every run here is on processors (32^3).

## 11. How to redo it

From the worktree root, each line a registered run (`harness/bin/nrpic-run submit --kind
scouting --gate G2 --purpose ... --cores N -- <command>`; the scripts take the output
directory as `'$NRPIC_RUN_DIR'`):

    python3 tracks/core/analysis/kick_order2/t_unit.py OUT                  # U1 to U5
    python3 tracks/core/analysis/kick_order2/k2_tensor.py <U32TO dir> OUT   # P1, P2, controls
    python3 tracks/core/analysis/kick_order2/k2_runs.py OUT                 # K0M K1P K1M NK N16 (5 cores, 6 min)
    python3 tracks/core/analysis/kick_order2/k2_tensor.py OUT/K1P OUT2 --kappa1 1.0 --tmax 6.1 --no-controls
    python3 tracks/core/analysis/kick_order2/k2_tensor.py OUT/NK OUT3 --no-kicks --tmax 6.1
    python3 tracks/core/analysis/kick_order2/k2_tensor.py OUT/N16 OUT4 --nmax2 16 --tmax 6.1 --no-controls
    python3 tracks/core/analysis/kick_order2/k2_pairs.py <U32TO dir> OUT OUT5       # P4, P8
    python3 tracks/core/analysis/kick_order2/k2_runs.py OUT6 SP SM          # scalar pair (2 cores, 1 min)
    python3 tracks/core/analysis/kick_order2/k2_scalar.py OUT6 OUT7         # P5'

<U32TO dir> = `/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-211309-cf82fa8/U32TO`.
Predictions without a dump: `k2_tensor.py none OUT --predict-only --times t1,t2,...
[--kappa1 K] [--no-kicks] [--nmax2 N]`. A second agent should start from section 5's table
and the JSON files of the runs named there, not from this text's conclusions.
