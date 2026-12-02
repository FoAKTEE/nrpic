# The second-order transverse-traceless field of a stochastic-inflation run

Source item tt-second-order of core (batch 59, 2026-12-02; decisions 0058 items F1 and F6,
0065 item 3 (b), (c), (d), 0069 item 2(e), 0071 item 3). Branch `core/tt-second-order`.
Module: `python/nrpic/sf_tt2.py`; scripts: `tracks/core/analysis/tt_second_order/`;
predictions and outcomes, the failed ones included: `tracks/core/JOURNAL-tt-second-order.md`.
No source of `athenak/` was changed: every run is the release `core-v0.12`
(`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`, processors). Every number below
carries the id of a registered run; the figures are in `analysis/tt_second_order/fig/` and
were looked at. Labels: [VERIFIED] measured in the run named or read at the locator;
[BACKGROUND]; [JUDGEMENT]; [TO VERIFY]. TT = transverse-traceless.

Read first by this session: `kick_second_order.md` of `origin/core/kick-order2` (its
linearised system and its section 9) and the knowledge base's check of that section,
`origin/kb/main:tracks/kb/gauge_tt2/GAUGE.md`: **equation (9.1) is right**, so the gauge
map below starts from it as written, in kb's form (G.1).

## 0. Answers in one screen

(a) The second-order TT part X of the conformal metric obeys, per wave vector of the mesh,
X'' + 3 H X' + (q2s/a^2) X = -2 TT[S2] (section 2), S2 the part of d_t At_ij quadratic in
the first-order fields, written out term by term (2.8). The kicks have no second-order TT
part. The formula equals the even part of a port of the code's right-hand side to 1.1e-7
with a remainder of fourth order (unit test U4, run core-20261202-130602-d1524c6).

(b) The first-order fields of a realisation follow from the deck, the mode file and the
seed alone (section 3). Against the odd parts of the runs they hold to 3e-7 (field) and
1e-5 (chi, K, metric) per mode of the kick set.

(c) The first order leaks into the TT projection through the Hessian of the conformal
factor, whose diagonal uses second differences; the leak is odd in the amplitudes, is
predicted mode by mode (correlation 0.997 to 1.000000 once it is above rounding) and is
absent from the even part of a sign pair (section 4).

(d) The reference of the even TT field, which owes nothing to the run, agrees with the
measured one per wave vector: on 32 cells, wave vectors |n|^2 <= 16, correlation above
0.9999998 and amplitude ratio 1.00000 to 1.00005 at every dump from t = 0.25 to the end
of both decks (t = 5.9 slow roll, t = 10.3 inflection), relative difference 6e-5 to 6e-4,
which is the rounding of gt ~ 1 against a field of 1e-14; for 16 < |n|^2 <= 64, 8e-4 to
1.7e-2; for the products beyond the kick set, 64 < |n|^2 <= 256, 0.6 to 7 per cent
(section 7). Dropping the matter term fails by a factor 18 or more; dropping the 3 to 6
per cent that the geometric terms carry is resolved 100 to 400 times over.

(e) The map to the Poisson gauge is implemented and tested on closed forms (section 5).
In these runs its terms are 0.75 of the code-gauge field when the modes enter, fall to
2.6 to 2.9 per cent for |n|^2 <= 16 and stay there; the Poisson-gauge field is predicted
as well as the code-gauge one. The published radiation-era kernel takes the curvature
spectrum of the run, not either field.

(f) What follows: section 8.

## 1. Setting

