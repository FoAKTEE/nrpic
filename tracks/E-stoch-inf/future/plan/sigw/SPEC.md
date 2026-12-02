# SIGW scope: reproducing the published inflation-era lattice calculation with an induced tensor spectrum

Lead of E-stoch-inf, batch 66, 2026-12-02. Decision 0076 item 4 (amends the order of 0074 item 4(d)); decision 0075
item 4 (a box on the peak of the induced spectrum). A scope text: NOTHING is entered for it; the orchestrator rules.
Source read as text at its lines: arXiv:2604.03628v2 `main.tex` in `kb-data/raw/arxiv/2604.03628/v2/src/` (754
lines), cited below as L<n>. Labels: [VERIFIED] read at the line; [JUDGEMENT]; [TO VERIFY].

## 1. What the paper computes

- **Pipeline** (L120, L280-284, L328-336): (i) a non-linear lattice of the inflaton alone through slow roll (SR), an
  ultra-slow-roll (USR) phase and SR again, "starting from sub-horizon fluctuations" (L120): the inflaton with the
  homogeneous Friedmann equations in conformal time, decoupling limit, no metric perturbations (L692-693; "Additional
  terms arising from metric perturbations ... are suppressed by epsilon and are neglected", L656), leapfrog,
  periodic (L697); zeta by a non-perturbative lattice delta N (L356-358, L697; the procedure is of arXiv:2506.11797);
  (ii) after reheating, the Newtonian potential evolved LINEARLY in a radiation era from Phi_0 = (2/3) zeta (L222-226),
  the second-order tensor field sourced by the Newtonian-gauge scalar stress, all primordial non-Gaussianity kept in
  the real-space initial field (L332-333). [VERIFIED]
- **Noise**: none. It is a classical lattice of the full field from sub-horizon vacuum fluctuations, not a stochastic
  (coarse-grained, kicked) system; the paper contrasts itself with stochastic implementations (L488). [VERIFIED]
- **Models** (L345-351, table L390-436): eta_H(N) piecewise constant with smooth joins; the potential is
  "reconstructed" from eta_H(N) (L351, after Franciolini et al. 2022): no closed form is printed. Table: Case I
  (Wands duality) eta_II = 3.5, eta_III = -0.5, Delta N = 2.6 + 0.29 log10 P^max_tree; Case II (repulsive) 3, -0.5,
  3.3 + 0.38 log10 P; Case III (attractive) 4.5, -0.5, 1.8 + 0.19 log10 P; large non-Gaussianity "USR-CR-SR" 8, -5,
  0.86 + 0.088 log10 P with a constant-roll phase of one e-fold (L391). Fifteen mild models in all (L470); momenta in
  units of k_ref = a(N_in) H(N_in) (L385). [VERIFIED]
- **Box, band, resolution**: NOT in this source. The set-up is that of the earlier USR-lattice papers
  (Caravano:2024moy, Caravano:2025diq = arXiv:2506.11797, L118, L458); neither is in the corpus (2506.11797 is not under
  kb-data/raw/arxiv; the 2403.12811 that is there is a different model with 512^3 points and L = 12/k0, its L205).
  Convergence is shown by changing N_pts and L "by factors of order two" (L721-727), peak differences at the per cent
  level. [VERIFIED that the numbers are absent; the values TO VERIFY by a fetch of 2506.11797]
- **What is plotted**: (a) the main result, the post-reheating Omega_GW(k) today (L317-321, Figs. mild and large-NG,
  middle panels) against the semi-analytic Gaussian prediction with the tree-level and with the lattice P_zeta
  (L466, L472); this is gauge-independent at late times in a radiation era (footnote L300). (b) The inflationary part
  ("GW 1", appendix L638-716): P_h at the end of inflation, in the FLAT gauge, source d_i phi d_j phi only (L648-653),
  with an arbitrary initial-time cut-off of the emission integral ("divergent when eta_h -> -infinity", L689; "set an
  arbitrary cut-off", L644), shown only for the large-NG set (Fig. large_NG_inflationary, L702-705), with no
  analytic prediction and no convergence test (L711). For the mild set it lies "below the numerical noise" (L458).

## 2. What a run of our code needs to produce the same quantity

Two targets; (b) is the one decision 0074 item 4(d) means, (a) is the paper's main result.

**(b) Inflation-era tensor power in the flat gauge, large-NG model.**
- Potential: their V(phi) as a TABLE (no closed form, L351), reconstructed by us from eta_H(N) of L390-436 (a
  reference script in `future/plan/sigw/`, to write; checked by its eta_H(N) on the background). Until core's table
  repair is released (decision 0075 item 5, 0076 item 1), tabulated as V - V0 with v_offset = V0.
- Initial slice and kicks: their lattice is a full-field one from sub-horizon vacuum. Our nearest deck is the F6 form
  of round 2 (slice window at 3/4 k_Nyq, kicks off), which puts every lattice mode into its Bunch-Davies state at t*,
  scalar sector this time. A kicked (stochastic) twin is ours to add, not theirs to compare with.
- Sign pairs: production members as sign pairs (decision 0074 item 4(c)) with the metric and At_ij in the lean dump;
  the even part is the second-order field of geodesic slicing; `sf_tt2.poisson_terms` maps it to the Poisson gauge;
  a map to the FLAT gauge is not in sf_tt2 and is part of the reference of section 4 (another first-order generator in
  the same second-order rule, tt_second_order.md section 8 (ii)(A)).
- Band: the modes from the window down to |n| = 1; nmax2 as the F6 deck (3969 at 128^3, (N/2 - 1)^2 at N).
- Cost [JUDGEMENT from q0147, q0151, entry 6 of future/round1]: 128^3 0.1-0.2 card-hours a member, 256^3 0.6;
  one pair per model and amplitude at 256^3 1.2 card-hours and 21.5 GB with the 16-variable lean dump; the large-NG
  model at one amplitude plus one mild model as a null (their inflationary part is below noise there) 2.4 card-hours.
  512^3 does not fit one card with Z4c (about 60 variables x 1.07 GB) and the stochastic module runs on one rank only.
**(a) Post-reheating Omega_GW.** Our code has no reheating and no radiation era (tt_second_order.md section 8 (ii)(B)).
  Their stage (ii) is linear: Phi_k(eta) = T_Phi(k, eta) (2/3) zeta_k (L222-226) with the radiation transfer function,
  and the tensor field is the Green's-function integral of a quadratic real-space source. Applied to OUR zeta map (the
  delta-N reading of a run) it is analysis of AthenaK output with exact transfer functions [JUDGEMENT that this is
  allowed by decision 0010; the orchestrator rules], a lattice extension of `future/f1_kernel` that keeps the map's
  non-Gaussianity. It needs no card beyond the inflation runs.

## 3. What cannot be matched, and why

1. Their box, number of points and k range: not printed here (section 1); until 2506.11797 is read, a like-for-like
   resolution is unknown. If it is 512^3 it is out of reach (one card, one rank).
2. Their slicing and the metric: they drop the metric perturbations in the inflation stage (decoupling limit, L656);
   ours keeps them (Z4c). The difference is order epsilon for the source [their statement] but the gauge of the field
   differs: a mapped flat-gauge field from our run includes metric terms they neglect.
3. Their cut-off of the emission integral (L644, L689): an arbitrary eta_h; our lattice has its own UV cut-off (the
   window and the mesh). Only the shape and order of magnitude of their appendix figure can be compared, read off a
   figure with its locator (decision 0023 item 4), never a data file.
4. Their potential is reconstructed; ours would be our reconstruction from their eta_H table (an independent
   reconstruction can differ in the joins: "smooth interpolations", L351, width not printed [TO VERIFY in 2506.11797]).
5. Their zeta is a lattice delta N on their own end surface; ours (G3 table map) uses an end surface we choose: the
   post-reheating comparison (a) inherits that choice.

## 4. The reference core is to derive (specification)

**Quantity.** The ensemble mean over realisations of the TT power per shell of the second-order part of the metric,
<|X_q|^2>, for the code's geodesic slicing, the Poisson gauge and the flat gauge, at a given time, for a given deck.
**Inputs.** The deck (potential or table, background phi_b, Pi_b and the lockstep a, H), the mode file (per shell the
mode functions and the window or kick history; for an F6 deck the Bunch-Davies slice), N, L, nghost (stencil symbols,
so that the lattice reference equals the run's expectation, not the continuum's), the time list, the set of shells,
whether the decoupling-limit source alone (d_i phi d_j phi, flat gauge, as L648-653) or the full source is wanted.
**Method** (core's choice; tt_second_order.md section 8 (ii)(A)): the double sum over shells of the quadratic source
contracted with the TT projector, integrated with the Green's function of (2.8) per wave vector; no realisation.
**Outputs.** Per shell: <|X|^2> in each gauge; the decoupling-limit part; the stencil leak of u2 (CHECK.md section 7
of tt2/check, the omitted term) as a separate column; per-shell counts.
**Tests with numbers a run could refute** (each a prediction to be written by core before it runs):
- R1 plane-wave limit: one pair of plane waves on de Sitter, against U3 of tt_second_order.md (closed form), 1e-7 at
  step 0.01, ratio 16 per halving of the step (order 4).
- R2 ensemble against realisations: 32^3, slow-roll and inflection decks, eight seeds of sign pairs at noise level 0:
  the seed mean of the measured even-part power per shell (|n|^2 <= 16) within 3 standard errors of the reference on
  at least 90 per cent of the shells; refuted below 75 per cent.
- R3 gauge maps: the flat-minus-geodesic and Poisson-minus-geodesic differences of a single pair against the closed
  form of kb's (G.1) to 1e-12 relative; the two lattice forms of the map (tt2/check section 5) quoted as a band.
- R4 decoupling limit: the ratio of the metric terms to the d_i phi d_j phi term scales as epsilon: two backgrounds
  with epsilon differing by 4 give a ratio of 4.0 +- 0.4 on |n|^2 <= 16; refuted outside [3, 5].
- R5 F6 deck: the reference with the Bunch-Davies slice grows with the UV cut-off as the emission integral does (L689):
  doubling the window wave number raises the shell-1 power by a factor that core predicts before the run.
**Not asked of the reference**: the post-reheating stage (that is analysis, section 2 (a)); noise levels 1 and 2
(decision 0074 item 4(e)); several fields.

## 5. A box placed on the peak of the induced spectrum (decision 0075 item 4)

Facts [VERIFIED in future/f1_kernel]: paper B's inflection spectrum peaks at k = 170 a*H* with Delta_zeta = 1.15, a
256-cell box holds 0.79 to 0.24 of the induced spectrum across its band, and no box run so far contains the peak of
the induced spectrum. Cost of a box on the peak: the same deck started about ln(170/16) = 2.4 e-folds later (band |n|
<= 32 covering 5-170 a*H*) or with L smaller by that factor; one 256^3 member 0.6 card-hours, a sign pair 1.2 and 21.5
GB; four seeds for a per-shell mean 4.8 card-hours.
**Case against (my proposal: do NOT run it for paper B's model)** [JUDGEMENT]: there Delta_zeta is of order one, the
kernel is outside its perturbative regime (decision 0075 item 4: only ratios mean anything), trapping and PBH
formation set in (2604.03628 L524, L543), and no published induced spectrum exists for that potential in the corpus:
the run would measure a number nobody can check, at a cost of 1.2-4.8 card-hours.
**Case for, in a different form (proposed)**: place the box on the peak of one of 2604.03628's MILD models at
P^max_tree = 1e-3 (Case I, Delta N = 2.6 - 0.87 = 1.73 e-folds, L398-402), where the published Omega_GW (main result,
figure) and the semi-analytic kernel both apply and our f1_kernel and the lattice extension of section 2 (a) give a
three-way comparison. Cost: the table potential (section 2), one 256^3 sign pair 1.2 card-hours, 21.5 GB; four seeds
4.8 card-hours. Preconditions: the reference of section 4 for the inflationary part, 2506.11797 read for the box,
core's table repair released.

## 6. Order proposed (for the orchestrator's ruling; nothing entered)

1. kb: fetch 2506.11797 (one call) and read box, N_pts, k range, the joins of eta_H(N), the lattice delta N.
2. Track E: reconstruct V(phi) of Case I and of the large-NG model from the table; processor check of eta_H(N).
3. core: the reference of section 4 (one source session), tests R1-R5.
4. Track E: 32^3/64^3 processor sign pairs of the two models (F6 form), read against the reference (R2 at the
   models' amplitude).
5. Cards only then: 256^3 pairs, large-NG (inflationary part, their appendix figure) and Case I at P = 1e-3 (post-
   reheating Omega via section 2 (a)): 2.4 card-hours, 43 GB.
