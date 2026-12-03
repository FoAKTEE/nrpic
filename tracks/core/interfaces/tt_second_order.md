# The second-order transverse-traceless field of a stochastic-inflation run

Source item tt-second-order of core (batch 59, 2026-12-02; decisions 0058 items F1 and F6,
0065 item 3 (b), (c), (d), 0069 item 2(e), 0071 item 3). Branch `core/tt-second-order`; Python only;
released in core-v0.13 (batch 73).
Module: `python/nrpic/sf_tt2.py`; scripts: `tracks/core/analysis/tt_second_order/`;
predictions and outcomes, the failed ones included:
`tracks/core/JOURNAL-tt-second-order.md`.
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
predicted mode by mode (correlation 0.996 where it is ten times the rounding estimate,
0.9998 to 1.00000 above) and is
absent from the even part of a sign pair (section 4).

(d) The reference of the even TT field, which owes nothing to the run, agrees with the
measured one per wave vector: on 32 cells, wave vectors |n|^2 <= 16, correlation above
0.9999998 and amplitude ratio 0.99999 to 1.00005 at every dump from t = 0.25 to the end
of both decks (t = 5.9 slow roll, t = 10.3 inflection), relative difference 6e-5 to 6e-4,
which is the rounding of gt ~ 1 against a field of 1e-14; for 16 < |n|^2 <= 64, 8e-4 to
1.7e-2; for the products beyond the kick set, 64 < |n|^2 <= 256, 0.6 to 7 per cent; on 64
cells to t = 2.95 the same or closer; a second seed the same in absolute terms (section
7). Dropping the
matter term fails by a factor 18 or more; dropping the 3 to 6
per cent that the geometric terms carry is resolved 80 to 420 times over.

(e) The map to the Poisson gauge is implemented and tested on closed forms (section 5).
In these runs its terms are 0.75 of the code-gauge field when the modes enter, fall to
2.6 to 2.9 per cent for |n|^2 <= 16 and stay there; the Poisson-gauge field is predicted
as well as the code-gauge one. The published radiation-era kernel takes the curvature
spectrum of the run, not either field.

(f) With the tensor sources on (both sectors; the first-order tensor field is then part
of the reference, section 3 item 6) the even TT field of a pair with both scales flipped
is predicted as well: |n|^2 <= 16, correlation 1.0000000, ratio 1.00000 to 1.00001,
difference 1.8e-5 to 8.4e-5 at every dump to t = 5.9 (inflection deck, 32 cells). There
the matter term alone misses by a factor 2.7 to 5.7: tensor x tensor and scalar x tensor
terms of (2.8) carry most of the field and are verified with it (section 7, T9).

(g) What follows: section 8.

## 1. Setting

alpha = 1, beta^i = 0, damp_kappa1 = damp_kappa2 = 0, no dissipation, chi_psi_power = -4
(chi = psi^-4, `oopsi4` = chi), nghost = 4, uniform periodic cubic mesh, `<scalar_field>
noise = mukhanov_sasaki` at `noise_level = 0`, scalar sector alone (decks
`problems/scalar/{sr,usr}_stochastic.athinput`) or with the tensor sources at
`noise_tensor_mode_eq = shells` (`usr_stochastic_tensor.athinput`). D_a: centred first
difference, symbol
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
(decision 0069). It is the reference's known defect at large q h, and it is NAMED as the
cause of the floor of the run-to-reference comparison on 16 < |n|^2 <= 64 (2.0e-3 for the
scale-2 pair of the inflection deck, section 7) by a test of the second agent that could
have failed (Track E, `tt2/check/CHECK.md` sections 2 and 7 item 2, run
E-20261202-144010-09dd8cd): its route integrates (2.9) from the run's own odd fields and
takes the last term from the run's own even chi; on that set it agrees with the even TT
part of the run to 3.2e-4 with the term and to 1.96e-3 without it. So the floor is this
term and not rounding. Its size in the same runs: 1.1e-3 of X on 16 < |n|^2 <= 64 at
t = 10.3 (US32), at most 3e-7 of X on |n|^2 <= 16. `sf_tt2.Reference` still leaves the term
out (it has no u2): a comparison of a run with the reference on |n|^2 > 16 is a comparison
up to this term, and a comparison that wants it takes u2 from the even part of chi/chi_b
of the sign pair, as the second agent's route does (not built into the module: section 10).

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

