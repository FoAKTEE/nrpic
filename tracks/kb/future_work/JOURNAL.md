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
