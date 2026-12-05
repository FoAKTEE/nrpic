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

## Entry 3 (05:22 PST): the module, the unit tests, and the outcomes on 32 cells

Runs. 32-cell members US32P/M, SR32P/M, US32P2/M2: core-20261202-125400-767e4c2 (six
members, exit 0, 313 to 538 s each on one core; 0.9 GB). 64-cell members:
core-20261202-125351-0e785ce (running). Unit tests: core-20261202-130602-d1524c6 (30
checks, all held; figure looked at). Comparisons: US32 core-20261202-130624-f1744e3
(42 dumps, t = 0.245 to 10.308), SR32 core-20261202-130918-a4d4476 (24 dumps to t =
5.890), amplitude pair core-20261202-131719-eae3436, reference at scale 2 against the
scale-2 pair core-20261202-131919-175d5ea, step control core-20261202-131104-c1295d9.
Figures looked at: fig_tt2_unit.png, fig_tt2_us32_{time,scatter,shells}.png,
fig_tt2_sr32_time.png.

Two defects of my own code found on the way, before any number was recorded: (1) unit
test amplitudes: the first version of U4 compared the port with the formula at field
amplitudes of 0.1, where the fourth-order remainder is 1e-3; the scaling 17 with the
amplitude showed it was the remainder, the test now runs at 1e-5 (1.08e-7, ratio 16.00);
(2) the first trial of the gauge map on a dump gave terms 1e10 times too large: the
first difference of the Nyquist wave is sin(pi) = 1.2e-16 in floating point, not zero,
and 1/q^4 of it amplified the rounding of the dump. `sf_tt2.symbols` and the projector
now take it as exactly zero. The reference's own fields never showed it (they have
nothing at the Nyquist plane).

Outcomes against entry 2 (d = relative difference, rho = correlation):

- T1 held. Largest d over the dumps of 0.2 <= t <= 3, US32: phi 3.3e-7, Pi 1.0e-6, chi
  1.3e-5, K 9.1e-6, gt 8.7e-6, At 3.0e-6; SR32: 3.7e-7, 2.1e-6, 1.0e-5, 9.5e-6, 7.8e-6,
  5.5e-6 (bound 5e-3). Later the odd K and At of the inflection deck fall to rounding
  (d 1.4e-3 and 3e-4 at t > 9, where eps1 = 1e-12).
- T2 held for rho and ratio at 32 cells; the mesh clause waits for the 64-cell members.
  US32, 0.49 <= t <= 2.95: rho 0.9972 (t = 0.49, where the leak is 1.3e-17 rms per mode,
  eight times the rounding estimate) to 1.00000, ratio 0.9986 to 1.0000; from t = 0.98,
  rho >= 0.99991. SR32: rho 0.9960 to 1.00000, ratio 0.9968 to 1.0000. The leak grows to
  8.6e-14 rms per mode at t = 2.9 (US32), twice the even TT field on Q4 (4.0e-14): without
  the pair of signs the TT projection of a run is dominated by the leak.
- T3 held on 32 cells, far inside the brackets. Q4, every dump from t = 0.25: US32 rho >=
  0.9999999, ratio 0.99999 to 1.00004, d 6.4e-5 to 4.7e-4; SR32 rho >= 0.9999998, ratio
  1.00000 to 1.00005, d 9.8e-5 to 6.2e-4. Q8, judged from t = 1.23 (30 times the rounding
  estimate): US32 rho >= 0.99990, ratio 0.9996 to 1.0000, d 8.6e-4 to 1.4e-2; SR32 d
  7.8e-4 to 1.7e-2. Q16 (no agreement was claimed): judged from t = 2.21, US32 rho >=
  0.9978, ratio 1.0003 to 1.0043, d 1.4e-2 to 6.7e-2; SR32 d 5.6e-3 to 1.5e-2. My
  expectation of a failure towards the Nyquist plane was too pessimistic: the products
  beyond the kick set are followed to 1 to 7 per cent.
- T4 held. (i) the even field on Q4 is 1e4 times the rounding estimate from t = 1; (ii)
  matter term dropped: d >= 17.8 (US32), 20.6 (SR32) on Q4; (iii) matter term alone: d =
  2.7e-2 to 5.6e-2 (US32), 2.3e-2 to 4.9e-2 (SR32) on Q4: the geometric terms carry 2 to 6
  per cent of the field and the full reference is 80 to 420 times closer than the
  reference without them. The test sees them.
- T6 held. Even TT part at scale 2 over scale 1 on Q4: 3.999969 to 4.000055 at the eleven
  times read (bound 1e-3 of 4); odd part 2.000000 from t = 1.2. Q8 from t = 1.2: 4.0000 to
  4.0022; Q16 from t = 2.2: 3.9990 to 4.0001.
