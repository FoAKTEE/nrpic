# The future work of the two stochastic-inflation papers: what is published, what to compare with

kb package `future_work`, batch 48a, 2026-12-01 (decision 0058). For Track E (plan
`tracks/E-stoch-inf/future/PLAN.md`), core (source items F2, F9, F12) and orch. Paper A =
arXiv:2401.08530 (`Stochastic_Inflation.tex`), paper B = arXiv:2512.14649 (`PRD_v2.tex`); item
numbers and their locators are those of decision 0058.

Labels. [VERIFIED] = read by this package at the locator given (or computed in run
kb-20261201-133140-7d6c2c8, "run R"); [BACKGROUND] = standard result stated in a corpus paper at
the locator; [JUDGEMENT] = this package's reading, estimate or ranking; [TO VERIFY] = not checked
here. Locators are `<arXiv id><version>:<file>:L<lines>` of the sources under `kb-data/raw/arxiv/`
(read-only; nothing of them is in git). Tensor-sector results already surveyed in
`tracks/kb/tensor_sota/SOTA_TENSOR.md` (claims 937-953) are referred to, not repeated. Claims of
this package: 954-987 (working database `kb-data/db/kb.sqlite`, run kb-20261201-134435-ae382d4; not
yet in a snapshot).

Each section: (a) reference results; (b) one line "reference exists"; then what a like-for-like
run needs. The table at the end collects (c).

---

## F1. Transverse projection of the anisotropic sector: scalar-induced GWs from a Bunch-Davies vacuum evolved in stochastic NR (B L562)

(a) Reference results
- Paper B states the extraction as future work: "applying the transverse projector will yield the
  first extraction of scalar-induced gravitational wave power from a Bunch-Davies vacuum evolved in
  stochastic NR" (2512.14649v2:PRD_v2.tex:L562); the thesis repeats it (2610.32592v1:chap_SINR.tex:L291).
  No TT-projected spectrum from a stochastic NR run is published. [VERIFIED at the locators; "none
  published" bounded by the corpus and the bibliographies of A and B, as in SOTA_TENSOR.md 0.1]
- Second-order formula after inflation (radiation era, Gaussian P_zeta) [VERIFIED, read at the
  lines and reproduced in run R]:
  P_h(eta,k) = 4 int_0^inf dv int_|1-v|^{1+v} du [(4v^2-(1+v^2-u^2)^2)/(4vu)]^2 I^2(v,u,x) P_zeta(kv) P_zeta(ku)
  (1804.08577v2:2ndOrderGW_rev.tex:L207-209), with the late-time oscillation average
  Ibar^2_RD = (1/2)[3(u^2+v^2-3)/(4u^3v^3x)]^2 {[-4uv+(u^2+v^2-3) ln|(3-(u+v)^2)/(3-(u-v)^2)|]^2
  + pi^2 (u^2+v^2-3)^2 Theta(u+v-sqrt3)} (L300-301) and Omega_GW = (1/24)(k/aH)^2 Pbar_h (L154).
  - Delta peak P = A delta(ln k/k_*): closed form L320-323, zero at k = sqrt(2/3) k_*, logarithmic
    resonance at k = (2/sqrt3) k_*, cutoff at 2 k_* (L327). Run R reproduces the closed form through
    the general kernel to 6.7e-14 relative.
  - Flat P = A: Omega_GW = 0.8222 A^2 (L349); run R gives 0.82224356 A^2 (5e-9 from the value in
    the source comment).
- Peaked spectra of the USR kind:
  - steepest growth of P_zeta in single-field inflation is k^4 after transients
    (1811.11158v3:USR_draft_181211.tex:L111, L165) [VERIFIED];
  - for a broken power law (n_IR, n_UV) the review 2109.01398 gives an IR tail
    Omega ~ 12 A^2 [1/(2n_IR-3) + 1/(2n_UV+3)] (k/k_p)^3 ln^2(k/k_p) (template_review.tex:L1011-1014),
    a UV tail (1/12) A^2 F(n_UV)(k/k_p)^{-2n_UV} with F ~ 41 + 16 n_UV^2/sqrt(16-n_UV^2) for
    n_UV < 4 (L1017-1028), and for a broad log-normal (Delta > 1) Omega_peak ~ 0.125 A^2/Delta^2
    (L985-988, from Pi-Sasaki). Run R confirms the tail SHAPES (k^3 ln^2 k; k^-4 for n_UV = 2) but
    finds my KT-normalised Omega at 0.21 (IR) and 0.26 (UV) of these formulas and 0.83 of the
    log-normal value; with n_UV -> 0 the review's UV formula gives 3.42 A^2 against KT's 0.8222 A^2.
    So the review's tail amplitudes are not usable as written with P_R. Use KT (and run R) for
    amplitudes. [VERIFIED numbers of run R]
    WITHDRAWN on 2026-12-02 by the kb lead (batch 62), at the request of kb/gauge_tt2 (README
    "Requests", JOURNAL entry 2, prediction P9 refuted): the earlier wording continued "the review
    writes its kernel integral with P_Phi (L721-722) and (2/3)^4 = 0.198 would account for the IR
    ratio. [VERIFIED numbers of run R; the normalisation cause is TO VERIFY]". That sentence no
    longer stands. Run S of gauge_tt2 (kb-20261202-092032-3a4a920) finds the review's own chain
    (L527, L679-688 with the conversion L739) equal to KT, and the quoted tail formulas (taken from
    Atal et al., L999) about 4 times KT, not (3/2)^4 = 5.06 times: UV fit over exact KT 4.34, 4.18,
    3.89, 3.82 for n_UV = 0.5, 1, 2, 3; leading IR coefficient 12 (L1012) against 16/5 (claim 1006).
    The cause of the factor 4 is a [JUDGEMENT] of gauge_tt2 (a P_h of the h_ij/2 convention inserted
    into an Omega of the h_ij convention, L213) and stays [TO VERIFY] in Atal et al., which is not in
    the corpus.
  - Exact USR-type example, Starobinsky's linear potential (Lambda = A_+/A_- = 1700,
    P_IR = 8.5e-10; analytic linear spectrum 2405.10692v2:draft_JCAP.tex:L748-754): run R gives a
    dip at k = 0.038 k_0 (P = 1.0e-3 P_IR), growth up to k^4.5 locally, maximum P = 6.40e-3 at
    3.07 k_0, oscillating plateau 2.43e-3; the radiation-era Omega_GW peaks at 1.72e-5 at 3.46 k_0
    and tends to 0.8222 P_UV^2 (1.05 of it at 20 k_0). [VERIFIED in run R; a semi-analytic
    reference, not a published number]
