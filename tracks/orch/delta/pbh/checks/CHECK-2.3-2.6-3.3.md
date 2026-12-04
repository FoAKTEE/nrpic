# Independent check of DESIGN.md equations (2.3), (2.6), (3.3)

Second-agent check owed by DESIGN.md section 6.4. Date 2026-12-04. Branch `delta/pbh-check`.

**Independence.** I read DESIGN.md sections 2, 3, 6.4 and the arithmetic list of section 12, and
nothing else of the program: nothing under `pbh/analysis/`, no journal entry from 22 on, no other
branch. Every derivation below starts from the assumptions the design states. No web source was
used; statements I take from the literature from memory are marked [LITERATURE, not rederived].

**Scripts and their printed output** (run on the shared processor lane, not on the login node):

- `check_23_26.py`, output `out_check_23_26.txt`
- `check_33.py`, output `out_check_33.txt`

## Verdicts

| Equation | Verdict |
|---|---|
| (2.3), with (2.4) | **Holds as written.** Conditions are listed in section 1.3; none changes the formula. |
| (2.6) | **Holds as written**, for the trigonometric interpolant of the lattice field. Conditions in section 2.3. |
| (3.3), weight w | **Holds as written.** |
| (3.3), E_p[F] = E_{q_0}[wF] | **Holds with a condition.** Exact statement: E_{q_0}[wF] = E_p[F ; S], S = "some centre has nu_x in the support of g". Equal to E_p[F] only when F vanishes outside S. |
| Section 3.5, I0: "E_q[w] = 1" | **Wrong for the stratified g of section 3.3.** E_q[w] = P_p(S), which is far below 1 in the tail. Correction in section 3.4. |
| Section 3.3: "w <= N_x phi(nu_max)/g(nu_max)" | **Wrong as written** when nu_max lies above the support. Correction in section 3.5. |
| Translation mixture on the periodic box | **Correct**, if the centres are the conditioning point plus a subgroup of the mesh translations. Conditions in section 3.3. |

Three corrections are proposed for DESIGN.md; they are collected in section 4.

---

## 1. Equation (2.3): the compaction function

### 1.1 Rederivation

Assumptions stated by the design: spherical symmetry; spatial metric
dl^2 = a^2 e^{2 zeta(r)} (dr^2 + r^2 dOmega^2); leading order of the gradient expansion; a fluid with
p = w rho and w = 1/3; G = c = 1.

