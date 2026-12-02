# The second-order transverse-traceless part of the conformal metric, derived from the code

Track E, package `tt2/check` (decision 0074 item 4(a); decision 0065 item 3 (b)-(d)).
Written 2026-12-02 BEFORE opening section 2 of core's `tt_second_order.md` or its journal or
`sf_tt2.py`; of core's text only the header and section 1 ("Setting": orders, symbols,
projector) were read. Every equation below is read off the source of this worktree's
AthenaK (release core-v0.12 merged into main), with file and line. Labels: [VERIFIED] read
in the source or checked by a run named in `JOURNAL.md`; [JUDGEMENT]; [TO VERIFY].

## 1. The equations the code integrates (alpha = 1, beta = 0, kappa1 = kappa2 = 0)

Variables: conformal metric gt_ab (`g_dd`), traceless conformal curvature At_ab (`vA_dd`),
chi (`chi`, chi_psi_power = -4, so `oopsi4` = chi and the physical metric is
gamma_ab = gt_ab/chi), Khat, Theta, evolved Gamma^a (`vGam_u`), field phi and Pi.
With the lapse frozen at 1 and the shift 0 every lapse and Lie-derivative term vanishes
and `z4c_calcrhs.cpp` (lines 433-690) reduces to [VERIFIED, read]:

    d_t gt_ab = -2 At_ab                                                     (1.1)
    d_t At_ab = chi (R~_ab + Rphi_ab) - (1/3) gt_ab R + K At_ab - 2 At_ac gt^cd At_db
                - 8 pi ( chi S_ab - (1/3) S gt_ab )                          (1.2)
    d_t chi   = (2/3) chi K,      K = Khat + 2 Theta                          (1.3)
    d_t K     = R + K^2 + 4 pi (S - 3E)   (sum of the Khat and 2 Theta equations)

with R = chi gt^cd (R~_cd + Rphi_cd) the physical Ricci scalar and

    R~_ab = (1/2)(gt_ca d_b Gam^c + gt_cb d_a Gam^c) + (1/2) Gamma^c d_c gt_ab
            - (1/2) gt^cd d_c d_d gt_ab
            + gt^cd ( G^e_ca G_bed + G^e_cb G_aed + G^e_ad G_ecb )          (1.4)

(`R_dd`, lines 392-414): G_cab = (1/2)(d_a gt_bc + d_b gt_ac - d_c gt_ab) (`Gamma_ddd`),
G^c_ab = gt^cd G_dab, and -- this matters -- the derivative term uses the EVOLVED Gam^c
while Gamma^c = gt^ab G^c_ab is computed from the metric (lines 384-389). The conformal
factor part (lines 416-440), with phi_c = -(1/4) ln chi:

    Rphi_ab = 4 d_a phi_c d_b phi_c - 2 DD_ab phi_c
              - 2 gt_ab gt^cd ( DD_cd phi_c + 2 d_c phi_c d_d phi_c ),
    DD_ab phi_c = d_a d_b phi_c - G^c_ab d_c phi_c,                          (1.5)

where the code forms d_a d_b phi_c as (dd_ab chi)/(-4 chi) + 4 (d_a phi_c)(d_b phi_c) and
d_a phi_c = d_a chi/(-4 chi) (exact identities). The scalar field
(`scalar_field_rhs.cpp:143-144, 236-262`): d_t phi = Pi, and

    chi S_ab - (1/3) S gt_ab = chi ( d_a phi d_b phi - (1/3) gt_ab gt^cd d_c phi d_d phi )   (1.6)

exactly (the pressure term `pres gt_ab/chi` of S_ab cancels in the trace-free part). Units:
G = 1, so the matter coupling is 8 pi (line 677).

Stencils (`utils/finite_diff.hpp`, NGHOST = 4): d_a is the centred sixth-order first
difference with symbol i q_a; the diagonal second derivative d_a d_a is the centred
second difference `Dxx` with symbol -q2_a; the mixed one, a != b, is `Dxy`, the product of
two first differences, symbol -q_a q_b. I write DD_ab for this lattice Hessian (symbol
-M_ab, M_ab = q_a q_b off the diagonal, q2_a on it) and lap = sum_a Dxx_a (symbol
-q2s). The lattice relations q2_a != q_a^2 (both equal k_a^2 to O(k^8 h^6)) are what make
a gradient field leak into a projector built from q [VERIFIED: symbols of the stencil
coefficients 3/4, -3/20, 1/60 and 49/18, -3/2, 3/20, -1/90].

