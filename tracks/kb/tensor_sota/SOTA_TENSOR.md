# Tensor modes in stochastic inflation and in simulations of inflation: state of the art

kb package `tensor_sota`, batch 47, 2026-12-01 (decision 0057 item 5). Written for Track E (who
specifies and audits the tensor sector), core (who implements it, branch `core/noise-tensor`) and
orch. Labels: [VERIFIED] = read by this package at the locator given; [BACKGROUND] = standard
result stated in a corpus paper at the locator; [JUDGEMENT] = this package's reading or estimate;
[TO VERIFY] = not checked here. Locators are `<arXiv id><version>:<file>:L<lines>` of the fetched
sources under `kb-data/raw/arxiv/` (read-only; nothing of them is copied into git). The claims are
in the knowledge base as claims 937 to 953 (working database `kb-data/db/kb.sqlite`, run
kb-20261201-125258-29e241f; not yet in a snapshot, so `kb show` needs `--db .../kb.sqlite`).

## 0. The answer in five lines

1. **No published simulation implements the tensor stochastic sources** of arXiv:2401.08530
   (paper A). Paper B (arXiv:2512.14649) says it does not (PRD_v2.tex L375, L693; claim 939), the
   thesis that contains paper B's code says the stochastic graviton sources are not included
   (2610.32592 chap_SINR.tex L8, L53; claim 941), the only full-GR simulation of inflationary
   vacuum tensor fluctuations puts every tensor mode into the initial data (2412.19731; claims 944-946), and the
   only lattice computation of scalar-induced tensors during inflation has no metric perturbations
   at all (2604.03628 L695-697; claims 947-949). [VERIFIED at those locators; "no published
   simulation" is a JUDGEMENT bounded by the 762-paper corpus, the bibliographies of papers A and B
   and the four sources fetched today.]
2. Therefore the **exact linear results are the reference** for the tensor sources (section 2,
   rows 1-6), and a stochastic-NR tensor power spectrum, a TT-projected tensor power from a
   stochastic NR run, and scalar-induced tensors in stochastic NR are **new**.
3. The **analytic stochastic-tensor result** to reproduce is Tasinato's: the coarse-grained tensor
   noise in de Sitter gives P_T = 2 H^2/(pi^2 M_Pl^2) (2201.10333 L1271-1281; claim 950).
4. The **closest simulation** to compare with like for like is Florio and Shellard (2412.19731):
   full GR, geodesic gauge, quadratic inflation, binned tensor power against the Mukhanov-Sasaki
   evolution over 7 e-folds, second-order constraints and convergence, and a nonlinear threshold in
   skewness (claims 944-946). A like-for-like run needs tensor initial data, not sources.
5. A consequence for the specification (run kb-20261201-124725-05470c0, claim 953): with paper B's
   quadratic set-up (eps1 = 0.01) the tensor source of paper A puts about 6/eps1 ~ 500 times more
   variance into the traceless extrinsic curvature than the scalar source does. Paper B's
   anisotropic spectra (its Fig. specAK) are therefore a reference **only with the tensor option
   off**; with it on, the anisotropic sector is dominated by vacuum gravitons. [JUDGEMENT from the
   run; see figure `figures/fig_noise_ratio.png`.]

## 1. Paper by paper

### 1.1 Paper A: Launay, Rigopoulos, Shellard, arXiv:2401.08530 (PRD 109, 123523)
- **What**: stochastic source for the linear graviton degrees of freedom in the 3+1 stochastic
  equations. **Method**: stochastic source (coarse-graining of the linear spin-2 mode equation with
  a window, promoted to a source of the traceless extrinsic-curvature equation). No simulation.