**Step 1, areal radius.** R = a r e^{zeta}, so dR/dr = a e^{zeta} (1 + r zeta').

**Step 2, Ricci scalar.** For g_ij = e^{2F} delta_ij in three dimensions,
R[g] = -e^{-2F} (4 lap F + 2 |grad F|^2). With e^{2F} = a^2 e^{2 zeta} and
lap zeta = zeta'' + 2 zeta'/r:

    R3 = -(2/a^2) e^{-2 zeta} (2 zeta'' + 4 zeta'/r + zeta'^2).

This agrees with the flat case of (2.2) and with the design's first display. The second form,
R3 = -8 a^-2 e^{-5 zeta/2} lap e^{zeta/2}, follows from
lap e^{zeta/2} = e^{zeta/2} (lap zeta/2 + |grad zeta|^2/4). Both agree.

**Step 3, density contrast.** Hamiltonian constraint R3 + (2/3) K^2 - A_ij A^ij = 16 pi rho. On a
slice of constant mean curvature K = -3H, and with A_ij A^ij dropped (it is of higher order in
gradients), R3 + 6 H^2 = 16 pi rho. The background has 16 pi rho_b = 6 H^2, so
delta_CMC = R3/(6 H^2). I checked the factor f at linear order: R3 = -4 lap zeta/a^2 gives
delta_CMC = (2/3)(k/aH)^2 zeta; the comoving density contrast is
delta_com = [2(1+w)/(5+3w)] (k/aH)^2 zeta (Poisson equation with zeta = -[(5+3w)/(3+3w)] Phi); the
ratio is f = 3(1+w)/(5+3w), 2/3 for radiation. That f also holds for the non-linear leading-order
relation is [LITERATURE, not rederived]. The design's "familiar" form checks:
f R3/(6H^2) = (2/3)(-8/6)(aH)^-2 e^{-5 zeta/2} lap e^{zeta/2} = -(8/9)(aH)^-2 e^{-5 zeta/2} lap e^{zeta/2}.

**Step 4, mass excess.** On the comoving slice the Misner-Sharp mass obeys dM = 4 pi rho R^2 dR.
Subtracting the background mass at the same areal radius,
dM = 4 pi rho_b Int delta R^2 dR = f (4 pi rho_b/6H^2) Int R3 R^2 dR. With 8 pi rho_b/3 = H^2,
4 pi rho_b/(6 H^2) = 1/4. So dM = (f/4) Int R3 R^2 dR, as in the design.

**Step 5, the total derivative.**

    R3 R^2 dR/dr = -(2/a^2) e^{-2 zeta} (2 zeta'' + 4 zeta'/r + zeta'^2) . a^2 r^2 e^{2 zeta} . a e^{zeta} (1 + r zeta')
                 = -2a e^{zeta} [ 4 r z' + 5 r^2 z'^2 + r^3 z'^3 + 2 r^2 z'' + 2 r^3 z' z'' ]            (z = zeta)

    d/dr [ e^z (2 r^2 z' + r^3 z'^2) ] = e^z z' (2 r^2 z' + r^3 z'^2) + e^z (4 r z' + 2 r^2 z'' + 3 r^2 z'^2 + 2 r^3 z' z'')
                                       = e^z [ 4 r z' + 5 r^2 z'^2 + r^3 z'^3 + 2 r^2 z'' + 2 r^3 z' z'' ].

The two brackets are identical. The lower limit contributes nothing if r^2 zeta' -> 0 at r = 0.

**Step 6.**

    C = 2 dM/R = (f/2R) Int R3 R~^2 dR~ = [f/(2 a r e^zeta)] . (-2a) e^zeta r^2 zeta' (2 + r zeta')
      = -f r zeta' (2 + r zeta') = f [1 - (1 + r zeta')^2],          f = 2/3.

This is (2.3). For (2.4): r zeta' = -(3/4) C_l gives C = (2/3)(3/4) C_l (2 - (3/4) C_l)
= C_l - (3/8) C_l^2, with maximum 2/3 at C_l = 4/3, and inverse C_l = (4/3)[1 - sqrt(1 - 3C/2)] on the
type-I branch, as used in section 2.5.

### 1.2 Spot check (`check_23_26.py`, part a)

zeta = A exp(-r^2/2s^2). The middle form of (2.3), integrated in r by Gauss-Legendre quadrature,
against -f r zeta'(2 + r zeta'), (2/3)[1 - (1 + r zeta')^2] and C_l - (3/8) C_l^2, at five radii:

| A | max difference among the four forms | C_l at r = sqrt2 s | C there |
|---|---|---|---|
| 0.05 | 1.2e-15 | 0.049051 | 0.048148 |
| 0.5 | 1.0e-14 | 0.490506 | 0.400282 |
| 1.2 | 1.8e-14 | 1.177214 | 0.657527 |
| 2.5 | 2.5e-14 | 2.452530 (type II) | 0.196942 |

The identity holds to rounding, also through a type-II throat.

### 1.3 Hidden assumptions of (2.3)

1. **Sign and form of the metric.** The exponent is +2 zeta, with zeta the quantity of (2.1). An
   overdensity has zeta' < 0 and C_l > 0. C depends on zeta only through r zeta'; an additive
   constant in zeta drops out. It does NOT drop out of R = a r e^{zeta} or of the mass (2.7), which
   therefore depends on the box-mean subtraction in (2.1).
2. **f = 2/3 is radiation only.** The general result is C = f(w) [1 - (1 + r zeta')^2]. The
   prefactor 4/3 in C_l and the 3/8 in (2.4) change with w.
3. **Slices.** R3 is that of the slice on which zeta is defined (uniform density); delta = R3/6H^2
   needs constant mean curvature; the mass integral needs the comoving slice. These slices agree
   only at leading order in gradients, so (2.3) has relative corrections of order (k/aH)^2.
4. **Background mass at the same areal radius**, with a flat background, H^2 = 8 pi rho_b/3.
5. **Regular centre**: r^2 zeta' -> 0.
6. **Type II.** R is not monotonic in r, so "Int_0^R .. dR~" is ambiguous. The integral must be
   read as an integral over the coordinate r with the weight dR/dr, which changes sign. With that
   reading the identity holds (row A = 2.5 above).
7. **No factor of 2 pi and no Fourier convention** enters (2.3) or (2.4).
8. **Away from spherical symmetry** C[zeta_bar] is a definition. It equals (2.5) only for spherical
   conformally flat data; the design says so.
9. **Two different averages share the name "Cbar".** Section 2.5 defines Cbar as the average of the
   NON-linear C with areal weight R^2 dR. (2.6) defines Cbar_l as the average of the LINEAR C_l
   with coordinate weight r^2 dr. They agree at first order only, and there is no relation like
   (2.4) between them: Cbar is not Cbar_l - (3/8) Cbar_l^2. A threshold on Cbar cannot be turned
   into a threshold on Cbar_l by algebra; it needs the profile.

---

## 2. Equation (2.6): maps by FFT with the kernels j0, G, Gbar

### 2.1 Rederivation

Assumption: zeta(x) = Sum_k zeta_k e^{i k.x}, a finite sum over k = 2 pi n/L, n integer vectors.

**j0.** Mean of e^{i k.x} over the sphere |x - x_p| = r:
e^{i k.x_p} (1/2) Int_-1^1 e^{i k r mu} dmu = e^{i k.x_p} sin(kr)/(kr) = e^{i k.x_p} j0(kr).

**G.** C_l = -(4/3) r d(zeta_bar)/dr, and d j0(kr)/dr = -k j1(kr), so the kernel is
G(y) = (4/3) y j1(y), y = kr.

**Gbar.** (3/r^3) Int_0^r (4/3) k r~ j1(k r~) r~^2 dr~ = (4/(k r)^3) Int_0^{kr} y^3 j1(y) dy. The
identity d/dy [y^{n+1} j_n] = y^{n+1} j_{n-1} with n = 2 gives Int_0^y y^3 j1 = y^3 j2. So
Gbar(y) = 4 j2(y).

**A useful equivalent form.** j2 = 3 j1/y - j0 and W_TH(y) = 3 j1(y)/y, so

    Gbar = 4 (W_TH - j0):   Cbar_l(x_p; r) = 4 [ (mean of zeta in the ball) - (mean of zeta on the sphere) ].

This gives a real-space test of the Cbar_l map that uses no Bessel function.

**Side statements, all confirmed:** G = (4/9) y^2 W_TH; G -> -(4/3) cos y and Gbar -> -(4/y) sin y at
large y; y j1(y) has its first maximum 1.06310 at y = 2.7437; j2 has its first maximum at
y = 3.3421, where Gbar = 1.2272. I did not check the 5 per cent estimate of the UV paragraph; it
needs the spectrum of section 4.

### 2.2 Spot checks (`check_23_26.py`, parts b and c)

Kernel identities by quadrature at y = 0.3 to 55.5: angular mean against j0, 6e-15; G against the
derivative of j0, 2e-10 (finite difference); (3/y^3) Int G t^2 dt against 4 j2, 2e-14.

Lattice test: 64^3 periodic box, L = 64 cells, zeta = Gaussian of amplitude 0.3 and width s = 4
cells (periodic images summed), numpy FFT, k = 2 pi n/L with signed integer n, radii 3 to 16 cells
(L/4).

| Test | zeta_bar | C_l | Cbar_l |
|---|---|---|---|
| c1: value at the Gaussian centre (a lattice point) against analytic C(r); largest error over 6 radii | 4e-17 | 1e-16 | 9e-16 |
| c2: Gaussian centred off the lattice, centre reached by a Fourier phase | 3e-17 | 6e-17 | 9e-16 |
| c3: centre displaced (3,-2,5) cells, not spherical; against direct sphere quadrature of the definitions | 1e-17 | 1e-17 | 3e-16 |

Sample values at r = sqrt2 s = 5.6569 (the maximum of C_l): at the centre C_l = 0.2943035529 (FFT)
against 0.2943035529 (analytic (4/3) A (r/s)^2 e^{-r^2/2s^2}), Cbar_l = 0.2406451155 against
0.2406451155; at the displaced centre C_l = 0.0686636268 against 0.0686636268, Cbar_l = 0.0405819395
against 0.0405819395. In c3 the reference for Cbar_l is the radial quadrature of its definition
(3/r^3) Int C_l r~^2 dr~, so it tests Gbar = 4 j2 independently.

Non-linear C on the lattice (c6): C = C_l - (3/8) C_l^2 from the map equals (2/3)[1 - (1 + r zeta')^2]
to 8 digits for A = 0.3 (type I, C = 0.26182308) and A = 1.5 (type II, C_l = 1.47151776,
C = 0.65950607).

What breaks it:

| Departure | Effect |
|---|---|
| c4: field not band limited, Gaussian of s = 1.0 cell off the lattice, r = 3 cells | C_l wrong by 0.2 per cent of its maximum, Cbar_l by 0.14 per cent |
| c4: the same with s = 0.7 cell | C_l wrong by 1.0 per cent, Cbar_l by 0.9 per cent |
| c5: finite-difference (modified) wave number in the kernel, s = 4 cells | C_l = 0.29611 against 0.29430 (+0.6 per cent) |
| c5: k = \|n\| in place of 2 pi \|n\|/L | C_l = -0.032 against 0.294 (nonsense) |

### 2.3 Hidden assumptions of (2.6)

1. **Fourier convention.** (2.6) is written with zeta(x) = Sum_k zeta_k e^{i k.x}: zeta_k is the
   numpy `fftn` output divided by N^3. Section 3.1 uses another normalisation,
   zeta_k = L^(-3/2) c_n. The kernels are dimensionless multipliers, so neither normalisation nor
   a factor of 2 pi can enter them, PROVIDED the argument is y = |k| r with k = 2 pi n/L in the
   units of r. The one place a 2 pi can be lost is this argument (row c5).
2. **|k| is the continuum wave number of the signed FFT frequency**, not the wave number of any
   finite-difference stencil. The identity is a statement about the trigonometric interpolant.
   Using a stencil's modified wave number costs 0.6 per cent at 4 cells per width (row c5), which is
   a factor 1.5 in beta at nu = 8 by the design's own d ln beta/d ln sigma = nu^2.
3. **"Exact" means exact for the band-limited interpolant of the sampled field.** The linear
   prediction zeta_lin is band limited at n_max and (2.6) is exact for it. The NR zeta of (2.1) is a
   non-linear function of the fields (ln chi, Delta N_bg) and is NOT band limited at n_max; it has
   harmonics up to the mesh Nyquist frequency and beyond, which alias. For those (2.6) carries an
   error of the size of rows c4. The design should state the test: the power of zeta in the top
   octave below Nyquist, or the change of C_l at fixed physical r between two meshes (leg of
   section 5.4).
4. **Nyquist planes** (even N, n_i = +-N/2). They are fine for centres on the lattice because the
   kernel is real and depends on |k| only. For the sub-cell shift of section 2.4 step 3 the phase
   e^{i k.d} at n_i = -N/2 alone makes the result complex; taking the real part is equivalent to the
   symmetric (cosine) treatment for a single Nyquist index. This is irrelevant if the power there
   is negligible; it should be zeroed or checked.
5. **k = 0.** j0(0) = 1, G(0) = Gbar(0) = 0: the box mean of zeta drops out of C_l and Cbar_l. The
   code needs the small-y series (y j1 -> y^2/3, j2 -> y^2/15); the closed form of j2 loses about
   eps/y^3 by cancellation, harmless at y >= 2 pi r/L with r >= 3 cells.
6. **Periodic box.** The sphere is the sphere of the periodic continuation. For r < L/2 it does not
   meet its own image; the ladder stops at L/4, which is safe. The spectrum is discrete: at r = L/4
   the fundamental has y = pi/2, so a profile at the largest radii is made of very few modes and is
   box-dependent; this is physics of the box, not an error of (2.6).
7. **Cbar_l is a radial average at a FIXED centre**, with the flat weight r~^2 dr~, of the linear
   C_l. It is not the average over a ball of the map C_l(x; r), and not the areal-weighted average
   of the non-linear C of section 2.5 (see 1.3 item 9).
8. **Linearity.** Only zeta_bar, C_l, Cbar_l are linear maps. The non-linear C must be formed per
   centre and radius AFTER the inverse transform; it must never be averaged or interpolated in
   Fourier space.

---

## 3. Equation (3.3): the importance weight with the translation mixture

### 3.1 Rederivation

Notation: z in R^d (d = 4M) with standard normal density p. T_x is the action on z of the
translation of the box by the lattice vector x. phi is the one-dimensional standard normal density.

**Step 0, (3.1) and (3.2), needed below.** With A, B independent complex standard normals,
E|c_n|^2 = |X_q|^2 and E[c_n^2] = 0, so var(2 Re[Gbar c_n e^{i theta}]) = 2 Gbar^2 |X_q|^2 for every
theta. Hence sigma_Y^2 = L^-3 Sum_H 2 Gbar^2 |X_q|^2, the same at every x. At x = 0,
Re c_n = (Re X_q a1 - Im X_q b2)/sqrt2, which gives the design's u_0, and |u_0|^2 = 1. The shift
z' = z + s u_0 moves a1 by s sqrt2 Gbar Re X L^(-3/2)/sigma_Y and b2 by -s sqrt2 Gbar Im X L^(-3/2)/sigma_Y,
i.e. A_n by s Gbar Re X L^(-3/2)/sigma_Y and B_n by -i s Gbar Im X L^(-3/2)/sigma_Y. (3.1) and (3.2)
hold as written. In the toy the realised nu_0 equals nu_t to 1e-10 for every member (an assertion
in `check_33.py`).

**Step 1, the density of q_0.** Split z' = nu u_0 + z_perp. Under the three-step law, z_perp is the
orthogonal part of z (standard normal in d-1 dimensions) and nu = nu_t has density g, independent
of z_perp. So q_0(z') = g(nu_0) phi_{d-1}(z_perp), p(z') = phi(nu_0) phi_{d-1}(z_perp), and

    q_0(z)/p(z) = g(nu_0(z))/phi(nu_0(z)),        nu_0(z) = u_0.z.

**Step 2, translations.** A translation by x multiplies every c_n by e^{i k_n.x}. Because
c_n = Re X A_n + i Im X B_n with real coefficients, this is A_n -> A_n e^{i k_n.x},
B_n -> B_n e^{i k_n.x}: a rotation in each (a1, a2) and (b1, b2) plane. So T_x is orthogonal,
p(T_x z) = p(z), the T_x form a representation of the finite group (Z_N)^3, and
nu_x(z) = nu_0(T_x z) = u_x.z with u_x = T_x^T u_0, |u_x| = 1. Define q_x(z) = q_0(T_x z), the law of
a member conditioned at x. Then q_x/p = g(nu_x)/phi(nu_x).

**Step 3, the mixture.** q_mix = (1/N_x) Sum_x q_x = p . (1/N_x) Sum_x g(nu_x)/phi(nu_x). So
w = p/q_mix is the expression in (3.3), defined where q_mix > 0. **The weight holds as written.**

**Step 4, the expectation.** Let S = { z : q_mix(z) > 0 } = { z : g(nu_x(z)) > 0 for at least one
centre x }. Then

    E_{q_mix}[w F] = Int_S p F dz = E_p[ F ; S ].

**Step 5, from q_mix to q_0.** For any y in the group of centres, the set { nu_x(T_y z) } is a
permutation of { nu_x(z) }, so w(T_y z) = w(z). If also F(T_y z) = F(z), then
E_{q_y}[wF] = Int q_0(T_y z) w(z) F(z) dz = E_{q_0}[wF] (change of variable, unit Jacobian). Averaging
over y: E_{q_mix}[wF] = E_{q_0}[wF]. Therefore

    E_{q_0}[ w F ] = E_p[ F ; S ]            (exact)                                              (C1)

**(3.3) writes E_p[F] on the right. That is exact only if F = 0 outside S, or if g > 0 on the whole
real line.** With F = 1: **E_{q_0}[w] = P_p(S)**, not 1.

**Step 6, stratified allocation.** With n_s members drawn from the stratum density g_s, the
estimator (1/n) Sum_i w_i F_i, w built from the mixture g = Sum_s (n_s/n) g_s, has expectation
Sum_s (n_s/n) E_{q_0,s}[wF] = E_{q_0}[wF]. The deterministic allocation is unbiased, and the
within-stratum sample variance is the right error.

### 3.2 Answers to the two questions

**Is E_q[w] = 1 exactly?** No. E_q[w] = P_p(S), the probability under the unbiased law that some
centre of the box has its linear CV in the support of g. It is 1 if and only if g > 0 almost
everywhere on the real line (for example the mean-shift option g = N(nu_b, 1) of section 3.4). For
the stratified tail density of section 3.3, P_p(S) <= N_x [Q(nu_lo) - Q(nu_hi)], which is tiny. An
exact identity that replaces it:

    E_{q_0}[ w . N_in ] = N_x [ Q(nu_lo) - Q(nu_hi) ],     N_in = number of centres with nu_x in [nu_lo, nu_hi)   (C2)

(from (C1) with F = N_in, which vanishes outside S). More generally
E_{q_0}[ w Sum_x h(nu_x) ] = N_x Int h phi for any h that vanishes outside the support of g.

**Is the mixture over the conditioning centre correct for a periodic box?** Yes. The cell
translations of a periodic lattice form a finite group that acts orthogonally on z and preserves p;
the uniform mixture over the group is what step 5 needs. There is no boundary term and no edge
correction: every centre is equivalent. The conditions are in 3.3 below.

### 3.3 Hidden assumptions of (3.3)

1. **Support (the condition of (C1)).** The estimator measures E_p[F ; S]. The design's truncation
   paragraph says this in words but (3.3) and "unbiased for any g" do not. The missing part is
   E_p[F ; no centre in the support]. It is zero for I0's count of cells with CV above c when
   nu_lo <= c/sigma (up to peaks above nu_hi). It is NOT small for a functional weakly tied to the
   CV: in the toy, a threshold on a non-linear function of a different field of the same draws
   loses 53 per cent with nu_lo = 2.5 (table below, row F2).
2. **The centres must be the orbit of the conditioning point under a group of translations that
   are symmetries of the whole chain.** Three separate requirements:
   - *The grid on which nu_x is evaluated must contain the conditioning point.* If the code
     conditions at x = 0 and the Python map evaluates nu at cell centres (i + 1/2) h, the weight is
     wrong: the largest term of the sum is missed. Toy: bias +4.0 per cent in the high tail, 17
     standard errors (row "half-cell").
   - *The shifts must be whole mesh cells.* F is invariant under shifts by mesh cells only. An FFT
     grid for nu that is not commensurate with the NR mesh (96^3 for a 128^3 run) breaks step 5. A
     commensurate coarser grid (64^3 for 128^3) is a subgroup and is valid.
   - *A subgroup is valid but shrinks S.* With centres on every second cell the result is
     E_p[F ; S_sub], S_sub = "some centre OF THE SUBGROUP is in the support". Toy: exact where the
     threshold is well inside the support, biased by -5.2 per cent when the threshold sits at
     nu_lo and by -2.3 per cent in the high tail. The full mesh is the safe choice.
3. **F must be invariant under those shifts, as a function of z.** This needs: the map from draws
   to fields commutes with cell shifts (periodic box, uniform mesh, draws attached to wave vectors,
   no term that knows the origin), and the analysis does too (peak finder, radius ladder,
   cloud-in-cloud tie-breaks, the guard that stops a member). Rounding breaks the commutation at
   the 1e-16 level, which is harmless unless a tie-break depends on cell index order.
4. **The member must be a deterministic function of z alone**, or any further randomness must be
   independent of z under both laws. `noise_draws = independent` is assumed: with shared draws
   (B = A) the vector z, u_0, (3.1) and (3.2) all change.
5. **The direction used in the weight must be the direction used in the shift**: the same Gbar,
   r_0, X_q table, sigma_Y and L^(-3/2). The weight goes as e^{-nu^2/2}; an error d(nu) in the
   recomputed CV is a relative error nu d(nu) in w (0.8 per cent for d(nu) = 1e-3 at nu = 8). The
   realised nu_0 = nu_t test of I1 covers the origin; it does not cover the other centres.
6. **nu_x is the LINEAR CV of the realised (shifted) draws**, not of the pre-shift draws and not
   read from the simulation. The design states this.
7. **Normalisation of phi and g.** phi is the unit normal density in nu, which needs |u_x| = 1, i.e.
   sigma_Y from the same mode sum as Y. g must integrate to 1 including the n_s/n factors. The sum
   is over ALL N_x centres with the 1/N_x in front; factors 2 pi cancel only if phi carries its
   1/sqrt(2 pi).
8. **The weight is not self-normalised.** Dividing by Sum w estimates E_p[F | S], larger than
   E_p[F ; S] by 1/P_p(S). (2.8) divides by n; it must stay so. Toy: self-normalised 0.534 against
   the true 0.0864.
9. **Evaluate the sum in logarithms.** g/phi at nu = 9 is 1e17; a log-sum-exp is needed in general.
10. **Cross-entropy upgrade.** The new direction u' must be fixed before the round that uses it,
   and u'_x must be its translate T_x^T u'. u' has components on all four draws of a mode, so the
   shell-only form (3.2) does not apply.

### 3.4 Correction to section 3.5, I0

I0 lists "the sum of weights E_q[w] = 1" as a pass criterion. With the stratified g this fails by
construction: the expected value is P_p(S). Replace it with (C2), which is exact for any g, and
compare E_q[w] with P_p(S) by brute force where brute force reaches (nu_lo <= 4).

I0 also says the plain weight phi/g(nu_0) "fails by its variance". With a g of bounded support it
fails by BIAS: by step 1 alone, E_{q_0}[(phi/g)(nu_0) F] = E_p[F ; nu_0 in the support], the part of
E_p[F] from realisations whose ORIGIN is in the tail. Toy: a factor 15 low at nu_lo = 2.5 and a
factor 28 low at nu_lo = 6, with small error bars. The variance statement is right only for a g
with full support.

### 3.5 Correction to the bound on w

"w <= N_x phi(nu_max)/g(nu_max)" is void when nu_max lies above nu_hi, where g(nu_max) = 0. The
correct statement:

    w <= N_x min over centres in the support of phi(nu_x)/g(nu_x) <= N_x phi(nu_lo)/g(nu_lo).

Under q_0 the origin is always in the support, so w is always finite. Toy: the corrected bound holds
for all 3.6e6 members; nu_max lies above the support for 1.9 per cent of them in the low case; the
largest weight is 3.365 = N phi(2.5)/g(2.5) exactly.

### 3.6 Spot check (`check_33.py`)

One-dimensional periodic lattice, N = 64 cells, modes 1 to 12, two complex draws per mode and a
complex shell factor as in section 3.2, kernel 4 j2(k r_0) with r_0 = 9 cells, shift by (3.2).
F1 = number of cells with nu_x > c1. F2 = number of cells where a non-linear function of a second
field of the same draws exceeds c2. Three strata of unit width, 4e5 members each. Brute force under
p with 6e6 members. Two seeds; errors are one standard error.

**Low tail, g on [2.5, 5.5), c1 = 3.0.**

| Quantity | Importance sampling, seed 1 | seed 2 | Reference |
|---|---|---|---|
| E_q[w] | 0.16176 +- 0.00032 | 0.16176 +- 0.00032 | P_p(S) = 0.16143 +- 0.00015, 0.16154 +- 0.00015 (brute force). NOT 1 |
| E_q[w F1] | 0.086460 +- 0.000099 | 0.086353 +- 0.000098 | 64 Q(3) = 0.086393 (exact) |
| E_q[w N_in], (C2) | 0.39749 +- 0.00041 | 0.39748 +- 0.00041 | 64 [Q(2.5) - Q(5.5)] = 0.397417 (exact) |
| E_q[w F2] | 0.11057 +- 0.00040 | 0.11113 +- 0.00041 | E_p[F2 ; S] = 0.11097 +- 0.00023, 0.11111 +- 0.00023; E_p[F2] = 0.2347 |
| plain weight, E_q[(phi/g) F1] | 0.005628 +- 0.000011 | 0.005615 +- 0.000011 | E_p[F1 ; nu_0 in support] = 0.005611 +- 0.000051; true 0.0864 |
| self-normalised Sum wF1 / Sum w | 0.5345 | 0.5338 | true 0.0864 |
| n_eff/n for w F1 | 0.290 | 0.290 | |

**Threshold at the edge of the support, c1 = 2.5 = nu_lo.**

| Quantity | seed 1 | seed 2 | Reference |
|---|---|---|---|
| E_q[w F1], all 64 centres | 0.39775 +- 0.00041 | 0.39722 +- 0.00041 | 64 Q(2.5) = 0.397419 (exact) |
| E_q[w F1], centres on every second cell | 0.37688 +- 0.00038 | 0.37630 +- 0.00038 | E_p[F1 ; S_sub] = 0.37564 +- 0.00060, 0.37718 +- 0.00060 (brute force) |
| E_q[w F1], nu evaluated half a cell off | 0.41015 +- 0.00051 | 0.40911 +- 0.00050 | 0.397419; +3.2 per cent |

**High tail, g on [6, 9), c1 = 6.5.**

| Quantity | seed 1 | seed 2 | Reference |
|---|---|---|---|
| E_q[w] | 5.010e-8 +- 1.3e-10 | 5.005e-8 +- 1.3e-10 | at most 64 [Q(6) - Q(9)] = 6.314e-8. NOT 1 |
| E_q[w F1] | 2.5633e-9 +- 5.6e-12 | 2.5712e-9 +- 5.6e-12 | 64 Q(6.5) = 2.5702e-9 (exact) |
| E_q[w N_in], (C2) | 6.3177e-8 +- 1.4e-10 | 6.3187e-8 +- 1.4e-10 | 6.3142e-8 (exact) |
| centres on every second cell, E_q[w F1] | 2.510e-9 +- 1.0e-11 | 2.511e-9 +- 1.0e-11 | 2.5702e-9; -2.3 per cent, 6 standard errors |
| nu evaluated half a cell off, E_q[w F1] | 2.673e-9 +- 6e-12 | 2.683e-9 +- 6e-12 | 2.5702e-9; +4.0 per cent, 17 standard errors |
| plain weight, E_q[(phi/g) F1] | 9.03e-11 +- 5e-13 | 9.11e-11 +- 5e-13 | 2.5702e-9; a factor 28 low |
| n_eff/n for w F1 | 0.119 | 0.119 | |

**Full support, g = N(3, 1):** E_q[w] = 0.9991 +- 0.0022 and 1.0011 +- 0.0022; E_q[w F1] =
0.086464 +- 0.00011 and 0.086355 +- 0.00011 against 0.086393.

Reading: every number agrees with (C1) and (C2) within two standard errors (the largest
deviation is 1.7, in the sublattice row against brute force). The weight of (3.3) is right; E_q[w] = 1 is not.

The toy is one-dimensional and its F are simple counts. It tests the algebra of the weight, the
support statement and the centre grid. It does not test the translation covariance of the NR code
or of the peak finder (3.3 item 3); that needs a run pair with a shifted draw vector.

---

## 4. Corrections proposed for DESIGN.md (not applied; the design is not mine to edit)

1. **(3.3), second equality.** Write E_{q_0}[wF] = E_p[F ; S], S = "some centre has nu_x in the
   support of g", and E_p[F] = E_{q_0}[wF] + E_p[F ; not S]. Replace "unbiased for any g and any
   r_0" by "unbiased for E_p[F ; S] for any g and r_0; for E_p[F] when g has full support or F
   vanishes outside S".
2. **Section 3.5, I0.** Replace "the sum of weights E_q[w] = 1" by
   "E_q[w N_in] = N_x [Q(nu_lo) - Q(nu_hi)] (exact), and E_q[w] = P_p(S) against brute force at
   nu_lo <= 4". Replace "to show that it fails by its variance" by "to show that it fails: by bias
   for a g of bounded support (it estimates E_p[F ; nu_0 in support]), by variance otherwise".
3. **Section 3.3, bound.** w <= N_x min over centres in the support of phi(nu_x)/g(nu_x)
   <= N_x phi(nu_lo)/g(nu_lo).
4. **Add to section 3.3 as requirements on the implementation:** the nu_x grid is the conditioning
   point plus all mesh-cell shifts (same sub-cell offset as the point where (3.2) conditions, grid
   commensurate with the mesh); the weight is never self-normalised; the same shell table in shift
   and weight.
5. **Section 2, wording.** State that Cbar of section 2.5 (non-linear, areal weight) and Cbar_l of
   (2.6) (linear, coordinate weight) are different functionals with no algebraic relation; state
   that (2.6) is exact for the band-limited interpolant and name the aliasing test for the NR zeta;
   state that the integral in (2.3) is over r when R is not monotonic.

## 5. What this check does not cover

- The non-linear validity of delta_com = f delta_CMC, and every threshold of section 2.5 (K5, K6).
- The 5 per cent UV estimate of section 2.3.
- Any implementation: I read no analysis code. The half-cell and commensurability conditions of
  3.3 item 2 are the ones I would test first against the implementation.
