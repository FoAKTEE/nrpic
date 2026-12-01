# Specification: stochastic graviton (tensor) sources in AthenaK

Owner E-stoch-inf; package `tensor/spec`, written 2026-12-01 for decision 0057 item 5 (the user asked
for the tensor modes of stochastic inflation together with every other source, in a simulation that
reproduces the published results). Route (decision 0010): Track E specifies, supplies references and
tests (`TESTS.md`, fixed before any implementation exists); core writes the capability into
`athenak/src/scalar_field/` on branch `core/noise-tensor`; Track E checks it independently.

Labels: [VERIFIED] read in the source at the locator, or checked by a registered run of this package;
[BACKGROUND] standard result not re-derived here; [JUDGEMENT] our choice or inference; [TO VERIFY]
open. Locators are `file:line` in the fetched sources (never copied, never committed):

| Key | arXiv | File under `kb-data/raw/arxiv/<id>/v2/src/` | What it supplies |
|---|---|---|---|
| P0 | 2401.08530 (paper A) | `Stochastic_Inflation.tex` | the graviton sources, section "Stochastic gravitons" P0:734-781; the noise convention P0:450-463 |
| P1 | 2512.14649 (paper B) | `PRD_v2.tex` | the 3+1 sources P1:337-375, the BSSN form P1:645-693 ("this work does not implement the tensor sources", P1:693), the anisotropic appendix P1:548-575 |
| S | Track E | `tracks/E-stoch-inf/spec/SPEC.md` | the scalar specification this one extends: conventions (section 1), window (3), lattice and draws (5), code units (2.5) |

Reference computations of this package: `ref/` (scripts), `fig/` (figures), run ids in `README.md`.

## 0. Summary for core (what to build)

1. Per lattice shell |n|^2 <= `noise_nmax2`, a complex tensor mode function h_q(tau) obeying
   `h'' + 3 H h' + (k/a)^2 h = 0` (proper time of the background; continuum k = 2 pi |n|/L),
   integrated in lockstep with the background exactly like the scalar R_q (section 3). Start
   values per shell from a tensor mode file (section 4) supplied by Track E (`ref/`).
2. Source per shell `S_h = h W'' + (2 h' + 3 H h) W'` with the scalar's window W, W', W''
   (section 5; S section 3).
3. A trace-free symmetric field `T^h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_{s=+,x} eps^s_ij(n) S_h(q) beta^s_n e^(i k_n.(x - x0)) ]`
   with polarisation tensors built from the stencil wave vector qh (section 6) and amplitudes
   beta^s_n from stream 3, dof 1 (s = +) and dof 2 (s = x) (section 7).
4. One kick and nothing else: `d_t At_ij += -(1/2) alpha_b T^h_ij` (section 2.3). No source in
   chi, gt_ij, Khat, Theta, Gam^i, phi, Pi or the gauge.
5. The initial slice of `id = stochastic` gets the coarse-grained tensor part of section 8.
6. Options of section 9; with `noise_tensor` absent every output is byte-identical to core-v0.10,
   and with it on the scalar draws, the scalar kicks and the scalar slice are unchanged bit for bit
   (only new streams are drawn).

## 1. Conventions