- Inflation-era SIGW: only the lattice of Caravano, Franciolini, Renaux-Petel (no metric
  perturbations, large-NG case only, not converged; its perturbative counterpart diverges and needs
  a cut-off) - claims 947-949, SOTA_TENSOR.md rows 12-13. [VERIFIED there]
- Covariant TT projection for second-order tensors: 2111.09163 (named by Florio-Shellard for runs
  with scalars) and gauge dependence of induced GWs 1912.00785 [abstract level; TO VERIFY before
  core uses them].

(b) Reference exists: exact limit after inflation (KT kernel, closed forms); none for the
inflation-era TT power from stochastic NR (new result).

Like-for-like: a TT projector consistent with the stencil (SOTA_TENSOR.md section 3); the anisotropic
spectra of paper B's Fig. specAK reproduced first with tensor sources off; then P_h^TT in the
inflection case. A post-inflation Omega_GW needs the evolution through reheating into radiation,
which a stochastic inflation run does not do; the honest comparison is the TT spectrum on the slice
against the second-order inflation-era kernel, which no source in the corpus gives in a usable form.
[JUDGEMENT]

## F2. Tensor stochastic sources (B L693, A L734-781)

Covered by SOTA_TENSOR.md (claims 937-953): exact linear references (P_T = 2H^2/(pi^2 M^2),
Stewart-Lyth corrections, r, n_T), no published implementation, the convention question (claim 943).
(b) Reference exists: exact limit (linear).

## F3. Isotropic vs anisotropic extrinsic curvature; the anisotropic sector in the momentum constraint during USR (B L572)

(a) Reference results
- Paper B: anisotropic and isotropic power comparable at first; anisotropic decays after crossing in
  slow roll, not in USR; "the striking hierarchy between isotropic and anisotropic expansion that
  characterizes the quadratic case is not present in the USR case"; quantitative comparison left to
  future work (2512.14649v2:PRD_v2.tex:L566-572). [VERIFIED]
- Artigas, Frion, Miranda, Vennin, Wands (2504.05937v2:main.tex): the Hamilton-Jacobi/separate-universe
  "momentum constraint" is only its isotropic part, d_i H = -(1/2M^2) phi_dot d_i phi (L188-191);
  setting it to zero discards the non-adiabatic pressure (L103, L177-178); on large scales the
  anisotropic part of the momentum constraint does not vanish in general,
  D~^(0) = (2 sqrt2/sqrt3)(M^2 a H dgamma_2^(0) - a^2 dpi_2^(0)) (L375-381); in USR
  dP_nad+^(0) = -2 V_phi and is a growing mode, while in slow roll it decays as H a^-3 (L575, L620);
  hence the HJ approach may fail in USR (L639). [VERIFIED]
- Cruces and Germani (2107.12735v2:Stochastic_PRD.tex): discarding the momentum constraint errs at
  next-to-next-to-leading order in eps1 in slow roll but at leading order beyond slow roll
  (L339-343). [VERIFIED]
- Tomberg, constrained stochastic inflation (2210.17441v2:main.tex:L132-134): "no consensus in the
  community"; in practice the momentum constraint is followed for modes that are frozen and squeezed
  at the coarse-graining scale. [VERIFIED]
- Gradient-corrected separate universes: Artigas-Pi-Tanaka extended delta N with spatial curvature
  describes USR from horizon exit (2408.09964v2:main2025-05-21.tex:L73-76); Jackson et al.: SU fails on
  a finite range of super-Hubble scales at a sudden SR-to-USR transition (2311.03281v2:main.tex:L147);
  Briaud-Kawaguchi-Vennin add gradient interactions to stochastic inflation, with a "pullback" that
  damps first-passage tails (2509.05124v2:main.tex:L68). Tanaka-Urakawa g-delta N with anisotropic
  backgrounds (2408.13673, 2309.08497) [abstract level; TO VERIFY]. [VERIFIED for the others at the
  abstract lines]

