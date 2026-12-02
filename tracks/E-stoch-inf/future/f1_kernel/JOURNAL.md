# future/f1_kernel: journal (predictions before runs, outcomes after)

Helper package of Track E, batch 64 (2026-12-02), processors only, 0 card-hours. Decision 0074 item 4(d):
feed the runs' curvature spectrum into the radiation-era kernel. Locators: `<arXiv id>:L<lines>` are lines of
the fetched sources `kb-data/raw/arxiv/<id>/<version>/src/<main tex>` (1804.08577v2 `2ndOrderGW_rev.tex`,
2109.01398v2 `template_review.tex`, 2604.03628v2 `main.tex`), read by this package at those lines.

## Entry 1 (2026-12-02 14:24 UTC): what is computed, predictions for the kernel tests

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

## Entry 2 (2026-12-02 14:24 UTC): predictions for the applications (written before any of them runs)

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

## Entry 3 (2026-12-02 14:37 UTC): outcomes of entry 1, and predictions for the follow-up tests T7

Runs: E-20261202-142626-553e0f9 (failed, syntax error in tests.py), E-20261202-142634-09db7a2 (failed writing numpy
booleans to json), E-20261202-142856-06c30ea (stopped by me: log(0) on the singular line, cancellation in
-2 + t(2+t) for t within 1e-16 of sqrt3 - 1 with 45 grading levels; fixed by the factorisation (t - T0)(t + 1 + sqrt3)
and 36 levels), E-20261202-143122-191faa9 (completed; `tests.json`, `fig_tests.png` looked at: the delta curve with its
zero at k~ = 0.816 and resonance at 1.155, the lognormal filling the zero, the infrared tail parallel to the erf form
with a constant offset, the broad lognormal on L986).
- T0 FAILED AS WRITTEN by rounding: kernels agree to 7.2e-14 (L300-301 vs L305-306) and 2.2e-13 (vs 2604.03628), the
  geometric factor to 1.6e-12 against the bound 1e-12 (cancellation in 4v^2 - (1 + v^2 - u^2)^2 near the triangle edges).
- T1a HOLDS: closed form L322-323 against the kernel, 5.6e-13 over 3996 points.
- T1b FAILED AS WRITTEN: ratios to erf x L322 are 0.566, 0.680, 0.867, 0.985, 0.995, 1.438, 1.011 at k~ = 0.02, 0.05,
  0.1, 0.3, 0.5, 0.8, 1.6. Two things my prediction missed. (i) k~ = 0.8 sits next to the zero of the delta result
  at k~ = sqrt(2/3) = 0.816 (the factor (3k~^2 - 2)^2 of L322, u^2 + v^2 = 3): there any width fills the zero, so the
  ratio is not near 1. (ii) For k~ <~ Delta the ratio falls to about 0.54, not to 1: the erf form treats the kernel
  as constant across the triangle |u - v| <= 1, but at large u, v the integrand carries the geometric factor
  (1 - s^2)^2, whose average over s is 8/15 = 0.533 [JUDGEMENT until T7b].
- T2 HOLDS: Q(1) = 0.82224356 (base grid), 5.5e-9 below the comment's 0.8222435684; P_h coefficient 19.7338 (L348).
- T3 FAILED AS WRITTEN at one entry: all printed digits reproduced for n_s = 0.4, 0.6, 1.0, ..., 2.0, 2.2 and 0.9655
  (0.814915 against 0.8149), except n_s = 0.8: 0.795859 against the printed 0.7956 (3.3e-4); n_s = 2.4: 708.31
  against 708.2 (1.6e-4, inside the 0.5 per cent allowed; its analytic tail beyond t = 1e12 is 72.8 of it).
- T4a FAILED AS WRITTEN: ratio 0.540-0.552 for k~ = 1e-3 ... 3e-2 (0.639 at 0.1, 0.909 at 0.3), the same 0.54 as in
  T1b; local slope 2.657 at k~ = 2e-3 against [2.85, 3.15]: my window forgot that Omega_delta carries
  ln^2(4/(3 k~^2)), whose logarithmic derivative is -4/ln(4/(3k~^2)) = -0.31 there; 3 - 0.31 = 2.69.
- T4b HOLDS: C(k) = 2.708, 2.661, 2.600, 2.536, 2.464 at k/k_p = 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, falling
  monotonically, inside [2.2, 3.2]; kb's independent run kb-20261202-092032-3a4a920 has 2.709, 2.601, 2.464 at
  1e-4, 1e-3, 1e-2 (agreement to 3e-4). The review's 12 (L1012) is 4.4-4.9 times these: kb's finding stands.
