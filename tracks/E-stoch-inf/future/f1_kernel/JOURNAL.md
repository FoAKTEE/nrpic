# future/f1_kernel: journal (predictions before runs, outcomes after)

Helper package of Track E, batch 64 (2026-12-02), processors only, 0 card-hours. Decision 0074 item 4(d):
feed the runs' curvature spectrum into the radiation-era kernel. Locators: `<arXiv id>:L<lines>` are lines of
the fetched sources `kb-data/raw/arxiv/<id>/<version>/src/<main tex>` (1804.08577v2 `2ndOrderGW_rev.tex`,
2109.01398v2 `template_review.tex`, 2604.03628v2 `main.tex`), read by this package at those lines.

## Entry 1 (2026-12-02 14:30 UTC): what is computed, predictions for the kernel tests

Kernel (my implementation, `scripts/kt.py`, written from the source and not from any other script of the
program): Kohri-Terada (KT), radiation era, late-time oscillation average, Poisson gauge with h_ij/2 in the
metric (1804.08577:L126-128; kb `gauge_tt2/GAUGE.md` item 2):
- Omega_GW(k) = (1/24) x^2 bar P_h (L154, a H = 1/eta in RD), bar P_h from L203 (u, v) or L233 (t, s),
  x^2 bar I^2 from L300-301 (u, v) or L305-306 (t, s); the same kernel in 2604.03628:L247-273.
- So Omega(k) = (1/12) int_0^inf dt int_{-1}^{1} ds G(t,s) x^2 bar I^2(t,s) P(k u) P(k v), with
  G = [t(2+t)(s^2-1)/((1-s+t)(1+s+t))]^2, u = (t+s+1)/2, v = (t-s+1)/2; the integrand is even in s.
- Quadrature: composite Gauss-Legendre, panels uniform in ln t (dz), graded geometrically towards the
  logarithmic singularity at t = sqrt3 - 1 from both sides (the Theta and the log of L306 sit there, at fixed
  t for every s: the reason to integrate in (t, s)), uniform panels in s on [0, 1]. Tabulated spectra:
  ln P interpolated linearly in ln k, zero outside the table (this is also the band truncation).

Tests, each with the number it must reproduce (prediction) and what refutes it:
- T0 transcription: x^2 bar I^2 of L300-301 (u, v), of L305-306 (t, s) and of 2604.03628:L261-273 agree at
  10^4 random points off the singular line to <= 1e-12 relative. Refuted by any larger difference (a typo in
  one of the three, or in mine).
- T1a monochromatic (L314, L322-323): (1/6) A^2 k~^-2 J(1/k~, 1/k~), with J the (u, v) integrand of L203,
  equals the closed form L322-323 to <= 1e-12 relative for k~ in (0, 2) off k~ = 2/sqrt3. Refuted by more.
- T1b narrow lognormal (2109.01398:L948 normalisation, Delta = 0.02) through the full two-dimensional
  quadrature, against erf(asinh(k~/2)/Delta) Omega_delta(k~) (2109.01398:L954, Pi-Sasaki, Delta << 1):
  within 1 per cent at k~ = 0.02, 0.05, 0.1, 0.3, 0.5 and within 3 per cent at 0.8 and 1.6 (corrections of
  order Delta^2 times the curvature of the kernel [JUDGEMENT]; near k~ = 2/sqrt3 = 1.155 and 2 not tested).
- T2 scale invariant: Q(1) = Omega/A^2 = 0.8222 (L349; the source comment on L349 carries 0.8222435684057772)
  and bar P_h x^2 = 19.73 A^2 (L348) = 24 Q(1). Prediction: my Q(1) equals the comment's value to <= 1e-6
  relative. Refuted if it differs from the printed 0.8222 by more than 5e-5.
- T3 power law: Q(n_s) of Table L377-379 (0.8196, 0.7984, 0.7956, 0.8222, 0.8988, 1.074, 1.470, 2.478, 5.783,
  24.77, 708.2 at n_s = 0.4 ... 2.4) and Q(0.9655) = 0.8149 (L367): my values round to the printed digits for
  n_s <= 2.0; for 2.2 and 2.4 (the large-t tail decays as t^(2 n_s - 6) ln^2 t, nearly divergent) within
  0.5 per cent. Refuted by a printed digit missed at n_s <= 2.0.
- T4 infrared slope of a narrow peak: (a) lognormal Delta = 0.05: Omega_Delta/Omega_delta against
  erf(asinh(k~/2)/Delta) (2109.01398:L954-961; the k^3 law of L957 for k << 2 k_p Delta) within 2 per cent at
  k~ = 1e-3, 3e-3, 1e-2, 3e-2, 0.1, 0.3; local slope d ln Omega/d ln k at k~ = 2e-3 between 2.85 and 3.15
  (k^3 times a slowly varying log^2). (b) broken power law (2109.01398:L1003-1008, n_IR = 4, n_UV = 2): the
  coefficient C(k) = Omega/[A^2 (1/(2 n_IR - 3) + 1/(2 n_UV + 3)) (k/k_p)^3 ln^2(k/k_p)] lies in [2.2, 3.2] for
  k/k_p in [1e-4, 1e-2] and rises towards 16/5 as k falls (kb's derivation, `gauge_tt2/TRACK_E.md` item 2,
  run kb-20261202-092032-3a4a920: 2.46, 2.60, 2.71 at 1e-2, 1e-3, 1e-4), i.e. about 4 times below the
  review's 12 of L1012. A C near 12 refutes the kb's finding (or my normalisation).
