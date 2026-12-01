# Journal of the source item noise-tensor (core, slot 7, branch `core/noise-tensor`)

Batch 47, decision 0057 item 5. Worktree `wt/core-s7`. Labels: [VERIFIED] read at the
locator or measured by a registered run; [BACKGROUND]; [JUDGEMENT]; [TO VERIFY].
Sources: P0 = `kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex` (paper A),
P1 = `kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex` (paper B); nothing of either is
copied. Track E's specification: `git show track/E-stoch-inf:tracks/E-stoch-inf/tensor/
spec/{SPEC,TESTS}.md` (commit 1e4dafc80; the task named `tensor/SPEC.md`, the files are
under `tensor/spec/`). The knowledge base's survey: `git show kb/main:tracks/kb/
tensor_sota/SOTA_TENSOR.md`.

## Entry 0 (2026-12-01 05:11 PST): state and what was read

- `git merge main` (92f7180bf, release core-v0.10 + 83 commits), branch renamed to
  `core/noise-tensor`, worktree clean, no stranded work of an earlier session.
- Read: P0:734-781; P1:337-380, 640-693; Track E's SPEC, TESTS, AUDIT, README and its
  post draft; the survey's first section; `scalar_field_noise.cpp`, `_slice.cpp`,
  `_io.cpp`, `_diag.cpp` (dump), `scalar_field.{hpp,cpp}`, `utils/rng_mesh.hpp`,
  `python/nrpic/sf_inflation.py`; `z4c_calcrhs.cpp:321-452, 658-677`, `z4c_adm.cpp:
  320-436`, `z4c_tasks.cpp:55-90, 207-214`, `z4c.cpp:323-362`.
- Track E's Python reference under `tensor/spec/ref/` was not opened; its numbers are
  compared at the end (mode files, checks named in TESTS.md).

## Entry 1 (05:20): derivation, done before any code

Conventions of the code: G = c = 1, K = -3H, chi = (det gamma)^(-1/3) (`chi_psi_power =
-4`), gt_ij = chi gamma_ij, At_ij = chi (K_ij - gamma_ij K/3), Khat = K - 2 Theta. A dot
is the derivative in the proper time tau of the background, d tau = alpha_b dt.

**1. The linear tensor sector in the code's variables.** gamma_ij = a^2 (delta_ij + h_ij),
d_i h_ij = 0 = h_ii, lapse alpha_b(t), zero shift. det gamma = a^6 (1 - h_ij h_ij/2 + ..),
so chi = a^-2 (1 + O(h^2)), gt_ij = delta_ij + h_ij + O(h^2). K_ij = -(1/2) d_tau
gamma_ij gives K = -3H + O(h^2) and At_ij = -(1/2) hdot_ij + O(h^2). The right-hand
sides the code evaluates (`z4c_calcrhs.cpp:438-452, 677`) reduce at first order in a TT
field to
    d_t gt_ij = -2 alpha_b At_ij + s^g_ij,
    d_t At_ij = alpha_b [ -(1/(2 a^2)) Lap h_ij - 3 H At_ij ] + s^A_ij,
(R_ij of a^2 (delta + h) is -(1/2) Lap h_ij; S_ij of the field and D_i D_j alpha have no
first-order TT part), with s the stochastic sources per unit coordinate time. chi, Khat,
Theta and Gam^i have no first-order TT terms (`z4c_calcrhs.cpp:553, 658-660`: the
right-hand side of Gam^i holds no divergence of At, and its damping term pulls towards
-D_j gt^ij, which is zero for a field transverse to the stencil vector).

**2. The source.** Paper A coarse-grains the field only, h^>(k) = W_k h(k) (P0:759), with
h(k) the free solution of hddot + 3 H hdot + (k/a)^2 h = 0, and sources the K~_ij
equation only (P0:742, 766). So s^g = 0, At^> = -(1/2) d_tau (W h), and
    d_tau At^> - [ (k^2/(2 a^2)) W h - 3 H At^> ]
      = -(1/2) [ Wddot h + 2 Wdot hdot - 3 H W hdot - (k/a)^2 W h ]
        - (k^2/(2a^2)) W h - (3H/2)(Wdot h + W hdot)
      = -(1/2) [ h Wddot + (2 hdot + 3 H h) Wdot ] = -(1/2) S_h .
Per coordinate time: **s^A_ij = -(1/2) alpha_b T^h_ij**, T^h_ij the real field with the
Fourier coefficient sum_s eps^s_ij S_h beta^s. In ADM variables this is -(1/2) a^2 sum
eps S_h for K~_ij = At_ij/chi, which is P0:766. [VERIFIED by this derivation; it equals
Track E's SPEC 2.3 and 2.4, written independently.] No source in gt, chi, Khat, Theta,
Gam^i, phi, Pi.
Two misprints of P0 that the derivation shows (Track E found the same, SPEC 2.2): the
Fourier equation P0:752 lacks the a^-2 of its real-space form P0:744; P0:766 and P0:774
each add a complex conjugate, read once here (the realised field has the variance
|W h_k|^2 per polarisation and wave vector).

**3. Lapse and time variable.** The decks in which the scalar sources run are those of
pgen `scalar_field` with `id = stochastic`: geodesic slicing (`sr_stochastic`,
`usr_stochastic`, `sr_stochastic_l2`), and `sr_stochastic_gauge` with `lapse_harmonic`
(d_t alpha = -c alpha^2 Khat; c = 1/3 is conformal time) or `lapse_kdriver` (mean lapse
1). In each the lapse is alpha_b(t) + delta alpha(x), delta alpha of first order from the
scalar sector (second order in a tensor-only run); delta alpha times a TT term is second
order, and D_i D_j delta alpha has no TT part. So the lockstep integrates, in coordinate
time and with the box mean alpha_b of the stage, as the scalar shells do,
    dh/dt = alpha_b p,   dp/dt = alpha_b ( -3 H p - (k/a)^2 h ),   p = dh/dtau,
the window derivatives are proper-time derivatives and the kick carries alpha_b: the
splitting of the scalar kicks (`scalar_field_noise.cpp:650-652`), added to the right-hand
side of every Runge-Kutta stage after `Z4c::CalcRHS` with lockstep data of that stage.
Check for conformal time (alpha_b = a): h_ee = a (dp/deta) + a_eta p = -2 (a_eta/a) h_e
- k^2 h. [VERIFIED by derivation; tested with alpha = 1 and with `lapse_harmonic`.]

**4. Window.** The scalar's: W = (1 + tanh x)/2, x = s ln(sigma a H/k), Wdot = (s/2)
sech^2 x H (1 - eps1), Wddot = (1/2) sech^2 x [ s H^2 eps1 (eps2 - 1 + eps1) - 2 s^2
tanh x H^2 (1 - eps1)^2 ] (the code's `w1`, `w2`). S_h has friction 3 H where S_R has
(3 - eps2) H.

**5. Polarisation tensors on the lattice.** For n in the hemisphere H of the mode set and
kappa the wave vector of `noise_projector` (stencil: kappa_d = StencilWaveNumber(2 pi
n_d/N, nghost), the symbol of the centred first difference, sign of n_d and nonzero for
0 < |n_d| < N/2; continuum: 2 pi n_d/N), with khat = kappa/|kappa|: e1 = (-kappa_y,
kappa_x, 0)/sqrt(kappa_x^2 + kappa_y^2), or (1,0,0) when n_x = n_y = 0; e2 = khat x e1;
eps^+ = e1 e1 - e2 e2, eps^x = e1 e2 + e2 e1. Any deterministic rule would do; this one
is Track E's (SPEC 6.2), taken so that realisations can be compared cell by cell.
Symmetric, trace-free, kappa_j eps^s_ij = 0, eps^s:eps^s' = 2 delta. Reality: only n in H
is drawn, the field is 2 Re[..], i.e. the coefficient of -n is the conjugate, eps^s(-n)
:= eps^s(n). The mode function takes the continuum |k_n| per shell (`shells`), as the
scalar's does.

**6. Normalisation with the Planck mass.** h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_s
eps^s_ij(n) h_q beta^s_n e^(i k.(x - x0)) ], beta = (z1 + i z2)/sqrt 2. The box mean of
f = sum_H 2 Re[c_n e^(ikx)] squared is sum_H 2 |c_n|^2, and sum_ij |sum_s eps^s_ij
beta^s|^2 = 2 (|beta^+|^2 + |beta^x|^2), so
    <h_ij h_ij>_box = 4 L^-3 sum_{n in H} |h_q|^2 (|beta^+_n|^2 + |beta^x_n|^2),
expectation 4 L^-3 sum_{all n} |h_q|^2 -> int dln k (2 k^3/pi^2) |h_k|^2 = int dln k P_t.
The action (Mpl^2/8) int a^3 [hdot_ij^2 - (d h_ij)^2/a^2] with eps:eps = 2 makes
(Mpl/sqrt 2) h_s a canonical massless field, so h_k = sqrt 2 v_k/(a Mpl) with v ->
e^(-i k eta)/sqrt(2k): |h_k|^2 -> H^2/(k^3 Mpl^2) and P_t = 2 H^2/(pi^2 Mpl^2)
[BACKGROUND, the standard result]. The code never sees Mpl: as for the scalar, the mode
file holds h_q and dh_q/dtau at t* in code units (G = 1, time unit 1/H*): h_q(code) =
H*^(3/2) h_q(Mpl = 1), dh/dtau(code) = H*^(3/2) (H/H*) dh/dN. In de Sitter at crossing
|h_q| = sqrt 2 (H*/Mpl) k^(-3/2).

**7. Bunch-Davies start.** v_ee + (k^2 - a_ee/a) v = 0; start where k/(aH) = kstart with
the form the scalar reference uses (`sf_inflation.bunch_davies`), v = e^(-i k eta)
(1 - i/(k eta))/sqrt(2k), eta = -1/((1 - eps1) a H); then h = sqrt 2 v/a, dh/dN = sqrt 2
(v_eta/(a^2 H) - v/a), and in e-folds h_NN + (3 - eps1) h_N + (k/(aH))^2 h = 0. The
start form is exact in de Sitter and has a relative error of order eps1 (aH/k) otherwise
[JUDGEMENT; measured below by moving kstart].

**8. Mode equation variants.** `shells` (default): one mode function per shell with the
continuum k, 4 lockstep numbers per shell behind those of the scalar. `lattice` (new,
[JUDGEMENT]): one mode function per wave vector with the symbol of the operator the mesh
applies to a TT field, qq^2(n) = sum_a StencilSecondSymbol(2 pi n_a/N)/dx^2 (Z4c takes
-(1/2) gt^cd d_c d_d gt_ij with `Dxx` on the diagonal, `z4c_calcrhs.cpp:358-360, 444`),
started from the values of its shell. This is, for the tensor sector, what
`noise_mode_eq = mesh` is for the scalar at uniform coefficients: source and mesh field
then obey the same discrete equation and gt^> = W h_n holds at first order up to the
time integration. [This also answers Track E's request R-T2: confirmed, no other
operator acts on a field transverse to the stencil vector at first order; with
`noise_projector = continuum` the damping term of Gam^i acts too when kappa1 > 0.]

**9. Noise levels.** Levels 0 and 1: the uniform coefficients H, a, eps1, eps2 of the
background the scalar kicks use (Friedmann lockstep, or box means). Level 2: neither
paper gives a tensor prescription with local coefficients (P1's level 2 is the scalar
mode equation on the mesh); implemented here is the uniform-coefficient form with the
background of `noise_level2_background` (box means by default). NOT implemented: a
spin-2 mode equation with local coefficients on the mesh (ten more mesh fields). With
`noise_mode_eq = mesh` the scalar path is unchanged and the tensor sector runs with its
own `noise_tensor_mode_eq`.

**10. Initial slice.** gt_ij = delta_ij + H_ij with H_ij the field of W h at t*, scaled
by det^(-1/3); At_ij += -(1/2) (field of Wdot h + W hdot), trace with respect to gt
removed; Gam^i = -D_j gt^ij with the stencil of the mesh (second order; set in `Startup`,
where the ghost cells exist). chi, Khat, phi, Pi untouched.

**11. Constraints (prediction for the tests).** Momentum: D_j At_ij = 0 at first order
for the stencil vector, to rounding. Hamiltonian as `ADMConstraints` evaluates it
(`z4c_adm.cpp:329-331, 428-431`: `Dxx` on the diagonal, `Dxy` = product of first
differences off it): R_lin = sum_{a,c} D_ac h_ac - sum_c Dxx_c tr h = sum_a (kappa_a^2
- qq_a^2) h_aa for a trace-free field transverse to kappa: a first-order residual of
the diagnostic, of relative size (k dx)^6 at fixed k, as Track E states (SPEC 6.3).
Everything else is second order in the tensor amplitude.

## Entry 2 (05:40): what was written, and the predictions of every test (before any run)

Source: new file `athenak/src/scalar_field/scalar_field_noise_tensor.cpp`; hooks of one
to three lines in `scalar_field_noise.cpp` (NoiseInit, NoiseSetup, NoiseModeRHS,
NoiseStage, Kick, NoiseFieldsOfState, NoiseWriteState), `scalar_field_slice.cpp` (end of
InitialSlice), `scalar_field_io.cpp` (Startup), `scalar_field.cpp` (Diagnostics),
`scalar_field_diag.cpp` (dump), `scalar_field.hpp` (struct and members),
`utils/rng_mesh.hpp` (named degrees of freedom), `CMakeLists.txt`. Python:
`python/nrpic/sf_tensor.py` (mode functions, lattice twin, extraction, linear reference),
`python/nrpic/rng.py` (the three named degrees of freedom). Decks:
`problems/scalar/{sr,usr}_stochastic_tensor.athinput`. Tests: `tracks/core/analysis/
noise_tensor/` (`make_modes.py`, `t_unit.py`, `t_runs.py`, `t_regress.py`).

Predictions. "e" is rms over the hemisphere modes and both polarisations of |c_mesh -
c_ref| over the rms of |c_ref|, c the TT coefficient of gt_ij - delta_ij from a dump
(`sf_tensor.tt_modes`), c_ref = L^(-3/2) W h beta of the run's own lockstep record
(`.tmodes`). Runs on 32^3 with `noise_nmax2 = 64` unless said.

| Test | Prediction | Refuted by |
|---|---|---|
| M (mode files) | exact de Sitter reproduced below 1e-9; |h| of the first shell of the quadratic deck within 2 per cent of sqrt 2 H*/Mpl = 1.342e-5; moving kstart from 200 to 100 or 400 changes |h| by less than 1e-5; r = 4|h|^2/|R|^2 at the end over 16 eps1 at crossing between 0.975 and 0.99 in the quadratic case (first slow-roll correction 1 + C eps2, C = -0.73, eps2 = +0.02 in the usual sign: 0.985); P_t at the end within 2 per cent of 2 H^2/pi^2 at crossing in both cases; my files against Track E's committed n64 files: relative difference of h and dh/dtau below 1e-6 | r/(16 eps1) outside 0.95-1.02 (a factor in the normalisation would show as 2 or 1/2); a difference to Track E's files above 1e-4 |
| U (extraction on analytic fields) | polarisation identities (symmetry, trace, transversality, eps:eps = 2 delta) below 1e-14 for every mode of nmax2 = 4096 and nghost 2, 3, 4 and continuum; amplitudes of a synthetic TT field recovered to 1e-12 relative, its remainder below 1e-24 of the total; a field of scalar type (delta_ij/3 - kappa_i kappa_j/kappa^2) f plus a pure trace plus a vector-type field has TT power below 1e-24 of its total; sum rule var_total = box variance to 1e-12 | any of these above 1e-9 |
| T0b | `noise_tensor = true` with `noise_tensor_scale = 0` against the same deck without the option: `.sf.hst`, `.sf.con.hst`, every dump and `.modes` file byte-identical | a differing byte |
| T1 | slice at t = 0 and kick field: gt_ij - delta_ij, At_ij and T^h_ij of the dump against the Python synthesis (own polarisation rule, own draws from `rng.py`, record `.tmodes`): max difference over cells below 1e-11 of the rms of the field, all components | above 1e-9 (wrong basis, sign, key, normalisation, phase show at order one) |
| T2 | tensor only. `lattice`: e <= 1e-5 at every dump with Courant 0.25 and e(0.25)/e(0.125) between 8 and 24 at the end (fourth order in the step). `shells`: e at the end between 1e-4 and 1e-2, carried by the top shells (the mesh evolves with the stencil k^2, 1.8 per cent below k^2 at |n| = 8 on 32^3), and below 2e-4 for the modes with |n|^2 <= 16. Lockstep h against an independent SciPy integration from the same start: rms relative difference below 5e-3 at Courant 0.25, falling by 8 to 24 on halving | lattice e above 1e-3, or no fall with the step; shells e below 1e-5 (then the mesh would not evolve with the stencil I read) |
| T3 | constraints from the dumps of the runs s = 1, -1, 1/2, -1/2 and 0 (tensor only): odd part of M_i below 1e-9 of rms(At)/dx with the stencil vector, above 1e-6 with `noise_projector = continuum`; odd part of H equals chi_b IFFT[sum_a (kappa_a^2 - qq_a^2) gt_aa] within 1e-3 of its rms; even parts with the s = 0 field subtracted: ratio of rms at s = 1/2 to s = 1 between 0.24 and 0.26 for H and M | a first-order momentum residual with the stencil vector; even parts not scaling as s^2 |
| T4 | max over cells and dumps of |det gt - 1| below 1e-13, of |gt^ij At_ij| below 1e-13 of max|At|; the part of the odd part of gt - delta that is not TT below 1e-10 of its power | above 1e-9 |
| T5 | scalar plus tensor (B, C = scale -1) against scalar only (A): at t = 0 phi, Pi, chi, K identical bits; the six scalar noise fields identical bits at every dump (level 0); rms(phi_B - phi_A) below 1e-4 of rms(phi_A - <phi_A>) at the end and the even part (B + C)/2 - A below 1e-8 of it; R^NR per mode changed by less than 1e-4 rms | a scalar draw or t = 0 scalar field that differs; a change of phi above 1e-3 |
| T6 | scalar plus tensor at Courant 0.25, 0.125, 0.0625 to t = 4: ratio of rms differences of the per-mode tensor coefficients between 10 and 22 (order 3.3 to 4.5) | below 6 (a source at the wrong stage time, a first-order splitting) |
| T7 | run to t = 3 against the same run continued from the restart file of cycle 30: every dump, `.modes`, `.tmodes` after it and the tails of `.sf.hst`, `.sf.con.hst`, `.sf.tens.hst` byte-identical | a differing byte |
| T8 | quadratic deck, 64^3 with nmax2 = 256, scalar plus tensor to t = 8.44: per shell with |n|^2 <= 64 the mesh ratio Delta[h^TT]/Delta[R^NR] over the same ratio of the realisation's linear amplitudes within 1 per cent; the linear ratio 4|W h|^2/|W R|^2 of the lockstep over 16 eps1 at crossing between 0.975 and 0.99 | mesh over linear off by more than 5 per cent at |n|^2 <= 64 |
| T9 | inflection deck with both sectors to t = 10.43: runs to the end without the guard; tensor e (shells) below 1e-2 at the end; rms(phi_B - phi_A)/rms(delta phi_A) below 1e-3 against the scalar-only twin | a stop, a tensor amplitude off by more than 5 per cent, a scalar field moved by more than 1e-2 |
| T10 | tensor only: mesh <gtTF_ij gtTF_ij> of `.sf.tens.hst` against the realisation's own sum (column 5): within 1e-4 in `lattice` and within 1e-2 in `shells` at every record after t = 1; realisation against expectation within 3 sampling standard deviations (sd from the weights, 2 sum w^2) | mesh over realisation off by a factor (2, 4: a missing hemisphere or eps:eps factor) |
| G (lapse) | tensor only, `lattice`, with `lapse_harmonic = 0.05` (alpha_b grows to about 1.2 by t = 2): e <= 1e-5 at every dump | e of the order of alpha_b - 1 (the kick or the lockstep without the lapse) |
| L (levels) | scalar plus tensor, `lattice`, at `noise_level = 1` and at level 2 (`noise_mode_eq = mesh`), t = 2: both run; e below 1e-3 (the box-mean background differs from the mesh at second order; the scalar adds second-order TT terms) | a stop; e above 1e-2 |
| B (MeshBlocks) | tensor only, 32^3 in one MeshBlock against eight of 16^3: gt_ij and At_ij of the t = 0 dump identical bits, at t = 2 equal within 1e-12 of their rms | a difference at t = 0 (synthesis or Gam^i depending on the division) |
| R (regression) | option absent: the 75 items of `analysis/release/regress_v04.py` against `.work/build_cpu_v10` identical; the scalar-field cases of `scalar3/r1_regress.py` and the level-2 deck identical | any differing byte |
| K (card) | card against processor on the same decks (queue entry): tensor coefficients equal within 1e-9 relative (rms), constraint records within 1e-6 relative; scale-0 dump equals the scalar-only dump on the card bit for bit | differences above 1e-6 in the coefficients |

## Entry 3 (05:47): first outcomes (M, U) and the prediction of the card check

**M, mode files** (runs core-20261201-133130-931d084 and, with phase-invariant checks,
core-20261201-133625-7e352d2). Held: exact de Sitter reproduced to 2.5e-11; |h| of the
first shell 1.3432e-5 against sqrt 2 H*/Mpl = 1.3417e-5 (0.11 per cent); kstart 100 or
400 instead of 200 moves |h| by 7.0e-7 and 2.2e-7; quadratic case r/(16 eps1 at
crossing) = 0.9828 to 0.9836 (predicted 0.975 to 0.99) and P_t at the end = 0.9936 to
0.9939 of 2 H^2/pi^2 at crossing; inflection case P_t = 0.989 to 0.996 of it (r there is
1e-5 of 16 eps1 because the scalar grows after crossing). **Two things failed as first
written:** (1) the first run compared my de Sitter closed form and Track E's files
without regard to the phase of the mode function and measured sqrt 2 and 1.95: a mode
function is defined up to a constant phase per shell (my closed form lacked the factor i
of the start convention; Track E's start has another phase, 2.62 to 2.69 rad in the
quadratic case). Redone on |h| and h'/h. (2) Against Track E's committed files: quadratic
case |h| within 2.6e-7 and h'/h within 6.2e-7 (prediction 1e-6 held); inflection case
8.2e-6 and 3.3e-5: the prediction 1e-6 FAILED there (not above the refutation bound
1e-4). Cause not established by a run; the two references start the inflection modes
differently [JUDGEMENT: mine at the Bunch-Davies time N0 of the deck, where k/(aH) is 20
to 160, as the scalar file of this repository does; Track E's at k/(aH) = 200, which
lies before N0]. The difference is three orders below the sampling error of any shell.

**U, extraction on analytic fields** (run core-20261201-133623-bba6f13, figure
`fig_unit.png` looked at: recovered amplitudes scatter between 1e-17 and 2e-14, the TT
spectrum lies on the input points, the remainder above it). Held: polarisation
identities at most 2.9e-15 over 548958 modes and four stencils; TT amplitudes recovered
to 2.9e-15, also under a field without TT part (3.0e-15); that field's TT power 1.2e-32
of its total; sum rules 2.2e-16; shell spectrum 1.4e-15. **Failed:** "remainder of a
pure TT field below 1e-24 of the total": measured 2.4e-16. The remainder is formed as
total minus TT, a difference of two equal numbers, so it carries their rounding (1e-16),
not its square; my prediction ignored that. The interface text says "to rounding".

**Prediction K (card check, one queue entry `core-nt-card`, list `analysis/
noise_tensor/card.list`, executables of `scratch/core/exe/core_noise-tensor/`, at most
0.6 card-hours).**
- K1 (`k1_la32` against processor run `c_la25` of the run battery): TT coefficients of gt
  per dump equal within 1e-9 rms relative; mesh against lockstep on the card e <= 1e-5;
  records <|H|/[H]> and <|M|/[M]> within 1e-6 relative after t = 0.5. Refuted by 1e-6 in
  the coefficients. [The constraint records of a tensor-only run are second order, 1e-10
  of [H]; their relative agreement may be worse than 1e-6 from rounding alone: if so it
  is reported as such.]
- K2 (`k2_sc32` against `k2_s032`): every file of the scalar field byte-identical on the
  card (the option with scale 0 against the option absent).
- K3 (`k3_sr128`, quadratic deck at 128^3, nmax2 = 1024, both sectors, t = 8.44): mesh
  ratio Delta[h^TT]/Delta[R^NR] over the realisation's linear ratio within 1 per cent
  for |n|^2 <= 256; lockstep ratio over 16 eps1 at crossing between 0.975 and 0.99;
  tensor mesh against lockstep (shells) below 1e-2 at the end, below 2e-4 for |n|^2 <=
  256. Refuted by 5 per cent in the low shells.
- K4 (`k4_usr128` against its scalar-only twin `k4_usr128s`, t = 10.43): both run to the
  end; tensor e below 1e-2; phi with tensors against without below 1e-3 of the rms of
  delta phi; <|H|/[H]> and <|M|/[M]> within a factor 1.5 of the twin after t = 0.5; cost
  of the tensor sector: zone-cycles per second lower by at most a factor 1.6 (five more
  synthesised fields beside six). Refuted by a stop, or a scalar field moved by 1e-2.

## Entry 4 (06:20): prediction of the floor test F (before it runs)

The run battery (core-20261201-133628-edb953a, read in entry 5) gave for the tensor-only
`lattice` runs e = 2.3e-5 at Courant 0.25 and a ratio of 4.09 to Courant 0.125 at the
end, where I had predicted a fall by 8 to 24. Two readings: (a) a term of second order
in the step in the tensor path; (b) a fourth-order term of 1.9e-5 on a floor of about
4.5e-6 that does not depend on the step, the nonlinear terms of the tensor field (h of
7e-6 rms at the end), which give e(0.25)/e(0.125) = (C + a)/(C + a/16) = 4.1 for a =
4.15 C. Test F separates them: the same two runs with `noise_tensor_scale = 1e-3`
(nonlinear terms a thousand times smaller relative to the field). Prediction for (b): at
scale 1e-3 the ratio at the end lies between 12 and 20, e(0.125) falls below 3e-6 and
e(0.25) stays between 1.3e-5 and 2.3e-5. Refuted, and reading (a) stands, if the ratio
stays below 6.

## Entry 5 (06:35): outcomes of the run battery, the regression and the floor test

Runs: core-20261201-133628-edb953a (T0b to T10, G, L, B; 27 runs of the processor build
`.work/build_cpu_nt`, source of commit 01202bb), core-20261201-134705-01202bb (R, 75
items), core-20261201-135519-fe2061b, core-20261201-140040-f9e5cf1,
core-20261201-140129-8fa2dbc (R2, scalar-field decks), core-20261201-141852-08d810e (F).
Figures looked at (copies in `analysis/noise_tensor/fig/`): `fig_t2_linear`,
`fig_t3_constraints`, `fig_t8_ratio`, `fig_t9_usr`, `fig_t10_variance`, `fig_floor`,
`fig_unit`. The `held` words of `summary.json` of the battery are those of the script as
it ran; four of them were wrong for reasons of the script, named below, and the script
is corrected (commit of this entry).

| Test | Outcome |
|---|---|
| R | HELD. 75 of 75 items identical to `core-v0.10`; 180 files of ten scalar-field decks and four continued runs identical. Two driver faults on the way (a second restart block appended to `noise_ms` and `noise_power`, no mode file for `noise_ms`): both executables stopped alike, driver corrected, reruns identical. `flrw_dust_field` not run (needs a particle file) |
| T0b | HELD: 16 of 16 files identical. (The script said "not held": it asked for more than 20 files.) |
| T1 | At_ij 3.4e-15 and T^h_ij 2.5e-15 of their rms: HELD. gt_ij: 5.0e-10 of the rms of h: the prediction 1e-11 FAILED as written; the difference is 4.4e-16 absolute, two units of rounding of a number near one, which my prediction ignored |
| T2 | `shells`: e = 2.9e-4 at the end, 7.6e-6 for |n|^2 <= 16; lockstep against SciPy 1.6e-4 at most, falling by 15.98: HELD. `lattice`: e at most 2.3e-5 (first dump) and 2.5e-6 from t = 2.5 on; **predictions "at most 1e-5" and "falls by 8 to 24 at the end" FAILED**: the end values of the two steps are 2.53e-6 and 6.19e-7, a ratio of 4.09 (14 to 17 while the modes enter, t <= 2). See F |
| F | Reading (b) of entry 4 HELD, reading (a) refuted: at scale 1e-3 the end values are 2.48e-6 and 1.84e-7, ratio 13.5 (predicted 12 to 20; below 6 would have meant a second-order term of the scheme). At scale 1 the half-step run ends on 6.2e-7: a part of about 5e-7 that does not fall with the step and vanishes with the amplitude, the second-order terms of the tensor field itself. The absolute numbers I wrote into entry 4 (e(0.25) between 1.3e-5 and 2.3e-5 at the end) were the maximum over time, not the end value: FAILED as written (the script says "not held" for that reason). Before F ran, T6 was already a run in which reading (a) could have failed (16.09) |
| T3 | Read on the eight dumps taken at equal times in all runs (the ninth, t = 4, is taken one step later in the long run than in the runs cut at t = 4; the script compared them and gave 1.6e-7, 3 per cent and 0.011 there: script fault). Odd M_i with the stencil vector: 3.9e-11 at t = 0, then 6e-10 to 1.5e-8 of rms(At)/dx: the prediction "below 1e-9" FAILED as written. With the continuum vector 1.5e-6 rising to 1e-2 at the same times, so the stencil vector removes the first-order residual by 3 to 7 orders; what remains grows while At decays [JUDGEMENT: rounding of the background terms of M_i, of order a^2; not established by a run]. Odd H against the stencil term: 6.3e-4 at t = 1, 1.9e-5 to 1.2e-6 later: HELD from t = 1 on; at t = 0 and 0.5 the odd H is 7e-14 and 1.6e-12 and differs by 3.6e-14, rounding. Even parts at half amplitude: H 0.248 to 0.251, M 0.2500 to 0.2503: HELD |
| T4 | HELD: 1.3e-15, 6.2e-16, 1.9e-16 |
| T5 | HELD: t = 0 fields, scalar noise fields at 7 dumps and `.modes` records identical bits; phi moved by 3.7e-7, R^NR by 9.4e-7. Even part of phi 2.5e-8 of the rms of the perturbation: the prediction "below 1e-8" FAILED by a factor 2.5 [JUDGEMENT: the perturbation of phi is itself 3e-7 of phi, so the tensor's second-order effect on the mean field shows] |
| T6 | HELD: 16.09, order 4.01 |
| T7 | HELD: 15 of 15 files identical after the restart |
| T8 | HELD on 32^3 (the 64^3 processor run was dropped: 3 s per cycle at 32^3 on one core): mesh over linear ratio within 1.8e-6 for |n|^2 <= 16, 4e-4 for all shells; r of the lockstep 0.9828 to 0.9836 of 16 eps1 at crossing. The 128^3 member is in the card check |
| T9 | Ran to t = 10.43 (the script asked for a dump after 10.4; the last is at 10.0); tensor e 2.9e-4; phi moved by 1.4e-6: HELD. The constraint records against the scalar-only twin: <|M|/[M]> up to 2.05 times (t < 1.5), <|H|/[H]> up to 7.8 times (t = 5 to 8, at 1e-12 to 1e-13). Track E's criterion of a factor 1.5 (TESTS T9 c) does NOT hold on this deck. The H part is the first-order term of the diagnostic that T3 measured; the M part is second order (T3: even, quarter at half amplitude) with tensor and scalar amplitudes comparable early (r = 0.18) [JUDGEMENT for the size of the M factor] |
| T10 | HELD: mesh over realisation 1 - 6e-6 to 1 + 9e-7 (`lattice`), up to 1 + 1.8e-4 (`shells`); z = 0.84; P_t of the recorded shells 1.81e-11 to 1.73e-11 |
| G | e at most 3.8e-5 with alpha_b up to 1.62: not of the order alpha_b - 1, so the lapse enters as derived; the bound 1e-5 FAILED as in T2 (same first-dump value) |
| L | HELD: 2.8e-5 at levels 1 and 2 |
| B | HELD: identical bits, also at t = 2 |
| K | pending: queue entry q0136 (`core-nt-card`), waiting behind other owners' entries since 05:47 |

What Track E's SPEC and TESTS get from this (posted): (1) SPEC 6.3 [TO VERIFY] confirmed
by reading and by T2/T3; (2) T9 (c) does not hold as written, with the reason; (3) T2 (a)
with `shells` gives 2.9e-4 on 32^3 at k dx = pi/2 at the top shell, as its own estimate
says, so its bound 1e-4 holds only against the lattice reference; (4) the two mode files
differ by a phase per shell and, in the inflection case, by 3e-5 in h'/h.

Not done in this session: the card check (queued); MPI and refined-mesh stops are not
exercised by a run; options listed in section 9 of the interface text.

## Handoff (for a session with no memory)

- Branch `core/noise-tensor` in `wt/core-s7`, pushed. Executables:
  `scratch/core/exe/core_noise-tensor/{athena_gpu,athena_cpu}` with COMMIT, SHA256SUMS,
  READY, examples.
- Card check q0136: when `harness/bin/nrpic-queue show q0136` gives a run id, close it
  (`harness/bin/nrpic-run finish <id>`), then
  `harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "noise-tensor K: card check read" --launcher local --cores 2 -- python3 tracks/core/analysis/noise_tensor/t_card.py '$NRPIC_RUN_DIR' --card /data/haiyangw/nrpic/scratch/core/<id> --cpu /data/haiyangw/nrpic/scratch/core/core-20261201-133628-edb953a`
  and judge K1 to K4 of entry 3 (look at `fig_t8_ratio_128`, `fig_t9_usr_128`). If it was
  preempted: `harness/bin/nrpic-queue retry q0136`.
- Merge into `core/nrpic`: the lines touched in shared files are listed in
  `tracks/core/interfaces/CHANGELOG-v0.11-draft.md`.

## Entry 6 (06:36): prediction of test I (TT reading of a scalar-only run)

Requirement (f): the reader on a run without tensor sources. Data: the dumps of the
scalar-only run `a0` and of its twin with tensors `eB` of core-20261201-133628-edb953a
(32^3, t = 0 to 6). Measured: `sf_tensor.tt_power` of gt_ij - delta_ij with the stencil
vector and with the continuum vector. Prediction: (1) scalar only, stencil vector: the
TT share of the power of gt_ij - delta_ij is below 1e-8 at every dump after t = 1 (the
scalar source is longitudinal for that vector at first order; what remains is second
order, the square of an amplitude of 1e-5); (2) with the continuum vector the share is
larger, between 1e-9 and 1e-3, carried by the top shells (first-order leakage of the
difference between the two vectors); (3) the TT spectrum of the run with tensors exceeds
that of the scalar-only run by more than 1e6 in every shell up to |n| = 8. Refuted by a
scalar-only TT share above 1e-6 with the stencil vector (a reader that leaks, or a scalar
source that is not longitudinal).

## Entry 7 (06:40): outcome of test I

Run core-20261201-143333-24eee53 (figure `fig_induced.png` looked at: with tensor
sources the TT spectrum of gt_ij - delta_ij is flat near 2e-11; the scalar-only total is
near 1e-13; the scalar-only TT part is 5e-25 at the low shells and rises to 1e-21 at the
top shells, the two vectors differing only there). (1) HELD: scalar only, stencil vector,
TT share 2.5e-12 at t = 1 rising to 1.19e-9 at t = 6. (2) FAILED in part: with the
continuum vector the share is 2.5e-12 to 2.4e-9, above the stencil value by at most a
factor 3 and below my lower bound 1e-9 before t = 4: the first-order leakage of the
difference between the vectors is far smaller than I assumed. (3) HELD: the TT spectrum
with tensor sources exceeds the scalar-only one by at least 4.4e9 in every shell. Also
measured: the scalar anisotropic power of gt is 1.6e-13 against 4.6e-11 of the tensor
part (T10), a factor 280; the TT share of At_ij in the scalar-only run reaches 9.4e-6 at
t = 6, when the first-order scalar part of At has decayed. Whether the scalar-only TT
part (5e-25 at low shells) is the scalar-induced tensor field of this gauge or a
discretisation effect is NOT established: it needs the amplitude pair and the resolution
pair Track E's audit names (the share must scale with the square of the scalar amplitude
and not with dx).