At the end of every step `Z4c::AlgConstr` (`z4c.cpp:327-368`, called at the last stage,
`z4c_tasks.cpp:211`) rescales gt_ab to unit determinant and removes the gt-trace of At_ab.
To second order both changes are a multiple of delta_ab plus (trace of the first-order
field) x (first-order field); the first-order traces vanish (below), and the TT projector
annihilates delta_ab, so the projection is the same with or without them [JUDGEMENT from
the algebra; the run comparison would show a discrepancy if not].

The stochastic kicks (`scalar_field_noise.cpp:866-900`, `scalar_field_rhs.cpp:146-152`)
add to the right-hand sides of Pi, Khat and At_ab the synthesised noise fields times
coefficients of the background (`kick_pi_fac`, `kick_k_fac`, `kick_a_fac`, lines 674-677):
no factor of the evolved state multiplies them. They are therefore exactly linear in
`noise_mode_scale`: odd in a sign pair, with no second-order part [VERIFIED, read; tested
in the runs by the even part, see JOURNAL]. The At kick is delta-traceless
(Tzz = I_R - Txx - Tyy), so tr a = 0 and, with d_t g = -2a, tr g = 0 at first order.

## 2. Orders

    gt = delta + g + g2,  At = a + a2,  chi = chi_b (1 + u + u2),  K = K_b + kap + kap2,
    Gam^c = G^c + G2^c,  phi = phi_b + f + f2,  Pi = Pi_b + p + p2.

phi_b is homogeneous, so d_a phi = d_a f + d_a f2 exactly on the lattice. Background:
chi_b = a^-2, K_b = -3H; first-order traces tr g = tr a = 0 (section 1).

## 3. The second-order transverse-traceless system per wave vector

Let P be the TT projector built from q (P[X]_ab = Lambda_ab,cd(q) X_cd). P annihilates
delta_ab X and q_a V_b + q_b V_a exactly. Projecting the second order of (1.1)-(1.2):

    d_t H = -2 A,                                                            (3.1)
    d_t A = (1/2) chi_b q2s H + K_b A + P[Q] - (1/2) chi_b P[M] u2,           (3.2)

with H = P[g2], A = P[a2]. Equivalently

    d_t^2 H - K_b d_t H + chi_b q2s H = -2 P[Q] + chi_b P[M] u2.              (3.3)

In the continuum (q -> k, M -> k k): d_t^2 h + 3 H d_t h + (k^2/a^2) h = -2 Lambda[Q],
the familiar equation of the TT part of gamma_ab = a^2 (delta_ab + h_ab) in synchronous
(geodesic, zero-shift) coordinates. Derivation of the linear pieces:
- -(1/2) gt^cd d_c d_d g2_ab at linear order uses only Dxx (gt^cd = delta^cd):
  +(1/2) q2s g2_ab, which commutes with P.
- (1/2)(d_b G2_a + d_a G2_b): symbol (i/2)(q_b G2_a + q_a G2_b), annihilated by P. So the
  second-order Gamma never enters, nor the second-order constraint violation it carries.
- Rphi at linear second order: -2 d_a d_b phi2 - 2 delta_ab(...) with phi2 = -(1/4) u2
  + (quadratic, below): +(1/2) DD_ab u2, symbol -(1/2) M_ab u2. P[q q] = 0 but
  P[M] = P[diag(q2_a - q_a^2)] != 0 off the axes: the SECOND-ORDER STENCIL LEAK of the
  scalar u2 into the projection: chi_b x (1/2) DD u2 enters d_t a2 with symbol
  -(1/2) chi_b M u2, so its projection is -(1/2) chi_b P[M] u2 in (3.2). [The sign is
  tested by section 6; the size is ~ (q2_a - q_a^2)/q2s <= 3e-3 at |n| = 4 on 32 cells,
  zero on the axes.]
- K At: K_b A. -2 At gt^-1 At, -(1/3) gt R, the matter term and the chi factor have no
  linear second-order part outside delta_ab.

## 4. The quadratic source Q_ab (terms proportional to delta_ab dropped)

All derivatives are the code's stencils; products are pointwise on the grid; first-order
Christoffels G_cab = (1/2)(d_a g_bc + d_b g_ac - d_c g_ab), G^c_ab = G_cab, and
Gamma^c = sum_d d_d g_cd - (1/2) d_c tr g (computed from the metric).