alpha = 1, beta^i = 0, damp_kappa1 = damp_kappa2 = 0, no dissipation, chi_psi_power = -4
(chi = psi^-4, `oopsi4` = chi), nghost = 4, uniform periodic cubic mesh, `<scalar_field>
noise = mukhanov_sasaki` at `noise_level = 0`, scalar sector alone, decks
`problems/scalar/{sr,usr}_stochastic.athinput`. D_a: centred first difference, symbol
i q_a, q_a h = 1.5 sin th - 0.3 sin 2th + sin 3th/30, th = 2 pi n_a/N. Dxx: centred second
difference, symbol -q2_a, q2_a h^2 = 49/18 - 3 cos th + 0.3 cos 2th - cos 3th/45. A mixed
second derivative is D_a D_b (`z4c_calcrhs.cpp:336-361`). So the code's Hessian DD_ab has
the symbol -M_ab, M_ab = q_a q_b (a != b), q2_a (a = b), and lap_s = sum_a Dxx_a has
-q2s, q2s = sum_a q2_a. Background chi_b = a^-2, K_b = -3H. Orders:

    gt_ij = delta_ij + g_ij + g2_ij,  At_ij = a_ij + a2_ij,  chi = chi_b (1 + u + u2),
    K = Khat + 2 Theta = K_b + kap + kap2,  Gam^i = G_i + G2_i,  phi = phi_b + f + f2

(g, a, u, kap, G, f first order; tr g = tr a = 0 at first order). P is the flat TT
projector built from the first-difference vector q, with the polarisation tensors of
`nrpic.sf_tensor.polarisation`: the projector of `sf_tensor.tt_modes`, except that the
first difference of the Nyquist wave is taken as exactly zero.

## 2. (a) The equation of the second-order TT part

The code's equations (`z4c_calcrhs.cpp:674-688`, `scalar_field_rhs.cpp:226-238`):

    d_t gt_ij = -2 At_ij                                                        (2.1)
    d_t At_ij = chi (R_ij + Rphi_ij) - (1/3) gt_ij R + K At_ij - 2 At_ik gt^kl At_lj
                - 8 pi (chi S_ij - (1/3) S gt_ij)                               (2.2)
    R = chi gt^ab (R_ab + Rphi_ab),  S = chi gt^ab S_ab,
    S_ij = D_i phi D_j phi + (pres/chi) gt_ij

Step 1. The term with pres drops out of (2.2) identically (gt^ab gt_ab = 3). With M_ij =
R_ij + Rphi_ij - 8 pi D_i phi D_j phi:

    d_t At_ij = chi (M_ij - (1/3) gt_ij gt^ab M_ab) + K At_ij - 2 At_ik gt^kl At_lj.   (2.3)

Step 2. M vanishes on the background and M1_ij = R1_ij + Rphi1_ij is first order, so the
second order of (2.3) is

    (d_t At_ij)_2 = chi_b [M2_ij - (1/3) g_ij M1_aa + u M1_ij] + K_b a2_ij + kap a_ij
                    - 2 a_ik a_kj + delta_ij (...)                              (2.4)

and M2 = L_ij[g2, G2, u2] + Q_ij[first order] with the linear operator of the first order

    L_ij[g, G, u] = -(1/2) lap_s g_ij + (1/2)(D_i G_j + D_j G_i) + (1/2) DD_ij u
                    + (1/2) delta_ij lap_s u                                    (2.5)

(`R_dd`: `g_dd(c,a) dGam_du(b,c)` with the evolved Gam, and `-0.5 g_uu(c,d) ddg_dddd`;
`Rphi_dd = -2 Ddphi - 2 g gt^cd Ddphi_cd` with `Ddphi = ddchi/(chi p)` at first order,
p = -4).

Step 3, the quadratic part of the conformal Ricci tensor (`z4c_calcrhs.cpp:435-453`).
With gt^cd = delta - g, Gamma_abc := `Gamma_ddd(a,b,c)` = (1/2)(D_b g_ac + D_c g_ab - D_a
g_bc), the derived `Gamma_u(c)` = D_a g_ac at first order, and Gamma_ddd(a,b,c) +
Gamma_ddd(b,a,c) = D_c g_ab:

    R2_ij = (1/2) g_cd DD_cd g_ij + (1/2)(g_ci D_j G_c + g_cj D_i G_c)
            + (1/2)(D_a g_ad) D_d g_ij
            + Gamma_eci Gamma_jec + Gamma_ecj Gamma_iec + Gamma_eic Gamma_ecj    (2.6)