- **Equations** [VERIFIED, Stochastic_Inflation.tex L742-778; claim 937]: linear spin-2 equation
  h_ddot + 3H h_dot + (k/a)^2 h = 0 per polarisation from a Bunch-Davies start (L752-756); window
  h^> = W^h h (L759); source in the K~_ij equation: -(1/2) a^2 sum_s e^s_ij(k) S_h^s + c.c. (L766)
  with S_h^s = (1/sqrt2) S_h(k) alpha^s_k + c.c., S_h = h W_ddot + (2 h_dot + 3 H h) W_dot,
  <alpha^s1 alpha^s2*> = delta(k1-k2) delta^{s1 s2} (L774-776).
- **Context** [VERIFIED, L735-737, L780; claim 938]: follows Tasinato (decohered first-order
  gravitons) at linear order, additive to the scalar sources in the scalar-decoupled limit; the
  competition of scalar and tensor sources "seems to favour" the tensor ones in slow roll; numerical
  study left to the future. Scalar-induced and scalar-coupled tensors are expected at second order
  (cites Tomita 1967 and Matarrese, Mollerach, Bruni 1998).
- **Not specified in paper A**: the normalisation of e^s_ij, the reality construction of the draw on
  a lattice, the BSSN (A_ij) form of the tensor source. [VERIFIED by reading L734-781]

### 1.2 Paper B: Launay, Rigopoulos, Shellard, arXiv:2512.14649
- **What**: BSSN implementation (GRTeclyn) of the scalar stochastic sources at noise levels 0-2;
  spectra of K, K~ and sqrt(3 K~_ij K~^ij / 2) as a "first look at anisotropic DOFs". **Method**:
  stochastic NR, scalar sources only.
- **Set-up** [VERIFIED, PRD_v2.tex L400-424, L505-507, L519]: quadratic V = m^2 phi^2/2 with
  eps1 = 0.01, eps2 = -0.02 (paper's sign convention: eps2 = -d ln eps1/dN), H0 = 1e-5 M_Pl;
  Higgs-like inflection potential (Lambda = 1.86e-6, v = 0.198 M_Pl, phi0 = -1.2 M_Pl); window
  W = (1 + tanh[s ln(k_sigma/k)])/2 with s = 5, sigma = 1; N = 256; M_Pl = 100 program units;
  synchronous (geodesic) gauge.
- **Tensor statements** [VERIFIED; claims 939, 940]: tensor sources derived in paper A are not
  implemented (L375, L693); BSSN sources listed for K, A_ij and Pi only (L683-691); the transverse
  projector and scalar-induced GW power are future work (L562); the anisotropic power is comparable
  to the isotropic one at first and decays after crossing in the quadratic case, not in USR
  (L570-572; figure specAK, L549-560).

### 1.3 Launay's thesis, arXiv:2610.32592 (found by corpus title search)
- **What**: the thesis version of papers A and B plus extensions. **Tensor content** [VERIFIED]:
  the NR chapter solves for scalar sources only and does not include stochastic graviton sources;
  scalar-induced spin-2 perturbations arise through the nonlinear evolution (chap_SINR.tex L8, L53;
  claim 941). The EFT chapter writes the graviton source for general scalar-tensor theories,
  S_h^EFT = h W_ddot + (2 h_dot + 2 (ln z_h)_dot h) W_dot, which reduces to paper A's in GR
  (chap_SIbeyondGR.tex L517-532), adds it to the TT part of the Einstein equations with a factor
  a^2/2 (L533-534), and gives its two-point function with the transverse projector,
  (1/4) delta (P_ik P_jl + P_il P_jk - P_ij P_kl) |S_h|^2 (L563-568; claim 942), which fixes the
  polarisation normalisation e^s_ij e^s_ij = 2.
- **Discrepancy to resolve** [JUDGEMENT; claim 943]: the thesis writes the draw as S_h alpha^s
  (chap_SIGR.tex L577), paper A as (1/sqrt2) S_h alpha^s + c.c. (L774); paper A puts -(1/2) a^2 on
  the K~_ij equation, the thesis +a^2/2 on E_ij. Both may be the same physics under different
  conventions; Track E's specification must fix them and test them (row 1 below detects a factor 2
  in power and row 2 a wrong sign only through cross-correlations with the scalar sector).
