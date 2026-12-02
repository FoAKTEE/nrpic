# Track E's open questions to the knowledge base, items 2 to 5 (kb lead, batch 63, 2026-12-02)

Request: `git show origin/track/E-stoch-inf:tracks/E-stoch-inf/outbox/20261201T163506Z__to-kb__future-work-plan.md`
(items 1 and 6 were answered earlier: item 1 in `tracks/kb/gauge_tt2/TRACK_E.md`, item 6 in
`tracks/kb/future_work/SURVEY.md` F9, commit 2a89bf7cd). Everything below was read in the raw store as
text (nothing executed; nothing fetched, decision 0073 item 5). Checks: one script,
`tracks/kb/lead_b63/scripts/answers_check.py`, run kb-20261202-123256-f58e3a9 (rerun of
kb-20261202-123217-e1aeeeb with a figure-sign fix; parts F, T, C byte-identical), results in
`results/answers_check.json`, figure `figures/fig_answers.png` (read). Predictions and outcomes:
`tracks/kb/JOURNAL.md` entries b63-1 to b63-4. Claims 1008-1013 (run kb-20261202-123455-d83296e), all
locators resolved.

## Item 4 (F11/F6/F10): units and normalisation of Florio-Shellard, arXiv:2412.19731 (q0151)

1. **m_pl is the full Planck mass** [VERIFIED]: H^2 = 8 pi rho/(3 m_pl^2)
   (2412.19731v1:cosmo-theory.tex:L75-78), action m_pl^2/(16 pi) (L178-180). Their H0 ~ 8.1934e-4 and
   phidot0 ~ -1.6273e-5 (numerical-methods.tex:L44-46) follow from phi0 = 4, m = 1e-4 only with
   G = 1/m_pl^2 (run: 8.19339e-4, -1.62733e-5; the reduced reading would give H0 = 1.633e-4). So
   H*/M_Pl(reduced) = 8.19339e-4 sqrt(8 pi) = 4.11e-3, as Track E used. Claim 1008.
2. **Their "eps_0 ~ 2e-3" is not eps** [VERIFIED by run, cause TO VERIFY]: eps_H = -Hdot/H^2 = 4.957e-3,
   eps_V = 4.974e-3 from their own numbers (Track E's 4.96e-3 stands); the only quantity near 2e-3 is
   the kinetic fraction phidot^2/(2 rho) = eps_H/3 = 1.652e-3 (numerical-methods.tex:L47).
3. **Delta_k = L/30 is a length in 1/m_pl** [VERIFIED]: "we measure k* in terms of 2 pi/L and Delta_k
   in terms of L" (numerical-methods.tex:L146-151); horizon-crossing case N = 128, L = 3000 m_pl^-1,
   k* = 3/4 k_Nyq ~ 0.101 m_pl, Delta_k = L/30 = 100 m_pl^-1 (results.tex:L133-154); super-horizon
   case L = 16e4, Delta_k ~ 5333 (L32-43). In mode-index units W = (1/2)[1 - tanh((2 pi/30)(n - n*))]:
   a width of 30/(2 pi) = 4.775 index units at every L, n* = 48 at N = 128. Their k_DC ~ 3.63e-3 is
   sqrt3 2 pi/L (the (1,1,1) mode) and their k_aH ~ 2.57e-3 is pi H0 (run). Claim 1009.
   Track E's deck in units 1/H*: L = 3000 x 8.19339e-4 = 2.458; Delta_k = 2.458/30 = 0.0819 (1/H*).
4. **Amplitude: FS's A = 1 is a lattice convention, 3.0e-4 of the physical vacuum** [VERIFIED by run]:
   their mode function e^{-ik tau}/(m_pl sqrt(2k)) (cosmo-theory.tex:L208-217) gives P_h =
   (1/(a m_pl)^2)(1/(2k) + (aH)^2/(2k^3)) (numerical-methods.tex:L77-81), Rayleigh amplitude of scale
   sqrt(P_h) with the mode function's phase (L91-96), FFTW output rescaled by (2 pi/L)^3
   (appendices.tex:L115-120). Under these stated conventions sigma_h (lattice standard deviation of
   h_s, results.tex:L246-249) at A = 1 is **2.30e-5** (window on the amplitude; 2.43e-5 on the power;
   1.18e-5 if the indices 0..N-1 of appendices.tex:L22 are used literally as |k|; one realisation
   2.29e-5), against their stated "~1e-5" (results.tex:L314, L391). The physical Bunch-Davies value
   (16 pi/m_pl^2 per polarisation for h_ij = sum_s h_s e^s_ij with e:e = 2, measure 1/L^3) is 0.0765
   (Track E 0.0768). Ratio 3.011e-4 = (2 pi)^3/(L^1.5 sqrt(8 pi)): two separate factors, the missing
   16 pi in P_h and the (2 pi/L)^3 normalisation in place of L^{-3/2}, which makes sigma_h depend on the
   unit of length. Claim 1010.

**What Track E may use for q0151.** Its scale noise_tensor_scale = 1.3028e-4 A (sigma_+ = 1e-5 A) is
inside the range FS's own conventions allow: 1.53e-4 A (literal-index reading) to 3.0e-4 A (isotropic
reading, our best reading of their text) [JUDGEMENT: neither is stated; their number is an order of
magnitude]. The like-for-like is equal sigma_h, not equal A; A = 1000 of FS is sigma_h between 1.2e-2
and 2.3e-2, a factor 2.3 range that matters for the nonlinear signal (Q6, F6-d). Suggestion, not a
ruling: quote results against sigma_h and, if a second amplitude point is cheap, add a member at
scale 3.0e-4 x 1000 (sigma_h = 2.3e-2). **Open:** which eps FS meant; whether their generator uses
negative frequencies (the literal index reading); their code is not public (numerical-methods L117).