Step 4, the conformal factor (`z4c_calcrhs.cpp:459-485`). dphi_a = D_a chi/(chi p) =
-(1/4) D_a u + (1/4) u D_a u; Ddphi_ab = DD_ab chi/(chi p) - p dphi_a dphi_b - Gamma^c_ab
dphi_c has the second-order part (1/4) u DD_ab u + (1/4) D_a u D_b u + (1/4) Gamma_cab D_c
u; Rphi_ab = 4 dphi_a dphi_b - 2 Ddphi_ab - 2 gt_ab gt^cd (Ddphi_cd + 2 dphi_c dphi_d):

    Rphi2_ij = -(1/4) D_i u D_j u - (1/2) u DD_ij u - (1/2) Gamma_cij D_c u
               + (1/2) g_ij lap_s u + delta_ij (...)                            (2.7)

Step 5. M1_aa = D_a G_a + 2 lap_s u (tr g = 0). In (2.4) the terms u DD_ij u cancel
between Rphi2 and u M1, and (1/2) g lap u - (1/3) g (2 lap u) = -(1/6) g lap u:

    S2_ij := the quadratic part of (2.4), modulo delta_ij
           = chi_b { (1/2) g_cd DD_cd g_ij + g_c(i D_j) G_c + (1/2)(D_a g_ad) D_d g_ij
                     + GammaGamma_ij                                   ["ricci"]
                     - (1/4) D_i u D_j u - (1/2) Gamma_cij D_c u - (1/6) g_ij lap_s u
                     - (1/3) g_ij D_a G_a + u (-(1/2) lap_s g_ij + D_(i G_j))   ["chi"]
                     - 8 pi D_i f D_j f }                              ["matter"]
             + kap a_ij - 2 a_ik a_kj                                  ["extrinsic"]  (2.8)

Gamma_cij = (1/2)(D_i g_cj + D_j g_ci - D_c g_ij), GammaGamma_ij the last line of (2.6).
Every derivative acts on one field, so on the mesh each is the code's operator; no
product rule is used. `sf_tt2.quadratic_source`.

Step 6, the kicks. `d_t At_ij += fa (delta_ij I_R/3 - T_ij)`, fa of the lockstep
background: first order, with no second-order part at noise levels 0 and 1 (the box means
of level 1 change at second order, times a first-order field: third order). What Z4c
does at the end of a step (removal of the gt-trace of At, det gt = 1) changes At and gt
at second order by multiples of delta_ij. So the kicks' second-order part, the J_a and J_H
of kick_second_order.md section 3, feeds the constraints and no TT source: the reason why
the consistent kick left the TT field alone there (its Q3).

Step 7, projection. P kills delta_ij f and q_i V_j + q_j V_i and commutes with lap_s.
With X = P[g2], Y = P[a2], from (2.1), (2.4), (2.5):

    d_t X = -2 Y
    d_t Y = K_b Y + (chi_b/2) q2s X + P[S2] + (chi_b/2) P[DD u2]                (2.9)
    <=>  X'' + 3 H X' + (q2s/a^2) X = -2 P[S2] - chi_b P[DD u2].

The last term is the one place where the second-order scalar sector reaches the TT
field: P[DD_ij] has the symbol -sum_a e^s_aa (q2_a - q_a^2), zero in the continuum and
for wave vectors along an axis or a body diagonal, of relative size (q2_a - q_a^2)/q^2
(0.25 per cent at q h = pi/4, 11 per cent at pi/2, order one at the Nyquist plane). The
reference leaves it out, because u2 depends on the second-order completion of the kicks
(decision 0069). It is the reference's known defect at large q h.

