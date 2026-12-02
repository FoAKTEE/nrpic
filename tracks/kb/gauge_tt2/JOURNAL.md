# Journal of kb/gauge_tt2 (batch 59, 2026-12-02)

Package: the gauge of the second-order transverse-traceless field (decisions 0065 item 3(d),
0069 item 2(e)); Track E's open questions on F4 (STOLAS) and on the normalisation of the
review 2109.01398; formulations for F12 (second part) and F13 (decision 0058 item 1(c)).
Card time: 0. Helper of owner kb; directory `tracks/kb/gauge_tt2/`.

## Entry 0 (2026-12-02 09:00 UTC): predictions before reading and before any run

Written before opening any of the sources named below and before the symbolic check.
A hand derivation of the TT part of the second-order synchronous-to-Poisson change was made
in my head from the standard knight-diffeomorphism rule only (dg2 -> dg2 + L_xi dg1 +
(1/2) L_xi^2 g0 + L_xi2 g0, convention dg1 -> dg1 + L_xi g0); it agrees with every term of
core's (9.1). The predictions:

- P1 (formula). Core's (9.1) is right term by term in its own convention (cosmic time t,
  dg_ij = a^2(-2 psi delta + 2 d d E + h), E' = dE/dt, X = TT[G2/a^2], G2 without a factor
  1/2). A symbolic check that performs the coordinate change itself (not the Lie-derivative
  rule) on plane-wave fields and projects with the exact TT projector reproduces (9.1) to
  rounding (relative 1e-12 or better), and the result does not depend on the second-order
  part of the coordinate change. Refuted if any term differs in coefficient or sign beyond
  rounding, or if the second-order generator changes the TT part.
- P2 (first-order map). The first-order part of the same change gives B = E = 0, Psi = psi
  + H a^2 E', Phi = -d(a^2 E')/dt exactly as core writes. Refuted by any other coefficient.
- P3 (code variables). E = (3/4) lap^-2 d_i d_j gt1_ij, E' = -(3/2) lap^-2 d_i d_j At1_ij
  (alpha = 1, beta = 0), psi = chi1/(2 chi_b) + lap E/3 and item 1 of section 9
  (TT[gamma/a^2]_2 = TT[gt2] + TT[c1 gt1], c1 = -chi1/chi_b) hold. Refuted by a factor.
- P4 (literature, the formula). Matarrese-Mollerach-Bruni (astro-ph/9707278) write the
  second-order synchronous-to-Poisson transformation explicitly for a dust background; its
  tensor part, specialised to TT and to cosmic time, agrees with (9.1). Expected difficulty:
  conformal time and the factor 1/2 convention of the second-order metric; agreement after
  the conversion. Refuted if a term of MMB's tensor part has no counterpart in (9.1).
- P5 (kernel gauge). Kohri-Terada (1804.08577) write the metric in the conformal Newtonian
  (Poisson, zero anisotropic stress) gauge with h_ij/2 in the spatial metric, so their h_ij
  is twice X; confidence moderate (0.7) on the factor 1/2.
- P6 (literature, synchronous gauge). The gauge papers (Hwang-Jeong-Noh 1704.03500, Inomata-
  Terada 1912.00785, De Luca et al. 1911.09689, Domenech-Sasaki 2012.14016, the covariant
  TT paper 2111.09163, and what they cite) agree that in radiation domination the late-time
  sub-horizon tensor of the Poisson gauge is the observable and that gauges whose
  transformation from it decays at late times give the same spectrum; for the synchronous
  gauge I expect a split: some find a different (growing) spectrum because E' does not
  decay, others argue the extra part is a gauge artefact. Confidence 0.6 that at least one
  source states explicitly that the synchronous-gauge spectrum differs at late times in RD.
- P7 (during inflation). No source of the corpus gives the second-order TT field in
  synchronous gauge during inflation; I expect statements only about super-horizon
  conservation and about the comoving/uniform-curvature gauges during inflation.
- P8 (STOLAS). 2405.10692 states its lattice (N_L = 64 per side, earlier note L370),
  a coarse-graining with sigma (k_sigma = sigma a H) and Heaviside window in k, and its
  box in units of the kink scale; I expect the box to be fixed so that the first k on the
  lattice crosses at the start, with kmin/k0 well below the dip and kmax near 20 k0.
  Refuted if the source does not state cell size or window (then [TO VERIFY] stays).
- P9 (factor 4-5). The review 2109.01398 writes its kernel integral with P_Phi (or with a
  different h normalisation) and its tail formulas carry that normalisation; with
  P_Phi = (2/3)^2 P_R in RD the factor would be (3/2)^4 = 5.06 for the amplitude squared,
  consistent with run R's 1/0.21 = 4.8 (IR) and 1/0.26 = 3.8 (UV). Prediction: the review's
  "A" is the amplitude of P_Phi or of a curvature variable with a factor, and the IR ratio
  is (2/3)^4 = 0.198 within 10 per cent; refuted if the review's A is that of P_R with the
  same h convention as KT (then the factor has another cause).
