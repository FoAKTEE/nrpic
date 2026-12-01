# Journal of the source item "several scalar fields with their stochastic sources"

Branch `core/multi-field` (worktree `wt/core-s8`), on top of the tensor candidate
(`origin/core/noise-tensor`, source frozen at 01202bb7). Batch 49, 2026-12-01. Decisions
0058 (F7, F12), 0061 item 4. Specification of Track E:
`track/E-stoch-inf:tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md` (read; its Python
reference `twofield_ref.py` is not imported anywhere here). Labels: [VERIFIED] by reading
at the locator or by a registered run; [BACKGROUND]; [JUDGEMENT]; [TO VERIFY].

## Entry 1 (09:20 PST): derivation, before any source is written

Units and conventions of `scalar_field.hpp`: G = c = 1, signature -+++, K = -nabla_mu
n^mu (K = -3H), Pi = n^mu d_mu phi. A prime is the derivative with respect to the proper
time tau of the background. Field indices I, J = 1..n; quantum modes alpha, beta = 1..n.

### 1.1 Fields and matter

n fields phi_I, flat field-space metric, potential V(phi_1..phi_n), V_I = dV/dphi_I,
V_IJ the second derivatives. From the action -(1/2) sum_I g^mn d_m phi_I d_n phi_I - V:

    d_t phi_I = beta^i d_i phi_I + alpha Pi_I
    d_t Pi_I  = beta^i d_i Pi_I + alpha (D^i D_i phi_I + K Pi_I - V_I) + gamma^ij d_i alpha d_j phi_I
    E    = sum_I (Pi_I^2/2 + gamma^ij d_i phi_I d_j phi_I/2) + V
    S_i  = -sum_I Pi_I d_i phi_I
    S_ij = sum_I d_i phi_I d_j phi_I + gamma_ij (sum_I (Pi_I^2 - gamma^kl d_k phi_I d_l phi_I)/2 - V)

(each field enters T_munu additively except through V; the single-field lines of
`scalar_field.hpp` 15-22 summed over I). Background (alpha = 1):

    phi_I' = Pi_I,  Pi_I' = -3 H Pi_I - V_I,  H^2 = (8 pi/3)(P2/2 + V),  H' = -4 pi P2,
    P2 = sum_I Pi_I^2,  eps1 = -H'/H^2 = 4 pi P2/H^2,
    eps2 = -dln eps1/dN = 6 + 2 sum_I V_I Pi_I/(H P2) - 2 eps1.

For n = 1 eps1 and eps2 are those of `scalar_field_noise.cpp` lines 566-567.

### 1.2 Linear mode equations in the flat gauge

Flat gauge: ds^2 = -(1 + 2A) dt^2 + 2 a d_i B dx^i dt + a^2 delta_ij dx^i dx^j, Q_I the
field perturbation. With X = (k^2/a) B in the sign in which the perturbed field equation
reads (linearising the d_t Pi_I line above with delta alpha = A, delta K = -3 H A... or the
standard result [BACKGROUND])

    Q_I'' + 3 H Q_I' + (k^2/a^2) Q_I + sum_J V_IJ Q_J = -2 V_I A + Pi_I (A' + X),