- What limits d on Q4 is the rounding of the run: the reference at scale 2 against the
  scale-2 pair has d = 1.6e-5 to 3.7e-5 where scale 1 has 6.4e-5 to 1.5e-4 (a factor 4.0
  to 4.2, the signal's factor). On Q8 the late difference does not fall (2.0e-3 against
  2.6e-3): a real remainder of 0.2 per cent, to be read against the mesh.
- Step control (no run read): the reference at the step of the code against half the
  step, inflection deck, 32 cells: d of X on Q4 1.0e-4 at t = 0.25, 8.1e-6 at t = 2.95;
  Q8 5.9e-4 and 6.3e-5; Q16 1.9e-3 and 1.5e-4; first-order phi 3e-5. So the time
  truncation of the run is inside the reference and is not what d measures. The port of
  the code's right-hand side as the source gives the same X within 4e-13 (Q4) to 3e-7.
- T7. The reference follows the run to the end: at t = 10.308 (a = 1.95e4, eps1 =
  1.0e-12) d = 1.6e-4 on Q4, 2.7e-3 on Q8, 6.7e-2 on Q16 (held: bound 0.1 on Q4). The
  even field freezes from t = 3. Power per shell at the end, Delta_tt, shells |n|^2 <=
  16: 1.78e-25 (|n|^2 = 12) to 2.14e-24 (|n|^2 = 2), that is 0.036 to 0.43 of (H*/(2 pi
  Mpl))^4 = 4.93e-24; run over reference per shell 0.9996 to 1.0004. Against my bracket
  (0.1 to 100 times that number): inside on the shells 1, 2, 3, 5 (0.24, 0.43, 0.17,
  0.15), below on the ten others (0.036 to 0.090). FAILED AS WRITTEN on ten of fourteen
  shells: the induced power of this set-up is below Track E's range R10 (one to ten times
  4.9e-24) on every shell, by 2.3 to 28. [JUDGEMENT on why: the kick set ends at |n| = 8,
  so a wave vector q has only the pairs k1 + k2 = q inside a ball of radius 8, and the
  frozen response is 16 pi TT[d f d f]/q^2; R10 is a dimensional estimate without the mode
  count.] Slow-roll deck at t = 5.89: 9.7e-26 to 7.0e-25 on the same shells.
- T8 held on Q4 as written; on Q8 the terms exceed the field while the modes enter. TT
  part of the gauge terms of (1.10) over X, US32: Q4 0.77 (t = 0.25), 0.41 (0.49), 0.088
  (0.98), 0.055 (1.47), 0.034 (1.96), 0.029 from t = 2.9 to the end; Q8 12.6 (0.98), 1.5
  (1.47), 0.32 (1.96), 0.13 from t = 2.9. SR32: Q4 0.75 to 0.026, Q8 6.1 (0.98) to 0.061.
  The Poisson-gauge field predicted by the reference agrees with the one built from the
  dumps as well as the code-gauge one (d <= 3.3e-4 on Q4). The dominant groups: scalar x
  scalar (E' E' and ddE ddE) early, the logarithm term -(1/2) g g late.

## Entry 4 (05:36 PST): a second seed, prediction before the run

One seed is one realisation of 1054 draws. A second one costs five minutes: the pair
SR32 with `job/rng_seed = 20261202` (the deck has 20261115), to t = 6.0, everything else
as entry 2. Prediction: as T3 measured on the first seed, on Q4 at every dump from t =
0.25: rho >= 0.999999, ratio within 1e-4 of one, d <= 1e-3; Q8 from the first dump 30
times above the rounding estimate: d <= 2e-2. Refuted (the agreement of entry 3 was a
property of one draw) if d > 5e-3 on Q4 at any dump.

## Entry 5 (05:51 PST): outcomes on 64 cells, the mesh, the second seed

Runs: 64-cell members core-20261202-125351-0e785ce (four, 2455 s each, 1.7 GB);
comparisons US64 core-20261202-133502-3edf3b6, SR64 core-20261202-133505-8ecb798 (800 s
each, 7 s a reference step); mesh summary core-20261202-134854-35d0a90; second seed, runs
core-20261202-133553-c6c7361 and comparison core-20261202-134116-3677705. Figures looked
at: fig_tt2_mesh.png, fig_tt2_us64_time.png.

- T1 held on 64 cells: largest d from t = 0.49: phi 2.3e-8, Pi 1.2e-7, chi 7.5e-7, K
  4.6e-7, gt 1.5e-7, At 3.2e-7; sixteen times below 32 cells. [JUDGEMENT on what is left:
  the reference takes the lockstep background, the mesh evolves its own with other
  variables, a difference of fourth order in the step; the source comments of
  scalar_field_noise.cpp say so for levels 0 and 1. Not separated by a run.]
