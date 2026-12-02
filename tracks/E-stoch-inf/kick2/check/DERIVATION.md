# Second-order residual of the stochastic kicks: an independent derivation

Helper kick2/check of E-stoch-inf, 2026-12-02 01:10 PST. Written and committed BEFORE reading
core's derivation (`origin/core/kick-order2:tracks/core/interfaces/kick_second_order.md`);
what I had read of core's work at this point: the READY file of
`scratch/core/exe/core_kick-order2/` (it names the form of core's correction:
`Khat += -(3/4) J_H/K` and a longitudinal `At_ij += D_i W_j + D_j W_i - (2/3) delta_ij D.W`).
Sources of the equations below: the code on `main` (release core-v0.12):
`athenak/src/z4c/z4c_calcrhs.cpp` lines 395-689 (right-hand sides),
`athenak/src/z4c/z4c_adm.cpp` lines 202-527 (the ADM constraints the dumps hold),
`athenak/src/z4c/z4c.cpp` lines 327-372 (algebraic projection after every stage),
`athenak/src/scalar_field/scalar_field_noise.cpp` lines 598-899 and
`scalar_field_noise_tensor.cpp` lines 325-450 (the kicks), `scalar_field_rhs.cpp` line 240
(`S_i = -Pi d_i phi`). Labels: [DERIVED] = follows from those equations by the steps shown.

## 0. Variables and conventions (the code's)

chi_psi_power = -4: `gamma_ij = gt_ij / chi`, `K_ij = At_ij / chi + (1/3) gamma_ij K`,
`K = Khat + 2 Theta`, det gt = 1, gt^ij At_ij = 0 (enforced after every stage by
`AlgConstr`). Indices on tilded objects are moved with gt. Decks of Track E: lapse frozen
(alpha = 1), zero shift, kappa1 = kappa2 = 0, no dissipation.
The dumped constraints are the ADM ones (z4c_adm.cpp 484-508), covariant:

    H   = R + K^2 - K_ij K^ij - 16 pi E          = R + (2/3) K^2 - At_ij At^ij - 16 pi E
    M_i = D_j K^j_i - D_i K - 8 pi S_i

In conformal variables (my reduction, [DERIVED]; uses det gt = 1, gt^ij At_ij = 0):

    M_i = d_j At^j_i - (1/2) At^jk d_i gt_jk - (3/2) At^j_i d_j ln chi - (2/3) d_i K - 8 pi S_i   (0.1)

(`At^j_i = gt^jk At_ki`; the first two terms are Dt_j At^j_i.) With
`gt^il M_l = d_j At^ij + Gt^i_jk At^jk - (3/2) At^ij d_j ln chi - (2/3) gt^ij d_j K - 8 pi gt^ij S_j`.

## 1. The kicks as the code applies them

Every stage, after `Z4c::CalcRHS`, the code adds to the right-hand sides:

- tensor (`NoiseTensorKick`): `d_t At_ij += -(alpha_b/2) T_ij`, T_ij transverse and
  trace-free with the FLAT metric and the stencil wave vector (zz = -(xx + yy));
- scalar (`Kick`, one field): `d_t Khat += -alpha eps1 I`,
  `d_t At_ij += alpha eps1 (delta_ij I/3 - T^S_ij)` with `delta^ij T^S_ij = I` (the stencil
  projector k_i k_j / k^2 of the curvature noise I), and `d_t Pi += (pi_b/H) I`
  (pi_sign = 1).

After the update `AlgConstr` removes the trace of At with respect to gt. So the increment that
survives in a step dt is, with `kap_ij` the At-kick rate:

    dAt_ij = dt [kap_ij - (1/3) gt_ij gt^kl kap_kl]                                         (1.1)

Write gt_ij = delta_ij + h_ij (h first order: tensor part, and in a scalar run also the
trace-free scalar part the evolution builds), ln chi = ln chi_b + c (c first order),
At = A (first order), K = K_b + k (k first order), Pi = pi_b + p, phi = phi_b + f.
Then gt^kl kap_kl = -h_kl kap_kl + O(3) (kap is trace-free with delta), and (1.1) is
`dAt_ij = dt [kap_ij + (1/3) delta_ij h_kl kap_kl] + O(3)`.

## 2. Instantaneous residual left by one kick (second order in the amplitude)

Linearise (0.1) and H in the increment, keep second order in the amplitude [DERIVED]:

    dM_i / dt = - d_j(h_jk kap_ki) + (1/3) d_i(h_kl kap_kl) - (1/2) kap_jk d_i h_jk
                - (3/2) kap_ij d_j c                                       (geometric part)
                - 8 pi dS_i/dt                                             (matter part)    (2.1)

