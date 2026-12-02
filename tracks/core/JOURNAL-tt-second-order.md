# Journal of the source item "the second-order transverse-traceless field of a stochastic-inflation run"

Branch `core/tt-second-order` (worktree `wt/core-s8`, created from `core/multi-field` after
the merge of main at 356f8a1dd). Batch 59, 2026-12-02. Decisions 0058 (F1, F6), 0065 item 3
(b), (c), (d), 0069 item 2(e), 0071 item 3. No change of `athenak/`: the executable is the
release `core-v0.12`, `/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`. Labels:
[VERIFIED] read at the locator or measured in the run named; [BACKGROUND]; [JUDGEMENT];
[TO VERIFY].

## Entry 0 (04:50 PST): what was read, and where the gauge formula stands

- `git show origin/core/kick-order2:tracks/core/interfaces/kick_second_order.md` (sections
  1 to 11): the linearised system of this Z4c (its section 4, checked symbolically there),
  the statement that the consistent kick changes nothing in the transverse-traceless (TT)
  field within rounding (Q3), section 9 with equation (9.1).
- `git show origin/kb/main:tracks/kb/gauge_tt2/GAUGE.md`: **(9.1) is right** term by term
  (three ways: an exact coordinate change, kb run kb-20261202-092018-22535c4; the general
  rule of arXiv:1911.09689; the exponential form of arXiv:2012.14016 and 2512.15704). kb
  recommends its form (G.1) on the matrix logarithm of gt for the tool. So I start from
  (9.1) as written, in the form (G.1). The kernel of arXiv:1804.08577 is in the Poisson
  gauge and its h_ij is twice X [VERIFIED by kb at 1804.08577:L126-128].
- `origin/track/E-stoch-inf:tracks/E-stoch-inf/kick2/check/CHECK.md`: the derivation of
  the residual and the option are reproduced (22 rows); row 14: the even TT part moves by
  2.6e-4 to 7.8e-4 with the option, the rounding level.
- Track E's order of magnitude for the induced power: `tensor/spec/JOURNAL.md` R10, "of
  order (H^2/(4 pi^2 Mpl^2))^2 ~ 1e-23", range (H/(2 pi Mpl))^4 to ten times that
  (`tensor/spec/ref/predictions.py:174-178`); plan amendment A-B1 (F1-a1 to a4).
- Code read for the derivation: `z4c_calcrhs.cpp:306-689` (derivatives, Ricci tensor,
  right-hand sides), `scalar_field_rhs.cpp:60-256`, `scalar_field_noise.cpp` (lockstep,
  kicks), `scalar_field_slice.cpp`, `driver.cpp:148-179` (the `rk4` scheme),
  `python/nrpic/{sf_tensor,scalar_field}.py`.

## Entry 1 (05:00 PST): derivation, before any code or run

Setting: alpha = 1, beta^i = 0, damp_kappa1 = damp_kappa2 = 0, no dissipation,
chi_psi_power = -4 (chi = psi^-4, `oopsi4` = chi), nghost = 4. D_a: centred first
difference (symbol i q_a, q_a h = 1.5 sin th - 0.3 sin 2th + sin 3th/30, th = 2 pi n_a/N);
Dxx: centred second difference (symbol -q2_a, q2_a h^2 = 49/18 - 3 cos th + 0.3 cos 2th -
cos 3th/45); a mixed second derivative is D_a D_b (`z4c_calcrhs.cpp:336-361`). So the
Hessian of the code has the symbol -M_ab, M_ab = q_a q_b (a != b), q2_a (a = b), and its
Laplacian is lap_s = -sum_a q2_a =: -q2s. Background: chi_b = a^-2, K_b = -3H. Orders:

    gt_ij = delta_ij + g_ij + g2_ij,  At_ij = a_ij + a2_ij,  chi = chi_b (1 + u + u2),
    K = Khat + 2 Theta = K_b + kap + kap2,  Gam^i = G_i + G2_i,  phi = phi_b + f + f2

(g, a, u, kap, G, f first order; tr g = tr a = 0 at first order).

### (a) The equation of the second-order TT part