(b) Reference exists: exact limit only in linear theory (the anisotropic momentum-constraint part
and dP_nad in USR, Artigas et al.); no published nonlinear 3D comparison besides paper B's Fig.
specAK (which is the reference to reproduce, then extend: new result).

Like-for-like: paper B's two scenarios with scalar sources only; spectra of K, K~ and
sqrt(3 K~_ij K~^ij/2) as in specAK; then the ratio of the anisotropic to the isotropic terms of the
momentum constraint per k bin, compared with the linear dP_nad of Artigas et al. evaluated on the
same background. [JUDGEMENT]

## F4. Other inflationary histories (B L520)

(a) Published histories with parameters and a spectrum or statistic, ordered by how cheaply they run
on a 256-cell box with paper B's design (modes enter over ln(N/4) = 4.2 e-folds, k_max = N k_sigma/4,
2512.14649v2:PRD_v2.tex:L509-512, L716-720) [ordering is a JUDGEMENT]:

1. Starobinsky's linear potential (kink in the slope). V = V0 + A_+(phi-phi0) for phi > phi0,
   V0 + A_-(phi-phi0) below (2405.10692v2:draft_JCAP.tex:L683-692); STOLAS parameters
   H0 = 1e-5 M_Pl, A_+ = sqrt(9 H0^6/(4 pi^2 x 8.5e-10)), A_- = A_+/1700, (phi_i, pi_i) =
   (1.93e-2, -5.45e-7), end surface phi = -1.87e-2 (L745); exact linear spectrum L748-754;
   lattice-stochastic delta N one-point PDF fitted by a Gaussian of sigma_zeta = 0.095, peak
   n_* = 4.47 (L758-760); importance-sampled PBH abundance (abstract L186-190). Three-slope version
   with slopes v1, v1/850, v1/2, phi0 = 0.0193, H0 = 1e-5 and a nonlinear shear-free lattice:
   f_NL^(1pt) = (5/18) S_3 tends to 5/2 for modes exiting in USR (2604.00978v3:main.tex:L939-944,
   L745-750, L1074-1078). [VERIFIED] Cheapest: same H0 as paper B, analytic linear reference,
   feature (dip to first maximum) spans ln(3.07/0.038) = 4.4 e-folds (run R), two published
   nonlinear statistics.
2. Higgs-like inflection (paper B's own USR case): V = Lambda v^4 (phi^2/3)(3phi^2 + 2 sqrt2 phi v
   + 6 v^2)/(3 phi^2 + 2 v^2)^2, Lambda = 1.86e-6, v = 0.198 M_Pl, phi0 = -1.2 M_Pl
   (2502.06783v3:main_V2PRD.tex:L576-581); spectra in paper B (Fig. usr_spec). Already run by Track E.
   [VERIFIED]
3. Transient USR built from eta(N) (Caravano, Franciolini, Renaux-Petel I): eta(N) = tanh steps with
   eta_II = 3.5, 3, 4.5 (cases I-III), eta_III = -0.5, delta N = 0.5, Delta N = 2.6 + 0.29 log10
   P_max (case I) etc. (2410.23942v3:main.tex:L146-158, L189-220); potential reconstructed from
   V(N), phi(N) with phi(N_CMB) = 3.5, V(N_CMB) = 3.2e-9 (L245-264); 512^3 lattice without metric
   perturbations (L447-451, L475); nonlinear corrections 5-20 % at P_max = 1e-3-1e-2 and the
   relation phi_dot = phi_dot_tree (1 + sqrt(P_max)) at the end of USR (L83, L594). [VERIFIED]
   Needs a tabulated potential; the lattice reference omits metric perturbations (see F5).
4. Paper A's plateau plus cubic: V = V0 up to phi_c = 9.056, V0[3(phi/phi_c)^2 - 2(phi/phi_c)^3]
   beyond; phi_b* = 10, pi_b* = -2.0001, H* = 1e-5, noise between 2 and 6 e-folds; 50 000 Langevin
   paths in uniform-field gauge give exponential tails, skewness and kurtosis
   (2401.08530v2:Stochastic_Inflation.tex:L842, L847, L871-875). [VERIFIED] A separate-universe
   result; a mesh run tests it (F11).
5. Gaussian bump on a KKLT-type base: V = V0 phi^2/(M^2+phi^2)[1 + A exp(-(phi-phi0)^2/(2 sigma^2))]
   with (A, sigma, phi0) = (1.876e-3, 1.993e-2, 2.005), (1.17e-3, 1.59e-2, 2.188),
   (3.502e-4, 8.818e-3, 2.713) m_p for three PBH masses (1911.00057v3:PBH_arxiv3.tex:L618-626,
   L700-723); M and V0 not read here [TO VERIFY]. Cited by paper B (L528). Needs a long background
   run to the feature.
6. Constant-roll hilltop V = V0(1 + eta_V phi^2/2) (2606.09690v1:main.tex:L268-271): spectral-method
   Fokker-Planck solution; the exponential tail flattens and forms a peak near a maximal Delta N
   (L47). A one-dimensional stochastic reference, no lattice. [VERIFIED at the lines]
7. Strong resonance on quadratic: V = m^2phi^2/2 + Lambda^4 W(phi-phi_c)(cos((phi-phi_c)/f) - 1),
   alpha = 10, b = 1.32, beta = 2 (2502.06783v3:main_V2PRD.tex:L676-690); NR with initial data
   only. Expensive in time step (ten oscillations per e-fold). [VERIFIED]