Sizes [VERIFIED in the runs of section 7]: in geodesic slicing every first-order metric
quantity carries eps1, so the matter term is O(eps1 R^2) and every other term O(eps1^2
R^2); (2.9) is, to a few per cent, h'' + 3 H h' - lap h/a^2 = 16 pi a^-2 TT[d_i f d_j f].
Measured share of the other terms in X: 2.3 to 5.6 per cent for |n|^2 <= 16.

Check of the algebra (U4, run core-20261202-130602-d1524c6): `sf_tt2.at_rhs_clone` is a
port of `z4c_calcrhs.cpp:402-485, 529-563, 676-688` with the scalar field's stress. For
random first-order fields with the mesh's symbols, its even part under a flip of their
sign differs from (2.8) by 1.08e-7 of (2.8) at amplitude 1e-5, and the difference falls
by 16.00 when the amplitude is divided by four (fourth order: nothing of second order is
missing); its odd part is the a_ij equation of section 3 within 7.5e-7. Inside the solver
the port as source gives the same X as (2.8) within 1e-12 (run
core-20261202-131104-c1295d9).

## 3. (b) The first-order fields of one realisation, without the run

Per wave vector n of the kick set (hemisphere, |n|^2 <= noise_nmax2), a linear system
driven by known functions of time:

1. Lockstep (`ScalarField::NoiseModeRHS`): phi_b' = Pi_b, Pi_b' = -3 H Pi_b - V', (ln a)'
   = H, H^2 = (8 pi/3)(Pi_b^2/2 + V); per shell R_s'' + (3 - eps2) H R_s' + (k_s/a)^2 R_s
   = 0 from the mode file times `noise_mode_scale`; eps1 = 4 pi Pi_b^2/H^2, eps2 = 6 + 2
   V'/(H Pi_b) - 2 eps1; W = (1 + tanh x)/2, x = s ln(sigma a H/k_s); S_R = R W'' + (2 R' +
   (3 - eps2) H R) W'.
2. Draws: alpha_n = `nrpic.scalar_field.mode_alpha(seed, 0, 0, n)`; I_n = L^(-3/2) S_R
   alpha_n.
3. Slice (`scalar_field_slice.cpp`): A = L^(-3/2) W R alpha, B = L^(-3/2)(W' R + W R')
   alpha, Psi = -eps1 H a^2 B/q2s, f = (Pi_b/H)(A - Psi), Khat1 = 3 eps1 H (A - Psi), P1 =
   (Pi_b/H) B - Pi_b (eps1 + eps2/2)(A - Psi), u = 2 Psi, g = a = G = Theta1 = 0.
4. Linear system (kick_second_order.md section 4 in these variables; P1 the first-order
   momentum; the kicks are the last terms):

       f'     = P1
       P1'    = -chi_b q2s f + K_b P1 + kap Pi_b - V'' f       + (Pi_b/H) I_n
       u'     = (2/3) kap,     kap = Khat1 + 2 Theta1
       Khat1' = (2/3) K_b kap + 16 pi Pi_b P1 - 8 pi V' f      - eps1 I_n
       Th1'   = (1/2)(dR + (4/3) K_b kap - 16 pi (Pi_b P1 + V' f)),
                dR = chi_b (i q.G - 2 q2s u)
       g_ij'  = -2 a_ij
       a_ij'  = chi_b TF[(1/2) q2s g_ij + (i/2)(q_i G_j + q_j G_i) - (1/2) M_ij u] + K_b a_ij
                                                               + eps1 I_n (delta_ij/3 - q_i q_j/q^2)
       G_i'   = -(4/3) i q_i Khat1 - (2/3) i q_i Th1 + 16 pi Pi_b i q_i f

   integrated with the scheme of the code (RK4()4[2S], `driver.cpp:160-179`, the update
   of `NoiseCopy`/`NoiseUpdate`) at the step of the code, dt = cfl h, so that the reference
   carries the time truncation of the run.