The code's equations (`z4c_calcrhs.cpp:674-688`, `scalar_field_rhs.cpp:226-238`):

    d_t gt_ij = -2 At_ij                                                        (1.1)
    d_t At_ij = chi (R_ij + Rphi_ij) - (1/3) gt_ij R + K At_ij - 2 At_ik gt^kl At_lj
                - 8 pi (chi S_ij - (1/3) S gt_ij)                               (1.2)
    R = chi gt^ab (R_ab + Rphi_ab),  S = chi gt^ab S_ab,
    S_ij = D_i phi D_j phi + (pres/chi) gt_ij

The term with pres drops out of (1.2) identically (gt^ab gt_ab = 3). With M_ij = R_ij +
Rphi_ij - 8 pi D_i phi D_j phi, (1.2) is

    d_t At_ij = chi (M_ij - (1/3) gt_ij gt^ab M_ab) + K At_ij - 2 At_ik gt^kl At_lj.   (1.3)

M vanishes on the background; M1_ij = R1_ij + Rphi1_ij is first order. Second order of
(1.3):

    (d_t At_ij)_2 = chi_b [M2_ij - (1/3) g_ij M1_aa + u M1_ij] + K_b a2_ij + kap a_ij
                    - 2 a_ik a_kj + delta_ij (...)                              (1.4)

M2 = L_ij[g2, G2, u2] + Q_ij[first order]: L is the linear operator of the first order,

    L_ij[g, G, u] = -(1/2) lap_s g_ij + (1/2)(D_i G_j + D_j G_i) + (1/2) Hess_ij u
                    + (1/2) delta_ij lap_s u                                    (1.5)

(R_dd: `g_dd(c,a) dGam_du(b,c)` and `-0.5 g_uu(c,d) ddg_dddd`; Rphi = -2 Ddphi - 2 g
gt^cd Ddphi_cd with Ddphi = ddchi/(chi p) at first order, p = -4). Q is the quadratic
part. From `z4c_calcrhs.cpp:435-453` with gt^cd = delta - g, Gamma_abc := Gamma_ddd(a,b,c)
= (1/2)(D_b g_ac + D_c g_ab - D_a g_bc), the derived Gamma_u(c) = D_a g_ac at first order,
and Gamma_ddd(a,b,c) + Gamma_ddd(b,a,c) = D_c g_ab:

    R2_ij = (1/2) g_cd DD_cd g_ij + (1/2)(g_ci D_j G_c + g_cj D_i G_c)
            + (1/2)(D_a g_ad) D_d g_ij
            + Gamma_eci Gamma_jec + Gamma_ecj Gamma_iec + Gamma_eic Gamma_ecj    (1.6)