(flat contractions; d_j kap_ji = 0 used: true for the tensor kick, and true for the scalar At
kick together with the Khat kick at FIRST order, where `d_j kap_ji - (2/3) d_i (dK/dt) = 0`
by the stencil projector; the Khat kick contributes no second-order term to M because
`-(2/3) d_i K` is linear.)

    dH / dt = -2 A_ij kap_ij + (4/3) k (dKhat/dt) - 16 pi p (dPi/dt)              (2.2)

(the term -2 A^ij dAt_ij uses gt^ij A_ij = 0, so the trace correction of (1.1) drops; the
background At is zero, the background part of (4/3)K dK and of -16 pi pi_b dPi cancels at
first order by the choice of the kick factors: (4/3)(-3H)(-eps1) - 16 pi pi_b^2/H
= 4H eps1 - 4H eps1 = 0 with eps1 = 4 pi pi_b^2/H^2.)

Matter part of (2.1): `S_i = -Pi d_i phi`, `dS_i/dt = -(dPi/dt) d_i f`, so
`-8 pi dS_i/dt = +8 pi (pi_b/H) I d_i f`.

Special cases:

(T) tensor only (the member U32TO: scalar amplitude 0, so c = k = p = f = 0 at first order,
h = h^TT, A = A^TT), alpha = 1, kap = -(1/2) T:

    S^M_i = (1/2) d_j(h_jk T_ki) - (1/6) d_i(h_kl T_kl) + (1/4) T_jk d_i h_jk               (2.3)
    S^H   = A_ij T_ij                                                                       (2.4)

(2.3) has a box mean: the two total derivatives vanish in the mean, (1/4) <T_jk d_i h_jk>
does not in general (mean of a product of two first-order fields). (2.4) has a positive
expectation where the kick feeds the tensor mode it is in phase with: it is the change of the
tensor kinetic energy -A.A that the kick makes and that nothing in the kick balances.

(S) scalar kicks: (2.1) with kap = eps1 (delta I/3 - T^S), the c-term from the first-order
conformal factor, the h-term from the trace-free scalar part of gt grown by the evolution
(zero on the initial slice of `id = stochastic`? [TO VERIFY] from slice code), and the
matter term 8 pi (pi_b/H) I d_i f; (2.2) with all three terms.

The same expressions give the residual of the INITIAL slice (tensor part:
gt = (delta + H) det^(-1/3), At = -(1/2) B with B TT): replace kap by -(1/2) B in (2.3):
`M_i(t=0) = - d_j(H_jk A_ki) + (1/3) d_i(H_kl A_kl) - (1/2) A_jk d_i H_jk` with A = -(1/2)B,
and H(t=0) = R^(2)[H] - A_ij A_ij (+ the scalar parts).

## 3. How the residual evolves afterwards (Z4c, alpha = 1, beta = 0, kappa = 0)

Define the conformal-connection constraint `G^i = Gt^i - gt^jk Gt^i_jk`, Z^i = G^i/2
(Z4c: Gt^i = Gt^i_d + 2 gt^ij Z_j). From the right-hand sides [DERIVED, exact for these
gauge settings]:

(a) `d_t gamma_ij = -2 alpha K_ij` holds exactly (the chi and gt equations), so K_ij is the
    extrinsic curvature of the slicing; the scalar field uses K = Khat + 2 Theta
    (scalar_field_rhs.cpp line 137), so matter is conserved on that geometry.
(b) The Ricci tensor in d_t At_ij and in Ht contains d_b Gt^c (evolved) where the ADM Ricci
    has d_b Gt^c_d: `R^Z4c_ab - R_ab = (1/2)(gt_ca d_b G^c + gt_cb d_a G^c)` exactly, and
    `R^Z4c - R = chi d_c G^c`. Combining d_t At_ij (trace-free part) and d_t K
    (= d_t Khat + 2 d_t Theta), the ADM extrinsic curvature obeys
        d_t K_ij = [ADM right-hand side]_ij + alpha Sig_ij,
        Sig_ij = (1/2)(gt_ci d_j G^c + gt_cj d_i G^c)                               (3.1)
    exactly (no other Z or Theta term survives for beta = 0, kappa = 0).
(c) `d_t Theta = (alpha/2)(H + chi d_c G^c)` and
    `d_t G^i = 2 alpha (gt^ij M_j + gt^ij d_j Theta)` (the matter terms of Gt and of M are the
    same, -16 pi alpha gt^ij S_j; the Theta coefficients combine as -(1/3)+1 = 2/3 against
    -(2/3)(Khat + 2 Theta) of M).