6. With `<scalar_field> noise_tensor = true` (`scalar_field_noise_tensor.cpp`): per shell
   h_s'' + 3 H h_s' + (k_s/a)^2 h_s = 0 from the tensor mode file times
   `noise_tensor_scale`; draws beta^+_n, beta^x_n (`nrpic.sf_tensor.amplitudes`, degrees
   of freedom 1 and 2) and t_ij(n) = eps^+_ij beta^+ + eps^x_ij beta^x with the
   polarisation tensors of the first-difference vector; slice g_ij = L^(-3/2) W h_s t_ij,
   a_ij = -(1/2) L^(-3/2) (W' h_s + W h_s') t_ij; kick a_ij' += -(1/2) L^(-3/2) S_h t_ij,
   S_h = h W'' + (2 h' + 3 H h) W'. Nothing else of items 1 to 5 changes: (2.8) holds for
   any first-order fields with tr g = tr a = 0, the tensor kick is transverse and
   trace-free with delta_ij (no second-order TT part), and the slice's det^(-1/3), trace
   removal and Gam^i are of second order and trace or longitudinal, so X(0) = Y(0) = 0.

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

WHICH FORM DEFINES THE FIELD ON THE MESH. The two forms the module offers, (G.1) (that is
(5.1); `poisson_terms(form="G1")`, the default) and (9.1) with its item 1 (`form="91"`),
are the same expression only where the product rule holds, i.e. with continuum symbols.
With the symbols of the first difference the derivative of a product is not the sum of the
two products, and the forms differ by that truncation. The Poisson-gauge field of this
interface is DEFINED by (G.1) with `deriv="stencil"`: the matrix logarithm (ln gt)_2 = g2 -
(1/2) g g and every product of (5.1) formed cell by cell from fields differentiated with
the symbol of the first difference, then projected with the stencil projector. Reasons:
it is the form kb checked symbol by symbol, its four groups are what the second agent
reproduced product by product to 1e-15 of the total on closed forms, and it needs no
integration by parts on the mesh. The difference to (9.1) is quoted with every
Poisson-gauge number as its LATTICE UNCERTAINTY (second agent, `tt2/check/CHECK.md`
section 5; plane waves, run E-20261202-143406-d7e1991; dumps, run E-20261202-145427-a5fbc69;
not rerun by core):

| where | difference of the two forms |
|---|---|
| plane waves |n| ~ 2 to 3, continuum symbols | 2.0e-15 (equal) |
| plane waves |n| ~ 2 to 3, stencil symbols, N = 16, 32, 64 | 9.8e-2, 1.3e-4, 2.0e-6 |
| dumps at t = 5.89, |n|^2 <= 16: SR32, US32, UT32 | 1.7e-4, 2.8e-5, 1.0e-5 of X |
| dumps at t = 5.89, 16 < |n|^2 <= 64: SR32, US32, UT32 | 6.3e-3, 1.5e-3, 1.5e-4 of X (up to 10 per cent of the gauge terms themselves in SR32) |

So a Poisson-gauge power on |n|^2 <= 16 of a 32-cell run is defined to 2e-4 of X or
better, and on 16 < |n|^2 <= 64 to 0.15 to 0.6 per cent of X; the uncertainty falls with
the mesh as the plane-wave row shows.

Tests on closed forms (run core-20261202-130602-d1524c6): U6, form (5.1) against (9.1)
with its item 1 (X(syn) = P[g2] - P[u g], scalar x tensor terms included) on random
band-limited fields WITH CONTINUUM SYMBOLS (`deriv="continuum"` in `t_unit.py`; the
algebra of the two forms, not their agreement on the mesh): equal within 1.1e-15; U7, Minkowski space in the coordinates x -> x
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
run core-20261202-130602-d1524c6, repeated on the final module with the tensor sector
(core-20261202-135358-fdb514b, core-20261202-140303-e8dfda1), 30 checks, all held (`fig_tt2_unit.png`):

| Test | Closed form | Result |
|---|---|---|
| U1 projector | idempotent, trace-free, transverse to the first difference, P[delta f] = 0, P[D_i V_j + D_j V_i] = 0, shell power equal to `sf_tensor.tt_power` | 8e-16, 3e-16, 8e-16, 7e-18, 2e-18, 0 |
| U2 sign pair | section 4 | planted field within 4.2e-7, leak within 4.4e-11, even At exactly zero |
| U3 one pair of plane waves of a frozen field on de Sitter space | X = (s0/q^2)[1 + (cos(q eta0) u2(eta) - sin(q eta0) u1(eta))/(q eta0)], u1 = cos q eta + q eta sin q eta, u2 = sin q eta - q eta cos q eta, s0 = 16 pi times the TT part of -+(1/2) A1 A2 (k1 k2 + k2 k1), at q = k1 + k2 and k1 - k2 | 4.6e-8 at step 0.01 to t = 3; 16.9 times that at step 0.02 |
| U4 formula (2.8) against the port | section 2 | 1.08e-7, ratio 16.00; odd part 7.5e-7 |
| U5 leak symbol | zero on an axis and a body diagonal; face diagonal 1.3e-3; 32 over 64 cells | 0, 4e-17, 1.3e-3, 55.8 |
| U6, U7 gauge map | section 5 | 1.1e-15; 5.6e-7 with ratio 4.000 |
| U8 integrator | order 4 on y' = -y | 4.06 |

## 7. Tests against runs

Runs (release executable, processors, one core each): sign pairs `noise_mode_scale` = +1,
-1 with the scalar sector alone, noise_nmax2 = 64 (1054 wave vectors), same box and seed:
US32 (inflection deck, 32 cells, to t = 10.4), SR32 (slow-roll deck, to t = 6.0), US32x2
(scale +2, -2): run core-20261202-125400-767e4c2; US64, SR64 (64 cells, to t = 2.96): run
core-20261202-125351-0e785ce; UT32 (the inflection deck with the tensor sources, 32 cells,
`noise_mode_scale` and `noise_tensor_scale` both +1 and both -1, to t = 6.0): run
core-20261202-135213-51a76ea (0.2 GB). Lean dumps (`dump_vars`: phi Pi chi K, gt_ij,
At_ij) every
five steps of the 32-cell mesh, so both meshes dump at t_k = 0.245437 k. Disk: 0.9 GB (32
cells), 1.7 GB (64 cells), 0.2 GB (the second seed, run core-20261202-133553-c6c7361).
Predictions T1 to T8: journal entry 2, committed before the runs (0e785ce27); the second
seed: entry 4; T9: entry 6, before the tensor sector of the reference was written.

Measures per dump and set Q of wave vectors q of the mesh, c the TT coefficients (two
polarisations) of the even part of gt, p the reference's: rho = Re sum conj(p) c/sqrt(sum
|p|^2 sum |c|^2), ratio = sqrt(sum |c|^2/sum |p|^2), d = sqrt(sum |c - p|^2/sum |p|^2).
Sets: Q4 (|q|^2 <= 16), Q8 (16 < |q|^2 <= 64), Q16 (64 < |q|^2 <= 256). A dump is judged
where the measured rms coefficient exceeds 30 times the rounding estimate 3e-16/N^(3/2).