As S section 1: reduced Planck mass Mpl, `ds^2 = -alpha^2 dt^2 + gamma_ij dx^i dx^j` (beta = 0 in
every deck of this track), K = -3H on the background, eps1 = -d ln H/dN, **eps2 = -d ln eps1/dN**
(Launay's sign, P1:171). A dot is the derivative in the proper time tau of the background
(`d tau = alpha_b dt`). Code units of S section 2.5: G = c = 1 (matter coupled with 8 pi), time and
length in units of 1/H*, a* = 1, box L = 2 pi/sigma. The tensor amplitude h is dimensionless; only
H/Mpl enters its normalisation (section 4.3).

## 2. Equations with locators

### 2.1 What the papers write

- Linear tensor metric in cosmic time: `ds^2 = -dt^2 + a^2 (delta_ij + h_ij) dx^i dx^j`, h traceless
  and transverse (P0:738-741). [VERIFIED]
- At linear order only K, Kt_ij, R and Rt_ij inherit h, and only the Kt_ij equation of the
  stochastic ADM system (P0:655-657 = P1:343-350) carries h at linear order (P0:742):
  `-(1/2) a^2 [ h_ij'' + 3 H h_ij' - (Laplacian/a^2) h_ij ] = 0` (P0:744). [VERIFIED]
- Fourier form (P0:749-755): `h_ij(k,t) = eps^+_ij(k) h^+_k + eps^x_ij(k) h^x_k`,
  `h_k^s'' + 3 H h_k^s' + k^2 h_k^s = 0`, "initialised by a Bunch-Davies vacuum" (P0:756).
- Coarse-graining `h^>_ij(k,t) = W^h_k(t) h_ij(k,t)`, "the same window for both polarisations"
  (P0:759-760).
- Source of the Kt_ij equation (P0:761-769):
  `S_Kt_ij = S^(phi)_Kt_ij + S^(h)_Kt_ij`, `S^(h)_Kt_ij = -(1/2) a^2 sum_s eps^s_ij(k) S^s_h + c.c.`,
  with (P0:771-779) `S^s_h,k = (1/sqrt 2) S_h(k) alpha^s_k + c.c.`,
  `S_h(k) = h_k^s W''_k + [2 h_k^s' + 3 H h_k^s] W'_k`,
  `<alpha^s1_k1 alpha^s2*_k2> = delta^3(k1 - k2) delta^s1s2`. [VERIFIED]
- P1 names the graviton source and leaves it out: P1:375 ("a similar coarse-graining can be
  performed for the quantised graviton degrees of freedom ... this work focuses on scalar input")
  and P1:693 ("this work does not implement the tensor sources"). The BSSN sources of P1:681-691
  are scalar only. [VERIFIED]
- P1's appendix P1:548-575: binned spectra of K, of Kt (as Kt_ij(k) Kt^ij(k)*) and of
  sqrt(3 Kt_ij Kt^ij / 2) at 256^3 for both potentials (Fig. 6, P1:549-561, caption: Mpl = 100);
  "applying the transverse projector will yield the first extraction of scalar-induced
  gravitational wave power ... We reserve these investigations of PGWs for future work" (P1:562).
  [VERIFIED]

### 2.2 Errata and readings

- **T1 (P0:752, the k^2).** The real-space form P0:744 has `Laplacian/a^2` with comoving
  coordinates (the metric is a^2 (delta + h) in x). In Fourier space with comoving k this is
  `(k/a)^2`, not `k^2`. P0:752 drops the a^-2; P0's own scalar mode equation keeps it
  (`k^2/a^2` at P0:570 and `k^2 a^-2` at P0:625). The correct mode equation is
  `h'' + 3 H h' + (k/a)^2 h = 0`. [VERIFIED by derivation, section 2.4, and by run
  E-20261201-130021-13d9216 (test R1): the exact de Sitter solution `(1 + i k eta) e^(-i k eta)`
  leaves a residual 2.2e-16 in the a^-2 form and 140 (k = 10), 3534 (k = 50) in the printed form]
- **T2 (P0:766 and P0:774, two c.c.).** P0:774 already makes the source real
  (`(1/sqrt 2) S alpha + c.c.`, the convention of P0:452 for every stochastic variable), and
  P0:766 adds a second "+ c.c.". Read literally the source would be doubled. The scalar source
  has the same double c.c. in P0 (P0:669-671 with P0:452) and P1 drops it (P1:371-372). The
  normalisation is fixed here physically instead (section 4.3): the realised coarse-grained field
  has, per polarisation and per wave vector, the variance |W h_k|^2 of the quantum two-point
  function. [JUDGEMENT]
- **T3 (polarisation normalisation).** P0 does not state `eps^s_ij eps^s'_ij`. With the
  convention of section 6 (= 2 delta^ss') and the mode normalisation of section 4.3 the
  primordial power is the standard `P_t = 2 H^2/(pi^2 Mpl^2)` [BACKGROUND]; any other pair of
  conventions with the same product is equivalent.

### 2.3 The sources in the variables the code evolves

AthenaK's Z4c state (S section 2.5): chi = (det gamma)^(-1/3) (`chi_psi_power = -4`, the X of P1:675),
gt_ij = chi gamma_ij (unit determinant), Khat = K - 2 Theta, At_ij = chi Kt_ij (P1:676), Gam^i,
Theta, alpha, beta^i; with the scalar field phi, Pi. The tensor sources are

| Variable | Source added to d_t | Locator / reason |
|---|---|---|
| At_ij | `-(1/2) alpha_b T^h_ij` | P0:766 times chi = a^-2 (P1:676), alpha_b for the slicing (as the scalar kicks, `scalar_field.md` 7.3) |
| chi, gt_ij, Khat, Theta, Gam^i | 0 | P0:742: only the Kt equation has linear h terms; the metric equation is a definition and carries no source (P0:690, P1:691 "all others being perfectly vanishing") |
| phi, Pi, alpha, beta^i | 0 | as above |

T^h_ij is the real field of item 3 of section 0. In ADM form this is `S^(h)_Kt_ij = -(1/2) a^2 sum eps S_h`
(P0:766), and `S_At = X S_Kt` with X = a^-2 on the background gives the a-free BSSN form above. Use
the BSSN form (no a, no chi in the prefactor): at levels 1 and 2 the factor chi a^2 differs from 1
only at second order, and the a-free form needs no choice of a. [JUDGEMENT]

### 2.4 Proof that the split equals the paper's second-order form

Linearise about the background (alpha = 1, beta = 0, Theta = 0) with only a tensor part:
gamma_ij = a^2 (delta_ij + h_ij), h traceless and transverse.

1. chi = a^-2 det(delta + h)^(-1/3) = a^-2 (1 + O(h^2)), so gt_ij = delta_ij + h_ij + O(h^2) and
   K = -3H + O(h^2).
2. With no source in gt: `d_t gt_ij = -2 alpha At_ij` (beta = 0), so At_ij = -(1/2) h'_ij.
   Equivalently Kt_ij = At_ij/chi = -(1/2) a^2 h'_ij, which is the traceless part of
   K_ij = -(1/2) d_t gamma_ij = -a a' (delta + h) - (1/2) a^2 h' after removing (1/3) gamma_ij K.
3. The At equation (P1:655-658, chi = X) at linear order in the TT part:
   `d_t At_ij = chi [alpha R_ij]^TF + alpha K At_ij + S_At` (D_i D_j alpha = 0, S_ij of the field
   has no linear TT part, A A is second order). The Ricci tensor of a^2 (delta + h) at linear
   order is `R_ij = -(1/2) Laplacian h_ij` (constant rescaling leaves R_ij unchanged; TT kills the
   other terms), already trace-free; chi R_ij = -(1/2) a^-2 Laplacian h_ij. So
   `-(1/2) h''_ij = -(1/2) a^-2 Laplacian h_ij - 3 H (-(1/2) h'_ij) + S_At`, i.e.
   `h''_ij + 3 H h'_ij - a^-2 Laplacian h_ij = -2 S_At,ij`.
   With S_At = 0 this is P0:744 (multiplied by -(1/2) a^2), which checks P0:744 itself. [VERIFIED by derivation]
4. Insert the coarse-grained field h^>_ij(k) = W_k h_ij(k), where h_ij(k) = sum_s eps^s h^s_k and
   h^s_k solves the unsourced equation with (k/a)^2. Then
   `(W h)'' + 3 H (W h)' + (k/a)^2 W h = W [h'' + 3 H h' + (k/a)^2 h] + W'' h + 2 W' h' + 3 H W' h = S_h`
   per polarisation. So h^> obeys the system of step 3 exactly when `-2 S_At = sum_s eps^s S^s_h`,
   i.e. `S_At = -(1/2) sum_s eps^s S^s_h`, the source of section 2.3, and At^> = -(1/2) (W h)'.
   Conversely, starting from h^>(t*) = W h(t*), At^>(t*) = -(1/2)(W h)'(t*) (section 8), the
   sourced first-order system gives h^> = W h at all times at linear order. [VERIFIED by
   derivation; numerically by test R4 of run E-20261201-130021-13d9216: W h reproduced within
   2.3e-10 for |n| = 1, 8, 64 on both backgrounds]
5. The constraints. The tensor part enters H only through R = d_i d_j h_ij - Laplacian h_ii = 0 and
   K_ij K^ij at second order, and M_i only through d_j At_ij = 0: both vanish at first order for a
   TT field, so the tensor source, like the scalar ones (P0:675-682, P1:392), keeps the constraints
   to O(h^2) in the continuum. The discrete statements are in section 6.3.

Remark (another split, not requested). Coarse-graining the momentum separately (the "phase-space"
form of P0:552) gives `d_t gt_ij += sum eps W' h` and `d_t At_ij += -(1/2) sum eps W' h'`. It yields
the same h^> = W h but At^> = -(1/2) W h' instead of -(1/2)(W h)'; the two differ while the window
moves and agree once W' = 0. The papers use the field-only form (P0:552, P0:760), and so does this
specification. [JUDGEMENT]

## 3. The mode equation in the time variables of the decks

Continuum comoving k = 2 pi |n| / L (per shell, as the scalar mode functions; S section 5.2).

| Time variable | Equation |
|---|---|
| proper time tau of the background (alpha_b = 1: the decks' t in code units) | `d^2h/dtau^2 + 3 H dh/dtau + (k/a)^2 h = 0` |
| coordinate time t with a box-mean lapse alpha_b(t) | `d^2h/dt^2 + (3 alpha_b H - (d alpha_b/dt)/alpha_b) dh/dt + alpha_b^2 (k/a)^2 h = 0` |
| conformal time (alpha = a, the `nrpic_cosmo` lapse) | `h_eta eta + 2 (a_eta/a) h_eta + k^2 h = 0` (no a^-2: k is comoving and eta conformal) |
| e-folds N (dN = H dtau) | `h_NN + (3 - eps1) h_N + (k/(a H))^2 h = 0` |

All of Track E's decks (S section 2.5, `repro/scope/inputs/{sr,usr}_paper.athinput`, `g2prod`,
`g3`) use geodesic slicing, alpha = 1, beta = 0, so the deck's t is tau in units of 1/H* and the
first row applies. The lockstep stores h and dh/dtau and advances them with the same low-storage
stages as the scalar R_q (`scalar_field.md` 7.3); the kick carries alpha_b (box mean of the lapse)
as the scalar kicks do. With another lapse, the window and the mode functions run in background
proper time [JUDGEMENT; tested with alpha = 1 only, like the scalar sector].

Background of the coefficients H, a, eps1: the same lockstep background as the scalar noise of
the run: `noise_level = 0` the Friedmann integration, `1` the box means. At `noise_level = 2`
(local coefficients of the scalar R mesh field, `noise_level2.md`) the tensor shells use the box
means (level-1 coefficients): neither P0 nor P1 gives a tensor prescription at level 2, and a
local tensor mode equation would need the mesh form of a spin-2 field. [JUDGEMENT; a level-2
tensor sector is out of scope]

## 4. Bunch-Davies start and normalisation

### 4.1 Canonical variable

With `eps^s_ij eps^s'_ij = 2 delta^ss'`, the quadratic action of h is
`(Mpl^2/8) int a^3 [h_ij'^2 - (d h_ij)^2/a^2] = sum_s (Mpl^2/4) int a^3 [h_s'^2 - (d h_s)^2/a^2]`,
so each polarisation is a massless scalar `chi_s = Mpl h_s / sqrt 2` and `v_s = a Mpl h_s / sqrt 2`
is canonical in conformal time: `v'' + (k^2 - a_eta eta/a) v = 0`. [BACKGROUND]

### 4.2 Start

Bunch-Davies: `v_k -> e^(-i k eta)/sqrt(2k)` for k >> aH. The reference starts every mode at
k/(aH) = 200 with the first WKB correction of de Sitter,
`v = e^(-i k eta)/sqrt(2k) (1 - i aH/k)`, `v_eta = -i k v + ...` (derivative of the same form),
the convention of the scalar mode files (S section 5.3; the scalar SR shells above nmax2 = 64 start
at k/aH = 100, item A3 of `repro/scope/SETUP_AUDIT.md`). In exact de Sitter this is exact.
Then `h_k = sqrt 2 v_k / (a Mpl)`, `dh/dtau = sqrt 2 (v_eta - aH v)/(a^2 Mpl)`. [JUDGEMENT on the start
time; starting at k/aH = 100, 200 or 400 moves the frozen |h| by 1.6e-7 on the quadratic
background, test R2 of run E-20261201-130021-13d9216]

### 4.3 Normalisation of the realised field

Field of one polarisation, as the scalar field of `scalar_field.md` 7.1:

    h^s(x) = L^(-3/2) sum_{n in H} 2 Re[ h_q beta^s_n e^(i k_n.(x - x0)) ],   beta^s_n = (z1 + i z2)/sqrt 2,

and h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_s eps^s_ij(n) h_q beta^s_n e^(i k_n.(x - x0)) ].
Then `<h^s(x)^2> = L^-3 sum_{all n} |h_q|^2` (the variance of P0:452 per mode) and
`<h_ij h_ij> = 4 L^-3 sum_{all n} |h_q|^2 -> int dln k P_t(k)`, `P_t(k) = (2 k^3/pi^2) |h_k|^2`,
which in de Sitter after crossing is `P_t = 2 H^2/(pi^2 Mpl^2)` [BACKGROUND; VERIFIED by test R1].
Coarse-grained: replace h_q by W_q h_q.

Units. Only H/Mpl enters. P1 works in units with Mpl = 100 (P1:519, captions P1:440-468, 559);
that changes the printed values of dimensional quantities (K, Kt and their spectra scale with
(100 H/Mpl)^2 against code units with H* = 1, as `repro/figs` Fig. 6 already uses), not h or its
spectrum. The tensor mode file carries `H*/Mpl` in its header like the scalar file
(`ladder/inputs/modes_n4096.txt` line 1: `H*/Mpl = 9.4869151038e-06` for the quadratic deck).
In code units, `h_q(code) = (H*)^(3/2) h_q(Mpl = 1 units)` with comoving k in units of H* (a* = 1).

### 4.4 Tensor mode file

Text rows `|n|^2  Re h  Im h  Re dh/dtau  Im dh/dtau` at t* for every shell with
|n|^2 <= nmax2 (format of the scalar mode file, `scalar_field.md` 7.3 last paragraph), comment lines
with `#`. Written by `ref/predictions.py` (or `ref/tensor_ref.py modefile`) for the quadratic and
inflection decks; the files of run E-20261201-130014-3119a26 are committed as
`tracks/E-stoch-inf/tensor/spec/modes/modes_tensor_{sr,usr}_n{4096,64}.txt` (3414 and 54 shells;
|h| = 1.343e-5 at |n| = 1 in the quadratic deck, i.e. sqrt 2 H*/Mpl at crossing as in de Sitter).

## 5. Window

The scalar window (S section 3; P1:503-506; `<scalar_field> noise_sharpness = 5`, `noise_sigma = 1`):

    W_k = (1/2) {1 + tanh[ s ln(sigma a H / k) ]},
    W'  = (s/2) sech^2(x) H (1 - eps1),
    W'' = (s/2) sech^2(x) { -2 s tanh(x) H^2 (1 - eps1)^2 + H^2 eps1 (eps2 - 1 + eps1) },   x = s ln(sigma a H/k).

P0:759-760 allows a separate window W^h; one window for scalars and tensors is our choice
(same sigma, same s) [JUDGEMENT]. Tensor source per shell:

    S_h(q, tau) = h_q W'' + (2 h_q' + 3 H h_q) W'          (P0:775; no eps2 term, unlike S_R)

## 6. Polarisation tensors on the lattice

### 6.1 Which wave vector

The kick uses the same wave vector as the scalar anisotropic kick of the run
(`<scalar_field> noise_projector`): `stencil` (default) the wave number of the centred first
difference of the root mesh, `qh_d = StencilWaveNumber(k_d dx, nghost)/dx` with
`StencilWaveNumber(theta, 4) = 1.5 sin(theta) - 0.3 sin(2 theta) + (1/30) sin(3 theta)`
(`scalar_field_noise.cpp:101-108`); `continuum` the vector k_n = 2 pi n/L. The mode function uses
the continuum |k_n| in both cases (per shell). Why the stencil vector: the momentum constraint and
the Gam^i of Z4c contain the divergence of At_ij taken with the same centred stencil
(`utils/finite_diff.hpp` Dx), and `sum_j qh_j eps_ij(qh) = 0` makes that discrete divergence of
every kick vanish to rounding. [JUDGEMENT; the scalar analogue measured 4.9e-16 (stencil) against
1.4e-2 (continuum), `scalar_field.md` section 10, test 4]

### 6.2 Basis per mode (exact rule)

For n in the hemisphere H (n_x > 0, or n_x = 0 and n_y > 0, or n_x = n_y = 0 and n_z > 0) and its
vector kappa (qh or k_n; kappa_d has the sign of n_d), with khat = kappa/|kappa|:

- if n_x = n_y = 0: e1 = (1, 0, 0), e2 = (0, 1, 0) (then khat = +z);
- otherwise: e1 = (-kappa_y, kappa_x, 0)/sqrt(kappa_x^2 + kappa_y^2) (the normalised z cross khat),
  e2 = khat cross e1;
- eps^+_ij = e1_i e1_j - e2_i e2_j,   eps^x_ij = e1_i e2_j + e2_i e1_j.

Properties (test R3 of run E-20261201-130021-13d9216: all 548958 modes of nmax2 = 4096, nghost
2, 3, 4 and continuum, every error below 3.1e-15): symmetric;
trace zero; `kappa_j eps^s_ij = 0`; `eps^s_ij eps^s'_ij = 2 delta^ss'`; e1, e2, khat right-handed.
Reality: only n in H is summed, with 2 Re[...]; the coefficient of -n is the conjugate of that of n
and eps^s(-n) := eps^s(n) (real tensors); no mode of the other half is drawn (`rng.md` 6.2).
Isotropy: a rotation of (e1, e2) by psi about khat mixes (+, x) by the angle 2 psi; the statistics
are invariant, the realisation is not, so this rule is part of the specification (Track E's
reference regenerates the realisation mode by mode).

### 6.3 What the discretisation does to a TT kick (predicted, for the tests)

- Divergence: with kappa = qh, `D_j At_ij` of the kick field is zero to rounding at first order
  (centred stencil symbol i qh_j). With kappa = k_n it is not.
- Hamiltonian constraint as AthenaK evaluates it (`z4c/z4c_adm.cpp:329-331, 418-435`: second
  derivatives of the ADM metric with `Dxx` on the diagonal and the tensor product `Dxy` of two
  first-difference stencils off the diagonal): for a field transverse to qh,
  `R_lin(n) = sum_a (qh_a^2 - qq_a^2) h_aa(n)` where `-qq_a^2` is the symbol of Dxx
  (`finite_diff.hpp:219-237`, nghost 4: (1/90, -3/20, 3/2, -49/18)). This is a first-order
  residual in the tensor amplitude, a pure truncation error of the diagnostic (order 6 at fixed
  k for nghost 4), not of the evolution. `ref/` computes it per mode; TESTS.md T3 subtracts it.
  Size on 256^3 at the top shell |n| = 64: at most 1.1e-2 of k^2 h, rms 5.8e-3 (run
  E-20261201-130021-13d9216, R9).
- Dispersion in the evolution: the conformal Ricci tensor of Z4c acts on TT gt with the second
  difference, so a lattice mode obeys `h'' + 3 H h' + (qq^2(n)/a^2) h = S_h(q)` with
  `qq^2(n) = sum_a qq_a^2`, while S_h comes from the continuum mode function. `ref/` integrates this
  lattice equation per wave vector; the difference to W h_q is the tensor analogue of item A19
  of the scalar reproduction (largest at the top shells): |qq^2/k^2 - 1| up to 1.8e-2 and a
  frozen amplitude moved by 3.8e-3 (axis), 5.6e-4, 1.8e-4 (diagonals) at |n| = 64 of 256^3, at
  most 8.0e-5 at |n| = 32 (R9 of the same run). [TO VERIFY by core against
  `z4c_calcrhs.cpp`: that no other operator acts on the TT part at linear order]

## 7. Random draws

Stream 3, mode-keyed, frozen (epoch 0), draw 0, `beta^s_n = (z1 + i z2)/sqrt 2`,
`(z1, z2) = rng::Normal2(key, 0)`,
`key = {seed, StochasticModeStream(dof), ModeEntity(n_x + 2^20, n_y + 2^20, n_z + 2^20), 0}`:

| Polarisation | dof | Status in `coord/INTERFACES/rng.md` |
|---|---|---|
| + | 1 | reserved for the tensor sources (rng.md:247, 253) |
| x | 2 | reserved for the tensor sources (rng.md:247, 253) |
| (scalar R) | 0 | unchanged |

The scalar draws (dof 0) do not change when the tensor sources are switched on, so a pair of runs
with and without tensors has identical scalar realisations (test T5). The same beta^s_n serve the
initial slice and the kicks (one draw per mode, as the scalar alpha_n, S section 5.4).

## 8. Initial slice at t* (`<problem> id = stochastic`)

Added to the scalar slice, with the beta^s_n of section 7 and the window at t*
(`slice_window = true`; W(k_min, t*) = 1/2 by the choice of L):

- `gt_ij = delta_ij + H_ij`, `H_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_s eps^s_ij(n) W_q(t*) h_q(t*) beta^s_n e^(i k.(x - x0)) ]`,
  then rescaled by `det(gt)^(-1/3)` so that det gt = 1 to rounding (a second-order change);
- `At_ij += -(1/2) A_ij`, A_ij the same sum with `(W h)'_q(t*) = W'_q h_q + W_q h_q'` in place of
  W_q h_q, then the trace with respect to gt removed (second order);
- chi, Khat, phi, Pi, Gam^i: unchanged by the tensor part at first order (Gam^i recomputed from gt
  as for every slice; it is zero at first order for a field transverse to qh).

The tensor slice satisfies both constraints at first order in the continuum (section 2.4 item 5);
on the lattice the momentum constraint at rounding and the Hamiltonian constraint up to the
diagnostic residual of section 6.3.

## 9. Options (proposal; names are core's to fix, meaning is ours)

| Option (`<scalar_field>`) | Default | Meaning |
|---|---|---|
| `noise_tensor` | false | the tensor sources of this specification (requires `noise = mukhanov_sasaki`); absent or false: bytes of core-v0.10 |
| `noise_tensor_mode_file` | (required when on) | the file of section 4.4 |
| `noise_tensor_scale` | 1.0 | multiplies the tensor kick and the tensor slice (tests: 0.5 for the amplitude halving, -1 for the sign flip; 0 must give the scalar-only bytes except the lockstep rows) |
| `noise_kick_tensor` | true | the tensor kick alone off, the slice kept (control) |
| (existing) `noise_mode_scale` | 1.0 | with 0 a tensor-only run (scalar slice and kicks vanish) |
| (existing) `noise_projector` | stencil | also chooses kappa of section 6.1 |
| (existing) `dump_metric` | | the dumps already carry gt_ij and At_ij (used by `repro/figs` Fig. 6); nothing new needed |

Lockstep and output: four more lockstep numbers per shell (Re, Im of h and dh/dtau), written with
the scalar shells in the restart side file (exact restart, test T7) and, if the scalar `.modes`
output exists in the run, with it (h_q and W_q per shell), so that Track E can compare per shell
without reconstructing the background.

## 10. Extraction (for Track E's checks and for the audit of P1 Fig. 6)

From a dump: FFT of gt_ij - delta_ij and of At_ij (numpy, Track E side), per wave vector the TT
projection with `Lambda_ij,lm = P_il P_jm - (1/2) P_ij P_lm`, `P = delta - khat khat`, khat from the
same kappa as the source; per polarisation `h^s_n = (1/2) eps^s_ij(n) gt_ij(n)`. Binned spectra
`Delta[X](k) = k^3/(2 pi^2) <|X(k)|^2>` over lattice shells with more than 10 modes (P1:559), with the
FFT normalisation of S section 5.4. The tensor-to-scalar ratio of a run is
`r = Delta[h^TT_ij] / Delta[R^NR]` per shell after both froze.

## 11. Not specified here (out of scope or open)

- A level-2 (local-coefficient) tensor sector; tensors on refined meshes; several MPI ranks
  (the scalar noise is one rank, uniform mesh: the same restrictions).
- The gauge dependence of second-order tensor modes: the scalar-induced TT part of gt in the
  geodesic gauge is not the gauge-invariant induced spectrum; `ref/` gives its order of magnitude
  only (`ref/sigw_estimate.py`).
- Decoherence and the quantum-to-classical validity of the tensor noise at sigma = 1 (P0:697, the
  same caveat as for the scalar).