With (3.1), the measured constraints obey the ADM propagation equations plus the terms that
Sig_ij adds (dH = 2K dK - 2K^ij dK_ij, dM_i = D^j dK_ij - D_i dK) plus the kick sources of
section 2. Linear in the constraint fields about FLRW (gamma = a^2 delta, chi = a^-2,
K_b = -3 H_b), one comoving Fourier mode, `d_j -> i q_j` (q: the stencil first-derivative
wave vector, since every derivative involved is a first difference of the code):

    Theta' = (1/2) H + a^-2 i q.Z                                                            (3.2)
    Z'     = M + i q Theta                                                                   (3.3)
    H'     = -6 H_b H - 2 a^-2 i q.M - 8 H_b a^-2 i q.Z + S^H                                (3.4)
    M'     = -3 H_b M - (1/2) i q H - a^-2 (q^2 Z - q (q.Z)) + S^M                           (3.5)

(the -6 H_b H, -2 D^i M_i, -3 H_b M_i, -(1/2) d_i H terms are the standard ADM constraint
propagation 2 alpha K H - 2 alpha D^i M_i, alpha K M_i - (alpha/2) D_i H for alpha = 1 [BACKGROUND];
-8 H_b a^-2 i q.Z = (4/3) K_b chi 2 d.Z and a^-2(...) = D^j Sig_ij - D_i Sig are from (3.1)
[DERIVED].) Consequences:
- Flat limit: the transverse part of M obeys M_T'' = -q^2 M_T through Z_T (it would be frozen
  under pure ADM propagation); the longitudinal part and H obey the ADM wave system and drive
  Theta and Z_L. So the measured M is NOT the time integral of the kick source: a kick's
  transverse residual oscillates at the light speed of the box while sub-Hubble.
- Expansion: without sources M decays as a^-3 times the oscillation; once q/a << H_b the
  transverse part goes as a^-3 (the Z coupling is suppressed by a^-2 q^2).
- The k = 0 (box-mean) mode: M_0' = -3 H_b M_0 + <S^M>, H_0' = -6 H_b H_0 + <S^H>, no
  coupling: the box mean of M is only fed by the mean of the source and falls as a^-3. A
  correction made of divergences (gradients of anything) cannot cancel <S^M>.

Controls this predicts to FAIL (part 2 of the package): (i) sources S^M = S^H = 0 after t = 0
(only the slice's residual propagated) must miss the measured M once the kicks of entering
modes have acted; (ii) the Z/Theta coupling switched off (pure ADM propagation, (3.2)-(3.3)
dropped and the Z terms of (3.4)-(3.5) zero) must miss the transverse part from the first
oscillation on (time of order 1/q, i.e. t ~ 0.3 for |n| = 4).

## 4. What a consistent kick must add, and the freedom left [DERIVED]

To cancel S^H(x) and S^M_i(x) at every stage the kick needs second-order increments. If only
momenta may be kicked (Khat, At_ij, Pi: 7 functions) the constraints are 4 equations:

- H at second order is moved by dKhat ((4/3) K_b dKhat), by dPi (-16 pi pi_b dPi), not by a
  second-order At (its contraction with the zero background At vanishes);
- M_i at second order is moved by d_i dKhat (-(2/3) d_i), by the divergence of a second-order
  At (its longitudinal-vector part), not by dPi (S_i = -Pi d_i phi and d_i phi_b = 0);
- the transverse-traceless part of a second-order At moves neither (d_j TT = 0, A_b = 0).

So: transverse M fixes the transverse-vector part of At; longitudinal M and H fix two of the
three scalars (dKhat, dPi, the scalar part E of At: `At = (d_i d_j - delta d^2/3) E`); free:
ONE scalar function (how H is split between Khat and Pi, equivalently between Khat and E) and
the TWO TT functions (any second-order TT increment). Allowing the metric (chi, gt, phi) to be
kicked enlarges the family further. Core's member (READY): H entirely to Khat
(`dKhat = -(3/4) J_H/K` per unit time: indeed (4/3) K dKhat = -J_H), M with
`d_j(D_i W_j + D_j W_i - (2/3) delta D.W) - (2/3) d_i dKhat = -J_M` (vector W), no TT part.
This is a member of the family above; the box mean of S^M is outside any member.

Expected sizes of the free parts, for the "order one" claim: a second-order increment of
Khat of size dKhat ~ J_H/(4 H_b) changes the local expansion and hence second-order delta N
by an amount of the same order as the second-order scalars themselves (J_H is quadratic in
the first-order fields, the same order as R^(2)): an order-one relative change of
second-order scalars between members is what dimensional reasoning gives [JUDGEMENT], not
an accident of the member; the TT part enters the scalar sector only at third order, so the
second-order TT field is NOT moved by the scalar freedom at second order [DERIVED], which is
the pattern "TT unchanged, scalars changed by order one" that core reports.
