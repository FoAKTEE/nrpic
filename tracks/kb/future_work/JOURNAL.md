# JOURNAL of kb/future_work (batch 48a, decision 0058)

## Entry 0 (2026-12-01 05:18 PST): set-up and predictions before the survey

Package: survey per future-work item F1 to F13 of decision 0058 (what is published, before or
since papers A = arXiv:2401.08530 and B = arXiv:2512.14649, that does the item or gives a result
a simulation can be compared with). Deliverable `SURVEY.md`; claims into the knowledge base with
machine locators; posts to E-stoch-inf, core, orch. No card time (0 card-hours). Worktree merged
with main at 57b49aec8. Builds on `tracks/kb/tensor_sota/SOTA_TENSOR.md` (claims 937-953), which
already covers F2 and F10 and the tensor parts of F1, F6, F7: not repeated here.

Read so far (needed to set up, before any prediction about the literature): paper B
PRD_v2.tex L480-543 (scheme, validation, "future work" L520, L536, L543), L548-572 (anisotropic
DOFs, F1 L562, F3 L572), L580-587 (conclusion, F5-F8 L587), L693-711 (tensor sources absent;
RK4 and the stochastic scheme, F9 L711); paper A Stochastic_Inflation.tex L782-896 (uniform-field
gauge section, F11 L800; conclusion, F12 L895, F13 L896); the bibliography keys cited there
(mybiblio.bib, Stochastic_Inflation.bib). A first title/abstract scan of the corpus (762 papers,
working database) for stochastic inflation, PBH, USR, SIGW, lattice and well-posedness papers.

Observation before predictions (paper B L489-497, L711): in ISTORIz the kicks are
integrals over a step of S_k(t) alpha_k with S built from the Mukhanov-Sasaki realisation of R and
a smooth window (s = 5); the random numbers are drawn once (initial R, dR/dt), not per step. So the
forcing is a smooth random function of time, and the "Euler-Maruyama order" remark of L711 applies
in the sharp-window (white-noise) limit. [JUDGEMENT; to be checked against the papers F9 names.]

Predictions (written before reading the literature at locators):
- P1 (F1, F6). The radiation-era second-order kernel has a closed form (Kohri-Terada 1804.08577,
  in the corpus); a delta peak in P_zeta gives Omega_GW with a logarithmic resonance at
  k = 2 k_*/sqrt(3) and a cutoff at 2 k_*; a scale-invariant P_zeta = A gives Omega_GW ~ 0.8222 A^2
  (already a tensor_sota background claim). No paper computes SIGW sourced during inflation in a
  metric (NR) simulation; the only inflation-era lattice SIGW is 2604.03628 (decoupling limit).
  Refuted if a corpus or cited paper reports an inflation-era SIGW spectrum from a simulation with
  metric perturbations.
- P2 (F3). Artigas et al. 2504.05937 show, through the non-adiabatic pressure, that the
  Hamilton-Jacobi/separate-universe truncation of the momentum constraint fails beyond slow roll;
  Cruces-Germani 2107.12735 tie the momentum constraint to the validity of stochastic inflation
  beyond slow roll; Artigas-Pi-Tanaka 2408.09964 add spatial curvature to delta N. No paper other
  than paper B measures K~_ij against K in a 3D USR evolution. Refuted if one does.