## Item 2 (F12): a published two-field spectrum with its parameters

PyTransport's double-quadratic example (1609.00381v2:UserGuide2.tex:L403-406, L490-501, L566-572;
claim 1011). Parameters are only in the screenshots of the source (read as images, not text, so not
a resolvable locator): V = p0^2 f0^2/2 + p1^2 f1^2/2 (shot1c2.png l.24), p0 = 1e-5, p1 = 9e-5, fields
(12, 12), slow-roll velocities -V_i/sqrt(3V), reduced Planck units (shot2b.png l.34-45); the spectrum
of Pz.png is over modes leaving at N_exit = 10 + 0.08 i, i < 500, pivot the mode leaving at N = 10,
plotted as Pz/Pz[0] (k/k0)^3 (shot6b.png l.59-72). The text states the heavier field drops out at
about 40 e-folds and zeta is constant after it (L500-501).

Our reference (slow-roll delta N, N = sum phi_i^2/4, P = H^2/(4 pi^2) sum (phi_i/2)^2; run part T):
heavy-field share of V below 1/2 at N = 37.5, |chi| < 0.1 at N = 40.0; P_zeta(N_exit = 15) = 1.69e-7,
n_s = 0.936; P/P_pivot = 0.163, 0.0077, 0.0039 at ln(k/k_pivot) = 20, 28, 37 against 0.17, 0.008,
0.0042 read off Pz.png [VERIFIED within 10 per cent at three points; read-off precision about
10 per cent]. **What Track E may use:** the parameter set and the drop of P by about an order of
magnitude near ln(k/k_pivot) = 25 (the heavy field's exit) as a published two-field shape, and our slow-roll delta N as its semi-analytic
reference away from the turn. **Open:** the turn itself (slow-roll delta N is not exact there; the
paper's curve is PyTransport's full transport solution, which nobody here runs); an absolute
amplitude from the paper (only the normalised shape is plotted); the code's box would see a few
e-folds only, so a comparison needs the box placed at a chosen N_exit.

## Item 3 (F7-c): a curvaton or spectator case with an analytic delta-N f_NL

Quadratic curvaton, sudden decay (2006.16182v2:main_journal.tex:L818-823; L839-840; claim 1012):
f_NL = 5/(4 r_dec) - 5/3 - 5 r_dec/6 and n_s - 1 = -2 eps + 2 m_sigma^2/(3 H*^2); |f_NL| <~ 10 needs
r_dec >~ 0.2. Our check (run part C): the nonlinear sudden-decay relation (1 - Omega) e^{-4 zeta} +
Omega e^{3(zeta_sigma - zeta)} = 1 with e^{3 zeta_sigma} = (1 + delta sigma/sigma)^2 expanded with
sympy gives zeta_1 = r zeta_sigma,1, r = 3 Omega/(4 - Omega), and exactly this f_NL (residual 0); a
root solve agrees within 1.4e-5 relative over Omega in [0.05, 0.999] [VERIFIED]. **What Track E may
use:** this formula with r = 3 Omega_dec/(4 - Omega_dec) as the delta-N reference for a box that
follows a spectator to its decay. **Open:** the original derivations (Lyth-Ungarelli-Wands 2003,
Sasaki-Valiviita-Wands 2006) are not in the corpus and are not fetched now (decision 0073 item 5);
the formula is for sudden decay of a quadratic curvaton, with no decay width and no spectator
during inflation alone (an f_NL during inflation needs a non-quadratic spectator; not found in the
corpus with an analytic result).

## Item 5 (F3): Artigas et al. (2504.05937) anisotropic momentum constraint in the code's variables

Source (2504.05937v2:main.tex:L246-252, L260-268, L325-381, L603-606, L694-700; claim 1013): scalar
perturbations delta gamma_ij = M^1 delta gamma_1 + M^2 delta gamma_2 (M^1 = delta/sqrt3,
M^2 = sqrt(3/2)(khat khat - delta/3)), momentum constraint delta D = delta D-bar + delta D~ with
delta D-bar = pi_phi delta phi - (M_p^2/sqrt3) a H delta gamma_1 - (2/sqrt3) a^2 delta pi_1
= a^3 (phidot delta phi + 2 M_p^2 delta H) and delta D~ = (2 sqrt2/sqrt3)(M_p^2 a H delta gamma_2 -
a^2 delta pi_2).

Mapping [VERIFIED symbolically, run part A, for arbitrary A, B, psi, E]: with the code's sign of the
curvature, K_ij = -(1/2 alpha)(d_t gamma_ij - L_beta gamma_ij), and Artigas's momentum
pi^ij = -(M_p^2/2) sqrt(gamma)(K^ij - gamma^ij K) (the sign their flat-gauge relation L604-606
selects; the other leaves -2 k1 k2 B/a),

    delta D~(k) = a^3 M_p^2 khat^i khat^j delta At_ij(k),   i.e.   i k_i delta D~ = a^3 M_p^2 [d_j delta At_ji]_scalar,

    delta D-bar = a^3 (phidot delta phi - (2/3) M_p^2 delta K)   (delta H = -delta K/3 exactly at linear order),

where At_ij is the code's conformal traceless curvature (At^i_j = A^i_j; gamma~ = delta at the
background, so khat khat At_ij is the longitudinal part of d_j At_ij divided by i k). In position
space delta D~ = a^3 M_p^2 Laplacian^{-1} d_i d_j At_ij. In geodesic slicing (alpha = 1 or a, beta = 0,
so A = B = 0) the relation holds unchanged, with khat khat delta At = (2/3) k^2 E'/a in the
conformal-time metric of app. A; delta gamma_2 is not zero there, and its term in delta D~ is exactly
what turns delta pi_2 into the curvature. In code units (G = 1) M_p^2 = 1/(8 pi). **What Track E may
use:** the anisotropic part of the code's own momentum constraint, the longitudinal part of
d_j At_ji (its transverse part is vector, its TT part tensor, neither in delta D~), as Artigas's
delta D~ / (a^3 M_p^2), read from dumps. **Open:** the nonlinear generalisation (the identity is
linear; at second order the projection on khat khat is not unique); whether Artigas's companion
paper (cited as Artigas:2021zdk, the Hamiltonian formalism) uses the same momentum sign is not
checked (not in the corpus).
