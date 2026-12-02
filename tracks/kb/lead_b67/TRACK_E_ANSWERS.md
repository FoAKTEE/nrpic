# The set-up of the lattice runs arXiv:2604.03628 builds on (kb, batch 67, for Track E)

Decision 0077 item 1(i); Track E's request `track/E-stoch-inf:tracks/E-stoch-inf/outbox/20261202T174502Z__to-kb__fetch-2506.11797-for-sigw-scope.md`;
scope `future/plan/sigw/SPEC.md` sections 1 and 3. Sources read as text (never run): kb-data/raw/arxiv/<id>/<v>/src/main.tex.
Locators: `IE` = 2506.11797v2 (InflationEasy), `P1` = 2410.23942v3 (USR on the lattice I), `P2` = 2506.11795v2
(USR on the lattice II), `SG` = 2604.03628v2. Labels: [VERIFIED] read at the line; [JUDGEMENT]; [TO VERIFY].
Registered check: run kb-20261202-181259-56bceba (`scripts/band_check.py`, figure `fig_band.png` in its output
directory, read), predictions JOURNAL b67-1, outcomes b67-2.

## 0. Which paper is which (correction to SPEC section 1)

- arXiv:2506.11797 is NOT "USR on the lattice II". It is Caravano's code paper "InflationEasy: A C++ Lattice Code
  for Inflation" (IE L40-41), cited in SG as `Caravano:2025klk` (SG main.bib L465-473, eprint 2506.11797; SG L131,
  L280, L559, L616: "the simulation code"). Fetched this session (one call, stored v2, no refusal). [VERIFIED]
- "USR on the lattice II" (`Caravano:2025diq`) is arXiv:2506.11795 (IE main.bib L603-614); paper I
  (`Caravano:2024moy`) is arXiv:2410.23942 (IE main.bib L588-599). [VERIFIED]
- Both P1 and P2 were already in the store and the manifest (kb/manifests/arxiv.tsv L629-630, group G20; ingested,
  QA of batch 65: 775 of 775 manifest ids). SPEC section 1's "neither is in the corpus" is wrong; no further
  fetch was needed. [VERIFIED]

## 1. Box, number of points, wave-number band, time span