- arXiv:2606.07467 (same group, "Stochastic scalar-tensor inflation and beyond") extends the
  sources to scalar-tensor theories (abstract only read). [TO VERIFY beyond the abstract]

### 1.4 The authors' earlier simulation: Launay, Rigopoulos, Shellard, arXiv:2502.06783
- **What**: Bunch-Davies scalar initial data and full-GR evolution (quadratic, inflection, resonance).
  **Tensor content** [VERIFIED, main_V2PRD.tex L362]: tensor modes "sourced by the vacuum" are said
  to follow by equivalent reasoning and to be done in Florio and Shellard; the published text makes no
  tensor measurement. (A commented-out paragraph of the source, L774, mentions scalar-induced
  tensors seen building up in A_ij spectra without quantitative claims; it is not part of the paper
  and carries no weight.)

### 1.5 Florio and Shellard, arXiv:2412.19731 ("Fully-relativistic evolution of vacuum tensor inhomogeneities during inflation")
- **What**: tensor power spectrum of the vacuum gravitons in full GR, its agreement with linear
  theory, constraints, convergence, first look at tensor non-Gaussianity. **Method**: gravitons
  evolved in NR (GRChombo, port to GRTeclyn) from the start: all modes in the initial data as a
  Gaussian random field with the Mukhanov-Sasaki spectrum and phase; **no stochastic source**.
- **Set-up** [VERIFIED; claim 944]: geodesic gauge, lapse 1, shift 0, all gauge coefficients zero
  (numerical-methods.tex L18-19); quadratic potential, m = 1e-4 m_pl, phi0 = 4 m_pl,
  H0 ~ 8.1934e-4 m_pl, phi_dot0 ~ -1.6273e-5 m_pl^2, with G = m_pl^-2 (non-reduced Planck mass;
  L44-46, intro.tex L51); horizon-crossing case N = 128, L = 3000 m_pl^-1, k from 3.63e-3 to
  0.134 m_pl (results.tex L133-137); tanh window k* = 3/4 k_Nyq, Delta_k = L/30 (results.tex
  L151-155); tensor
  extracted as gamma~_ij - delta_ij, with the covariant TT decomposition of arXiv:2111.09163 named
  for runs with scalars (numerical-methods.tex L156-181).
- **Results** [VERIFIED; claims 945, 946]: binned power of h_+ follows the MS evolution over 7
  e-folds, all bins but the first (results.tex L176-195, figure spectrum-gradient); keeping the
  k-dependent phase of the mode function in the initial data matters (numerical-methods.tex L96,
  summary.tex L12); Hamiltonian and momentum constraints of order sigma_h^2 with sigma_h ~ 1e-5, not
  growing, at N = 64, 128, 256 (L313-316); second-order convergence of the power at bin k_28
  (L342-348); skewness and kurtosis of h_+, h_x change with the amplitude factor A only above
  A > 100 (sigma_h ~ 1e-2 at A = 1000), read as a nonlinear effect (L391-407).
- **Plans stated** [VERIFIED, summary.tex L19-21]: combine with the stochastic scalar program to
  evolve scalars and tensors together and measure mixed bispectra; not done there.

### 1.6 Tasinato, arXiv:2201.10333 (PRD 105, 023521), cited by paper A for stochastic gravitons
- **What**: Fokker-Planck/Langevin description of coarse-grained superhorizon tensor modes.
  **Method**: analytic stochastic formalism; no lattice. [VERIFIED by reading L1010-1281, L1526]
- **Results** [VERIFIED; claim 950]: de Sitter noise N = H0^2/(M_Pl^2 pi^2) for sigma = 1
  (L1270-1272) and P_T = 2 H0^2/(pi^2 M_Pl^2) at crossing (L1279), equal to the QFT result
  (L1098); power-law inflation gives n_T = -2 eps (L1526). The paper also treats non-attractor phases
  and the transition to radiation and matter eras (abstract, L201-209). Source fetched today, not
  ingested.