the constraints are: momentum H A = 4 pi sum_J Pi_J Q_J; Hamiltonian 3 H^2 A + H X =
-4 pi sum_J (Pi_J Q_J' - Pi_J^2 A + V_J Q_J). Then A' = (4 pi/H) sum (Pi_J' Q_J + Pi_J Q_J')
- (H'/H) A and the terms in Q_J' cancel in A' + X:

    A' + X = (4 pi/H) sum_J (Pi_J' - V_J) Q_J - 2 (H'/H) A - 3 H A
           = -(8 pi/H) sum_J V_J Q_J - 6 H A - 2 (H'/H) A        (Pi_J' - V_J = -3 H Pi_J - 2 V_J)

so that the right-hand side is -sum_J (M_IJ - V_IJ) Q_J with

    M_IJ = V_IJ + 8 pi [ 3 Pi_I Pi_J + (V_I Pi_J + Pi_I V_J)/H + (H'/H^2) Pi_I Pi_J ]
         = V_IJ - (8 pi/a^3) d/dtau (a^3 Pi_I Pi_J/H),
    Q_I'' + 3 H Q_I' + (k^2/a^2) Q_I + sum_J M_IJ Q_J = 0.

M is symmetric. Compared with Track E's SPEC section 2 after writing this: the same matrix
(its bracket expands to mine with dPi_I = -3 H Pi_I - V_I). In the code the matrix is
evaluated as M_IJ = V_IJ + 8 pi [(3 - eps1) Pi_I Pi_J + (V_I Pi_J + Pi_I V_J)/H].

Quantisation: Q_I(k) = sum_alpha u_I^alpha(t) a_k^alpha + h.c., n independent operators,
one complex unit Gaussian a_n^alpha per wave vector of the hemisphere and per alpha, the
mode matrix u_I^alpha per shell |n|^2: 4 n^2 real lockstep data per shell (the release:
4). Wronskian a^3 sum_I (u_I^alpha u_I^beta'* - u_I^alpha' u_I^beta*) = i delta^alpha beta,
conserved because M is symmetric (a test of the lockstep integrator).

Bunch-Davies start (k >> a H, k^2/a^2 >> |M|): u_I^alpha = delta_I^alpha
exp(-i k tau_c)/(a sqrt(2k)), u' = (-i k/a - H) u (tau_c the conformal time); the mode
file holds the values at the start of the run from an integration that began there
(my writer: `python/nrpic/sf_multi.py`).

Single field: Q = f R with f = Pi/H; f'/f = -eps2 H/2 (from dlnPi/dN = -eps2/2 - eps1
and dlnH/dN = -eps1), so Q'' + 3HQ' + ... = f [R'' + (3 - eps2) H R' + (k/a)^2 R] + (f'' +
3 H f' + M f) R, and the last bracket vanishes (f is the k = 0 solution: Q = Pi/H solves
the equation because a time shift of the background does): the release's mode equation.

### 1.3 The noise of each field and momentum; the sources

Coarse-grained field Q_I^> = sum_alpha W u_I^alpha a^alpha with the window W(k_sigma/k),
k_sigma = sigma a H, of the release. Applying the mode operator,

    (W u)'' + 3 H (W u)' + (k^2/a^2 + M)(W u) = u W'' + (2 u' + 3 H u) W' =: S_I^alpha

so the second-order equation of Q_I^> has the source sum_alpha S_I^alpha a^alpha. Written
as noises of the field and of the momentum, xi_phi,I = W' sum_alpha u_I^alpha a^alpha and
xi_pi,I = W' sum_alpha u_I^alpha' a^alpha, S = xi_phi' + 3 H xi_phi + xi_pi. Per wave
vector the covariances are

    <xi_phi,I xi_phi,J*> = W'^2 sum_alpha u_I^alpha u_J^alpha*,
    <xi_phi,I xi_pi,J*>  = W'^2 sum_alpha u_I^alpha u_J^alpha'*,
    <xi_pi,I xi_pi,J*>   = W'^2 sum_alpha u_I^alpha' u_J^alpha'*,
    C_IJ = <S_I S_J*> = sum_alpha S_I^alpha S_J^alpha*:

off-diagonal whenever the mode matrix is, that is whenever M couples the fields. The
draws are therefore per quantum mode alpha and contracted with the mode matrix; frozen
draws keep the coherence in time as in the release. The n = 1 source is f S_R with
S_R = R W'' + [2R' + (3 - eps2) H R] W' (2 f' + 3 H f = (3 - eps2) H f): the release's.

### 1.4 The kicks of the mesh variables (derived, then compared with E's section 0 item 4)

The mesh runs in its own gauge (geodesic slicing in Track E's decks). Claim: the kick
(delta phi_I = 0, delta Pi_I = s_I, delta chi = 0, delta gt_ij = 0) with delta K and delta
At_ij from the linearised constraints is, in gauge-invariant terms, delta Q_I = 0 and
delta Q_I' = s_I. Proof: Q_I = delta phi_I + (Pi_I/H) psi with psi the curvature
perturbation of the slice (from chi and the longitudinal part of gt_ij, both not kicked);
with delta alpha = 0, (delta phi_I)' = delta Pi_I, and psi' = 4 pi sum_J Pi_J delta phi_J
(momentum constraint with delta alpha = 0), which the kick does not change. So
delta(Q_I') = delta Pi_I = s_I. Hence

    d_t Pi_I += alpha_b I_I,   I_I(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_alpha S_I^alpha a_n^alpha e^(i k.(x - x0)) ].

Constraints at first order at the instant of a kick (phi, chi, gt_ij unchanged):
Hamiltonian (4/3) K delta K - 16 pi sum_I Pi_I delta Pi_I = 0 with K = -3H gives
delta K = -(4 pi/H) sum_I Pi_I delta Pi_I; momentum d^j delta At_ij = (2/3) d_i delta K
(delta S_i = 0) gives the longitudinal trace-free delta At_ij = delta K (kh_i kh_j -
delta_ij/3). With J(x) = sum_I Pi_b,I I_I(x) and T^J_ij its field with the factor
qh_i qh_j/qh^2 (the wave vector of the first difference, as in the release):

    d_t Khat  += -(4 pi alpha_b/H) J,
    d_t At_ij += (4 pi alpha_b/H) (delta_ij J/3 - T^J_ij).

For n = 1, J = Pi_b (Pi_b/H) I_R and (4 pi/H) Pi_b^2/H = eps1: the release's kicks. Same
as E's item 4 (sum_I Pi_b,I T_I,ij = T^J_ij because the projector is linear). A field
with Pi_b,I = 0 gives no metric kick at first order. The tensor sector adds
-(1/2) alpha_b T^h_ij to d_t At_ij as before; it needs only (alpha_b, H, a, eps1, eps2),
which exist for n fields (1.1).

Synthesised fields: n + 6 (I_1..I_n, J, T^J_xx, xy, xz, yy, yz) against 6 of the release.

### 1.5 The initial slice for n fields (id = stochastic)

As the release (`scalar_field_slice.cpp` header): the hypersurface of the longitudinal
gauge at t*, gt_ij = delta_ij, At_ij = 0, alpha = 1, chi = chi_b (1 - (p/2) Psi). Per mode,
A_I = W Q_I, B_I = (W Q_I)'. In the longitudinal gauge (Phi = Psi):

    delta phi_I = A_I - (Pi_I/H) Psi
    delta K     = 12 pi sum_I Pi_I delta phi_I                 (momentum constraint)
    delta Pi_I  = (delta phi_I)' - Psi Pi_I,  Psi' = 4 pi sum_J Pi_J delta phi_J - H Psi
                = B_I - (Pi_I'/H + eps1 Pi_I) Psi - (4 pi Pi_I/H) sum_J Pi_J delta phi_J
    Hamiltonian: -4 (k^2/a^2) Psi - 16 pi [sum_I (Pi_I delta Pi_I + V_I delta phi_I) + 3 H sum_I Pi_I delta phi_I] = 0.

Inserting the first three lines into the bracket, Psi drops out of it:

    bracket = sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I],
    Psi = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I],   Pi_I' = -3 H Pi_I - V_I.

n = 1 check: A = f R^>, B = f' R^> + f R^>' gives bracket = (Pi^2/H) R^>' and
Psi = -eps1 H a^2 R^>'/k^2, delta Pi = f B_R - Pi (eps1 + eps2/2)(A_R - Psi): the release.

**Difference from E's SPEC section 4.** The spec says to use "the adiabatic combination
R = H sum Pi_I Q_I/sum Pi^2 for the metric". With R so defined,
R' = (H/P2) bracket + (2H/P2) sum_I (Pi'_perp)_I Q_I, Pi'_perp the part of Pi' orthogonal
to Pi: the potential -eps1 H a^2 R'/k^2 equals my Psi only on a straight trajectory. On a
turning one the adiabatic formula leaves a first-order Hamiltonian residual proportional
to the turn rate times the entropy perturbation. I go on from my line (Psi from the
comoving density, the bracket above) and tell E. The constraint test decides: with my
Psi the first-order residual is rounding with `slice_k2 = stencil` for any background.

### 1.6 What is implemented, and the reduction for n = 1

`<scalar_field> nfields` absent or 1: the code path of the tensor candidate, untouched
(the R variables, its mode file, its outputs): bytes. `nfields >= 2` (at most 4): the Q
path of this entry in new functions (`scalar_field_multi.cpp`), reached by small hooks.
The reduction of the Q path to the release for one field is analytic (1.2-1.5) and is
tested numerically by a two-field run whose second field has zero background, zero
potential and zero mode scale against the single-field run (agreement at the truncation
error of the lockstep integrator, not bits: Q and R obey different equations).

Potential: V = sum_I V_I(phi_I) + V_int, V_I any existing kind (table included);
`v_int = none | bilinear | biquadratic`: sum_{I<J} g_IJ phi_I phi_J and sum_{I<J}
(g_IJ/2) phi_I^2 phi_J^2, in one inline function with a kind switch so that further ones
are one more case.

Draws: quantum mode alpha = 1 on degree of freedom 0 (the release's scalar draws,
unchanged), alpha >= 2 on 1 + alpha (3, 4, 5): clear of the tensor polarisations 1 and 2.
Stops with a message: several MPI ranks (as now), refined mesh, non-periodic box,
`noise = power`, `noise_mode_eq = mesh` / `noise_level = 2`, `noise_background_eq =
evolved`, `id = plane`.

## Entry 2 (09:40): source written; predictions before any test is read

Source: new file `athenak/src/scalar_field/scalar_field_multi.cpp`; hooks of one to six
lines in `scalar_field.cpp` (constructor, `CalcRHS_`, `AssembleSources`),
`scalar_field_noise.cpp` (`NoiseInit` four places, `NoiseSetup`, `NoiseDrawAlpha`,
`NoiseBackground`, `NoiseModeRHS`, `NoiseSynthesize`, `Kick`, `NoiseWriteState`),
`scalar_field_slice.cpp` (`InitialSlice`), `scalar_field_io.cpp` (`WriteHistory`: the
line end written separately), `scalar_field_diag.cpp` (`DumpIsExtended`,
`WriteDumpExtended`), `pgen/nrpic/scalar_field_tests.cpp` (one line),
`utils/rng_mesh.hpp` (`StochasticFieldDof`), `CMakeLists.txt`. Python:
`python/nrpic/sf_multi.py` (my own background, mode matrices, exact de Sitter functions,
lattice response), `rng.py` (`stochastic_field_dof`). Cases:
`tracks/core/analysis/multi_field/make_cases.py`.

A smoke run (unregistered, 13 cycles of `mf_desitter.athinput`) ran; nothing was judged
from it. One cycle of a 32^3 deck costs 2.6 s on one core of the serial build.

Cross-check already made while generating the cases (no prediction was written for it):
my Bunch-Davies integration of the inflaton column of the two-field equations on the
slow-roll background agrees with the release's mode file (`sr_stochastic_modes.txt`,
written by `sf_inflation.py`) in amplitude within 1.0e-4 over the shells and in u'/u
within 8.0e-4 absolute, and the amplitude factor is 1.89237e-6 = H*/sqrt(8 pi): two
independent integrations, the mass term M_11 against the (3 - eps2) form.

Predictions (each test is a registered run; figures are looked at before a number is
used). "Refuted by" names what would falsify.

- **T0 bytes (requirement a; E's M0, core's N0).** The 75 items of
  `analysis/release/regress_v04.py`: outputs of `.work/build_cpu_mf` identical to those
  of the tensor candidate `scratch/core/exe/core_noise-tensor/athena_cpu`; the scalar
  decks `sr_stochastic`, `usr_stochastic`, `sr_stochastic_tensor`, `noise_ms`,
  `noise_power`, `kg_wave`, `flrw_slowroll` (short runs): every output file identical;
  `scalar_field/nfields=1` on the command line: identical output files. Refuted by one
  differing byte.
- **T1 wave (field equations per field).** `kg_wave.athinput` with `nfields = 2`,
  `mass_2 = 3`, `amp_2 = 0.5`, test fields in flat space: each field against its exact
  travelling wave at t = 1; errors fall by 2^6 = 64 (within 40 to 80) from 16^3 to 32^3 at
  a fixed small step (sixth-order stencil, nghost = 4); field 1 of the two-field run
  equals the single-field run to 1e-13 relative. Refuted by an order below 5 or a field-2
  error above that of field 1 by more than 10.
- **T2 two free fields in de Sitter space (exact).** `mf_desitter.athinput`, 32^3, t = 4.5.
  (a) lockstep mode functions against the exact Hankel functions at every dump: at most
  5e-4 relative (rk4 at the mesh step; the top shell |n| = 6 has k dt = 0.29 at the
  start). (b) the mesh amplitude of every wave vector against my lattice response
  (SciPy, k^2 of the mesh operator, continuum source) contracted with the draws: rms over
  the modes at most 5e-4 of the rms amplitude at every dump. (c) per-shell power, mesh
  over the realisation's own continuum field W u a: within 1e-3 for |n| <= 3 and 5e-3 at
  every shell at the dumps with t >= ln|n| + 2 (E's M2). (d) cross-correlation of the two
  mesh fields per shell: |r| < 3/sqrt(count) for at least 95 per cent of the shells with
  count >= 12 (E's M3 asks 99 per cent; with 31 shells one outlier is 3 per cent).
  (e) the fields J, T^J_ij of the dump are zero in every cell (Pi_b = 0: no metric kick).
  Refuted by: (d) a correlation of order one (shared draws), (b) above 5e-3.
- **T3 coupling (bilinear, exact and independently integrated).** The same deck with
  masses 0.3, 0.6 and g12 = 0.15. (a) lockstep against U = O V O^T (exact) at most 5e-4;
  my SciPy integration of the coupled 2 x 2 system from the same start values agrees
  with the exact form to 1e-8. (b) mesh against the lattice response at most 5e-4.
  (c) the cross-correlation per shell is not zero: predicted from the mode matrix,
  rho = Re sum_alpha u_1 u_2*/sqrt(...), negative (g > 0 lowers the mass of the
  antisymmetric combination) and growing in size to more than 0.1 by t = 4.5 for the
  first shells; the mesh cross power sum_n phi_1 phi_2* agrees with the realisation's own
  within 5e-3 of sqrt(P_1 P_2). Refuted by a mesh correlation compatible with zero where
  rho is not (independent noises per field would give that).
- **T4 spectator beside the inflaton (E's M1 to M3) and the reduction to the release.**
  Runs to t = 5 on 32^3 with nmax2 = 64: A the single-field deck `sr_stochastic` (release
  path); B `mf_spectator` with `noise_mode_scale_2 = 0`; C scale 1; D scale 2.
  Reduction: B against A, rms difference of phi and Pi over the rms of their
  perturbations at most 1e-5 at every dump (Q and R integrate different equations; not
  bits). M1: the rows of u_1^1 in `.modes` and the dumped fields I_1 and J are identical
  bits in B, C, D (draws of field 1 unchanged, no metric kick from field 2); the
  inflaton-sector difference C - B is second order: (D - B)/(C - B) = 4 within 10 per cent
  in rms for phi, Pi, K, chi at t >= 1; E's number rms(C - B)/rms(field) over 10 (rms
  dchi)^2 is reported as measured (I expect it above 1 after several e-folds: the
  spectator's energy acts on K for the whole run). M2: spectator power per shell against
  its own linear field: within 1e-3 for |n| <= 4 and 5e-3 at every shell where
  t >= ln|n| + 2. M3: correlation of phi_1 - <phi_1> with phi_2 per shell: |r| < 3/sqrt(count)
  for at least 95 per cent of the shells with count >= 12.
- **T5 two rolling fields coupled through gravity (`mf_double_quadratic`, the mass matrix
  with its metric term; M_12 = -0.080 H^2 at the start).** Dumps with the metric. The
  gauge-invariant Q_I = dphi_I + (Pi_b,I/H) psi of every wave vector, psi = dchi/(2 chi_b)
  + kh_i kh_j dgt_ij/4, against L^(-3/2) W sum_alpha u_I^alpha a_n^alpha with the lockstep
  matrices of the same dump: rms over the modes at most 1e-2 of the rms amplitude at
  every dump with t >= 1 (stencil against continuum k, and terms of relative order eps
  k^2/(aH)^2 that the flat-gauge reading of a synchronous mesh leaves; I expect about
  3e-3), for each field; my SciPy integration with M_12 set to zero differs from the
  lockstep by more than 3e-2 at late times (the control that the test sees M_12).
  Lockstep against my SciPy integration of the full system: at most 5e-4.
- **T6 constraints (E's M5 and first order).** Same deck. With mode scales +1, -1, 1/2:
  odd parts (X(+1) - X(-1))/2 of H and M_i at t = 0 below 1e-8 of the size of their
  first-order terms (4 H |dK| and (2/3)|grad dK|); with `slice_k2 = continuum` the odd
  part of H at t = 0 is above 1e-5 of it (control); during the run the odd parts stay
  below 1e-5 (truncation of first-order terms is allowed, a first-order error of the
  sources is not); with `noise_kick_k = false` the odd part of H exceeds 1e-2 of 4 H |dK|
  by t = 2 (control). Even parts: rms H and rms M at scale 1/2 are 0.25 of those at scale
  1 within 10 per cent at t >= 0.5 (second order in the amplitude).
- **T7 convergence in the step.** Same deck to t = 2 with cfl 0.25, 0.125, 0.0625: the
  differences of phi_1, phi_2, Pi_1, Pi_2, K between successive steps fall by 16 (order
  4.0 within 0.2). Refuted by an order below 3.5 (a source term evaluated once per step
  would give 1 or 2).
- **T8 restart.** Same deck with the tensor sector on, to t = 1 with a restart file at
  t = 0.5: every output of the continued run from the restart on (dumps, `.modes`,
  `.tmodes`, the three histories) equals the uninterrupted run byte for byte.
- **T9 tensor sector beside two fields (requirement g; core's N2).** Same deck with
  `noise_tensor = true` (tensor start values: sqrt(16 pi) times the mode function of a
  massless third field on this background). (a) scalar mode scale 0: tensor-only on the
  two-field background: mesh <gtTF gtTF> and <At At> over the realisation's linear sums
  (columns 3/5 and 4/6 of `.sf.tens.hst`) within 3e-4 of one at every record (the
  single-field number was 1.8e-4 with `shells`). (b) `.tmodes` of runs with scalar scale
  0 and 1 identical bits; the scalar `.modes` with the tensor on and off identical bits.
  (c) the tensor moves phi_I only at second order: rms difference with and without the
  tensor at most 1e-4 of the rms perturbation of phi_I.
- **Lean dump and window (separate commit, after these).** Stated there.

Amendment to T1 before it ran (09:45): one cycle of 32^3 costs 2.6 s also for a test
field, so the wave test uses 8^3 and 16^3 at the same step (cfl 0.025 and 0.05, dt =
3.125e-3, t = 0.5) on the deck `problems/scalar/mf_wave.athinput`; the prediction stays:
errors fall by 64 (within 40 to 80), field 1 equals the single-field run on 16^3 to 1e-13.
Runs are started with keys that exist in the decks (a fresh start refuses a key the deck
does not hold), hence the new deck and `v_int_g12` in `mf_desitter.athinput`.

## Entry 3 (09:50): lean dump and window, predictions before the build

Lean dump (NEXT_SOURCE item 12; commit 32d93358, source only): `<scalar_field> dump_vars
= name, name, ...` writes exactly the named variables in that order in layout NRSFDMP2;
absent, nothing changes. The universe of names is that of a dump with every option on
(phi, Pi, chi, K, alpha, phi2.., H, Mx, My, Mz, E, gxx..gzz, Axx..Azz, Hmag, Mmag,
MBx..MBz, noise<k>, Thxx..Thyz); an unknown name stops the run at the first dump with
the list of names.

- **L1.** `dump_vars` absent: bytes of the tensor candidate (part of T0: the scalar
  decks and the 75 items, run with the final build). Refuted by one differing byte.
- **L2.** Single field with tensor sources, full dump (all options on, `dump_tensor`)
  against `dump_vars = phi, Pi, chi, K, Axx, noise0, Thxy, Hmag, Mz`: every column of the
  lean dump holds the bytes of the same-named column of the full dump at every dump; the
  file is 9/45 of the data size (9 against 45 variables: 5 + 5 + 12 + 5 + 6 + 5 = 38...
  counted by the test, I predict the ratio of the variable counts); `python/nrpic/
  scalar_field.read_dump` reads it. Two fields: `dump_vars = phi2 Pi2 phi K noise1`
  likewise. Refuted by one differing column.
- **B (builds).** The lean-dump commit does not touch the multi-field path: 12 cycles of
  `mf_desitter` and `mf_double_quadratic` with the executable the tests T1 to T9 ran with
  (built from 7cadfe5, kept as `scratch/core/tmp/mf/athena_cpu_7cadfe5`) and with the
  final build: every output file identical. This carries T1 to T9 over to the final
  build. Refuted by one differing byte.
- **W (window).** NEXT_SOURCE item 13 asks for W = 1/(1 + exp(-2x)) in place of
  (1 + tanh x)/2 only if the bytes of the release stay. Prediction: they do not stay.
  W enters the initial slice (A = W R), so one shell whose two forms differ in one bit
  changes the t = 0 fields of every stochastic deck. Test without touching the source:
  both forms compiled with g++ -O2 at the window arguments of the release decks
  (sharpness 5, shells 1 to 64 at a = 1, and 1 to 1024 over 10 e-folds); if no value
  differed in a bit the change would be free and I would make it. Expected: most values
  differ in the last bits. Then the source keeps the tanh form in all three sectors (the
  new multi-field slice too, so that scalar, tensor and multi-field windows are one
  function), and the item stays open for a release that changes the scalar bytes anyway.

## Entry 4 (09:52): three more tests, predictions before they run

Written while the cases of T1 to T9 run (registered run core-20261201-174305-7cadfe5);
nothing of them is judged yet (a trial reading of T2 and T3 was made to debug the reader;
the registered reading follows and is the one that counts).

- **T10 potentials (requirement c).** Homogeneous test fields in flat space
  (`mf_wave.athinput` with amp = amp_2 = 0, phi0 = 1, phi0_2 = 0.5, masses 5 and 3, 8^3,
  cfl 0.05, t = 2): the fields obey phi_I'' = -dV/dphi_I. Cases: no coupling; `v_int =
  bilinear`, g12 = 4; `v_int = biquadratic`, g12 = 3; field 2 with `potential_2 = table`
  (401 points of V = 9 phi^2/2 on [-2, 2]). Box means of phi_I, Pi_I at t = 2 against my
  SciPy integration (rtol 1e-12): within 1e-6 of the amplitude (rk4 with omega dt = 0.03);
  every cell equals the mean to 1e-13; the table run equals the closed form to 1e-12
  (a cubic Hermite polynomial reproduces a parabola). Refuted by a deviation of the
  coupled cases above 1e-4 (a wrong gradient of V_int would give order one).
- **T11 background of level 1.** `mf_double_quadratic` to t = 1 with `noise_level = 1`
  (box means of every field) against level 0: rms difference of phi_I, Pi_I at most 1e-4
  of the rms perturbation at the dumps (the two backgrounds differ at fourth order in
  the step and at second order in the perturbations). Refuted by a difference of order
  one (a mean of the wrong field).
- **T12 stops (requirement f).** Four starts end with a non-zero exit status and a
  message that names the reason: a non-periodic face; `noise_level = 2`; `noise = power`;
  `id = plane`. Not exercised by a run: a refined mesh (the message exists), several MPI
  ranks (the constructor of the single field stops there; no MPI build was made here).

## Entry 5 (09:55): what the trial readings showed, and three discriminating runs

The reader was run by hand on the finished cases of T2 to T6 while T7 to T9 still ran
(unregistered; the registered reading at the end gives the numbers of record). Four of
my predictions do not hold as written. Before the registered reading, the explanations I
believe and the runs in which each could fail:

1. T4, second order of the inflaton sector: (D - B)/(C - B) is 4.000 for K and chi but
   2.0 to 3.9 for phi and Pi. The differences C - B of phi are about 1e-14 absolute, the
   rounding of a number of order one after a few hundred stages [JUDGEMENT: rounding, not
   a term linear in the spectator]. Discriminating runs: spectator scales 100 and 200
   (the differences grow by 1e4 and 4e4 and leave the rounding; the spectator stays at
   5e-5, perturbative). Prediction: (scale 200 - B)/(scale 100 - B) = 4 within 5 per cent
   for phi, Pi, K, chi at every dump with t >= 0.5. Refuted (ratio near 2) if a part of
   the spectator's sources entered the inflaton sector at first order.
2. T4, M2 at every shell: 7.6e-3 against 5e-3 for the continuum reference on the 32^3
   deck with nmax2 = 64 (k h = pi/2 at the top shell); 1.6e-4 for |n| <= 4 holds
   [JUDGEMENT: the dispersion of the mesh stencil, as for the single field and the tensor
   sector]. Check that could fail: the spectator against my lattice response (k^2 of the
   mesh operator) must agree to 3e-4 at every dump and shell-by-shell power to 1e-3; if
   the stencil is not the cause the 7.6e-3 stays.
3. T6, odd parts during the run: up to 4.6e-5 (H) and 1.3e-4 (M) of the first-order
   terms, peaking at t = 2.5 to 3 and falling after, against my bound 1e-5; without the
   kick of Khat they are 0.15 to 0.49, so the derived sources remove the first-order
   violation by more than three orders. [JUDGEMENT: what remains is the truncation error
   of the first-order evolution on the mesh at k h up to 1.18, common to every stochastic
   deck, not a first-order error of the n-field sources or slice.] Discriminating run:
   the single-field release path on its own deck (`sr_stochastic`, nmax2 = 36, mode scales
   +1 and -1, same mesh and step): the same measure. Prediction: odd H and odd M of the
   single field peak between one third and three times the two-field values, at the same
   time; if the single field stays below 1e-6 the two-field sources have a first-order
   inconsistency of order 1e-4 and I look for it. Card check: the odd parts at 64^3 with
   the same modes fall by about 2^6 (entry on the card check).
   The control `slice_k2 = continuum` gave 1.1e-7 against my "above 1e-5": the slice at
   t = 0 holds the shells |n| = 1 and 2 only (W = 1e-3 at |n| = 2), where (k h)^6/560 is
   1e-7. My estimate took the top shell. The stencil value is 6.1e-9 (H) and 2.3e-9 (M).
4. T6, even parts: rms H at half scale over full scale is 1.00 and rms M 0.27 to 0.50,
   not 0.25. rms H is the uniform time-integration error of the background, the same in
   every run (the release separates it with `con_signed`); rms M is dominated by the odd
   (linear) truncation part of item 3. The test as I wrote it cannot see the second
   order. Corrected test, with a fourth run at scale -1/2: the even parts
   (X(s) + X(-s))/2 of H - <H> and of M_i; prediction: rms at scale 1/2 over rms at scale
   1 = 0.25 within 5 per cent at every dump with t >= 0.5 (for H - <H> where it exceeds
   1e-3 of the first-order term; at t = 0 both hold already: 0.250).

My expectation that E's number for M1 would exceed one is wrong: it is 2e-4 to 1.4e-3,
so E's criterion M1 holds as E wrote it.

## Entry 6 (09:57): card check, predictions before it is queued

One queue entry, priority 2, batch list `tracks/core/analysis/multi_field/card.list`,
card executable of the final build under `scratch/core/exe/core_multi-field/`, 0.4
card-hours asked; disk: `scratch/core/<run id>/` on /data, about 1.5 GB (lean dumps at
64^3 and 128^3, four dumps each; no dump of the metric where it is not read). Read by
`mf_card.py`. Processor numbers quoted here are those of the trial readings of entry 5;
the registered reading replaces them in the interface text.

- **K1** `k1_ds32` (two spectators in de Sitter space, the deck of T2): the reader of T2
  gives on the card what it gives on the processor: mesh against lattice response at
  most 5e-5 (processor 3e-5), lockstep against exact at most 1.2e-4; card against
  processor: rms difference of phi_1, phi_2 at the last dump at most 1e-9 of their rms
  (contraction of products at rounding; a linear field amplifies nothing). Refuted by a
  difference above 1e-6.
- **K2** `k2_dq32t` (two rolling fields with the tensor sector on): Q_I against the
  lockstep within 20 per cent of the processor run `e/tboth` at every dump; phi_I of card
  and processor within 1e-8 of the rms perturbation; the mode matrices of the `.modes`
  record within 1e-12 relative.
- **K3, K4** `k3_dq64`, `k4_dq128` (same deck, shells up to |n|^2 = 256, lean dump of the
  twelve variables the reading needs): Q_I against the lockstep per shell at the last
  dump. For the shells |n| <= 6: at most 2e-5 at 64^3 (the 32^3 value 5e-5 is the
  fourth-order error of the step and the sixth-order one of the stencil; both fall), and
  at 128^3 not above the 64^3 value: the ratio 64^3 over 128^3 lies between 1 (floor of
  the second-order terms, relative size of the perturbation about 1e-6) and 64. All
  shells at 128^3 (k h up to 0.79): at most 5e-4. The lean dump of 128^3 has
  12 x 128^3 x 8 bytes of data (201 MB). This is the kind of E's M8 (per-shell error
  against the linear reference, 64^3 to 128^3) on my deck; E's own M4 deck with the turn
  after the last crossing is E's to run.
- **K5** `k5_dq64p`, `k5_dq64m` (the deck of T6 at 64^3, mode scales +1 and -1, to
  t = 3.5): the odd parts of H and M_i over their first-order terms at t = 2.5 to 3 are
  at least 10 times smaller than on 32^3 (4.6e-5 and 1.3e-4 there): truncation of the
  first-order evolution, which falls with the mesh; a first-order error of the sources
  would not fall. Refuted by a ratio below 3.

## Entry 7 (10:05): two small follow-ups, predictions first

- T12 as run: three of the four stops name their reason; `id = plane` stopped in the
  single field's own check of its ordinary differential equation before the multi-field
  stop was reached, with a message about K'(phi)^2. One line added to the problem
  generator (stop first, with the reason). Prediction for the rerun with the final build:
  exit status not zero and the message "id = plane is a solution of the constraints for
  one field".
- T9 (a) as read (registered run core-20261201-175955-df49c9e): the box variance of
  gtTF agrees with the realisation's linear sum to 6.7e-5, that of At_ij to 7.8e-4 at the
  end, against my bound 3e-4; the difference changes sign at t = 2.35 and settles
  negative [JUDGEMENT: with `shells` the lockstep has the continuum k^2 while the mesh
  has the k^2 of its second difference, 0.5 per cent lower at k h = 1.18; At_ij of a
  mode outside the horizon is proportional to k^2 h, so the top shells carry the
  deficit]. Discriminating run: the same case with `noise_tensor_mode_eq = lattice`.
  Prediction: both ratios within 5e-5 of one at every record after t = 0.2; refuted if
  the At_ij ratio stays near 8e-4 (then the two-field background enters the tensor
  sector wrongly).

## Entry 8 (10:10): outcomes of T1 to T12 (registered readings; figures looked at)

Simulation cases: runs core-20261201-174305-7cadfe5 (23 cases, executable built from
7cadfe5) and core-20261201-175558-5d06426 (15 cases: T10 to T12 and the discriminating
runs of entry 5). Readings: core-20261201-175955-df49c9e (T1, T2, T3, T5, T7, T8, T9) and
core-20261201-180603-fbefb2a (T4, T6, T10, T11, T12); figures `fig_t*.png` in their run
directories, each looked at. All on processors, 32^3 unless said.

| Test | Outcome |
|---|---|
| T1 wave | HELD. Errors 7.7e-4, 8.0e-4 (8^3) and 1.33e-5, 1.35e-5 (16^3): ratios 58.3 and 59.4, orders 5.86 and 5.89; field 1 of the two-field run and the single-field run: identical bits |
| T2 de Sitter | HELD. (a) lockstep against exact at most 1.11e-4; (b) mesh against lattice response at most 2.7e-5 (phi_1), 2.9e-5 (phi_2), 5e-16 at t = 0; (c) shell power against the continuum field within 1.3e-5 for |n| <= 3 and 5.0e-4 at every shell; massless power over (H/2 pi)^2 at |n| = 1: 1.00012 (= 1 + (k/aH)^2); (d) correlation within 3/sqrt(count) at all 22 shells with count >= 12; (e) J and T^J_ij zero in every cell |
| T3 coupling | HELD. (a) lockstep against U = O V O^T at most 1.12e-4, SciPy against exact 7.0e-12; (b) mesh against lattice response at most 3.1e-5; (c) expected correlation -0.51 (|n| = 1) to -0.35 (|n| = 6) at t = 4.5; the mesh cross power equals the realisation's own within 3.1e-4 of sqrt(P_1 P_2); the mesh correlations scatter about the expectation with the count of a shell and are not compatible with zero |
| T4 spectator | Reduction HELD: two fields with the spectator off against the single-field path, at most 5.6e-7 (phi) and 1.7e-6 (Pi) of the rms perturbation. M1 HELD: rows u_1^1, fields I_1 and J identical bits in the three runs; E's number at most 1.4e-3 of its bound (my expectation "above one" FAILED). Second order: as written FAILED for phi and Pi (ratios 2.0 to 3.9 at scales 2/1; differences 1e-14 absolute), HELD for K (3.85 to 4.00) and chi (4.000); the discriminating run HELD: scales 200/100 give 4.0000 for phi, Pi, K, chi at every dump (3.999998 to 4.000009), so the scale-2 numbers were rounding. M2: against the continuum field 1.6e-4 for |n| <= 4 (HELD) and 7.6e-3 at the worst shell (bound 5e-3 FAILED); against the lattice response 5.3e-5 rms and 3.9e-4 at the worst shell: the stencil explanation HELD. M3 HELD (all 46 shells with count >= 12). M7 (added): variance of the mesh spectator over the sum of its linear modes 1.00014 (1054 modes) |
| T5 two rolling fields | HELD, far inside the bound: Q_I of the mesh against the lockstep at most 5.1e-5 (Q_1) and 5.2e-5 (Q_2) at every dump (9e-11 and 2e-11 at t = 0); the field perturbations alone differ by 1.4 to 6.6 per cent (phi_1) and 5.9 to 32 per cent (phi_2), so the reading needs psi; lockstep against my SciPy integration at most 1.11e-4, against SciPy with M_12 = 0 up to 13 per cent (the test sees M_12; off-diagonal over diagonal elements 0.15 at the end) |
| T6 constraints | At t = 0 HELD: odd H 6.1e-9, odd M 2.3e-9 of the first-order terms. Control with continuum k^2: 1.1e-7 ("above 1e-5" FAILED, entry 5). During the run: odd H up to 4.6e-5, odd M up to 1.3e-4 (bound 1e-5 FAILED); control without the kick of Khat 0.14 to 0.19 (H) and 0.21 to 0.49 (M). Discriminating run HELD in size: the single-field release path on its own deck gives odd H up to 5.9e-5 (t = 2.0) and odd M up to 1.27e-4 (t = 2.5), 1.3 and 0.95 times the two-field peaks, half an e-fold earlier (its background has eps1 = 0.011 against 0.072): the residual is common to the release, not a property of the n-field sources. Even parts: one-run rms as written FAILED (1.00 and 0.27 to 0.50); corrected test HELD: even parts of H - <H> and M_i at scale 1/2 over scale 1: 0.2500 to 0.2507 and 0.2500 to 0.2504 |
| T7 step | HELD: orders 4.03 (phi_1), 4.05 (Pi_1), 4.03 (phi_2), 4.05 (Pi_2), 4.09 (K), 4.07 (chi); box means 3.85 to 4.16 |
| T8 restart | HELD: 6 of 6 dump and record files and the 10 later records of the three histories identical bytes (two fields with the tensor sector) |
| T9 tensor sector | (a) gtTF variance within 6.7e-5: HELD; At_ij variance within 7.8e-4: bound 3e-4 FAILED (entry 7, rerun with `lattice` pending); (b) HELD: `.tmodes` identical with scalar scale 0 and 1, scalar `.modes` identical with the tensor on and off; (c) HELD: phi_I moves by at most 3.5e-7 of its rms perturbation |
| T10 potentials | HELD: 6.8e-8 (none), 7.0e-8 (bilinear), 7.2e-8 (biquadratic), 6.8e-8 (table); every cell equal (spread 0); table against closed form 6.8e-15 |
| T11 level 1 | HELD: at most 1.3e-5 (phi_1), 4.2e-5 (Pi_1), 1.0e-5 (phi_2), 4.1e-5 (Pi_2) |
| T12 stops | three of four as predicted; `id = plane` stopped with the single field's message (entry 7; one line added, rerun pending) |

What the failed predictions were: three wrong sizes of mine (rounding of a second-order
difference, the top shell of a 32^3 deck against a continuum reference, the content of
the slice at t = 0), one test that could not see what it was meant to see (rms of H and
M of one run), and two bounds on truncation residuals that the single-field release
shares. None points at the n-field equations; each explanation above was put to a run
in which it could have failed, except the At_ij variance (pending).

## Entry 9 (10:12): through the turn (the kind of E's M4 on my deck), prediction first

My SciPy integration of the two-field deck (unregistered exploration of the linear
theory, no code run): the turn rate rises from 0.02 H at t = 0 to 0.165 H at t = 10.5
(N = 8.0) while phi_2 runs out, and the curvature power of a mode outside the horizon,
P_R = sum_alpha |H sum_I Pi_I u_I^alpha/P2|^2, grows from 3.3e-10 (t = 3.5) to 1.6e-9
(t = 13.5) at |n| = 1: conversion of the entropy mode, a factor 4.9. The tests so far end
at t = 4.5, before the turn.

- **T13.** `mf_double_quadratic.athinput` to t = 13 (9.6 e-folds; all shells cross before
  t = 2.5), final build. Reading as T5 at every dump, and R(n) = H sum_I Pi_b,I Q_I(n)/P2
  of the mesh against the same combination of the lockstep field. Predictions: Q_I
  against the lockstep at most 5e-4 at every dump (5e-5 up to t = 4.5; I allow a factor
  ten for 8 more e-folds); per-shell P_R of the mesh over that of the realisation's
  linear field within 1e-3 at every dump with t >= 3.5 (E's M4 asks 1e-2); the growth
  factor P_R(t = 13)/P_R(t = 3.5) per shell, mesh against linear, within 1e-3 (E: 2 per
  cent), its value between 3.5 and 5.5 for every shell; lockstep against my SciPy
  integration at most 3e-4 to the end. Refuted by a growth factor of the mesh that
  differs from the linear one by more than 1e-2: then the kicks or M_IJ are wrong where
  the trajectory turns (T5 could not see that; its turn rate was below 0.07 H).

## Entry 10 (10:27): outcomes of T0, L, B, W, the two follow-ups and T13; state

Runs: byte tests core-20261201-181426-6e72bf2 (the first attempt,
core-20261201-180905-7acb765, FAILED in the test script: it wrote the line `dump_vars`
into the header comment of a deck, which mentions `<scalar_field>`; no result was taken
from it); third batch core-20261201-180859-999a768 read by core-20261201-181346-5337ddf;
T13 core-20261201-181055-3ec7207 read by core-20261201-182321-7f2cfdb (first reading
core-20261201-182242-1f11c84 had one figure panel with the expectation not normalised
like the mesh coefficients; numbers identical); comparison core-20261201-181353-fa55d9e.
Figures looked at: `fig_t0_bytes`, `fig_t13_turn`.

| Test | Outcome |
|---|---|
| T0 | HELD. 75 of 75 regression items identical (PASS); 42 files of 11 scalar decks identical; `flrw_dust_field` and `noise_ms` stop at start in both builds (particle file and mode file that the tree does not hold): nothing compared there; `nfields = 1`: 4 of 4 files identical |
| L1, L2 | HELD. Lean dump: 9 of 38 variables (single field with tensor sources) and 5 of 37 (two fields): every column byte-identical at 3 dumps each; 2.36 MB against 9.96 MB; `read_dump` reads both |
| B | HELD. 16 files of two multi-field decks identical between the executable of the tests and the final build |
| W | HELD as predicted: bits differ at 17879 of 41984 window arguments and at 62 of 64 shells of a slice; the source keeps (1 + tanh x)/2 |
| T9 (a) with `lattice` | gtTF 1.7e-5; At_ij 6.1e-5 at t = 0.39 and 1.3e-6 at the end. My bound 5e-5 FAILED at one early record by a factor 1.2; the explanation HELD: the deficit of 7.8e-4 at late times is that of the continuum k^2 of `shells` |
| T12 `id = plane` | HELD: "id = plane is a solution of the constraints for one field; it is not available with <scalar_field> nfields > 1", exit status 1 |
| T13 through the turn | HELD: Q_I against the lockstep at most 5.2e-5 and 5.3e-5 to t = 13; shell power of R, mesh over linear, within 5.3e-4; growth of the shell power from t = 3.5 to 13, mesh against linear, within 1.1e-4; lockstep against SciPy 1.11e-4; turn rate up to 0.165 H. One clause FAILED as written: "growth between 3.5 and 5.5 for every shell" holds for the expectation (4.40 to 4.75), not for the shells of one realisation (1.84 to 9.97): the curvature perturbation of a wave vector mixes two draws whose weights change through the turn, which I had not thought of |
| Beside E's reference | spectator power over (H_k/2 pi)^2 - 1 = -0.0061 to -0.0064 at eps_k = 0.0112 to 0.0116, within 7.5e-5 of 2 eps_k (C - 1) (E's MF3: -0.0054 at 0.0096, the same relation); Wronskian 1.2e-9 (E's MF1: 6e-10) |

Executables published: `scratch/core/exe/core_multi-field/` (source of athenak/ at
1bf92df8, COMMIT, SHA256SUMS verified, READY, examples). Card check queued: q0145
(`core-mf-card`, priority 2), not run.

Difference from Track E's specification (posted to E): section 4 takes the metric
potential from the adiabatic curvature perturbation; on a turning trajectory that leaves
a first-order Hamiltonian residual (entry 1.5). The code takes Psi from the comoving
density. T6 (odd part of H at t = 0: 6e-9 on a deck with turn rate 0.02 H) and T13 test
this line. Everything else of the specification agrees with my derivation.

## Handoff (for a session with no memory)

- Branch `core/multi-field` in `wt/core-s8`, pushed. Built on `origin/core/noise-tensor`
  (the candidate of core-v0.11) and main at batch 50. Interface:
  `tracks/core/interfaces/multi_field.md`; changelog draft with the lines touched:
  `tracks/core/interfaces/CHANGELOG-multi-field-draft.md`.
- Card check q0145: when `harness/bin/nrpic-queue show q0145` gives a run id, close it
  (`harness/bin/nrpic-run finish <id>`), then
  `harness/bin/nrpic-run submit --kind scouting --gate G2 --purpose "multi-field K: card check read" --launcher local --cores 2 --wait 1800 -- python3 tracks/core/analysis/multi_field/mf_card.py '$NRPIC_RUN_DIR' --card /data/haiyangw/nrpic/scratch/core/<id> --cpu /data/haiyangw/nrpic/scratch/core/core-20261201-174305-7cadfe5`
  and judge K1 to K5 of entry 6 (look at `fig_k1_desitter`, `fig_k_card`, `fig_k5_odd`).
  `mf_card.py` has not run on card output (no card output exists): expect small fixes of
  paths (the batch launcher's case directories). If preempted: `nrpic-queue retry q0145`.
- Left for a second session: runs with three and four fields; E's decks M4 and M8;
  the profile of one cycle; anything E's independent check finds.

## Entry 11 (10:30): three and four fields, prediction first (time was left)

Every run so far has two fields; the code claims four. One index written as a 2 would
pass all tests above.

- **T15.** (a) Three fields in de Sitter space with masses 0.3, 0.6, 0.9 and bilinear
  couplings between all pairs (g12 = 0.15, g13 = 0.10, g23 = -0.20; eigenvalues of the mass
  matrix -0.015, 0.387, 0.888: one slowly growing mode), mode matrix U = O V O^T with exact
  Hankel functions; deck `mf_desitter3.athinput`. (b) Four free fields of masses 0, 0.5,
  0.8, 1.1; deck `mf_desitter4.athinput`. Final build, 32^3, t = 4.5, read as T2/T3 with
  the Python twin of the draws on the degrees of freedom 0, 3, 4, 5. Predictions: lockstep
  against exact at most 1.5e-4; mesh against the lattice response at most 5e-5 for every
  field of both cases (2.7e-5 to 3.1e-5 with two fields); the mesh cross power of every
  pair within 5e-4 of the realisation's own, with expected correlations of three
  different sizes in (a) and zero in (b); J and T^J_ij zero in (b). Refuted by a field
  whose mesh amplitude differs from the reference at order one (a draw on a wrong degree
  of freedom, an index of the mode matrix, a field variable overwritten).

## Entry 12 (10:35): outcome of T15 (three and four fields)

Runs: cases core-20261201-182816-e63ff6f (the earlier mode files came out with the same
bytes: only the new files and `cases.json` changed in the tree), simulations
core-20261201-182918-cde81c1 (final build), reading core-20261201-183341-1798b4e. Figures
looked at: `fig_t15_three_fields`, `fig_t15_four_fields`.

| Clause | Outcome |
|---|---|
| lockstep against exact at most 1.5e-4 | HELD: 1.13e-4 (three fields, U = O V O^T), 1.13e-4 (four) |
| mesh against lattice response at most 5e-5, every field | HELD: 2.7e-5, 3.0e-5, 3.2e-5 (three fields); 2.7e-5, 3.0e-5, 3.3e-5, 4.3e-5 (four); 5e-16 at t = 0 in all seven: the draws of quantum modes 2, 3, 4 are those of the Python twin on the degrees of freedom 3, 4, 5 |
| cross power of every pair within 5e-4 of the realisation's own | HELD: 3.5e-4 (three pairs), 4.2e-4 (six pairs) |
| expected correlations of three different sizes in (a), zero in (b) | HELD in part: pair 23 is +0.52 to +0.76, pairs 12 and 13 are both about -0.55 to -0.35 (-0.546..-0.370 and -0.560..-0.336 over the shells), so two of the three are not told apart by size; they are told apart by the per-wave-vector comparison of the line above. Zero in (b) |
| J and T^J_ij zero in (b) | HELD: exactly 0 in every cell of the last dump |
| shell power against the continuum field | 1.4e-5 (|n| <= 3), 5.8e-4 and 6.5e-4 (every shell), as with two fields |

What this does and does not test: the field loops, the mode matrix, the draws and the
synthesis for n = 3 and 4 with V_IJ only. The backgrounds are zero, so the gravitational
part of M_IJ and the kicks of the metric (J, T^J_ij) with n > 2 are not exercised: next
entry.

## Entry 13 (10:36): T16, three rolling fields coupled through gravity, prediction first

T15 leaves the gravitational part of M_IJ, the slice (Psi from the comoving density with
three terms) and the kicks of Khat and At_ij (J = sum of three terms) untested for n > 2.

- **T16.** V = sum m_I^2 phi_I^2/2 with m2 = 5 m1, m3 = 3 m1, slow-roll start at
  (2.75, 1.3, 1.0) twelve e-folds before the slice, H(0) = 1 (case tq of
  `make_cases.py`; a scouting calculation without a run id gave eps1 about 0.045 and
  off-diagonal elements of M of -0.03, -0.01, -0.09 at t = 0: the values that count are
  those the registered case run prints). Deck `mf_triple_quadratic.athinput`, 32^3,
  nmax2 = 36, t = 4.5, mode scales +1 and -1, final build. Read as T5 and T6.
  Predictions: (i) Q_I = dphi_I + (Pi_b,I/H) psi of every wave vector against the
  lockstep at most 8e-5 for each of the three fields at every dump (two fields: 5.1e-5,
  5.2e-5), below 1e-9 at t = 0, while the bare dphi_I differ by more than one per cent
  for at least one field; (ii) lockstep against my SciPy integration at most 1.5e-4,
  against the same with the off-diagonal elements removed more than one per cent;
  (iii) odd parts of the constraints at t = 0 below 1e-7 of the first-order terms (two
  fields: 6.1e-9, 2.3e-9), during the run at most 1e-4 (H) and 3e-4 (M) (two fields:
  4.6e-5, 1.3e-4). Refuted by a Q_I that differs at order one (an index of the kicks,
  of the gravitational part of M_IJ or of the slice), or by an odd part at t = 0 above
  1e-5 (the slice's Psi with three fields).

## Entry 14 (10:45): outcome of T16; T17 (stop on a refined mesh), prediction first

T16. Runs: case core-20261201-183639-64bf273 (eps1 = 0.0447, turn rate 0.019 H,
off-diagonal elements of M at the slice -0.034, -0.014, -0.092; the earlier mode files
unchanged), simulations core-20261201-183752-cec4046 (final build), reading
core-20261201-184214-84f31ba. Figure looked at: `fig_t16_three_rolling`.

| Clause | Outcome |
|---|---|
| (i) Q_I against the lockstep at most 8e-5, below 1e-9 at t = 0, bare dphi_I off by more than one per cent | HELD: 5.4e-5, 5.5e-5, 6.8e-5 at most over the ten dumps; 9e-11, 2e-11, 3e-11 at t = 0; the bare dphi_I differ by 2.1, 11 and 6.9 per cent late (2.6, 15, 9.8 at t = 0). Shell power of sum_I Pi_b,I Q_I, mesh over linear, within 5.4e-4 |
| (ii) lockstep against SciPy at most 1.5e-4, against the diagonal mass matrix more than one per cent | HELD for the first; the second holds from t = 1.0 on (2.4 per cent, 12.9 per cent at the end) and FAILED as written at the first dump, t = 0.54: 0.88 per cent (the off-diagonal elements have had half an e-fold to act) |
| (iii) odd parts of the constraints: below 1e-7 at t = 0, at most 1e-4 (H) and 3e-4 (M) later | HELD: 1.1e-8 (H), 3.9e-9 (M) at t = 0; at most 5.0e-5 (H) and 1.3e-4 (M) at t = 2 to 2.5, falling to 1.2e-6 and 2.0e-5 at t = 4.5: the sizes of the two-field deck and of the single-field release |

So the gravitational part of M_IJ, the slice and the kicks of the metric hold for three
fields. Four fields with rolling backgrounds: not run (T15 has four fields with V_IJ only).

T17, prediction. The de Sitter deck with a statically refined region (level 1 in
[1, 3]^3, blocks of 16^3): the run stops in the constructor with exit status 1 and the
message "<scalar_field> nfields > 1 needs a uniform mesh ...", with no output file.
Refuted by a run that starts, or by a stop with another message first (then the stop of
several fields on a refined mesh is not what protects the user).

## Entry 15 (10:47): outcome of T17; state at the end of the session

T17. HELD: exit status 1, "### FATAL ERROR in scalar_field_multi.cpp <scalar_field>
nfields > 1 needs a uniform mesh (several fields on a refined mesh are not implemented)"
after the mesh of 15 blocks on two levels was built, no output file (run
core-20261201-184349-ac20107). The first attempt (core-20261201-184330-a612efe) stopped
in AthenaK's input parser on the block name `refinement1` of my test deck (the name is
`refined_region1`): the script's error, no result taken from it. No figure: a stop has
none.

After entries 12 to 15 the list of what has no run is: four fields with rolling
backgrounds; the stop on several MPI ranks (no MPI build); the card build (q0145).
READY, the examples (the decks of three and four fields added; the two executables
unchanged, same checksums), the interface text (section 7 rows T15 to T17, section 9) and
the changelog draft are brought up to this state.

Handoff, amended: as written at the end of entry 10, with "runs with three and four
fields" replaced by "a run of four rolling fields" in what is left for a second session.