- T5 broad lognormal (2109.01398:L986, "Omega^peak ~ 0.125 A^2/Delta^2 exp(-ln^2(k/k_p)/Delta^2)" for
  Delta > 1, from Pi-Sasaki): at k = k_p, mine over 0.125 A^2/Delta^2 tends to Q(1)/(2 pi)/0.125 = 1.047 as
  Delta grows (the lognormal is then locally flat at A/(sqrt(2 pi) Delta)); prediction 0.98-1.10 at Delta =
  2 and 4, 0.85-1.15 at Delta = 1; a ratio near 1/4 would mean this formula carries the review's factor 4
  (kb `TRACK_E.md` item 2), not KT's normalisation.
- T6 convergence: halving dz (t panels) and doubling the s panels changes Q(1) by < 1e-8 relative and
  the application spectra (entry 2) by < 1e-4 relative at every k.

## Entry 2 (2026-12-02 14:30 UTC): predictions for the applications (written before any of them runs)

Inputs: (i) the linear Mukhanov-Sasaki spectrum of paper B's inflection potential (P1:409-413: Lambda =
1.86e-6, v = 0.198, phi0 = -1.2 M_Pl), from the mode integration of `usr/scripts/usr_reference.py` (its
Bunch-Davies data and MS equation, my own faster background) over k = 0.05 ... 1e4 in units of a* H* (the box
units: |n| = k for L = 2 pi), each mode read once frozen; (ii) USF256 (256^3, nmax2 = 4096, band |n| <= 64;
card run E-20261123-021204-2f573ec), shell powers at N_f from the registered dump pass
E-20261124-130628-6790851 (`inj_pnr` = NR power, `inj_plin` = the realisation's linear power, `ms_delta`);
(iii) the 128 mirrored G3 pairs (128^3, nmax2 = 1024, band |n| <= 32), shell power of the saved R^NR and
zeta maps (256 maps, written by the G3 readings listed in run E-20261202-130356-ab71a7a's manifest).

Numbers from the existing record (`usr/results/usr_spectrum_Nf.csv`, run E-20261119-143905-f2bcde3): Delta_MS
= 1.02e-5 (|n| = 1), 0.119 (16), 0.531 (32), 0.856 (48), 1.017 (64); local slope 0.6 between 48 and 64. So
the box covers the rise of the peak, not the peak.

- S1 my MS spectrum at N_f equals `usr_spectrum_Nf.csv` Delta_ms_Nf on all 3414 shells within 1e-6 relative;
  H* = 9.36231877388068e-6 (usr_reference.json T1) within 1e-10. Refuted by more.
- A1 the whole linear spectrum: peak at kappa_p in [70, 200] (a* H* units) with Delta_peak in [1.02, 1.5];
  the induced Omega_GW peaks near (2/sqrt3) kappa_p ... 2 kappa_p with Omega_peak/Delta_peak^2 in [0.3, 3].
  Physical reading fixed now: Delta ~ 1 is far outside the perturbative regime of the kernel (Omega ~ P^2 of
  order one would be a radiation-like fraction of the energy); only ratios (band, run against linear, NG) are
  meaningful, and absolute values are quoted per Delta_peak^2. [JUDGEMENT]
- A2 run against linear inside the band (both truncated to the same band). Because Omega is a positive
  bilinear form in P, P_b = P_a (1 + e(k)) with |e| <= e_max implies |Omega_b/Omega_a - 1| <= 2 e_max + e_max^2
  at every k: an exact bound, not a forecast.
  (a) USF256 NR against the same realisation's linear power (paired, no sampling noise): per shell
  |e| <= 5.0e-3 (rms 1.0e-3, `repro/figs/RESULTS.md` Fig. 5), so |Omega_NR/Omega_lin - 1| <= 1.0e-2 everywhere
  (bound) and, kernel-weighted, about 2e-3 (forecast).
  (b) USF256 NR against the ensemble MS spectrum: cosmic variance of one box; the kernel at k in the band
  draws mostly on the shells near the band edge (Delta rises steeply), thousands of modes, so within 1 per
  cent at every k >= 4 (forecast), possibly more at the lowest k.
  (c) G3 ensemble (256 maps at 128^3) of R^NR against the MS spectrum on the band |n| <= 32: within 3e-3 at
  every k (the ensemble removes most sampling noise); zeta against R^NR: |Omega_zeta/Omega_R - 1| <= 5e-3
  (the maps' standard deviations differ by 1e-4 relative, b000.json zeta_ratio 1.00137 against R_ratio 1.00127).
  A surprise would be any violation of the exact bound in (a), or a systematic sign (run below linear at all
  k by more than the per-shell e), which would point at the reader, the interpolation or the band edge.
- A3 band problem: Omega from the band-truncated linear spectrum over Omega from the full one, at k inside the
  band: <= 0.5 at every k <= 16 and <= 0.2 at k <= 8 for the 256 band (1-64), smaller for the 128 band
  (1-32): the infrared tail of the out-of-band peak dominates there. At the band top (k = 48-64) 0.3-0.9.
  For Omega at its own peak to 10 per cent from a band [k_lo, k_hi], prediction: k_lo <= kappa_p/3 and
  k_hi >= 3 kappa_p (a factor >= 10 in k centred on the peak), so a box of the present factor 32 suffices
  only if moved to the peak; 1 per cent needs a wider band (k_hi >= 6 kappa_p) [JUDGEMENT; computed in A3].
- A4 local non-Gaussianity of the size measured (f_NL = 0.011074, `future/f7/README.md`, run
  E-20261202-130356-ab71a7a): the hybrid ("H") term of 2109.01398:L571-588 is a redefinition of the spectrum
  (L586); I compute it exactly for the linear spectrum with my own derivation of its normalisation; prediction:
  |dOmega/Omega| <= 1e-3 at every k (it is F^2 times P times an order-one integral); the C and Z terms
  (L575-583) are not computed and are taken as the same order [JUDGEMENT].