### 1.7 Tanaka and Urakawa, arXiv:2309.08497 and arXiv:2408.13673 (cited beside the SUA in paper B L564)
- **What**: generalised delta-N (g-deltaN) maps fluctuations at horizon crossing to superhorizon
  scalar, vector and tensor perturbations, including gravitational waves sourced by bosonic fields,
  by solving only the (possibly anisotropic) background. **Method**: separate-universe-type gradient
  expansion; no lattice. [abstract level only: 2309.08497 apssampv4.tex L49-51 and the abstract of
  2408.13673 in the papers table; TO VERIFY beyond that.] Relevance: an independent route to
  superhorizon tensor evolution with sources (gauge-field models), not a reference for vacuum
  tensors in single-field slow roll.

### 1.8 Tomita 1967; Matarrese, Mollerach, Bruni 1998 (astro-ph/9707278), cited by paper A for scalar-induced tensors
- **What**: second-order perturbation theory in an Einstein-de Sitter universe; primordial density
  perturbations source gravitational waves at second order (mode mixing). [abstract level:
  astro-ph/9707278 main.tex L28-45; Tomita has no arXiv source.] Not a reference for inflation-era
  numbers.

### 1.9 Caravano, Franciolini, Renaux-Petel, arXiv:2604.03628 ("Lattice simulations of scalar-induced gravitational waves from inflation")
- **What**: scalar-induced tensor power Omega_GW for ultra-slow-roll models. **Method**: two-stage
  lattice: nonlinear inflaton on a homogeneous FLRW background (decoupling limit, no metric
  perturbations, L695-697), curvature from lattice delta-N; then a post-reheating lattice of the
  linearly evolved Newtonian potential in radiation domination; six components of h_ij evolved with
  source -4 S_ij, TT projector Lambda only for observables (L120, L284-316; claim 947). Public code
  InflationEasy (arXiv:2506.11797, not fetched).
- **Results** [VERIFIED; claims 948, 949]: post-reheating SIGW agrees with the semi-analytic
  second-order calculation at small Omega_GW, deviates by order one at large amplitude in the mild
  non-Gaussian models and fails in amplitude and shape for large non-Gaussianity (L472, L598); the
  inflation-era contribution is below numerical noise in the mild models (L458) and is shown only for
  the large-non-Gaussianity case, with no analytic comparison and no convergence test (L711-713);
  its perturbative counterpart diverges for an early emission time and was cut off arbitrarily
  (L683-685).

### 1.10 Other corpus papers found by retrieval (not read at locators here)
- Clough et al., arXiv:1712.07352: NR robustness of (small-field) inflation to large initial TT
  extrinsic-curvature perturbations; e-fold number vs amplitude. Not a spectrum. [abstract]
- arXiv:2512.13673: critical tensor-to-scalar ratio from inhomogeneous initial conditions (NR; r is
  a model label, not a measured tensor spectrum). [abstract]
- Ota, arXiv:2111.09163: covariant TT projection for second-order tensors; named by Florio and
  Shellard for the extraction with scalars present. [abstract; TO VERIFY before core uses it]
- Kohri and Terada, arXiv:1804.08577: semi-analytic SIGW in radiation domination; scale-invariant
  P_zeta = A gives Omega_GW ~ 0.8222 A^2 (2ndOrderGW_rev.tex L341-351). [BACKGROUND; read at the
  lines] Domenech's review arXiv:2109.01398 and Ananda-Clarkson-Wands, Baumann et al. are in the
  corpus. [TO VERIFY]
