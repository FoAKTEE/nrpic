# JOURNAL of kb/tensor_sota (batch 47, decision 0057 item 5)

## Entry 0 (2026-12-01 04:40 PST): set-up and predictions before reading

Package: state of the art for tensor modes (vacuum gravitons and scalar-induced tensors) in
stochastic inflation and in lattice or numerical-relativity simulations of inflation; which
published results a simulation with tensor stochastic sources can be compared with.
Deliverable `SOTA_TENSOR.md`; claims into the knowledge base with machine locators. No card
time (0 card-hours). Worktree merged with main at e188afd5d.

Starting points resolved from the fetched bibliographies (read-only, never copied):
- Paper A = arXiv:2401.08530 `Stochastic_Inflation.tex` L734-781 ("Stochastic gravitons") cites
  `Tasinato22` (decohered gravitons in the sources; bib L2772: PRD 105, 023521; INSPIRE
  query by DOI gives arXiv:2201.10333, file kb-data/meta/inspire/query/df9d12118c18e812.json),
  `Tomita67` (PTP 37, 831; no arXiv) and `Matarrese98` (PRD 58, 043504; INSPIRE by DOI gives
  astro-ph/9707278, query file 8c54d232c754efec.json) for scalar-induced tensors.
- Paper B = arXiv:2512.14649 `PRD_v2.tex`: `Florio2024` = arXiv:2412.19731 (cited L86 and L582
  "for tensor modes"); the authors' earlier simulation paper `Launay2025` = arXiv:2502.06783
  (L86, L424, L486, L488, L520, L541, L582); beside the SUA in the appendix on anisotropic DOFs
  (L564-572): `wands_new_2000`, `salopek_nonlinear_1990`, `rigopoulos_separate_2003`,
  `prokopec_ensuremathdeltan_2021`, "but see" `Tanaka:2023gul` = arXiv:2309.08497 and
  `Tanaka:2024mzw` = arXiv:2408.13673; `cruces_stochastic_2022` = 2107.12735 and `Artigas25` =
  2504.05937 for the momentum constraint.
- In the corpus already (kb.sqlite papers table): 2412.19731, 2502.06783, 2408.13673,
  2504.05937, 2107.12735, and by title search 2604.03628 ("Lattice simulations of
  scalar-induced gravitational waves from inflation"), 2512.13673, 2606.07467, 2610.32592,
  1712.07352, 2109.01398, 1804.08577, hep-th/0703290, gr-qc/0612013, 2111.09163. Not in the
  corpus: 2201.10333, 2309.08497, astro-ph/9707278 (to fetch).

Predictions (written before reading the papers at their locators):
- P1. No published simulation implements the tensor stochastic source of paper A (S_h entering
  the traceless extrinsic curvature) in a 3+1 numerical-relativity or lattice code. Florio and
  Shellard (2412.19731) evolve tensor vacuum fluctuations that are all present in the initial
  data (no noise while modes cross the coarse-graining scale). Refuted if any paper read here
  reports runs with a tensor noise term in the evolution equations.
- P2. Tasinato (2201.10333) is analytic: a Fokker-Planck/Langevin description of coarse-grained
  tensor modes whose de Sitter limit gives the standard spectrum 2H^2/(pi^2 M_Pl^2) (both
  polarisations); no lattice. Refuted if it contains a 3D simulation or a different de Sitter
  amplitude.
- P3. 2604.03628 computes scalar-induced tensor power sourced during inflation on a scalar-field
  lattice (not full GR), with a transverse-traceless projector, for a model with enhanced
  small-scale scalar power (USR or bump), and compares with second-order perturbation theory.
  Refuted if it is post-inflationary or does not compare with perturbation theory.
- P4. Florio and Shellard compare the measured tensor spectrum with the linear (Mukhanov-Sasaki)
  solution and find agreement at small amplitude; their non-linear statement concerns large
  initial tensor amplitudes. Refuted if they report no comparison with linear theory.
- P5. The exact linear references (P_T = 2H^2/(pi^2 M_Pl^2) at crossing, n_T = -2 eps, r = 16 eps,
  next-order slow-roll corrections) are not stated with a locator in papers A and B; a locator
  in the corpus may or may not exist. If none exists they enter the table as [TO VERIFY] with
  the derivation route, not as [VERIFIED].

## Entry 1 (2026-12-01 04:50 PST): reading done; prediction for the reference analysis L1

Reading outcome so far (details and locators in SOTA_TENSOR.md): P1 holds at every locator read
(Florio and Shellard evolve tensor vacuum modes present in the initial data only; Launay's thesis
2610.32592 chap_SINR.tex L8 and L53 says the stochastic graviton sources are not included). P2 holds
(Tasinato 2201.10333 is analytic; de Sitter P_T = 2 H0^2/(pi^2 M_Pl^2) at L1279; n_T = -2 eps at L1526).
P3 partly refuted: 2604.03628 computes the scalar-induced tensors mainly AFTER inflation (post-reheating
re-entry, Newtonian potential evolved linearly), with only an appendix on the inflationary
contribution (L638-715), for which it makes no analytic comparison and no convergence test (L713).
P4 holds (2412.19731 results.tex L176-195, summary.tex L9-10). P5: the leading-order relations have
locators in the corpus (r ~ 16 eps: 2006.16182 main_journal.tex L719-722; P_R ~ H^2/(8 pi^2 M^2 eps):
2203.13852 main.tex L748), and the next-order slow-roll corrections were fetched (Stewart and Lyth,
gr-qc/9302019 main.tex L427-437), so P5's "no locator" guess is refuted for those.

Analysis L1 (registered local run, standard library + numpy/scipy, seconds on one core): solve the
linear tensor mode equation of paper A (eq. eqMSh, L752) and the Mukhanov-Sasaki equation of R from
a Bunch-Davies start on a quadratic-potential background with paper B's quadratic set-up (eps1 = 0.01
and H0 = 1e-5 M_Pl at the start, PRD_v2.tex L410-414; M_Pl = 1 here, reduced), for 25 modes crossing
6 to 10 e-folds after the start; evaluate paper A's tensor source S_h (L775) and scalar source S_R
(L575) with paper B's window (L505-507 region: W = (1 + tanh[s ln(k_sigma/k)])/2, s = 5, sigma = 1).
Predictions before running:
- L1a. Frozen P_T(k) / [2 H_k^2/(pi^2 M^2)] (H at k = aH) = 1 - 2(ln2 + gamma_E - 1) eps_k to within
  3e-4; the leading-order formula alone is low by 0.4 to 0.7 per cent. Refuted if the Stewart-Lyth
  corrected ratio misses by more than 1e-3, or the leading-order miss is outside 0.3 to 0.8 per cent.