- A step in the potential (Starobinsky 1992; Adams et al.) is cited by the SIGW review for
  oscillatory features (2109.01398v2:template_review.tex:L1096); no source with parameters fetched.
  [TO VERIFY]

(b) Reference exists: exact linear limit for 1 and published nonlinear lattice/stochastic statistics
for 1, 3, 4, 6; published NR for 2 and 7.

## F5. Non-perturbative experiments; USR and PBH production; the debates resting on the removed approximations (B L543, L587)

(a) Reference results
- Exponential tail from quantum diffusion. Flat well of width Delta phi_well: P(zeta_cg) ~
  exp[-pi^2 zeta_cg/(4 mu^2)] (1707.00537v3:PBH.tex:L572-576) with mu^2 = Delta phi_well^2/(v0 M^2),
  v = V/(24 pi^2 M^4) (L164, L630); the power and the inverse log of the PBH mass fraction are of
  order mu^2; no more than about one e-fold may be spent diffusion-dominated (L784). In USR the same
  decay rate Lambda_0 = pi^2/(4 mu^2), mu = 2 sqrt2 pi Delta phi_well/H, independent of the initial
  velocity (2101.05741v3:USRStochastic.tex:L234, L521, L641). Tails are generic, with rates Lambda_n
  independent of the field value (1912.05399v3:StochaTail.tex:L231, L964); inflection-point
  potentials overproduce PBHs unless slow roll is violated (L75). [VERIFIED]
- Abundances: stochastic effects in USR raise the PBH abundance by about 1e5 over the Gaussian
  estimate (2012.06551v3:stoc_letter_arXiv_v3.tex:L100), by O(10)-O(1e8) depending on mass, and the
  H-only noise approximation errs by orders of magnitude either way (2111.07437v3:stoc_arxiv_v3.tex:L151);
  compaction functions from stochastic patches are spiky: up to 1e9 (2312.12911v2:coll_letter_arxiv_v2.tex:L111)
  and up to 36 orders of magnitude with convergence issues of the mass function
  (2510.09303v2:coll_arxiv_v2.tex:L163). [VERIFIED at the abstract lines]
- Methods with benchmarks: importance sampling of first-passage times, benchmarked on quadratic
  inflation, tails not always exponential (2206.11234v2:main.tex:L143); 2D phase-space version with
  a Bessel ansatz for the noise after a sudden USR transition (2410.13683v2:main.tex:L156);
  constrained stochastic inflation, 1e9 faster (2210.17441v2:main.tex:L61-62); STOLAS lattice
  stochastic delta N (2405.10692v2:draft_JCAP.tex:L186-190). [VERIFIED]
- Non-Gaussian tails without stochastic inflation from delta N in USR (2406.02417v2:main.tex:L130-133);
  nonlinear phi-to-zeta mapping on the USR lattice strongly enhances the positive tail and marks
  where the perturbative gauge transformation fails (2506.11795v2:main.tex:L85-87). [VERIFIED]
- Points of disagreement [VERIFIED that each side says so at the locators; which is right is open]:
  1. Separate universe at sudden transitions: fails on a finite range (2311.03281 L147) vs.
     repaired by curvature (2408.09964 L73) or gradient terms (2509.05124 L68); paper B claims its
     gradient-enabled stochastic NR is "unprecedented" here (PRD_v2.tex:L530).
  2. Backreaction and nonlinearity at large P: lattice finds 5-20 % corrections at P = 1e-3-1e-2
     (2410.23942 L83); paper B finds the USR spectrum "seemingly not as" far from linear at
     Delta[R] ~ 0.1-1 (PRD_v2.tex:L536); and 2606.14853 shows that FLRW lattices without metric
     perturbations do not freeze super-Hubble modes (P decays as H^4 in slow roll, more in USR) and
     distort USR spectra (2606.14853v2:Manuscript.tex:L122, L151-155, L250-254), which bears on the
     lattice side of the comparison; Caravano et al. argue gravitational backreaction is negligible
     for |3 - eta| >> eps (2410.23942 L363-370).
  3. One-loop corrections from USR to CMB scales: "existence and magnitude ... still under debate"
     (2410.23942v3:main.tex:L745), not addressable in their box.
  4. Ito vs Stratonovich and the zoom-in scheme: they differ in the Markovian limit, coincide in the
     full non-Markovian setup (2411.12465v3:main.tex:L518); the thesis notes the difference is
     negligible for paper A's lapse equation (2610.32592v1:chap_SIGR.tex:L634).
  5. Momentum constraint (F3).

(b) Reference exists: exact limit for the tail rate in the diffusion-dominated flat or USR well
(separate-universe assumption); published simulations (lattice, stochastic delta N) for PDFs and
abundances; none in full GR with gradients (new result).

## F6. Fully non-linear primordial GWs, scalar-induced included (B L587)