(DD_cd the code's Hessian). From `z4c_calcrhs.cpp:459-485` with dphi_a = D_a chi/(chi p)
= -(1/4) D_a u + (1/4) u D_a u, Ddphi_ab = DD_ab chi/(chi p) - p dphi_a dphi_b -
Gamma^c_ab dphi_c, whose second-order part is (1/4) u DD_ab u + (1/4) D_a u D_b u + (1/4)
Gamma_cab D_c u:

    Rphi2_ij = -(1/4) D_i u D_j u - (1/2) u DD_ij u - (1/2) Gamma_cij D_c u
               + (1/2) g_ij lap_s u + delta_ij (...)                            (1.7)

M1_aa = D_a G_a + 2 lap_s u (tr g = 0). In (1.4) the terms u DD_ij u cancel between
Rphi2 and u M1, and (1/2) g lap u - (1/3) g (2 lap u) = -(1/6) g lap u. Result:

    S2_ij := the quadratic part of (1.4), modulo delta_ij
           = chi_b { (1/2) g_cd DD_cd g_ij + g_c(i D_j) G_c + (1/2)(D_a g_ad) D_d g_ij
                     + GammaGamma_ij                                   [conformal Ricci]
                     - (1/4) D_i u D_j u - (1/2) Gamma_cij D_c u - (1/6) g_ij lap_s u
                     - (1/3) g_ij D_a G_a                              [chi, trace removal]
                     + u (-(1/2) lap_s g_ij + D_(i G_j))               [chi times M1]
                     - 8 pi D_i f D_j f }                              [matter]
             + kap a_ij - 2 a_ik a_kj                                  [extrinsic]   (1.8)

The kicks: `d_t At_ij += fa (delta_ij I_R/3 - T_ij)` with fa of the lockstep background;
that is first order and has no second-order part at noise levels 0 and 1 (the box means
of level 1 change at second order, times a first-order field: third order). What Z4c
does afterwards (removal of the gt-trace of At, det gt = 1) changes At and gt at second
order by multiples of delta_ij only. So the kicks' own second-order part, the J_a and J_H
of kick_second_order.md section 3, feeds scalar and vector constraints and no TT source:
the reason why the consistent kick left the TT field alone (its Q3).

Project with the flat TT projector P of the first-difference vector q (the projector of
`sf_tensor.tt_modes`): P kills delta_ij f and q_i V_j + q_j V_i, and commutes with lap_s.
With X = P[g2], Y = P[a2]:

    d_t X = -2 Y
    d_t Y = K_b Y + (chi_b/2) q2s X + P[S2] + (chi_b/2) P[Hess u2]              (1.9)
    <=>  X'' + 3 H X' + (q2s/a^2) X = -2 P[S2] - chi_b P[Hess u2].

The last term is the one place where the second-order scalar sector reaches the TT
field: P[Hess_ij] has the symbol -sum_a e^s_aa (q2_a - q_a^2), zero in the continuum and
for wave vectors along an axis or a body diagonal, of relative size (q2_a - q_a^2)/q^2:
0.25 per cent at q h = pi/4, 11 per cent at pi/2, order one at the Nyquist plane. The
reference leaves it out (u2 depends on the second-order completion of the kicks, decision
0069). Expected consequence: the reference holds where the second-order wave vector has
eight or more cells per wavelength and fails towards the Nyquist plane; on 32 cells the
products of the modes |n| <= 8 reach |n| = 16, the Nyquist plane itself.

Sizes [JUDGEMENT, to be measured]: in geodesic slicing every first-order metric quantity
carries eps1 (u, kap, g, a are O(eps1 R), f = (Pi_b/H) R = O(sqrt(eps1) R)), so the
matter term of (1.8) is O(eps1 R^2) and every other term O(eps1^2 R^2): (1.9) is, to
O(eps1), the textbook equation h'' + 3 H h' - lap h/a^2 = 16 pi a^-2 TT[d_i f d_j f].

### (b) The first-order fields of one realisation without the run

Everything the run does at first order is a linear system per wave vector n of the kick
set (hemisphere, |n|^2 <= noise_nmax2), driven by known functions of time:
1. Lockstep (`NoiseModeRHS`): phi_b' = Pi_b, Pi_b' = -3 H Pi_b - V', (ln a)' = H,
   H^2 = (8 pi/3)(Pi_b^2/2 + V); R_s'' + (3 - eps2) H R_s' + (k_s/a)^2 R_s = 0 per shell,
   from the mode file times noise_mode_scale; eps1 = 4 pi Pi_b^2/H^2, eps2 = 6 + 2 V'/(H
   Pi_b) - 2 eps1; W = (1 + tanh x)/2, x = s ln(sigma a H/k_s); S_R = R W'' + (2 R' + (3 -
   eps2) H R) W'.
2. Draws: alpha_n of `nrpic.scalar_field.mode_alpha(seed, 0, 0, n)`; I_n = L^(-3/2) S_R
   alpha_n.
3. Slice (`scalar_field_slice.cpp`): A = L^(-3/2) W R alpha, B = L^(-3/2)(W' R + W R')
   alpha, Psi = -eps1 H a^2 B/q2s, f = (Pi_b/H)(A - Psi), Khat1 = 3 eps1 H (A - Psi),
   Pi1 = (Pi_b/H) B - Pi_b (eps1 + eps2/2)(A - Psi), u = 2 Psi, g = a = G = Theta = 0.
4. Linear system (kick_second_order.md section 4 with the fields of this journal; P1 the
   first-order momentum; kicks on the right):

       f'    = P1
       P1'   = -chi_b q2s f + K_b P1 + kap Pi_b - V'' f      + (Pi_b/H) I_n
       u'    = (2/3) kap,     kap = Khat1 + 2 Theta1
       Khat1'= (2/3) K_b kap + 16 pi Pi_b P1 - 8 pi V' f     - eps1 I_n
       Th1'  = (1/2)(dR + (4/3) K_b kap - 16 pi (Pi_b P1 + V' f)),
               dR = chi_b (i q.G - 2 q2s u)
       g_ij' = -2 a_ij
       a_ij' = chi_b TF[(1/2) q2s g_ij + (i/2)(q_i G_j + q_j G_i) - (1/2) M_ij u] + K_b a_ij
                                                             + eps1 I_n (delta_ij/3 - q_i q_j/q^2)
       G_i'  = -(4/3) i q_i Khat1 - (2/3) i q_i Th1 + 16 pi Pi_b i q_i f

   integrated with the scheme of the code (RK4()4[2S], `driver.cpp:160-179`, the update
   of `NoiseCopy`/`NoiseUpdate`) at the step of the code, dt = cfl h, so that the
   reference carries the time truncation of the run; a finer step measures it.