- **Mild models (Cases I-III, the 15 of SG Fig. mild)**: SG takes their curvature spectra from P2 ("Lattice
  curvature power spectra from [Caravano:2025diq]", SG L463, L470). P2's runs: "a 512^3 grid, with comoving box
  size L chosen such that ... 0.22 k_ref <= k <= 45 k_ref" (P2 L352-355), k_ref = a_ref H_ref the mode exiting at the
  start of USR, N_ref = N_in = 0 (P2 L357); the same set-up in P1: N_pts^3 = 512^3, 0.22 k_ref <= k = omega_kappa
  <= 45 k_ref (P1 L475-478), "We start the simulation at N = -2 ... We end the simulation around N = 5" (P1 L480);
  extra runs at other N_pts and L were made but not listed (P1 L481). P1 integrates with RK4 (P1 L447); SG's own
  inflation runs use leapfrog (SG L699). [VERIFIED]
- **What 0.22-45 means on the lattice** (run kb-20261202-181259-56bceba): with L k_ref = 2 pi/0.22 = 28.56 the
  first shell has k_eff = 0.2200 k_ref; the binned mean of k_eff (the momentum the code assigns to a shell, IE L313,
  L170) over the shell |m| = N/2 = 256 is 43.81 k_ref, and 45 is reached at |m| = 263 (44.98). The cube corner is
  62.10 and the axis Nyquist 35.85 k_ref. So the stated band runs from the box mode to about the spherical Nyquist
  shell (within 3 per cent; the printed 0.22 and 45 are rounded). [JUDGEMENT on the reading; numbers VERIFIED by the
  run] Box in Hubble units: k_IR/(aH) = 1.63 at N = -2 (the box mode is sub-Hubble only by that factor; IE L484
  accepts this), the |m| = N/2 shell 0.30 and the corner 0.42 at N = 5, Delta x = 1/(aH) at N = 2.9, with aH =
  k_ref e^N [JUDGEMENT: H constant to the per cent level]. Seven e-folds = ln(2 x 512) = 6.93, the code's default
  end a_f = 2 N_pts (IE L384, L494).
- **Scaled to our meshes** [JUDGEMENT, k_eff proportional to N/L, from the run's numbers]: keeping L k_ref = 28.56, a
  256^3 mesh reaches 21.9 k_ref at |m| = N/2 (128^3: 11.0); keeping 45 k_ref at N/2, a 256^3 box starts at
  0.45 k_ref.
- **Large-NG model (USR-CR-SR)**: its box, N_pts and time span are printed in none of SG, P1, P2, IE [TO VERIFY];
  SG says only that N_pts and L were varied "by factors of order two" in the convergence test (SG L727). SG's
  raw outputs are on Zenodo (SG L614); not fetched (our fetch tool serves arXiv only; a group decision).
- **The code's own default example** (not SG's runs): a Case I potential with P_tree^peak ~ 1e-2 on 128^3, run to
  a = 256, 5.5 e-folds (IE L378, L384). The listing values `L = 10.0`, `initial_field = 0.0935`, `rescale_B` (IE
  L452-474) belong to the generic how-to with the hilltop parameters; their units are not stated: do not use them.
  [VERIFIED; units TO VERIFY]

## 2. The potential from the piecewise eta_H(N) (the "smooth interpolations" of SG L351)

- Form of eta (P1 eq. DynEta, L148-156), with eta = eta_H = -Hddot/(2 H Hdot) = epsilon - (1/2) dln(epsilon)/dN
  (P1 L136-139):
  eta(N) = (1/2)[-eta_II + eta_II tanh((N - N_in)/dN)] + (1/2)[eta_II + eta_III + (eta_III - eta_II) tanh((N - N_end)/dN)],
  so eta -> 0 before N_in, eta_II during USR, eta_III after; N_in = 0 (P1 L159); the width of BOTH joins is
  dN = 0.5, "arbitrarily" fixed (P1 L178); eta_I ~ 0 (P1 L158); eta_III = -0.5 (P1 L179); Delta N = N_end - N_in
  from the table (P1 L193-218 = P2 L149-153 = SG L390-410). [VERIFIED]
- Reconstruction (P1 L245-264, after Byrnes et al.): solve dln(epsilon)/dN = 2(epsilon - eta) for epsilon(N); then
  V(N) = V(N_CMB) exp{-2 int_{N_CMB}^{N} dN' epsilon(3 - eta)/(3 - epsilon)} and phi(N) = phi(N_CMB) - int sqrt(2 epsilon) dN'
  (field decreasing); V(phi) by combining. Normalisation: phi(N_CMB) = 3.5, V(N_CMB) = 3.2e-9 (from P_zeta = 2.1e-9
  at CMB scales), dphi/dN(N_CMB) = -0.11, i.e. epsilon(N_CMB) = 0.00605 [derived]. Consistency test the paper names:
  re-solve d2phi/dN2 + [3 - phi_N^2/2][phi_N + V_phi/V] = 0 on V(phi) and recover eta through
  H^2 = V/(3 - epsilon), epsilon = phi_N^2/2, eta = 3 - V_phi(-6 + phi_N^2)/(2 V phi_N) (P1 L269-299). [VERIFIED]
- Not printed [TO VERIFY]: the separation N_in - N_CMB. It matters: with eta = 0 in phase I the exact relation gives
  d(epsilon)/dN = 2 epsilon^2 [JUDGEMENT from P1 L138], so epsilon grows by 1/(1 - 2 epsilon_CMB Delta N) (a factor
  ~2.5 over 50 e-folds from 0.00605), which sets epsilon, V and phi at the feature. P1's figures of the potentials
  (P1 L228-240, normalised to phi_ref, V_ref at N_in) are the only check; they are figures, to be read in kb-data.
- Large-NG model (SG L440-447, L391): four stages, eta_II = 8, eta_III = -5, a constant-roll stage of exactly one
  e-fold, then eta_IV ~ 0 "which prevents epsilon from growing to O(1) too rapidly"; Delta N = 0.86 + 0.088
  log10 P. The four-stage formula and its join widths are NOT printed (SG L442 speaks of "very sharp
  transitions" only for a hypothetical Wands-dual variant) [TO VERIFY]; P1's dN = 0.5 belongs to Cases I-III.
- The code ships its default USR potential as three single-column tables (phi, V, V') (IE L378, L438-444); they are
  in the public code repository, not on arXiv; not fetched.

## 3. The lattice delta N (the end surface)

- Start: the lattice phase-space configuration (phi, its derivative) at the final simulation time N = 5, when the
  smallest simulated scale is super-Hubble (P2 L357); flat gauge (P2 L220). [VERIFIED]
- Evolution: each point separately (separate universe, gradients dropped), d2phi/dN2 + [3 - (1/2)(dphi/dN)^2]
  [dphi/dN + V_phi/V] = 0 (P2 L222-228; IE L260-265). [VERIFIED]
- End surface: a fixed field value phi_ref "on the slow-roll part of the potential", standing for the constant-energy
  surface ("of constant energy density, or equivalently of constant inflaton", P2 L220); phi_ref is "typically ...
  the one that minimizes the energy at the end of the lattice simulation" (P2 L228). The code's automatic phi_ref is
  the final-box point that minimises its stopping criterion (monotonic: |phi| > |phi_ref| during the evolution;
  anti-monotonic; generic: minimum V), NOT the full local K + G + V (IE L266); a manual phi_ref is possible (IE
  L537-542). The result is stated to be independent of the precise value (P2 L228), with the caveat that in
  non-attractor regimes one should test it against phi_ref and the final time Nend (IE L266, L536). [VERIFIED]
- zeta(x) = N(x) - <N(x)> over the lattice (P2 L229-233). Trapped patches never reach phi_ref: zeta is undefined
  there (P2 L237-238); how such cells enter the maps and spectra is not stated at these lines [TO VERIFY].
- Step and end time of this integration in the code's example: dN = 1e-7, Nend = 0.001 (IE L522-529; "dN much
  smaller than sqrt(P_zeta)"); SG's values are not printed. The code also writes zeta_log = (1/eta) log(1 - eta dphi
  H/<phidot>) with a constant eta from the parameters (IE L315-319). [VERIFIED]

## 4. Initial conditions

- Background: the homogeneous solution before USR, at N = -2 (P1 L455, L480); a = 1 and a' from the Friedmann
  equation of the background, then a' recomputed with the lattice mean gradient energy of the initial fluctuations
  added (IE L217-222). [VERIFIED]
- Fluctuations: every lattice mode m_i in {1..N_pts} (P1 L462; IE L165) gets the discrete Bunch-Davies mode
  u = L^{3/2}/(a sqrt(2 omega)) e^{-i omega tau}, omega^2 = k_eff^2 (+ m^2, neglected) with k_eff the stencil momentum
  (IE L228-233; P1 L456-468). Amplitude convention: phi(kappa) = e^{2 pi i Y} sqrt(-ln X) u(kappa) with X, Y uniform
  in [0, 1] (a Rayleigh modulus, <|phi_kappa|^2> = |u|^2) (IE L235-240); the velocity is set from d_tau u with the
  SAME random numbers (IE L242), i.e. one random complex number per mode, field and momentum in the single
  mode-function phase. [VERIFIED] [JUDGEMENT: no rule for the Hermitian partner of kappa is stated at these lines.]
- Window or cut-off on the initial slice: none is stated in P1 L455-471 or IE L205-242 (all modes up to the cube
  corner are populated) [VERIFIED as absent from the text; the code itself not read]. Cut-offs that do exist: the
  GW spectra are written only up to 80 per cent of the Nyquist frequency (IE L745), and SG's inflationary emission
  integral has an "arbitrary cut-off" (SG L644, L683). Our F6 deck's window at 3/4 k_Nyq has no counterpart in their
  initial slice. [JUDGEMENT]
- Tensor normalisation, for the appendix figure: IE writes h_ij without a factor 1/2 (IE L562-572, L690 footnote);
  SG uses the extra 1/2 (IE L572; SG L148), so the two papers' P_h differ by a factor 4 at the same field. P_h is per
  polarisation, 2 P_h the total (IE L670-678). [VERIFIED]

## 5. What this changes in SPEC section 3

- 3.1: the box is known for the mild models (512^3, about 0.22-45 k_ref, N = -2..5); it is 512^3, out of reach on
  one card; a 256^3 box keeps half the band. For the large-NG model it is not printed [TO VERIFY].
- 3.4: the joins are tanh with width 0.5 e-fold for Cases I-III; for the large-NG model they are not printed.
- 3.5: their end surface is constant phi at the minimum-energy point of the final box, reached by separate-universe
  evolution from N = 5.
- New: the separation N_in - N_CMB of the reconstruction is not printed; P1's potential figures are the only check.
