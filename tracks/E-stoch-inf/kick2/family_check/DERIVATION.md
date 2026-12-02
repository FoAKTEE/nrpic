# What the long-wavelength system implies for the second-order kick: own derivation

Second agent, Track E, batch 65, 2026-12-02. Written and committed BEFORE section 8.8 of core's
`kick_second_order.md` was opened (journal entry 0 lists what was read before, including the one-line member
formulas of `scratch/core/exe/core_kick-family/READY`). Labels: [VERIFIED] read at the locator or derived here
step by step; [BACKGROUND] standard, not checked here; [JUDGEMENT]; [TO VERIFY].

Units of the code: G = c = 1, so the Friedmann constraint is K^2/3 = 8 pi E, E = Pi^2/2 + V, and
eps1 = 4 pi Pi^2/H^2 (`coord/INTERFACES/scalar_field.md` lines 39-50: Pi = n^mu d_mu phi, K = -3H in FLRW).
P0 = arXiv:2401.08530 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`), P1 = arXiv:2512.14649
(`kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`); read with `scripts/read_lines.py` (python3 -I).

## 1. The two long-wavelength systems as printed

P1, equation `eq:SIeq` (lines 103-111), introduced (line 102) as "formulated in the uniform efolds gauge ... where
patches of the universe are then evolving independently":

    d phi/dN_b - pi = Sigma_phi,   d pi/dN_b + (3 - eps1^>) pi + V'(phi)/(H^>)^2 = Sigma_pi,
    (H^>)^2 = V/(1 - pi^2/6)                                                       (M_Pl = 1)

with the noises of `eq:SInoise` (lines 113-120): Sigma_phi = F^-1{dW/dN_b delta phi_k alpha_k}, Sigma_pi the same
with delta pi_k, alpha_k Gaussian (lines 121-128). The amplitudes delta phi_k, delta pi_k are those of linear theory
and W depends on N_b: background quantities. [VERIFIED at the lines]

P0, equation `eq:SImine` (lines 705-713), stated (line 704) "by fixing d_t N = 1, i.e. choosing t as the background
efolding N_b, and beta^i = 0 ... H^> = -K^>/3 = 1/alpha^>, and hence alpha^> is given by the Hamiltonian constraint
in the long wavelength limit":

    d_t Pi^> = -3 Pi^> - V'(phi^>)/H^> + (1/H) F^-1{S_Pi},    Pi^> = H^> d_t phi^>,
    (H^>)^2 = V/(1 - (d_t phi^>)^2/6)

The noise acts on Pi only; the field equation has none; the prefactor of the noise is printed 1/H, without the
superscript > that the potential term carries (line 708). Line 714: "with our own noise term F^-1{S_Pi} at first
order". Lines 716-730: the two systems are identified at first order (P1's Sigma combination equals P0's S_Pi in the
long-wavelength limit, eq. `eq:NoiseUniNlong`). [VERIFIED at the lines]

Common to both, as printed: (i) simultaneity on surfaces of equal e-folds (P1 line 102, P0 line 704); (ii) H, that is
K, follows from the local Friedmann constraint (P1 line 108, P0 lines 704 and 710); (iii) no noise on the number of
e-folds or the scale factor (the e-fold number IS the time); (iv) noise amplitudes from linear theory on the
background, stated at first order. They differ in the variable that carries the noise: P1 the pair (phi, pi) with
pi = dphi/dN - Sigma_phi; P0 the proper-time momentum Pi = H dphi/dN alone.

## 2. The code's first-order kick as a separate-universe kick

Code (decks alpha = 1, beta = 0; `kick_second_order.md` section 1, lines 116-123):
d_t Pi += sPi = alpha_b (Pi_b/H) I_R, d_t Khat += sK = -alpha_b eps1 I_R, d_t At_ij += sA_ij = alpha_b eps1
(delta_ij I_R/3 - T_ij); phi and chi are not kicked. All coefficients are background functions of the code time t,
which is the proper time tau of every cell (alpha = 1): the kick is simultaneous on surfaces of equal proper time.

Per cell (separate universe): state (phi, Pi, K, N_loc) with N_loc = -(1/2) ln chi (volume element chi^(-3/2)),
Friedmann C = K^2/3 - 8 pi (Pi^2/2 + V) = 0. The kick changes C at the rate (2/3) K sK - 8 pi Pi sPi; on the
background (2/3)(-3H)(-eps1 I_R) - 8 pi Pi_b (Pi_b/H) I_R = 2 H I_R (eps1 - 4 pi Pi_b^2/H^2) = 0. So the code's
first-order kick is: noise on Pi with a background amplitude, phi unkicked, K slaved to Friedmann at first order,
N_loc unkicked. This is P0's form (noise on Pi only) on surfaces of equal proper time. It is not P1's form literally
(P1 kicks phi at first order, Sigma_phi != 0); P1 reaches it only through P0's first-order identification (lines
716-730). [VERIFIED: algebra above]

sA_ij is a traceless k^ k^-shaped kick of size eps1 I_R, not suppressed by a gradient: the momentum constraint at
first order, d_j sA_ja = (2/3) d_a sK (mode by mode: i k_j sA_ja = i eps1 I (k_a/3 - k_a) = (2/3) i k_a sK), forces
it once K is kicked and phi is not. It has no counterpart in either long-wavelength system (no shear there).
[VERIFIED: algebra]

## 3. Second order: what a long-wavelength system implies

Second order here means: first-order state (delta phi, delta Pi, delta K, delta N, delta At) times first-order
kick rate. (The square of a kick increment within a step vanishes as dt -> 0: the source I_R is a smooth function of
time, not a Wiener increment.) A long-wavelength system with noise defines the kick by three things:

- S, the slicing on which it is simultaneous: a time label T(tau, x) = tau + dtau(tau, x) + O(2) per cell, the noise
  being a background function of T (dtau first order, a function of the cell's state);
- c, the variable that carries the noise with a background amplitude (rate per unit T fixed by linear theory);
- the slaving of the other momenta: K by Friedmann; At by the momentum constraint (outside the system).

General result. Let sigma_c(T) be the background noise rate of c per unit T, (dPi/dc) the partial derivative at
fixed phi (and N_loc) with K slaved, evaluated in the cell. The kick of Pi per unit of the code time is
(dPi/dc)_cell sigma_c(T(tau, x)) dT/dtau. Expanding T = tau + dtau, (dPi/dc)_cell = (dPi/dc)_b (1 + delta ln dPi/dc),
and using (dPi/dc)_b sigma_c(tau) = sPi(tau) (the first-order kick):

    f = d_tau (dtau sPi) + sPi [ delta ln(dPi/dc) - dtau d_tau ln(dPi/dc)_b ]                       (3.1)

The bracket is the first-order perturbation of ln(dPi/dc) on the slices of S instead of those of proper time.
(d_tau at fixed x; sPi depends on x through I_R(tau, x).) The second-order kick of K follows from the Hamiltonian
constraint; with the full constraint of the code, H = R + (2/3)K^2 - At.At - 16 pi E, whose rate under kicks is
(4/3) K dK - 2 At.dAt - 16 pi Pi dPi (R and V depend on the metric and phi, which are not kicked):

    cK = (3/(2 K_b)) [ 8 pi Pi_b f + 8 pi delta Pi sPi - (2/3) delta K sK + delta At_ab sA_ab ]     (3.2)

The long-wavelength systems contain the first three terms in the bracket; the last (shear) term is not in them, and
"K takes it" is an extra rule (section 5). The kick of the conformal factor: zero in every case (iii); of phi: zero
for P0's carrier. [VERIFIED: derivation; (3.1) and (3.2) are the content of this section]

### 3.1 Equal proper time, carrier Pi (the code's first order)

dtau = 0 and dPi/dPi = 1: f = 0, cK from (3.2) with f = 0. Every second-order correction of the Hamiltonian
constraint goes into K. Conformal factor and phi: no kick.

### 3.2 Equal e-folds, carrier Pi (P0's printed system)

The slice label T is the background proper time at which the background has the cell's e-folds:
N_b(T) = N_loc(tau, x), so dtau = delta N/H_b with delta N = N_loc - N_b(tau) = -(1/2)(ln chi - ln chi_b), and in the
code's time t: dt_N = delta N/(alpha_b H_b). With c = Pi the bracket of (3.1) vanishes:

    f_N = d_t ( sPi delta N/(alpha_b H_b) )                                                       (3.3)
        = sPi [ delta H/H_b + eps1 delta N ] + (delta N/(alpha_b H_b)) d_t sPi     (alpha_b = 1;
          delta H = -delta K/3 is d_t delta N; d_t ln(1/H_b) = eps1 H_b)

cK from (3.2) with f = f_N. Conformal factor and phi: no kick. This is P0's printed system taken literally at
second order (noise 1/H with background H, line 708) on its printed slicing (line 704).

### 3.3 Other carriers on the same slices (what else is free)

(a) Carrier K, Pi slaved (proper time): dPi/dK = (2/3) K/(8 pi Pi), bracket delta ln(K/Pi):

    f_K = -sPi delta ln(Pi/H) = sPi (delta H/H_b - delta Pi/Pi_b)       (isotropic, shear term aside)  (3.4)

i.e. the K kick stays sK and Pi absorbs the isotropic part of the Hamiltonian residual: from (3.2) with cK = 0 and
the shear term left out, f = [(2/3) delta K sK - 8 pi delta Pi sPi]/(8 pi Pi_b); with sK = -eps1 I_R,
sPi = (Pi_b/H) I_R and eps1 = 4 pi Pi_b^2/H^2 the first term is -(1/3) delta K Pi_b I_R/H^2 = -sPi delta K/(3H), so
f = sPi (-delta K/(3H) - delta Pi/Pi_b) = (3.4). [VERIFIED: algebra] So a member that puts the residual into Pi is
"K carries the noise", not a slicing.

(b) Carrier pi = dphi/dN (P1's printed variable, with Sigma_phi set to zero to stay on the code's first order), on
equal e-folds: Pi = H pi with H slaved, H^2 = 8 pi V/(3 (1 - 4 pi pi^2/3)); dPi/dpi = H/(1 - eps1/3) = 3H/(3 - eps1);
the rate per unit T contains also dN = H dtau, already in dT/dtau. Bracket of (3.1): delta_N ln(3H/(3 - eps1)):

    f_pi = f_N + sPi [ delta_N H/H_b + delta_N eps1/(3 - eps1) ],                                    (3.5)

delta_N X = delta X - (delta N/H_b) d_tau X_b the perturbation on the e-fold slices. delta eps1 = eps1 (2 delta Pi/Pi
- 2 delta H/H). The extra term is of order eps1 x (first-order relative perturbation) x sPi, the same order as the
terms of f_N other than delta N d_t sPi/H (section 6 sizes it on the members' dumps). [VERIFIED: algebra; that P1's
system "means" carrier pi at second order is JUDGEMENT: P1 states its noise at first order with Sigma_phi != 0.]

(c) Local amplitude: P0 with 1/H^> in place of 1/H in the noise (the potential term has H^>; Starobinsky's noise
amplitude H/(2 pi) is usually evaluated at the local field [BACKGROUND]): bracket -delta_N ln H, f = f_N - sPi
delta_N H/H_b.

So the long-wavelength systems fix f once three choices are made: slicing (3.1 dtau), carrier and amplitude (3.1
bracket). The two papers PRINT the same slicing (equal e-folds) and DIFFERENT carriers (P0 Pi, P1 (phi, pi)), both
with background amplitudes at first order. Equal proper time is printed by neither long-wavelength system; it is
the slicing of the papers' numerical-relativity runs (P1 line 86: "solved ... in the synchronous gauge") and of the
code. [VERIFIED at the lines; the conclusion is a JUDGEMENT on what "the papers' system" means beyond first order]

## 4. Which members can come from a slicing

A slicing member has, by (3.1) with carrier Pi, f = d_t(dtau sPi) = (d_t dtau) sPi + dtau d_t sPi, where dtau is a
first-order scalar of the cell's state (tau, N_loc, phi, K, Pi, rho, ...). Its kick therefore contains the term
dtau d_t sPi, i.e. the time derivative of the noise, d_t I_R. At a point x, I_R and d_t I_R are different random
combinations of the modes (each mode enters with W'(t) and W''(t), R_k and R_k'); d_t I_R is not a function of I_R and
of the cell's state. A kick of the form f = sPi g(state) + (shear) (no d_t I_R) can come from a slicing only with
dtau = 0, and then f = sPi d_t dtau = 0. Hence every member with f proportional to I_R times a function of the state
and f != 0 is not a slicing member; it is a carrier or amplitude choice (3.3) or none. Equal e-folds (3.3) does carry
dtau d_t sPi; equal field (dtau = -delta phi/Pi_b), uniform expansion (dtau = -delta K/(d_t K_b)) and every other
slicing give further members of the same kind, each with a d_t sPi term. [VERIFIED: argument; it assumes that the
slice label is a scalar of the state, never of the instantaneous noise, which is what a slicing is.]

A member that moves the momenta (Pi, K) along the cell's own flow by a time dtau, without moving phi, is not a
slicing either: a slicing shifts the time at which the noise acts, not the state (moving the state along the flow
would move phi by Pi dtau too). [VERIFIED: definition]

## 5. Assumptions this derivation needs (to be compared with core's A1 to A4)

- D1 the noise rate is a background function of the slice label (printed: P1 lines 113-120, P0 line 708).
- D2 K (H) is slaved by the local Friedmann constraint (printed: P1 line 108, P0 lines 704, 710).
- D3 no kick of N_loc, chi, phi beyond first order (printed for N: both; for phi only P0).
- D4 the carrier is Pi (printed only by P0; P1's carrier is (phi, pi)).
- D5 the shear part of the Hamiltonian residual goes into K, and At's scalar and vector parts follow from the
  momentum constraint (printed by neither: neither long-wavelength system has shear or a momentum constraint).
- D6 the cell's e-folds are N_loc = -(1/2) ln chi and its expansion -K/3 on the code's slices (leading order in
  gradients; the corrections are of order (k/aH)^2 at the kick, which is 1 at noise_sigma = 1).

## 6. What remains for the check

(i) Compare (3.3) and (3.2) with core's 8.4 and 8.5 term by term. (ii) Size the terms of (3.3) and the extra term of
(3.5) on the members' dumps (first-order odd parts), and the gradient terms of D6 (Laplacian of phi against the
long-wavelength terms of the field equation; 3-curvature against K delta K in the Hamiltonian constraint).
(iii) Numbers of the members: Delta a_zeta with my own reading.
