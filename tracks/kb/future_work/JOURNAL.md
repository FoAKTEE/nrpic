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
