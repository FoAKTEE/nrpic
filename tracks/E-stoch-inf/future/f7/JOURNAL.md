# Journal of package future/f7 (Track E, item F7 of decision 0058): estimators of non-Gaussianity

Helper of E-stoch-inf, batch 59, 2026-12-02. Processors only (0 card-hours). Plan of record:
`tracks/E-stoch-inf/future/PLAN.md` section F7 (criteria F7-a to F7-d), kb survey F7
(`git show origin/kb/main:tracks/kb/future_work/SURVEY.md`, lines 241-275).

## Entry 1 (2026-12-02 05:40 PST): design and predictions, written before any test or reading runs

### What is built (all in this directory, analysis only; decision 0010)

- `bispec.py`: (a) a binned FFT bispectrum estimator of a real lattice field, bins in |n| (integer wave
  vectors of the box, L = 2 pi), estimator B(b1,b2,b3) = sum_x Z1 Z2 Z3 / sum_x I1 I2 I3 (Z_b the field filtered
  to bin b, I_b the filtered unit field), i.e. the mean of F(n1)F(n2)F(n3) over the lattice's own closed
  triangles n1 + n2 + n3 = 0 (mod N); (b) the local template for zeta = g + b (g^2 - <g^2>), b = (3/5) f_NL,
  from Wick's theorem on the lattice (exact at first order in b with the discrete power P_d of g):
  E[B] = 2 b N^3 <P1 P2 + P1 P3 + P2 P3>_triangles, evaluated with the same FFT trick (no continuum
  approximation, the lattice's mode count); (c) the Gaussian variance of B per bin triple (symmetry factor
  1, 2, 6); (d) inverse-variance combination over configurations, squeezed/equilateral subsets and a chi^2
  of constancy (shape test); (e) the one-point f_NL^(1pt) = (5/18) S_3 (2604.00978v3 main.tex L745-750) and
  the pair regression coefficient a (as `g3/pairs_g3.py` even_part); (f) mirrored pairs: the pair mean of B
  cancels the Gaussian g g g term exactly; (g) the transverse-traceless field h_ij = Lambda[gt_ij - delta_ij]
  (projector of tensor/check/tt_power.py, stencil or continuum k-hat) and two invariant cubic estimators:
  tensor S_hhh = sum_x tr(H1 H2 H3) and mixed S_zzh = sum_x H3_ij d_i Z1 d_j Z2 (the vertex of
  Maldacena's <gamma zeta zeta>, astro-ph/0210603v5 main.tex L1934-1941, structure eps_ij k2^i k3^j).
- Mixed template (exact, my derivation): for h = c TT[d_i z d_j z] + h_G with z Gaussian,
  E[S_zzh(b1,b2,b3)] = c sum_triangles P(k1) P(k2) |k1_perp|^4 with |k1_perp|^2 = 4 A^2 / k3^2 (A the
  triangle's area by Heron), separable in k1^2, k2^2, k3^2, so evaluated exactly with FFTs.

### Tests (run T, `test_estimators.py`, registered) and predictions

Maps: Gaussian g on 128^3 with the measured shell spectrum of the G3 boxes (odd parts of the 128 pairs, band
|n| <= 32), and (one case) P proportional to |n|^-3 in the same band.

- T1 (arithmetic). The FFT binned sum equals a brute-force loop over all closed triangles on a 12^3 field to
  1e-10 relative, for every bin triple. Refuted above 1e-8.
- T2 (null, 16 Gaussian maps). Combined f_NL consistent with 0 within 2 standard errors; the scatter of b over
  maps per configuration equals the analytic Gaussian error with a median ratio in [0.8, 1.25]. Refuted
  outside (then the error model is wrong and every later error bar with it).
- T3 (local planted, F7-a as written: f_NL in {2.5, 10, 50}, 16 maps each, unpaired), sigma_g = 2.2e-3 so
  that eps = (3/5) f_NL sigma_g = 0.0033 (the G3 value), 0.013, 0.066. f_NL = 2.5 and 10 recovered within 2
  standard errors of the 16-map mean, the standard error falling as 1/sqrt(n_boxes) for n = 1, 2, 4, 8, 16.
  At f_NL = 50 the tree template misses the second-order terms (e e e and the power of e); I expect a positive
  relative bias of order eps^2 times a number of order 1-10, i.e. 0.4 to 4 per cent, which the 16-map error
  may resolve: F7-a may FAIL as written at f_NL = 50. The discriminating check: the relative bias scales as
  f_NL^2 (factor 25 from 10 to 50) if it is the second-order term. Refuted if the f_NL = 50 bias exceeds 10
  per cent, or if a bias at 10 is not 1/25 of that at 50 within errors when both are resolved.
- T4 (mirrored pairs, same maps): the pair mean has a standard error at least 10 times smaller than the
  unpaired one at f_NL = 2.5 (the g g g noise cancels), and recovers f_NL within 2 of its own errors at 2.5 and
  10. Refuted if the gain is below 3.
- T5 (G3 regime): sigma_g = 0.494, b = 6.647e-3 (f_NL = 0.01108, the gate's a_zeta), 16 mirrored pairs with the
  G3 spectrum: recovered within 2 standard errors; relative standard error of the 16-pair mean below 1 per
  cent. Refuted otherwise (then the G3 reading below has no calibrated estimator).
- T6 (one-point): f_NL^(1pt) on the same maps recovers f_NL to O(eps^2) with a scatter at least 3 times the
  bispectrum's (the one-point statistic uses one number per box). Refuted if its scatter is smaller.
- T7 (shape): a planted gradient term zeta = g + c [(grad g)^2 - <>]/k*^2 has a non-local bispectrum: the
  per-configuration local b varies across configurations far beyond errors (chi^2/dof > 10), while the local
  maps give chi^2/dof within [0.5, 2]. Refuted if the shape test cannot tell them apart.
- T8 (TT projector): Lambda applied to a pure scalar part (d_i d_j - delta_ij lap/3) E leaves < 1e-12 of it
  (continuum projector on a continuum-built field); a random TT field is unchanged to 1e-12.
- T9 (mixed, planted): 16 maps with h = c TT[d z d z] + h_G at c = 0 and c != 0: c recovered within 2 standard
  errors of the 16-map mean against the analytic Heron template; c = 0 consistent with zero. Refuted otherwise.
- T10 (tensor cubic, planted): h = h_G + c TT[h_G h_G] (matrix product): the tr(HHH) estimator is zero within
  errors at c = 0 and linear in c (ratio of the c and 2c responses 2 within errors); the template here is a
  Monte-Carlo template from an independent set of maps (labelled so: weaker than an analytic one).

### First readings (runs R, `read_g3.py` and `read_tensor.py`, registered) and predictions

Decision 0069: every number below is a statistic of zeta (or h) beyond first order, read from runs with the
first-order kick; it depends on the second-order completion of the kicks, which the first-order formalism
does not fix. The scouting package kick2/dn_pairs of this round measures by how much.

R1, G3 maps (128 mirrored pairs of 128^3, saved zeta and R^NR of `g3/read_pilot.py --save-fields`, run dirs of
E-20261201-134431-f4001b0's command; band |n| <= 32):
- The exact expectations. (i) Modes exiting during USR in a model whose USR ends sharply (|h| >> 1) carry
  f_NL = 5/2 (2604.00978v3 main.tex L1074-1078 [VERIFIED read]; 1712.09998v2 nonattr7.tex L224-225, L615
  [VERIFIED read]). (ii) For a smooth end (h -> 0) the 5/2 does not survive: (3/5) f_NL = (1/2) N_phiphi /
  N_phi^2 = 3[4(eta_V - 3) eta_V + h^2 + 4 eta_V h] / [2 (2 eta_V + h - 6)^2], f_NL ~ 5 eta_0/12 with eta_0 the
  second Hubble flow parameter of the final slow roll (1712.09998v2 nonattr7.tex L124-125, L689-697 [VERIFIED
  read]). Paper B's inflection potential ends USR smoothly: eps2 of the lockstep background at N_f (columns
  Pi_b, ln_a of USR128S `usr.sf.hst`, run E-20261201-153921-9bc2b1f) is about 0.0235 (2 dlnPi/dN + 2 eps1,
  from Pi_b = 2.6476e-7 at ln a = 8.475 and 2.6916e-7 at 9.877), so f_NL ~ 0.0098 [JUDGEMENT: eps2 taken at N_f,
  not at the end surface N* + 15; the formula is a slow-roll estimate]. (iii) The gate's own local coefficient:
  a_zeta = 6.647e-3, f_NL = (5/3) a_zeta = 0.01108; the end-surface map alone a_map = 6.948e-3, f_NL = 0.01158
  (stage/G3/GATE_REVIEW.md lines 146-152, 218-219; runs E-20261201-134431-f4001b0, E-20261202-002155-26bd4c4).
- Shells that exit during USR (listed before reading): USR (eps2 > 3) from N* + 2.52 to N* + 6.55 (SCOPE.md
  line 43); with sigma = 1 and H nearly constant the mode n crosses sigma a H = k at N - N* = ln|n|, so |n| >=
  13 (ln 13 = 2.56) exit during USR and |n| <= 12 before it [JUDGEMENT: window crossing, not k = aH; H varies
  by eps1 < 0.011]. Configurations with all three legs in |n| >= 13 form the "USR subset"; their ratio
  k_min/k_max >= 0.4, so the box has no squeezed configuration inside USR.
- Prediction P-R1a: the combined bispectrum f_NL of zeta is 0.0111 +- 2 per cent (a local map dominates: the
  same pair-even part the gate regressed), 200 times below 5/2. The USR subset gives the same value within its
  errors (the end-surface map does not know when a mode exited). Refuted if the combined value is outside
  [0.0100, 0.0122] or the USR subset exceeds 0.1.
- P-R1b (shape): squeezed (k1 in the lowest bins, k1/k3 <= 1/4) and equilateral subsets agree within 5 per
  cent; the chi^2 of constancy over all configurations may nevertheless exceed its dof (errors per
  configuration of order a per cent with mirroring), because the state's own second-order part (a_R = 3.0e-4,
  4.5 per cent of a_map) need not be local. The R^NR maps' pair-even bispectrum (the state) is non-local:
  its per-configuration b varies beyond errors. Refuted if zeta's squeezed and equilateral f_NL differ by more
  than 10 per cent, or if the state's bispectrum is consistent with one local coefficient.
- P-R1c (one-point): f_NL^(1pt) = (5/18) S_3 of each box, mean over boxes, equals 0.0111 within its larger
  error (S_3 = skewness / sigma: 0.019713 / 0.494 = 0.0399, (5/18) x 0.0399 = 0.0111).

R2, tensor runs (one box each, last dump t = 10.4375, 128^3): SR128T, USR128T, USR128S of
E-20261201-153921-9bc2b1f; SR128Th, USR128Th (scalar amplitude 1/2) of E-20261201-210218-c5e2b57.
- At first order both <hhh> and <zeta zeta h> vanish (independent Gaussian kicks). Predictions: the tensor
  estimator S_hhh of SR128T and USR128T is consistent with zero (chi^2 of the configurations within dof +-
  3 sqrt(2 dof) against the Gaussian errors of the measured spectra), and so is S_zzh of SR128T.
- In USR the scalar amplitude is of order one (sigma_zeta = 0.49), so the second-order part of the TT field
  induced by the scalars, h ~ TT[dz dz], may carry a mixed bispectrum <zeta zeta h> well above the noise in
  USR128T and USR128S. If it does: (i) it is the same in USR128T and USR128S (same scalar random numbers),
  so S_zzh of the difference h_T - h_S is consistent with zero; (ii) it scales as s^4 with the scalar
  amplitude: USR128T / USR128Th = 16 within errors (the leakage of a non-Gaussian zeta into the TT projector
  scales the same way, so this does not separate leakage from induction; the stencil/continuum projector
  pair does, tensor/check (3b)). Refuted if the difference h_T - h_S carries a significant mixed bispectrum
  (then the tensor kicks correlate with the scalar sector at this order), or if the s-scaling is not 16
  within 3 errors where the signal is significant.
- Expected in single-field slow roll (Maldacena): <gamma gamma gamma>/P_T^2 and <gamma zeta zeta>/(P_T P_zeta)
  of order one, so S/N per box ~ sqrt(P_T) x sqrt(N_triangles) << 1 [kb survey F7, JUDGEMENT there]: no
  first-order tensor bispectrum is measurable in a box; these readings bound what the lattice adds.

## Entry 2 (2026-12-02 05:25 PST): outcomes of the tests, run E-20261202-125756-0cd295d (16 seeds, 128^3 and 64^3, 4 cores, 5 min)

`tests.json`, `fig_f7_tests.png` (looked at: (a) bias against boxes, (b) per-configuration estimate of the local and
gradient maps, (c) null scatter over the Gaussian error, (d) mixed and tensor amplitudes). Test spectrum: shell
power of the ten G3 maps b000-b009 (sigma 0.4948), 129 bin triples in 10 bins of |n| up to 32.

- T1 HOLDS: FFT binned sum = brute-force triangle sum to 1.3e-14 (and the same triangle counts).
- T2 (null, 16 maps): error model HOLDS, scatter / analytic Gaussian error median 0.959 (10-90 per cent 0.74-1.24 over
  129 configurations); combined f_NL of the unpaired null maps -0.54 +- 0.27 = -2.04 s.e.: FAILS the 2-s.e. bar as
  written by 0.04 s.e. The estimator is exactly unbiased for a Gaussian field (g -> -g changes the sign of B), so this
  is sampling, but that is an argument, not a run: T2b below adds 48 maps. The maps of T3 share these g, so every
  unpaired T3 leg carries the same -0.54 (unpaired 1.957 +- 0.26 at 2.5, 9.448 +- 0.26 at 10, 49.49 +- 0.28 at 50).
- T3 (F7-a as written, 16 maps): unpaired fails at 2.5 (-2.06 s.e.) and 10 (-2.1 s.e.) by the shared null offset, holds
  at 50 (-1.8 s.e.). Mirrored pairs hold at every amplitude: 2.497 +- 0.0069, 9.989 +- 0.028, 50.05 +- 0.14; s.e.
  against boxes falls as 1/sqrt(n) (fig. (a)). PREDICTION FAILED (my bias): at f_NL = 50 (eps = 0.066) I expected a
  resolved 0.4-4 per cent bias of the tree template; measured +0.1 +- 0.28 per cent, none resolved. The one-point
  estimator does show its O(eps^2) bias there: 49.40 +- 0.034 (-1.2 per cent), and the leading-order algebra of
  S_3 = (6b + 8 b^3 sigma^2)/(1 + 2 b^2 sigma^2)^2 gives -(8/3) eps^2 = -1.16 per cent [derived here; checked by this run].
- T4 HOLDS: pairing gain in the standard error 38 at f_NL = 2.5 (0.26 -> 0.0069); only 2 at 50, where the scatter is
  that of the g g e term itself.
- T5 HOLDS: G3 regime 0.011065 +- 0.000031 against 0.011078 planted (-0.4 s.e.), relative s.e. 0.28 per cent with
  16 pairs.
- T6 FAILED as predicted: the one-point f_NL^(1pt) is MORE precise than the binned bispectrum on these maps (unpaired
  sd 0.55 against 1.1; paired 0.0068 against 0.028 per map at f_NL = 2.5). With 10 bins in |n| the inverse-variance
  combination of bin triples loses information on this steep spectrum (power rises to the band edge, so the
  template varies strongly inside the top bins). For the amplitude of a local term the skewness and the pair
  regression are the better estimators; the binned bispectrum is for the shape. Not tried: finer bins at high k.
- T7 HOLDS: local maps chi^2/dof = 130/128 at every amplitude (and the G3 regime); the gradient term 56874/128.
- T8 HOLDS: scalar part left 1.5e-16, idempotence 2.5e-16, trace 1.1e-16, divergence 8.8e-17.
- T9 (mixed, 16 maps 64^3): c = 0 gives -0.0071 +- 0.0045 c1 (-1.6 s.e., holds); c = c1 gives 0.9834 +- 0.0076
  (-2.2 s.e., FAILS the bar as written by 0.2 s.e.). Subtracting each map's own c = 0 estimate (same z and h_G), the
  planted response is 0.9905 +- 0.0066 (-1.4 s.e.); the Heron template equals the Monte-Carlo mean of the planted
  part per configuration with median ratio 1.002 over 33 configurations (one pull -3.2). The template is verified
  to about 1 per cent, not better; T9b adds 48 maps.
- T10 (tensor, MC template): null 0.0057 +- 0.0027 c1 (chi^2 22.9 for 17 dof); c1 recovered 0.998 +- 0.018;
  LINEARITY FAILED: the response at 2 c1 is 1.862 +- 0.032 (ratio 1.877 instead of 2, -4 s.e.). My choice of planted
  amplitude (rms of c1 TT[hh] = 0.3 rms h) makes the c^3 term (TT[hh] in all three legs) visible. That is a
  hypothesis; T10b tests it.

Predictions for the follow-up run Tb (`test_estimators.py --followup`), written before it runs:
- T2b: 48 further null maps (seeds 16-63): combined f_NL of all 64 unpaired null maps within 2 s.e. of 0 (s.e. about
  0.15). Refuted if beyond 3 s.e. (then a bias of the unpaired estimator exists after all).
- T9b: 48 further maps: planted response (c1 - c0)/c1 = 1 within 2 s.e. (s.e. about 0.0033 over 64 maps). Refuted if
  it stays 1 per cent low at more than 3 s.e. (then the Heron template or the planted field has a 1 per cent defect).
- T10b: the odd part [S(c) - S(-c)]/2 at c in {c1/4, c1/2, c1, 2c1} follows c R1 (1 + kappa c^2) with one kappa:
  kappa c1^2 = -0.017 +- 0.01 from the 2 c1 point; the c1/4 and c1/2 responses within 1 per cent (1.5 s.e.) of
  linear. Refuted if the c1/4 or c1/2 response departs from linear by more than 3 s.e. (then the estimator, not the
  cubic term, is non-linear).

## Entry 3 (2026-12-02 05:15 PST): outcomes of the follow-up tests (run E-20261202-130501-2637420) and of reading R1 (runs E-20261202-130356-ab71a7a, figure redrawn in E-20261202-131136-d7ed58a)

Follow-up, `followup.json`, `fig_f7_followup.png` (looked at):
- T2b HOLDS: 64 unpaired null maps give -0.30 +- 0.15 (-1.95 s.e.; the 48 new maps alone -0.21 +- 0.18). The one-point
  estimator on the same maps gives -0.155 +- 0.079 (-1.96 s.e.): the two are correlated on the same maps. No bias at
  3 s.e.; the per-map sd 1.21 equals the Gaussian 1.18.
- T9b HOLDS: planted mixed response 0.9962 +- 0.0031 of the Heron template over 64 maps (-1.2 s.e.); null -0.0003 +-
  0.0019 c1; template / Monte-Carlo median ratio 0.9986 over 33 configurations (fig. (b)). The exact mixed template is
  verified to 0.3 per cent.
- T10b: the linear coefficient of the tensor estimator, from the part odd in c, is 0.9935 +- 0.0042 of the
  Monte-Carlo template (-1.5 s.e.); the cubic term is kappa = -0.0275 +- 0.0016 per c1^2 (my prediction -0.017 +- 0.01:
  missed by 0.0005 beyond its bar). The responses at c1/4 and c1/2 are 0.9918 +- 0.0068 and 0.9866 +- 0.0066 of c R1,
  i.e. within 0.2 and 0.7 per cent of the linear coefficient (prediction held). Caution: the odd part is exactly
  c R1 + c^3 R3 map by map, so a two-parameter fit to four points has chi^2 = 0 by algebra; what this run tests is the
  normalisation (a0 = 1) and that the 2 c1 departure of T10 is the cubic term (it is, at 17 s.e.). The tensor
  estimator is therefore verified for linear response and null to about half a per cent with a Monte-Carlo template;
  an analytic tensor template is not written.

R1, the G3 maps (128 mirrored pairs; `g3_bispec.json`, `fig_f7_g3.png` of the redraw, looked at: per-configuration
f_NL over the combined value for zeta and the state, subsets, the four estimators of zeta):
- P-R1a HOLDS. Combined bispectrum f_NL of zeta from the pair means: **0.011074 +- 0.000009** (129 configurations;
  s.e. over 128 pairs). Pair regression in the same run (5/3) a = 0.0110778 (the gate's a_zeta = 6.647e-3 reproduced:
  6.6467e-3); one-point (5/18) S_3 = 0.011077 (pair mean, +- 0.000004). The bispectrum agrees with the gate's
  quadratic coefficient to -0.4 s.e. (0.04 per cent). The USR subset (all legs |n| >= 13, 10 configurations):
  0.011067 +- 0.000010, the same. Sharp-end USR's 5/2 is 226 times larger; the smooth-end estimate 5 eta_0/12 = 0.0098
  (my eps2 at N_f) is 12 per cent low; the delta-N formula of 1712.09998v2 L689-690 is what the end-surface map
  computes, and (5/3) a_map = 0.01158 minus the state's part 0.000505 gives 0.011075, the measured value.
- P-R1b, zeta: squeezed (32 configurations) 0.011098 +- 0.000032, equilateral (10) 0.011069 +- 0.000012, pre-USR
  subset (63, all legs |n| < 13) 0.011212 +- 0.000060 (+2.3 s.e. from all; not judged, one of five subsets); slope in
  k1/k3 -4.4e-5 +- 2.1e-5 (2.1 s.e.). Chi^2 of one constant over all configurations 120.3 for 128 dof: zeta's
  bispectrum is consistent with a single local coefficient at a per-configuration precision of 0.44 per cent rms.
  My hedge (chi^2 may exceed its dof through the state) did not happen: FAILED as a hedge, the simpler prediction
  (local) holds.
- P-R1b, state: HOLDS. -R^NR's pair-even bispectrum is strongly non-local: combined -0.000505 +- 0.0000004 (regression
  -0.0005015; the gate's -(5/3) a_R = -0.00050), chi^2 12964 for 128 dof, per-configuration spread 4.5 per cent rms
  of itself, squeezed -0.000455 (0.90 of the combined), equilateral -0.000508; the most squeezed configurations
  (k1/k3 ~ 0.1, high k3) sit at 0.6-0.9 of the combined value (fig. (b)). A 10 per cent shape effect on a 4.5 per cent
  component is about 0.4 per cent of zeta's bispectrum, the size of zeta's per-configuration errors, which is why
  zeta's chi^2 does not see it.
- P-R1c HOLDS: one-point 0.011077, single-box s.e. 0.00017; the unpaired bispectrum per box has s.e. 0.00045 (Gaussian
  0.00047): on these maps the one-point statistic is 2.7 times more precise for the amplitude (as in T6).
- Decision 0069: the bispectrum f_NL of zeta is the sum of the end-surface map's 0.01158 (set by the background
  delta-N map, not by the kick's second-order completion) and the state's -0.000505 (second order in the lattice
  field at N_f, read with the first-order kick). The second part is the one the completion can change, by order one
  according to decision 0069 item 2 (second-order phi changed by 4 to 46 per cent); the statement that zeta's
  bispectrum is local with f_NL = 0.0111 is therefore completion-dependent at the 0.0005 level (4.5 per cent), and
  the state's shape is not a result of the papers' formalism until kick2/dn_pairs (or the paired set of decision
  0069 item 2(c)) measures it both ways.

## Entry 4 (2026-12-02 05:30 PST): outcomes of reading R2 (run E-20261202-131108-3ef2d53) and prediction for R2b

`tensor_bispec_{sr,usr,usrS}.json`, `fig_f7_tensor_{sr,usr,usrS}.png` (looked at: pulls of every configuration against
16 phase-randomised surrogates, and the amplitude c of the pattern h = c TT[d zeta d zeta]). Last dumps (t = 8.5 SR,
10.4375 USR), 128^3, 28 tensor and 55 mixed configurations in 5 bins up to |n| = 32. Stencil projector first
(continuum in brackets).
- Tensor-on boxes, as predicted: <hhh> chi^2 29.8 (27.8) SR128T, 21.6 SR128Th, 19.1 (19.8) USR128T, 28.2 USR128Th,
  against a surrogate distribution 28-30 +- 6-9 for 28 dof; <zeta zeta h> chi^2 55.5, 54.6, 61.3, 58.3 against 54-56 +-
  7-10 for 55 dof. Amplitudes of the pattern c TT[d zeta d zeta]: USR128T c = (-2.1 +- 16) x 10^-11 (code units, k = n),
  i.e. a part of h of that form below 0.42 per cent of rms h (3 s.e.; rms h = 8.14e-6); SR128T c = -0.19 +- 0.48, below
  0.36 per cent of rms h. Consistent with zero at first order: HOLDS. Note: T and Th share the tensor realisation (rms h
  8.140e-6 in both), so their pulls are nearly the same pattern; they are not independent tests.
- The difference h_T - h_S (USR128T minus USR128S, same scalar random numbers): chi^2 28.1 and 58.3, c = (-2.1 +- 11) x
  10^-11: zero, as predicted (i), but trivially so, since the kicked tensor (8.1e-6) dominates both.
- My hedge that USR128T itself would show a mixed signal FAILED: the kicked tensor field is 2.6 x 10^6 times the
  induced one, so the induced pattern (below) sits five orders below the noise of a tensor-on box. Prediction (ii)
  (s^4 scaling between USR128T and USR128Th) is therefore NOT TESTABLE with these runs.
- NEW, the scalar-only box USR128S: its TT field (rms 3.2e-12 stencil, 2.5e-12 continuum) carries a mixed bispectrum
  of the pattern TT[d zeta d zeta]: c = (1.107 +- 0.031) x 10^-15 stencil, (1.103 +- 0.030) x 10^-15 continuum, 36
  standard errors from zero, chi^2 4326 (4401) for 55 dof; and a tensor three-point function, chi^2 834 (859) for 28
  dof against 28 +- 7. The amplitude is the same with both projectors to 0.4 per cent while the TT rms changes by 20
  per cent between them: the correlated part is not the projector's leak of the scalar sector (tensor/check (3b)
  located the leak in the projector's direction mismatch); it is a second-order TT field correlated with d zeta d
  zeta, which accounts for 2.5 (3.1) per cent of that box's TT rms. Decision 0069 item 2: the consistent kick changes
  nothing in the TT field within rounding, so this second-order TT statistic is the one of this package least exposed
  to the completion; it is still read with the first-order kick.

Prediction for R2b (`read_g3_tensor.py`, written next): the G3 boxes are scalar-only USR runs of the same model and
mode file (deck g2prod usr_prod, nmax2 = 1024) with mirrored pairs and final dumps holding gt_ij. On pairs 0-7:
- the pair mean of the mixed estimator keeps the part even in the first-order fields, the pair difference the odd part.
  The even part gives c = (1.10 +- 0.10) x 10^-15 per pair, the same value in every pair within about 3 per cent of
  pair-to-pair scatter, and the mean over 8 pairs consistent with USR128S's 1.107e-15 within 3 of its errors. Refuted if
  the pair mean differs from USR128S by more than 10 per cent (then the signal depends on the seed or deck) or if the
  scatter over pairs exceeds 10 per cent.
- the odd part (pair difference) is consistent with zero over the 8 pairs (within 3 s.e.). Refuted otherwise (then a
  first-order leak correlates with zeta zeta).
- zeta from the delta-N map and -R^NR give the same c within 1 per cent (they differ only at second order, which
  enters this estimator at third order).

Amendment to the R2b prediction (05:25 PST, before the registered run; a development pass on pairs 0-2 has been seen:
c_even 1.125e-15 with 0.2 per cent pair scatter, odd part -0.9e-17, <hhh> chi^2 even 441699 and odd 1294 for 28 dof
with variances from 3 pairs): the registered run reads pairs 0-15 instead of 0-7. The predictions above stand as
written; the dev numbers are not used. Added: the odd part of <hhh> need not vanish configuration by configuration in
a single box, but its mean over 16 pairs is predicted consistent with zero (chi^2/dof below 2 with 15-pair variances);
refuted above 3.

## Entry 5 (2026-12-02 05:30 PST): outcome of R2b (run E-20261202-132436-e4f97f4, 16 mirrored G3 pairs)

`g3_tensor.json`, `fig_f7_g3_tensor.png` (looked at: per-pair even and odd amplitudes, chi^2 of <hhh>).
- HOLDS: the even part (pair mean) of the mixed bispectrum projects onto TT[d zeta d zeta] with c = (1.0916 +- 0.0023)
  x 10^-15 for the delta-N zeta and (1.0907 +- 0.0023) x 10^-15 for -R^NR (ratio 1.0009, within the predicted 1 per
  cent); pair-to-pair scatter 0.85 per cent; against USR128S's single box 1.107 +- 0.031: -0.5 of its errors.
  The 16 G3 boxes (deck g2prod usr_prod, seeds 20262000-15) and USR128S (deck usr_paper with tensor sources off) carry
  the same induced TT pattern: it is a property of the model and the code at 128^3, not of one seed.
- HOLDS: the odd part (half difference) is (-0.9 +- 1.7) x 10^-18, chi^2 58.6 for 55 dof (zeta), 45.1 (-R): zero.
- <hhh>: even part chi^2 159835 for 28 dof (the induced TT field has a large three-point function); odd part 31.7 for
  28 dof: zero, as predicted.
- A caution I did not predict: weighting the single members (variance of even plus odd parts) gives c = 1.197 and
  1.212 x 10^-15 for the + and - members, 10 per cent above the even-part weighting. A pure template signal would give
  the same c under any weights, so the measured mixed bispectrum departs in shape from TT[d zeta d zeta] by about 10
  per cent; c is a projection onto that template, not a fit of it. The per-configuration ratio to the template was
  not saved and is not judged here.
- Scale: the induced TT field of these boxes has rms 2.9-3.1 x 10^-12 (code units), the kicked tensor field of the
  tensor-on boxes 8.1 x 10^-6; the pattern c TT[d zeta d zeta] is 2.5 per cent of the induced rms (USR128S).
- Decision 0069: the consistent kick changes nothing in the TT field within rounding (0069 item 2), so this second-order
  TT statistic is the one of the package least exposed to the completion; zeta enters at first order here (its
  second-order part enters at third order, confirmed by the zeta/-R ratio 1.0009). It is still read with the
  first-order kick, and the gauge of the TT field (geodesic slicing, zero shift) is not mapped to a published
  convention (decision 0069 item 2(e)): no comparison with a published induced-tensor formula is made.

Record (05:35 PST): unregistered development passes exist in scratch/E-stoch-inf/tmp/f7/ (dev1: test script with 2
seeds; devT: tensor reader on SR128T with 2 surrogates; devG3T: R2b on 3 pairs; replot: figure trial). They were run to
find bugs, are not cited anywhere, and every number in entries 2-5 comes from the registered runs named there.
Open at the end of this session: the analytic tensor template (T10 uses a Monte-Carlo one); finer high-k bins for the
amplitude (T6); a <zeta h h> estimator; the per-configuration shape of the induced <zeta zeta h> (R2b caution); the
remaining 112 G3 pairs for R2b; mesh dependence of R1 (needs q0152-q0154 read with --save-fields).