From chi_b R~ (quadratic part of (1.4)):

    Q1  = (chi_b/2) ( g_ca d_b G^c + g_cb d_a G^c )        [evolved Gamma, first order]
    Q2  = (chi_b/2) Gamma^c d_c g_ab
    Q3  = (chi_b/2) g_cd DD_cd g_ab                          [from (gt^-1)^(1) = -g]
    Q4  = chi_b sum_{c,e} ( G_eca G_bec + G_ecb G_aec + G_ead G_edb )|_{d=c}
          i.e. chi_b delta^cd (G^e_ca G_bed + G^e_cb G_aed + G^e_ad G_ecb)

From chi_b Rphi (phi_c = -(1/4)[ln chi_b + u + u2 - u^2/2 + ...]):

    Q5  = -(1/4) chi_b d_a u d_b u
    Q6  = -(1/2) chi_b u DD_ab u
    Q7  = -(1/2) chi_b G^c_ab d_c u
    Q8  = +(1/2) chi_b g_ab lap u

(from 4 d phi d phi -> +(1/4) du du; -2 DD phi -> -(1/2) u DD u - (1/2) du du
- (1/2) G du; -2 g_ab delta^cd DD_cd phi -> +(1/2) g_ab lap u.)

From the factor chi = chi_b (1 + u) times the first-order Ricci
(R~1_ab = (1/2)(d_a G_b + d_b G_a) - (1/2) lap g_ab, Rphi1_ab = (1/2) DD_ab u
+ (1/2) delta_ab lap u):

    Q9  = chi_b u [ (1/2)(d_a G_b + d_b G_a) - (1/2) lap g_ab + (1/2) DD_ab u ]

From the trace removal -(1/3) gt_ab R with R1 = chi_b (d_c G^c - (1/2) lap tr g + 2 lap u):

    Q10 = -(1/3) g_ab chi_b ( d_c G^c - (1/2) lap tr g + 2 lap u )

From the extrinsic-curvature terms:

    Q11 = kap a_ab
    Q12 = -2 a_ac a_cb

From the matter, (1.6):

    Q13 = -8 pi chi_b d_a f d_b f

and Q = Q1 + ... + Q13. The field momentum p, the lapse and Theta separately do not enter.
G^c (first-order evolved Gamma) is not dumped; I set G^c = Gamma^c[g] (the first-order
Gamma constraint, which the evolution keeps if the first-order momentum constraint
holds: d_t (Gam - Gamma[g])^c = 2 x (momentum constraint)) [JUDGEMENT, tested by the
comparison: a violation would show as a mismatch in Q1 and Q9].

Continuum limit and the familiar source: with Q13 alone, (3.3) reads
h'' + 3Hh' + k^2 h/a^2 = 16 pi a^-2 Lambda[d f d f], the standard scalar-field stress of
second-order tensor modes (G = 1). The geometric terms Q1-Q12 are what geodesic slicing
adds; in a gauge-independent statement they are the second-order gauge terms plus the
metric part of the source.

## 5. What the comparison with the runs needs

- First-order fields from the odd part of a sign pair: g = odd(gt), a = odd(At),
  u = odd(chi)/chi_b, kap = odd(K), f = odd(phi) (odd = (X+ - X-)/2; it holds the first
  order and the third, ~eps^2 smaller).
- Second-order H, A, u2 from the even part: g2 = even(gt) - delta, a2 = even(At),
  u2 = FFT(even(chi))/chi_b at k != 0.
- chi_b(t), K_b(t): integrated from the box means of a dump with d_t chi = (2/3) chi K,
  d_t K = K^2 - 24 pi V, d_t phi = Pi, d_t Pi = K Pi - V' (homogeneous limit of section 1).
- Between dumps the first-order fields are needed at every sub-step of the integration:
  interpolated in time (section 6 of JOURNAL says how and what error that costs).

## 6. A check of the expansion that needs no run

The quadratic source of section 4 must equal the even part of the code's full
right-hand side (1.2), evaluated on background + eps F and background - eps F with any
first-order fields F, divided by eps^2, minus its linear second-order part. I implement
(1.2) in full (numpy, the code's stencils) as `scripts/rhs_full.py` and compare: that
tests the algebra of this file, not the physics. A wrong sign or factor in any Qi shows
as a residual of order 1.