(a) Reference results: full-GR vacuum tensors from initial data (Florio-Shellard 2412.19731,
claims 944-946: MS evolution over 7 e-folds, constraint violations of order sigma_h^2, second-order
convergence, non-Gaussian onset above amplitude factor 100); post-inflation SIGW formulas of F1
(KT; run R) and the lattice comparison of 2604.03628 (agreement at small Omega, order-one deviations
at large amplitude, failure for large NG; claims 948-949); in slow roll the scalar-induced tensor
power is of order P_R^2 against the vacuum P_T (SOTA_TENSOR.md section 2, estimate). [VERIFIED
there]
(b) Reference exists: exact limit (linear vacuum tensors; second-order SIGW after inflation);
published simulation for vacuum tensors in full GR (initial data only); none for nonlinear SIGW
during inflation with metric (new result).

## F7. Non-Gaussianity of a new kind: extra scalars or the tensor sector (B L587)

(a) Reference results
- Tree-level three-point functions of single-field slow roll (Maldacena, astro-ph/0210603v5:main.tex):
  scalings <zeta zeta zeta> ~ (H^4/M^4)(1/eps), <zeta zeta gamma> ~ (H^4/M^4)(1/eps),
  <zeta gamma gamma> ~ H^4/M^4, <gamma gamma gamma> ~ H^4/M^4 (L534-547);
  <gamma^s zeta zeta> = (2pi)^3 delta (1/prod 2k_i^3)(rho_dot^4/M^4)(rho_dot^2/phi_dot^2)
  eps^s_ij k_2^i k_3^j 4I (L1934-1941), I = -k_t + sum_{i>j} k_i k_j/k_t + k_1k_2k_3/k_t^2
  (L1947-1954), eps^s_ij eps^s'_ij = 2 delta_ss';
  <zeta gamma^s2 gamma^s3> = (2pi)^3 delta/prod(2k_i)^3 (rho_dot^4/M^4)[-k_1^3/4 + k_1(k_2^2+k_3^2)/2
  + 4 k_2^2 k_3^2/k_t] eps^s2_ij eps^s3_ij, squeezed limit ~ -n_t <zeta zeta><gamma gamma>
  (L2005-2030); <gamma gamma gamma> = (2pi)^3 delta (rho_dot^4/M^4)(1/prod 2k_i^3)(-4)
  eps eps eps t_ijl t_i'j'l' I, t_ijl = k_2^i delta_jl + k_3^j delta_il + k_1^l delta_ij
  (L2058-2071), with rho_dot = H. [VERIFIED; source fetched today, not ingested]
- USR local shape: f_NL -> 5/2 for modes exiting in USR, measured on a lattice through the one-point
  estimator f_NL^(1pt) = (5/18) S_3, g_NL^(1pt) = (25/216) S_4 - 2 f_NL^2 (2604.00978v3:main.tex:
  L735-750, L1074-1078); the authors call it a diagnostic, not a bispectrum (L752, L759). [VERIFIED]
- Tensor sector in full GR: only skewness and kurtosis of h_+, h_x have been measured, as a proxy for
  the bispectrum (2412.19731v1:results.tex:L364-367, L401); direct tensor bispectra and mixed
  <zeta zeta gamma> are announced for future work with the MODAL pipeline (results.tex:L409;
  summary.tex:L19-22). The NR inflection case of paper B's group shows skewness and kurtosis of the
  scalar sector (2502.06783v3:main_V2PRD.tex:L598). [VERIFIED]
- Estimators for 3D boxes: none read here beyond the one-point ones; binned or modal bispectrum
  estimators exist in the CMB/LSS literature (MODAL named above) [TO VERIFY; not in the corpus at
  locators].

(b) Reference exists: exact limit (tree-level Maldacena shapes and amplitudes, consistency
relations; f_NL = 5/2 in USR); no published measurement of a tensor or mixed bispectrum from a 3D
simulation (new result).

Like-for-like: an estimator verified first on a field with a known bispectrum (a local-type
zeta_G + (3/5) f_NL zeta_G^2 map on the same grid), then <zeta zeta zeta> of the USR run against
f_NL = 5/2 in the squeezed limit, then <zeta zeta gamma> against Maldacena with tensor sources on.
Amplitudes: with H = 1e-5 M_Pl, <gamma gamma gamma> ~ P_T^2 ~ 4e-22 in units of the shape function,
so a slow-roll tensor bispectrum is far below lattice noise; only USR or extra-field cases can give
a measurable signal. [JUDGEMENT]

## F8. Regimes where quantum diffusion dominates (B L587)

(a) Reference results: the flat-well and USR-well exact PDFs (elliptic theta functions, tails as in
F5; 1707.00537 L560-576, 2101.05741 L519-521); classicality criterion eta_class (1707.00537 L784);
review of quantum diffusion and PBHs (2402.12672v3:SpringerBook.tex:L93); "Inflation is always
semi-classical: diffusion domination overproduces PBHs" (Rigopoulos and Wilkins, JCAP 2021/12/027,
cited at 2401.08530 bib) [TO VERIFY: not read]; the thesis has a preliminary, unpublished section on
diffusion domination and eternal inflation with a proxy of quantum vs classical increments of
(phi, Pi, H) and the remark that kinetic diffusion comes first (2610.32592v1:chap_SINR.tex:L304-360,
conclusion.tex:L20). [VERIFIED at the lines]
(b) Reference exists: exact limit (separate-universe flat/USR wells); none in full GR (new result).