- T2, mesh clause held: the leak on 32 cells over the leak on 64 cells is 51 to 59 at the
  nine common times from t = 0.98 (predicted more than 16; 56 at a fixed wave vector by
  U5). T2 on 64 cells FAILED AS WRITTEN before t = 1.47: the leak is then within ten times
  the rounding estimate (6e-18 a mode at t = 1.23, rho 0.983 and 0.989; rho -0.13 to 0.85
  before); from t = 1.47 rho >= 0.9987 and 1.0000 from t = 1.96. My prediction did not
  count that a leak 56 times smaller is below rounding for the first e-fold.
- T3 held on 64 cells: Q4 at every dump of 0.49 <= t <= 2.95 rho 1.0000000, ratio
  1.00000, d 3.3e-5 to 1.4e-4; Q8 from t = 1.23 rho >= 0.99996, d 3.9e-4 to 8.5e-3; Q16
  from t = 1.96 rho >= 0.9996, d 2.7e-3 to 2.8e-2. Controls as on 32 cells (matter term
  dropped d >= 23.5; matter term alone 2.4e-2 to 4.3e-2).
- T5 FAILED AS WRITTEN. d(32)/d(64) is 1.7 to 2.0 on Q4 at all twelve common times and
  1.9 to 2.0 on Q8 and Q16 until t = 2.2, not 4 or more. Reading, consistent with the
  scale-2 test of entry 3: on both meshes d is the rounding of the run (per mode it falls
  as N^(-3/2) = 2.83, the 64-cell run takes twice the steps: 2.0), so there is no
  truncation error of the comparison to converge. Only where the 32-cell remainder is
  above rounding does the ratio grow: Q8 3.1 and Q16 6.2 at t = 2.95 in the inflection
  deck. The even field itself agrees between the meshes: rms ratio 0.9999 to 1.0002 (Q4),
  0.995 to 1.000 (Q8), 0.986 to 0.996 (Q16), each predicted by the reference with that
  mesh's symbols.
- The late remainder on 32 cells (Q8 0.2 to 0.3 per cent, Q16 4 to 7 per cent of the
  inflection deck from t = 3) is not rounding (it does not fall at scale 2) and is smaller
  on 64 cells at t = 2.95 (Q16 4.5e-3 against 2.8e-2). The candidate named in entry 1, the
  second-order scalar sector entering through the Hessian's diagonal, fits its place (large
  q h) and its sign of mesh dependence; no run here could have refuted it against another
  truncation effect at the same wave vectors, so it stays a candidate [JUDGEMENT].
- Second seed (entry 4): failed as written at the first dump, held from the second. Q4 d
  2.6e-3 at t = 0.25 (rho 0.9999966), 8.7e-4 at 0.49, 1.7e-4 to 4.3e-4 after, ratio
  0.99996 to 1.00001; Q8 from t = 1.23 d 8.2e-4 to 1.8e-2; Q16 5.6e-3 to 1.5e-2. The even
  field of this draw is 3.7e-16 a mode at t = 0.25 against 1.4e-15 for the first seed, and
  d times the field is 9.7e-19 against 8.7e-19: the same absolute difference, half the
  rounding estimate. Not refuted (bound 5e-3). I had set the bound by the first seed's
  relative numbers, which was the wrong scale: the rounding is absolute.

What was not done is listed in the interface text, section 10. Disk written by this
item: 2.8 GB under scratch/core/ (three run groups) and under 10 MB of analysis outputs;
nothing deleted.

## Entry 6 (05:52 PST): both sectors, prediction before the code and the run

