# The second-order residual of the constraints left by the first-order stochastic kicks

Release state: RELEASED in core-v0.13 (batch 73, 2026-12-02; decision 0083). This text is the
one carried on `core/nrpic`, with section 0 and section 8.8 corrected as Track E's independent check
lists (items a to e of `tracks/E-stoch-inf/kick2/family_check/CHECK.md` section 9; decision 0076 item
2). The card checks q0156 (core/kick-order2: K3, K4) and q0167 (core/kick-family: K3, K4) failed
clauses as written; decision 0083 item 3 restated every failed part against a processor build without
floating-point contraction and all hold (`tracks/core/RELEASE-v0.13.md` section 2; run
core-20261203-041639-d8181bb). Executables: `scratch/core/exe/core_nrpic_v13/` (READY). On a later
merge of either branch keep this version of the file.

Source item kick-order2 of core (batch 56, 2026-12-01; decisions 0064 item 2(d) and 0065
items 2 and 3). Branch `core/kick-order2`. Reference: `python/nrpic/sf_kick2.py`; scripts
and inputs: `tracks/core/analysis/kick_order2/`; predictions and outcomes, the failed ones
included: `tracks/core/JOURNAL-kick-order2.md`, entries 0 to 13 (round 1, batch 56) and 14
to 25 (round 2, batch 59: the cases left untested, the remainder of section 8.7, the card
check). Source of the option of section 8: `athenak/src/scalar_field/scalar_field_kick2.cpp`
(new) with three one-line hooks; executables and READY: `scratch/core/exe/core_kick-order2b/`
(round 2, built on release core-v0.12; the round-1 directory `core_kick-order2/` stays).
Release file: `tracks/core/RELEASE-v0.13.md` (released in batch 73). Every number below
carries the id of a registered run; figures are in `analysis/kick_order2/fig/` and were
looked at. Source item kick-family (batch 64, 2026-12-02; decision 0074 item 2(a)), branch
`core/kick-family`: further members of the family as values of the option, what the
long-wavelength system selects, and the bracket of the family on the delta-N statistics:
section 8.8; journal `tracks/core/JOURNAL-kick-family.md`; source
`scalar_field_kick2_family.cpp`; scripts `tracks/core/analysis/kick_family/`; executables
`scratch/core/exe/core_kick-family/`.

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
periodic mesh; it is implemented as `<scalar_field> noise_kick_consistent = true` (off
when absent: 75 of 75 regression items and the 14 dumps of the measured member keep the
bytes of release core-v0.11): in every stage a Khat correction from J_H and a
longitudinal At_ij correction from J_a (section 8). Measured with it (32^3, processors):
the Hamiltonian residual of the kicks is gone while the modes |n| <= 4 enter (the even H
equals the slice's propagated residual within 0.2, 0.01 and 1.3 per cent at t = 0.54,
1.03, 1.52) and is 2.6 to 4 times the slice's from t = 2 (5 to 19 per cent of the run
without the option); the momentum residual of the kicks at every wave vector
but zero falls to 0.1 to 2 per cent while the modes |n| <= 4 enter and to 6 to 15 per
cent once the modes |n| = 8 are in (with the modes |n| <= 4 alone 0.4 to 0.6 per cent stay:
the remainder belongs to the modes above four per box on 32 cells); the scalar kicks' residual
falls to the slice's part within 0.2 per cent. The box mean of M_a cannot be cancelled by
any correction on a torus and stays, 5 to 9 per cent of the uncorrected rms while the
modes enter, falling as a^-3 afterwards. First-order
fields change by 1e-10, the second-order transverse-traceless field by 1e-4 (rounding),
second-order scalar fields by factors of 4 to 13 (tensor-induced K and chi) and by 4 to
46 per cent (the scalar sector's own second-order phi). Cost 6 to 8 per cent on a
processor (12 per cent at 64^3); the card build's check is queued (q0156) and has not run.
Round 2 on the build of release core-v0.12 (section 8.7): option absent, 75 of 75 regression
items and a scalar-field deck with both sectors keep the bytes of core-v0.12; with the option,
eight MeshBlocks give the fields of one bit for bit, a restart continues exactly, the
lattice mode functions, `noise_level = 1` and both sectors as a pair of signs work as the
32^3 tests of round 1 said; the 6 to 16 per cent left from t = 2 is truncation of the mesh's
differences at k h above 1 (0.25 to 0.8 per cent on 64 cells with the same modes).
What a non-linear tensor result can claim: section 8.6.

(e) The family (batch 64, section 8.8). The constraints leave one scalar function free,
the second-order kick of the field momentum f; K is slaved to it, the longitudinal part
follows. Members as values of the option: `true`/`k` (f = 0), `pi` (all of the Hamiltonian
part into Pi), `flow` (the momenta moved along the cell's Friedmann flow), `time` (the kick
of Pi applied at the cell's own number of e-folds, f = d(sPi dt_N)/dt). The long-wavelength
system of both papers selects the member at leading order in gradients only after THREE
choices, which the papers state at first order alone (corrected in batch 72 after Track E's
independent check, `tracks/E-stoch-inf/kick2/family_check/CHECK.md`, decision 0076 item 2):
the slicing on which the first-order kick is simultaneous, the variable that carries the
noise (the momentum per proper time, Pi = dphi/dtau, P0 line 708, which the code's first
order uses; per e-fold, dphi/dN, in P1's system as printed, P1 lines 106 and 107), and
whether the noise coefficients are the background's (levels 0, 1) or the cell's (P1's own
runs, its level 2: P1 lines 487, 520, 783 to 790). With carrier Pi and background
coefficients, proper time gives `k` and equal e-folds gives `time`; `pi` and `flow` are
selected by no slicing. All four remove the same constraint residual to four digits and
leave the first order and the transverse-traceless second order alone (32^3, processors).
On the delta-N statistics (Track E's paired set, 32^3, band |n| <= 8) the skewness moves
against the run without the option by 1.3e-4 (`k`), 4.9e-4 (`time`), +1.89 per cent (`pi`)
and -0.96 per cent (`flow`) of itself, the variance by at most 6e-8, no tail count by more
than one cell (runs core-20261202-145049-17903c3, -145428-82d4173, reading -154003-54cead8):
the two members the long-wavelength system allows (carrier Pi, level 0) are 3.6e-4 of the
skewness apart; `pi` and `flow` are two members the constraints allow, 2.9 per cent apart,
not a bracket of anything; level 2 against level 0 moves the local coefficient by 4.4e-3 of
itself (Track E, run E-20261202-170230-822b879, one seed). The card check of the new members
(q0167, batch 72) failed clauses K3 and K4 as written: the branch is held for ruling.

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

### 8.1 Existence, what is free, and what cannot be solved

Ask that the increment of a stage change the constraints only at third order. Add to the
first-order kick a second-order correction (cK on Khat, cA_ij on At_ij) with the linear
constraint operators of the background:

    (4/3) K cK = -J_H                      (pointwise; K = Khat + 2 Theta, never zero here)
    D_j cA_ij - (2/3) D_i cK = -J_i,       cA_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W
    in Fourier space: -kap^2 W_i - (1/3) kap_i (kap.W) = FT[-J_i + (2/3) D_i cK]         (8.1)
    kap.W = -(3/4) kap.rhs/kap^2,   W_i = -(rhs_i + kap_i (kap.W)/3)/kap^2

with kap the first-difference wave vector and J of (3.3). `sf_kick2.consistent_kick_
correction`; unit test U3: for arbitrary sources the operators applied to the correction
return -J_a (all wave vectors where kap is not zero) and -J_H within 4e-16 (run
core-20261202-060731-9fc10c6). The error of using the background operators on a state
with first-order perturbations is third order.

It is not unique, and the constraints cannot make it so (the family written out, further
members and what the long-wavelength system selects: section 8.8). They fix four functions; the
correction has more: (i) the Hamiltonian part may be put into Khat (algebraic, as above),
into chi (a Poisson solve, and it changes the Ricci scalar) or into Pi; (ii) a
transverse-traceless second-order part of the kick is left free entirely (two functions);
(iii) for the scalar kick the split between sA, sK and sPi at second order. Different
choices are different second-order data for each stage, all solving the constraints.
Which one is the stochastic source at second order would follow from the coarse-graining
of the second-order equations (mode coupling between the entering mode and the long
field); neither paper derives it (P1 line 394: "linearized noise" approximation; P0 line
61: sub-Hubble scales by linear theory) [VERIFIED at the lines].

The box mean cannot be solved for at all. A divergence of a tensor field of a periodic
box has no mean, so (8.1) has no solution at the wave vector zero: the integrability
condition of the momentum constraint on the torus. And J_a has a mean: for a tensor kick
<J_a> = (1/2) <H_bc D_a s_bc> up to the product rule, the rate at which the realised wave
field gains momentum (a second-order quantity of one realisation; zero in the ensemble
mean). The mean of M_a then obeys d_t <M_a> = K_b <M_a> + <J_a> with or without the
correction. Measured (run core-20261202-065301-b45b446): |<M_a>| = 8.131e-13, 1.114e-12,
1.659e-12, 2.686e-12 at t = 0.54 to 2.01, equal with and without the option to four
digits (9, 7, 5, 6 per cent of the rms of M of the run without it), then 1.416e-12,
3.089e-13, 7.603e-14, 1.872e-14 at t = 2.50 to 4.03: the rate 2.86 = 3 H_b, a^-3. (The
same holds on the planes of wave vectors where the first-difference symbol of every
direction vanishes; they carry nothing here.) Only a kick ensemble without net momentum,
or matter that can carry it, would remove it; a uniform scalar background cannot.

### 8.2 The option

`<scalar_field> noise_kick_consistent = true` (read only if present; absent or false:
nothing of `scalar_field_kick2.cpp` runs and no parameter is added). In every stage, in
`ScalarField::Kick` after the tensor kick: (1) per cell, the kick increments are formed
again from the fields and factors of the stage (scalar sA, sK, sPi with the flags
`noise_kick_a, noise_kick_k, noise_kick_pi`; tensor with `noise_kick_tensor`), the kick on
At_ij is made trace-free with gt_ij, J_H of (3.3) and cK = -(3/4) J_H/K are computed and
cK is added to the right-hand side of Khat; the physical metric g_ab, the increment
dK_ab = psi4 s_ab + (1/3)(sK + cK) g_ab, phi and sPi go into one array of the whole mesh;
(2) the momentum operator (1.1) is applied to the increment with periodic first
differences of the mesh's order; (3) three forward transforms, the solve (8.1), six
inverse transforms; (4) cA_ij is added to the right-hand side of At_ij. The line
transforms are the mixed-radix kernel of `particles/nrpic_newton_fft.cpp`, copied (lengths
with the factors 2, 3, 5, 7). No state: nothing is added to a restart file.

`noise_kick_consistent_report = N` (read only if present): a log line for each of the
first N calls with the rms of J_H, cK, J_a - (2/3) D_a cK and cA_ij.

The run stops with a message on: several MPI ranks, a refined or non-periodic mesh,
MeshBlocks in more than one pack, `nfields > 1`, `noise_level = 2`, a noise model other
than `mukhanov_sasaki`, a cell number with a prime factor above 7. The initial slice is
not corrected: its own second-order residual (3.1) stays and decays (section 6).

Several MeshBlocks in one pack are supported and tested (section 8.7, Q7: one against
eight, every field identical). Lines touched in shared files, the same against release
core-v0.12 (`git diff core-v0.12 -- athenak`, batch 59): `scalar_field.hpp` (one block of 18 lines after the
declarations of the tensor sector), `scalar_field.cpp` (one line after `NoiseInit(pin)`),
`scalar_field_noise.cpp` (one line in `Kick`, after the call of `NoiseTensorKick`),
`CMakeLists.txt` (one line). Example deck: `problems/scalar/usr_stochastic_consistent.
athinput` (the inflection deck with both sectors and the option).

### 8.3 Cost

Per stage: about forty first differences per cell for (1.1), nine transforms of the mesh,
24 work arrays of the mesh size (3.2 GB at 256^3). Measured on one processor core, 32^3
with dumps: 386 s against 365 s for 135 cycles (members CKP and N0P of run
core-20261202-063108-8c3774b): 6 per cent; both sectors, 26 cycles with 13 dumps: 73.3 s
against 68.1 s (run core-20261202-065910-c91c748): 8 per cent. Not timed on a card and not
run on a card.

### 8.4 Tests of the option (processors, 32^3; predictions in the journal, entries 6 to 12)

Runs: core-20261202-063108-8c3774b (N0P option absent; CKP, CKM tensor only with the
option, noise_tensor_scale +1, -1; SKP, SKM scalar pair with the option),
core-20261202-064647-28b2611 (step test), core-20261202-065158-fcc39b6 (report line),
core-20261202-065503-ed3a6a1 (modes |n| <= 4), core-20261202-065910-c91c748 (example deck
and its twin); regressions core-20261202-063803-6da0635 and core-20261202-065741-454610c.
Figures `fig_k2_option.png`, `fig_k2_ckp_nomean_time.png`, `fig_k2_c16_nomean_time.png`,
`fig_k2_example.png`. Predictions in the journal, entries 6 to 12.

| Test | Prediction | Outcome (run of the analysis) | Verdict |
|---|---|---|---|
| Q0 neutral when absent | the dumps of the tensor-only member have the bytes of Track E's U32TO (release executable); regression of 75 items | 14 of 14 dumps identical (core-20261202-064107-ae576a1); REGRESSION PASS, 75 of 75 identical against `core_nrpic_v11/athena_cpu` (core-20261202-063803-6da0635, the source before the report line was added; the final build, the published `athena_cpu`: REGRESSION PASS, 75 of 75, core-20261202-065741-454610c). The regression items hold no scalar-field deck: the final build without the option on `usr_stochastic_tensor.athinput` (both sectors) writes 42 of 42 output files with the bytes of the release executable (core-20261202-070349-9bf5e47) | held |
| the code is the reference | the four numbers of the report line at t = 0 within 1e-6 of `sf_kick2.py` | J_H 1.583890691e-10, cK 3.959726726e-11, J_a - (2/3) D_a cK 1.772208534e-11, cA 1.499676520e-11: within 3e-10 (core-20261202-065205-a66d959) | held |
| Q1 tensor kick's residual gone | M = the slice's residual propagated: correlation >= 0.95, ratio in [0.85, 1.15] at t = 0.54 to 2.01; rms at t = 2.01 below 5e-13 | as written: rms 1.10e-12, 1.14e-12, 1.69e-12, 4.11e-12 (0.12, 0.069, 0.053, 0.086 of the run without), correlation 0.68 to 0.02 (core-20261202-063807-e05edb4). Without the box mean (8.1; reading added after the result, core-20261202-065350-3897a46): 6.341e-13 against 6.332e-13 (correlation 0.9985) and 1.362e-13 against 1.342e-13 (0.985) at t = 0.54, 1.03; 3.0e-13 against 9.5e-14 at t = 1.52; 3.11e-12 against 5.8e-14 at t = 2.01 | failed as written; without the box mean held at t = 0.54, 1.03, failed at 1.52, 2.01 |
| what is left, by part | (no prediction) | kick part at non-zero wave vectors, without and with the option: transverse 8.40e-12 and 1.07e-14 (t = 0.54), 1.51e-11 and 7.8e-15 (1.03), 2.89e-11 and 6.9e-14 (1.52), 4.28e-11 and 1.08e-12 (2.01); longitudinal 3.82e-12 and 2.6e-14, 6.83e-12 and 1.8e-14, 1.30e-11 and 2.8e-13, 2.16e-11 and 2.92e-12; even H (mean removed) without, with, and the slice's reference: 6.60e-12, 1.040e-12, 1.038e-12 (t = 0.54); 5.68e-12, 4.434e-13, 4.434e-13 (1.03); 7.07e-12, 2.345e-13, 2.316e-13 (1.52); 6.03e-12, 3.10e-13, 1.18e-13 (2.01); 1.31e-12, 2.30e-13, 5.8e-14 (2.50) (core-20261202-065301-b45b446) | measured |
| step test | remainder at Courant 0.125 over 0.25: 0.5 if first order in the step, 1.0 if not a step effect (guess 1.0) | 1.00 (core-20261202-064810-a260536, -064819-6b5a65e) | not a step effect |
| C16 modes \|n\| <= 4 with the option | inhomogeneous M = the slice's propagation: correlation >= 0.95, ratio in [0.85, 1.15] at t = 0.54 to 2.01 | correlation 0.9985, 0.9853, 0.8797, 0.9863 and ratio 0.9986, 0.9858, 0.8799, 0.9858 at t = 0.54, 1.03, 1.52, 2.01 (rms 6.341e-13, 1.362e-13, 1.077e-13, 5.927e-14 against 6.332e-13, 1.342e-13, 9.475e-14, 5.843e-14); what differs from the reference is 0.6 and 0.4 per cent of the run without the option at t = 1.52 and 2.01, against 0.9 and 6.5 per cent with the modes \|n\|^2 <= 64; rounding floor 5e-15 from t = 3.5 (run core-20261202-065503-ed3a6a1, analysis core-20261202-070121-7af6ac3, `fig_k2_c16_nomean_time.png`) | failed as written at one dump of four (t = 1.52, correlation 0.88); the refutation named beforehand (5 per cent of the run without the option) not met: the remainder of the 64-shell run from t = 2 belongs to the modes \|n\| > 4 |
| Q2 first order unchanged | odd TT coefficients of gt within 1e-8 | 2.7e-11 to 8.1e-11 at 0.54 <= t <= 6.04 (core-20261202-064107-ae576a1) | held |
| Q3 second-order TT field | even TT part of gt within 1e-3 | 0.9e-4 to 1.9e-4 (same run) | held |
| Q4 second-order K of a tensor-only run | changes by more than 0.1 | even K (mean removed) 1.28e-13 without, 1.67e-12 with the option at t = 0.54 (change 13 times its size; 6.8 to 8.5 at t = 1.03 to 2.01; 1.1 to 1.3 after); chi/<chi> 4.4e-14 and 4.3e-13 at t = 0.54, 2.9e-13 and 1.24e-12 frozen from t = 4 | held |
| Q5 scalar kicks | even M of the pair = source-free propagation of its slice residual: correlation >= 0.95, ratio in [0.85, 1.15] at 0.1 <= t <= 1.0 | as written: held to t = 0.59 (correlation 0.962), 0.924 to 0.709 at t = 0.69 to 0.98 (core-20261202-064242-c237907). Without the box mean (reading added after; core-20261202-065409-4fd6d41): ratio 0.9982 to 0.9998, correlation 0.9981 to 1.0000 at all twelve times 0.098 <= t <= 1.178; the box mean is 6.3e-13 to 7.9e-13 | failed as written after t = 0.6; without the box mean held |
| Q5 odd parts | phi and K of the pair within 1e-8 | phi 0.7e-10 to 1.2e-10; K 0.4e-8 to 1.3e-8 (rounding of K = -3 against an odd part of 1e-8) | phi held; K missed by 1.3 at the first dumps |
| Q6 second-order phi of the scalar pair | change between 1e-4 and 0.3 at t = 0.98 (estimate eps1) | 0.26 at t = 0.98; 0.041 (t = 0.10), 0.12 (0.49), 0.46 (0.88), 0.089 (1.18); even K changes by a factor 1.5 to 6.7, even chi by 3 to 13 | inside at t = 0.98; the estimate "order eps1" is too low by ten |
| example deck, both sectors at once (one run, not a pair) | rms M with the option over without: 0.2 to 0.6 at t = 0.5, 0.1 to 0.45 at t = 1.0; phi and gt_xy within 1e-6, K and chi within 1e-3; no stop, fields finite | 0.376 at t = 0.54 (5.47e-12 against 1.457e-11), 0.240 at t = 1.03 (4.96e-12 against 2.065e-11), 0.184 at t = 1.23; phi within 7.2e-8, K and chi within 1.1e-5; gt_xy changes by 2.3e-6 to 3.1e-6 (it holds the longitudinal second-order part the correction feeds; the TT coefficients were not recomputed for this pair); both runs exit 0, fields finite; rms H - <H> of one run changes little (0.78 to 1.02 of the run without, 0.54 at one dump): it is dominated by a part of first order in the amplitude, 3.8e-11 on the slice (run core-20261202-065910-c91c748, `fig_k2_example.png`) | M held; phi, K, chi held; gt_xy failed as written (above 1e-6, below the refuting 1e-4) |

### 8.5 What it changes in a second-order observable

- Constraint records: the kicks' part of H and of M at non-zero wave vectors falls to a
  per cent or less while the entering modes are resolved (|n| <= 4 on 32 cells), and to
  6 to 15 per cent once the modes up to |n| = 8 are in; the slice's part (3.1) and the
  box mean of M stay. In the record of ONE run with both sectors (not the even part of a
  pair) M falls to 0.2 to 0.4 of its value without the option and stops at the part of
  first order in the amplitude, the discretisation error of the first-order fields
  (5e-12 here); H of one run is dominated by that part and hardly changes.
- The transverse-traceless field: nothing at second order (Q3, and P4 before it: a run
  whose constraint sector differs by order one has the same even TT part within 1.5e-4,
  the rounding level; run core-20261202-061506-51185a7). The correction is a trace and a
  longitudinal tensor; (H, M_i, Theta, Lam_i) are scalar and vector quantities and reach
  the TT part of gt_ij or At_ij only through products with first-order fields.
- Second-order scalar quantities: they change by order one. In a tensor-only run the
  uncorrected evolution has almost no second-order K (1.3e-13) and the corrected one has
  what the Hamiltonian constraint asks for (1.7e-12): the factor 13 of Q4. In the scalar
  sector the second-order phi moves by 4 to 46 per cent (Q6). So the skewness of the
  curvature perturbation, where it is of second order in the stochastic amplitude, is
  not fixed by the first-order formalism: the uncorrected run and the corrected run are
  two members of the family of 8.1, and they differ at the order of the effect. Which
  statistics of Track E's delta N readings move, and by how much, is not measured here
  (those readings come from the nonlinear super-horizon evolution of first-order kicks;
  the second-order kick terms enter them at relative order of the kick's second-order
  part) [JUDGEMENT; a paired run with the option on a production deck would measure it].

### 8.6 What a non-linear tensor result can claim now

- That the second-order TT field of a run is the response of Einstein's equations to the
  first-order fields under the convention "the kick is transverse and trace-free with
  respect to delta_ij", and that it is insensitive at second order to the constraint
  residual and to its removal (P4, Q3). It cannot claim that this convention is the
  second-order stochastic source.
- An upper bound or an order of magnitude for scalar-induced or tensor-tensor TT power
  in the gauge of the run, with the lattice leakage separated (Track E's point (c)).
- Not: a comparison with a published second-order spectrum (section 9), a second-order
  scalar statement that does not say which member of the family of 8.1 was run, or
  constraint preservation at second order without the option; with it, preservation
  holds up to the box mean of M_a, the slice's own residual and the mesh's remainder.

### 8.7 Second round (batch 59): the build on core-v0.12, the cases left untested, the remainder

Build of the merge with release core-v0.12 (`scratch/core/exe/core_kick-order2b/`; source
of the option unchanged). Predictions in the journal, entries 14 to 16 and 19, outcomes in
17, 18, 20, 21, 23 to 25 (entry 22: the card reader and the restated clause K1); scripts `k2b_runs.py` (runs), `k2b_cases.py` (bytes, pairs, lattice),
`k2_tensor.py` (now on any mesh: `--nroot`, `--modes`, `--save-fields`), `k2_shells.py`,
`k2b_card.py` (card check). 32^3 and one MeshBlock unless said; both sectors means
noise_mode_scale = 1 with the tensor sector.

| Test | Prediction | Outcome (run) | Verdict |
|---|---|---|---|
| R1 option absent, regression | 75 of 75 identical with `.work/build_cpu_v12` | REGRESSION PASS, 75 of 75 (core-20261202-092303-b6d2e0d) | held |
| option absent, scalar-field deck | BNP (both sectors) equal to the same deck on core-v0.12 in every value, mode file and record row | 13 of 13 dumps, 26 of 26 mode files, 27 of 27 rows of each record identical (core-20261202-093747-2deba0b, reading -093909-bfeebdf) | held |
| Q7 several MeshBlocks | one against eight MeshBlocks of 16^3, both sectors, to t = 1.03: every field of every dump identical, with and without the option; records may differ in the last bits | 5 of 5 dumps identical in every field and 10 of 10 mode files, with and without the option; records 1.1e-14 (`.sf.hst`), 1.3e-14 (`.sf.tens.hst`), 5.3e-3 in the worst column of `.sf.con.hst` (signed box means near zero), the same with and without (core-20261202-090655-8f44089, readings -091213-48985bc, -093347-76f0ab0) | held |
| Q8 restart | continued with `-r` from the restart file of t = 0.5: every later dump, mode file and record row identical | 2 of 2 dumps, 4 of 4 mode files, 10 of 10 rows of each record identical (core-20261202-092300-06ccb87; first try core-20261202-091208-e4c60a3 failed on an argument passed in the environment) | held |
| Q9 `noise_tensor_mode_eq = lattice` | tensor only: slice identical to the shells run's; rms M without box mean with over without the option at most 0.12 (t = 0.5) and 0.02 (t = 1.0) | slice 27 of 27 fields identical; 0.0698 and 0.0082, then 0.0095 (1.52), 0.065 (2.01); with the option the lattice run's rms M equals the shells run's to four digits (6.341e-13, 1.362e-13, 3.017e-13, 3.121e-12) (core-20261202-092300-06ccb87) | held |
| Q10 `noise_level = 1` | scalar pair: even M without box mean follows the source-free propagation of its slice residual, correlation >= 0.95, ratio in [0.85, 1.15], 0.1 <= t <= 1.0 | ratio 0.9989 to 0.9998, correlation 0.9997 to 1.0000; box mean 6.3e-13 to 8.4e-13 (core-20261202-093414-734bd7a, reading -093719-6618e87) | held |
| Q12 both sectors, a pair of signs | even M without box mean, with over without: at most 0.15 (t = 0.5), 0.1 (t >= 1.0); odd parts of phi, gt_xy within 1e-8, of M within 1e-3; even K changes by more than 2 | 0.995, 0.722, 0.429, 0.316, **0.219** (t = 0.15 to 0.54), 0.151, 0.096, 0.058, 0.040, 0.029 (t = 1.03), 0.019, 0.013; odd phi 1e-10, gt_xy 1e-10 to 3e-10, **odd M 3.9e-3 to 2.1e-2** (1.8e-14 to 4.3e-14 absolute); even K 2.2 to 7 times (core-20261202-092323-2023478, readings -093423-1bc9618, -093454-d53726f). The pair whose step differs by 1e-12 changes the odd M by 3.7e-3 to 2.0e-2 and phi, gt_xy by the same amounts (-093511-3acf28a): the odd change is rounding | M ratio failed as written at t = 0.54 (the slice's residual still decaying), held from t = 1.0; odd M failed as written, a run that could have shown more than rounding did not |
| P10 the remainder: mesh or a missing term | the same 54 shells on 64 cells, option absent: rel = rms(derivation - run)/rms(run) at most 3e-2 for 2.0 <= t <= 3.1 (32 cells: 6.4e-2, 0.157, 7.4e-2); refuted (a missing term) at 6e-2 | 2.5e-3, 7.9e-3, 6.7e-3 at t = 2.01, 2.50, 3.02: a factor 26, 20, 11 below 32 cells (order 3.5 to 4.7); not predicted: 2.1e-2 at t = 0.52 (1.9e-13 absolute, the size of the 64^3 rounding floor of M) (R64N, core-20261202-090410-9302835; reading -095150-59d2a8a) | held |
| P11 truncation against the products at the Nyquist plane | 32 cells, the 41 shells n2 <= 48 (no second-order component above 12): largest rel over 1.5 <= t <= 3.6 in [2.5e-2, 1.2e-1] for truncation, at most 1.5e-2 for the Nyquist products | 6.26e-2, 6.79e-2, 3.94e-2, 3.88e-2 at t = 2.01 to 3.53 (54 shells: 6.4e-2, 0.157, 7.4e-2, 7.85e-2) (R32T, core-20261202-093414-734bd7a; reading -094420-5fa6f85; baseline -093600-4272be1) | truncation; the Nyquist products refuted as the cause |
| P12 the option's remainder on the same meshes | first two dumps: correlation >= 0.95, ratio in [0.85, 1.15] against the slice's source-free propagation (box mean removed); from t = 2: what is left at most 2e-2 of the uncorrected M on 64 cells, in P11's bracket within a factor 2 on 41 shells | 64 cells: 0.964/0.964 (t = 0.52), **0.751/0.751 (t = 1.01)**, left 0.25, 0.59, 0.69 per cent at t = 2.01, 2.50, 3.02 (core-20261202-095809-9d6d1cd); 41 shells: 0.998/0.999, 0.985/0.986, left 0.95, 6.2, 4.4, 5.9, **9.2** per cent at t = 1.52 to 3.53 (core-20261202-094534-8a7f779) | remainder clauses held on 64 cells; failed as written at t = 1.01 on 64 cells, on the rounding floor (a step change of 1e-12 moves that M by 23, 15, 6.5 per cent at t = 0.52, 1.01, 1.52; core-20261202-100206-00b3c13) and at t = 3.53 on 41 shells (factor 2.4) |
| per shell (not predicted) | reported, not judged | the relative remainder per shell rises with k h (1e-2 at k h = 1.2 to 0.3 at 2.6, t = 2.50); 32 cells with 54 and 41 shells and 64 cells lie on one curve against k h; 0.1 to 1 per cent of the difference's power next to the Nyquist plane (core-20261202-095738-b6fea6a, `fig_k2_shells.png`) | agrees with P10, P11 |
| card check | clauses K1 to K5 of journal entry 16 (K1 restated in entry 22 before any card output) against the rounding spread of two processor realisations | queued, q0156; realisations BPu, BPd, BMu, BMd (core-20261202-092323-2023478), C64u, C64d (core-20261202-093249-a65b0c2); reader tested with a realisation as card (core-20261202-095301-af9191a) | pending |

What the remainder is, in one paragraph: the 6 to 16 per cent of the kicks' momentum
residual that the derivation misses from t = 2 on (and that the option leaves) is
truncation of the mesh's differences acting on the second-order field at k h above 1.
With the same modes on 64 cells it falls to 0.25 to 0.8 per cent (P10; a missing term would
have left 6 to 16), with the 13 top shells removed on 32 cells it stays at 4 to 7 per cent
although no product reaches the Nyquist plane (P11; the Nyquist products would have left at
most 1.5), and per shell the relative remainder is one function of k h on all three meshes.
Which differences (the second differences of the evolution against the first-difference
symbol of the reference, or the dispersion of the first-order fields) is not separated; the
lattice mode functions, which remove the latter, leave the option's remainder unchanged
(Q9) [JUDGEMENT]. Practical reading: the option's remainder at non-zero wave vectors is a
mesh error of the second-order field, at most 1 per cent where the entering modes have
eight or more cells per wavelength.

### 8.8 The family (batch 64): members, what the long-wavelength system selects, tests

Source item kick-family of core (decision 0074 item 2(a)), branch `core/kick-family`.
Derivation, predictions and outcomes, the failed ones included: `tracks/core/JOURNAL-kick-family.md`
(entry 1 was written before any code). Source: `athenak/src/scalar_field/scalar_field_kick2_family.cpp`
(new). Scripts: `tracks/core/analysis/kick_family/`. Executables and READY:
`scratch/core/exe/core_kick-family/`.

**The family.** Let c = (cphi, cPi, cchi, cK, cA_ij, cg_ij) be second-order additions to
the kick. With the operators of the background (section 4; error third order) the rates of
the constraints are

    dH/dt   = J_H + (4/3) K cK - 16 pi (Pi cPi + V' cphi) + 2 lap cchi + chi_b d_i d_j cg_ij
    dM_i/dt = J_i + d_j cA_ij - (2/3) d_i cK + 8 pi Pi d_i cphi                           (8.2)

(a second-order cPi enters M at third order only; cchi and cg_ij do not enter M). Kicks of
the momenta alone, as P0's coarse-grained ADM system (P0 lines 650 to 674 and 690) and P1's
numerical scheme (P1 line 492) write them; not P1's long-wavelength system (SIeq), which
kicks the field as well (Sigma_phi, P1 line 106) [corrected in batch 72]: seven functions,
four equations, and the general solution with ONE free scalar function f(x, t) of second
order and a free transverse-traceless tensor (set to zero in every member here):

    cPi = f,     cK = -(3/(4 K)) (J_H - 16 pi Pi f),
    cA_ij longitudinal, D_j cA_ij = -J_i[sPi + f, sK + cK]      (the solve (8.1), unchanged)   (8.3)

| value | f | cK | what it is |
|---|---|---|---|
| `true`, `k` | 0 | -(3/4) J_H/K | all of J_H into the expansion rate (sections 8.1 to 8.7) |
| `pi` | J_H/(16 pi Pi) | 0 | all of J_H into the field momentum |
| `flow` | -J_H (K Pi - V')/(16 pi Pi V') | -(3/4) J_H Pi/V' | (cK, cPi) = (dK/dt, dPi/dt) of the cell's own Friedmann flow times dtau = -J_H/(16 pi Pi V'): member (b) of Track E's CHECK.md part 5. It is `k` + lambda (`pi` - `k`) with lambda = 1 + 3 H Pi/V' = d/(d + 3), d = (dPi/dt)/(H Pi): `k` in slow roll, singular where V' = 0 |
| `time` | d(sPi dt_N)/dt, dt_N = dN/(alpha_b H_b) | from (8.3) | the first-order kick of Pi applied at the cell's own number of e-folds, dN = N_cell - <N> (equation (8.5)) |

If kicks of the coordinates are allowed as well, cchi enters (8.2) only through its
Laplacian: at leading order in gradients a second-order kick of the conformal factor is
unconstrained, and it is a second-order curvature perturbation. The constraints alone
therefore do not fix the second-order zeta at all; what forbids cchi is (L2) below. The
shift of a whole cell along its own flow, (cphi, cPi, cchi, cK) = d/dt (phi, Pi, chi, K)
dtau, is neutral (the residual time reparametrisation of the synchronous gauge at leading
order in gradients).

**Does the long-wavelength system select a member?** The system both papers start from
[VERIFIED at the lines]: P1 (SIeq), lines 102 to 110, "formulated in the uniform efolds
gauge": d phi/dN_b - pi = Sigma_phi; d pi/dN_b + (3 - eps1) pi + V'/H^2 = Sigma_pi; H^2 = V/(1
- pi^2/(6 M_Pl^2)), every quantity that of the cell. P0 (SImine), lines 704 to 713, the same
limit of its own equations: d_t Pi = -3 Pi - V'/H^> + (1/H) S_Pi with t = N_b, Pi = H^> d_t phi
without a source, the same Friedmann relation; the source carries the background H. Three
properties: (L1) the expansion rate of a cell is a function of its (phi, Pi) and has no kick
of its own; (L2) the clock is the number of e-folds, all cells are kicked at equal N, and N
(the conformal factor) is not kicked; (L3) the kicks act on the field and its momentum with
amplitudes that are functions of N_b alone and linear in the Gaussian amplitudes, as SIeq (P1
lines 112 to 120) and SImine (P0 line 708, the noise carries 1/H of the background) print
them. (L3) is NOT the setting of P1's own runs: "stochastic backreaction is switched on" (P1
line 520) with local values of the coefficients, its level 2 (P1 lines 487, 783 to 788),
which P1 calls a second-order correction "important for e.g. non-gaussianity" (P1 line 790).
Assumptions: (A1) leading order in gradients at the time of the kick; (A2) At_ij and the
gradient energy of a cell neglected (P0 line 506); (A3) amplitudes of the global background
(levels 0 and 1; P1's runs use level 2, lines cited under (L3)); (A4) zero shift in both
slicings; (A5) the carrier of the noise is the momentum per proper time, Pi = dphi/dtau (P0
line 708, the code's first order); P1's system as printed carries it in pi = dphi/dN (P1
lines 106 and 107), which adds sPi [d_N H/H + d_N eps1/(3 - eps1)] to f on the same slices
(Track E's `DERIVATION.md` (3.5); not built as a member) [corrected in batch 72].

- From (L1): the cell's Friedmann constraint is the Hamiltonian constraint without its
  gradient and At terms, so a kick (sPi + cPi) of the momentum of a cell in the state (K_b +
  K1, Pi_b + Pi1) forces

      cK = -(3/(4 K)) (J_H^0 - 16 pi Pi cPi),    J_H^0 = (4/3) K1 sK - 16 pi Pi1 sPi           (8.4)

  which is (8.3) without the term -2 At^ab sA_ab of J_H (the papers' sK = 12 pi Pi_b sPi/K_b
  is this relation linearised). Every member obeys it. (L1) alone selects nothing; it says
  that the free function is the second-order kick of the field momentum, and that K never
  carries a kick of its own. Measured (8.8 tests, C4): in a member that kicks only Pi the
  second-order K is not small, it follows the momentum through the evolution.
- From (L2): cchi = 0; the wider family is excluded at leading order.
- From (L3) with (L2): the cell receives the kick (S_Pi/H_b)(N) dN when its own scale factor
  is e^N. On the code's slices of equal proper time (geodesic slicing, P1 line 503) the cell
  x has N_cell = N_b(t) + dN(x, t); per unit coordinate time its long-wavelength kick is
  (dN_cell/dt) (S_Pi/H_b)(N_cell), the code applies sPi(t). To second order

      f_N = sPi(t + dt_N) (1 + d(dt_N)/dt) - sPi(t) = d/dt [ sPi dt_N ],   dt_N = dN/(alpha_b H_b)   (8.5)

  and for any slicing displaced by a first-order dt_T from the code's, f_T = d(sPi dt_T)/dt:
  at leading order in gradients the free scalar function of the family is the choice of the
  slicing on which the papers' first-order kick is simultaneous.

Answer (corrected in batch 72 as Track E's check lists, its items a to e; the algebra of
(8.2) to (8.5) and of the table holds term by term there). (i) The long-wavelength system
selects only after THREE choices, each of which the papers state at first order alone: the
slicing on which the kick is simultaneous, the variable that carries the noise (A5), and
whether the coefficients of the noise are the background's or the cell's (A3). K is slaved
and chi is not kicked in every case; with carrier Pi and background coefficients, f is fixed
by the slicing of simultaneity. (ii) On those two conditions it selects `k` (f = 0) if the
kick is simultaneous in proper time, the slicing of P1's runs (geodesic slicing, P1 lines 483
and 503; P0's full equations, lines 653 to 659, are written for a general lapse and four
gauge families, P0 line 694, so they are simultaneous on the coordinate slices of whichever
gauge is evolved, in proper time only in geodesic slicing), and `time` (f = f_N) if the
process is that of (SIeq)/(SImine), kicked at equal e-folds. The papers hold both readings and relate
them at first order only (P0 lines 694 and 695: "evidence of small-gauge invariance of our
equations at first order", "the gauge-invariance of the fully non-linear equations is less
obvious"). (iii) `pi` and `flow` are selected by no slicing: f = sPi (K1/K - Pi1/Pi) is not
d(sPi dt_T)/dt for a dt_T that is a function of the state. They solve the constraints by
slaving the matter to the kick of K, the reverse of (L1); `pi` is the noise carried by K
with Pi slaved, `flow` moves the momenta along the cell's flow without moving phi (Track E's
check, item 12). (iv) With carrier Pi and background coefficients, the pair {`k`, `time`} is
what the long-wavelength system allows; P1's printed carrier and P1's level 2 lie outside it
(level 2 moves a_zeta by +4.43e-3 of itself, 12 times the {`k`, `time`} separation of
3.67e-4; Track E, run E-20261202-170230-822b879, one seed). `pi` and `flow` are two members
the constraints allow, not a bracket of what they allow: the constraints allow any f, and
lambda of `flow` runs to -1e3 deeper in the ultra-slow-roll phase, so these two bound
nothing.

**The sentence a note may use** (Track E's CHECK.md section 8; decision 0076 item 2, which
reads decision 0075 item 1(a) with this change): "The constraints do not fix how the
first-order kicks are completed at second order: one scalar function, the second-order kick
of the field momentum, remains free. The long-wavelength Langevin systems of both papers fix
it only once the slicing on which the kick acts, the variable that carries the noise and the
coefficients of the noise (background or local) are chosen, which the papers state at first
order alone. With the field momentum as carrier and background coefficients, the slicing of
the papers' numerical runs (equal proper time) and that of their Langevin systems (equal
e-folds) give two completions that change the local coefficient of the curvature
perturbation (and its skewness) by 1.3e-4 and 5.0e-4 of itself, 3.7e-4 apart; completions
that only satisfy the constraints span 2.9 per cent; the local noise coefficients of P1's
runs (its level 2) change it by 4.4e-3 (32^3, band |n| <= 8; three seeds, one for level 2)."

What stays free beyond leading order: the share of the shear term -2 At^ab sA_ab of J_H
between K and Pi; the two transverse-traceless functions; terms with d_i dt_N. And (A1) is
not small in the runs: the decks kick at noise_sigma = 1, k = a H, where the dropped terms
are of relative order sigma^2 = 1. The selection is exact only in the limit sigma -> 0 that
the long-wavelength system assumes. Track E's point (CHECK.md part 5) stands beside it: the
coarse-graining of an exact solution is no member of the family at all, because the window
does not commute with the constraint operators at second order.

On a slice of equal proper time, the part of dN made by the evolution is the time integral
of the perturbation of the expansion rate, of order eps1 dPi/Pi. But the decks' initial
slice is NOT flat: chi = chi_b (1 + 2 Psi) (`coord/INTERFACES/scalar_field_2.md` line 50),
and the member `time` takes dN = N_cell - <N> with N_cell = -(1/2) ln chi, the absolute
volume, so it keeps the slice's Psi: "equal e-folds" also depends on the origin of N.
Measured by Track E (run E-20261202-164143-d7bf136, the same deck and seed with a homogeneous
initial slice): rms dN = 3.64e-7 on the slice against 1.1e-7 to 3.0e-7 from the evolution,
and `time` - `k` changes by 14 per cent [corrected in batch 72, Track E's item d]. So `time`
differs from `k` by little while eps1 is small (the delta-N table below), with an origin of
N that a note must state.

**The option.** `<scalar_field> noise_kick_consistent = true | k | pi | flow | time`
(`false` or absent: off, nothing of either file runs). Values for release (decision 0075
item 1(c)): `true`, `k`, `pi`, `time`; `flow` stays a documented scouting value. `true` and `k` are the member of
sections 8.1 to 8.7 with its arithmetic untouched (the existing kernel stands in an else
branch). For the others step (1) of 8.2 is `Kick2FamilyLoad`: J_H as before, f and cK of
the member, f added to the right-hand side of Pi (the task SF_Kick runs after SF_CalcRHS and
before SF_ExplRK), sPi + f and sK + cK into the momentum operator; steps (2) to (4) are
shared. `time` forms d(sPi)/dt in every stage without a new state: shell factors and kick
factor are functions of the lockstep data y, so their time derivative is the directional
derivative along dy/dt, a central difference of `NoiseModeRHS` at y +- h dy/dt (h = 1e-4/H_b),
one more synthesis with the differenced shell factors, then `NoiseModeRHS(y)` again. dN and
the expansion rate of a cell are taken against the box means of the SAME stage: at an
intermediate stage of the low-storage integrator ln a of the lockstep data and of the mesh
differ by (H dt)^2 = 2e-3, four orders above a first-order dN (journal entry 2). Stops, beside
those of 8.2: `time` with `noise_level` other than 0; a correction that is not finite in any
cell (`pi` needs Pi != 0, `flow` also V' != 0), with the count of cells and the time.
`noise_kick_consistent_report = N` prints for these members one more line per call (rms f,
rms d(sPi)/dt). Lines touched in shared files (against `origin/core/kick-order2`):
`scalar_field_kick2.cpp` (one line in `Kick2Init`: `Kick2Member(pin)` for `GetBoolean`; four
lines around the kernel of step (1): the branch), `scalar_field.hpp` (seven lines after the
declarations of the option), `CMakeLists.txt` (one line). Example deck
`problems/scalar/usr_stochastic_consistent_time.athinput` (runs: core-20261202-150027-2f83ef2).
Cost: `time` about 12 per cent above `k` on a processor at 32^3 (79.5 to 82.8 s against 71.2
to 71.3 s for 26 cycles with 13 dumps, three runs at a time on shared cores: not a timing
run; run core-20261202-143755-7f102e0); `pi` and `flow` as `k`.

**Tests** (processors, 32^3, the deck and mode files of 8.4; predictions in the journal,
entries 2 to 4, before the runs; outcomes entry 5). Runs: members
core-20261202-143755-7f102e0, reading core-20261202-145435-eda3476
(`analysis/kick_family/fig/fig_kf_members.png`), constraints and U1
core-20261202-145549-d16bdbc, U1b core-20261202-145707-d49ebac, regression
core-20261202-143746-4c5ce3a.

| Test | Prediction | Outcome | Verdict |
|---|---|---|---|
| R1 option absent | 75 of 75 regression items identical with `.work/build_cpu_v12` | REGRESSION PASS, 75 of 75 | held |
| B1 existing member | every field of 13 dumps of the pair member with both sectors identical to the executable of core/kick-order2 (`core_kick-order2b/athena_cpu`); `k` identical to `true` | 13 of 13 dumps, 26 of 26 mode files identical, both | held |
| B2 restart | continued from the restart file of t = 0.5: later dumps identical, pi, flow, time | 2 of 2 dumps, 4 of 4 mode files identical, each | held |
| B3 eight MeshBlocks of 16^3 | identical for pi, flow; time at rounding (below 1e-11) | pi, flow 5 of 5 dumps identical; time 1 of 5, largest difference 2.1e-13 | held |
| C1 constraints, pair of signs with both sectors | even M_a without box mean and even H without mean within [0.8, 1.25] of member k's; the box mean of the even M_a the same to three digits | the four members agree to four digits in both (even M_a 2.992e-12, 2.991e-12, 2.992e-12, 2.992e-12 at t = 0.54 for k, pi, flow, time; without the option 1.368e-11); box mean equal to five digits, also without the option | held |
| C1(d) scalar pairs | even M_a without box mean = source-free propagation of the slice residual: correlation >= 0.95, ratio in [0.85, 1.15] | ratio 0.9934 to 1.0000, correlation 0.9935 to 1.0000 for pi, flow, time at fourteen times to t = 1.26 | held |
| C1(e) tensor sector, pi | as Q1 at t = 0.54, 1.03 | correlation 0.9985, 0.9849; ratio 0.9986, 0.9854 | held |
| C2 first order | odd parts against k: phi, Pi, gt_xy within 1e-8, K, chi within 1e-7 | gt_xy 2.8e-10, phi at most 4.3e-9, K 1.0e-8, chi 2.3e-9; Pi of `pi` 1.3e-8 to 2.2e-8 (flow 2.1e-9, time 7.7e-10) | held but for Pi of `pi` (third order: a second-order kick of Pi times a first-order field) |
| C3 transverse-traceless second order | TT part of the change of the even gt_ij at most 1e-3 of the TT part of the even gt_ij | 1.6e-3 at the first dump (t = 0.15), 9.5e-4 falling to 2.4e-4 after, the same for the three members and for the pair without the option; absolute 3e-16 to 6e-16, the rounding of gt_ij; the whole change of gt_ij is 100 to 13600 times its TT part | failed as written at one dump; no TT change beyond rounding |
| C4 second-order scalars against k | pi: K above 0.5, phi and Pi above 0.05; time between 1e-4 and 1 and below pi's; flow 0.03 to 0.13 of pi's | pi: K 0.73 to 3.96, phi 29 to 91, Pi 6 to 104 times k's; time: K 0.04 to 0.31, chi 0.05 to 0.37, phi 31 falling to 1.8; flow 0.064 of pi's change in K at every dump (lambda = 0.063) | held but for the phi of time (above 1: member k has almost no second-order phi) |
| C4 tensor sector alone | time = k; pi: even K below 0.3 of k's | time equal to k in every digit; pi: even K 1.1 to 4.4 times k's | time held; pi failed: K follows the kicked momentum (8.4) |
| U1b time derivative of the kick | the code's rms d(sPi)/dt within 2e-3 of the five-point difference of dumps at a quarter of the step | ratio 1.000046 (at the full step the dumps cannot resolve it: 0.9906) | held |

So: every member removes the same residual to four digits, leaves the first order and the
transverse-traceless second order alone, and the members differ in the second-order field
momentum f, from which the second-order K, chi and phi follow.

**What the members do to the delta-N statistics** (the measurement of Track E's
`kick2/dn_pairs`, its list and reader read through git at 0069a815a; 32^3, band |n| <= 8,
mode amplitudes +-1 at identical random numbers; member minus "option absent" at the
reading time N* + 10; predictions journal entries 3 and 3b, outcome entry 6). Runs: members
core-20261202-145049-17903c3 and core-20261202-145428-82d4173; "absent" and `k` are Track
E's run E-20261202-124925-ab2a243 (with my executable one member of each has its dumps
value for value); reading core-20261202-154003-54cead8 (`analysis/kick_family/fig/fig_kf_dn.png`);
leading-order calculation `kf_predict.py`, core-20261202-145333-086be0e (run before the
members were read).

| | `k` (4 seeds) | `pi` (4) | `flow` (2) | `time` (2) |
|---|---|---|---|---|
| Delta a_zeta (local coefficient; a_zeta = 6.7579e-3) | +8.752e-7 +- 0.051e-7 | +1.2763e-4 +- 0.016e-4 | -6.466e-5 +- 0.11e-5 | +3.3045e-6 +- 0.027e-6 |
| Delta skewness (skewness 2.7162e-3) | +3.517e-7 | +5.128e-5 | -2.587e-5 | +1.3245e-6 |
| relative change of the skewness | 1.29e-4 | 1.89e-2 | -9.56e-3 | 4.90e-4 |
| relative change of the variance | 6.4e-10 | 5.83e-8 | -3.62e-8 | 1.33e-9 |
| Delta excess kurtosis | 4.0e-9 | 5.7e-7 | -2.7e-7 | 1.6e-8 |
| largest change of a tail count (2, 3 sd; 32768 cells) | 0 | 1 | 0 | 0 |
| first order (odd zeta) against absent | 1.8e-8 | 4.1e-8 | 2.8e-8 | 1.8e-8 |
| leading order of Delta a_zeta (separate universe) | zero | +2.95e-4 | -1.01e-4 | +2.34e-6 above `k` (measured +2.43e-6) |

The change is made while the band enters and is conserved afterwards (the same at N* + 5,
N* + 7.5, N* + 10 at seed 0, run core-20261202-151411-5736358); all of it is in the state
(Delta a_R = -Delta a_zeta to four digits), none in the end-surface map. The pair the
long-wavelength system allows (carrier Pi, level 0), {`k`, `time`}, moves the skewness by
1.3e-4 and 4.9e-4 of itself; the two members `flow` and `pi`, which only the constraints
allow, by -0.96 and +1.89 per cent (not a bracket: see (iv)); variance and tails do not
move. Track E reproduced every number of this table with its own reader and added a third
seed for `flow` and `time` (run E-20261202-163121-0369441: flow -6.536e-5 +- 0.095e-5, time -
k +2.477e-6 +- 0.044e-6). The leading-order response int f G dt (G = dN_end/dPi of the
cell's Friedmann flow, the kick and the first-order fields from the code's own mode
functions) gives the signs, the order and `time` to 4 per cent, `pi` and `flow` to a factor
2 to 2.5. WITHDRAWN (batch 72, Track E's item e): the explanation of that factor given in the
journal of the branch, "the model leaves out what the initial slice already holds of the
lowest shells", is refuted by a run in which it could fail: the same deck and seed with a
homogeneous initial slice (Track E, E-20261202-164143-d7bf136) has the same first-order
variance (4.471e-3 against 4.479e-3; the model 1.585e-3) and the members' differences within
5 per cent (14 per cent for `time`). The model's own first order is what is off; its cause is
not named [JUDGEMENT of Track E: the gradient terms that the separate-universe response
drops, 11 to 16 per cent of the friction term at noise_sigma = 1]. The agreement for `time`
may be fortuitous. Limits: one deck, one band, one mesh; the band |n| 9 to 32 of
the production runs enters deeper in the ultra-slow-roll phase, where Pi falls by six
orders and lambda of `flow` runs to -1e3: not run; `pi` and `flow` may stop there on a
non-finite correction.

**Not done, not tested (batch 64).** The card build with the new members: its check is
queued (q0167, list `analysis/kick_family/card.list`, reader `kf_card.py`, clauses in
journal entry 5; the processor realisations exist, run core-20261202-145912-f78b2e5, and
the reader holds with a realisation as card, run core-20261202-152426-45b41e7). `time` at
noise_level 1 (the run stops) and with a lapse that is not uniform (the formula assumes
it); `pi`, `flow`, `time` at 64 cells, with `noise_tensor_mode_eq = lattice`, at
`noise_level = 1` (pi and flow run there; no test); a transverse-traceless second-order
member and a member that also shifts sA_ij in time (not written); the members on a
production deck (band to |n| = 32, 128 cells); a check by a second agent of the derivation
of (8.4), (8.5) and of `kf_predict.py`.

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

State after round 2 (batch 59); what round 1 listed and round 2 tested is in section 8.7.

- The option on a card: the card check is queued (q0156, clauses in journal entries 16 and
  22) and has not run; until it has, `athena_gpu` is untested.
- `nghost` 2 or 3; a production deck (256^3); several MPI ranks, refined meshes, MeshBlocks
  in more than one pack, `nfields > 1`, `noise_level = 2` (the run stops on each).
- A corrected initial slice (the slice's residual (3.1) stays), and any removal of the
  box mean of M_a.
- The run with both sectors without the option (U32T) against a reference: the odd,
  scalar x tensor part of M is covered by (3.3) and not evaluated; both sectors were tested
  with the option as a pair of signs only against the run without it (Q12).
- Theta and Gam^i - Gamtd^i of a run (not in a dump): tested only through M and H.
- Lapses other than geodesic, a shift, damp_kappa2.
- Within the truncation found in section 8.7: which differences (the evolution's second
  differences against the reference's first-difference symbol, or the first-order
  dispersion) carry it; the 1e-13 to 2e-13 floor of M on 64^3 is rounding (a step change of
  1e-12 moves it by 6 to 23 per cent) and was not tested with a pair of signs; the excess of both option runs at t = 1.52 (round 1).
- (9.1) against a source; the transformation as an analysis tool; the second-order TT
  reference of section 9.
- The effect of the option on Track E's delta N statistics is measured at 32^3 and band
  |n| <= 8 for four members (8.8, last table); at the production band and mesh it is not.
  Any statistic of the curvature perturbation beyond first order depends on the second-order
  completion of the kicks (decision 0069), and with the option it is that of one member of
  the family of 8.8.
- Batch 64 (the further members): the list "Not done, not tested (batch 64)" at the end of
  section 8.8.
- A check by a second agent: Track E's, in progress (`tracks/E-stoch-inf/kick2/check/`).

## 11. How to redo it

From the worktree root, each line a registered run (`harness/bin/nrpic-run submit --kind
scouting --gate G2 --purpose ... --cores N -- <command>`; the scripts take the output
directory as `'$NRPIC_RUN_DIR'`). A = `tracks/core/analysis/kick_order2`:

    python3 A/t_unit.py OUT                              # U1 to U5
    python3 A/k2_tensor.py <U32TO dir> OUT               # P1, P2, controls
    python3 A/k2_runs.py OUT                             # K0M K1P K1M NK N16 (5 cores, 6 min)
    python3 A/k2_tensor.py OUT/K1P OUT2 --kappa1 1.0 --tmax 6.1 --no-controls
    python3 A/k2_tensor.py OUT/NK OUT3 --no-kicks --tmax 6.1
    python3 A/k2_tensor.py OUT/N16 OUT4 --nmax2 16 --tmax 6.1 --no-controls
    python3 A/k2_pairs.py <U32TO dir> OUT OUT5           # P4, P8
    python3 A/k2_runs.py OUT6 SP SM                      # scalar pair (2 cores, 1 min)
    python3 A/k2_scalar.py OUT6 OUT7                     # P5'
    K2_EXE=<athena_cpu of core_kick-order2> python3 A/k2_runs.py OUT8 N0P CKP CKM SKP SKM   # option
    python3 A/k2_option.py <U32TO dir> OUT OUT8 OUT6 OUT9    # Q0, Q2 to Q6
    python3 A/k2_tensor.py OUT8/CKP OUT10 --no-kicks --demean --tmax 6.1   # Q1
    python3 A/k2_left.py <U32TO dir> OUT OUT8 OUT11      # parts of what the option leaves
    python3 A/k2_scalar.py OUT8 OUT12 SKP SKM            # Q5
    K2_EXE=... python3 A/k2_runs.py OUT13 CR1 ; python3 A/k2_report.py OUT13/CR1 OUT14
    K2_EXE=... python3 A/k2_runs.py OUT15 C16
    python3 A/k2_tensor.py OUT15/C16 OUT16 --no-kicks --demean --nmax2 16 --tmax 6.1
    python3 A/k2_example.py OUT17 <athena_cpu of core_kick-order2>    # example deck, twin
    python3 A/k2_neutral.py OUT17 OUT18                  # option absent against the release
    python3 tracks/core/analysis/release/regress_v04.py --base <core_nrpic_v11/athena_cpu> \
        --new <athena_cpu of core_kick-order2> --out OUT19 --cores 3

Round 2 (batch 59; executable of `core_kick-order2b`, the default of `k2b_runs.py`):

    python3 tracks/core/analysis/release/regress_v04.py --base .work/build_cpu_v12/src/athena \
        --new <athena_cpu of core_kick-order2b> --out OUT20 --cores 2          # R1
    python3 A/k2b_runs.py OUT21 --cores 1 MB1 MB8 MB1N MB8N RSA            # Q7, Q8 (5 min)
    python3 A/k2b_runs.py OUT22 --cores 1 --rsa OUT21/RSA RSB CL NL         # Q8, Q9
    python3 A/k2b_runs.py OUT23 --cores 1 BP BM BNP BNM BPu BPd BMu BMd     # Q12, card side
    python3 A/k2b_runs.py OUT24 --cores 1 S1P S1M R32T R32TC                # Q10, P11, P12
    python3 A/k2b_runs.py OUT25 --cores 2 R64N R64C                         # P10, P12 (55 min)
    python3 A/k2b_runs.py OUT26 --cores 2 C64u C64d                         # card side (30 min)
    python3 A/k2b_runs.py OUT27 BNPv12                                      # option-free path
    python3 A/k2b_cases.py OUT28 --runs OUT21 OUT22 OUT23 OUT27 --ckp OUT8/CKP
    python3 A/k2b_cases.py OUT29 --runs OUT23 --only pair --pair-names BPu,BMu,BP,BM
    python3 A/k2_scalar.py OUT24 OUT30 S1P S1M                              # Q10
    python3 A/k2_tensor.py OUT24/R32T OUT31 --no-controls --tmax 3.6 --nmax2 48 \
        --modes A/inputs/modes_tensor_usr_n48.txt --tag r32t --save-fields   # P11
    python3 A/k2_tensor.py OUT24/R32TC OUT32 --no-kicks --demean --tmax 3.6 --nmax2 48 \
        --modes A/inputs/modes_tensor_usr_n48.txt --tag r32tc               # P12
    python3 A/k2_tensor.py OUT25/R64N OUT33 --no-controls --tmax 3.1 --nroot 64 --tag r64n --save-fields
    python3 A/k2_tensor.py OUT25/R64C OUT34 --no-kicks --demean --tmax 3.1 --nroot 64 --tag r64c
    python3 A/k2_tensor.py <U32TO dir> OUT35 --no-controls --tmax 3.6 --tag u32to_b --save-fields
    python3 A/k2_shells.py OUT36 N32s54=OUT35/fields_u32to_b.npz N32s41=OUT31/fields_r32t.npz \
        N64s54=OUT33/fields_r64n.npz
    python3 A/k2b_card.py OUT37 --card <card run> --proc OUT23 OUT25 OUT26   # card check

Batch 64, the family (section 8.8; F = `tracks/core/analysis/kick_family`, executable
`.work/build_cpu_kf/src/athena` or `scratch/core/exe/core_kick-family/athena_cpu` as KF_EXE):

    python3 tracks/core/analysis/release/regress_v04.py --base .work/build_cpu_v12/src/athena \
        --new <athena_cpu> --out OUT40 --cores 2                               # R1
    python3 F/kf_runs.py OUT41 --cores 3 B_true_P B_true_M B_pi_P B_pi_M B_time_P B_time_M \
        B_flow_P B_flow_M N_P N_M B_k_P B_old_P RA_pi RA_time RA_flow M8_pi M8_time M8_flow \
        S_time_P S_time_M S_pi_P S_pi_M S_flow_P S_flow_M T_true_P T_true_M T_pi_P T_pi_M \
        T_time_P T_time_M T_flow_P T_flow_M RB_pi RB_time RB_flow              # 16 min
    python3 F/kf_read.py OUT42 --runs OUT41                                    # B1 to B3, C1 to C5
    python3 A/k2_scalar.py OUT41 OUT43 S_pi_P S_pi_M                           # C1(d); also flow, time
    python3 A/k2_tensor.py OUT41/T_pi_P OUT44 --no-kicks --demean --tmax 2.1   # C1(e)
    python3 F/kf_runs.py OUT45 --cores 1 U_time ; python3 F/kf_dsdt.py OUT46 OUT45/U_time   # U1b
    python3 F/kf_predict.py OUT47                                              # leading order
    python3 F/kf_dn_list.py pi,time,flow 0-1 > LIST ; python3 F/kf_dn_run.py LIST OUT48 --cores 3
    KF_E_TRK=<snapshot of tracks/E-stoch-inf at 0069a815a> python3 F/kf_dn_all.py OUT49 \
        --eoff <E-20261202-124925-ab2a243> --member k=<the same>:0-3 pi=OUT48/pi:0-3 \
        flow=OUT48/flow:0-1 time=OUT48/time:0-1 --dumps 4 --procs 4 --predict OUT47/kf_predict.json
    python3 F/kf_runs.py OUT50 --cores 1 B_pi_Pu B_pi_Pd B_pi_Mu B_pi_Md ...   # card side
    python3 F/kf_card.py OUT51 --card <card run of F/card.list> --proc OUT41 OUT50          # card check

<U32TO dir> = `/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-211309-cf82fa8/U32TO`.
Predictions without a dump: `k2_tensor.py none OUT --predict-only --times t1,t2,...
[--kappa1 K] [--no-kicks] [--nmax2 N]`. A second agent should start from the tables of
sections 5 and 8.4 and the JSON files of the runs named there, not from this text's
conclusions.