- T5 FAILED AS WRITTEN at small Delta: mine / (0.125 A^2/Delta^2) = 0.825, 0.962, 1.022, 1.040 at Delta = 1, 2, 4, 8,
  approaching the predicted limit 1.047 = Q(1)/(2 pi 0.125) from below. My windows for Delta = 1 (0.85-1.15) and 2
  (0.98-1.10) were too narrow. What the test was for holds: L986 carries KT's normalisation, not the review's factor 4.
- T6 FAILED AS WRITTEN: the refined grid (dz 0.01, 128 s panels) moves Q(1) by -6.3e-8 (bound 1e-8), and away from
  the source comment (base 5.5e-9 below it, refined 6.8e-8 below).

Predictions for T7 (`scripts/tests2.py`), written before it runs:
- T7a the zero at k~ = sqrt(2/3): at k~ = 0.8 the excess Omega_Delta/Omega_delta - 1 is a smoothing of the zero, so it
  scales as Delta^2: from Delta = 0.02 to 0.01 it falls by a factor 3-5. At k~ = 0.7 and 0.9 (away from the zero)
  the ratio is within 1 per cent of 1 at Delta = 0.02. Refuted if the excess at 0.8 does not fall by at least 3.
- T7b the infrared ratio: for k~ << Delta the ratio equals R(t) = int_0^1 ds G x^2 bar I^2 (t, s)/(G x^2 bar I^2)(t, 0)
  at t = 2/k~ - 1 (the s density is flat over [-1, 1] when sqrt2 Delta/k~ >> 1). Prediction: R(1999) is within
  2 per cent of the measured 0.540 (Delta = 0.05, k~ = 1e-3) and slightly above 8/15. Refuted if not within 2 per cent.
- T7c Q(n_s) on a fine n_s grid 0.6-1.0 (step 0.05), base and refined grids: a smooth curve through 0.7984 (0.6) and
  0.8222 (1.0) that passes 0.7959 at 0.8, i.e. the printed 0.7956 is not on the curve of the other printed entries.
  Refuted if my curve shows structure at 0.8 or base and refined differ there by more than 1e-6.
- T7d Q(1) on a third grid (dz 0.005, 256 s panels): converges to within 1e-7 of the refined value; which of base and
  refined is nearer is not predicted.

## Entry 4 (2026-12-02 14:45 UTC): outcomes of T7 (entry 3) and of the applications (entry 2)

T7, run E-20261202-143744-b488b63 (`tests2.json`, `fig_tests2.png` looked at):
- T7a FAILED AS WRITTEN at k~ = 0.9 only, the cause confirmed: the excess at k~ = 0.8 falls from 0.438 (Delta 0.02) to
  0.109 (Delta 0.01), a factor 4.003, i.e. Delta^2 exactly; at k~ = 0.7 the ratio is 1.0020; at k~ = 0.9 it is 1.032
  (0.008 at Delta 0.01), still inside the Delta^2 smoothing of the zero at 0.816, which I put too far.