Then the fields of (1.8) on the mesh are sums over the modes (FFT), every derivative
with its symbol, the products are taken cell by cell, (1.9) is advanced in the same
stages for every wave vector of the mesh. Inputs: deck, mode file, seed. Nothing of a run.

### (c) What the first order leaks into the TT projection, and why the even part is clean

Continuum: g_ij = -2 (q_i q_j - delta q^2/3) E has no TT part. Mesh: the system of (b)
keeps g_ij of that form except for the term -(1/2) M_ij u, whose diagonal carries q2_a in
place of q_a^2: P[g] obeys h'' + 3 H h' + (q2s/a^2) h = chi_b e^s_aa (q2_a - q_a^2) u, a
first-order TT field proportional to alpha_n (the "leak"; zero on axes and body
diagonals; falling as h^6 at a fixed wave vector). It is contained in the solution of
(b): the reference predicts it, mode by mode.
Separation: a run is a map F(alpha) of the amplitudes; the run with noise_mode_scale = -1
is F(-alpha). Every term of odd order in alpha (the first-order fields, the leak, third
order) changes sign, every even term (background, second order, fourth) does not. So
even = (F(alpha) + F(-alpha))/2 holds the background (no TT part at q != 0), the
second-order field and fourth order (relative size R^2 ~ 1e-10); the leak is in the odd
part entirely, whatever the mesh. What the even part does not remove: rounding (gt ~ 1
against X ~ 1e-12), and the second-order leak of (1.9).

### (d) The map to the Poisson gauge and what the published kernel takes

Synchronous form of the run: dgamma_ij = a^2 (-2 psi delta_ij + 2 d_i d_j E + h_ij). In
the code's variables (kick_second_order.md section 9, checked by kb): E = (3/4) lap^-2
d_i d_j g_ij, E' = -(3/2) lap^-2 d_i d_j a_ij, psi = u/2 + lap E/3, h = P[g]. With
X = TT of the second-order part of gamma_ij/a^2, kb's form (G.1) of (9.1):

    X(Poisson) = P[(ln gt)_2] + P[a^2 d_i E' d_j E' + d_i d_k E d_j d_k E]
                 + P[-2 psi h_ij - E' (a^2 h_ij)' - d_k E d_k h_ij] + P[h_ik h_kj]/2    (1.10)

(ln gt)_2 = g2 - (1/2) g g. For a scalar-only run in the continuum (h = 0), with g = 2
(d_i d_j - delta lap/3) E: X(Poisson) = P[g2] + P[a^2 d_i E' d_j E' - d_i d_k E d_j d_k E
+ (4/3) lap E d_i d_j E]. Own check of the two forms against each other: (9.1) has
X(syn) = P[g2] - P[u g] and -4 P[d_(i psi d_j) E] = +4 P[psi d_i d_j E] (an integration
by parts under P), which gives the same three terms. The kernel of arXiv:1804.08577
takes the Poisson-gauge potential of a radiation era with Gaussian P_zeta; its tensor is
2 X(Poisson) after re-entry. A run that ends during inflation supplies P_zeta(k), not X.
What (1.10) gives is the tensor of the Poisson gauge DURING inflation, for which the
corpus has no published spectrum (GAUGE.md item 4).

## Entry 2 (05:20 PST): predictions, before the runs and before the module exists