- L1b. r(k) = P_T/P_R = 16 eps_k to within 3 per cent; the Stewart-Lyth corrected r to within 3e-3
  relative. Refuted otherwise.
- L1c. Per mode, the variance that paper A's tensor source puts into the traceless extrinsic
  curvature (Frobenius norm, both polarisations, ||e^s||^2 = 2) divided by that of its scalar source
  a^2 eps1 (delta/3 - khat khat) S_R is about 6/eps1 = 600 at eps1 = 0.01 (from |h_s|^2/|R|^2 = 4 eps
  on super-Hubble scales and ||delta/3 - khat khat||^2 = 2/3). Refuted if the time-integrated ratio is
  below 100 or above 2000.
- L1d. With paper B's numbers P_T ~ 2.0e-11 and P_R ~ 1.3e-10 near the start (H0 = 1e-5), r ~ 0.16.

## Entry 2 (2026-12-01 04:55 PST): outcome of L1; claims plan

Run kb-20261201-124725-05470c0 (registered, local, 1 core, about 30 s; outputs copied to
results/ and figures/; both figures looked at):
- L1a HOLDS: P_T / [2 H_k^2/(pi^2 M^2)] - 1 from -0.68 to -0.62 per cent over the 25 modes (eps_k
  from 0.0112 to 0.0123 at crossing); against Stewart-Lyth from -1.6e-4 to -1.3e-4 (within 3e-4).
- L1b HOLDS: r/(16 eps_k) - 1 from -1.8 to -1.6 per cent; r/r_SL - 1 from -4.5e-4 to -3.7e-4.
  P_R/P_R,SL - 1 from 2.4e-4 to 2.9e-4.
- L1c HOLDS: tensor/scalar noise variance in K~_ij from 482 to 529, against 6/eps_k from 488 to 536
  (1 to 1.5 per cent below the estimate). Figure fig_noise_ratio: the scalar source variance has a
  dip at crossing (two humps), the tensor one a single hump; both vanish one e-fold away.
- L1d HOLDS: 2.03e-11, 1.27e-10, 0.16 at the start.
A smoke run of the same script (3 modes) went to scratch/kb/tmp/smoke_l1 before registration
(not used). The claims plan plans/plan_claims.json (17 new claims, 14 verified at their locators,
2 judgements, 1 background) passed a dry run (scratch/kb/tmp/dry_claims: every locator row resolves,
including the four sources fetched today and not ingested; other claim rows unchanged).

## Entry 3 (2026-12-01 05:00 PST): claims written; deliverable; outcomes of P1-P5

- Claims 937-953 written to the working database by run kb-20261201-125258-29e241f (14 fulltext
  checked with every locator row resolved, 2 judgement, 1 background; other rows unchanged).
- Outcomes of the reading predictions (final): P1 HOLDS (no implementation of the tensor sources in
  any paper read; Florio-Shellard is initial-data only). P2 HOLDS. P3 PARTLY REFUTED (2604.03628's
  main SIGW is post-reheating; the inflationary part is an appendix, large-NG only, not converged;
  the inflationary lattice has no metric perturbations). P4 HOLDS. P5 REFUTED in part: corpus
  locators exist for the leading-order relations (2006.16182, 2203.13852) and Stewart-Lyth was
  fetched; the conversion of Stewart-Lyth's amplitude normalisation to paper A's h_ij is not
  derived here (only the normalisation-independent correction factor is used).
- New finding, not predicted at entry 0: paper A and the thesis write the tensor draw with different
  normalisation and opposite-looking signs (claim 943); recorded as a request to E-stoch-inf.
- SOTA_TENSOR.md and README.md written. Not done: ingest of the four fetched sources, snapshot,
  second-agent check of the claims, reading of 2408.13673, 2109.01398, 2111.09163 beyond abstracts.