- Inflation-era SIGW kernels: Fumagalli et al. ("Primordial gravitational waves from excited
  states") and Ballesteros et al., as cited by 2604.03628 L658; not in the corpus, not fetched.

## 2. What a simulation with tensor sources should reproduce

Ordered by how directly a comparison can be made. "Run" = run kb-20261201-124725-05470c0 (paper B
quadratic set-up, eps1 = 0.01, H0 = 1e-5 M_Pl at the start; figures `figures/fig_linear_spectra.png`,
`figures/fig_noise_ratio.png`, numbers `results/results.json`, `results/modes.csv`).

| # | Quantity | Reference (formula or number) | Locator / label | What a like-for-like run needs |
|---|---|---|---|---|
| 1 | Frozen tensor power per k, both polarisations, from the tensor noise alone | P_T = 2 H_k^2/(pi^2 M_Pl^2) at k = aH; next order x [1 - (ln2 + gamma_E - 1) eps]^2 = x (1 - 0.541 eps); the mode equation is within 1.6e-4 of the corrected value and 0.62-0.68 % below the leading one for eps_k = 0.011-0.012 | 2201.10333 L1279 [VERIFIED]; gr-qc/9302019 L434-437 [VERIFIED] (normalisation-independent ratio); Run [JUDGEMENT, claim 953] | the tensor source only (scalar sources off or decoupled), paper B quadratic background, sigma = 1, s = 5; P_T = (2 k^3/pi^2) <\|h_s\|^2> per polarisation with e^s_ij e^s_ij = 2, read from the TT part of gamma~_ij - delta_ij after freeze-out |
| 2 | Tensor-to-scalar ratio per k with scalar and tensor sources on | r = 16 eps at leading order; Stewart-Lyth ratio within 4.5e-4 of the mode equations; 16 eps_k is 1.6-1.8 % high | 2006.16182 L719-722 [BACKGROUND]; gr-qc/9302019 L427-437 [VERIFIED]; Run [JUDGEMENT] | both source families with independent draws; P_R from the curvature as in paper B's spectra (2203.13852 L748 for P_R ~ H^2/(8 pi^2 M^2 eps1) [BACKGROUND]) |
| 3 | Tensor tilt | n_T = -2 eps (power-law, stochastic derivation) | 2201.10333 L1526 [VERIFIED] | runs at two or more k bands; slow-roll eps from the background |
| 4 | Amplitudes at paper B's start | P_T ~ 2.03e-11, P_R ~ 1.27e-10, r ~ 0.16 (leading order, H0 = 1e-5 M_Pl, eps1 = 0.01) | Run [JUDGEMENT] | sets the expected tensor field amplitude sigma_h ~ 5e-6 per log k |
| 5 | Noise variance in K~_ij, tensor vs scalar | ratio 482-529, close to 6/eps1 (from h_s^2/R^2 = 4 eps1 on super-Hubble scales and a squared norm 2/3 of delta/3 - khat khat) | Run [JUDGEMENT]; source forms 2401.08530 L575, L766-775 [VERIFIED] | a diagnostic of the implementation: with tensor sources on, the K~_ij spectra exceed paper B's specAK (tensor-off) by about this factor near crossing |
| 6 | Isotropy and polarisation balance | <\|h_+\|^2> = <\|h_x\|^2>, no preferred axis; Sum_s e^s e^s = P P + P P - P P | 2610.32592 chap_SIbeyondGR L563-568 [VERIFIED] | both polarisations drawn independently (paper A L776) |
| 7 | Constraints with tensor sources | violations of second order in the tensor amplitude (sigma_h^2), not growing | 2412.19731 results L313-316 [VERIFIED] (initial-data case; with sources it is new) | constraint monitors as in paper B plus a tensor-only run |
| 8 | Convergence of the tensor power | second order in time at a high bin | 2412.19731 results L342-348 [VERIFIED] | three resolutions with the same draws, as Florio and Shellard |
| 9 | Full-GR vacuum tensors, Florio and Shellard set-up | binned P_h+ follows MS over 7 e-folds (all bins but the first) | 2412.19731 results L176-195, fig. spectrum-gradient [VERIFIED] | **tensor initial data** (GRF with MS spectrum and phase, tanh window k* = 3/4 k_Nyq, Delta_k = L/30), quadratic m = 1e-4 m_pl, phi0 = 4 m_pl (non-reduced m_pl; M_reduced = m_pl/sqrt(8 pi)), N = 128, L = 3000 m_pl^-1, geodesic gauge; not a run of the stochastic sources |
| 10 | Tensor non-Gaussianity threshold | skewness and kurtosis of h_+, h_x change with amplitude only for A > 100 (sigma_h ~ 1e-5 at A = 1, ~ 1e-2 at A = 1000) | 2412.19731 results L391-407 [VERIFIED] | as row 9 with A = 1 ... 1000 and 8 seeds |
| 11 | Paper B's anisotropic spectra (specAK) | K, K~, sqrt(3 K~_ij K~^ij/2) spectra, decay of anisotropic power after crossing in quadratic, not in USR | 2512.14649 L549-572 [VERIFIED] | tensor option **off** (paper B has no tensor sources); with it on the comparison is new |
| 12 | Scalar-induced tensors during inflation (USR) | no published stochastic-NR number; lattice decoupling-limit spectrum for large NG only, not converged; perturbative kernel needs renormalisation | 2604.03628 L638-715 [VERIFIED] | TT projection of the full h_ij (covariant TT, 2111.09163 [TO VERIFY]) in paper B's inflection case; at best a qualitative comparison; new result |
| 13 | Scalar-induced tensors after inflation | Omega_GW ~ 0.8222 A^2 for scale-invariant P_zeta in radiation domination; lattice vs semi-analytic agreement at small amplitude, O(1) deviations at large | 1804.08577 L341-351 [BACKGROUND]; 2604.03628 L472, L598 [VERIFIED] | evolution through reheating into radiation domination: outside an inflationary stochastic run |

Estimate for slow roll [JUDGEMENT, not computed here]: scalar-induced tensor power during slow roll
is of order P_R^2 ~ 1e-20 against the vacuum P_T ~ 2e-11 in paper B's quadratic case, so the TT
power of a slow-roll run is the vacuum (linear) tensor spectrum to many digits; scalar-induced
tensors can matter only on USR-enhanced scales (row 12).

## 3. What this means for Track E's specification and core's implementation

- The linear references (rows 1-6) are exact or slow-roll-exact and can be computed per mode by the
  reference script of this package (`scripts/linear_tensor_ref.py`, standard library + numpy/scipy);
  Track E owns the reference and should adopt or rewrite it.
- The tensor option must be switchable so that paper B's figures (row 11) are reproduced with it off.
- The convention questions of claim 943 (normalisation of the draw, sign of the source relative to
  K~_ij, and its form in the BSSN A_ij = X K~_ij equation) must be fixed in the specification
  before core writes code. By analogy with paper B, whose scalar source loses its a^2 between the
  K~_ij form (L372) and the A_ij form (L686), the tensor source on A_ij would read
  -(1/2) sum_s e^s_ij S_h^s [TO VERIFY: an inference, not derived here].
- Reproducing Florio and Shellard (rows 9-10) needs a tensor initial-data option (random TT field
  with MS spectrum and phase on the inflating background), which the code does not have
  (`z4c_linear_wave` sets single waves). [JUDGEMENT]
- Extraction of the tensor power with scalars present needs a TT projector on the lattice; with the
  derivative stencil of the evolution (2412.19731 numerical-methods L162-181 and the lattice-projector
  subtlety it cites). [VERIFIED that the paper raises it; method TO VERIFY]

## 4. Not done here

- 2408.13673, 2109.01398, 2111.09163, 2606.07467, 1712.07352, hep-th/0703290, gr-qc/0612013 read at
  abstract level or not at all; the inflation-era SIGW kernel papers (Fumagalli et al.; Ballesteros
  et al.) not fetched; InflationEasy (2506.11797) not fetched.
- The four sources fetched today (2201.10333, 2309.08497, astro-ph/9707278, gr-qc/9302019) are in
  `kb-data/raw/arxiv/` but not ingested (no chunks, no embeddings, no snapshot).
- No reproduction of any figure of the papers; the run reproduces only the linear references.