5. The fields of (2.8) on the mesh are sums over the modes (FFT), every derivative with
   its symbol; the products are taken cell by cell, projected, and (2.9) is advanced in
   the same stages for every wave vector of the mesh.

`sf_tt2.Reference` (inputs: `read_deck`, `model_from_deck`). It reads no output of a run.
Time truncation it carries (run core-20261202-131104-c1295d9, inflection deck, 32
cells): see section 7, row "step".

## 4. (c) The leak of the first order, and why the even part is clean

Continuum: g_ij = -2 (q_i q_j - delta q^2/3) E has no TT part. Mesh: the system of
section 3 keeps g_ij of that form except for -(1/2) M_ij u, whose diagonal carries q2_a
instead of q_a^2. So h = P[g] obeys

    h'' + 3 H h' + (q2s/a^2) h = chi_b e^s_aa (q2_a - q_a^2) u,                 (4.1)

a first-order TT field proportional to alpha_n: zero on axes and body diagonals, 1.3e-3
of q2s at a generic vector with |n| = 5.5 on 32 cells, falling by 56 per doubling of the
cells at a fixed wave vector (U5). It is part of the solution of section 3
(`Reference.leak`).

Separation. A run is a map F(alpha) of the amplitudes; the run with `noise_mode_scale =
-1` is F(-alpha). Every term of odd order (first-order fields, the leak, third order)
changes sign; every even term (background, second order, fourth) does not. So even =
(F(alpha) + F(-alpha))/2 holds the background (no TT part at q != 0), the second-order
field and fourth order (relative size R^2 ~ 1e-10); the leak is in the odd part, whatever
the mesh. `sf_tt2.read_pair`, `pair_tt`. Not removed by the pair: rounding (gt ~ 1
against X ~ 1e-14: 4e-5 at the lowest shells, more above), and the last term of (2.9).
U2 (run core-20261202-130602-d1524c6): two dump files built from a leak 6.7e3 times a
planted second-order TT field return the planted field within 4.2e-7 (the rounding of gt
at that amplitude) and the leak within 4.4e-11.

## 5. (d) The map to the Poisson gauge, and what the published kernel takes

Synchronous form of the run: dgamma_ij = a^2 (-2 psi delta_ij + 2 d_i d_j E + h_ij). In
the code's variables (kick_second_order.md section 9; checked by kb): E = (3/4) lap^-2
d_i d_j g_ij, E' = -(3/2) lap^-2 d_i d_j a_ij, psi = u/2 + lap E/3, h = P[g], h' = -2 P[a].
With X the TT part of the second-order part of gamma_ij/a^2:

    X(Poisson) = P[(ln gt)_2] + P[a^2 d_i E' d_j E' + d_i d_k E d_j d_k E]
                 + P[-2 psi h_ij - E' (a^2 h_ij)' - d_k E d_k h_ij] + P[h_ik h_kj]/2    (5.1)

(ln gt)_2 = g2 - (1/2) g g: kb's form (G.1) of (9.1). For a scalar-only run in the
continuum (h = 0): X(Poisson) = P[g2] + P[a^2 d_i E' d_j E' - d_i d_k E d_j d_k E + (4/3)
lap E d_i d_j E]. `sf_tt2.poisson_terms` returns what is added to X(code) = P[g2], by
group; every derivative with the symbol of the first difference, as the projector. The
first-order inputs are the odd parts of a sign pair, or the reference's own fields.

Tests on closed forms (run core-20261202-130602-d1524c6): U6, form (5.1) against (9.1)
with its item 1 (X(syn) = P[g2] - P[u g], scalar x tensor terms included) on random
band-limited fields: equal within 1.1e-15; U7, Minkowski space in the coordinates x -> x
+ eps grad L, gamma = (1 + eps ddL)^2, a synchronous metric with E = eps L: X(Poisson) = 0
within 5.6e-7 of X(code) at eps = 1e-3, the remainder of fourth order.