| Test | Prediction (entry 2) | Outcome (run of the analysis) | Verdict |
|---|---|---|---|
| T1 first order, odd parts per mode | d <= 5e-3 for 0.2 <= t <= 3, both meshes and decks | 32 cells, largest d: phi 3.7e-7, Pi 2.1e-6, chi 1.3e-5, K 9.5e-6, gt 8.7e-6, At 5.5e-6 (US32 core-20261202-130624-f1744e3, SR32 -130918-a4d4476); 64 cells: phi 2.3e-8, Pi 1.2e-7, chi 7.5e-7, K 4.6e-7, gt 1.5e-7, At 3.2e-7 from t = 0.49 (gt 5.2e-7 at the first dump; US64 core-20261202-133502-3edf3b6, SR64 -133505-8ecb798): 16 times below 32 cells ([JUDGEMENT] the fourth-order difference between the lockstep background and the mesh's own; not separated by a run) | held |
| T2 the leak (odd TT part) | rho >= 0.99, ratio in [0.9, 1.1] for 0.5 <= t <= 3; rms falls by more than 16 from 32 to 64 cells | 32 cells: rho 0.9960 (SR32) and 0.9972 (US32) at t = 0.49, where the leak is 1.1e-17 to 1.3e-17 a mode, >= 0.9998 from t = 0.98; ratio 0.9968 to 1.0000; 64 cells: from t = 0.98 the leak is 51 to 59 times smaller than on 32 cells (core-20261202-134854-35d0a90; U5: 56 at a fixed wave vector); there it is 6e-18 a mode at t = 1.23, ten times the rounding estimate, with rho 0.983 and 0.989, then 0.9987 (t = 1.47), 0.9999, 1.0000 from t = 1.96, ratio 0.9998 to 1.0017; before t = 1.2 it is not measurable (rho -0.13 to 0.85) | held on 32 cells and for the mesh clause; FAILED AS WRITTEN on 64 cells before t = 1.47, where the leak is within ten times the rounding estimate |
| T3 even TT part, 32 cells | Q4 rho >= 0.98, ratio in [0.95, 1.05]; Q8 rho >= 0.9, ratio in [0.8, 1.25]; Q16 nothing claimed | Q4, every dump from t = 0.25 to the end: rho >= 0.9999998, ratio 0.99999 to 1.00005, d 6.4e-5 to 6.2e-4; Q8 from t = 1.23: rho >= 0.99985, ratio 0.9996 to 1.0004, d 7.8e-4 to 1.7e-2; Q16 from t = 2.21: rho >= 0.9977, ratio 0.9999 to 1.0043, d 5.6e-3 to 6.7e-2 (same runs) | held; Q16 follows to 1 to 7 per cent |
| T3 even TT part, 64 cells | Q4 rho >= 0.99, ratio in [0.97, 1.03]; Q8 rho >= 0.98, ratio in [0.95, 1.05]; Q16 rho >= 0.9 | Q4, every dump of 0.49 <= t <= 2.95: rho 1.0000000, ratio 1.00000, d 3.3e-5 to 1.4e-4; Q8 from t = 1.23: rho >= 0.99996, ratio 0.9998 to 1.0000, d 3.9e-4 to 8.5e-3; Q16 from t = 1.96: rho >= 0.9996, ratio 1.0000 to 1.0002, d 2.7e-3 to 2.8e-2 (US64 core-20261202-133502-3edf3b6, SR64 -133505-8ecb798) | held |
| T4 controls | (i) even field 100 times the rounding estimate from t = 1; (ii) matter term dropped: d >= 0.8 on Q4; (iii) matter term alone: d changes by 1e-3 to 1e-1 | (i) 1e4 times; (ii) d >= 17.8; (iii) d = 2.3e-2 to 5.6e-2 on Q4, against 6e-5 to 6e-4 of the full reference (32 cells); 64 cells: the same (d >= 23.5; 2.4e-2 to 4.3e-2 against 3.3e-5 to 1.4e-4) | held: both controls fail, the second by 80 to 420 times the full reference's difference |
| T5 mesh | d on Q4, Q8 falls by at least 4 from 32 to 64 cells where it is not rounding | d(32 cells)/d(64 cells) at the twelve common times: Q4 1.7 to 2.0; Q8 1.9 to 2.0, in the inflection deck rising to 3.1 at t = 2.95; Q16 2.0 to 2.1, rising to 6.2 (core-20261202-134854-35d0a90). The factor 2.0 is the rounding of the run (a mode's share of it falls as N^(-3/2), the number of steps doubles). The even field itself on the two meshes: rms ratio 0.9999 to 1.0002 on Q4, 0.995 to 1.000 on Q8 and 0.986 to 0.996 on Q16 once above rounding, each predicted with its own symbols | FAILED AS WRITTEN (2, not 4): what the meshes share on Q4 and Q8 is rounding, not truncation; a truncation part is seen only where the 32-cell remainder stands above rounding (Q8, Q16 of the inflection deck from t = 2.5) |
| T6 amplitude | even TT at scale 2 over scale 1 on Q4: 4.00 within 1e-3 | 3.999969 to 4.000055 at eleven times, 0.25 <= t <= 10.1; odd part 2.000000; Q8 from t = 1.2: 4.0000 to 4.0022 (core-20261202-131719-eae3436) | held |
| second seed (entry 4) | Q4 at every dump from t = 0.25: rho >= 0.999999, ratio within 1e-4, d <= 1e-3; Q8 d <= 2e-2; refuted at d > 5e-3 on Q4 | slow-roll deck, 32 cells, rng_seed 20261202 (runs core-20261202-133553-c6c7361, analysis -134116-3677705): Q4 rho >= 0.9999966, ratio 0.99996 to 1.00001, d 2.6e-3 (t = 0.25), 8.7e-4 (0.49), 1.7e-4 to 4.3e-4 after; Q8 from t = 1.23: d 8.2e-4 to 1.8e-2; Q16 5.6e-3 to 1.5e-2 | failed as written at the first dump, held from t = 0.49; not refuted. This draw's even field is 3.8 times smaller at t = 0.25 and the absolute difference is the same 9e-19 a mode (half the rounding estimate) |
| rounding (not predicted) | | reference at scale 2 against the scale-2 pair: d on Q4 1.6e-5 to 3.7e-5, a factor 4.0 to 4.2 below scale 1: the Q4 difference is the rounding of the run; on Q8 it stays at 2.0e-3 (core-20261202-131919-175d5ea) | |
| step (no run read) | | reference at the code's step against half the step, inflection deck, 32 cells: d of X on Q4 1.0e-4 (t = 0.25) to 8.1e-6 (t = 2.95), Q8 5.9e-4 to 6.3e-5, Q16 1.9e-3 to 1.5e-4 (core-20261202-131104-c1295d9) | the run's time truncation is inside the reference |
| T7 inflection deck, the end | Delta_tt on shells \|n\|^2 <= 16 between 0.1 and 100 times (H*/(2 pi Mpl))^4 = 4.93e-24; reference within d <= 0.1 on Q4 | t = 10.308 (a = 1.95e4, eps1 = 1.0e-12): d = 1.6e-4 (Q4), 2.7e-3 (Q8), 6.7e-2 (Q16); Delta_tt = 1.78e-25 to 2.14e-24, that is 0.036 to 0.43 of 4.93e-24; run over reference per shell 0.9996 to 1.0004 (core-20261202-130624-f1744e3) | reference held; the bracket FAILED AS WRITTEN on ten of fourteen shells (below 0.1) |
| T8 gauge terms over X | 1e-3 to 1e-1 for 1 <= t <= 3 on Q4; refuted above 1 | Q4: 0.77 (t = 0.25), 0.41, 0.088 (0.98), 0.055, 0.034, 0.029 from t = 2.9 to the end (US32); 0.75 to 0.026 (SR32); Q8: 12.6 (0.98), 1.5 (1.47), 0.32, 0.13 from t = 2.9 (US32); 6.1 to 0.061 (SR32). X(Poisson) of the reference against the one built from the dumps: d <= 4.2e-4 on Q4 | held on Q4 as written; on Q8 the terms exceed the field while its modes enter |
| T9 both sectors (entry 6) | odd TT part (the tensor field): rho >= 0.99999, ratio within 1e-4, d <= 1e-3; even TT part on Q4 from t = 0.49: rho >= 0.9999, ratio within 1e-3, d <= 1e-2; Q8 d <= 5e-2; matter term alone: d > 0.1 on Q4 at t >= 1; refuted at d > 0.1 on Q4 for t >= 1 | UT32, 24 dumps, 0.25 <= t <= 5.89 (core-20261202-135726-db2e562): odd TT rho 1.00000000, ratio 0.9999997 to 1.0000000, d 1.6e-7 to 3.5e-7 (4.5e-8 to 7.2e-8 a mode); odd phi 8.0e-7, chi 1.3e-5, K 2.3e-5; even TT, Q4 every dump: rho 1.0000000, ratio 1.00000 to 1.00001, d 1.8e-5 to 8.4e-5; Q8 from t = 0.74: rho >= 0.99997, d 9.1e-5 to 7.3e-3; Q16 from t = 1.47: d 6.7e-4 to 1.7e-2; matter term alone d = 2.7 to 5.7 (Q4), 8.9 to 94 (Q8); matter term dropped d = 0.18 to 0.37 (Q4), 0.013 to 0.11 (Q8); gauge terms over X on Q4 6.4 (t = 0.25) to 0.31 (end), X(Poisson) d <= 3.7e-5; Delta_tt at t = 5.89 on \|n\|^2 <= 16: 2.4e-24 to 1.27e-23 (scalar-only at the same time: 1.2e-24 and 2.1e-24 on the shells 1 and 2 against 2.4e-24 and 1.02e-23), run over reference per shell 0.99998 to 1.00002 | held |

Readings, in the derivation's terms:
- The even TT field is, to 94 to 98 per cent, the response to 16 pi a^-2 TT[D_i f D_j f];
  the geometric terms of (2.8) are needed for the rest and, with the scalar sector alone,
  are verified to between 0.2 and 1.3 per cent of themselves (limited by rounding).
- With the tensor sources the order of the terms turns over: the first-order tensor
  field is 4.5e-8 to 7.2e-8 a mode, and the response to the matter term is 0.18 to 0.37
  of the response to the other terms ("ricci", "extrinsic", "chi": tensor x tensor and
  scalar x tensor) on Q4 and 0.013 to 0.11 on Q8. The reference with all terms holds to
  1.8e-5; this is the test that weighs the geometric terms of (2.8).
- It grows while the modes enter (to t = ln 8 = 2.1) and freezes: a frozen field outside
  the horizon leaves X = 16 pi TT[D f D f]/q^2 (U3's closed form). From t = 3 the measured
  and predicted fields are constant to the end of the inflection deck, ultra slow roll
  included; perturbation theory at second order holds throughout at these amplitudes
  (fourth order below 1.4e-5 by T6).
- Without a pair of signs the TT projection of one 32-cell run is dominated by the leak
  on 16 < |n|^2 <= 64 only (Q8): there the leak is 8.6e-14 a mode at t = 2.9 against an
  even field of 3.1e-15, and the second agent measures 5.8e-14 (SR32) and 1.3e-13 (US32)
  at t = 2.95 against 4.4e-15, 13 to 43 times the field. On |n|^2 <= 16 (Q4) the leak is
  4.2e-15 (SR32) and 6.8e-15 (US32) a mode against an even field of 4.1e-14 and 6.4e-14:
  0.1 of the field, not above it. On 64 cells the leak is 60 times smaller (0.002 of the
  field on Q4, 0.26 to 0.57 on Q8). (Corrected in batch 65: the sentence had set the
  8.6e-14 of Q8 against the even fields of both sets; `tt2/check/CHECK.md` section 4,
  runs E-20261202-144010-09dd8cd and E-20261202-144815-9133092.)
- The induced power of this coarse-grained set-up is below Track E's order of magnitude
  R10 (one to ten times (H/(2 pi Mpl))^4) on every shell, by 2.3 to 28 for |n|^2 <= 16,
  and falls towards the cut (1.4e-26 at |n| = 8): a wave vector q has only the pairs k1 +
  k2 = q inside the kick set. It is a property of the mode set, not a continuum spectrum
  [JUDGEMENT on the cause; the numbers are measured].

Figures: `fig_tt2_us32_time.png`, `fig_tt2_sr32_time.png`, `fig_tt2_us64_time.png`,
`fig_tt2_sr64_time.png` (six panels: rms, ratio, 1 - rho,
d with the controls, first order and leak, gauge terms), `fig_tt2_*_scatter.png` (run
against reference per wave vector at three times), `fig_tt2_*_shells.png` (power per
shell with R10), `fig_tt2_ut32_time.png` (both sectors), `fig_tt2_mesh.png` (d against
time, both meshes; the leak),
`fig_tt2_unit.png`.

## 8. What follows

1. Verified or not. The second-order TT field of the simulation IS verified against
   perturbation theory in the code's gauge, at noise level 0 and noise_nmax2 = 64, per
   wave vector, by a reference that knows the deck, the mode files and the seed and
   nothing of the run:
   - scalar sector alone, both decks, 32 cells: for |n|^2 <= 16 correlation above
     0.9999998 and amplitude within 5e-5 at every dump from t = 0.25 to the end, t = 10.3
     for the inflection deck (10.3 e-folds, through ultra slow roll) and t = 5.9 for slow
     roll; the difference of 6e-5 to 6e-4 is the rounding of the run (9e-19 a mode). For
     the rest of the kick set within 1.7 per cent (0.1 to 0.3 per cent once its modes are
     in); for the products beyond the kick set within 1 to 7 per cent.
   - the same on 64 cells to t = 2.95 (differences halved, as rounding does), and for a
     second seed of the slow-roll deck (same absolute difference on a field 3.8 times
     smaller at the first dump: 2.6e-3 there, below 9e-4 after).
   - both sectors, inflection deck, 32 cells, one seed, to t = 5.9: the first-order
     tensor field to 3.5e-7, the even TT field to 8.4e-5 for |n|^2 <= 16, 7.3e-3 for the
     rest of the kick set, 1.7 per cent beyond.
   The time to which it holds is the end of every run made; nothing was seen to degrade
   but the 32-cell remainder at large q h (section 2, step 7).
2. What a non-linear tensor result of Track E may claim.
   - That the even part of the TT projection of gt of a sign pair (every stochastic
     scale flipped) is the second-order response of Einstein's equations to the
     first-order fields of the papers' formalism, in geodesic slicing with zero shift,
     with the accuracy above, with or without the tensor sources; and that it does not
     depend on the second-order completion of the kicks (section 2, step 6;
     kick_second_order.md Q3), unlike every second-order scalar quantity (decision 0069).
   - Its power per shell as a number, in the code's gauge and, with `poisson_terms`, in
     the Poisson gauge, stated as the induced field OF THE COARSE-GRAINED MODE SET of the
     run. Scalar sector alone: the two gauges differ by 2.6 to 2.9 per cent at |n|^2 <= 16
     and 6 to 13 per cent over the kick set once frozen, by order one while the modes
     enter. Both sectors: by 31 per cent at |n|^2 <= 16 at t = 5.9 (scalar x tensor
     terms) and by a factor 6 at the first dump.
   - Scalar sector alone: that the standard equation h'' + 3 H h' - lap h/a^2 = 16 pi a^-2
     TT[d phi d phi] holds for it to 2 to 6 per cent in this gauge. With the tensor
     sources it does not: the matter term's response is 0.18 to 0.37 of the rest at |n|^2
     <= 16 and 0.013 to 0.11 over the kick set, and the second-order power on the shells
     |n|^2 = 1 and 2 is 2.1 and 4.8 times the scalar-only one at t = 5.9.
   It may not claim:
   - "the scalar-induced gravitational-wave spectrum": no published spectrum is for this
     quantity (inflation era, this gauge, a mode set cut at k_max);
   - a second-order tensor power without its definition: X is the TT part of the
     second-order part of gamma_ij/a^2 (linear in the metric, as the kernel literature's
     h_ij); with the matrix logarithm of gt it changes by P[h h]/2, 1.4e-13 a mode
     against X = 1.2e-13 in the run with both sectors (section 5; the groups "log" and
     "tt" of `poisson_terms`);
   - anything from one run without its sign partner where the odd part is not shown to
     be small: scalar sector alone, the leak exceeds the signal on 32 cells on
     16 < |n|^2 <= 64 (13 to 43 times; it is 0.1 of the signal on |n|^2 <= 16); with the
     tensor sources the odd TT part is the first-order tensor field itself, 6e5 times X;
   - the same verification for noise levels 1 and 2, `noise_tensor_mode_eq = lattice`,
     production meshes and mode sets, both sectors on a second mesh, deck or seed: none
     was run here (section 10). Decision 0065 item 3 (b), (c), (d) is answered at noise
     level 0 on processor meshes;
   - an order of magnitude from R10 for the scalar sector alone: this set-up gives 0.04
     to 0.4 of its lower end (with the tensor sources 0.5 to 2.6).
3. The further step towards a published spectrum.
   (i) Possible now: the curvature spectrum P_zeta(k) of the run at its end (first order,
   gauge settled by the delta-N reading) into the radiation-era kernel of
   arXiv:1804.08577; the TT field of the run does not enter.
   (ii) For the TT field itself there are two routes, neither run: (A) a second-order
   calculation during inflation for the same quantity: the ensemble mean of |X_q|^2 over
   the draws follows from section 3 and (2.9) as a double sum over shells (no realisation
   needed); with the map of section 5 to the gauge of a published inflation-era lattice
   (arXiv:2604.03628 works in the flat gauge in the decoupling limit; the generator to
   that gauge is another first-order xi in the same rule) it would be a like-for-like
   comparison [JUDGEMENT; that paper's set-up is in the knowledge base as claims 947 to
   949, not checked here]; (B) evolving past the end of inflation into a radiation era
   until the modes re-enter, then (5.1): 2 X(Poisson) is the kernel's h_ij. (B) needs a
   capability the code does not have (a reheating history); (A) needs no run.

## 9. How to redo it

From the worktree root, each line a registered run (`harness/bin/nrpic-run submit --kind
scouting --gate G2 --purpose ... --cores N -- <command>`, the output directory as
`'$NRPIC_RUN_DIR'`). A = `tracks/core/analysis/tt_second_order`:

    python3 A/t_unit.py OUT                                            # U1 to U8 (10 s)
    python3 A/tt2_runs.py OUT1 --cores 2 US32P US32M SR32P SR32M US32P2 US32M2   # 23 min
    python3 A/tt2_runs.py OUT2 --cores 4 SR64P SR64M US64P US64M       # 41 min
    python3 A/tt2_compare.py OUT3 --runs OUT1 --pair US32 --tag us32   # 2 min
    python3 A/tt2_compare.py OUT4 --runs OUT1 --pair SR32 --tag sr32
    python3 A/tt2_compare.py OUT5 --runs OUT1 --pair US32 --pair2 OUT1:US32 --every 4 --tag us32_amp
    python3 A/tt2_compare.py OUT6 --runs OUT1 --pair US32 --suffix 2 --every 4 --tag us32x2
    python3 A/tt2_step.py OUT7 --deck usr --cells 32 --tmax 3.0
    python3 A/tt2_compare.py OUT8 --runs OUT2 --pair US64 --tag us64   # 20 min
    python3 A/tt2_compare.py OUT9 --runs OUT2 --pair SR64 --tag sr64
    python3 A/tt2_runs.py OUT11 --cores 2 --seed 20261202 SR32P SR32M  # second seed (5 min)
    python3 A/tt2_compare.py OUT12 --runs OUT11 --pair SR32 --tag sr32_seed2
    python3 A/tt2_runs.py OUT13 --cores 2 UT32P UT32M                  # both sectors (5 min)
    python3 A/tt2_compare.py OUT14 --runs OUT13 --pair UT32 --tag ut32
    python3 A/tt2_mesh.py OUT10 US32=OUT3/us32.json SR32=OUT4/sr32.json US64=OUT8/us64.json \
        SR64=OUT9/sr64.json US32x2=OUT6/us32x2.json SR32seed2=OUT12/sr32_seed2.json

A second agent should start from the JSON files of the runs named in section 7 and from
the dumps of the run groups named there, not from this text's conclusions; the reader and the
reference can be replaced independently (the reference needs only the deck, the mode file
and the seed).

## 10. Not done, not tested

- The second-order scalar sector (u2 and the rest): not in the reference; its leak into
  the TT field through (2.9) is the defect that grows with q h, named in section 2 as the
  cause of the 2.0e-3 floor on 16 < |n|^2 <= 64 by the second agent's test. Taking u2 from
  the even chi of a sign pair inside `sf_tt2` (a run-to-reference comparison with the
  term) is not built: the second agent's scripts do it (`tt2/check/scripts`). A reference of all
  second-order fields needs the quadratic source of every equation and a statement of
  which second-order kick is run (decision 0069).
- With the tensor sources: one pair only (inflection deck, 32 cells, one seed, `shells`
  mode equation, kicks on). Not run: 64 cells, the slow-roll deck, `noise_tensor_mode_eq
  = lattice` (the reference refuses it), `noise_kick_tensor = false`, a tensor-only run
  (`noise_mode_scale = 0`), pairs in which only one sector is flipped (they would
  separate scalar x tensor from the rest).
- `noise_level = 1` and 2, `noise_mode_eq = mesh`, `noise_background_eq = evolved`, several
  fields, a lapse other than geodesic, a shift, damping, dissipation (the reference
  refuses a deck with them), nghost 2 and 3 (symbols present, not run).
- Cards: no card run; the reference and the reader are processor tools.
- More than two seeds (one for the inflection deck); a production mesh (128 or 256 cells
  with noise_nmax2 = 1024): the
  reference costs 90 transforms of the mesh per stage (0.55 s a step at 32 cells with
  1054 modes) and its mode sums grow with the kick set.
- A check by a second agent that did not write this.