Decision 0065 item 3 asks for the non-linear tensor result of runs WITH the tensor
sources; entries 2 to 5 cover the scalar sector alone. The derivation of entry 1 does not
care: (1.8) holds for any first-order fields with tr g = tr a = 0, a first-order tensor h
included (then the "ricci" and "extrinsic" terms are not small), and the tensor kick,
transverse and trace-free with delta_ij, has no second-order TT part either. What the
reference lacks is the first-order tensor sector: per shell h'' + 3 H h' + (k/a)^2 h = 0
from the tensor mode file (`NoiseTensorModeRHS`), the draws beta^+, beta^x (degrees of
freedom 1 and 2), the slice g_ij = L^(-3/2) W h (eps^+ beta^+ + eps^x beta^x), a_ij =
-(1/2) L^(-3/2) (W' h + W h') (...), and the kick a_ij' += -(1/2) L^(-3/2) S_h (...), S_h =
h W'' + (2 h' + 3 H h) W'. The slice's det^(-1/3) and trace removal and its Gam^i are of
second order and multiples of delta_ij or longitudinal: X(0) = Y(0) = 0 stays.

Run: the pair of `problems/scalar/usr_stochastic_tensor.athinput` (32 cells) with
`noise_mode_scale` AND `noise_tensor_scale` both +1 and both -1, to t = 6.0, dumps as
before. With both flipped every first-order field changes sign, so the even part holds
scalar x scalar, scalar x tensor and tensor x tensor.

Predictions (T9):
- first order: the odd TT part of gt over the kick set is now the tensor field itself:
  against the reference rho >= 0.99999, ratio within 1e-4 of one, d <= 1e-3 at every dump
  from t = 0.25; odd phi, chi, K as in T1 (d <= 5e-3).
- second order: even TT part on Q4 at every dump from t = 0.49: rho >= 0.9999, ratio
  within 1e-3 of one, d <= 1e-2; Q8 from the first dump 30 times above the rounding
  estimate: d <= 5e-2.
- the terms: the response to the matter term alone is no longer close (d of "matter
  only" above 0.1 on Q4 at t >= 1) [JUDGEMENT: h ~ sqrt(eps1) R-size metric perturbation
  against a matter source of O(eps1 R^2) gives tensor x tensor of the same order].
Refuted (the tensor extension, or the terms of (1.8) that the scalar runs could not
weigh) if d > 0.1 on Q4 at any dump with t >= 1.

## Entry 7 (06:01 PST): both sectors, outcome; close

Runs: pair UT32 core-20261202-135213-51a76ea (two members, 300 s each, 0.2 GB);
comparison core-20261202-135726-db2e562 (24 dumps, 0.245 <= t <= 5.890); unit tests on the
final module core-20261202-135358-fdb514b and, after the reference was made to refuse
every deck setting it does not model, core-20261202-140303-e8dfda1 (30 checks held each). The scalar-only comparison is
unchanged by the extension (the first four dumps of US32 recomputed: every number of the
JSON equal). Figure looked at: fig_tt2_ut32_time.png. The reference worked at the first
try against the dumps; the one defect was in the script (the tensor deck's comment has no
H*/Mpl, now read from the mode file's header).

T9 held in every clause:
- first order: odd TT part of gt (the tensor field, 4.5e-8 to 7.2e-8 a mode) against the
  reference: rho 1.00000000, ratio 0.9999997 to 1.0000000, d 1.6e-7 to 3.5e-7 at all 24
  dumps (bounds 0.99999, 1e-4, 1e-3); odd phi 8.0e-7, Pi 2.9e-6, chi 1.3e-5, K 2.3e-5, At
  2.0e-6.
- second order: Q4 at every dump from t = 0.25: rho 1.0000000, ratio 1.00000 to 1.00001,
  d 1.8e-5 to 8.4e-5 (bounds 0.9999, 1e-3, 1e-2); Q8 from t = 0.74: rho >= 0.99997, d
  9.1e-5 to 7.3e-3 (bound 5e-2); Q16 from t = 1.47: d 6.7e-4 to 1.7e-2.
- the terms: matter term alone d = 2.7 to 5.7 on Q4 (predicted above 0.1), 8.9 to 94 on
  Q8; matter term dropped d = 0.18 to 0.37 on Q4, 0.013 to 0.11 on Q8. So this run weighs
  the "ricci", "chi" and "extrinsic" terms of (1.8), which the scalar runs held at 2 to 6
  per cent of the field: with a first-order tensor they are most of it, and the reference
  with them holds to 1.8e-5.
- not predicted, measured: power at t = 5.89 on the shells |n|^2 <= 16: 2.4e-24 to
  1.27e-23 (0.49 to 2.6 of 4.93e-24), 2.1 and 4.8 times the scalar-only run on the shells
  1 and 2; gauge terms over X on Q4 6.4 at the first dump, 0.31 at the end, the groups
  "log" (-(1/2) g g, 1.42e-13 a mode) and "tt" (+(1/2) h h, 1.41e-13) cancelling to the
  scalar x tensor part 3.7e-14; X(Poisson) of the reference against the dumps d <= 3.7e-5.

Close. Delivered: `python/nrpic/sf_tt2.py`, `tracks/core/analysis/tt_second_order/`
(t_unit.py, tt2_runs.py, tt2_compare.py, tt2_mesh.py, tt2_step.py, fig/), the interface
text `tracks/core/interfaces/tt_second_order.md`, this journal, READY in
`scratch/core/exe/core_tt-second-order/` (links to the release executables: no source of
athenak/ changed), posts to E-stoch-inf and orch. Predictions that failed as written and
stay on record: T5 (the difference falls by 2 with the mesh, not 4: it is rounding), T2 on
64 cells before t = 1.47 (the leak is under rounding), T7's bracket on ten of fourteen
shells (the induced power is below R10), the second seed's first dump (bound set in
relative terms). Not done: interface text section 10. Disk written: 3.0 GB under
scratch/core/ (four run groups of dumps) and 15 MB of analysis outputs; nothing deleted.
Cores: at most six at a time (four 64-cell members with two 32-cell members).