Which quantity the published radiation-era kernel takes: arXiv:1804.08577 is written in
the Poisson gauge with spatial metric (1 - 2 Psi) delta_ij + h_ij/2, so its h_ij is 2 X
(Poisson), and its source is the potential of a radiation era with Gaussian P_zeta
[VERIFIED by kb at 1804.08577:L126-128, L176-215]. A run that ends during inflation has
neither the era nor the source: what it can feed into the kernel is its P_zeta(k). (5.1)
gives the Poisson-gauge tensor DURING inflation, for which the corpus has no published
spectrum (GAUGE.md item 4).

## 6. The module and its unit tests

`python/nrpic/sf_tt2.py`: `symbols`, `hessian_symbol`, `Projector` (coefficients, field,
shell power as `sf_tensor.tt_power`), `compare` (rho, ratio, d of section 7),
`rk4_step`, `tt_rhs`, `at_rhs_clone`, `clone_source`, `quadratic_source`, `read_deck`,
`model_from_deck`, `Reference` (`run`, `snapshot`, `mesh_fields`, `leak`; `split = True`
keeps one response per term of (2.8)), `read_pair`, `tensor_of`, `pair_tt`,
`poisson_terms`, `de_sitter_response`. Unit tests `analysis/tt_second_order/t_unit.py`,
run core-20261202-130602-d1524c6, 30 checks, all held (`fig_tt2_unit.png`):

| Test | Closed form | Result |
|---|---|---|
| U1 projector | idempotent, trace-free, transverse to the first difference, P[delta f] = 0, P[D_i V_j + D_j V_i] = 0, shell power equal to `sf_tensor.tt_power` | 8e-16, 3e-16, 8e-16, 7e-18, 2e-18, 0 |
| U2 sign pair | section 4 | planted field within 4.2e-7, leak within 4.4e-11, even At exactly zero |
| U3 one pair of plane waves of a frozen field on de Sitter space | X = (s0/q^2)[1 + (cos(q eta0) u2(eta) - sin(q eta0) u1(eta))/(q eta0)], u1 = cos q eta + q eta sin q eta, u2 = sin q eta - q eta cos q eta, s0 = 16 pi P[k1 k2] amplitudes, at q = k1 + k2 and k1 - k2 | 4.6e-8 at step 0.01 to t = 3; 16.9 times that at step 0.02 |
| U4 formula (2.8) against the port | section 2 | 1.08e-7, ratio 16.00; odd part 7.5e-7 |
| U5 leak symbol | zero on an axis and a body diagonal; face diagonal 1.3e-3; 32 over 64 cells | 0, 4e-17, 1.3e-3, 55.8 |
| U6, U7 gauge map | section 5 | 1.1e-15; 5.6e-7 with ratio 4.000 |
| U8 integrator | order 4 on y' = -y | 4.06 |

## 9. Not done, not tested

- The second-order scalar sector (u2 and the rest): not in the reference; its leak into
  the TT field through (2.9) is the defect that grows with q h. A reference of all
  second-order fields needs the quadratic source of every equation and a statement of
  which second-order kick is run (decision 0069).
- Runs with the tensor sources on (`noise_tensor = true`): (2.8) and section 3 hold with a
  first-order h that is not small, and `poisson_terms` has the scalar x tensor and tensor
  x tensor terms (tested in U6 only); the reference has no tensor kick and no tensor
  slice, and no run with both sectors was compared.
- `noise_level = 1` and 2, `noise_mode_eq = mesh`, `noise_background_eq = evolved`, several
  fields, a lapse other than geodesic, a shift, damping, dissipation (the reference
  refuses a deck with them), nghost 2 and 3 (symbols present, not run).
- Cards: no card run; the reference and the reader are processor tools.
- More than one seed; a production mesh (128 or 256 cells with noise_nmax2 = 1024): the
  reference costs 90 transforms of the mesh per stage (0.55 s a step at 32 cells with
  1054 modes) and its mode sums grow with the kick set.
- A check by a second agent that did not write this.