Runs (processors, release executable): sign pairs noise_mode_scale = +1, -1 with the
scalar sector alone, decks `problems/scalar/sr_stochastic.athinput` (SR) and
`usr_stochastic.athinput` (USR, the inflection deck), noise_nmax2 = 64, same box:
SR32 to t = 6.0, US32 to t = 10.4, SR64 and US64 to t = 2.96 (a 64-cell run to 10.4 costs
three hours a member); a pair US32 at scale +2, -2 (amplitude control). Lean dumps
(`dump_vars`: phi Pi chi K, gt_ij, At_ij) every five steps of the 32-cell mesh, dump_dt =
0.2454, so that both meshes dump at the same times t_k = 0.245437 k. Disk: 16 variables,
4.2 MB a dump on 32 cells and 34 MB on 64: about 0.9 GB for the 32-cell members and 1.6
GB for the four 64-cell members.

Measures, per dump and per set Q of wave vectors q of the mesh (hemisphere), with c the
TT coefficients (two polarisations) of the even part of gt and p the reference's:
rho = Re sum conj(p) c / sqrt(sum |p|^2 sum |c|^2), ratio r = sqrt(sum |c|^2/sum |p|^2),
d = sqrt(sum |c - p|^2/sum |p|^2). Sets: Q4 (|q|^2 <= 16), Q8 (16 < |q|^2 <= 64), Q16
(64 < |q|^2 <= 256).

- T1 (first order, (b)): odd parts of phi, chi, K and of gt (all six components), per
  mode of the kick set, against the linear system: d <= 5e-3 at every dump with 0.2 <= t
  <= 3 on both meshes, both decks. Refuted (the system of (b) is wrong) above 5e-2.
- T2 (the leak, (c)): the odd TT part of gt over the kick set against the reference:
  rho >= 0.99 and r in [0.9, 1.1] for 0.5 <= t <= 3; its rms falls by more than 16 from
  32 to 64 cells at the same time (h^6 at fixed wave vector would give 64; the modes
  enter at different q h). Refuted if rho < 0.9 or the fall is below 4.
- T3 (main, (a)): even TT part of gt. 64 cells, 0.5 <= t <= 2.95: Q4 rho >= 0.99, r in
  [0.97, 1.03]; Q8 rho >= 0.98, r in [0.95, 1.05]; Q16 rho >= 0.9. 32 cells, 0.5 <= t <=
  3: Q4 rho >= 0.98, r in [0.95, 1.05]; Q8 rho >= 0.9, r in [0.8, 1.25]; Q16: no
  agreement claimed (the second-order leak of (1.9) at q h up to pi). Refuted (derivation
  or implementation wrong) if Q4 on 64 cells has rho < 0.9 or r outside [0.8, 1.25] at
  any dump in the range. Where the even field is within a factor 30 of the rounding
  level (the even part of a pair whose step differs by 1e-12 is not run; estimate 3e-16
  per component) the dump is reported and not judged.
- T4 (controls that must fail): (i) source off: the reference is zero, so the measured
  even TT rms must exceed 100 times the rounding estimate at t >= 1; (ii) the matter term
  -8 pi D f D f dropped: d >= 0.8 on Q4 at every dump (I expect it to carry all but
  O(eps1) of the source); (iii) every term but the matter term dropped: d changes by
  between 1e-3 and 1e-1; the test sees the geometric terms only if d of the full
  reference is below that change, which I do not know beforehand.
- T5 (mesh): d on Q4 and Q8 falls by at least 4 from 32 to 64 cells at the same time
  where it is not at the rounding floor.
- T6 (amplitude): the even TT part of the pair at scale 2 over that at scale 1, on Q4:
  4.00 within 1e-3 while the fourth order is negligible; a first-order remnant would
  give 2, fourth order 16.
- T7 (inflection deck, the end, 32 cells, t = 10.3): the even TT power per logarithmic
  wave-number interval, Delta_tt = k^3/(2 pi^2) L^3 <sum_ij |X_ij|^2>, on the shells
  |n|^2 <= 16: between 0.1 and 100 times (H*/(2 pi Mpl))^4 = 4.9e-24 (Track E's R10:
  one to ten times that number). The reference follows the run to the end with d <= 0.1
  on Q4. Refuted: outside the bracket; or d > 0.3 (perturbation theory or rounding ends
  earlier: then the time to which it holds is the result).
- T8 (gauge terms, (d)): the TT part of the E terms of (1.10) over X(synchronous), rms
  on Q4, both decks: between 1e-3 and 1e-1 for 1 <= t <= 3 [JUDGEMENT: O(eps1)].
  Refuted above 1 (then the synchronous TT field is not even roughly the Poisson one
  during inflation).