Like-for-like: a plateau of width Delta phi with mu ~ 1 (Delta phi ~ H/(2 sqrt2 pi) ~ 1e-6 M_Pl for
H = 1e-5) and a steep exit; the box holds about (k_max/k_min)^3 = 64^3 ~ 2.6e5 Hubble patches at the
end, so a tail can be followed only to about 1e-5 in probability without importance sampling; the
comparison is the one-point PDF of coarse-grained zeta (delta N on the end surface) against
exp[-pi^2 zeta/(4 mu^2)]. [JUDGEMENT]

## F9. A stochastic integration scheme of proper order instead of RK4 applied to the kicks (B L711)

(a) Reference results
- Paper B names Burrage, Burrage, Higham, Kloeden, Platen (PRE 74, 068701, 2006; naive RK on the noise
  gives Euler-Maruyama order) and Roessler (SIAM J. Numer. Anal. 2010), as used by Cruces and Germani
  (2512.14649v2:PRD_v2.tex:L711; bib mybiblio.bib:L3475-3495). Neither is on arXiv; not read.
  [VERIFIED that B names them]
- Cruces-Germani print the additive-noise SRK step (2107.12735v2:Stochastic_PRD.tex:L793-855):
  Y_{n+1} = Y_n + sum alpha_i a(t_n + c0_i h, H_i) h + sum (beta1_i I_(1) + beta2_i I_(1,0)/h)
  b(t_n + c1_i h), H_i = Y_n + sum_j A0_ij a(.) h + sum_j B0_ij b(t_n + c1_j h) I_(1,0)/h, with
  c0 = (0, 1, 1/2), A0 rows (), (1), (1/4, 1/4), B0 rows (), (0), (1, 1/2), c1 = (1, 0, 0),
  alpha = (1/6, 1/6, 2/3), beta1 = (1, 0, 0), beta2 = (1, -1, 0); I_(1) = int dW,
  I_(1,0) = int int dW ds, sampled as I_(1) = U1 sqrt(h), I_(1,0) = h^{3/2}(U1 + U2/sqrt3)/2; they
  call it strong order 1.5 (L793) and show naive RK3 behaving like Euler-Maruyama (L857-862).
  [VERIFIED]
- Run R [VERIFIED by computation]: on dX = -2X dt + b(t) dW with exact reference, b(t) =
  0.5(1 + 0.5 sin 2 pi t): Euler-Maruyama strong order 1.00, RK4 with the increment held over the
  stages 1.00, the printed SRK 1.02, the SRK with beta2 = (-1, 1, 0) 2.00; with constant b both SRK
  variants 2.00; with a cubic drift the printed SRK 1.02 and the reversed one 1.93. The printed
  beta2 sign therefore loses the order for any time-dependent noise amplitude (paper B's window makes
  the amplitude time-dependent), and the printed E(I_(1)^2) = h_n^2 (L845) is a misprint for h_n (their sampling rule L853 has variance h_n).
  [the reading as misprints is a JUDGEMENT; Roessler's original table TO VERIFY]
- Paper B's own scheme integrates the source S_k(t) alpha_k over the step and adds it to every RK4
  stage (PRD_v2.tex:L489-497, L698-711); AthenaK draws alpha_n once (frozen) and integrates the mode
  functions per shell; with `noise = mukhanov_sasaki` it evaluates the sources at every stage with the
  data of that stage's time, and only the `power` model forms the increment once per step and holds it
  over the stages (athenak/src/scalar_field/scalar_field_noise.cpp L66-68 and L769-794 on main;
  corrected by the kb lead on 2026-12-02 after Track E's request, outbox 20261201T163506Z item 6;
  the earlier text said "source held over the stages" for both). With a
  smooth window and once-drawn alpha the forcing is a smooth random function of time, the problem is
  an ODE with random coefficients, and white-noise order theory applies only in the sharp-window
  limit; Tomberg shows Ito and Stratonovich coincide in the full non-Markovian setup
  (2411.12465v3:main.tex:L518). [JUDGEMENT on B and AthenaK; VERIFIED for 2411.12465]
- Order conditions of SRA schemes (Roessler 2010): not read. [TO VERIFY]

(b) Reference exists: exact limit (linear additive-noise SDEs with closed-form solution; run R gives
the observed orders of four steps).

Like-for-like: core's step tested on run R's problems (script `scripts/future_refs.py`, function
`strong_test`) and then the step-size convergence of a paper-B quadratic run at fixed draws, with s
(window sharpness) increased from 5 towards the sharp limit, where any order loss would show.

## F10. Tensor degrees of freedom non-perturbatively, numerically (A L780)

Covered by SOTA_TENSOR.md: no published simulation with stochastic tensor sources; Florio-Shellard is
the closest full-GR tensor run (initial data). (b) Reference exists: exact limit (linear) and a
published simulation (initial-data only); with sources: none (new result).

## F11. Langevin equations in the uniform-field gauge without the long-wavelength Hamiltonian constraint (A L800)

(a) What paper A's section does [VERIFIED at 2401.08530v2:Stochastic_Inflation.tex]: chooses phi =
phi_b(t), beta^i = 0, so N (log volume) and the lapse are the stochastic variables (L798); takes the
long-wavelength Hamiltonian constraint, giving dN/dN_b = sqrt(1 + (alpha^2 - 1)(1 - eps1/3)) (L800-808);
derives the lapse Langevin equation with an Ito correction (L810-830), noise amplitude
sqrt<S^2> = (1/sqrt(2 eps1)) (3/2pi) H/M_Pl (L836-839); solves it at one point with Mathematica's
Stratonovich evolver, 50 000 paths, 0.01 e-fold steps, on the plateau-plus-cubic potential of F4.4
(L836-847); finds exponential tails of lapse and e-fold PDFs and non-Gaussianity that persists
(L871-875); with alpha^3 set to 1 the PDFs are left-skewed (L875); and states that the SUA makes it
valid far from crossing only and that a full NR code is needed (L879).
- Numerical follow-up: none without the approximation. The thesis repeats the section with the same
  long-wavelength approximation (2610.32592v1:chap_SIGR.tex:L589-634) and adds that Ito and
  Stratonovich differ by a drift of order alpha^5 <S^2> (L634). Tomberg's constrained stochastic
  inflation (2210.17441, cited by A at L796) works in the standard delta N formalism, not in
  uniform-field gauge with the lapse equation. [VERIFIED at the lines]
(b) Reference exists: published simulation of the approximated system only (paper A Figs. 1-4);
the complete system: none (new result).

Like-for-like (as decision 0058 asks, a reference outside the source tree): a one-point Langevin
solver of paper A's two equations reproducing its Figs. 1-4 statistics (skewness/kurtosis histories,
tail slopes) on its potential; then the mesh run of the same potential with the full constraints,
with N and alpha read on uniform-phi slices. [JUDGEMENT]