- T7b HOLDS: the infrared ratio is the s-average of the kernel: measured 0.53996 against 0.53753 (Delta 0.05,
  k~ = 1e-3; 0.45 per cent), 0.53798 against 0.53753 (Delta 0.02, k~ = 1e-3; 0.08 per cent); R(t) runs from 0.549 (t =
  10) to 0.536 (t = 1e5) towards 8/15 = 0.533. So the erf form of 2109.01398:L954-961 overstates the infrared tail of a
  narrow lognormal by 1/0.54 = 1.85 for k << Delta k_p: it carries the kernel's value at u = v across the whole
  triangle. [VERIFIED in my kernel; whether Pi-Sasaki's own paper has the factor is TO VERIFY: not in the corpus]
- T7c HOLDS: Q(n_s) on 0.6, 0.65, ..., 1.0 is smooth (quartic fit through the other eight points misses Q(0.8) by
  4.7e-7; base and refined grids agree to 6e-8); Q(0.8) = 0.795859, so the printed 0.7956 of L379 is 2.6e-4 off the
  curve through the neighbouring printed entries [JUDGEMENT: a misprint or a rounding slip in KT's table].
- T7d HOLDS: the third grid gives Q(1) = 0.8222435635; base differs from it by 4e-10, the refined grid by 5.2e-8 (the
  refined grid is the outlier; the 5e-8 is a grid artefact of one grid choice, far below every use here). KT's
  comment value differs from the fine grid by 4.9e-9.

Applications, runs E-20261202-142856-7921c7a (linear spectrum), E-20261202-142906-b9fe50c (shell spectra),
E-20261202-143650-ccf76da (kernel; `apply.json`; figures `fig_spectra`, `fig_omega`, `fig_runs`, `fig_band` looked at):
- S1 HOLDS: the reference's procedure with my background reproduces `usr_spectrum_Nf.csv` on 3414 shells to 3.9e-8
  (max) and H* to the last digit. The early-start variant (Bunch-Davies at k/aH = 200) differs from the reference's
  start (k/aH = 20 at |n| = 1) by up to 1.0e-3 at the lowest shells, 2.1e-5 rms.
- A1 HOLDS: Delta peaks at kappa_p = 169.7 a*H* with 1.150, then a plateau that falls slowly (1.107 at 1000, 1.009 at
  2.9e4; slope -0.0275 per e-fold of k): after the USR phase the field sits at the inflection with eps1 ~ 1e-12 and
  inflation lasts 154.8 e-folds after N* (both backgrounds). There is also a dip to 5e-15 at kappa = 0.059. Omega
  peaks at k = 207 (1.22 kappa_p) with Omega = 1.069, Omega/Delta_peak^2 = 0.808. The table edge (3e4) changes Omega by
  1.2e-6, 2.0e-5, 4.4e-4 at k = 100, 300, 1000 (extension by the fitted slope). Grid refinement: 2.9e-8 at most.
- A2 HOLDS. (a) USF256 run against the same realisation's linear power: Omega ratio - 1 = +5e-4 ... +9e-4 inside the
  band (+1.9e-3 at most up to k = 64; +2.8e-3 to +4.2e-3 between 64 and 128, where Omega comes from the band edge),
  against the exact bound 1.51e-2 (per-shell e_max = 7.5e-3 over all 3414 shells) and the forecast 2e-3; the sign is
  positive at every k (the run's power sits above its linear field by about 4e-4 kernel-weighted). (b) run against MS:
  -5.6e-3 ... -2e-3, almost all of it the realisation (linear field against MS: -6.1e-3 ... -2.7e-3). (c) G3 ensemble
  (256 maps) R^NR against MS: +1.4e-3 ... +3.6e-3 (2.8e-3 at most in the band, forecast 3e-3), zeta against R^NR:
  +3.17e-4 at every k (a k-independent power ratio, per shell at most 2.1e-4 [JUDGEMENT: the zeta map's linear
  coefficient, not the hybrid term, which would rise towards low k]). Nothing surprising: no bound violated.
- A3 FAILED AS WRITTEN in the direction of the in-band share: band 1-64 over whole = 0.79 (k = 1), 0.78 (2), 0.75 (4),
  0.69 (8), 0.55 (16), 0.40 (32), 0.53 (48), 0.24 (64); band 1-32: 0.34, 0.32, 0.28, 0.20, 0.07, 0.11 at 1, 2, 4, 8,
  16, 32. I predicted <= 0.5 at k <= 16 and <= 0.2 at k <= 8 for the 256 band: the kernel's weight at large u falls
  as u^-4, so the shells just below 64 (Delta 0.86-1.02) already carry most of it; the 128 band, whose top shell has
  Delta = 0.53, is the case I described. Omega's own peak (k = 207) lies outside both boxes. Band needed at that peak
  (scan on a grid of factor 1.36): 10 per cent with [0.40, 3.42] k_pk = [82, 708] (factor 8.6; predicted >= 10 and
  [kappa_p/3, 3 kappa_p]: roughly right, slightly too wide), 1 per cent with [0.215, 8.6] k_pk = [44, 1780]
  (factor 40; predicted k_hi >= 6 kappa_p: holds, 10.5 kappa_p).
- A4 HOLDS at the peak, FAILED AS WRITTEN at its maximum: with f_NL = 0.011074 (a = 3 f_NL/5 = 0.006644) the hybrid term
  changes Delta by 3.3e-4 at its peak and Omega by 7.9e-4 at Omega's peak, 1.4e-3 at most over 0.3 <= k <= 1000
  (predicted <= 1e-3 everywhere). For contrast, the sharp-end USR value f_NL = 5/2 gives a^2 Delta ~ 2.6: the expansion
  is not perturbative there (dOmega/Omega = 471 at the peak) [the review's criterion A F^2 > O(1), 2109.01398:L1112].
