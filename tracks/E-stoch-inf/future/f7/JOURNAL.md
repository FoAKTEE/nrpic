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