## F12. Several fields with anisotropic sources; modified gravity and EFT of inflation; non-quasi-de-Sitter spacetimes (A L895)

(a) Published:
- Several fields: the thesis sketches the coarse-graining of multifield GR with a field-space metric
  G_IJ and potential V(phi^I) (2610.32592v1:chap_SIbeyondGR.tex:L990-1070); long-wavelength
  multifield stochastic inflation exists (Rigopoulos-Shellard-van Tent 2005, astro-ph/0504508, in the
  corpus without source; others cited at L996). [VERIFIED for the thesis]
- Scalar-tensor theories: stochastic sources for second-order scalar-tensor theories through the
  EFT of dark energy, mapped to Einstein-Gauss-Bonnet, f(R), Damour-Esposito-Farese, non-minimal
  coupling, Horndeski and braiding (2606.07467v2:draft.tex:L61-70; thesis chap_SIbeyondGR L69-917);
  "Stochastic Horndeski inflation is now accessible ... yet to be simulated" (thesis conclusion.tex:L22).
  Higher-curvature stochastic inflation: 2506.21423 [abstract not read; TO VERIFY].
- Well-posedness: modified harmonic gauges make 4-derivative scalar-tensor EFT strongly hyperbolic at
  weak coupling (2003.04327v2:scalar_tensor_letter.tex:L89-91); all polynomial higher-derivative EFTs
  of vacuum gravity admit a well-posed formulation with regularising terms
  (2407.08775v1:Letter.tex:L72-74); first NR inflation beyond GR with GRFolres (cited at thesis
  chap_SIbeyondGR.tex:L963-972). [VERIFIED]
- EFT of inflation: a model-independent single-field Langevin system in the long-wavelength limit
  (thesis eq. at chap_SIbeyondGR.tex:L925-936, citing Choudhury25) whose linearity the thesis
  questions (L941-946); the decoupling-limit pi equation as a route (L948-952). [VERIFIED]
(b) Several fields: reference exists only in the long-wavelength limit (published SI); none in full
GR (new). Modified gravity / EFT of inflation / non-quasi-dS: none.

Open (a well-posed formulation first, decision 0058 item 1c) [JUDGEMENT]: For the EFT-of-inflation
and modified-gravity parts the formulation would be (i) a covariant scalar-tensor theory inside the
Horndeski class (or the 4-derivative EFT) at weak coupling, evolved in modified harmonic gauge (or
CCZ4 with the modified gauge of GRFolres), where strong hyperbolicity is proven; (ii) stochastic
sources from the linear EFT-of-DE coefficients of that theory on the simulated background (2606.07467),
entering the same equations as in GR; (iii) the unitary-gauge EFT of inflation itself has no 3+1
well-posed form, so it would enter only through a covariant completion (Stueckelberg pi, decoupling
limit) - none published. Non-quasi-de-Sitter: the coarse-graining assumes a quasi-dS mode function
and a separation at sigma aH; outside quasi-dS it needs "rigorous justifications or higher-order
perturbations" (A L895); no formulation exists.

## F13. Path-integral derivation and quantum loops (A L896)

Open [JUDGEMENT on the formulation; VERIFIED for the papers at the abstract lines]: The candidate
route is the Schwinger-Keldysh (in-in) path integral of the full system with a split at the
coarse-graining scale, integrating out the UV modes to an influence functional whose Gaussian part is
the noise and whose remainder gives dissipation and non-Gaussian, non-Markovian corrections.
Published pieces, all in fixed de Sitter or for spectators, or for an inflaton with linear metric:
open EFT of long modes from the reduced density matrix, with dissipative and diffusive operators and
a Polchinski-type RG flow in the coarse-graining scale (2605.11096v2:main.tex:L183-190); stochastic
inflation beyond the linear regime with non-Markovian and quadratic-noise terms reproducing in-in
three-point functions for a spectator in dS and for slow-roll with metric perturbations
(2611.15050v1:v5.tex:L106-112); virtual loops of super-long modes correcting the Langevin and
Fokker-Planck equations (2311.17644v4:arXiv-v4.tex:L62-64); quantitative classicality of on-shell vs
off-shell contributions (2412.16143v2:Main7_JCAPrevised_nored.tex:L72-76); coloured noise from
non-Heaviside windows or non-BD states (2512.17070v2:non-white.tex:L40-46); small-noise expansion into
infinitely many Wiener processes (2410.17987v2:paper_corrected_2.tex:L90-92); earlier work cited by A
(Morikawa 1990, Moss-Rigopoulos 2017, Gorbenko-Senatore 2019, Celoria 2021, Prokopec-Rigopoulos 2010:
path integral for inflationary perturbations). None includes all metric degrees of freedom.
(b) Reference exists: none (theory, not a run).