- P3 (F4). Published potentials with parameters and a published spectrum exist for: Starobinsky's
  piecewise-linear potential (analytic spectrum), the Higgs-like inflection of papers 2502.06783 and
  B, a Gaussian bump or dip (Mishra-Sahni 1911.00057, cited by B), a step in the potential, and
  constant roll (2606.09690 stochastic). The cheapest on a 256-cell box are those whose feature
  sits within about ln(256/4) ~ 4 e-folds of the start (paper B's window and k_max = N/4).
  Refuted (in part) if fewer than four of these kinds have published parameters and spectra.
- P4 (F5, F8). The quantum-diffusion tail of P(R) is exponential, P ~ exp(-Lambda R), with
  Lambda set by the width of the flat region in units of the diffusion (Pattison et al.
  1707.00537, Ezquiaga et al. 1912.05399, Figueroa et al. 2012.06551, 2111.07437); stochastic
  delta N with importance sampling (Jackson et al. 2206.11234), lattice delta N (Tomberg
  2210.17441, STOLAS 2405.10692, 2604.00978) and the USR lattice of Caravano et al. (2410.23942,
  2506.11795) agree on the tail being heavier than Gaussian but disagree on (i) the validity of
  the separate-universe/delta N step at sudden transitions, (ii) backreaction on the spectrum
  at large amplitude, (iii) one-loop corrections from USR. Refuted if the corpus papers report a
  Gaussian tail in the diffusion-dominated regime.
- P5 (F7). The tree-level tensor and mixed bispectra of single-field slow roll are Maldacena's
  (astro-ph/0210603): <hhh> independent of slow roll at leading order, <zeta zeta h> and
  <zeta h h> with consistency relations; no published 3D lattice or NR measurement of a tensor or
  mixed bispectrum exists (Florio-Shellard measured one-point skewness and kurtosis only). Refuted
  if one is found.
- P6 (F9). Rossler (SIAM J. Numer. Anal. 2010) gives stochastic Runge-Kutta schemes of strong order
  1.0 (Ito and Stratonovich) with order conditions written as rooted-tree conditions; Burrage et
  al. (PRE 2006) is the warning that RK applied naively to the noise drops to Euler-Maruyama order
  (strong 0.5; 1.0 for additive noise). Neither is on arXiv; the conditions must be stated from a
  paper that quotes them (2107.12735 or 2411.12465) or marked TO VERIFY. Refuted if a corpus paper
  states the order conditions in full.
- P7 (F11). No published numerical study solves paper A's uniform-field Langevin system without
  the long-wavelength approximation of the Hamiltonian constraint; paper A's own section V uses
  it (L800), Tomberg 2210.17441 is the related lattice attempt it cites (L796). Refuted if one is
  found (including Launay's thesis 2610.32592).
- P8 (F12, F13). The same group extended the sources to scalar-tensor theories (2606.07467, thesis
  EFT chapter); well-posedness of 3+1 evolution exists for weakly coupled Horndeski and
  four-derivative scalar-tensor EFT in modified harmonic gauge (Kovacs-Reall 2003.04327,
  2407.08775), not for the EFT of inflation in the unitary gauge; path-integral derivations exist
  in fixed de Sitter (Gorbenko-Senatore 1911.00022, Moss-Rigopoulos, Prokopec-Rigopoulos) but not
  with all metric degrees of freedom. Refuted if a well-posed 3+1 stochastic formulation with
  modified gravity or a full-GR path-integral derivation is published.

Planned analysis (registered, local, one core, after the reading): a semi-analytic reference for
F1/F6 (radiation-era SIGW from a peaked P_zeta with the closed kernel), checked against the
published scale-invariant and delta-peak results before it is applied to USR-like peaks.
Prediction for it is written at entry 1, before the run.

## Entry 1 (2026-12-01 05:40 PST): reading done (outcomes of P1-P8 at entry 3); predictions for the reference run R

Reading of the literature at locators is done (sources listed in SURVEY.md as it is written). Two
findings that shape the run, recorded before it:
- F9: Cruces and Germani print the order-1.5 SRK step for additive noise (2107.12735v2
  Stochastic_PRD.tex L793-855). Two things in the printed text look wrong on paper: (i)
  E(I_(1)^2) = h_n^2 (L842) where the variance of the Wiener increment is h_n (their own sampling
  rule L851 gives h_n); (ii) with c^(1) = (1, 0, 0) and beta^(2) = (1, -1, 0) the noise part of a
  step for a time-dependent amplitude b(t) is b(t_n) I1 + b' h I1 + b' I10, while the exact
  integral is b(t_n) I1 + b' (h I1 - I10), so the I10 term has the wrong sign; with beta^(2) =
  (-1, 1, 0) it is right. For constant b the beta^(2) term vanishes. [JUDGEMENT, to be tested]
- F9 context: in paper B (L489-497) and in this repository's AthenaK (scalar_field_noise.cpp
  header, model mukhanov_sasaki) the random numbers are drawn once and the sources are smooth
  functions of time built from the window, so the step-order question of white noise applies to
  the sharp-window limit only. [JUDGEMENT]

Run R (registered, local, 1 core; `scripts/future_refs.py`): Part A, radiation-era SIGW with the
Kohri-Terada kernel; Part B, strong order of four steps on dX = -2 X dt + b(t) dW with an exact
reference (fine increments dW and dZ, 2^14 fine steps, 4000 paths).
Predictions:
- R-A1. The delta peak pushed through my kernel equals the closed form 1804.08577 L322 to < 1e-10
  relative (pure algebra). Refuted above 1e-6 (transcription error).
- R-A2. Scale-invariant P = A: Omega_GW/A^2 = 0.8222 within 0.3 %. Refuted outside 1 %.
- R-A3. Log-normal Delta = 1: peak Omega_GW/A^2 = 0.125 within 15 %, at k/kp within a factor 1.3
  of 1 (Pi-Sasaki approximation quoted in 2109.01398 L981-984). Refuted outside 30 %.
- R-A4. Broken power law n_IR = 4, n_UV = 2: Omega/IR-formula in [0.6, 1.4] at k/kp <= 0.01 (a
  leading-log formula); Omega/UV-formula in [0.8, 1.25] at k/kp >= 10 (a fit). Refuted outside.
- R-A5. Starobinsky linear potential, Lambda = 1700, P_IR = 8.5e-10: UV plateau Lambda^2 P_IR =
  2.46e-3; maximum of P a factor 1.5-4 above the plateau; a dip before the rise; steepest local
  growth between the dip and the first maximum between k^3.5 and k^4.5 (the k^4 bound of
  1811.11158 L111); Omega_GW at k = 20 k0 between 0.85 and 1.05 of 0.8222 P_UV^2; maximum of
  Omega a factor 1-5 above 0.8222 P_UV^2.
- R-B1 (time-dependent b, beta = 0.5). Fitted strong orders: Euler-Maruyama 1.0 +- 0.15, RK4 with
  held increments 1.0 +- 0.15, SRK as printed 1.0 +- 0.2, SRK with beta^(2) reversed 1.5 +- 0.2.
  Refuted (my sign reading wrong) if the printed SRK shows 1.5.
- R-B2 (constant b). Both SRK variants coincide and show 1.5 +- 0.2; EM and RK4-held 1.0 +- 0.15.

## Entry 2 (2026-12-01 05:50 PST): smoke run (not used); script changes; added prediction R-B3

A smoke run of `future_refs.py --quick` (800 paths) went to scratch/kb/tmp/smoke_fw before
registration. It is not used for any number; it is recorded because it changed the script:
- the dip of the Starobinsky spectrum lies below k = 0.05 k0, the lower end of my dip search, so
  the search range was extended to 1e-3 k0 and the slope window moved to [3 k_dip, 0.5 k_max]
  ("once transients have died down", 1811.11158 L111); the spectrum grid now starts at 0.01 k0;
- the smoke numbers already showed that the tail formulas of 2109.01398 (R-A4) and the Pi-Sasaki
  peak value (R-A3) do not match my KT-normalised integrals in amplitude (ratios about 0.21 and
  0.26, and 0.83), while A1 (1e-13) and A2 (0.82224356 vs 0.82224357) match. Predictions R-A3 and
  R-A4 are left as written; the registered run decides them.
- the SRK with reversed beta^(2) showed slope about 2 on the linear problem, above my 1.5: a linear
  drift can hide the leading error term. Added a nonlinear case.
New prediction, written before the registered run:
- R-B3 (drift -2x - x^3, b(t) as R-B1; reference = reversed-sign SRK on the fine grid 2^14):
  EM 1.0 +- 0.15, RK4-held 1.0 +- 0.15, SRK as printed 1.0 +- 0.2, SRK reversed between 1.3 and 2.1.
  Refuted (for the printed table) if the printed SRK reaches 1.3 or more.

## Entry 3 (2026-12-01 05:40 PST): outcome of run R (kb-20261201-133140-7d6c2c8)

Registered local run, 1 core, 71 s wall; outputs copied to results/ and figures/; the figure
`figures/fig_future_refs.png` was looked at (four panels as described below).
- R-A1 HOLDS: delta peak through my kernel vs the closed form 1804.08577 L322, max relative
  deviation 6.7e-14 (panel a: zero at k/kp = sqrt(2/3), log resonance at 2/sqrt3, cutoff at 2).
- R-A2 HOLDS: flat spectrum, Omega_GW/A^2 = 0.82224356 against 0.8222 (KT L349; their comment
  gives 0.8222435684): relative 5e-9.
- R-A3 PARTLY REFUTED: log-normal Delta = 1 peaks at 0.1032 A^2 at k = kp, 17 % below the
  quoted 0.125 A^2/Delta^2 (outside my 15 %, inside the 30 % refutation bound). The quoted value is
  an approximation of Pi and Sasaki; not resolved here.
- R-A4 REFUTED IN AMPLITUDE, HOLDS IN SHAPE: for n_IR = 4, n_UV = 2 my Omega is 0.206-0.211 of the
  IR-tail formula of 2109.01398 L1011-1012 at k <= 0.01 kp and 0.2568-0.2574 of its UV-tail fit
  (L1018-1023) at k >= 10 kp; the ratios are constant across each range, so the k^3 ln^2 k and
  k^(-2 n_UV) laws hold. With n_UV -> 0 the review's UV formula gives F(0)/12 = 3.42 A^2, a factor
  4.2 above KT's flat 0.8222 A^2, so the factor sits in the review's formulas as I applied them, not
  in my integrator (A1, A2). A hypothesis, not tested: the review writes its kernel integral with
  P_Phi (L721-722), and Phi = (2/3) R in radiation gives (2/3)^4 = 0.198. [TO VERIFY]
- R-A5 HOLDS except one bound: Starobinsky linear model, Lambda = 1700: plateau P_UV = 2.425e-3
  (Lambda^2 P_IR = 2.457e-3 up to the 1/Lambda terms); maximum P = 6.40e-3 at k = 3.07 k0 (2.64
  times the plateau, inside 1.5-4); dip at k = 0.0383 k0 with P = 1.02e-3 P_IR; steepest local
  growth in [3 k_dip, 0.5 k_max] k^4.49 (inside 3.5-4.5, at its edge); Omega_GW maximum 1.72e-5 at
  k = 3.46 k0, 3.56 times 0.8222 P_UV^2 (inside 1-5); Omega at k = 20 k0 is 1.054 of 0.8222
  P_UV^2, just outside my 0.85-1.05 (the oscillating plateau of P is slightly above P at 200 k0).
- R-B1: EM 1.00, RK4-held 1.00, SRK as printed 1.02 (HOLDS: the printed beta^(2) loses the order
  for a time-dependent amplitude), SRK with beta^(2) reversed 2.00 (prediction 1.5 +- 0.2
  REFUTED in the favourable direction: on a linear drift the scheme converges at order 2).
- R-B2 (constant b): EM 1.00, RK4-held 0.99, both SRK variants 2.00 (identical, as predicted;
  the order 1.5 +- 0.2 again exceeded on a linear problem).
- R-B3 (cubic drift): EM 1.00, RK4-held 1.00, SRK printed 1.02 (HOLDS), SRK reversed 1.93 (HOLDS,
  inside 1.3-2.1; reference is the reversed SRK itself on the fine grid).
Conclusion for F9 [VERIFIED by run R, a JUDGEMENT about the printed source]: the tableau printed in
2107.12735v2 L813-826 with beta^(2) = (1, -1, 0) is first order for a time-dependent noise amplitude;
with beta^(2) = (-1, 1, 0) it reaches the expected higher order (>= 1.5, here about 2). Its stated
E(I_(1)^2) = h_n^2 (L842) is a misprint (the sampling rule L851 has variance h_n). Whether
Roessler's original table has (-1, 1, 0) is TO VERIFY (SIAM J. Numer. Anal. 2010, not on arXiv).

## Entry 4 (2026-12-01 06:00 PST): locator corrections before the claims

Re-reading the line numbers before writing claims: in entries 1 and 3 I cited Cruces-Germani's
E(I_(1)^2) = h_n^2 at L842 and the sampling rule at L851; the lines are L845 and L853 (the tableau
is L822-830, the step L793-801). The Pi-Sasaki value in 2109.01398 is at L985-988, not L981-984
(SURVEY uses the right lines; the docstring of scripts/future_refs.py keeps L981-984 because the
script is left as it was at run R's commit). No number changes.

Note on times (written 05:40 PST): the clock times in the headers of entries 1-4 were estimated
ahead of the clock; the commit times are the record: entry 0 at 05:18 (e47518e6f), entry 1 at
05:28 (88d46ce70), entry 2 at 05:31 (7d6c2c8c3), run R registered 05:32 and finished 05:33,
entry 3 at 05:34 (9ecad8b38), entry 4 at 05:38 (f8f11e82e). The order prediction-before-run holds.

## Entry 5 (05:43 PST): claims plan; prediction for the dry run and the claim run C

`plans/plan_claims.json` (made by `scripts/make_plan.py`): 34 claims, 31 fulltext with a verify at
the same locators, 2 judgements from run R, 1 open-question judgement. Prediction: the dry run and
the registered run C resolve every locator row (including astro-ph/0210603 and 1811.11158, fetched
today and not ingested, as for the four fetched sources of tensor_sota), leave all other claim rows
unchanged (others.json agree), and add 34 claims. Refuted if any row fails to resolve or another
row changes.

## Entry 6 (05:47 PST): claim run C; outcomes of the reading predictions P1-P8; close

- Run C (kb-20261201-134435-ae382d4) HOLDS its prediction: 34 claims 954-987 written (31 fulltext
  checked, every locator row resolved, including astro-ph/0210603 and 1811.11158; 3 judgements),
  other 953 claim rows unchanged (others.json agree). `results/claims_after.tsv`.
- P1 (F1, F6) HOLDS: KT kernel closed form, resonance at 2k_*/sqrt3, cutoff 2k_*, 0.8222 A^2 (all
  confirmed, run R); no inflation-era SIGW from a simulation with metric (B L562; thesis L291).
- P2 (F3) HOLDS: Artigas et al. (isotropic part, dP_nad growing in USR), Cruces-Germani (order of
  the error); no other 3D measurement of K~_ij vs K in USR found. Not predicted: Tomberg's remark that
  the constraint is followed in practice for frozen squeezed modes (2210.17441 L134).
- P3 (F4) HOLDS: published parameters and spectra or statistics for the Starobinsky kink, the
  Higgs-like inflection, Caravano's eta(N) transient USR, a Gaussian bump (Mishra-Sahni), constant
  roll (2606.09690), paper A's plateau-plus-cubic and the resonance; a step in the potential only
  as a citation (TO VERIFY). The cheapest-first ordering is a judgement.
- P4 (F5, F8) HOLDS with an addition: exponential tails with rate pi^2/(4 mu^2) in flat and USR
  wells, lattice and stochastic delta N agree on heavy tails; the disagreements predicted are found
  (SU at sudden transitions, backreaction at large P, one-loop) and one not predicted: FLRW lattices
  without metric perturbations fail to freeze modes (2606.14853), which bears on the lattice side.
- P5 (F7) HOLDS: Maldacena's shapes read at their lines; no 3D tensor or mixed bispectrum; Florio-
  Shellard only skewness/kurtosis, bispectra announced. Not predicted: a one-point f_NL^(1pt) -> 5/2
  measurement on a USR lattice (2604.00978).
- P6 (F9) HOLDS in part: Roessler and Burrage not on arXiv (not read); the order conditions are not
  stated in any corpus paper (TO VERIFY). Not predicted: the printed tableau's beta2 sign and the
  E(I^2) misprint, both found and the first tested in run R.
- P7 (F11) HOLDS: no study without the long-wavelength approximation; the thesis repeats it.
- P8 (F12, F13) HOLDS: 2606.07467 and the thesis for scalar-tensor sources; well-posedness only for
  weakly coupled 4-derivative scalar-tensor and polynomial vacuum EFTs (with regularisation);
  path-integral pieces only in fixed dS or with linear metric.
Not done: listed in SURVEY.md "Not done here". Next for the kb lead: ingest of two fetched sources,
snapshot with claims 954-987, second-agent check of the claims.