---

## Table: item, best reference, what a like-for-like run needs

| Item | Best reference (label) | Reference exists | What a like-for-like run needs |
|---|---|---|---|
| F1 | KT kernel and closed forms (1804.08577 L154, L207-209, L300-301, L320-323, L349), reproduced in run R; no inflation-era TT spectrum from stochastic NR (B L562) [VERIFIED] | exact limit (after inflation); none during inflation | TT projector consistent with the stencil; specAK reproduced with tensor sources off; P_h^TT in the inflection case; post-inflation Omega_GW is outside a stochastic-inflation run |
| F2 | SOTA_TENSOR.md rows 1-8 [VERIFIED there] | exact limit | tensor source (slot 7) |
| F3 | Paper B Fig. specAK (B L566-572); linear dP_nad and anisotropic momentum constraint in USR (2504.05937 L375-381, L575, L620) [VERIFIED] | exact limit (linear); published 3D: paper B only | K, K~, sqrt(3K~K~/2) spectra; per-bin ratio of anisotropic to isotropic momentum-constraint terms vs the linear prediction on the same background |
| F4 | Starobinsky linear: exact linear spectrum + STOLAS sigma_zeta = 0.095 + f_NL^(1pt) -> 5/2 (2405.10692 L745-760; 2604.00978 L939-944, L1074-1078) [VERIFIED] | exact limit + published lattice | deck with H0 = 1e-5, kinked or smoothed slope; box covering dip to first maximum (4.4 e-folds) |
| F5 | tail rate pi^2/(4 mu^2) (1707.00537 L572-576, 2101.05741 L521); lattice/stochastic PDFs and abundances (F5 list) [VERIFIED] | exact limit (SU) + published simulations; none in full GR | many realisations or importance sampling for tails; zeta map by delta N on uniform-density slices; comparison of PDFs at matched coarse-graining |
| F6 | Florio-Shellard (vacuum tensors, claims 944-946); 2604.03628 (SIGW lattice, claims 947-949) [VERIFIED] | exact limit + published simulation (vacuum, initial data); none nonlinear SIGW in inflation | F1 and F2 together; convergence in mesh, box, step, realisations |
| F7 | Maldacena tree-level shapes (astro-ph/0210603 L534-547, L1934-1954, L2005-2071); f_NL = 5/2 in USR (2604.00978 L1074-1078) [VERIFIED] | exact limit; none measured in 3D for tensors | bispectrum estimator verified on a local-f_NL map; then zeta-zeta-zeta in USR; mixed with tensor sources |
| F8 | flat/USR-well exact PDFs (1707.00537 L560-576; 2101.05741 L519-521) [VERIFIED] | exact limit (SU); none in GR | plateau with mu ~ 1, ~2.6e5 patches per box, one-point PDF of coarse-grained zeta vs exponential tail |
| F9 | run R: printed SRK first order for time-dependent b, sign-reversed beta2 order 2 (linear) / 1.93 (cubic); EM and RK4-held order 1 [VERIFIED by run] | exact limit | core's step on run R's problems; then dt convergence of a paper-B run at fixed draws with s increased |
| F10 | SOTA_TENSOR.md [VERIFIED there] | exact limit (linear); none with sources | F2 |
| F11 | paper A Figs. 1-4 (approximated system; A L836-875) [VERIFIED] | published simulation of the approximated system only | one-point Langevin reference of A's equations; mesh run of A's potential with full constraints, N and alpha on uniform-phi slices |
| F12 | thesis multifield sketch; 2606.07467 sources for scalar-tensor; well-posedness 2003.04327, 2407.08775 [VERIFIED] | none in full GR | several fields: sources for G_IJ fields (core); modified gravity: a well-posed formulation first (open) |
| F13 | 2605.11096, 2611.15050, 2311.17644 (dS or linear metric) [VERIFIED abstracts] | none | theory, not a run |

## Not done here

- Roessler 2010 and Burrage et al. 2006 not read (not on arXiv); the SRA order conditions are TO VERIFY.
- The normalisation of the tail formulas of 2109.01398 not resolved (run R shows a factor 4-5).
- Not read beyond abstracts: 2506.21423, 2408.13673, 2309.08497, 2402.12672 body, Rigopoulos-Wilkins
  2021; not fetched: a step-in-the-potential source, Gorbenko-Senatore 1911.00022, MODAL papers.
- astro-ph/0210603 and 1811.11158 fetched today (kb-data/raw), not ingested.
- No AthenaK run (0 card-hours); run R is a semi-analytic reference and a scheme test only.
