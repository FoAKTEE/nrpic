# JOURNAL of the work package periodic_threshold (Track A, wave 2)

Helper of A-emd-pbh. Predictions are written before each test; outcomes are appended
below them, including failed predictions. Labels: [VERIFIED] read at a locator or
computed in a registered run, [BACKGROUND], [JUDGEMENT], [TO VERIFY]. Times UTC.

---

## 2026-11-15, P0: design numbers of the set-up (written before the run)

Script `scripts/design_numbers.py` (pure arithmetic, no simulation). Code units of
`cosmo/README.md`: G = c = 1, H_i = 1 at a_i = 1, matter era, conformal time tau with
a = (1 + tau/2)^2; peak profile and eigenvalues of arXiv:2609.14218 (MDPBH.tex:839,
907-908; horizon entry k^2/(a^2 H^2) = 6, MDPBH.tex:709-719).

Predictions (consistency checks of the formulas, each would expose an error in them):
- with the paper's start k/(a_i H_i) = 1/5: horizon entry at a_H/a_i = 150 and
  t_H/t_i = 750 sqrt(6) = 1837.1 (the paper's t_H = 100 sqrt(6)/k with t_i = 2/(3 H_i),
  H_i = 5k, MDPBH.tex:549, 718);
- the amplitude whose top-hat collapse time of the compaction shell is 250 t_H is
  mu = 0.048 (scope run A-emd-pbh-20261115-112625-e854f12, SCOPE.md section 2, H1);
- the box of side 2L = 20/k is 100 initial Hubble radii and 8.16 Hubble radii at horizon
  entry; it shrinks in Hubble units as t^(-1/3).
Refuted (formula error) if any of the three differs beyond rounding.

## 2026-11-15, T1: what the existing tool builds for the peak (written before the run)

Question: can `cosmo/ic/make_field.py` (linear Newtonian-gauge dictionary from a
growing-mode density delta_N, Zel'dovich lattice, nonlinear constraint solve on the torus
for the particles) build the single-peak data, and how large is its error?
Driver `scripts/make_peak_ic.py`: zeta = 2 ln Psi of MDPBH.tex:839 on the mesh, delta_N =
-(2/5) lap(zeta)/(a_i H_i)^2 (linear growing mode, psi_N = -(3/5) zeta in the matter era
[BACKGROUND]), then `make_field.build` unchanged; peak at the box centre.
Cases: e = 0.2, p = 0; mu = 0.03 and 0.5; start eps_i = k/(a_i H_i) = 0.2 (the paper's),
1, sqrt(6) (horizon entry); 64^3 cells, one particle per cell, box 20/k.

Diagnostic: the change the constraint solve makes to the conformal factor of the
dictionary, c = max|psi - psi_dict| / max|psi_dict - 1|. The linear dictionary is
consistent with the constraints at first order, so c measures the second-order
mismatch, which the solve absorbs into the spatial curvature.

Prediction [JUDGEMENT]: the mismatch in K^2 and 16 pi rho is O(H^2 psi_N^2); absorbed by
the curvature, it changes psi by O((a H/k)^2 psi_N^2), so c ~ (aH/k)^2 |psi_N| ~
0.6 mu / eps_i^2 up to a coefficient of order one: c ~ 0.5 for (0.03, 0.2), ~ 10 for
(0.5, 0.2), ~ 0.02 and 0.3 at eps_i = 1, ~ 0.003 and 0.05 at horizon entry. Refuted if c
does not scale with mu at fixed eps_i (then the mismatch is first order: a gauge or
normalisation error of the driver or the tool) or if c is below 1e-3 at (0.5, 0.2) (the
dictionary would then be consistent at second order and my estimate wrong).
Also recorded: the largest lattice displacement in cells, mass ratios, the residuals of
the solve, and, from the gradient-expansion data of MDPBH.tex:515-543 evaluated on the
same mesh, the size of the non-conformally-flat part (4/5) p_ij/(aH)^2 that the file
format NRCOSMO1 cannot carry.

### T1, smoke test of the driver before the registered sweep (unregistered, 32^3)

Two debugging runs of `make_peak_ic.py` at n = 32, eps_i = 1, e = 0.2 (output in
`scratch/A-emd-pbh/tmp/smoke_ic*`, not registered, no number from them enters a note):
c = 0.362 at mu = 0.03 and c = 0.363 at mu = 0.003. The solve lowers psi at the peak by a
third of the dictionary perturbation (psi - psi_dict = -3.0e-3 against psi_dict - 1 =
8.4e-3 at mu = 0.03), localised on the peak, not a uniform offset.
**The T1 prediction is refuted by its own criterion**: c does not scale with mu, so the
mismatch is first order, not the second-order dictionary error I predicted.
Hypothesis (H-smooth) [JUDGEMENT]: on the Newtonian-gauge slice the Hamiltonian
constraint at super-horizon scales rests on a cancellation: K^2/12 - 2 pi E =
(3/4)[(1 - 2 psi_N) - (1 + delta_N - 2 psi_N)] = -(3/4) delta_N, where -2 psi_N is
(3/2)(aH/k)^2 times larger than delta_N. K is set on the mesh exactly, E is deposited
from the lattice (cloud, binomial filter, compensation), so E carries -2 psi_N smoothed;
the residual (3/2)(1 - S) psi_N is a first-order error, larger by (aH/k)^2 than the
smoothing error of delta_N itself, and the solve absorbs it into psi.

## 2026-11-15, T1 (revised), registered sweep: written before the run

Cases (all e = 0.2, p = 0, one particle per cell, cloud-in-cell, nfilter = 2 with
compensation as in `problems/cosmo/east_bh.athinput`):
(a) mu = 0.03, 0.5 at eps_i = 0.2, 1, sqrt(6), n = 64;
(b) mu = 0.03, eps_i = 1 at n = 32, 128 (resolution);
(c) mu = 0.03, eps_i = 1, n = 64 without the filter (nfilter = 0).
Predictions of H-smooth: c independent of mu to 1e-2 in (a); c falls with the cell size
as h^2 (factor 3-4 per halving) in (b); c grows roughly as (aH/k)^2 = 1/eps_i^2 at fixed
n in (a) (more than tenfold from eps_i = 1 to 0.2; several times smaller at sqrt(6)),
up to the change of kh with eps_i (the box is 20/k, so kh = 20/n at every eps_i and the
smoothing factor S is the same: then c scales exactly as 1/eps_i^2); (c) smaller c than
with the filter. Refuted if c does not fall with h (then the error is not the smoothing
of the deposit) or does not grow towards small eps_i (then it is not the super-horizon
cancellation).

## 2026-11-15, T2 and T3 (processor tests of the mesh and of the horizon finder): before the runs

Observed in an unregistered smoke run (FLRW, `inputs/peak_smr.athinput`, 8 cycles): the
serial processor executable reaches 7.8e3 zone-cycles per second on 8^3 blocks with four
ghost cells, so processor tests are kept to a few cycles. In the same smoke run the
static mesh (176 blocks, levels 0-2) kept chi_min = chi_max to 13 digits.

**T2a, homogeneous universe on the static mesh** (box [-10, 10]^3, root 32^3, level 1 in
|x| < 5, level 2 in |x| < 2.5, lattice of one particle per root cell, 8 cycles to t = 0.3,
finder on every 4 cycles centred at the origin). Cases: uniform mesh; static mesh with
the adaptive cloud level (deposit_ppc = 2, so every cloud sits on the root level); static
mesh with clouds at the finest local level (deposit_adaptive = false).
Prediction: uniform and adaptive-cloud cases stay homogeneous, H_max = H_mean (no
structure at level boundaries) and chi_max/chi_min - 1 below 1e-12; with clouds at the
finest level the lattice (one particle per 4^3 level-2 cells) deposits a strongly
non-uniform E there: relative Hamiltonian constraint of order 1e-1 to 1 on refined blocks
from the first step. Refuted if the adaptive case shows level-boundary structure above
1e-10 relative (then the prolongation of clouds or of the metric is not exact for a
uniform state) or if the finest-level deposit stays uniform.
**T3d, finder in the homogeneous universe** (same runs): no horizon is reported (outgoing
expansion 2/(aR) + 2H > 0 on every sphere); the run does not stop. Refuted by a reported
horizon or a crash of the finder.

**T2b, the peak data on the static mesh at t = 0** (mu = 0.5 and 0.03, e = 0.2, eps_i = 1,
32^3 root, data built by make_peak_ic.py at 32^3; one cycle). Prediction (from cosmo E1,
`cosmo/TESTLOG.md` 744-752: relative H 4e-5 on refined blocks against 2e-11 uniform, at
amplitude 1e-4): on the uniform mesh the Hamiltonian constraint of the code is the
finite-difference truncation of the spectrally solved data, |H|max well below
16 pi |E - Ebar|max (ratio < 0.1); on the refined blocks, where the root-level data are
interpolated (cubic) and the clouds sit on the root level, the ratio is of order 0.1 to 1
and independent of mu (linear error). Refuted if the refined-block error is below the
uniform-mesh error, or if it does not scale linearly with mu (ratio changing by more
than a factor 2 between mu = 0.03 and 0.5).

**T2c, adaptive refinement (Lohner) at the start** (mu = 0.5, e = 0.2, eps_i = 1, 32^3 root,
`inputs/peak_amr.athinput` with 8^3 blocks, 8 cycles = two refinement checks).
Prediction [JUDGEMENT]: the Lohner indicator of alpha chi^(7/4)... is a ratio of second to
first differences; at the start the peak spans about 5 root cells per Gaussian width, so
the indicator stays near or below the threshold 0.2 and few or no blocks refine in the
first 8 cycles. Refuted (not a failure of the code) if the central blocks refine at the
first check: then the refined blocks start from prolonged evolved data rather than from
the file, which is what the design needs to know.

**T3a-c, finder in a periodic mesh with a known horizon** (vacuum Schwarzschild puncture of
unit mass, `inputs/punc_box16.athinput`: box [-16, 16]^3, root dx = M, dx = M/8 inside
|x| < 1.5, one cycle, finder at cycle 0/1; reference: docs/TESTLOG.md, the corrected
finder on the exact initial slice at dx = M/8 gives 0.991521 on GPU and CPU).
(a) outflow boundaries, finder at the origin; (b) periodic boundaries, finder at the
origin; (c) periodic boundaries, finder centred one period away at (32, 0, 0).
Predictions: (a) 0.9915 to four digits if the finest level covers the finder's stencils
as in the calibration mesh; (b) identical to (a) to all printed digits (the boundary
does not enter at t = 0); (c) unknown: if the finder maps surface points into the box
it equals (b); if it does not, every surface point lies outside the mesh and it reports
no horizon or fails. Outcome (c) decides whether a peak may sit near a box face.

## 2026-11-15, P0 outcome (run A-emd-pbh-20261115-153520-0576e01)

All three checks hold: a_H/a_i = 150.000, t_H/t_i = 1837.117 (750 sqrt 6 = 1837.117);
top-hat amplitude for 250 t_H: mu = 0.0481 (1000 t_H: 0.0191); box 100, 8.165 and 1.296
Hubble radii at the start, at entry and at 250 t_H. Figure `fig_design_numbers.png`
looked at: box and r_m against t/t_H, collapse epochs against mu.

## 2026-11-15, S1 and S2 (first scouting runs on cards): written before submission

Common set-up: `inputs/peak_amr.athinput`; e = 0.2, p = 0, eps_i = k/(a_i H_i) = 1, box
[-10, 10]^3 (20/k, 20 initial Hubble radii), root 64^3 (k dx = 0.3125, r_m = 7.8 cells),
adaptive refinement by the Lohner indicator, up to four levels (k dx = 0.0195); data of
the T1 sweep at n = 64 (make_field.py, one particle per root cell, 262,144 particles,
solve change c = 0.078 at mu = 0.03); conformal-time lapse plus the driver towards
constant mean curvature, zero shift (cosmo E1 gauge); particles removed where alpha <
0.3; finder at the origin, initial radius 2.0, every 32 cycles. Release card executable
`.work/build_gpu_v03/src/athena`. Slurm limit 40 min each (at most 1.33 card-hours).
Epochs (P0 formulas, eps_i = 1: tau = 2 (sqrt(a) - 1), a = 6 (t/t_H)^(2/3)).

**S1, mu = 0.5 ("clearly above")**: above the particle threshold of arXiv:2609.14218 at
e = 0.2 (horizons for mu >= 0.05, MDPBH.tex:1101-1103) by ten and above the
Zel'dovich-hoop line mu > 0.452 (SCOPE.md T1) by a tenth. Zel'dovich axes collapse at
t/t_H = 1.95, 3.95, 15.6 (tau = 4.1, 5.8, 10.3); top-hat collapse of the compaction shell
7.5 t_H (tau = 7.6). tlim = 14 (30 t_H).
Predictions [JUDGEMENT]: (a) the run reaches the first pancake (tau ~ 4) with the
relative Hamiltonian constraint below 1e-2; (b) the Lohner indicator refines the centre
before tau ~ 4; (c) the central lapse falls relative to the largest lapse from tau ~ 5;
(d) either the finder reports a horizon between tau ~ 6 and 10, or the run ends before
it with a non-positive metric determinant at the centre, the failure of cosmo E1
(`cosmo/TESTLOG.md` 744-763). I rate (d, failure first) as the more likely outcome.
Refuted as a usable configuration for the line by a crash before tau = 4, or by a
horizon whose area mass exceeds the mass inside r_m at the start (0.5 r_m^3 = 7.35 in
these units, P0).

**S2, mu = 0.03 ("clearly below")**: below the particle threshold of arXiv:2609.14218
(none for mu <= 0.045) and below the finite-duration cutoff for 250 t_H (0.048, P0);
every criterion predicts no horizon by 250 t_H. First Zel'dovich axis collapses at
133 t_H (tau = 23); top-hat 508 t_H. tlim = 28.9 (250 t_H).
Predictions: no horizon to tau = 28.9; the relative Hamiltonian constraint stays below
1e-2 until the pancake forms (tau ~ 23), then grows in the sheet; the lapse at the
centre stays within ten per cent of the largest lapse until tau ~ 20. Refuted by a
horizon (it would be an artefact) or by a failure before tau = 20 (then the cause is
the gauge, the mesh or the noise, not shell crossing).
Cost prediction: each below 0.3 card-hours (8.1e-8 card-seconds per cell and step,
`tracks/core` run core-20261115-040406-1311b8e, as quoted in SCOPE.md 10.7).

## 2026-11-15, T2/T3 outcome (run A-emd-pbh-20261115-154250-527a6d1) and a driver bug

- **Bug in my driver, found by T2b.** On the uniform mesh at t = 0 the code's Hamiltonian
  constraint was 2.3 to 2.6 times 16 pi max|E - Ebar| (relative H_r max 0.64 at mu = 0.5,
  0.05 at mu = 0.03), where a solved data set should give a small fraction. Cause, read
  in the code: `make_peak_ic.py` wrapped the particle positions into [-L/2, L/2) instead
  of shifting them by -L/2, so the particles' peak sat at the box corner and the metric's
  at the origin. Fixed (x - L/2). The T2b and T2c numbers of this run are therefore void
  and are repeated; the run that was building the S1 data with the bug
  (A-emd-pbh-20261115-154356-527a6d1) was stopped and marked superseded. T1 is not
  affected (its diagnostic is computed before the positions are written).
- T2a confirmed: uniform mesh and static mesh with the adaptive cloud level stay
  homogeneous (chi_max/chi_min - 1 = 2e-15 at t = 0.3; H_max = H_mean, a uniform 4e-6 from
  the time integration, no structure at level boundaries); with clouds on the finest
  level the relative Hamiltonian constraint is 1.02 at t = 0 and the conformal factor
  spreads by 12 per cent by t = 0.3. As predicted.
- T3d confirmed: no horizon reported in the homogeneous universe (three runs), no crash.
- T3a/b confirmed: the finder gives 0.9915211031 on the puncture slice with outflow and with
  periodic boundaries, the calibration value 0.991521 of docs/TESTLOG.md to all its digits.
- T3c: with the finder centred one period away, (32, 0, 0), it reports no horizon: **the
  finder does not map surface points into the periodic box**. A horizon that crosses a
  box face is not found; the peak must sit at the box centre and the finder centre
  inside the box.
- T2c (adaptive mesh): the run died with a segmentation fault (exit -11) after cycle 4,
  the first refinement check, with 64 blocks and no refinement before it. To be repeated
  with the corrected data to see whether the crash belongs to the data or to adaptive
  refinement with periodic particles and the cosmological generator.

## 2026-11-15, T2b/T2c repeated with the corrected data (run A-emd-pbh-20261115-154740-69e8f8b)

- **T2b confirmed.** At t = 0 the code's Hamiltonian constraint over 16 pi max|E - Ebar|
  is 1.8e-4 (mu = 0.5) and 3.5e-5 (mu = 0.03) on the uniform 32^3 mesh: the solved data
  are consistent with the code's deposit and finite differences. On the static mesh
  (levels 1-2 interpolated from the root file, clouds on the root level) it is 0.085 and
  0.077: an eight per cent violation relative to the perturbation, the same at both
  amplitudes (linear, as predicted; the low end of the predicted 0.1-1). Outside the
  refined region it stays at 1.3e-3 to 1.4e-3.
- **T2c: the crash is not the data.** Adaptive refinement (Lohner) dies with a
  segmentation fault after cycle 4, the first refinement check, both for the peak and
  for the homogeneous universe (where no block can be flagged for refinement). Isolation
  run A-emd-pbh-20261115-155737-8422a4a (gdb backtrace; trivial criterion), outcome below.
  Consequence for the scouting runs: the four-level static mesh
  `inputs/peak_smr4.athinput` replaces the adaptive one.

## 2026-11-15, the data of S1: make_field does not solve mu = 0.5

Run A-emd-pbh-20261115-154735-69e8f8b (S1/S2 data, corrected driver): mu = 0.03 as in T1
(c = 0.078, residual 1.6e-12). For mu = 0.5 every inner solve stops at its 60-iteration
limit with max|H| between 0.04 and 0.12 (the residual does not fall), and the outer
iteration ends with a change of psi of 2.3e-4: **the tool's solve stagnates at this
amplitude** (Newtonian-gauge potential psi_N = -0.3 at the peak, lapse 0.64 in the
dictionary). The mu = 0.5 files exist but are not solved data.
S2 (mu = 0.03) was submitted with the static mesh: A-emd-pbh-20261115-155754-8422a4a
(Slurm job 4448), predictions as written above.

### T1b, largest amplitude the tool solves (written right after launching
run T1b and before reading any of its output)

mu = 0.2 and 0.3 at e = 0.2, eps_i = 1, 64^3. Prediction [JUDGEMENT]: the stagnation
sets in where the constant-coefficient Helmholtz preconditioner of `cosmo_id.solve`
(sigma = mean of (5/12) K^2 psi^4 + 2 pi psi^4 E) misrepresents the local coefficient by
order one, i.e. where psi^4 varies by tens of per cent: mu = 0.2 converges (residual
< 1e-10), mu = 0.3 is marginal. If mu = 0.3 converges, S1 runs at mu = 0.3 (above the
particle threshold of arXiv:2609.14218 by six, below the hoop line 0.452); otherwise at
the largest converged amplitude, and the "clearly above both" run waits for core's
generator.

## 2026-11-15, T2c isolation outcome (run A-emd-pbh-20261115-155737-8422a4a)

Cause established. The backtrace (homogeneous universe, Lohner criterion) ends in a call
through a null pointer (rip = 0x0) from `MeshRefinement::CheckForRefinement`,
`athenak/src/mesh/mesh_refinement.cpp:243`, the `RefCritMethod::user` branch, which calls
`pmy_mesh->pgen->user_ref_func(pmbp)`. `nrpic_cf` sets that pointer to a function that
calls the Z4c refinement criteria (`nrpic_cf.cpp:175-177, 392`); `nrpic_cosmo` never sets
it (`pgen.hpp:54` initialises it to nullptr). The trivial criterion crashes the same way
(exit 139), so the crash is independent of the criterion and of the data: adaptive
refinement with `<amr_criterion0> method = user` cannot run with the cosmological
generator today. The fix is one line in `nrpic_cosmo.cpp` (core); until then only static
refinement is available in the periodic box. (Not tried: an AthenaK built-in criterion
other than "user"; they monitor hydro variables, which this run does not have.)

## 2026-11-15, T1b outcome (run A-emd-pbh-20261115-155802-9a6596f) and S1 revised before submission

mu = 0.2: solved (residual 3.7e-12, c = 0.031); mu = 0.3: solved (residual 7.2e-12, 33
inner iterations, c = 0.137, outer change of psi 7.2e-5 at the end). Prediction partly
refuted: mu = 0.3 is not marginal, it converges; the stagnation lies between 0.3 and 0.5.
(c is not monotone in mu: 0.078, 0.031, 0.137, 0.103 for mu = 0.03, 0.2, 0.3, 0.5 at
64^3 and eps_i = 1, so second-order terms enter at these amplitudes; not pursued.)

**S1 revised: mu = 0.3** (solved data of this run, `S_mu0.3`), everything else as written
for S1 above. It is above the particle threshold of arXiv:2609.14218 at e = 0.2 by a
factor of six and below the Zel'dovich-hoop line (0.452): the two references predict
opposite outcomes, so "clearly above" holds only for the particle reference. Epochs (P0):
Zel'dovich axes at 4.2, 8.5, 33.6 t_H (tau = 5.0, 7.3, 13.8); top-hat collapse of the
compaction shell 16.1 t_H (tau = 10.4). tlim = 16 (49.6 t_H); finder from tau = 6, every
64 cycles. Predictions [JUDGEMENT]: (a) the run passes the first pancake (tau ~ 5) with
Hr_max below 1e-1 outside the refined-block boundary error of T2b; (b) the central lapse
falls relative to a(tau) from tau ~ 7; (c) if arXiv:2609.14218 and hypothesis H1 hold,
a horizon near 0.8-1.0 of the top-hat time, 13-16 t_H (tau = 9.4-10.4); if the hoop line
holds, no horizon and a halted pancake; (d) more likely than either, the run ends before
tau ~ 10 with a non-positive metric determinant in the finest cells (the E1 failure).
Outcome (d) or a crash before tau = 5 = UNDECIDED in the sense of SCOPE.md section 3.

Note on T2b: the mu = 0.5 data at 32^3 (run A-emd-pbh-20261115-154740-69e8f8b, `ic_peak0.5`)
were nearly solved (residual 4e-10 at the 60-iteration limit), unlike 64^3 (0.06): the
stagnation of the solve worsens with resolution. T1 sweep: mu = 0.5 at eps_i = sqrt 6
diverges (NaN) like eps_i = 0.2.

## 2026-11-15, T4: feasibility of the constant-mean-curvature route with the existing
solver (written before the run)

Purpose: evidence for request 1 (DESIGN.md 2.2), not production data. Script
`scripts/t4_cmc_route.py`: the gradient-expansion fields of MDPBH.tex:515-543 at
eps_i = 0.2 (the paper's start), e = 0.2, 64^3, box 20/k: psi_GE = Psi (1 - q/(6 (aH)^2)),
Ahat = psi^6 (2/5) p_ij H/(aH)^2, E from the conformally flat Hamiltonian constraint of
psi_GE with K = -3H, momenta u_i = Shat_i/Ehat from the momentum constraint; one
particle per cell at the cell centre (the paper's lattice, one cloud per cell), masses
Ehat h^3/W; then `cosmo_id.solve` (unchanged) with K = -3H, started from psi = 1.
Measure: c_CMC = max|psi - psi_GE| / max|psi_GE - 1|, the residual, the iterations.
Predictions [JUDGEMENT]: the solve converges for mu = 0.03 and 0.5 (the linearized
operator has sigma = (5/12) K^2 + 2 pi E > 0 and nothing large cancels on this slice);
without the filter c_CMC is at the level of the spectral-versus-deposit difference,
below 1e-6, since the cell-centred cloud deposits exactly; with two binomial passes and
compensation c_CMC is of the order (kh)^4 smoothing of delta, 1e-3 to 1e-2. Refuted if
the solve stagnates or diverges at mu = 0.5 (then the tool's iteration, not the slice,
limits the amplitude) or if c_CMC exceeds 0.05 with the filter.

### T4 outcome (run A-emd-pbh-20261115-160718-e04c0cc)

- mu = 0.03, eps_i = 0.2: **confirmed**. The solve converges in 9 (10) iterations to
  residual 6e-12 (3e-12); c_CMC = 7.5e-10 without the filter (the cell-centred cloud
  deposits exactly) and 3.4e-5 with two binomial passes and compensation, against
  c = 0.38 and no convergence for make_field at the same start (T1). The solved Ahat
  differs from the gradient-expansion Ahat by 1.3 per cent of its maximum (the solve's
  Ahat is longitudinal; the transverse-traceless part and the removed mean of S remain).
- mu = 0.5: **refuted** by my own criterion: the solve diverges (NaN) with and without
  the filter, started from psi = 1. Reading [JUDGEMENT]: the iteration of
  `cosmo_id.solve` preconditions with the constant mean of sigma = (5/12) K^2 psi^4 +
  2 pi psi^4 E; at mu = 0.5 psi^4 is 2.7 at the peak (Psi = 1.28), the local sigma
  exceeds the mean by more than the mean itself, and the low-wavenumber error grows. So
  the amplitude limit is the solver's iteration, not the slice.
Written before T4b: started from psi = psi_GE instead of 1, mu = 0.5 converges if the
divergence came from the start, and diverges again if it is the iteration (my reading
predicts divergence); mu = 0.3 from psi = 1: converges (psi^4 = 1.8 at the peak).

### T4b outcome (run A-emd-pbh-20261115-161134-f3949f8)

Both predictions confirmed: mu = 0.5 diverges again when started from psi_GE itself
(NaN after 200 iterations), so the divergence is the iteration, not the start; mu = 0.3
at eps_i = 0.2 converges from psi = 1 in 78 iterations to residual 7e-12 with c_CMC =
2.6e-8. On the constant-mean-curvature slice the existing solve reproduces the
gradient-expansion data at the paper's start for mu <= 0.3; above, a solver with a
variable-coefficient (Newton) step is needed.

## 2026-11-15, T1 outcome (run A-emd-pbh-20261115-153527-0576e01, `figures/fig_t1_solve_change.png` looked at)

c at e = 0.2, one particle per cell (n = 64 unless stated):

| mu | eps_i | n, filter | c | outer change at the end | residual |
|---|---|---|---|---|---|
| 0.03 | 0.2 | 64, 2 + comp | 0.377 | 1.3e-4 (not converged) | 9e-12 |
| 0.03 | 1 | 64, 2 + comp | 0.078 | 1.3e-6 | 1.6e-12 |
| 0.03 | sqrt 6 | 64, 2 + comp | 0.025 | 2.3e-8 | 1.2e-12 |
| 0.03 | 1 | 32, 2 + comp | 0.362 | 4.3e-6 | 3.8e-12 |
| 0.03 | 1 | 128, 2 + comp | 0.0040 | 1.1e-7 | 7.4e-12 |
| 0.03 | 1 | 64, none | 0.074 | 1.3e-6 | 2.4e-12 |
| 0.5 | 0.2 | 64 | NaN | diverged | |
| 0.5 | 1 | 64 | 0.103 | 2.3e-4 | 0.057 (stagnated) |
| 0.5 | sqrt 6 | 64 | NaN | diverged | |

Against the revised predictions (H-smooth):
- resolution: c falls by 4.6 from 32 to 64 and by 19.6 from 64 to 128: faster than the
  predicted h^2 (refuted as to the order, confirmed as to the direction; the deposit of
  the corner lattice by the linear cloud and the h^4 compensated filter mix);
- filter: 0.074 without against 0.078 with: the filter is a small part (confirmed in
  direction, marginal); the cloud of the corner lattice carries most of the smoothing;
- start epoch: c grows towards small eps_i but more slowly than 1/eps_i^2 (0.025, 0.078,
  >= 0.38 unconverged); the exact 1/eps_i^2 law is refuted;
- mu-independence at fixed eps_i could not be tested at mu = 0.5 (not solved).
Gradient-expansion diagnostics (same runs): non-conformally-flat part
max|gamma-tilde - delta| = 1.8e-4, 4.4e-3, 2.7e-2 at eps_i = 0.2, 1, sqrt 6 for
mu = 0.03 (Psi - 1 = 0.0149): the expansion is valid at the paper's start only;
transverse-traceless fraction of p_ij 0.26 per cent (mu = 0.03) and 3.9 per cent
(mu = 0.5).

## 2026-11-15, S0: processor dry run of the scouting configuration (written before the run)

The cards are queued behind about ten jobs. A processor run of the S2 input (four static
levels, mu = 0.03 data) for two cycles checks that the input, the data and the outputs
work before the card run, and gives the t = 0 constraint on the four-level mesh.
Prediction: it runs; 4 x 56 + 64 = 288 blocks of 16^3 (about 1.2e6 cells); at t = 0 the
relative Hamiltonian constraint H_r max is of order 1e-3 to 1e-2 (T2b: 8 per cent of the
perturbation at two levels; delta_N at the peak is 0.011 at mu = 0.03, eps_i = 1), all
on refined blocks; about 170 s per cycle (7.8e3 zone-cycles per second).

### S0 outcome (run A-emd-pbh-20261115-161829-dba94f6)

Confirmed: 288 blocks (56 per level 0-3, 64 on level 4), two cycles in 7.6e3 zone-cycles
per second, k dt = 0.0049. At t = 0: H_r max = 5.0e-3, H_r mean 6.4e-4, H max = 0.044
(about 0.18 of 16 pi max|E - Ebar|, against 0.077 with two levels in T2b: the deeper
levels add interpolation error). The finder ran (no horizon) but wrote its summary file
into the working directory, here the worktree root: the finder's output paths are not
taken relative to `-d` (moved by hand into the run directory; card runs run in their
run directory, so they are not affected). Recorded for core as a minor defect.
The dry run also showed two defects of my inputs, fixed before the queued card runs
started (inputs edited in place; manifests of S1 and S2 note it): the y and z lines of
E were written to the same file name as the x line (AthenaK names tab files by variable
unless `id` is set), and `adm_alpha` is not output when Z4c evolves the lapse (the
lapse is `z4c_alpha`). A smoke run of the corrected outputs (unregistered,
`scratch/A-emd-pbh/tmp/smoke_out`) produced all nine files and the analysis figures.
The T2 runs used the earlier version of `inputs/peak_smr.athinput` (outputs only differ).

Correction to the H-smooth entry above: for one Fourier mode lap psi_N = (3/2)(aH)^2
delta_N gives -2 psi_N / delta_N = 3 (aH/k)^2, not (3/2)(aH/k)^2 as written there (the
reading is unchanged; DESIGN.md uses the corrected factor).

## 2026-11-15, S2 outcome (run A-emd-pbh-20261115-155754-8422a4a; analysis A-emd-pbh-20261115-170751-a2287be; figures looked at)

Ran to tau = 28.9 (250.9 t_H), 5,919 steps, Slurm COMPLETED, 1,023 s = 0.284 card-hours
(prediction: below 0.3, confirmed; 0.17 s per step against the 0.13 of the unit-cost
model, a factor 1.3). All 262,144 particles kept (none excised, none escaped, rest mass
unchanged to 1e-16), no unconverged push.
- **No horizon** in 45 finder calls from tau = 15 (confirmed, as every criterion
  predicts).
- **Constraints: refuted.** I predicted H_r max below 1e-2 until the pancake (tau ~ 23).
  It passed 1e-2 at tau = 3.2 (t ~ 1.5 t_H) and 0.1 at tau = 14.1, and rose to 0.40, 0.84,
  1.66 at 130, 160, 200 t_H (maximum 1.73); the mean stayed at 5e-3 to 130 t_H and rose to
  0.07-0.22 after 160 t_H. M_r max 0.79 at 130 t_H, 1.6 at the end. Theta max 1e-5 to
  3e-4. By the bound of SCOPE.md section 3 (L2 of H outside any horizon below 0.1 of L2
  of 16 pi E), which the run cannot evaluate on its refined mesh (request 5), the late
  part is suspect; the maxima say the run is not converged in the sense of the threshold
  definition after ~100 t_H.
- Central density E_max/Ebar: 13 at 130 t_H (first Zel'dovich axis: 133 t_H), 26 at 160,
  106 at 200, 744 at 250 t_H. The profiles (`figures/fig_scouting_profiles_S2.png`) show
  the sheet normal to z (narrow in z, wide in x and y, as the eigenvalues say), density
  spikes at y = +-0.4/k with a dip at the centre by 207-251 t_H (caustics of the
  multi-stream sheet [JUDGEMENT]), and staircases on the refined levels from about
  30 t_H: the adaptive cloud level keeps the clouds on the root level (one particle per
  root cell, deposit_ppc = 2) and spreads them as constants over the fine cells, while
  the metric is smooth. Jumps of E_max at ~160 and ~220 t_H are the cloud level moving
  one level finer as the particles concentrate. Reading [JUDGEMENT]: the staircase of
  E against the smooth metric on refined levels, already 8-18 per cent of the
  perturbation at t = 0 (T2b, S0), drives most of the growth of H_r; the cure is more
  particles in the refined region (nested lattice, request 2), not the gauge.
- Lapse: alpha/a at least 0.94 everywhere to the end; at |x| = 4/k it stays within 3e-3
  of a(tau) (tab lines), so the far field follows the homogeneous solution and the
  background time of the collapse definition is usable (prediction "within ten per cent
  to tau ~ 20": confirmed, by a wide margin).
- Nothing broke: no crash, no non-positive metric determinant, no lapse collapse.

## 2026-11-15, S1 outcome (run A-emd-pbh-20261115-160349-9d232d2; analysis of both A-emd-pbh-20261115-171930-878a114; figures looked at)

Slurm COMPLETED, 653 s = 0.181 card-hours, 4,078 steps; but **the fields became
non-finite at tau = 11.70 (t = 21.9 t_H)** and the run carried them to tlim:
- before: central lapse alpha/a 0.81 (tau = 5, 2.9 t_H), 0.75 (6.2 t_H), 0.57 (11.3 t_H),
  0.43 (16.2 t_H), 0.14 at tau = 11.70 (21.9 t_H); smallest lapse alpha_min/a 0.032 there,
  off centre (the y line shows minima at y = +-0.5/k by 14.7 t_H); E_max/Ebar 4.8, 19,
  403, 6,500, 36,000 at tau = 5, 7, 9, 11, 11.6 (with jumps where the cloud level moves);
  Theta max 1e-3 to 0.27; H_r max 0.047 at t = 0 (ten times S0 at mu = 0.03: linear, as
  T2b), 0.16 at tau = 5, 1.4 from tau = 9; M_r max about 1.6;
- at tau = 11.70, in one record: chi_min -> -inf, K_max = 1e47, Theta = 7e46, every
  particle flagged as excised (np = 0), the step fell to 1e-244 and grew back by a factor
  of about two per cycle until it reached the Courant step again at tau = 11.71; the run
  then integrated non-finite fields to tau = 16 without stopping;
- no apparent horizon in 44 finder calls from tau = 6 to the end (every call before the
  blow-up returned NaN, i.e. not found).
Against the predictions: (a) refuted (H_r max 0.16 at the first pancake, above 0.1; it
was 0.047 at t = 0); (b) confirmed (the central lapse falls relative to a from tau ~ 7);
(c) undecided: no horizon by 21.9 t_H, where H1 and the particle runs of
arXiv:2609.14218 expect one near 13-16 t_H, and no halt either (the lapse kept falling,
the density kept rising); (d) confirmed in kind, not in time: the run ends with a
non-positive conformal factor (chi -> -inf; the cosmo E1 failure) at tau = 11.7, later
than the predicted "before tau ~ 10". Outcome class of SCOPE.md section 3: UNDECIDED.
Card-hours of both scouting runs: 0.465 of the 1.5 allowed.

## 2026-11-15, lead's review note (appended by the lead of A-emd-pbh; `stage/REVIEW-wave2.md`)

Reproduced: `analyse_scouting.py` rerun from the registered outputs (run A-20261115-182347-8ee3fcc)
gives the summary and the figures of A-emd-pbh-20261115-171930-878a114 byte for byte. The lead's
own reader (run A-20261115-182314-bebd0cf) confirms S1 non-finite at tau = 11.709 (21.9 t_H), H_r
max 0.047 at t = 0, alpha/a 0.136 at the last finite record, and S2 alpha_min/a >= 0.943. Two
conversions in the S2 outcome above are wrong: with t/t_H = ((1 + tau/2)^2/6)^(3/2) (P0),
tau = 3.24 is 1.2 t_H (not 1.5) and tau = 14.14 is 35.8 t_H (DESIGN.md said 45); DESIGN.md
corrected, the entry above is left as written.


---

# Wave 3, round 1 (2026-11-20): the relaxed 1+log lapse in the box

Package brief: `tracks/A-emd-pbh/PLAN-wave3.md` row 6. Executable of the card runs:
`/data/haiyangw/nrpic/scratch/core/exe/core_gauge/athena_gpu` (source b4430da, READY of
that directory: option `<z4c> lapse_leak`, tested on cards; no guard, no periodic finder,
no `dt_lightspeed`). Runs are registered with `harness/bin/nrpic-run` (`--package
tracks/A-emd-pbh/periodic_threshold`); run ids `A-<UTC>-<commit7>`.

## 2026-11-20 22:30Z, D3: data of P0L (written before the run)

`scripts/build_p0l.sh`: `make_peak_ic.py --mu 0.3 --e 0 --p 0 --eps-i 1 --n 64 --nfilter 2
--compensate` (the S1 settings with e = 0), then `track_select.py`, which reorders the
particle file so that 317 particles on the six half axes and the eight half diagonals
through the peak come first (tags 0..316, tracked by `traj_ntrack`). Checked before on
the S1 data (unregistered, scratch/A-emd-pbh/tmp/periodic_threshold/tsel_test): the
lattice of make_field sits on cell corners, (i + 1) h - L/2, so one particle sits on the
peak; largest displacement 0.18 spacings.
Prediction [JUDGEMENT]: the solve converges as at e = 0.2 (T1b: residual 7e-12, 33 inner
iterations per outer step, c = 0.137), because the spherical peak has the same central
amplitude and a profile no steeper than the elliptical one along its short axis: residual
below 1e-10, c between 0.05 and 0.2, delta_N max 0.12 (the Laplacian of the same Gaussian
at the centre does not depend on e), alpha_min about 0.80. Refuted if the inner solves
stagnate at the 60-iteration limit (then P0L moves to mu = 0.2).

### D3 outcome (run A-20261120-223123-f436c39; closed by the lead in batch 2b; recorded 2026-11-21 12:58Z by the helper of batch 3)

From `P0_mu0.3.log` and `P0_mu0.3/id.json` of the run: 17 outer steps, 29 to 33 inner
iterations each (no stagnation at the 60-iteration limit), Hamiltonian residual 6.0e-12,
momentum residual 1.0e-11 (prediction below 1e-10: holds), c = 0.088 (between 0.05 and
0.2: holds), delta_N max 0.118 (prediction 0.12: holds), alpha_min 0.805 (about 0.80:
holds). zeta_max 0.296, largest displacement 0.134 spacings, 317 tracked particles with
r0 from 0 to 9.375 (`track.json`). P0L stays at mu = 0.3.

The session of 2026-11-20 was cut after writing `scripts/ltbref.py`, `scripts/ltb_reference.py`
and `inputs/peak_leak.athinput` (uncommitted, never run). This session commits them,
runs the reference (R1 below) and finishes the decks.

## 2026-11-21 13:00Z, R1: exact reference of the spherical peak (written before the run)

`scripts/ltb_reference.py --data <P0 data> --mu 0.3 --rate 20` (processor, registered).
Two references: A, the paper's profile with simultaneous bang (ltb2609.Profile2609,
MDPBH.tex:573-743); B, the code's own initial slice (M, E and age of the shell of each
tracked particle, from fields.bin by Fourier interpolation; ltbref.reference_B).
Code units G = c = 1, H_i = 1 at a_i = 1, t_i = 2/3, k = eps_i = 1, t_H = t_i 6^(3/2) =
9.80; tau is the proper time from the initial slice.

Predictions, by hand from the closed forms (MDPBH.tex:680, 695, 743) [JUDGEMENT]:
- A1 every shell bound (ktilde = (2 mu/3) e^(-u) (1 - mu u e^(-u)) > 0, u = r^2/6), the
  crunch time t_s(r) increasing with r, and no shell crossing before the crunch of either
  shell (simultaneous bang with t_s' > 0 [BACKGROUND: Hellaby-Lake conditions]).
- A2 central crunch t_s(0) = (pi/3) m(0) ktilde(0)^(-3/2) with m(0) = 4 e^(3 mu)/(3 t_i^2) =
  7.38, ktilde(0) = 0.2: t_s(0) = 86.4, tau = 85.7, 8.82 t_H.
- A3 the first marginally trapped sphere (minimum over shells of the time of R = 2M) is
  the centre at the central crunch: near r = 0, t_ah = t_s(r) - 4M/3 with
  t_s(r) - t_s(0) = 15 r^2 and 4M/3 = 1.6 r^3, so t_ah grows outward. So the exact
  solution HAS trapped spheres at mu = 0.3 before any shell crossing, but they appear
  only with the central singularity and the apparent horizon grows outward from zero
  mass (consistent with "globally naked" at mu = 0.32, MDPBH.tex:766-768). Refuted if the
  minimum of t_ah sits at r > 0.1 r_m and earlier than t_s(0) by more than 1 per cent.
- B1 the ages of the code's shells equal t_i = 2/3 within 3 per cent for r0 < 5 (the
  data carry the growing mode only; nonlinear corrections ~ delta^2 ~ 1e-2), all shells
  of r0 < 5 bound; B shows a shell crossing only if its ages spread (decaying mode).
- B2 at equal Misner-Sharp mass the code's turnaround, R = 2M and crunch times differ from
  A by less than 20 per cent for 0.8 < r0 < 3 (the code's slice at eps_i = 1 is not the
  gradient-expansion slice of the paper: solve change c = 0.088, D3); sign not predicted.
- B3 axes and diagonals give the same M at equal r0 within 1e-3 for 0.5 < r0 < 5
  (64^3 lattice, spectral data, profile width 2.45 = 7.8 spacings).
- P periodic images: zeta at the face (r = 10) 5.8e-8 of mu, at the nearest image
  exp(-L^2/6) ~ 1e-29; the box mean of zeta removed by the periodic solve
  mu (6 pi)^(3/2)/L^3 = 3.1e-3, a shift of the background that B contains and A not.
- L background of the relaxed lapse with T = 0.05: alpha = exp(6 T H) within 1e-3 after
  t = 0.5; the coordinate time of 8.8 t_H (t = 86.4 - t_i) within 0.5 of the proper time.
Refuted as stated per item; a crash of the script is recorded and fixed, not hidden.

### R1 outcome (runs A-20261121-125808-7366ccd and, with the anisotropy measure corrected, A-20261121-130103-e007f42; `figures/fig_ltb_reference.png` looked at)

Numbers from `ltb_reference.json` of A-20261121-130103-e007f42 (every other number identical
to the first run):
- A1 holds: every shell bound, crunch time increasing with r, no shell crossing to tau = 3000.
- A2 holds: central crunch tau = 85.72 (t = 86.39, 8.817 t_H).
- A3 holds: the earliest R = 2M is at the innermost sampled shell (r = 0.005) at
  tau = 85.725, 3.8e-4 after the central crunch. The exact solution of the paper's profile
  at mu = 0.3 therefore HAS trapped spheres before any shell crossing, but its apparent
  horizon is born at the centre with the central singularity and grows outward from zero
  mass. P0L keeps mu = 0.3 and is compared shell by shell, with the horizon mass against
  time as the second test.
- B1 REFUTED: the code's own slice has shell ages from 0.577 (r0 = 0.30) to 0.670 (far
  field 0.668-0.670, t_i = 0.667): the centre is 13 per cent "young", a bang-time (decaying)
  perturbation in the make_field data at eps_i = 1. No shell crossing in any of the 14
  directions to tau = 600 all the same. All shells bound (the far shells weakly: the box
  mean of zeta, 3.07e-3, sits in the background of B).
- B2 REFUTED in its bound: at equal Misner-Sharp mass the code's slice turns around,
  traps and crunches 16-17 per cent EARLIER than A (median for 0.8 < r0 < 3; at most 30
  per cent there; 35 per cent at r0 = 0.3; agreement only near r0 = 3.5; beyond r0 = 5
  the comparison loses meaning, A's far shells crunching at tau ~ 1e4). Central crunch of
  the code's data: tau = 56.83 (5.87 t_H) against 85.72 (8.82 t_H) for the paper's profile.
  [VERIFIED for the spherical evolution of the code's t = 0 data] The data that make_field
  builds at mu = 0.3, eps_i = 1 are NOT the paper's mu = 0.3 spacetime: they collapse 1.5
  times earlier in proper time. Any comparison of the code's mu with the paper's threshold
  (0.32 < mu_c <= 0.33) has to go through reference B (or a generator that builds the
  paper's slice: request 1 of DESIGN section 8).
- B3 REFUTED at its stated bound, as a measurement: M of the diagonal shells against the
  axis shells interpolated in ln M against ln r0 differ by 4.7e-3 at most for 0.5 < r0 < 5
  (the first run's 0.14 was an artefact of interpolating M linearly in r0, M ~ r0^3);
  panel (a) shows axes and diagonals on one curve; +x, -x, +y, -z identical to the digits
  printed. Interpolation between axis shells 0.3 apart remains a candidate for the rest
  [JUDGEMENT].
- P as computed: zeta at the face 5.8e-8 of mu, at the nearest image 1e-29, box mean of
  zeta 3.07e-3. The images are negligible for the comparison; the zero mode is in B.
- L partly refuted: alpha = exp(6TH) holds after t ~ 0.3 (panel d; 1.052 at t = 3, 1.002 at
  t = 100), but the proper time of the background runs 0.54 (t = 10), 0.95 (t = 86) and 1.12
  (t = 200) ahead of the coordinate time (I said within 0.5); 8.8 t_H is coordinate time
  84.6, 21.9 t_H is 212.8.

Reference B for P0L, axis shells (r0, M; tau of turnaround, R = 2M, crunch):
0.30, 0.032; 28.1, 56.8, 56.8 | 0.60, 0.247; 30.4, 61.1, 61.5 | 0.91, 0.789; 34.6, 68.6,
69.7 | 1.21, 1.745; 41.0, 80.0, 82.6 | 1.52, 3.145; 50.5, 96.9, 101.7 | 1.83, 4.993; 64.6,
122.2, 129.8 | 2.15, 7.298; 85.7, 160.8, 172.1 (all shells: `ltb_reference.json`, key B.shells).

## 2026-11-21 13:10Z, K: processor smoke test of the relaxed-lapse deck (written before the run)

`inputs/peak_leak.athinput` (finished this session: release core-v0.5, cfl 1.0 with
dt_lightspeed 0.25, guard, hmean_tol_0 = 1e30, finder diagnostics, region norms, output
cadences for a run of ~140 time units) through `scripts/smoke_leak.sh`: P0L (data of
A-20261120-223123-f436c39, particles_track.nrp, traj_ntrack 317) and S1L (data of
A-emd-pbh-20261115-155802-9a6596f), 4 cycles each on the processor build of core-v0.5, the
finder from t = 0 every 2 cycles.
Prediction: both exit 0 after 4 cycles; the first step is 0.25 dx/c_max with c_max = the
largest lapse of the data (about 1.0) times sqrt(chi) (about 1): dt about 0.0049, falling
as the background lapse rises towards 1.27 (dt about 0.0039 by cycle 4, T = 0.05 being
~10 steps); no guard stop; the finder searches and finds nothing (status file written,
reason other than an immediate stop by hmean_tol); region.hst written; for S1L the t = 0
constraint statistics of S1 (H_r max 0.047, A-emd-pbh-20261115-160349-9d232d2) repeat
(same data, same mesh). Refuted by a non-zero exit, a guard stop, or a first step that is
not 0.25 dx/c_max.

### K outcome (run A-20261121-130655-0e84f0d)

Both runs exit 0 after 4 cycles (40 s set-up each on one core); no guard stop; the finder
searched at cycles 0 and 2 and stopped after 2 flow iterations with "mean radius
negative" (reason 4: not found, and not the immediate hmean_tol stop of the old decks);
`peak.region.hst` written (P0L at t = 0: inside r_m, H2 = 0.107 against 16 pi E2 = 7.51);
317 tracked particles in `peak.traj.bin`/`trajmet.bin` (5 records). S1L at t = 0 repeats
S1's constraint statistics (Hr_max 0.0471379 in both; S1 on the card,
A-emd-pbh-20261115-160349-9d232d2). One part refuted: the first step is 6.68e-3, not
0.0049: 0.25 dx/c with c = 0.73 on the finest level (central lapse 0.8 and chi there), so
the light-speed limit acts (dt < cfl dx = 0.0195) but my c_max = 1 was wrong; the mean step
of the first four cycles is 6.3e-3 (time 0.0253 at cycle 4) as the lapse rises. Warning:
`max_nmb_per_rank` is not used by a static mesh (harmless). No figure for four cycles; the
t = 0 lines of both runs enter the figures of the analysis (compare_ltb.py is first run on
this smoke output).

## 2026-11-21 13:20Z, P and S: card job 1, P0L and S1L (written before submission)

List `lists/job1.list`, release core-v0.5 card executable, wall 00:58:00; P0L to t = 140
(athena -t 00:25:00), then S1L to t = 220 (-t 00:30:00). Steps: dt rises from 6.7e-3 to
dx = 0.0195 once c_max < 0.25 (a > ~4, t > ~5): about 7,400 steps for P0L, 11,500 for S1L;
at S1's 0.16 s per step (A-emd-pbh-20261115-160349-9d232d2) 20 and 31 minutes, so either
may end on its wall limit with a restart file (then a second job continues it).

P0L, against reference B (R1, A-20261121-130103-e007f42) [JUDGEMENT throughout]:
- P1 background: alpha at |y| = 8 (alpha_y line) within 1e-2 of exp(6TH) of the R1
  background for t > 1, 1.02 +- 0.01 at t = 10.
- P2 shells: areal radius of the tracked shells (R = r sqrt(g_T) from trajmet) against
  their own proper time: within 3 per cent of B up to turnaround for r0 >= 1.2 (resolved
  by >= 4 root cells and the two binomial passes of the deposit); inner shells r0 <= 0.6
  turn around and crunch LATER than B (the deposit smooths the central density over ~2
  root cells). Turnaround (tau, B): 41.0 (r0 1.21), 50.5 (1.52), 64.6 (1.83), 85.7 (2.15)
  within 3 per cent for r0 >= 1.2. No particle reaches R = 0 in the code (the lapse
  collapses and the centre freezes); the 1+log lapse at the centre falls below 0.3 before
  coordinate time 70.
- P3 horizon: the finder finds an apparent horizon before t = 140 (coordinate), first at
  a coordinate time between 80 and 130 with mass between 1 and 5; at first detection the
  tracked shell whose B mass equals the horizon mass has proper time within 10 per cent of
  its B trapping time (B: R = 2M at tau = 80.0 for M = 1.75, 96.9 for 3.15, 122.2 for
  4.99), and the horizon mass at later searches follows M_B of the outermost shell whose
  proper time has passed its trapping time, within 10 per cent.
- P4 health: no guard stop before t = 140; region norm H2/E2 inside r_m below 0.05 to
  t = 50.
Refuted item by item; a guard stop or no horizon with a healthy run are the two outcomes
that would most change the plan (the first points at the gauge or the step, the second at
the finder or the central resolution).

S1L (mu = 0.3, e = 0.2, the S1 data; S1 in the E1 gauge went non-finite at tau = 11.70,
21.9 t_H = coordinate 212.8 here, and its finder never searched: hmean_tol 100):
- S1 the relaxed lapse carries the run past 21.9 t_H (coordinate 212.8) without a guard
  stop, or, if a horizon forms, to it and beyond for at least 10 time units;
- S2 an apparent horizon is found between 10 and 22 t_H (coordinate 97 to 213); the
  spherical peak of the same mu in the code traps from about 8 t_H (B), the elliptical one
  later [JUDGEMENT]; the paper's particle runs expect 13-16 t_H for their data (DESIGN
  section 7), which differ from ours (R1: the code's spherical data collapse 1.5 times
  earlier than the paper's profile).
- S3 central alpha falls below 0.3 before the horizon is found; E_max grows past 1e3 Ebar.
Refuted by a guard stop before 212.8 without a horizon, or by no horizon to t = 220 in a
healthy run (then S1 data are below the code's threshold in this gauge, or the finder
fails: the status file says which).

### Reader check of compare_ltb.py on the smoke run (A-20261121-131819-ed01cef; figure looked at)

No prediction was written for this check of the script (stated here so that it is not
mistaken for a test). Areal radius R = r sqrt(g_T) of the 316 tracked shells from the
code's metric at the particles against reference B: 2.4e-5 at most over the 5 records
(t <= 0.025), i.e. the code's t = 0 slice and the Fourier evaluation of R1 agree; the far
lapse (|y| > 7) at cycle 4 is 1.12462 against 1.12483 of the homogeneous solution of the
relaxed lapse; the central lapse rose from 0.81 to 0.96 in those four cycles. Panels of
turnaround, horizon and constraint history are empty for four cycles, as they must be.

## 2026-11-21 13:25Z, state at the end of the batch-3 session (card job pending)

Card job 1, run A-20261121-131600-02b5d41, Slurm 4799: PENDING behind six jobs of other
owners; Slurm's estimated start 2026-11-21 10:57 PST, after this session's window. Nothing
of it is judged. To close it (next session or the lead):
1. `harness/bin/nrpic-run finish A-20261121-131600-02b5d41` once `squeue -j 4799` is empty;
   look at `scratch/A-emd-pbh/A-20261121-131600-02b5d41/batch.list.status` (exit 3 of a
   member is the guard's designed stop) and the `Terminating` line of each `athena.log`
   (wall limit -t 25 / 30 min: then a restart file in `rst/` continues it in a job of its own).
2. `compare_ltb.py --run .../P0L --ref scratch/A-emd-pbh/A-20261121-130103-e007f42` and
   `analyse_scouting.py --gauge leak --run S1L=.../S1L --run S1=scratch/A-emd-pbh/A-emd-pbh-20261115-160349-9d232d2/run`
   (the S1 line in the E1 gauge needs a separate call without --gauge leak), both
   registered (README "How to rerun"); read every figure.
3. Judge P1-P4 and S1-S3 (entry 13:20Z) here, extend DESIGN 7.1 and the README table.
Not done in this package: the S1-8ppc run (optional; does not fit beside job 1 in the cap
of the session's queue position) and the adaptive-refinement job of step 6 (release
core-v0.5 has adaptive refinement in nrpic_cosmo and its card build passed core's short
card check, which includes the 32^3 ladder deck of peak_amr; the package keeps one job in
the queue, so it waits for job 1). Card-hours used by this package in wave 3: 0 (job 1
asks for 0.97).

## 2026-11-21 20:44Z, outcome of card job 1 (run A-20261121-131600-02b5d41, Slurm 4799), by the lead of batch 5

Closed with nrpic-run finish: failed (exit 3). Both members stopped on the core-v0.5 guard (chi
not positive): P0L at t = 4.815 (cycle 464; chi = -0.45, Khat = 1.0e7 at (0.459, 0.459, -0.518),
level 4), S1L at t = 15.076 (cycle 1398; chi = -2e6). The lead's reading (run
A-20261121-203120-eaba95f, `analysis/periodic_job4799.py`, figure fig_periodic_job4799.png looked
at): in BOTH members the L2 norm of H jumps by about four orders of magnitude at t = 2.506
(P0L 1.2 -> ~1e5; S1L 1.5 -> ~1e5), and |K|_max of P0L oscillates at 1-10 from then until the
blow-up at 4.8. A jump at the same time in two data sets points at the deck or the step (cfl 1.0
with dt_lightspeed 0.25), not at the matter [JUDGEMENT; no run has yet tested either].

Predictions: P1 and P2 not judgeable beyond t = 4.8 (no line output was compared; the run ends
long before turnaround); P3 REFUTED (no horizon: the run stops at 4.8, not 140); P4 REFUTED (guard
stop at 4.8). S1 REFUTED (stops at coordinate 15.1, not past 212.8); S2 REFUTED (no horizon); S3
not judged. Request to core: outbox periodic-relaxed-lapse-blowup. No periodic card job of this
owner until core answers; the long runs of batch 5 go to the expanding ball (threshold_ball).

## 2026-11-21 23:15Z, Q: card job 2, P0L and S1L at cfl_number 0.5 (written before queueing; lead of batch 7)

What changed against job 1 (run A-20261121-131600-02b5d41, Slurm 4799): `cfl_number` 1.0 -> 0.5 in
`inputs/peak_leak.athinput` (header CORRECTION; cause of job 1's failure: package periodic_diag,
decision 0027 item 2), executable release core-v0.6 (`.work/build_gpu_v06/src/athena`) instead of
v0.5, and each member a chain of its own (`scripts/submit_chain.sh`, restarts exact for periodic
set-ups, decision 0027 item 3) instead of one batch job. Data, particles, mesh (root 64^3, four
static levels, finest dx = 0.0195), gauge (relaxed 1+log, lapse_leak 20, Gamma-driver 0.75,
eta 2), deposit, finder and tlim (P0L 140, S1L 220) as job 1. Queued as lines 14 (P0L) and 15
(S1L) of `threshold_ball/queue.txt`, behind the threshold scan; the sequencer registers each with
nrpic-run when a slot frees. The remedy is tested on the uniform 64^3 mesh only (periodic_diag
G1 at cfl 0.5, G6 at 0.6, lapse frozen); this job is its first test on the refined mesh with the
relaxed lapse evolving [JUDGEMENT throughout].

Q1 remedy (the test this job exists for): in neither member does the L2 norm of H jump by more
than a factor 10 between consecutive history records anywhere in t in [1.5, 6] (job 1: four
orders at t = 2.506 in both); H_max stays below 0.1 to t = 5 (R2, the card deck with zero shift
on processors: 1.45e-2 at t = 2.37, 7.6e-3 at 3.0; job 1's P0L 0.84 at 2.40, 179 at 2.51); the
level-4 step never exceeds 0.5 dx (read from the history's dt column); no grid-scale
(odd-even) pattern in the beta^x or alpha line outputs at t = 2, 4, 6, 8, 10.
Q2 health: no guard stop before t = 20 in either member (job 1: P0L 4.8, S1L 15.1).
Q3 cost: about 0.17 s per step as job 1 (0.173); P0L about 14,300 steps (41 min), S1L about
22,000 (65 min); within a factor 2, so P0L ends inside its 2 segments and S1L inside its 3.
Then predictions P1-P4 (P0L against the exact reference B of run A-20261121-130103-e007f42) and
S1-S3 (S1L) of entry 13:20Z apply unchanged; they are judged from this job, not rewritten.

Refuted by: a jump or a guard stop of the kind of job 1 at a later time (for example t ~ 5, the
same accumulated amplification reached at half the rate: then 0.5 is not below the refined
mesh's threshold, and the gauge-speed limit core is asked for is needed before any periodic run);
grid-scale growth in beta^x on level 4 or at a level boundary (a threshold lower than Test B's
0.685 at the coarse-fine interface, which Test B does not model). A late failure (t > 20) with
grid-scale growth at the collapsing centre where gt^xx > 1.9 would refute the margin of the
periodic_diag README (shift speed above 1 where the conformal metric stretches), not the remedy
for the expansion phase; the line outputs of gt (z4c tab) say which. A cost above a factor 2 is
not a refutation of the physics: the chain then stops before tlim and is resumed
(`scripts/submit_chain.sh <rundir> <deck> <same args>`).

## 2026-11-24 13:00Z, state of card job 2 and continuation of S1L (lead of batch 11)

P0L = A-20261122-235305-4ea0aa5 (Slurm 4916) ended at tlim 140 in its first segment (14596
cycles, 46 min: chain status DONE). S1L = A-20261123-025907-97bab8d was cut, not failed: its
three segments went to preemptions of 2026-11-23 (segment 1 reached t = 10.1 and was killed
before its first restart after t = 0; segment 2 made no step; segment 3 restarted from t = 0 and
reached t = 66.25, cycle 7050, before SIGTERM; restart dt 50, so the newest restart is
`rst/peak.00001.rst` at t = 50), and the chain closed as FAILED (MAX_SEGMENTS = 3 reached). No
guard stop and no non-finite field in any segment log. Continued in place, not repeated: same run
directory, same executable (cmp-identical to the release v0.6 card build), same deck and
arguments, MAX_SEGMENTS raised to 9, restart cadence lowered to dt = 10 by `output7/dt=10.0` on
the command line (output cadence only; the physics and the step are unchanged). The predictions
Q1-Q3 (entry 23:15Z) and S1-S3 (entry 13:20Z) stand unchanged; Q1 and Q2 are judged now from the
history to t = 66 (later records of repeated times win), S1-S3 when the chain reaches 220.

## 2026-11-24 13:25Z, F: why P0L's finder found nothing (written before the runs; lead of batch 11)

Facts from job 2 (compare_ltb A-20261124-130142-9a2d6a2, job2_q A-20261124-130507-10510ac): P0L ran
to t = 140 without a guard stop; 160 searches, none found (60 "mean radius negative" for t <
78, then 100 "iteration limit reached without convergence of the mass", every one stuck at a
round sphere of coordinate radius 0.45 with area mass about 13 and mean expansion +350). Yet the
code's own shells fall through R = 2 M_B: r0 = 1.21 (M_B 1.74) at code proper time 84.8, r0 =
1.52 (M_B 3.14) at 99.6, from coordinate time ~87 and ~119 on. If the Misner-Sharp mass of a
shell equals M_B (no shell crossing), the slice holds trapped spheres from t ~ 87.

F1 (slice side, analysis only): the Misner-Sharp compactness 2m/R along the x line, from the
z4c line outputs (physical g = gt/chi, K_ij = (At_ij + gt_ij K/3)/chi, K = Khat + 2 Theta)
with conv_ball's misner_sharp_line, shows trapped points (2m/R > 1) on every line output after
coordinate time 90, and the outermost marginally trapped sphere's m is within 10 per cent of
M_B of the outermost shell past R = 2 M_B (1.74 at t ~ 100, 3.14 at t ~ 120-140). Refuted by
no trapped point on the line to t = 140 (then the slice avoids the trapped region and P3's
failure is the slicing, not the finder).
F2 (finder side, processors): the release finder restarted from P0L's restart files (t = 100,
peak.00002.rst; t = 140, peak.00003.rst) on the v0.6 threaded processor build, two cycles with a
search every cycle and initial radius 0.15, 0.3, 1.0 or 2.0 (deck value 0.6), converges to a
surface with irreducible mass within 10 per cent of the F1 line mass from at least one start
radius at t = 140. Refuted if no start radius converges while F1 shows a trapped sphere: then
the finder fails on this slice (strongly stretched centre, chi ~ 1e-5) and core is asked. A
restart of a card file that the processor build cannot read is recorded as such (no
judgement of F2).

## 2026-11-24 13:30Z, outcome of card job 2: Q1-Q3, P1-P4, F1 (lead of batch 11)

Runs: P0L = A-20261122-235305-4ea0aa5 (closed: completed, tlim 140, one segment, 14596
cycles); S1L = A-20261123-025907-97bab8d (to t = 66.33 so far, continued, see entry 13:00Z).
Analyses: job2_q A-20261124-130507-10510ac (fig_job2_q.png), compare_ltb
A-20261124-130142-9a2d6a2 (fig_compare_ltb_P0L.png), line_trapped A-20261124-131430-d1a2ee6
(fig_line_trapped.png); every figure looked at.

Q1 (the remedy on the refined mesh):
- (a) HOLDS: L2 norm of H changes by at most a factor 1.24 (P0L) and 1.29 (S1L) between
  consecutive records in t in [1.5, 6] (job 1: four orders at t = 2.506); cstat H_max by 1.30
  and 1.13.
- (b) REFUTED as worded, holds where it was aimed: H_max is above 0.1 only in the first
  ~0.3 time units (the data's own H_max is 0.487 at t = 0 for P0L, 0.496 for S1L, relaxing); in
  the window of job 1's jump it is 0.018 at t = 2, 0.016 at 2.4 (the zero-shift processor run R2
  had 0.0145 at 2.37), 0.011 at 3, 0.0078 at 5. My bound did not account for the t = 0 value of
  the refined-mesh data.
- (c) HOLDS: largest level-4 step 0.5000 dx (cfl_number 0.5 caps it from t ~ 3.5; before that
  the light-speed limit, 0.13-0.5).
- (d) HOLDS: odd-even amplitude of beta^x on level 4 at most 2.7e-5 of max|beta^x| at t = 2-10;
  the largest odd-even ratio on any level and line is 1e-2 (beta^x, level 0, t = 4: the second
  difference of a smooth profile at the root spacing, not an alternating mode); beta^x lines
  smooth (panel e). gt^xx on the x line at most 1.042.
Q2 HOLDS: no guard stop; P0L reached 140, S1L 66.3 before its preemptions.
Q3 HOLDS: 0.189 s per step (P0L, cpu time over cycles), 0.166-0.175 (S1L); 14596 steps for P0L
(predicted 14,300).
The remedy (cfl_number 0.5 with the Gamma-driver) is confirmed on the refined mesh with the
relaxed lapse evolving, through t = 140 [VERIFIED, two members]. Posted to core (outbox).

P0L against the exact reference B (entry 13:20Z):
- P1 HOLDS: far lapse at |y| > 7 within 2.2e-5 of the homogeneous relaxed lapse for t > 1.
- P2 PARTLY REFUTED: turnaround within 3 per cent of B for r0 >= 1.52 (2.9, 1.8, 1.7, 2.8 per cent)
  but 4.9 per cent at r0 = 1.21 (R within 3.5 per cent); inner shells later than B as predicted
  (r0 0.30-0.91: 9-27 per cent); all 14 directions identical to 1e-12 (spherical symmetry kept).
  The central lapse falls below 0.3 at t = 91, not before 70 (refuted).
- P3 REFUTED: no horizon found in 160 searches (60 "mean radius negative" before t = 78, then
  100 "iteration limit without convergence", each stalled at coordinate radius 0.45 with area
  mass ~13 and mean expansion +350). The code's tracked shells fall through R = 2 M_B from
  coordinate ~87 (r0 = 0.30-1.21) and ~119 (r0 = 1.52), proper times 6-33 per cent after B.
- P4 PARTLY REFUTED: no guard stop to t = 140 (holds); region norm ||H||/||16 pi E|| inside r_m
  0.168 by t = 50 (bound 0.05; a rise from ~0.05 to 0.17 between t = 46 and 50, at the same time
  as the jump of H_r max to ~1.5 in both members).

F1 (written 13:25Z) PARTLY REFUTED: the slice holds trapped spheres on the x line only from
t = 132 (not after 90): 2m/R reaches 0.75 at t = 100, 0.93 at 120, 1.02 at 132-140; the outermost
marginally trapped sphere sits at coordinate r = 0.072-0.076 (3.7-3.9 cells of level 4) with
R = 9.5-10.0 and m = 4.45-5.01, against M_B 3.14 of the outermost code shell past R = 2 M_B (not
within 10 per cent: 1.4-1.6 times larger, close to M_B 4.99 of r0 = 1.83). The areal radius at
r = 0.45 is 26.0 at t = 140, so the finder's stalled sphere (area mass ~13) is a round sphere far
outside the horizon: the gauge has drawn the collapsing region with R up to ~10 inside coordinate
r < 0.08. The Misner-Sharp mass of the slice near the centre is below M_B of the shells there
before t ~ 130 (at t = 100, m ~ 1.4 at R ~ 4), which is why particle shells read R < 2 M_B while
the slice is not yet trapped; whether that deficit is the slice's or the line's (innermost points,
1-4 cells) is [TO VERIFY].

## 2026-11-24 13:40Z, D: P0L on six static levels (peak_leak6), written before the processor smoke test and the card job

Why: P0L's horizon sits at coordinate r ~ 0.075 under 4 cells of level 4 (F1), and the finder
does not converge there (F2 so far). peak_leak6.athinput adds levels 5 (|x| < 0.3125, dx 0.00977)
and 6 (|x| < 0.15625, dx 0.00488), finder from t = 100 at initial radius 0.15, restart dt 10;
same data, particles, gauge, cfl_number 0.5 (every level at most 0.5 dx, decision 0027).
Queue: scratch/A-emd-pbh/sequencer_b11/ (queue file periodic_threshold/queue_b11.txt, line 1),
behind the two continued chains. Predictions [JUDGEMENT throughout]:
- D0 smoke (processors, 4 cycles, release v0.6 build): exit 0, 400 leaf MeshBlocks, first step
  0.25 dx6 / c (about 1.7e-3), no guard stop.
- D1 health: no guard stop to t = 140; the L2 norm of H changes by at most x10 between records
  in t 1.5-6 (Q1a repeated on six levels).
- D2 slice: trapped points on the x line (2m/R > 1 with K_T > 0) appear before t = 125 (on four
  levels: t = 132), and the outermost marginally trapped sphere's m at t = 140 lies within 10 per
  cent of the four-level value 5.0. Refuted by first trapping at t >= 130 again (then the late
  trapping is the slicing, not the central resolution).
- D3 finder: a horizon is found before t = 140, persistent from its first detection, with m_irr
  within 5 per cent of the line value at the same time. Refuted by no detection while D2 shows a
  trapped sphere resolved by >= 10 cells of level 6 (then the finder itself fails on this slice).
- D4 shells: turnaround of r0 = 1.21 within 3 per cent of B (four levels: 4.9) and of r0 = 0.91
  within 6 per cent (8.6). Refuted if neither improves (then the inner error is the particles').
- D5 cost: 0.22-0.35 card-seconds per step, about 57,000 steps to t = 140 (4-5.5 card-hours,
  5-7 segments).

### F2 outcome (run A-20261124-131232-e7b58f8, closed): REFUTED, the finder does not converge on P0L's slice

The processor build read the card restart files (setup complete in every member). Two or three
searches per member, 1000 flow iterations each, none converged ("iteration limit reached without
convergence of the mass"):
- t = 140, start radius 0.15: stalls at mean radius 0.083 with area mass 5.23 and mean expansion
  +3.06; start 0.3: r 0.099, m 5.63, +23; start 1.0: r 0.657, m 17.0, +534; start 2.0: r 1.69,
  m 34.9, +1569. The line's marginally trapped sphere is at r 0.0758, m 5.01 (F1): the search
  from 0.15 ends 9 per cent outside it in radius and 4.4 per cent above it in mass, still with
  positive expansion.
- t = 100, start 0.3: "mean radius negative" (the flow shrinks to the centre: no trapped sphere,
  as F1 found on the line at t = 100); start 1.0: stalls at r 0.417, m 9.79.
So on four levels the finder cannot settle on a horizon of ~4 cells, from any start radius. No
request to core yet: D3 (six levels, ~15 cells across the horizon) is the run in which a finder
failure could not be blamed on resolution.

### D0 outcome (run A-20261124-133457-9264c61, closed)

Exit 0 after 4 cycles on the release v0.6 processor build (one core, ~2 min per cycle with a
search every 2 cycles); 400 MeshBlocks (56 per level 0-5, 64 on level 6), no guard stop; the
finder searched (3 status rows). The first step is 8.93e-4, not 1.7e-3 as predicted (D0 refuted
in that number: the light-speed limit on level 6 binds with c ~ 1.4, a factor 1.9 smaller step
while c > 0.5; the late step is the cfl cap 0.5 dx6 = 2.44e-3 as assumed in D5). The deck goes to
the cards (queue_b11 line 1).

## 2026-11-25 07:15 PST (lead of batch 19): test A2 from S1L, prediction before any reading of its snapshots

Decision 0039 item 2(a): the lead decides whether the triaxial run S1L serves as A2 (oblate collapse against
the Zel'dovich time of first shell crossing) or one oblate member is queued. Decision: S1L serves as A2.
Its run A-20261123-025907-97bab8d (core-v0.6 card build, S1 data mu = 0.3, e = 0.2) has run to t = 198.7 and
wrote 20 full particle snapshots (262144 particles, every 10 coordinate units, peak.part.00000-00019.bin), so
the epoch of the first Zel'dovich axis lies inside the part already run; q0015 (continuation 198.7 -> 220) is
NOT needed for A2 (it serves S1-S3 and SCOPE section 7). Reference: DESIGN.md section 1, Zel'dovich eigenvalues
(2 mu/15)(k/aH)^2 (1+3e+p, 1-2p, 1-3e+p); first axis z at 4.2 t_H, second 8.5 t_H, third 33.6 t_H for mu = 0.3
(P0 run A-emd-pbh-20261115-153520-0576e01). Caveats on record: a periodic triaxial peak, not a deformed core
inside the ball; mu = 0.3 is not small, so the reference is first-order Lagrangian and the bound wide.
Prediction A2 [JUDGEMENT], written before any snapshot is read: the first shell crossing (sign change of the
Lagrangian Jacobian of x(q) on the particle lattice, or the z-separation of neighbouring lattice particles on
the z axis extrapolated to zero) happens first along z, at t_sc/t_H in [3.4, 5.0] (4.2 within 20 per cent: the
GR correction (aH/k)^2 ~ 6 per cent at that epoch plus an unquantified second-order Lagrangian term for e = 0.2),
before any horizon is found and before the central lapse falls below 0.3. Refuted by a first crossing outside
[3.4, 5.0] t_H, along another axis first, or no crossing before the lapse collapse. If the snapshots (spacing
of 10 coordinate units) cannot bracket t_sc to within that band, A2 is undecided and one oblate member is
queued (six card-hours at most, priority 2) with denser snapshots. Analysis not written yet (next session;
processors only; the conversion from coordinate time to t/t_H from the run's own background, DESIGN 1).

### Outcome of A2 (analysis A-20261125-151629-bb77171; second reading on three clocks A-20261125-151715-66f198f, added after the first reading; fig_a2_crossing.png looked at)

- Lattice: one-to-one from snapshot 0 (largest initial displacement 0.19 h); the minimum neighbour separation
  along z at t = 0 is 0.937 h, equal to the Zel'dovich value 1 - 0.064 at a = 1 (the data are the first-order
  growing mode, as designed).
- "z first" HOLDS: the first crossing is along z at the centre, then x, then y.
- The time PREDICTION IS REFUTED: the first z crossing lies at 6.35 t_H (snapshot bracket 6.19-7.21 t_H in
  coordinate time read as cosmic time), outside [3.4, 5.0]; on the other clocks 6.12 t_H (proper time of the
  lowest lapse), 6.13 (probe particle), 6.44 (background lapse): late by a factor 1.5 in time on every clock.
  Second axis x at 8.1-9.1 t_H (Zel'dovich 8.5), third y at 10.4-13.8 (Zel'dovich 33.6: after the first
  crossing the peak no longer follows the first-order solution). The lapse at the lowest point is 0.81 at the
  z crossing, so the slow central clock does not explain the lag. The separation falls more slowly than
  1 - 0.064 a from the first interval on (0.626 against 0.594 at t = 10, 0.200 against 0.008 at t = 40).
- Reading [JUDGEMENT, not tested]: Newtonian ellipsoidal collapse of the centre runs AHEAD of the Zel'dovich
  time, not behind it, so the lag is either relativistic (the scale is near the horizon early: (k/aH)^2 = a)
  or set by the initial velocities. The discriminating test, on processors: the same S1 particles under
  `<particles> pusher = newton`, `newton_poisson = fft` (core-v0.6), first crossing from the same reader.
  No oblate card member is queued: the snapshots bracket the crossing, so the fallback condition is not met.

## 2026-11-25 08:10 PST (lead of batch 20): A2 control in Newtonian mode and a second derivation of the reference, before any run

A2 stays FAILED as written (decision 0040 item 7). Second derivation of the Zel'dovich reference [this entry,
before the runs; inputs: id.json of A-emd-pbh-20261115-155802-9a6596f/S_mu0.3, a2.json of A-20261125-151629-bb77171]:
- Growth. For dust in an Einstein-de Sitter background the linear density contrast on the synchronous comoving
  slicing obeys delta'' + 2 H delta' = 4 pi G rho delta on every scale (no k dependence), growing mode
  D = a; the Newtonian Zel'dovich solution has the same D = a. The first-axis eigenvalue at a = 1 from S1L's
  snapshot 0 is 1 - 0.937 = 0.063 (DESIGN: (2 mu/15)(1 + 3e) = 0.064): first crossing at a_sc = 15.9 (15.6).
- Clock. H_i = 1 at a = 1: cosmic time t_c = (2/3) a^(3/2). r_m a H = 1 with aH = a^(-1/2) gives a_H = r_m^2 =
  6.000 (id.json r_m = 2.449490). So t_c/t_H = (a/6)^(3/2): a_sc = 15.6-15.9 gives 4.19-4.31 t_H. In the GR run
  (lapse ~ 1) a = (1 + 1.5 t)^(2/3) and t/t_H = (1 + 1.5 t)/6^1.5, the formula of a2_crossing.py. In the
  Newtonian mode (conformal time eta, a = (1 + eta/2)^2): t/t_H = (1 + eta/2)^3 / 6^1.5. The reference stands.
- What the particle file holds [VERIFIED, read this session]: total rest mass 956.02 against rho_m L^3 = 954.93;
  masses 0.966 to 2.19 times the mean (they carry psi^6 of the curvature perturbation, zeta_max 0.296); covariant
  u_i against the displacement x - q: ratio 1.03 (median), 1.00-1.38 (5-95 per cent), i.e. psi^4 times the
  f = 1 Zel'dovich velocity. A Newtonian pusher reads masses per coordinate volume and u_i as a dx/deta.
Members (core-v0.7 processor build, `pusher = newton`, `newton_poisson = fft`, spectral symbol, uniform periodic
64^3 mesh of side 20 = the particle lattice, CIC with the binomial filter and compensation of S1L, matter era
a = (1 + eta/2)^2, snapshots every 0.1 in eta to eta = 8.5; first crossing from a2_crossing.py --clock newton):
- N-z: S1L's positions, equal masses (rho_m L^3 / N), p = x - q: the pure Newtonian growing mode at a = 1;
- N-f: S1L's particle file as it is (the literal control of decision 0040 item 7);
- N-z128: N-z on a 128^3 mesh (force resolution).
Predictions [JUDGEMENT]:
- AZ1: N-z first crosses along z, at the centre, at t/t_H in [3.7, 4.5] (Zel'dovich 4.2-4.3; ellipsoidal second
  order earlier, CIC softening of a peak 8 cells in radius later, each under 10 per cent); N-z128 within 5 per
  cent of N-z. Refuted outside [3.7, 4.5] or another axis first; then the reference or the reader is wrong.
- AZ2: N-f crosses earlier than N-z (more mass at the peak, larger velocities), in [2.5, 4.3]. Refuted if later.
Consequence fixed now: if AZ1 and AZ2 hold, the same particles under Newtonian gravity cross about 1.5 times
earlier than under GR (6.1-6.4 t_H), so the lag is not in the initial velocities or masses as a Newtonian pusher
reads them; it lies in the relativistic evolution or in the coordinates of the GR run (the reader measures
coordinate separations; the Gamma-driver shift moves the coordinate lattice), and this control does not tell
which. If N-f crosses at >= 5.5 t_H the data are implicated instead.

### Outcome AZ1 (run A-20261125-160633-e38d321 member N-z; analyses A-20261125-162905-d0ef1d7 and A-20261125-162951-bb0fb26; fig_a2_crossing.png and fig_a2_compare.png looked at)

- N-z (Newtonian, 64^3 Fourier, equal masses, p = x - q) first crosses along z, at the centre, at 4.55 t_H (snapshot
  bracket 4.52-4.69), then x at 6.71; y not crossed by 9.9 t_H. Zel'dovich with the measured lambda_z = 0.063 (second
  derivation above): 4.35 t_H. AZ1 as written ([3.7, 4.5]) is REFUTED, narrowly: late by 5 per cent against Zel'dovich,
  the direction of the CIC softening caveat; N-z128 (same run, after N-f) tests that reading.
- Min Delta_z/h at S1L's snapshot times (t/t_H: Zel'dovich / GR S1L / Newton N-z): 1.09: 0.603 / 0.626 / 0.620;
  2.11: 0.382 / 0.467 / 0.398; 3.13: 0.196 / 0.326 / 0.209; 4.15: 0.030 / 0.200 / 0.052; 5.17: -0.123 / 0.093 / -0.069.
  The Newtonian member follows the Zel'dovich line to within 0.02 until it crosses; S1L leaves it from t/t_H ~ 1-2 on.
- What this establishes [VERIFIED by a run that could have failed]: the reference (D = a, a_H = r_m^2 = 6, the clock
  t/t_H = (a/6)^1.5) and the reader reproduce a Newtonian evolution of the same positions to 5 per cent; the factor
  1.46 of S1L (6.35 against 4.35) is not in the reference, the clock or the reader. Whether it is in the GR data
  (masses carrying psi^6, u_i carrying psi^4) is AZ2 (N-f, running).
Note on the IC script (defect of a diagnostic, not of the files): ic.json's median u/(x - q) is wrong (~1e-12): the
median lattice offset (1.4e-3 to 1.9e-3 instead of 0) puts tiny-|d| particles into the ratio. N-z's momenta carry a
uniform 1.4e-3 to 1.9e-3 (a bulk drift, harmless in a periodic box: neighbour separations do not see it). The
correct ratio (offset 0, read at the start of this session) is 1.03 median, 1.00-1.38 at 5-95 per cent.

### Outcome AZ2 and the consequence (analysis A-20261125-165125-1640161; fig_a2_compare.png with three curves looked at)

- N-f (S1L's particle file read by the Newtonian pusher: masses carrying psi^6 up to 2.19 times the mean, u_i read as
  a dx/deta) crosses along z at 0.43 t_H (x 0.50, y 0.65). AZ2's direction HOLDS (earlier than N-z), its band
  [2.5, 4.3] is REFUTED: read as a Newtonian coordinate density, the file is an overdensity of order one at the peak,
  not a Zel'dovich state. N-f is therefore not a fair copy of the GR physics; N-z is the control that matters.
- Consequence, as fixed before the runs: N-f does not lag (it crosses 15 times earlier than S1L), so the data as a
  Newtonian pusher reads them are not slow; N-z (the same positions with the Zel'dovich velocities) follows
  Zel'dovich to 5 per cent. The factor 1.46 of S1L lies in the relativistic evolution or in the coordinates of the
  GR run (the reader measures coordinate separations, which the Gamma-driver shift changes). Named only this far
  [VERIFIED: not the reference, the clock, the reader or the initial positions; a run that could have shown a
  lag in Newtonian dynamics did not]. Not named: relativistic physics against coordinate effect. Next test that can
  tell them apart: a gauge-invariant crossing measure in S1L (proper separation of lattice neighbours from the metric
  at the particles, or the sign of the proper-volume Jacobian), or a short GR member with zero shift; prediction
  first. N-z128 (same run, still going) checks the 5 per cent of N-z.
A2 stays FAILED as written (decision 0040 item 7).

## 2026-11-25 18:21 PST (lead of batch 23): a crossing measure that does not depend on the coordinates (A2X), before any reading

Why: S1L's first crossing (6.35 t_H, snapshot bracket 6.19-7.21) came from coordinate separations of lattice
neighbours along z and coordinate time read as cosmic time; the Gamma-driver shift moves the coordinates and the
1+log lapse slows the central clock, so the lag could be a coordinate effect (decision 0041 item 2).
Measure (new script `scripts/a2_invariant.py`, processors, existing snapshots of A-20261123-025907-97bab8d):
(i) the event: the Jacobian J = det(dx/dq) of the Lagrangian map on the particle lattice (centred differences,
periodic unwrap); a shell crossing is J <= 0 in some lattice cell. The sign of J is unchanged by any smooth spatial
coordinate change (J' = det(dy/dx) J, det(dy/dx) > 0), so the shift cannot move it; first snapshot with min J <= 0.
(ii) the clock: the dust's own proper time, bounded below on every worldline by tau_lb(t) = int_0^t alpha_min(t')
/ W_max dt' (alpha_min: column 16 of nrpic.hst, the lowest lapse anywhere; W_max from the largest |u_i| of the
snapshots with gamma^ij <= 1.5 delta^ij as a margin) and above by the coordinate time when alpha <= 1; the probe
particle's integrated proper time (column 15) as a cross-check. Converted as t_c = 2/3 + tau, t/t_H =
t_c / ((2/3) 6^1.5). The slicing offset of the initial slice against the synchronous one is ~ (2/5) zeta t_i,
below 0.01 t_H.
Prediction A2X [JUDGEMENT]: min J stays positive through the snapshot at 6.19 t_H and is negative at 7.21 t_H (the
same bracket as the z reader: the crossing at the centre is along a principal axis); the dust proper-time lower
bound at the last snapshot with J > 0 is above 5.0 t_H (the band's upper edge). If so, the lag is not a
coordinate effect of either the shift or the slicing: the dust worldlines live longer than the Zel'dovich time
without crossing, and the lag is in the relativistic evolution (physics or numerics; not named by this test).
Refuted if J first turns negative at a snapshot at or before 5.17 t_H (the z reader missed a crossing), or if
tau_lb at the last positive snapshot is below 5.0 t_H (the slicing could hide a timely crossing; then a short GR
member with geodesic slicing and zero shift is queued, prediction first, priority 2).
N-z128 (A-20261125-160633-e38d321, ended): AZ1's second clause, within 5 per cent of N-z (4.55 t_H), is read
with a2_compare.py in the same session.

### Outcome A2X (analyses A-20261126-022220-99b7be8, A-20261126-022338-0edc27c, A-20261126-022438-a08cc5f, A-20261126-022545-5af99fb; fig_a2x.png looked at)

- (i) HOLDS. det(dx/dq) on the lattice (forward and centred) stays positive through t = 60 (min 0.0011; 6.19 t_H on
  the coordinate clock) and is <= 0 in 134 cells at t = 70 (7.21 t_H): the same bracket as the z reader; no earlier
  crossing was missed by reading coordinate separations. The shift cannot move this event.
- (ii) AS WRITTEN NOT DECIDABLE (the bound is empty). The first run took W from the largest |u_i| of all snapshots
  (1.6e3, deep in the late collapse) and gave a bound of 0.07 t_H; the second, the running maximum (|u_i| 9.4 by
  t = 60); the third, only the 215 particles at the corners of the first-crossing cells: they carry covariant |u_i|
  up to 7.3 before crossing. Without gamma^ij at the particles (the snapshots hold x, u_i, m only) W is not bounded,
  and the "lower bounds" (0.58, 0.73 t_H) say nothing. Three runs of a defective bound are on record.
- Decided instead by the probe particle, the cross-check named before the reading: the code integrates the proper
  time of the particle nearest probe_x = (0.001, 0.001, 0.001), which is lattice point (32, 32, 32) at the origin and
  one of the 215 first-crossing particles (lattice distance 0; fourth run). Its proper time is 5.99 t_H on the last
  slice with J > 0 and 6.80 t_H on the first with J <= 0. On the dust's own clock the first crossing lies in
  (5.99, 6.80] t_H, above the band edge 5.0 and the Zel'dovich time 4.35. [VERIFIED as far as the code's proper-time
  integration of that worldline; that the probe is a crossing worldline was found after the run.]
- Consequence: S1L's lag is not a coordinate effect, neither of the shift (sign of J) nor of the slicing (proper time
  of a crossing worldline). It lies in the relativistic evolution or its data (physics or numerics; not named).
  No card member is queued for the coordinate question. A candidate to test, not a cause [JUDGEMENT]: at zeta_max
  0.3 the nonlinear relation between curvature and density (density contrast ~ e^(-2 zeta) times the linear one at
  the peak) lowers the physical first-axis eigenvalue below the coordinate 0.063 that the reference reads from
  snapshot 0; a member at half the amplitude would show a smaller lag if so (card, prediction first, next session).

### Outcome AZ1, second clause (N-z128; analysis A-20261126-022631-dafbb4f, fig_a2_compare.png with four curves looked at)

N-z128 (Newton, 128^3 Fourier mesh, same particles as N-z) first crosses along z at 3.62 t_H (bracket 3.59-3.73),
then x at 5.23, y at 8.54; N-z (64^3) crosses at 4.55. "N-z128 within 5 per cent of N-z" is REFUTED: the force
resolution of 64^3 (one cell per particle spacing) delayed the Newtonian crossing by 26 per cent. The converged
Newtonian time lies near or below 3.6 t_H, ahead of first-order Zel'dovich (4.35), as second-order ellipsoidal
collapse should (the batch-20 reading of N-z as "following Zel'dovich to 5 per cent" was a resolution accident).
So the GR lag is larger than stated in batch 20: S1L on the dust clock (5.99-6.80) against Newton at 128^3 (3.62) is
a factor 1.65-1.9. A2 stays FAILED as written (0040 item 7).

## 2026-11-25 18:35 PST (lead of batch 23): outcomes D1-D5 of P0L6 (chain A-20261125-044641-7d5bd16 closed: completed at t = 140, 4.87 card-hours over 8 jobs; analysis A-20261126-022753-f9e9c40; fig_job2_q.png, fig_line_trapped.png, fig_compare_ltb_P0L6.png looked at)

- D1 HOLDS: no guard stop to t = 140; the L2 norm of H changes by at most a factor 0.95 between records in t 1.5-6
  (Q1a repeated on six levels).
- D2 REFUTED: the x line first holds a trapped sphere at t = 136.0 (four levels: 132), not before 125; the outermost
  marginally trapped sphere at t = 140 has r = 0.103 (21 cells of level 6), R = 12.6, m = 6.28 against the four-level
  5.0 (26 per cent, outside 10). By the clause written before the run: the late trapping is the slicing (central
  lapse 3e-6 by t = 140), not the central resolution.
- D3 REFUTED, read from the status file only (decision 0040 item 3): 308 searches from t = 100.1 to 140.0, 307 not
  found (181 "iteration limit reached without convergence of the mass", 126 "mean radius negative") and ONE row
  "found" at t = 118.12. That row is not a horizon: area mass 562 (the line's trapped mass is ~6, and the line holds
  no trapped sphere before t = 136), mean coordinate radius 18.2 in a box of half-width 10, minimum radius -3.6
  (not a surface around the centre), mean expansion +2.1e5; the searches before and after it fail. It is a false
  acceptance of the mass-convergence test after a divergent flow. After t = 136, with a trapped sphere of 16-21
  level-6 cells on the line, every search stalls just outside it (mean radius 0.123-0.130, m 6.58-6.86, mean
  expansion +18 to +22): by the clause written before the run, the finder itself fails on this slice. Request to
  core (outbox): the false "found" and the stall on a resolved horizon, with the status file.
- D4 REFUTED: turnaround of r0 = 1.21 is 26 per cent late against B (four levels: 4.9) and of r0 = 0.91 82 per cent
  (8.6); shells r0 >= 1.5 stay within 1-4 per cent (0.95 per cent at 1.52). Neither improves; the inner shells are
  WORSE with two more levels, which no prediction anticipated. The clause written before ("then the inner error is
  the particles'") is the reading on record; not tested.
- D5 HOLDS: 58,500 steps (predicted about 57,000) and 4.87 card-hours (sacct over the 8 jobs; predicted 4-5.5).
C1 (ii) of G2 therefore stands as: the spherical LTB peak is followed to 1-4 per cent outside r0 = 1.5 on four and
six levels, trapped spheres appear on the line from t = 132-136 late in the slicing, and the horizon finder does
not find the periodic LTB horizon on a slice that resolves it (failure on record; request to core).

### A2X correction and check (18:40 PST, before running a2_probe_check.py)

Correction found by reading the source (athenak/src/particles/nrpic_io.cpp, NrpicProbe): the "probe" is a fixed
COORDINATE point and column 15 is the proper time of the normal observer there, int alpha dt, not of a particle. The
A2X outcome above called it "the probe particle"; that is wrong as stated. It is the dust's clock only if the particle
at the probe stays there with u_i = 0 (then W = 1 and dtau = alpha dt). For the peak centred at the origin the
reflection symmetry of the data should keep the central particle at rest at the origin.
Prediction PC [JUDGEMENT]: the particle nearest the probe at t = 0 (lattice point at the origin) stays within 1e-6 of
the probe point and has covariant |u_i| below 1e-6 at every snapshot to t = 70, while its lattice neighbours move
(|u_i| of order 0.01-1). Refuted if the offset or |u_i| exceeds 1e-3 before t = 70: then the probe clock is not a
dust clock and the A2X conclusion "(5.99, 6.80] t_H on the dust's own clock" is withdrawn (the shift-invariant
bracket of (i) stands, the slicing question reopens and a card member with geodesic slicing is the next test).

### Outcome PC (A-20261126-023551-f800cf5, fig_a2_probe.png looked at)

- The particle nearest the probe sits at the origin (lattice point (32, 32, 32)) and never moves: its offset from the
  probe point is 1.73e-3 = |(0.001, 0.001, 0.001)| at every snapshot to t = 70, and its covariant |u_i| stays below
  9e-13, while its neighbours reach |u_i| 3.9.
- PC's offset clause is REFUTED as written (1.73e-3 > 1e-3: I wrote it about the probe point, which lies 0.09 of a
  finest cell from the particle); its |u_i| clause holds. By the clause written before, the reading "(5.99, 6.80] t_H
  on the dust's own clock" taken from the probe column is WITHDRAWN.
- What stands without the probe column [VERIFIED, no judgement]: the central particle is at rest (W = 1 to 1e-24), so
  its proper time is int alpha(0, t) dt >= int alpha_min dt = 58.03 at t = 60 (column 16 of nrpic.hst; the A2X runs),
  i.e. >= 5.99 t_H, on the last slice on which no lattice cell has crossed; and it is a vertex of the cells that
  have crossed by t = 70 (the 215-particle corner set). So the first crossing occurs at a dust proper time above
  5.99 t_H on a crossing worldline: the lag against 4.35 (Zel'dovich) and 3.62 (Newton at 128^3) is not a
  coordinate effect. The upper end of the bracket (6.80) rests on the probe column and is not claimed.

## 2026-11-25 19:25 PST (batch 24): A2H, the relativistic member of S1L at half amplitude (decision 0043 item 1(d)), prediction before any run

Why: S1L (mu = 0.3, e = 0.2) first crosses at a dust proper time above 5.99 t_H (central particle at rest, int alpha_min
dt; outcome PC above) and in (6.19, 7.21] t_H on the coordinate clock (J sign, A2X (i)), against Newton at 128^3 3.62
(bracket 3.59-3.73, N-z128) and first-order Zel'dovich 4.35. The one candidate named (A2X outcome, decision 0043 1(d)):
the nonlinear relation between the curvature perturbation and the density contrast at zeta_max = 0.296. This member
halves the amplitude and changes nothing else. A2 stays FAILED as written whatever it shows.
Member S1L-h: data `make_peak_ic.py --mu 0.15 --e 0.2 --eps-i 1 --n 64 --nfilter 2 --compensate` (the S_mu0.3 command
of A-emd-pbh-20261115-155802-9a6596f with mu halved); deck `inputs/peak_leak.athinput` unchanged (gauge, mesh, deposit,
finder with diagnostics = true, cfl 0.5); overrides only id_file, particle_file, time/tlim = 220, particles/snap_dt =
5.0 (0.51 t_H between snapshots instead of 1.02) and output7/dt = 30 (a restart file every ~9 min of wall time instead
of ~15). Executable: card build of release core-v0.7 (S1L ran v0.6; v0.7 is byte-identical on the periodic set
without new options, tracks/core/RELEASE-v0.7.md; dt_gauge is absent, so the step is S1L's). Read by the same scripts
(a2_invariant.py for the sign of det(dx/dq), a2_crossing.py for the axis, a2_probe_check.py for the central particle).
Scalings used [VERIFIED as arithmetic on the quantities named; the self-similarity is BACKGROUND]: Zel'dovich first
axis lambda_z = 0.063 at a = 1 for mu = 0.3, first order in mu, so 0.0315 here: a_sc doubles and t/t_H = (a/6)^1.5
grows by 2^1.5 = 2.83. Newtonian ellipsoidal collapse of the same shape (e unchanged) in EdS is self-similar in
lambda a, so the Newtonian crossing scales by 2.83 too.
- Linear relation (no nonlinear term; GR = Newton at these scales): 2.83 x 3.62 = 10.2 t_H (bracket 10.15-10.55,
  N-z128 scaled); first-order Zel'dovich 2.83 x 4.35 = 12.3 t_H.
- Candidate (its effect on the growing amplitude is a factor g with ln g proportional to zeta_peak, so halving mu
  takes the square root of the lag in a): S1L's lag in a against Newton is (5.99/3.73)^(2/3) = 1.37 to (7.21/3.59)^(2/3)
  = 1.59; at half amplitude 1.17-1.26 in a, 1.27-1.42 in t: crossing at 12.9-14.9 t_H (central 13.6).
  Two versions of the factor, for orientation: the data's own conformal factor (psi_dict^4 = 1 + 1.2 zeta at the
  peak, id.json max_abs_psi_dict_minus_1 = 0.078; the solve changes psi by 0.011) gives a lag in a of 1.36 at full
  amplitude (crossing 5.7 t_H, just below S1L's lower bound 5.99) and 1.18 at half (13.1 t_H, inside the band); the
  literal gradient-expansion factor e^(-2 zeta_peak) = 0.553 (id.json ge: delta_cmc/((5/3) delta_N) = 0.551) would
  put S1L at 3.62 x 0.553^(-1.5) = 8.8 t_H and is already contradicted by S1L's coordinate bracket (<= 7.21).
- Null (a lag independent of the amplitude, e.g. a self-similar numerical delay such as the source smoothing of one
  particle per root cell with deposit_adaptive, ppc 2; one force cell per particle spacing delayed Newton by 26 per
  cent, N-z vs N-z128): lag unchanged, crossing at 2.83 x (1.61-2.01) x 3.62 = 16.3-21.2 t_H.
Prediction A2H [JUDGEMENT]: S1L-h first crosses along z at the centre, and the crossing bracket (last snapshot with
min J > 0 to first with J <= 0, on the coordinate clock t/t_H = (1 + 1.5 t)/6^1.5, with the central particle's
proper-time lower bound int alpha_min dt) lies inside [12.5, 15.2] t_H; no horizon is found and the lapse at the
centre stays above 0.8 up to the crossing (top-hat collapse of the compaction shell at 2.83 x 16.1 = 45 t_H).
Refuted toward an amplitude-independent lag if the bracket lies entirely above 15.6 t_H (then the candidate is out
and a numerical delay is the next candidate, to be tested at a finer deposit); refuted the other way if it lies
entirely below 11.8 t_H (the lag falls faster than first order in zeta); undecided if it straddles 15.2-15.6 or
11.8-12.5. What a hold does not separate: any effect first order in the amplitude, e.g. a relativistic (aH/k)^2
term (but (aH/k)^2 = 1/a is 0.04-0.06 at S1L's crossing, so it needs a coefficient near 8 to give S1L's lag).
Cost [JUDGEMENT from S1L's segments, chain/seg003 and seg005: 0.18-0.20 s a cycle at dt = 0.00977]: ~22,500 cycles to
t = 220, ~70 min of card time plus start-up: two segments, cap 2.0 card-hours, priority 2 (G2 waits for it, 0043).
Data build prediction D-h: the solve converges as at mu = 0.2 and 0.3 (residual ~1e-11), zeta_max 0.148,
delta_N_max 0.059 (half of 0.1176), jacobian_min ~0.94, change of the solve c between 0.03 and 0.14. Smoke test
prediction SM-h (processor build v0.7, 4 cycles): starts, reads 262144 particles, first dt 3.36e-3 within 5 per cent
(S1L's first step), finite fields, no guard stop. Refuted otherwise; then nothing is queued.

### Outcomes D-h and SM-h (runs A-20261126-032537-f1060e7 and A-20261126-032800-48a3825, closed completed), and the queue entry

- D-h: the solve converges (outer 17, Hamiltonian residual 5.0e-12, momentum 1.6e-11); zeta_max 0.1482, delta_N_max
  0.0588 (0.500 of mu = 0.3's 0.1176), jacobian_min 0.941, mass 0.979-1.488 of the mean, alpha_min 0.908. All as
  predicted except the change of the solve: c = 0.014, below the predicted [0.03, 0.14] (REFUTED as written; c falls
  faster than linearly in mu, 0.137 at 0.3, 0.031 at 0.2, 0.014 at 0.15). For A2H's orientation numbers:
  max_abs_psi_dict_minus_1 = 0.0414, ge delta_cmc_max_at_start = 0.0728 = 0.743 x (5/3) delta_N (e^(-2 x 0.148) = 0.744).
- SM-h: starts on the v0.7 processor build, reads 262144 particles, four cycles to t = 0.011 with finite fields and no
  guard stop; the finder ran at cycles 0 and 2 with diagnostics (status file: not found, "mean radius negative", no
  horizon, as it should be); alpha_min 0.907 -> 0.974 over the four steps (the relaxation of the excess lapse, as S1L).
  First step 2.83e-3 against the predicted 3.36e-3 within 5 per cent: REFUTED as written (16 per cent smaller). Reading
  [JUDGEMENT]: the first step is set by the light speed at the peak, alpha psi^-2, which is larger when the peak is
  shallower (0.908/1.041^2 = 0.84 against 0.805/1.079^2 = 0.69, ratio 1.21; measured step ratio 1.19); it only
  lengthens the start-up phase before the step reaches 0.5 dx and does not change the deck. Not a reason to hold the run.
- Queued: q0068 `a-s1l-half` (priority 2, chain, --gpu-hours 2.0 = two segments, card build v0.7, argv in the queue
  entry). Read with a2_invariant.py, a2_crossing.py and a2_probe_check.py on its run directory (`--reference 12.3
  --band 12.5 15.2` for a2_invariant's band; the clock as for S1L), then A2H is judged here.

### Outcome A2H (S1L-h closed completed: A-20261126-125306-0653547, 2 jobs, 1.18 card-hours; analyses A-20261126-213147-f274b2e, A-20261126-213150-1441107, A-20261126-213153-563fb0a, figure reruns with the member's own band and labels A-20261126-213414-261dd64, A-20261126-213459-0ce5ee6; fig_a2x.png, fig_a2_crossing.png, fig_a2_probe.png looked at) - 2026-11-26 13:36 PST, lead of batch 28

- Shift-invariant measure (sign of det(dx/dq) on the particle lattice, forward and centred differences agree): min J
  > 0 at t = 135.009 (t/t_H = 13.85; min J 0.0033) and <= 0 at t = 140.009 (14.36; 2 cells, the first-crossing cell
  at the origin). Axis reading: z crosses first, bracket (13.85, 14.36] t_H, interpolated 14.27; x crosses at
  (19.97, 20.48], y not by t = 220. The central particle stays at rest at the origin (|u_i| <= 5.6e-12, offset
  1.7e-3 from the probe point), so its proper time on the crossing slice is >= int alpha_min dt = 14.07 t_H.
  Horizon status file peak.horizon_status_0.txt: 288 searches, none found. alpha_min at the crossing 0.921 (> 0.8).
- A2H HOLDS: the crossing bracket (13.85, 14.36] t_H, and the dust-clock bound 14.07, lie inside [12.5, 15.2];
  the first crossing is along z at the centre; no horizon; lapse above 0.8. The lag against the scaled Newtonian
  crossing (2.83 x 3.62 = 10.2 t_H) is 1.38 in time, 1.24 in a: inside the predicted 1.17-1.26 (the square root of
  S1L's lag in a). Neither refutation (above 15.6: an amplitude-independent numerical delay; below 11.8) occurred.
- What the hold shows [JUDGEMENT]: the relativistic lag falls with the amplitude as an effect first order in the
  curvature perturbation does; an amplitude-independent numerical delay (one particle per root cell, deposit
  smoothing) is disfavoured as the main cause. It does not separate the nonlinear zeta-delta relation from other
  effects first order in the amplitude (written before the run). A2 stays FAILED as written (decision 0043 1(d)).
- Figure defects found and fixed in this session: a2_invariant.py and a2_crossing.py drew S1L's band, reference
  and title for every member (the numbers in the JSON used the arguments); both now take --band, --reference,
  --label (commit cfb6a17b2); a2_probe_check.py still titles its figure "S1L" (cosmetic, left).

## 2026-11-26 15:35 PST (lead of batch 31): FP, the core-v0.8 finder with polishing on the restart files of P0L6 and S1L (condition (b) of decision 0047), prediction before any run

Gate G2 of this track is NOT passed (coord/GATES.md, decision 0047, stage/G2/GATE_REVIEW.md). Condition (b): the finder
finds the trapped surface on the existing restart files of the periodic chain and of the triaxial run without a false
acceptance. Test FP: each restart file (P0L6 A-20261125-044641-7d5bd16 rst 16 at t = 130.0 and rst 17 at t = 140.0;
S1L A-20261123-025907-97bab8d rst 18 at t = 210.0 and rst 19 at t = 220.0; all written by build_gpu_v06) is continued
for ONE cycle on the processors with the threaded core-v0.8 build (scratch/core/exe/core_nrpic_v08/athena_cpu_omp,
3 threads) and searched at the end of that cycle by several horizons at the box centre (script
scripts/finder_probe_box.py, method of tracks/core/analysis/restart_finder/finder_probe.py):
- "v08 rule": mass_tol 1e-5, polish_iterations 100, flow_iterations 400, diagnostics, from the deck's start radius
  (P0L6 0.15, S1L 0.6): what a continued run with the recommended setting does;
- the same from the radius of the trapped region (P0L6: 0.103, the line's outermost marginally trapped sphere at
  t = 140, D2 outcome, and 0.012, the verifier's outermost tracked trapped shell at t = 140; S1L: 0.2 and 0.1);
- the same with flow_iterations 4000 (does the flow converge slowly, or not at all?);
- the tight rule, mass_tol 1e-9, 4000 iterations, no polishing, from the trapped radius;
- a sphere scan: flow_iterations 1 at a list of radii, which writes the surface integral of the expansion of the round
  coordinate sphere itself (column 10 of the status file, first flow iteration evaluates the start sphere; read in
  fastflow.cpp FastFlowLoop). Negative = the round sphere is trapped in the finder's own measure.

Predictions (written before the first probe):
- FP0 The restart files of build_gpu_v06 are read by the v08 processor build (v0.7/v0.8 pass, v0.6->v0.7 passed in F2).
  Refuted if the setup fails; then the v0.6 processor build without polishing is used.
- FP1 The v08 rule from the deck radius still ends with reason 6 at all four dumps. Reason: polishing acts only AFTER
  the mass rule is first met; reason 6 means the rule was never met in 400 iterations, so polishing cannot change it
  [JUDGEMENT from the interface text, section 2]. Refuted if any of them is found.
- FP2 No search is accepted with a positive mean expansion or a mean radius above 1 (no false acceptance). Refuted by
  any found = 1 row with hmean > 0 or meanradius > 1.
- FP3 P0L6, sphere scan at t = 140: the round sphere's expansion integral is negative between about 0.02 and 0.10 and
  positive at 0.12 and beyond (the line's trapped sphere, D2: outermost marginal sphere r = 0.103, m = 6.28); at
  t = 130 negative nowhere or only inside 0.03 (the line holds no trapped sphere before 136; tracked shells trapped
  from 122 at r ~ 0.01). Refuted if positive at every radius at t = 140 (then the finder's own expansion and the line
  reader disagree, a defect of one of them), or negative out to 0.12 or beyond.
- FP4 P0L6, searches started inside the trapped region (0.103, 0.012) with 4000 iterations: the flow moves outward to
  r ~ 0.10-0.13 and stalls with reason 6 again, the mass changing by more than 1e-5 per iteration to the cap. That
  would place the defect in the flow itself on this slice (core's item). Refuted if any of them is found with a mass
  between 3.47 (largest tracked trapped shell) and ~7 and a mean radius 0.08-0.13: then the finder works given a
  start radius and enough iterations, and condition (b) is met for P0L6 by a rule that the deck can carry.
- FP5 S1L at t = 210 and 220: whether any round sphere is trapped is open (nothing has read S1L's slice); prediction:
  the sphere scan is negative for some radius below 0.3 (S1L's searches stall with mean radius 0.53 and m ~ 20, the
  same pattern as P0L6 outside its trapped sphere), and the searches end with reason 6 as in P0L6. Refuted if the
  scan is positive at every radius (then S1L has no trapped round sphere and its "stall" is a different situation).
What happens next either way: if FP4 is refuted, the probe rule goes into the decks of the G3 box runs and S1L's
S1-S3 are judged with it; if it holds, the smallest reproducer (restart file, deck, expected radius) goes to core
(outbox), whose source session after 2026-11-27 takes it (decision 0047 item 4).

### Outcome FP (run A-20261126-233542-fd9f9f0, completed, 4 dumps, 82 searches; fig_finder_probe_box.png looked at) - 15:42 PST

- FP0 HOLDS: the v08 processor build reads the restart files of build_gpu_v06 (P0L6 and S1L), one cycle each, exit 0.
- FP1 HOLDS: the recommended v08 rule (mass_tol 1e-5, 100 polishing, 400 iterations) from the deck radius ends with
  reason 6 at all four dumps (P0L6 130: m 5.96, r 0.107; 140: m 6.86, r 0.130; S1L 210: m 19.5, r 0.53; 220: m 20.1,
  r 0.53). Polishing does not touch reason 6, as read from the interface text.
- FP2 HOLDS (no false acceptance): 2 of 82 searches are found, both at P0L6 t = 140 on the trapped surface (below). The
  script's automatic flag "hmean > 0" marks the one from 0.15 (surface integral of the expansion +0.18): too strict a
  flag, since a converged surface has an integral near zero of either sign (the other has -0.18; round spheres next to
  it have -2.8 at r = 0.10 and +4.3 at 0.11). At P0L6 t = 130, where no round sphere is trapped, the six searches end
  reason 6 or reason 4 (flow shrinks through the centre): nothing accepted.
- FP3 HOLDS: P0L6 t = 140, the round sphere's expansion integral is negative from r = 0.03 to 0.10 (-22, -26, -21,
  -9.6, -2.8) and positive at 0.02 (+10) and from 0.11 (+4.3) outward; at t = 130 positive at every radius (minimum
  +20 at r = 0.07). The finder's own expansion agrees with the line reader (trapped from 136, marginal sphere 0.103).
  [JUDGEMENT] The verifier's "tracked shells trapped in the code from t = 122.2" (R < 2 M with M of the exact shell)
  is not a trapped surface of the slice: at t = 130 no round sphere at r 0.005-0.5 is trapped.
- FP4 REFUTED for P0L6: with 4000 flow iterations the v08 rule FINDS the horizon at t = 140, from 0.15 after 3444
  iterations (area mass 6.309, mean radius 0.1042) and from 0.103 after 915 (6.298, 0.1037); the tight rule 1e-9 ends at
  its cap on the same surface (6.303, 0.104, integral -0.0017). Against the line's marginal sphere (6.28 at 0.103,
  outcome D2): +0.3 to +0.5 per cent in mass. Area mass 6.3 is above the largest tracked trapped shell's 3.47. So
  condition (b) is MET for P0L6 at t = 140 by a setting the deck can carry (flow_iterations_0 = 4000 with polishing):
  the card run's failure was the iteration cap of 400, not a stall of the flow. From 0.012 the flow runs through the
  centre (reason 4): a start inside the trapped band's inner edge (0.02-0.03) does not work.
- FP5 HOLDS: S1L has trapped round spheres: integral negative for r 0.05-0.12 at t = 210 (-17, -54, -14) and 0.03-0.16
  at t = 220 (-19, -30, -84, -43, -2.2), positive at 0.2 and beyond. But every S1L search fails (reason 6) also with
  4000 iterations: from 0.1 the flow ends at r 0.134 (t = 210, m 9.77, integral -3.1) and 0.159 (t = 220, m 10.66,
  -3.9), from 0.2 at 0.145 / 0.163 (+4.8 / +1.7), from 0.6 at 0.18 / 0.19; the tight rule 1e-9 ends at 0.153 / 0.167.
  The flows close in on a surface near mean radius 0.15-0.17 (m ~ 10-11) from both sides without meeting the mass
  rule in 4000 iterations. Condition (b) is NOT met for S1L.
- For S1L's prediction S2 of card job 2 ("an apparent horizon is found between 10 and 22 t_H"): t = 210 is 21.5 t_H
  (t_H = 9.78 on this deck's clock, 220 = 22.5 t_H): a trapped round sphere exists at 21.5 t_H, so a horizon has formed
  by then, but none is FOUND; S2 as written stays refuted (gate review G1).

### FPb, predictions before the second probe (15:45 PST)

Run FPb (same script, sets S1Lscan, S1Llong, P0L6scan; 2 jobs x 2 threads, beside C3-F on one core):
- FP6 S1L's first trapped round sphere appears in (190, 210]: no negative expansion integral at r 0.02-0.3 on the
  restart files at t = 150, 170, 180, 190; negative somewhere at 200 or only at 210. Basis: the trapped band widens
  from 0.38 dex at 210 to 0.73 dex at 220, so it opened some 5-10 time units before 210 [JUDGEMENT, linear
  extrapolation]. Refuted if negative at 190 or earlier.
- FP7 A search of 12000 iterations from 0.16 at t = 220 converges (found) at mean radius 0.15-0.19 with area mass
  10.5-11.5. Refuted if reason 6 again: then the flow on S1L's slice does not converge (core's item, with this file as
  reproducer).
- FP8 P0L6 at t = 120.0 (just before the tracked 'trapped in the code' time 122.2): no round sphere trapped at r
  0.01-0.13. Refuted if negative anywhere.

### Corrections and judgements left open (batch 31, from the gate review C19 and VERIFIER.md section 4)

- A2X (ii) correction (second verifier, finding 1): the particle snapshots of S1L and S1L-h carry each particle's proper
  time (72 bytes a particle; nrpic_io.cpp 1115-1117, read by the verifier), so the dust clock of the first-crossing cell
  is in the files: S1L 5.993-6.002 t_H on the last uncrossed snapshot, 6.835-6.943 on the first crossed, i.e. the first
  crossing lies in (5.99, 6.94] t_H on the dust's own clock; S1L-h (13.68, 14.17] (verifier run
  A-20261126-223151-8310871 [number of the verifier, read by it from the snapshots; not recomputed here]). "Not
  decidable" in outcome A2X (ii) and "the particle files hold x, u_i, m only" (HANDOFF trap) were wrong; withdrawn.
- S1-S3 of S1L's card job 2 (2026-11-21 23:15Z), judged from the history and the status file
  (A-20261126-234332-ec02d47; fig_s1l_s123.png looked at: the smallest lapse falls through 0.3 at t = 137.7 and levels
  off at 0.11 from t ~ 190; E_max over the mean deposit passes 1e3 at t = 127.3, peaks at 1140 near t = 135 and falls
  to ~140 by t = 190):
  - S1 HOLDS: the relaxed lapse carried the run to t = 220 (22.5 t_H) without a guard stop.
  - S2 REFUTED as written: no apparent horizon was FOUND in 314 searches to t = 219.9. A trapped round sphere exists on
    the restart files at t = 190 (FPb), 210 and 220 (FP), and the v0.8 finder finds the horizon at t = 220 from 0.16
    (m 10.73, r 0.161); so a horizon formed before 19.4 t_H, inside S2's window, but the run's finder did not find it.
  - S3 HOLDS: the central lapse fell below 0.3 (t = 137.7) and E_max past 1e3 of the mean (t = 127.3) before any
    horizon was found, and before the first trapped round sphere on the restart files (t <= 190; dated by FPb).

### Outcome FPb (run A-20261126-234232-84f3e98, completed, 8 dumps; figure redrawn with one colour per dump in A-20261126-234818-3c83420 after the first drew four dumps in black; replot attempt A-20261126-234811-9e42dae failed on a required --exe, kept; FPb/fig_finder_probe_box.png looked at) - 15:51 PST

- FP6 REFUTED (narrowly): S1L's first trapped round sphere appears in (180, 190], not (190, 210]. Smallest expansion
  integral of the round spheres r 0.02-0.3: t = 150 +81 (r 0.02), 170 +14.6 (0.08), 180 +0.62 (0.08, marginal), 190
  -16.3 (0.08; negative at 0.05 and 0.08), 198.7 -28.2, 200 -30.5. In units of t_H = 9.78: first trapped round sphere
  in (18.4, 19.4] t_H. A non-round trapped surface may exist earlier: the round-sphere test is sufficient, not necessary.
- FP7 HOLDS: from 0.16 at t = 220 the v0.8 rule with a cap of 12000 converges after 1927 iterations, area mass 10.73,
  mean radius 0.161, expansion integral -0.63 (inside the predicted 0.15-0.19 and 10.5-11.5). The S1L horizon is found
  given a start radius near it; from 0.1, 0.2, 0.6 with 4000 iterations it was not (FP5).
- FP8 HOLDS: P0L6 at t = 120.0 has no trapped round sphere (integral +33 to +134 at r 0.01-0.13): with FP3 (t = 130
  none, t = 140 trapped from 0.03 to 0.10) the first trapped sphere of P0L6 lies in (130, 140], as the line said (136).
Condition (b) of decision 0047 after FP and FPb: P0L6 found at t = 140 from the deck's start radius with 4000
iterations (3444 used); S1L found at t = 220 only from a start radius near the surface; no false acceptance in 82 +
57 searches; the false acceptance of the card run at t = 118.1 untested (no restart file). Request to core updated
(outbox, batch 31).

## 2026-11-27 16:39 PST (lead of batch 34): conditions (c) and (d) of decision 0047, predictions before any run

State read this session: core's answer `finder-box-and-level-faces` (core/faces-finder, 2026-11-28 00:13Z): the
finder's default flow (`flow = standard`) moves the surface by a step that scales as 1/m^2, so the box horizons (m
6.3, 10.7) need thousands of iterations; with `flow = shear` (in every release) core-v0.8 finds S1L t = 220 from 0.6,
0.2, 0.1, 0.03, 1.5 in 125-139 iterations (m 10.73958, r 0.16196) and P0L6 t = 140 (m 6.30324), and nothing at
P0L6 t = 130 [core's VERIFIED; retested here under FD below]. Our batch-31 masses of the standard flow carry ~1e-3.

### (c) A2Q: S1L at a quarter of the amplitude, the run that can refute the named cause

Named cause [JUDGEMENT, the candidate of A2X/A2H]: the nonlinear relation between the curvature perturbation and the
density in the data (the physical first-axis eigenvalue lower than the coordinate one by a factor that is first order
in zeta at the peak), so that the GR crossing lags the Newtonian one by a factor in a with ln(lag_a) = c zeta_peak.
Calibration [VERIFIED as arithmetic on judged outcomes]: S1L (zeta_max 0.296) lag_a 1.37-1.59 against Newton at 128^3
(c = 1.06-1.57); A2H (zeta_max 0.148) lag_a 1.24 (c = 1.45). Versions of the factor for orientation: the data's
psi^4 (c ~ 1.15 at small zeta) and the gradient-expansion e^(-2 zeta) (c = 2).
Member S1L-q: `make_peak_ic.py --mu 0.075 --e 0.2 --eps-i 1 --n 64 --nfilter 2 --compensate` (S_mu0.3's command with mu
quartered), deck peak_leak.athinput unchanged except snapshots every 5 and a restart file every 30, to t = 410
(41.9 t_H); card build of release core-v0.8. Scalings [BACKGROUND: EdS self-similarity in lambda a, used for A2H and
held there]: lambda_z quartered, a_sc x 4, t x 8: Newton at 128^3 8 x 3.62 = 29.0 t_H (8 x (3.59-3.73) = 28.7-29.8),
first-order Zel'dovich 8 x 4.35 = 34.8 t_H (note: Zel'dovich runs behind second-order Newton).
- D-q: the solve converges (residual <= 1e-10), zeta_max 0.074 +- 0.002, delta_N_max 0.0294 (a quarter of 0.1176 within
  2 per cent), jacobian_min ~0.97, alpha_min ~0.95. Refuted otherwise; then nothing is queued.
- SM-q (processor build v0.8, 4 cycles): starts, reads 262144 particles, finite fields, no guard stop, first step
  larger than S1L-h's 2.83e-3 (shallower peak: light speed alpha psi^-2 larger), status file "not found". Refuted
  otherwise; then nothing is queued.
- A2Q [JUDGEMENT]: S1L-q first crosses along z at the centre (sign of det(dx/dq), a2_invariant.py; axis by
  a2_crossing.py), with the crossing bracket inside [32.0, 35.5] t_H (c = 1.06-1.57 gives lag_a 1.08-1.12, lag_t
  1.12-1.19, on 28.7-29.8), no horizon found, central lapse above 0.85 at the crossing.
  Refuted toward an amplitude-independent lag (S1L-h's 1.38 in t kept: 40.0 t_H) if the bracket lies entirely above
  37.5 t_H; refuted toward a lag that falls faster than first order if it lies entirely below 30.5 t_H; the
  gradient-expansion version (c = 2: 36.2 t_H) is refuted if the bracket lies entirely below 35.5; undecided in the
  gaps. What a hold does NOT separate (written now): the nonlinear zeta-delta relation from a relativistic (aH/k)^2
  correction, which in an EdS box scales the same way (at fixed mu the crossing epoch in a/a_H is fixed, so
  (aH/k)^2 at the crossing is ~ 2 mu (1 + 3e)/15, first order in the amplitude too); nor physics from a numerical
  error that is itself first order in zeta. The run can refute the first-order class and the c = 2 version; it can
  name the coefficient c at small zeta, not the mechanism. The Newtonian scaling by 8 is a premise (BACKGROUND) that
  a Newtonian quarter control (N-z128 at mu = 0.075, processors) would test; not run this session.
  Cost [JUDGEMENT from S1L-h: 1.18 card-hours to t = 220 on the same mesh]: ~2.2 card-hours to t = 410, chain of
  three segments, cap 2.6.

### (d) S1L-F: the triaxial phase-1 run with the new finder lines, to a found horizon, bound read at detection

Member S1L-F: S1L's data (S_mu0.3 of A-emd-pbh-20261115-155802-9a6596f), deck `inputs/peak_leak_f.athinput` = peak_leak
with the finder lines of decision 0047 item 6 and of core's answer: `flow = shear`, `flow_iterations_0 = 4000`,
`polish_iterations_0 = 100`, `mass_tol_0 = 1e-5`, `diagnostics = true`, `initial_radius_0 = 0.16` (the outermost
trapped round sphere of the FPb scan at t = 220), `start_time_0 = 150`; region norms with region_horizon = 0 (the
SCOPE section-3 ratio inside/outside the found horizon in `peak.region.hst`); to t = 205; card build core-v0.8.
- F1: the first row "found" of peak.horizon_status_0.txt lies at t in (178, 195] (S1L's first trapped round sphere in
  (180, 190], FPb), with area mass between 5 and 10.74 and mean radius between 0.08 and 0.17; every later search to
  t = 205 is found (no stall), masses non-decreasing within 1e-3. Refuted by no row found to t = 205, a first found
  row before 178 (an acceptance where no round sphere was trapped would be a false acceptance), or a stall.
- F2: at the first detection the SCOPE section-3 ratio outside the horizon (region.hst, ||H|| / ||16 pi E|| outside
  the horizon) is ABOVE 0.1 (the floor of condition (a) is not cured in the box either; S1L's own region ratio at
  t = 190-220 is read from its region.hst before this run starts, as a check of the premise). Refuted (good news) if below 0.1.
- F3: the evolution repeats S1L to the card's round-off level in the history (alpha_min at t = 100 within 1e-6
  relative of S1L's): v0.8 changes nothing on this set without new options. Refuted otherwise.
  Cost: ~1.1 card-hours (S1L-h's rate), cap 1.6.
Together 2.2 + 1.1 = 3.3 card-hours expected, caps 4.2, within the six of this session.

### (b) FD: the new deck's finder lines on the batch-31 restart files, prediction before the run (16:40 PST)

Deck lines under test (`inputs/peak_leak_f.athinput`): flow_iterations 4000, polish 100, mass_tol 1e-5, diagnostics,
start radius from the round-sphere scan, plus `flow = shear` (core's answer). Probe: finder_probe_box.py sets FD_S1L
and FD_P0L6 with `--flow shear` (new option; one cycle from each restart file, v0.8 threaded processor build),
starts at the scan radius and at far radii (S1L 0.16, 0.6, 0.1; P0L6 0.103, 0.15, 0.6), plus three round spheres.
Files: S1L rst 15, 16, 19 (t = 180, 190, 220); P0L6 rst 16, 17 (t = 130, 140).
- FD1: S1L t = 220 found from all three starts, each in < 400 flow iterations, area masses equal within 1e-6 and
  within 1e-4 of core's 10.73958, mean radius 0.162 +- 0.001. t = 190 (first trapped round sphere in (180, 190],
  FPb): found from all three, mass below 10.74. t = 180: not found from any start [JUDGEMENT: no round sphere is
  trapped there; a non-round trapped surface is not excluded by FPb, so a find at 180 with mean radius < 0.2 would
  not by itself be false: it is read against the sphere probes].
- FD2: P0L6 t = 140 found from all three, mass 6.3032 +- 1e-4, mean radius 0.104 +- 0.001; t = 130 not found
  from any start, and no acceptance with mean radius > 0.3 (the class of the t = 118.1 false acceptance).
Refuted by any "not found" where found is predicted, a found row at P0L6 t = 130, masses of one dump differing
by more than 1e-6 between starts, or more than 400 iterations. The false acceptance at t = 118.1 stays untested
(no restart file; core's trapped_tol needs the faces-finder build).

### Outcome D-q (run A-20261128-003940-60a3521, completed, 78 s; id.json read)

Solve converged (17 outer iterations; Hamiltonian residual 3.0e-12, momentum 3.7e-12), zeta_max 0.0741, delta_N_max
0.02939 (0.250 of mu = 0.3's 0.1176), jacobian_min 0.970, alpha_min 0.955, masses 0.989-1.226 of the mean. D-q HOLDS
on every clause. Change of the solve c = 0.052 (it was 0.014 at mu = 0.15 and 0.137 at 0.3: not monotonic; recorded,
not predicted). The smoke tests SM-q and SM-F follow (script scripts/smoke_b34.sh; SM-F: the finder lines of
peak_leak_f parse and a search with flow = shear runs, status file written, finite fields over 4 cycles).

### Outcome FD (run A-20261128-004123-bc1fcf8, completed, 5 restart files, 30 probes; fig_finder_probe_box.png looked at) - 16:48 PST

File mapping corrected: S1L rst 15, 16, 19 hold t = 190.0, 198.7, 220.0 (not 180, 190, 220 as written in FD1); no
file at t = 180 was probed, so FD1's t = 180 clause is UNTESTED.
- S1L t = 220: found from 0.16, 0.6 and 0.1 after 119, 127, 129 flow iterations; area mass 10.73958040610838 from
  all three (equal to 1e-14; core's 10.73958041), mean radius 0.161959, smallest 0.156468, expansion integral
  -1.9e-5. HOLDS.
- S1L t = 198.7: found from all three (119-136 it.), m 8.336185, mean radius 0.1004. t = 190.0: found from all three
  (123-130 it.), m 7.605602, mean radius 0.0912, smallest 0.0886. The round spheres 0.12, 0.16, 0.2 are not trapped
  at 190 and 198.7 (positive expansion integral): the found surfaces lie inside 0.12. The t = 190 clause HOLDS
  (found, mass below 10.74). The horizon of S1L therefore exists by t = 190.0 (19.4 t_H), with area mass 7.61,
  growing to 8.34 (198.7) and 10.74 (220).
- P0L6 t = 140: found from 0.103, 0.15 and 0.6 (125-141 it.), m 6.303242134205 from all three (core's 6.30324213),
  mean radius 0.103986. HOLDS. P0L6 t = 130: not found from any start, each search ended after 14-18 iterations with
  "mean radius negative" (reason 4), no acceptance at any radius; spheres 0.09-0.12 untrapped. HOLDS.
FD HOLDS on every clause that was tested: the new deck lines with flow = shear find the trapped surface on the
restart files of the periodic chain and of the triaxial run from the scan radius and from far starts, with masses
equal to 1e-14 between starts, in < 150 iterations, and accept nothing at P0L6 t = 130. With the standard flow
(batch 31) the same deck needed 1927-3444 iterations and a start near the surface. So condition (b) is met on the
existing restart files EXCEPT the false acceptance at t = 118.1, which has no restart file (core's trapped_tol on the
faces-finder build refuses that class on core's reproducer; not run by this track). The 4000-iteration cap of
decision 0047 item 6 is not needed with flow = shear; it is kept in peak_leak_f as a cap.
Figure note: the x-axis labels of the left panel overlap at 9e-2 and 1e-1 (cosmetic).

### Outcomes SM-q and SM-F (runs A-20261128-004246-89d4d0b and A-20261128-004246-1c854c6, completed, 4 cycles each on one core) - 16:52 PST

- SM-F: deck peak_leak_f with S1L's data on the v0.8 processor build: 262144 particles read, four cycles to t = 0.0131
  with finite fields and no guard stop; first step 3.364e-3 (S1L's); the finder searched at cycles 0 and 2 with
  `flow = shear` and `polish_iterations_0` accepted (the only unused-parameter warning is max_nmb_per_rank, as in every
  run of this deck), status "not found, mean radius negative" as it must be at t = 0. SM-F HOLDS.
- SM-q: deck peak_leak with the quarter data: four cycles to t = 0.0103, finite, no guard stop, status file written.
  The step clause is REFUTED: first step 2.623e-3, SMALLER than S1L-h's 2.83e-3, not larger. The three amplitudes give
  3.364e-3 (mu 0.3), 2.83e-3 (0.15), 2.62e-3 (0.075): the first step FALLS with the amplitude, so the batch-24 reading
  (light speed alpha psi^-2 at the peak) was wrong in direction; not explained here. The code prints at start-up that
  cfl x dx = 0.00977 exceeds the rk4 bound 0.00955 of the lapse sector (2 per cent) "when the other limits release
  it"; S1L, S1L-h and P0L6 ran this deck for 22,000-58,000 cycles without a guard stop, so the deck is kept unchanged
  for comparability with S1L-h (adding dt_gauge would change the step of the member against which A2Q is judged).
  Decision on the queue rule written at 16:39 ("refuted otherwise; then nothing is queued"): that rule was meant for
  the health of the run; the step clause was a prediction about start-up only, and its failure does not bear on the
  health of the run. I queue S1L-q and say so here; the refuted clause stays on record.

## 2026-11-27 23:45 PST (lead of batch 40): outcome S1L-F (q0090, run A-20261128-012211-c9cedc1)

Queue entry q0090 done with its jobs completed: chain STATUS DONE (tlim 205, cycle 21258) after nine segments, eight
of them cut by SIGTERM and continued from the restart file each wrote (exit 143); closed with nrpic-run finish (827
files checksummed, 1.063 card-hours). Reader f_read.py, registered: A-20261128-073739-d0bfd67 (first pass; it compared
S1L rows of a superseded chain segment and is kept on record) and A-20261128-073831-fce5805 (continued segments
resolved: later rows of a repeated time win); fig_s1l_finder.png of the second looked at.
- F1 REFUTED in two of its clauses. The first found row is at t = 169.28 (17.3 t_H), before the window (178, 195]:
  area mass 5.828, mean radius 0.0673 (outside the predicted 0.08-0.17), 188 flow iterations, expansion integral
  -2.6e-5. After it 57 searches to t = 205: 51 found, 6 stopped at the 4000-iteration cap (t = 169.9, 170.5, 171.2,
  171.8, 175.5, 186.2) - the "no stall" clause is refuted too. Masses of found rows are non-decreasing (holds):
  5.83 at 169.3, 7.59-7.64 at 189.9-190.5, 9.12 at 204.9; mean radius 0.067 -> 0.117.
  Is the early find a false acceptance? [JUDGEMENT, not verified] Probably not: the mass and the radius continue
  smoothly from 169.3 through the 51 found rows into the restart-file probes of S1L (FD, found from three starts:
  7.6056 at 190.0 against 7.5975 interpolated here, 1.1e-3, the size of the card-to-card difference below); the
  class of the t = 118.1 false acceptance had mean radius > 0.3. The premise of the window was FPb's scan of ROUND
  spheres, which cannot see a trapped surface smaller than its smallest sphere; FD found the t = 190 surface inside
  0.12 with every round sphere 0.12-0.2 untrapped. No restart file between 169 and 178 was probed, so the find at
  169.3 has no second check. The horizon of S1L thus exists from t = 169.3 at the latest in this run.
- F2 HOLDS (the bound fails, as predicted): at the first region row after detection (t = 169.59, horizon radius
  0.067) the SCOPE section-3 ratio outside the found horizon is 0.514 (inside 0.168; outside r = 0.6 0.331; whole box
  0.294). It stays 0.5-0.6 to t = 205. Condition (d) - one triaxial run to a found horizon WITH the bound - is NOT met:
  the horizon is found, the bound is missed by a factor 5. The ratio outside r = 0.6 equals S1L's within 0.2 per cent
  at t = 170-200 (0.332/0.332, 0.388/0.388, 0.425/0.425, 0.462/0.462): the new deck lines do not change it.
- F3 REFUTED: alpha_min at t = 100 differs from S1L's by 2.3e-3 relative (largest 8e-3 over 0-205), not 1e-6.
  Panel (c): the two runs agree to 1e-16-1e-11 up to t = 50 and the departure jumps to ~1e-3 in one step AT t = 50,
  the time of S1L's restart file rst/peak.00001.rst from which S1L's chain (v0.6 card build) was continued after its
  segment 3 (which itself had run on to t = 66.25; batch 11 entry). Against that superseded uninterrupted segment the
  first pass shows agreement to 1e-11 up to t = 66. Reading [JUDGEMENT; a run that could refute it follows, RX]: the
  continuation of S1L from its restart file at t = 50 did not repeat the uninterrupted evolution (alpha_min off by
  ~1e-3 at once, int_E only 8e-7 at t = 100), so a state of this deck is not fully restored from a restart file on
  that build, or the card deposit after the restart differs at that level. Not a property of v0.8 or of the new deck
  lines (agreement to 1e-11 before t = 50). Bearing: every card chain of this track was continued from restart files.

### Prediction RX before its runs (23:47 PST): is a continued run of the box deck exact on processors?

Test: deck peak_leak.athinput with S1L's data on the processor builds of core-v0.6 and core-v0.8 (byte-reproducible),
one core each: (A) 24 cycles straight; (B) 12 cycles writing a restart file, then continued with -r to cycle 24.
Compare nrpic.hst and z4c.user.hst rows of cycles 13-24 (alpha_min, int_E, H-norm2).
- RX [JUDGEMENT]: on both builds B repeats A to the last digit printed in every column of every row 13-24 (restarts
  are exact for periodic set-ups, CLAUDE.md). Refuted if any column of a row after the restart differs beyond 1e-14
  relative: then a state is not restored, the S1L step at t = 50 has a candidate cause in the code, and core is asked.
  A hold leaves the card deposit after a restart (atomics) as the candidate, which this test cannot reach.

### RX, first attempt stopped (23:50 PST): A-20261128-074045-15a6f1e killed by me after 2 cycles (60 s per cycle on one
core: 24 + 12 cycles on two builds would take 70 min). Closed as failed (exit -15), kept on record. RX is rerun with
8 cycles straight against 4 cycles continued from the restart file of cycle 4; the prediction stands unchanged for
rows 5-8.

### Outcome RX (run A-20261128-074500-daf8285 completed, one core, 8 + 4 cycles on each of v0.6 and v0.8; reader A-20261128-082812-53d2583; fig_rx.png looked at) - 00:29 PST

Continued run (from the restart file written after cycle 4) against the straight run, nrpic.hst rows of cycles 6-8:
largest relative difference 2.5e-15 (E_max; time 5.4e-16, alpha_min <= 2.3e-16, int_E 0), on both builds alike; the 14
columns that are themselves round-off (momentum sums |x| < 1e-12, judged by absolute difference after the v0.6 data
were seen: their relative differences are O(1) by construction) differ by <= 1e-15. Not bit-identical (the "last
digit" wording fails), within the 1e-14 refutation threshold: RX HOLDS as a bound. So on processors a continued run
of the box deck repeats the straight one at round-off, at an early state (t ~ 0.02). The step of ~1e-3 in S1L's history
at its restart point t = 50 is NOT explained by this test; what it leaves: the card path (deposit order, restart on
the card build) or a state that matters only later in the collapse. The test that can decide it, written now: the same
comparison on processors from S1L's own restart file at t = 50 (rst/peak.00001.rst of A-20261123-025907-97bab8d),
8 straight against 4 + 4 cycles (about 15 min on one core); and the card question goes to core.

## 2026-11-28 08:14 PST (lead of batch 41): outcome A2Q (q0089, run A-20261128-011607-3e2d530)

Queue entry q0089 done with its jobs completed: chain STATUS DONE at tlim 410 (cycle 42335) after 19 jobs; closed with
nrpic-run finish (1674 files, 2.25 card-hours against the 2.2 estimated, cap 2.6). Readers (registered):
a2_invariant.py A-20261128-160444-e6c646e, a2_crossing.py A-20261128-160447-c41d66a, a2_probe_check.py
A-20261128-160446-6c171f3; fig_a2x.png, fig_a2_crossing.png, fig_a2_probe.png looked at.
- Shift-invariant measure: min det(dx/dq) > 0 at t = 340.008 (34.77 t_H; min J 8.2e-4) and <= 0 at t = 345.008
  (35.28 t_H; -1.05e-3), first-crossing cell at the origin. Axis: z crosses first, bracket (34.77, 35.28] t_H,
  interpolated 34.99; x and y do not cross by t = 410. The central particle stays at rest at the probe (|u| <= 1.7e-12,
  offset 1.7e-3); proper time of the probe at the crossing 34.78 t_H. Finder: 592 searches, none found. alpha_min at
  the crossing 0.964.
- A2Q HOLDS on every clause: first crossing along z at the centre, bracket inside [32.0, 35.5], no horizon, lapse above
  0.85. The refutations written before the run: amplitude-independent lag (bracket above 37.5) did not occur; a lag
  falling faster than first order (below 30.5) did not occur; the gradient-expansion version c = 2 (36.2 t_H) is
  REFUTED (the bracket lies entirely below 35.5).
- Coefficient [arithmetic on judged outcomes; the Newtonian quarter-amplitude crossing is the scaled 28.7-29.8 t_H, a
  premise (BACKGROUND, EdS self-similarity), not a run]: lag_t = 34.99/29.0 = 1.21 (1.17-1.23 over the bracket and
  the Newtonian range), lag_a = 1.13 (1.11-1.15), c = ln(lag_a)/zeta_max = 1.69 (1.45-1.78; zeta_max 0.0741, D-q).
  Across a factor 4 in amplitude: c = 1.06-1.57 (S1L, zeta 0.296), 1.45 (S1L-h, 0.148), 1.45-1.78 (S1L-q, 0.074). A
  linear fit of ln(lag_a) through the half and quarter members leaves an amplitude-independent part of ~0.02-0.03 in
  ln a, inside the spread of the Newtonian reference. The lag is first order in the amplitude with c ~ 1.5 at small
  zeta; the e^(-2 zeta) version is excluded (written before). The data's psi^4 version (c ~ 1.15) gives 32.6-33.9
  t_H by the same arithmetic, below the bracket: disfavoured too, but no refutation was written for it beforehand
  [JUDGEMENT]; c lies between the two versions of the factor that were named.
- What it names (condition (c) of decision 0047: the cause named within the first-order class): the lag of the triaxial
  crossing is an effect first order in the curvature perturbation, by a run that could have failed toward an
  amplitude-independent delay and toward a faster fall, and did not. NOT separated (written before the run and still
  true): the nonlinear zeta-delta relation of the data from a relativistic (aH/k)^2 correction of the same order, and
  from a numerical error that is itself first order in zeta. The Newtonian quarter control (N-z128 at mu = 0.075,
  processors, ~2 h on one core) would turn the scaled Newtonian premise into a measurement; not run this session.

## 2026-11-28 08:22 PST (lead of batch 41): DR, does the box violation of condition (d) fall with the mesh? Prediction before any reading

Pair on existing files (no new run): P0L (A-20261122-235305-4ea0aa5, four static levels, finest dx 0.0195) and P0L6
(A-20261125-044641-7d5bd16, six levels, finest dx 0.0049): the same spherical data (mu = 0.3), the same particles,
deck and build (v0.6, cfl 0.5), region norms every 32 cycles (spheres 0.6 and 2.449). Only rows written before
either run's finder held a horizon are compared; repeated time ranges of continued chains resolved (later rows win).
Note written now: the pair is at FIXED PARTICLE NUMBER, not at fixed particles per cell (the finer levels hold 16 and
64 times fewer particles per cell), so a deposit-noise floor would grow, not fall, from P0L to P0L6.
Reader: new registered script scripts/box_region_pair.py (whole-box ratio ||H||/||16 pi E|| and its parts r < 0.6,
0.6-2.449, outside 2.449, each normalised by the whole-box E, at common times).
- DR [JUDGEMENT]: at t = 50, 100 and 130 the whole-box ratio and the part r < 0.6 of P0L6 are within a factor 1.5 of
  P0L's (the violation in the collapsing matter is not the truncation error of the mesh at the peak; with the same
  particles, two more levels do not lower it). Refuted toward a mesh cause if P0L6's part r < 0.6 is at least 2 times
  lower than P0L's at t = 100 and 130 (then a member of S1L with more levels is the route to (d)); refuted toward a
  sampling cause if it is at least 2 times HIGHER (deposit noise per cell; then more particles, not more levels).

### Outcome DR (reader A-20261128-161728-cabd2c5, box_region_pair.py; fig_box_region_pair.png looked at) - 08:26 PST

Whole-box ratio and parts (normalised by the whole-box E), P0L (four levels) / P0L6 (six levels), rows without a held
horizon, nearest rows to the named times:
- t = 50: total 0.038 / 0.053 (ratio 0.71), r < 0.6 0.033 / 0.036 (0.93), 0.6-2.45 0.016 / 0.038, outside 2.45 0.007 / 0.007.
- t = 100: total 0.144 / 0.156 (0.92), r < 0.6 0.143 / 0.152 (0.94), middle 0.021 / 0.037, outside 0.005 / 0.008.
- t = 130: total 0.592 / 0.338 (1.75), r < 0.6 0.590 / 0.336 (1.75), middle 0.045 / 0.033, outside 0.008 / 0.005.
DR HOLDS at t = 50 and 100 (within 1.5 in total and in r < 0.6) and FAILS its 1.5 clause at t = 130 (P0L6 1.75 times
lower), without reaching either refutation written (2 times lower at 100 AND 130; 2 times higher). In both runs the
whole-box ratio passes 0.1 at t ~ 75-80, long before the horizon (P0L6: t = 140), and the violation sits in r < 0.6.
The P0L6 history carries spikes to ~2 at t = 118-133 (whole box, rows without a held horizon), so the value at a
single time near 130 depends on the row picked [seen in the figure; not predicted].
Reading [JUDGEMENT]: two more levels at the same particles do not remove the box violation; up to t = 100 it does not
move at all, near collapse it falls by less than 2. The violation of condition (d) is therefore not mainly the
truncation error of the mesh at the peak; what the pair cannot separate is the sampling (fixed particle number: the
finer cells hold fewer particles) and the gauge. Next test of (d), written for the next session: the sampling leg
at fixed mesh (P0L's deck with 8 times the particles, processors to t ~ 50 or a card member to 100), prediction first.

## 2026-11-28 22:05 PST (lead of batch 44): restart audit (0054 item 2, 0055 item 3) and condition (c) on paper

### Restart audit (runs A-20261129-060054-fa94406; the first attempt A-20261129-060027-bf7d4b3 read dt as the restart time - RegionIndcs holds 19 ints, not 20 - kept on record; fig_restart_audit.png looked at)

No prediction was written before this reader ran (it audits records; it tests nothing). Found before it ran, from
the decks: the periodic decks set deposit_adaptive = true; the threshold_ball decks never set it (default false,
particles/nrpic.cpp line 107). Outcome [VERIFIED from the chains' events.log and the restart-file headers]:
| chain | build | continued from t = | gate results read at | rests on a continuation? |
|---|---|---|---|---|
| P0L A-20261122-235305-4ea0aa5 | v0.6 | none (one segment to 140) | DR at 100, 130 | no |
| S1L A-20261123-025907-97bab8d | v0.6 | 0, 0, 50, 198.7 | A2 crossing ~60-70; FD restart files 190-220; G1 no horizon to 220 | yes (from t = 50) |
| P0L6 A-20261125-044641-7d5bd16 | v0.6 | 10, 20, 30, 60.7, 91.6, 120.1, 130 | DR at 100, 130 | yes |
| S1L-h A-20261126-125306-0653547 | v0.7 | 160.3 | A2H crossing (135.0, 140.0] | NO: crossing before the only continuation |
| S1L-q A-20261128-011607-3e2d530 | v0.8 | 18 times from 0.046 | A2Q crossing (340, 345] | yes |
| S1L-F A-20261128-012211-c9cedc1 | v0.8 | 0.35, 7.9, 8.7, 10.6, 125.2, 197.1 (x3) | (b) detection 169.28; (d) ratio 0.514 to 205 | yes |
Gate items: (a) not affected (ball decks: no deposit_adaptive; RT2a-A/B continued but exact up to Z4c round-off).
(b) affected: S1L-F and the FD/FP probes on S1L's restart files. (c) A2 (S1L) and A2Q affected; A2H not. (d) S1L-F
affected; DR half affected (P0L6). The size [core's test, decision 0055 item 1]: 22 per cent in the largest deposit
right after a continuation, 1e-3 in the smallest lapse later; the crossing brackets are 3-8 per cent wide, so the
expected change is below the bracket width [JUDGEMENT] - but under 0055 item 3 none of these is a gate result until
rerun. Reruns planned for core-v0.10 (not queued: the candidate's card build is untested, q0115):
- RR1 S1L-F (deck peak_leak_f, mu = 0.3) to t = 205: (b) and (d). v0.8 cost 1.06 card-hours. Prediction: first
  persistent find within 1 t of 169.28; ratio outside the horizon at detection within 10 per cent of 0.514.
- RR2 S1L-q to t = 350: A2Q. v0.8 cost 2.25 card-hours (410). Prediction: crossing bracket (34.77, 35.28] t_H again
  (same snapshot pair) or one snapshot later at most.
- RR3 S1L to t = 75: A2's crossing. ~0.5 card-hours. Prediction: crossing within the bracket of the v0.6 run.
- P0L6 (4.9 card-hours) is not rerun for DR unless (d)'s argument needs it; the (d) leg is new runs on v0.10 anyway.
Total ~3.8 card-hours, one entry each at priority 2 once core-v0.10 is on main.

### Condition (c): the orchestrator's candidate (decision 0052 item 2), on paper before any run

[VERIFIED as arithmetic] Definitions in this journal: c = ln(lag_a)/zeta_max with lag_a the ratio of the background
scale factors at the GR and the (scaled) Newtonian first crossings; the lag in time is lag_t = lag_a^(3/2) (a ~ t^(2/3);
A2H: 1.38 in time = 1.24 in a). Measured: c = 1.45 at zeta 0.148 (A2H), 1.45-1.78 at 0.074 (A2Q), 1.06-1.57 at 0.296.
1. The candidate's derivation (t_coll ~ a^(3/2); local scale factor a e^zeta; reference early by exp(3 zeta/2))
   gives the exponent 3/2 for the lag in TIME. In the track's c (lag in a) that is c = 1. A2H, the one result the
   restart defect does not touch, measures lag_t in (13.85/10.2, 14.36/10.2] = (1.358, 1.408]; the candidate gives
   exp(1.5 x 0.148) = 1.248 (crossing at 12.73 t_H, below the bracket). As derived, the candidate is REFUTED by an
   existing measurement (premise: the scaled Newtonian reference 10.2 t_H, exact for a pure growing mode in an
   Einstein-de Sitter background, not yet measured at that amplitude). Read instead as the exponent of a (c = 3/2),
   it fits all three measurements (A2H: lag_a 1.249, crossing 14.23 t_H inside the bracket), but then t ~ a^(3/2)
   does not derive it; it is a fit, not a cause.
2. The run the candidate proposes (a constant added to zeta at fixed tidal field) cannot test it in this pipeline:
   make_peak_ic.py builds the data from zeta only through psi_N = -(3/5) zeta and delta_N = -(2/5) lap zeta (lines
   119-121) and the torus constraint solve, so a constant in zeta gives byte-identical particles and metric. In GR
   generally, a constant zeta0 at fixed physical tidal field is the coordinate rescaling x' = e^zeta0 x: the same
   peak in a box larger by e^zeta0. The crossing on the dust's clock can move only through the periodic images.
   The equivalent run is therefore a box-size leg (the same peak, box 1.22 L for zeta0 = 0.2): the candidate says
   the crossing moves by exp(0.3) = 1.35 in time; invariance says by the image effect only, which a Newtonian pair
   in the two boxes measures. That run refutes the candidate; it names no cause.
3. A run that can name the cause within the class (written now, run next session on processors, no card): the
   Newtonian quarter control from the SAME particle state as S1L-q, twice: N-q (coordinate positions and
   velocities, as the scaled premise assumes: replaces 28.7-29.8 t_H by a measurement) and N-q-psi (positions mapped
   to proper distance on the t = 0 slice with the data's own conformal factor, velocities scaled the same way).
   Predictions [JUDGEMENT]: N-q crosses in [28.7, 29.8] t_H (refuted outside: then the premise of every c is
   wrong); N-q-psi crosses later than N-q by exp(c_psi zeta_max) in a with c_psi in [1.0, 1.3] (the data's psi^4
   factor, ~1.15) and earlier than GR's (34.77, 35.28]. If N-q-psi falls inside GR's bracket, the lag is the map
   between coordinate and proper lengths in the data (a cause with its coefficient from psi); if it stays at N-q,
   the lag is dynamical. Neither run uses deposit_adaptive or a card.

## 2026-12-01 04:35 PST (lead of batch 46): reruns RR1-RR3 on release core-v0.10, predictions before queueing

Why: decision 0056 item 2 and 0055 item 3: (b), (d) and A2Q (and A2's crossing of S1L) rest on chains continued with
deposit_adaptive = true under v0.6 / v0.8, which did not repeat their uninterrupted evolution. Release core-v0.10 (tag
87da91ef) writes the deposit state into the restart file (block NRPDEP01), so a chain of it continues exactly
(coord/INTERFACES/deposit_restart.md). All three reruns use the card build /data/haiyangw/nrpic/.work/build_gpu_v10/src/athena
and the deck peak_leak_f.athinput (= peak_leak.athinput with the finder lines of batch 34: flow = shear, 4000 flow
iterations, polish 100, mass_tol 1e-5, diagnostics = true). Finder angular grid of all three (decision 0057 item 3):
ntheta = 16, lmax = 8 (deck lines, unchanged). Physics, mesh, particles and seed as in the runs they repeat.

- RR1 = S1L-F again (data S_mu0.3 of A-emd-pbh-20261115-155802-9a6596f), finder from t = 150, to t = 205, restart
  every 30. Predictions [JUDGEMENT]: (i) first found row in [168.28, 170.28] (169.28 in the v0.8 run); (ii) the
  section-3 ratio outside the found horizon at the first region row after detection in [0.46, 0.57] (0.514); (iii) area
  mass at the first find within 5 per cent of 5.828; (iv) offline repeat of the finder on the restart file at t = 180 on
  the grid ntheta = 32, lmax = 16 (processors, v0.10): area mass within 1 per cent of the ntheta 16 / lmax 8 value on
  the same file. Refuted: (i) outside the window (then (b) as judged in batch 40 does not stand on v0.10), (ii) outside
  [0.46, 0.57], (iv) a difference above 1 per cent (then every horizon mass of the track is quoted with the finer grid).
- RR2 = S1L-q again (data S_mu0.075 of A-20261128-003940-60a3521), finder from t = 40 (deck value; v0.8 run had the
  default flow), snapshots every 5, restart every 30, to t = 360 (36.8 t_H). Predictions: (i) first min det(dx/dq) <= 0
  at t = 345 (bracket (340, 345], 34.77-35.28 t_H, as in v0.8) or at 350 at the latest; (ii) along z at the centre;
  (iii) no horizon accepted to t = 360 (no false acceptance with the shear flow at quarter amplitude). Refuted: a
  crossing at or before 340 or after 350; any found row.
- RR3 = S1L again (data S_mu0.3), finder from t = 40, snapshots every 2.5 (v0.6 run: every 10), to t = 75.
  Predictions: (i) first min det(dx/dq) <= 0 in (60, 70] (the v0.6 bracket, 6.19-7.21 t_H), with the finer snapshots
  narrowing it to 2.5; (ii) no horizon accepted to t = 75. Refuted: a crossing at or before 60 or after 70; any found
  row (S1L-F found its first horizon at 169).
Expected effect of the fix on the crossings [JUDGEMENT]: below the bracket widths (core's test: 22 per cent in the
largest deposit right after a continuation, 1e-3 in the smallest lapse later; batch 44 entry). A move by a whole
snapshot interval would mean the continuation defect, not the physics, set the earlier brackets.
Cost (v0.8 measures): RR1 ~1.1, RR2 ~2.0 (to 360), RR3 ~0.5 card-hours; priority 2.

## 2026-12-01 04:49 PST (lead of batch 46): condition (c) - the spherical data-map coefficient (c_sph.py) and the Newtonian quarter control N-q128, predictions before the registered runs

Record first: scripts/c_sph.py was dry-run once in scratch/A-emd-pbh/tmp/csph_try before this entry (to debug it); its
numbers are therefore known to the writer and are NOT predictions. They are reported from the registered run below.
What c_sph.py computes (derivation: stage/G2/DERIVATION_C.md): the proper time from the initial slice to the crunch of
the central dust shell, which in spherical symmetry obeys the closed Friedmann equation in the dust's proper time in
GR (LTB) and in Newton alike, so that the GR/Newton lag of the central collapse is a property of the initial data
only: GR data of make_field.build (rho = rho_m (1 + delta_N - 2 Phi), K = -3H(1 - Phi), alpha = sqrt(1 + 2 Phi),
Zel'dovich velocity) against the Newtonian control of a2_newton_ic.py (equal masses, rho = rho_m/J).
Checks fixed before the registered run (these can fail): (i) the first-order coefficient from finite differences at
mu = 1e-4 equals the analytic (2/3)[(3/2)(18/25 + 27/50 + 4/25) - 3/5] = 1.020 to 1e-3; (ii) lag_a > 1 at every
amplitude (GR later). Not a test of the triaxial crossing: a proxy whose comparison with the measured c says how much
of the lag the data map explains.
N-q128 (scripts/a2_newton_q.sh; S1L-q's particles, Newton, 128^3 Fourier mesh as N-z128, release v0.10 processor
build, one core, to eta = 15, ~3-4 h in the background; output under scratch only):
- Prediction 22:05 (written 2026-11-28, stands as written): first crossing in [28.7, 29.8] t_H.
- Sharpened now [JUDGEMENT; from c_sph.py's dry run, the self-similarity of Zel'dovich initial data fails by
  -0.018 in ln a at a quarter of the S1L amplitude in the spherical proxy]: along z at the centre, in [29.0, 30.6] t_H.
  Refuted outside [28.0, 31.5] (then the scaled premise of every c is wrong by more than the spherical transient).
  If it crosses at 29.8, the quarter lag becomes lag_a = (34.99/29.8)^(2/3) = 1.113, c = 1.45 (from 1.69).

## 2026-12-01 04:52 PST (lead of batch 46): the spherical pair of condition (c) (P0X, N-P0), predictions before the run

Why: stage/G2/DERIVATION_C.md derives, for SPHERICAL data, that the GR/Newton lag of the central collapse is a property
of the initial data only, with first-order coefficient c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02 at
eps_i = 1 (c_sph.py, A-20261201-124915-6a23d9b; finite amplitude 0.67 at zeta 0.296). The measured triaxial c is
1.06-1.57 at the same amplitude. A spherical pair from existing GR outputs and one Newtonian processor run can refute
the spherical claim. scripts/p0_pair.sh: (1) the shift-invariant crossing of P0L (A-20261122-235305-4ea0aa5, spherical
mu = 0.3, v0.6, never continued: not touched by the restart defect) from its snapshots (every 10); (2) N-P0, the
Newtonian control of P0's own particles at 128^3 (as N-z128), release v0.10 processor build, one core, background.
Predictions [JUDGEMENT]:
- P0X: P0L's first det(dx/dq) <= 0 is at the centre in the snapshot bracket (50, 60] (the exact LTB of the code's own
  data, reference B of A-20261121-125808-7366ccd, crunches the innermost shell at dust proper time 56.83 from the
  slice). Refuted if J <= 0 at or before t = 50, or still > 0 at t = 70.
- N-P0: first crossing at the centre at t/t_H in [3.4, 4.2] (the spherical model's Zel'dovich data: 3.79). Refuted
  outside [3.0, 4.6].
- Spherical lag: c_sph,meas = ln[(t_P0X/t_N-P0)^(2/3)]/0.296, with t_P0X the bracket of P0X, lies in [0.4, 1.1]
  (the spherical model; GR data smoothed by the deposit cross later than the unsmoothed model, the Newtonian control
  at 128^3 too). Refuted toward an isotropic remainder if the whole bracket of c_sph,meas lies at or above 1.25: then
  the spherical derivation does not describe the code's spherical collapse, and the triaxial remainder is not shown
  to be anisotropic.

### Outcome P0X (part (1) of run A-20261201-125233-f505653, a2_invariant.py on P0L's snapshots; fig_a2x.png of P0L_inv looked at) - 04:55 PST

- P0X REFUTED. P0L's first det(dx/dq) <= 0 is at the centre (lattice index 32,32,32) at t = 90.0, last positive at
  t = 80.0 (min J 7.9e-5: the central cell compressed 1e4-fold but not crossed): bracket (80, 90] in coordinate time,
  not (50, 60]. On the central particle's own clock (probe proper time; int alpha_min dt = 71.9 to t = 80) the bracket
  is (7.41, 7.82] t_H, i.e. proper time 72-76 from the slice, against the exact LTB crunch of the innermost shell of
  the same data at 56.83 (reference B, A-20261121-125808-7366ccd): the code's central collapse is LATE by 27-34 per
  cent on the dust clock. In the figure the central cell's min J is ~0.01 at t = 60, when the probe has lived about
  the exact crunch time.
- What it means for condition (c) [JUDGEMENT; arithmetic VERIFIED]: in the spherical member the code itself lags the
  exact solution of its own data by (2/3) ln(72/56.8 .. 76/56.8) = 0.16-0.19 in ln a, i.e. 0.53-0.65 in units of
  zeta = 0.296. Added to the spherical data-map coefficient at that amplitude (0.67, c_sph.py) it gives 1.2-1.3,
  inside S1L's measured 1.06-1.57. So a large part of the remainder of DERIVATION_C.md section 6 may be the code's
  own delay of collapse at the peak (candidate (C) there: numerics, or the reference B not being the code's data at
  the centre), not anisotropy. Not named as a cause: no run yet could have refuted that reading; the next one that
  can is P0L's central collapse on a finer mesh or with more particles (prediction first), and the comparison of
  reference B's input with P0L's deposited t = 0 density at the centre.
- N-P0 (part (2)) is still running (Newtonian, processors); read next session.

### P0X addendum (05:14 PST; arithmetic on the registered reference A-20261121-125808-7366ccd, no new run)

Reference B is built from the spectral data the run starts from (fields.bin psi, K, Ahat and the particle momenta,
Misner-Sharp M and energy E at each tracked particle by Fourier interpolation; ltbref.py lines 18-31), not from the
code's own deposit on its mesh. Its exact crunch times for the particles that span P0L's first-crossing cells
(r0 = 0.30 to 0.78; corner set of the reader) are 56.8 to 61.5; P0L had not crossed when its central particle had
lived 72. So the delay is against the exact evolution of the code's initial slice; what B does not contain is the
re-deposit of the particles on the code's mesh (PCS/CIC with the binomial filter of the deck) that sources the
evolved metric. That re-deposit smooths the peak and is the first suspect [JUDGEMENT]; the test that can refute it:
the code's deposited E at t = 0 at the centre against the spectral E of the data (P0L's first E output or a one-cycle
processor run), prediction first.

## 2026-12-01 09:22 PST (lead of batch 49): N-q128 and N-P0 closed; queue repairs; predictions before the tests of CHECK.md section 2.6 (decision 0061 item 7)

### Outcome N-q128 (run A-20261201-124942-504bda2, finished; its a2_crossing.py output a2/a2.json, fig_a2_crossing.png looked at)
- First crossing along z at the centre, bracket (29.28, 29.87] t_H, interpolated 29.35 (x and y not crossed to 41.8).
  Prediction of 04:49 ([29.0, 30.6], refuted outside [28.0, 31.5]): HOLDS. Prediction of 2026-11-28 22:05 ([28.7,
  29.8]): holds (interpolated value inside; the bracket's upper end 0.07 above). [VERIFIED by the run]
- Figure defect, small: the grey band of the figure is the script default [3.4, 5.0] t_H, not this run's prediction.
- Consequence (arithmetic, zeta_max 0.07409 from id.json of S_mu0.075): with the MEASURED quarter control, S1L-q's c is
  (2/3) ln(t_GR/t_N)/zeta = 1.37-1.68 from the brackets (GR (34.77, 35.28] of the v0.8 run, to be redone by RR2;
  Newton (29.28, 29.87]), 1.58 from the interpolated pair 34.99/29.35. This replaces 1.45-1.78 / 1.39-1.86 that rested on
  the Newtonian crossing scaled from 0.296.

### Outcome N-P0 (part (2) of run A-20261201-125233-f505653, finished; read by the checker, stage/G2/derivation_check)
- First crossing of the central cell (4.863, 5.041] t_H. My prediction of 04:52 ([3.4, 4.2], refuted outside [3.0,
  4.6]): REFUTED. The Newtonian control of the same particles is late against its own continuum central collapse
  (3.716 t_H) by 31-36 per cent, as late as the GR member against reference B (33.5 per cent for the first-crossing
  shell). The code's spherical pair gives c_sph = 0.99-1.07 (CHECK.md 2.5), not the 1.2-1.3 of the P0X addendum, which
  is withdrawn. [VERIFIED by the checker's reader; the figure of the run looked at here]

### Card queue (done before anything else this session)
- q0124 (RR1) ended at its segment cap (MAX_SEGMENTS 1, t = 166.56, the job itself completed): continued in place by
  q0138 (continue_chain.sh A-20261201-123639-06316f0 3; the wrapper now tests its dispatch with nrpic-queue
  check-dispatch), q0124 marked done.
- Segment caps: nrpic-run gives floor(gpu-hours / 59 min) segments of 50 min of athena. q0126 (RR2, ~2.0 card-hours
  estimated) had 2 and q0130 (DL, ~1.2) had 1: both were waiting, removed and re-queued with 4 and 3 segments (q0139,
  q0140; same arguments otherwise). q0125 (RR3, ~0.5 card-hours) was already submitted (job 6007) with 1 segment;
  left as it is (if it is cut, continue it with continue_chain.sh).

### Predictions before the runs that can refute "under-resolution of the peak by the particle lattice and its deposit" (CHECK.md 2.6)
Scripts: scripts/id_slice.py (the slice part of the checker's p0l_check.py, imported from it, for any initial-data
directory), scripts/res_id.sh, scripts/res_newton.sh. Every member keeps P0's peak (mu = 0.3, e = p = 0, eps_i = 1,
CIC, two binomial passes, compensation).
- ID2: the GR initial data rebuilt at twice the mesh (make_peak_ic.py --n 128: psi solved on 128^3, 128^3 particles),
  no evolution. id_slice.py on P0 first (a check of the script: it must give the checker's 56.83 for the r0 = 0.30
  shell and 1.4512 for the ID-deposit density at the peak, to 1e-3). Predictions [JUDGEMENT; the deficit of a
  CIC-plus-filter smoothing of a smooth peak falls as h^2]: (i) the ID deposit's E at the peak rises from 1.4512
  to [1.464, 1.474] rho_m (continuum target 1.4763); (ii) the LTB crunch of the shell at r0 = 0.31 (offset 2 of the
  128 lattice) from the slice falls from 56.83 to [49.5, 54.0]; the offset-1 shell (r0 = 0.16) lies in [49.0, 53.5].
  Refuted: (ii) at or above 55.5 (then the ID-deposit attribution of CHECK.md 2.2 is wrong) or below 48.4 (below the
  continuum central element: the map would be wrong).
- N2: the Newtonian control at twice the particles per direction and twice the Fourier mesh (ID2's 128^3 particles,
  a2_newton_ic.py --n 128, 256^3 mesh, release v0.10 threaded processor build, 2 threads, to eta = 8.5).
  The checker's prediction: the lateness against the continuum central collapse (3.716 t_H) falls from 31-36 to
  below ~10 per cent. Mine [JUDGEMENT]: if the lateness is the smoothing of the peak at the deposit scale it falls
  roughly as h^2, first crossing in [3.85, 4.35] t_H; if it is a lattice-scale effect of the innermost shells that
  scales with the lattice (self-similar in h, the first crossing always made by the offset-1 shell), it stays at or
  above 25 per cent. Refuted ("under-resolution of the peak" is not the cause): first crossing at or after 4.65 t_H.
- NB: the Newtonian control in a box of twice the side at the same lattice spacing (make_peak_ic.py --boxk 40 --n 128,
  h = 0.3125; a2_newton_ic.py --box 40 --n 128; 256^3 mesh, h_mesh 0.156 as N-P0; same build, 2 threads, to eta = 8.5).
  By cubic symmetry the images cannot act on the central element; delta = -0.4 lap zeta has no mean to remove.
  Prediction: the central crossing stays in N-P0's bracket (4.863, 5.041] t_H within one snapshot interval (eta step
  0.1, ~0.18 t_H): in [4.80, 5.10]. Refuted (a box effect): outside [4.80, 5.10].
- P2p (card, approved by decision 0061 item 7): P0's peak at twice the particles per direction on the SAME mesh and
  levels (make_peak_ic.py --n 64 --ppc 2 --stagger yes: 128^3 particles, 2x2x2 per root cell, psi solved on 64^3),
  deck peak_leak_f.athinput, release core-v0.10 card build, to t = 105, snapshots every 5, trajectories of the 317
  tracked particles of the 128 lattice. With deposit_adaptive and deposit_ppc = 2 the deposit at the peak sits one
  level finer than P0L's. Predictions [JUDGEMENT]: (i) slice: the r0 = 0.31 shell's LTB crunch stays at 56.8 +- 1.5
  (the ID solve's smoothing is set by the 64^3 mesh and its filter, not by the particle count); (ii) evolution: the
  central cell's first crossing (offset-1 shells through the centre) on the probe's proper time comes at tau in
  [58, 68] (lateness against its own B at most ~20 per cent, from 33.5 in P0L). Refuted: tau at or after 72 (lateness
  >= 27 per cent: the particle lattice and its deposit level are not what delays P0L). Cost estimate: P0L took 46 min
  of a card to t = 140 with 262144 particles (v0.6); 8x particles, to t = 105: 2-4 card-hours; queued with 5 segments.
  Disk: 22 snapshots of 2.1e6 particles (~134 MB each) plus restart files: ~10-15 GB on /data.

### Prediction SM-P2p before its run (09:27 PST): processor smoke test of P2p and the t = 0 deposit on core-v0.10
scripts/smoke_p2p.sh (one cycle each of inputs/peak_leak.athinput, release core-v0.10 threaded processor build, finder
off) on P0's data (P0v10) and on P2p's data; scripts/deposit_t0.py compares the t = 0 tab of tmunu_E along x with
P0L's (v0.6). deposit_t0.py was tried once on P0L alone under scratch/A-emd-pbh/tmp/dep_try (a reader check: E at the
point nearest the peak 1.4442, as the checker read; relative jumps between neighbouring points 1.1 per cent at
x = +-0.3125 and 2.0 per cent at +-0.625).
- SM1: both runs complete one cycle without a guard stop; P2p fits the particle buffers of max_nmb_per_rank = 320
  (2.1e6 particles). Refuted: an abort or a guard stop (then P2p is not queued as is).
- SM2 (answers core's question 2 on our side): P0v10's t = 0 tab equals P0L's (v0.6) to 1e-10 relative: the steps at
  the root-cell faces are still there in core-v0.10 (neither deposit_comp_c > 0 nor deposit_fine_shape is set, so the
  v0.9 level-face changes do not act). Refuted: any difference above 1e-10.
- SM3 [JUDGEMENT]: P2p's deposited E at the peak is higher than P0's and closer to its own ID deposit: in [1.446,
  1.462] rho_m, and the jumps at x = +-0.3125 fall below 1 per cent (the level cap one level finer, its faces at
  multiples of 0.156). Refuted: E at the peak at or below 1.4442 with the same jumps (then the particle count does not
  move the cap, and P2p does not test what it is meant to test).

### Outcome RR3 (q0125, run A-20261201-154523-15ee648, job 6007, 0.38 card-hours, release core-v0.10, one segment, never continued; reader A-20261201-175652-9864136, a2_invariant.py; RR3_inv/fig_a2x.png looked at) - 09:57 PST
- (i) HOLDS: the shift-invariant first crossing (forward J <= 0) of S1L comes between the snapshots t = 60.00 (min J
  +1.1e-3) and 62.50 (min J -8.8e-4), i.e. (6.19, 6.45] t_H on the coordinate clock, (5.99, 6.20] on the probe's
  proper time; predicted (60, 70]. The finer snapshots narrow the v0.6 bracket (6.19, 7.21] to its first quarter.
  The crossing is just after 60: the refutation clause "at or before 60" was missed by one snapshot interval.
- (ii) HOLDS: 56 finder searches from t = 40 to 75, none accepted (horizon_status_0.txt: found = 0 in every row).
- Consequence (arithmetic, zeta_max 0.29636): S1L's c on a build that was never continued becomes 1.14-1.32 against
  the Newtonian 3.59-3.73 t_H (1.21-1.30 with 3.62), from 1.14-1.57. Against the code's own spherical pair
  (0.99-1.07) the triaxial excess is 0.07-0.33 in c. Condition (c) stays NOT JUDGED (decision 0061 item 7).

### Outcome P2p (i), the slice of the card member (data A-20261201-172832-0d02a5e, reader A-20261201-180611-3441b3f id_slice.py; slice/fig_id_slice.png looked at) - 10:06 PST
- P2p (i) REFUTED. With 2x2x2 particles per root cell on the SAME 64^3 mesh, the ID solve's deposit at the peak is
  1.4803 rho_m (P0: 1.4512; continuum target 1.4763), and the exact crunch of the r0 = 0.30 shell from the slice is
  46.57 (P0: 56.83; predicted 56.8 +- 1.5). The offset-1 shell of the finer lattice (r0 = 0.15) crunches at 44.78, the
  r0 = 0.60 shell at 53.30 (P0: 61.45); the central element from the ID deposit at 47.30 (P0: 58.70), from the target
  48.55 / 48.34. My premise - the ID smoothing is set by the mesh and its filter - is wrong: at fixed mesh the deposit
  of the 1-ppc lattice loses about 0.03 rho_m over the whole peak (|x| < 1.5), the 8-ppc lattice does not (it
  overshoots the target by 0.004 at the centre). The 16-17 per cent by which reference B of P0 is later than the
  continuum (CHECK.md 2.2) is a particle-sampling effect of the ID solve at one particle per cell [VERIFIED as the
  difference of the two slices; why the 1-ppc deposit is low over the whole peak is JUDGEMENT, not tested].
- What it changes: P0L's 33.5 per cent is lateness against a reference that is itself late; against the continuum
  central element (48.3-49.1) P0L's first crossing (75.87) is 55 per cent late. The card member P2p is now the test of
  the evolution part with an ID that is close to the continuum.
- Sharpened prediction P2p (ii') for the card run, written BEFORE it runs (the 09:22 (ii) stays on record): the
  central cell's first crossing (offset-1 particles, r0 = 0.15, through the centre) on the probe's proper time at tau in
  [47, 56] (at most 20 per cent late against its own slice's 44.8-46.6). Refuted: at or after 60 (the lateness does
  not fall with the particle count at fixed mesh; then the mesh or the evolution, not the sampling, sets it).

### Outcome SM-P2p (run A-20261201-172832-0d02a5e, closed; smoke/deposit_t0/fig_deposit_t0.png looked at) - 10:11 PST
- SM1 HOLDS: one cycle each of peak_leak.athinput on the v0.10 threaded processor build (1 thread), exit 0, no guard
  stop; P2p with 2097152 particles fits the buffers (RSS 10.7 GB against P0's 10.4 GB); one cycle 115 s against 93 s
  (setup excluded), ratio 1.24.
- SM2 HOLDS: P0's t = 0 tab of tmunu_E on core-v0.10 equals P0L's (v0.6) exactly (max |dE| = 0): release v0.10 still
  has the jumps at the root-cell faces (relative jump between neighbouring points 1.1 per cent at +-0.3125, 2.0 at
  +-0.625). Answers core's question 2 of b49-deposit-steps-at-root-faces on our side.
- SM3 FAILED as written (both numbers outside; the refutation clause, E at or below 1.4442 with the same jumps, did not
  happen): P2p's code E at the peak is 1.4795 (predicted [1.446, 1.462]; its own ID deposit 1.4803), and the jumps at
  the root-cell faces did NOT fall: 1.9 per cent at +-0.3125, 2.4 at +-0.625. The sawtooth keeps the root-cell period at
  eight particles per root cell. Reading [JUDGEMENT]: the steps come from how the deposit reaches the finer levels
  (the level of the cap or the prolongation), not from the particle sampling; P2p tests the sampling, not the cap.
- Queued: P2p as q0144 (priority 2, 3 segments, release core-v0.10 card build, to t = 105, restart every 15, finder
  off; estimate 1-1.5 card-hours from the CPU ratio and P0L's 46 min to 140; disk 10-30 GB on /data).

### Outcome ID2 (data A-20261201-172359-61173d5, stopped by me with SIGTERM at 10:20 PST AFTER ID2's data and tracked ordering were complete, to skip its duplicate rebuild of P2p's data - recorded "failed (exit -15)" by nrpic-run, ID2 files checksummed; reader A-20261201-182037-14dd0ae id_slice.py on P0, ID2, P2p; slice/fig_id_slice.png looked at) - 10:21 PST
- ID2 (i) HOLDS (at the lower edge): the ID deposit at the peak at mesh 128 / lattice 128 is 1.4644 rho_m (predicted
  [1.464, 1.474]; P0 1.4512; target 1.4763).
- ID2 (ii) HOLDS: the r0 = 0.30 shell's exact crunch from the slice is 53.28 (predicted [49.5, 54.0]; P0 56.83); the
  offset-1 shell (r0 = 0.15) 52.24 (predicted [49.0, 53.5]); the central element from the ID deposit 52.63 (P0 58.70).
  Not refuted (neither >= 55.5 nor < 48.4).
- Together with P2p's slice (same 128 lattice on the 64 mesh: r0 = 0.30 at 46.57, deposit 1.4803): at one particle per
  cell the deficit of the ID deposit halves from mesh 64 to mesh 128 (0.025 -> 0.012 rho_m), and at eight particles per
  cell on the 64 mesh it is gone (+0.004). The ID part of the spherical lateness is a property of the particle lattice
  and its deposit in the ID solve, converging with the lattice spacing; the CHECK.md 2.2 attribution holds. Whether the
  evolution part converges is what N2 (Newton) and P2p (card) decide.
- N2 started at 10:21 PST: A-20261201-182112-b4bcbab (ID2's 128^3 particles, 256^3 mesh, 3 threads, to eta 7.0).

## 2026-12-01 21:38 PST (lead of batch 56): NB and N2 ended; the lead's independent crossing check, prediction before it runs

NB (A-20261201-172403-ac06e1b) and N2 (A-20261201-182112-b4bcbab) both ended with exit 0 (21:30Z and 21:39Z); their own
reader a2_crossing.py ran inside the run script. Before I read its numbers as results I recompute the brackets with a
reader of my own that imports neither a2_crossing.py nor a2_invariant.py (scripts/crossing_check.py: Lagrangian index from
snapshot 0, forward neighbour separation per axis and J = det of the forward-difference map q -> x on the lattice).
Prediction [JUDGEMENT]: the first snapshot with min forward separation <= 0 is the upper end of a2_crossing's bracket
in both runs (N2: eta 5.9, i.e. bracket (5.8, 5.9]; NB: eta 6.4, bracket (6.3, 6.4]); min J first <= 0 at the same
snapshot or one later (J needs a whole cell to invert). Refuted: the separation measure crosses at another snapshot
(then one of the two readers is wrong and neither number is used until the cause is found).

### RR1 ended (q0138 done, chain STATUS DONE, t = 205.0 reached; closed with nrpic-run finish) - its reader, before it runs (21:40 PST)
Predictions are those of 2026-12-01 04:35 PST, RR1 (i)-(iv), unchanged. Reader scripts/rr1_read.sh: f_read.py for (i)-(iii)
and finder_probe_box.py (new set RR1, new option --grid) on peak.00007.rst (header t = 180.004, cycle 18698) on the grids
(16, 8), (17, 16) and (32, 16), deck rule (flow shear, 4000 iterations, polish 100, mass_tol 1e-5) from 0.16 and 0.1.
Added before the run: (17, 16), the grid decision 0059 item 1 names, held to the same 1 per cent as (iv). Already known
when I write this (coord/INTERFACES/finder_stop.md lines 298-304): on one of core's test horizons lmax 8 under-counts by
several per cent; if (iv) fails it is that, and every horizon mass of the track is then quoted on the finer grid.

### Predictions NP and NM before their runs (lead of batch 56, 21:45 PST): the two halves of N2 separately
N2 halved the particle spacing and the Fourier mesh together. Two processor runs (scripts/res_newton.sh, modes NP and
NM; release v0.10 threaded processor build, 3 threads each, to eta = 7.0; reader a2_crossing.py inside) separate them:
- NP: ID2's 128^3 particles on N-P0's 128^3 mesh (particles only; one particle per mesh cell per direction).
- NM: P0's 64^3 particles (the N-P0 source, A-20261120-223123-f436c39/P0_mu0.3/particles_track.nrp) on a 256^3 mesh
  (mesh only; four mesh cells per particle spacing per direction).
Premise [JUDGEMENT, not tested]: P0L (GR, deposit capped at the root level, h_root = particle spacing 0.3125) and N-P0
(Newton, CIC on a mesh of half the particle spacing, no cap) are late by the same third, so the deposit scale is not
what sets most of the lateness; the particle lattice is. Predictions: NP's first crossing in [3.95, 4.45] t_H (near N2,
(4.036, 4.193]); NM's in [4.60, 5.10] (near N-P0, (4.863, 5.041]). Refuted: NP at or after 4.60 (the particle count
alone does not cure it) or NM at or before 4.45 (the mesh alone cures most of it). If both are refuted the two halves
act together and neither is named.

### Outcomes NB and N2 (runs A-20261201-172403-ac06e1b and A-20261201-182112-b4bcbab, closed completed; their a2/a2.json and fig_a2_crossing.png looked at; lead's check A-20261202-053908-7d13e37, fig_N2_check.png looked at) - 21:46 PST
- NB HOLDS: first crossing of the central cell (4.863, 5.041] t_H, interpolated 4.9186 (predicted [4.80, 5.10]); N-P0
  in the box of side 20 gave the same bracket, interpolated 4.9177. The box images do not move the central crossing
  (2e-4 relative). [VERIFIED by the run]
- N2 HOLDS (my band [3.85, 4.35]): (4.036, 4.193] t_H, interpolated 4.180, on all three axes. Lateness against the
  continuum central collapse 3.716 t_H: 8.6-12.8 per cent (interpolated 12.5), from 31-36 (interpolated 32.4) in
  N-P0. The self-similar alternative (>= 25 per cent) is refuted; the refutation clause (>= 4.65) did not happen. The
  checker's number ("below ~10 per cent") holds at the bracket's lower end only and not for the interpolated 12.5:
  recorded as NOT MET as written. [VERIFIED by the run]
- Lead's independent check (crossing_check.py, no code shared with a2_crossing.py): N2's first forward neighbour
  separation <= 0 and first J = det(dx/dq) <= 0 both in eta (5.8, 5.9] = (4.036, 4.193] t_H: the prediction of 21:38
  HOLDS for N2 (NB's check still running at this entry; outcome below when it ends).
- Arithmetic on two points: halving the particle spacing and the mesh together divides the lateness by 2.6 (32.4 ->
  12.5 per cent), an apparent order 1.4. Two points do not make an order; NP and NM (predictions 21:45) separate the
  halves.
- What it does to the judgement "the spherical member is late because the peak is under-resolved by the particle
  lattice and its deposit": for the Newtonian control it is no longer a judgement. The lateness falls with the
  resolution in a run that could have refuted it [VERIFIED by N2; NB removes the box as an alternative]. N2 does not say
  which half acts (particles or mesh). For the GR member the initial-data part is shown (ID2, P2p's slice); the
  evolution part is P2p (q0144, not yet dispatched). The cause of the GR member's lateness is therefore still not named.
- Added BEFORE P2p runs, after core's answer (0064 item 5; core outbox 2026-12-01 21:28Z): with 8 particles per root
  cell and deposit_ppc = 2 the level cap of the peak stays at the root level for rho < 4 rho_m, so P2p's evolution
  deposit of the peak is a root-cell average like P0L's until the centre passes 4 rho_m. P2p therefore tests the
  particle count and the initial data, not the deposit scale. If P2p (ii') is refuted (tau >= 60), the first candidate
  is the root-level cap; the test is deposit_ppc = 1 on P2p's data (cap one level finer where rho >= rho_m; core run
  core-20261201-212509-8033304). If (ii') holds, the cap's averaging does not carry most of P0L's lateness.

### Outcome RR1 (q0124 + q0138, run A-20261201-123639-06316f0, closed completed, 1.05 card-hours over 2 jobs, release core-v0.10, continued once in place from peak.00006.rst; reader A-20261202-054047-714cd8a; f_read/fig_s1l_finder.png and grid_32_16/fig_finder_probe_box.png looked at) - 21:46 PST
- (i) HOLDS: first found row t = 169.28 (window [168.28, 170.28]; v0.8 run 169.28). No found row before it.
- (ii) HOLDS: section-3 ratio outside the found horizon at the first region row after detection (t = 169.59) 0.514
  (window [0.46, 0.57]). Inside the horizon 0.169; outside s2 0.331; whole box 0.294.
- (iii) HOLDS: area mass at the first find 5.8287 (5.828 +- 5 per cent).
- (iv) HOLDS: the deck rule on peak.00007.rst (t = 180.004) finds the same surface from 0.16 and from 0.1 on every grid:
  area mass 6.679 (16, 8), 6.684 (17, 16), 6.682 (32, 16), mean radius 0.078; (32, 16) is +0.04 per cent and (17, 16)
  +0.07 per cent from (16, 8) (bound 1 per cent). The in-run search at t = 179.91 gave 6.667 (16, 8), consistent with
  the growth of the mass. Every periodic-box mass of RR1 is now quoted "16/8 in run, repeated on 17/16 and 32/16 at
  t = 180 within 0.07 per cent" [VERIFIED by A-20261202-054047-714cd8a].
- Also read: 52 of the 57 searches after the first find found the horizon, 5 ended at the iteration limit (reason 6);
  found masses non-decreasing within 1e-3 (5.83 at 169.3 to 9.11 at 204.9). RR1's region ratio outside s2 equals the
  v0.8 S1L's to 1e-3 at t = 170-200 and alpha_min agrees with it to round-off until t = 50 (where the v0.8 chain was
  continued) and to 0.8 per cent after: the continuation defect of the old chain moved the lapse by at most 0.8 per
  cent and none of (i)-(iii). Not explained, recorded: the whole-box ratio (dotted, panel b) jumps from ~0.3 to ~1.5
  near t = 187.
- Consequence: (b) for the triaxial run is met on a gate-quality build (found, repeated offline on 17/16 and 32/16, no
  false acceptance before detection; RR3 no acceptance in 56 searches to t = 75); its quarter-amplitude clause waits
  for RR2. (d) is NOT MET on v0.10 either: 0.514 outside the horizon at detection against the bound 0.1.

### Outcome of the lead's check on NB (A-20261202-053908-7d13e37, closed; fig_NB_check.png looked at) and NM started - 21:57 PST
- Separation measure HOLDS: NB's first forward neighbour separation <= 0 at eta 6.4 (bracket (6.3, 6.4] = (4.863,
  5.041] t_H), as a2_crossing.py.
- J clause FAILED as written ("at the same snapshot or one later"): min J = det(dx/dq) is already negative at eta 6.3
  (-9.2e-5 at the off-axis cell (62, 62, 64)), one snapshot EARLIER than the axis separations: J-bracket (4.690, 4.863]
  t_H. On N2 the two measures agree ((4.036, 4.193]).
- Consequence, recorded before any use: the Newtonian controls (N-P0, N-q128, NB, N2) were read with the axis-separation
  measure (a2_crossing.py), the GR members (P0L via P0X, RR3, S1L-h, S1L-q) with the J measure (a2_invariant.py). On NB
  the two differ by one snapshot (0.17 t_H, 3.6 per cent of t). If N-P0 behaves as NB (same lattice spacing, same
  bracket), the Newtonian spherical lateness in the J measure is 26-31 per cent instead of 31-36, and every c computed
  from a GR J-crossing against a Newtonian separation-crossing carries up to (2/3) ln(1.036)/zeta ~ 0.08 (zeta 0.296)
  of measure mismatch [TO VERIFY: crossing_check.py on N-P0 and N-q128, cheap, next session]. The N2 statement
  (lateness falls 32.4 -> 12.5 per cent) holds in either measure for N2; for the 64-lattice end it moves to 26-31.
- NM started (A-20261202-055650-2153618, 3 threads, beside NP; six cores of this session in use), prediction 21:45.

## 2026-12-02 02:56 PST (lead of batch 62): NP and NM ended; every Newtonian crossing in the J measure, prediction before the reader runs

NP (A-20261202-054520-4963fc5) and NM (A-20261202-055650-2153618) ended with exit 0 (06:38Z, 08:09Z) and are closed
(nrpic-run finish, completed). Their own reader a2_crossing.py ran inside (axis-separation measure); fig_a2_crossing.png of
both looked at. Their outcomes against the 21:45 predictions are written below, after the J reader, so that both measures
enter one entry.

Prediction before crossing_check.py runs on N-P0 (A-20261201-125233-f505653/N-P0, --box 20 --n 64), N-q128
(A-20261201-124942-504bda2/N-q128, --box 20 --n 64), NP (--n 128) and NM (--n 64) [JUDGEMENT, from NB and N2 of batch 56]:
- the separation measure of crossing_check.py reproduces each run's a2_crossing bracket (N-P0 eta (6.3, 6.4], N-q128
  (13.1, 13.2], NP (6.2, 6.3], NM (4.6, 4.7]); refuted: any other snapshot (then the two readers disagree and no number
  of that run is used until the cause is found);
- J = det(dx/dq) <= 0 first at the same snapshot as the separation or ONE earlier, never later: N-P0 one earlier
  (eta (6.2, 6.3] = (4.690, 4.863] t_H, as NB, which has N-P0's lattice and mesh spacing); NP the same or one earlier;
  NM and N-q128 the same or one earlier. Refuted: J later than the separation in any run, or more than one snapshot
  earlier.

### Added about 03:00 PST (heading first written as 03:04, a planned time; corrected), before a second reader run: the triaxial Newtonian controls N-z128 and N-z in the J measure
N-z128 (A-20261125-160633-e38d321/N-z128; S1L's Newtonian control, DERIVATION_C.md line 56, 3.62 t_H) and N-z (the same
particles on a 64^3 mesh, 4.55 t_H) enter c of S1L. Prediction [JUDGEMENT]: a pancake along z inverts J in the same
snapshot as the z separation (J is the product of the three stretches, two of them near 1): N-z128 J bracket eta
(5.5, 5.6] = (3.588, 3.734] t_H, N-z (6.1, 6.2]. Refuted: J at another snapshot.

### Outcomes: J reader (runs A-20261202-105640-a3215a1, A-20261202-105929-b9e7a1b, closed; fig_NM_check.png and fig_NP0_check.png looked at), NP and NM against 21:45, summary A-20261202-110046-9bb3966 (newton_measures.py; fig_newton_measures.png looked at) - 03:02 PST (first written as 03:05; date printed 03:02:55)
- J reader prediction of 02:56 HOLDS in all four runs: the separation measure reproduces each a2_crossing bracket; J
  inverts one snapshot earlier in N-P0 (eta (6.2, 6.3], at the off-centre cell (32, 30, 30), J = -5.0e-5, while the
  central cell still has J = +2e-6), at the same snapshot in N-q128, NP and NM. Prediction of about 03:00 HOLDS: N-z128 and
  N-z invert J at the snapshot of their z separation. The J measure here is the one a2_invariant.py uses for the GR
  members (min over the lattice of the forward-difference J; a2_invariant.py line 117), not the central-cell J of the
  checker's p0l_check (CHECK.md 2.5): the two differ by one snapshot on N-P0 and NB.
- Every Newtonian control in both measures, t/t_H (interpolated; J linear in sign(J)|J|^(1/3)) [VERIFIED by the runs]:
  | control | h_p | h_m | separation | J | lateness, J, vs 3.716 |
  | N-P0 | 0.3125 | 0.156 | (4.863, 5.041] 4.918 | (4.689, 4.863] 4.793 | +29.0 (26.2-30.9) per cent |
  | NB (box 40) | 0.3125 | 0.156 | (4.863, 5.041] 4.919 | (4.689, 4.863] 4.784 | +28.7 (26.2-30.9) |
  | NP | 0.156 | 0.156 | (4.689, 4.863] 4.771 | (4.689, 4.863] 4.743 | +27.6 (26.2-30.9) |
  | N2 | 0.156 | 0.078 | (4.036, 4.193] 4.180 | (4.036, 4.193] 4.131 | +11.2 (8.6-12.8) |
  | NM | 0.3125 | 0.078 | (2.445, 2.558] 2.513 | (2.445, 2.558] 2.518 | -32.2 (-34.2 to -31.2): EARLY |
  | N-z128 (S1L) | 0.3125 | 0.156 | (3.588, 3.734] 3.622 | (3.588, 3.734] 3.648 | triaxial |
  | N-z (S1L) | 0.3125 | 0.3125 | (4.520, 4.689] 4.554 | (4.520, 4.689] 4.587 | triaxial |
  | N-q128 (S1L-q) | 0.3125 | 0.156 | (29.283, 29.869] 29.346 | (29.283, 29.869] 29.476 | triaxial |
- NP: REFUTED (predicted [3.95, 4.45] t_H, refuted at or after 4.60; measured (4.689, 4.863] in both measures). The
  particle count alone does not cure the lateness: at the mesh 0.156, halving the particle spacing leaves the J bracket
  of N-P0 unchanged (27.6 against 29.0 per cent interpolated, the same snapshot interval).
- NM: REFUTED as written (predicted [4.60, 5.10], refuted at or before 4.45; measured (2.445, 2.558]). The meaning I
  attached to the clause ("the mesh alone cures most of it") is NOT what happened: NM crosses 32 per cent BEFORE the
  continuum central collapse, so it overshoots instead of converging. Its minimum separation leaves the Zel'dovich curve
  already near 0.3 t_H (NM/a2/fig_a2_crossing.png), far earlier than in N-P0 or NP. Reading [JUDGEMENT, no run tests
  it]: with a quarter of the particle spacing per mesh cell, the cloud of each particle is a quarter of the spacing
  wide, and the force near the peak is that of the individual particles (discreteness), not that of the smooth peak.
- What the four together establish (J measure; two points per leg, so no asymptotic order is claimed):
  (1) The spacing between the particles does not set the lateness while the mesh is at least half the particle spacing:
      N-P0 -> NP (h_p halved at h_m = 0.156) does not move the J bracket. [VERIFIED by the pair]
  (2) The mesh sets it: NP -> N2 (h_m halved at h_p = 0.156) takes the lateness from 27.6 to 11.2 per cent, a factor
      2.46, apparent order 1.30 (1.0 to 1.9 from the brackets). N-z -> N-z128 (triaxial, h_m halved at h_p = 0.3125)
      moves the crossing 4.587 -> 3.648 in the same sense. [VERIFIED by the pairs; the order is arithmetic on two points]
  (3) The mesh can only be refined together with the particles: at h_m = h_p/4 (NM) the crossing is early by 32 per
      cent, so N2's 11.2 per cent is the lateness of a member whose mesh is half its particle spacing, and the next
      step down needs both halved again (h_p 0.078, h_m 0.039). [VERIFIED that NM is early; the cause is JUDGEMENT]
  So the lateness of the spherical member is, in the Newtonian controls, a matter of the MESH (the force and deposit
  scale), falling roughly as h_m^1.3 between 0.156 and 0.078, with the particle spacing a limit (h_p <= 2 h_m) and not
  a cause. This changes the reading of the batch-49 judgement "under-resolution of the peak by the particle lattice
  and its deposit": it is the deposit and force scale, not the particle lattice. For the GR members the analogue of
  h_m is the scale of the source, which is the root level (h_root = 0.3125 = h_p) wherever the cap is at the root.
- Consequence for c (risk 70) [arithmetic on the numbers above]: the triaxial Newtonian references (N-z128, N-q128)
  have the same bracket in both measures, so every c of S1L and S1L-q stands (S1L 1.14-1.32 with RR3). The spherical
  reference N-P0 moves one snapshot earlier in J: if the GR side of c_sph (CHECK.md 2.5: 0.985-1.067) was read with the
  central-cell J, both sides need the global J; with the GR bracket unchanged c_sph rises by about 0.08 to 1.07-1.15
  [TO VERIFY: the checker's GR bracket in the global J; for the fresh reader].

### Expectation for P2p written BEFORE it runs (03:02 PST; the 10:06 prediction (ii') stays on record as written)
By (1), at fixed source scale the particle count does not move the Newtonian crossing. P2p keeps P0L's source scale
(the cap stays at the root level below 4 rho_m; core's answer), so I now expect P2p (ii') [tau in 47-56] to FAIL:
P2p's first crossing on the probe's proper time at tau in [56, 63] (lateness against its own slice's 44.8-46.6 near
P0L's 33.5 per cent). Refuted (the particle count does shorten the GR lateness, unlike Newton): tau below 55.

### Predictions N64 and NP64 before their runs (03:02 PST): the Newtonian twins of the root-capped source
res_newton.sh modes N64 (P0's 64^3 particles on a 64^3 mesh: h_m = h_p = h_root = 0.3125, P0L's source scale) and NP64
(ID2's 128^3 particles on a 64^3 mesh: P2p's twin), v0.10 threaded processor build, 3 threads each, to eta = 8.0
(8.5 t_H); readers a2_crossing.py inside and crossing_check.py after.
- N64: first J inversion in [5.4, 6.7] t_H (lateness 45-80 per cent; from N-z/N-z128 = 1.257 applied to N-P0's 4.793:
  6.03). Refuted: below 5.2 (the mesh dependence flattens above h_m = 0.156) or none by 8.5.
- NP64: within one snapshot of N64 in J (the particle count does not matter at fixed mesh, as N-P0/NP). Refuted: NP64
  earlier than N64 by two snapshots or more (then at the coarse mesh the particles do matter, and P2p may hold).

## 2026-12-02 03:04 PST (lead of batch 62): the test of core's continuous spread of capped clouds, ready before its executables (decision 0072 item 7; branch core/tracks-acf; NOTHING entered before they are published)

The option (name provisional, core's outbox 2026-12-02 10:02Z: `<particles> deposit_cap_spread = shape`) gives each
leaf cell of a capped cloud the integral of the cloud SHAPE over the leaf, instead of the lattice-cell weight spread
uniformly. Smoothing of the source per direction at the root cap (h = 0.3125, CIC): today the lattice cloud W (variance
h^2/6) plus the lattice-cell average (h^2/12), total h^2/4 = 0.0244; with the option the top hat S alone plus the leaf
average, h^2/12 + h_leaf^2/12 = 0.0082 (r = 16). The Newtonian controls smooth with h_m^2/3 (deposit and force
interpolation, CIC): 0.0081 for N-P0 and NP, 0.0326 for N64. [Arithmetic; that the lateness follows the smoothing
variance across GR and Newton is JUDGEMENT.] The rule of the Newtonian controls (lateness against the continuum about
29 per cent at variance 0.0081, falling as h^1.3) gives for today's GR source (0.0244) 29 x (0.0244/0.0081)^0.65 = 59 per
cent; P0L is 55 per cent late against the GR continuum central element (75.87 against 48.3-49.1). The rule fits P0L
without anything else; N64 (running) tests the rule at the cap scale on the Newtonian side.

Order of the members, each judged against the run without the option on the SAME executable (no comparison mixes
builds):
0. Processors first, minutes (the executable's athena_cpu, one cycle, finder off, deposit_t0.py as in SM2/SM3): P0's
   data and P2p's data, option on and off.
   S0a: the largest relative jump between neighbouring points within 0.03 of x = +-0.3125, +-0.625 falls from 1.1 and
        2.0 per cent (option off; SM2) to below 0.25 per cent at all four faces. Refuted: any face above 0.5 per cent.
   S0b: the deposited E integral equals the option-off integral to 1e-10 (conservation per lattice cell).
   S0c: E at the point nearest the peak rises from 1.4442 to [1.446, 1.460] rho_m for P0's data (the lattice-cell
        average removed; the 1-ppc sampling deficit stays) and to [1.476, 1.485] for P2p's. Refuted: P0 at or below
        1.4442, or either above 1.490.
1. FIRST card member: P0S = P0's data (P0L's spherical member: 64^3 particles, one per root cell, cap at the root) on
   deck peak_leak.athinput with the option, finder off, to t = 90, snapshots every 2.5 from t = 40; with P0C = the same
   without the option on the same card executable. About 1.0 card-hours for the pair (P0L: 46 min to t = 140 on v0.6).
   Priority 2 (condition (c)), as one batch entry, after S0 holds. Readers: a2_invariant.py (global J, probe proper
   time); deposit_t0.py on their t = 0 tabs; compare_ltb.py against reference B (56.83) and the continuum (48.3-49.1).
   - P0C reproduces P0L: first J inversion within one snapshot (2.5) of 75.87. Refuted: further (then P0S is read
     against P0C only, and the build is named).
   - P0S: tau in [59, 67] (central 62.8 = 1.29 x 48.7, the Newtonian lateness at the same smoothing). Refuted on the
     side of "the cap's averaging does not carry the lateness": tau at or after 71; on the side of an overshoot (as NM):
     tau before 56 (earlier than its own slice's exact crunch, 56.83).
   - The steps at the root faces of P0S's t = 0 tab below 0.25 per cent (S0a on the card).
2. SECOND: P2pS = P2p's data (8 particles per root cell) with the option against P2p (q0144, v0.10, a different build:
   compared only through each one's own slice) or against its own control on the new build if P2p has not run. Expected
   [JUDGEMENT]: the same fall as P0S relative to its control within 5 points of lateness (NP: at fixed source scale the
   particle count does not matter).
3. THIRD, for (d): RR1's triaxial member (S1L data, peak_leak_f.athinput, finder from t = 150, to t = 205) with the option,
   about 1.1 card-hours: the section-3 ratio outside the horizon at detection, 0.514 without it. Expected [JUDGEMENT, low
   confidence]: below 0.4 (the staircase source makes part of the constraint violation near the peak), not below 0.1.
   Refuted (the steps are not part of (d)): within 0.46-0.57 again.
Before entering: git merge main; check the READY of scratch/core/exe/core_tracks-acf/ for the option's name and what it
was tested on; chain limit (two of A's chains in Slurm and queue together); priority 2; nothing above 0.3 TB.

### Outcome N64 (run A-20261202-110311-b59d53d, closed; its a2/fig_a2_crossing.png and my reader A-20261202-111003-bda1e6d fig_N64_check.png looked at) - 03:10 PST
- N64 HOLDS (predicted J inversion in [5.4, 6.7] t_H): J (5.996, 6.200] t_H, interpolated 6.104 (64.3 per cent late
  against 3.716; the first negative J again at the off-centre cell (32, 30, 30)); separation (6.200, 6.409], 6.313 (69.9
  per cent). Not refuted (neither below 5.2 nor missing). [VERIFIED by the run]
- At the particle spacing 0.3125 the J lateness is now 64.3 (h_m = 0.3125), 29.0 (0.156), -32.2 (0.078): the first
  halving divides it by 2.2 (apparent order 1.15), the second overshoots. At h_p = 0.156: 27.6 -> 11.2 (order 1.30). The
  lateness falls about linearly in the mesh spacing while h_m >= h_p/2. [arithmetic on the runs; no asymptotic order]
- The GR spherical member P0L, whose source is smoothed with variance h_root^2/4 = 0.0244 per direction, lies between
  N64 (0.0326) and N-P0 (0.0081); the Newtonian lateness interpolated in the smoothing length to 0.0244 is
  64.3 x (0.0244/0.0326)^0.58 = 54 per cent; P0L is 55 per cent late against the GR continuum (75.87 against 48.3-49.1).
  The GR spherical lateness is therefore what a Newtonian member with the same source smoothing shows [JUDGEMENT: one
  GR member, a rule fitted on Newtonian pairs; the spread test (P0S) can refute it].
- NP64 (P2p's twin) still running at this entry.

### Outcome NP64 (run A-20261202-110312-33d57a0, closed; reader A-20261202-113647-b9f7be5, fig_NP64_check.png looked at; summary with all controls A-20261202-113803-fdcfd09, fig_newton_measures.png looked at) - 03:38 PST
- NP64 REFUTED (predicted within one snapshot of N64): J (5.223, 5.410] t_H, interpolated 5.307 (42.8 per cent late),
  four snapshots before N64's J (5.996, 6.200] (64.3 per cent); the refutation clause (two snapshots or more earlier)
  happened. At the mesh of the root cap (0.3125), doubling the particles per direction takes the lateness from 64.3 to
  42.8 per cent, whereas at the mesh 0.156 it does nothing (N-P0 29.0, NP 27.6). [VERIFIED by the runs]
- The premise of my P2p expectation of 03:02 ("at fixed source scale the particle count does not move the crossing")
  is therefore REFUTED for the source scale P2p actually has (P2p's Newtonian twin is NP64, not NP). The 03:02
  expectation (tau in [56, 63], (ii') fails) stays on record but has lost its basis; the 10:06 prediction (ii') ([47,
  56]) stands as written. Scaling P0L's lateness against its own slice (33.5 per cent) by NP64/N64 = 0.67 gives 22 per
  cent, tau about 55-57: at the upper edge of (ii') [arithmetic; JUDGEMENT that the GR member follows its Newtonian twin].
- What the six spherical Newtonian controls establish together (J measure, against 3.716 t_H; two points per leg, no
  asymptotic order claimed) - this REPLACES the reading of 03:02 ("a matter of the mesh, not of the particles"):
  (1) Both act, and they interact. Particles halved: no effect at h_m = 0.156 (29.0 -> 27.6), a large one at h_m = 0.3125
      (64.3 -> 42.8). Mesh halved: 64.3 -> 29.0 at h_p = 0.3125, 27.6 -> 11.2 at h_p = 0.156, and an overshoot to -32.2
      (EARLY) at h_p = 0.3125 when h_m reaches h_p/4 (NM).
  (2) Refined together at a fixed ratio the lateness falls steadily: h_m = h_p (N64 -> NP) 64.3 -> 27.6 (factor 2.33,
      apparent order 1.22); h_m = h_p/2 (N-P0 -> N2) 29.0 -> 11.2 (factor 2.6, order 1.37). So the lateness is a
      resolution effect of the peak that converges at about first order when particles and mesh are refined together,
      and NEITHER half alone is a cure: particles alone help only where the mesh is at least as coarse as the particle
      spacing; the mesh alone helps until about h_p/2 and then overshoots (discreteness, JUDGEMENT for NM).
  (3) For the GR members, whose source is capped at the root (0.3125): P0L corresponds to N64 (64.3), P2p to NP64
      (42.8). The Newtonian rule at P0L's source smoothing (54 per cent) and P0L's 55 per cent agree [JUDGEMENT], and the
      twins predict that P2p is less late than P0L by about a third.
- Consequence for the spread test (03:04): its premise (the source smoothing at the cap carries the lateness) is
  untouched by NP64; P0S/P0C stay the first members. P2p is again a test that can move the GR lateness.

## 2026-12-02 04:25 PST (lead of batch 63): the spread test rewritten for the CUBIC cloud BEFORE anything runs (decision 0073 item 2; branch core/tracks-acf, executables scratch/core/exe/core_tracks-acf/, card check q0163 not run: scouting, no gate result)

What changed since 03:04: decision 0073 item 2 refuses the option with the linear cloud (core's run
core-20261202-112116-314c2c7, group A: sheets of +47 per cent at the faces of the particle cubes) and approves ONE pair,
both members with `<particles> deposit_shape = pcs`: P0S with `deposit_cap_spread = shape`, P0C with `= uniform`. The
03:04 members P0S/P0C (cic) and their predictions are WITHDRAWN as written (they stay on record above); P2pS and the
triaxial member are not entered in this batch.

Smoothing of the source per direction at the root cap (h = 0.3125, leaf h/16) [arithmetic; variance of the B-spline of
order m is m h^2/12]: P0L (cic, uniform): W_cic + lattice-cell average = h^2/6 + h^2/12 = h^2/4 = 0.0244. P0C (pcs,
uniform): W_pcs + cell average = h^2/3 + h^2/12 = 5h^2/12 = 0.0407. P0S (pcs, shape): the quadratic shape S (core's
deposit.md section 8: one degree below the assignment function) + leaf average = h^2/4 + (h/16)^2/12 = 0.0244. So the
pair separates the two candidate causes better than the 03:04 pair did: P0S has P0L's smoothing variance WITHOUT the
staircase (core at t = 0: steps 0.15 and 0.46 per cent against 2.47 and 4.80 for pcs uniform, 2.42 and 4.73 for cic
uniform); P0C has P0L's staircase with 5/3 of its variance. P0L ran on core-v0.6: P0S against P0L is a comparison
across builds and is read only through each member's lateness against the same continuum central element (48.3-49.1,
taken as 48.7) [P0's t = 0 tab was byte-equal on v0.6 and v0.10, SM2; S0 below checks it on this build].

What the six Newtonian controls say (J measure, 1 particle per root cell is h_p = 0.3125; N64 64.3 per cent at mesh
smoothing h_m^2/3 = 0.0326, N-P0 29.0 at 0.0081; exponent ln(64.3/29.0)/ln 4 = 0.57 in the variance) [JUDGEMENT that the
GR member follows the Newtonian dependence on its source smoothing; one GR point, P0L at 0.0244 is 55.8 per cent late]:
- CAN change: the smoothing variance. Here the spread lowers it from 0.0407 (P0C) to 0.0244 (P0S): the lateness ratio
  P0C/P0S expected (5/3)^0.57 = 1.34 (1.23-1.50 for exponents 0.4-0.8).
- CANNOT change: the particle sampling at one particle per root cell (NP64 against N64: 64.3 -> 42.8 at fixed mesh; the
  ID deficit of the 1-ppc lattice, P2p (i)), and it cannot take the smoothing below the shape's h^2/4, i.e. below P0L's.
  So by the resolution reading the spread alone does NOT bring the spherical member closer to the continuum than P0L.
  No overshoot of the NM kind is expected: the shape's width (equivalent h_m = 0.27) is above h_p/2.

Predictions (tau = first global J inversion on the probe's proper time, a2_invariant.py as for P0L; snapshots every 2.5):
- PS1 (resolution of the peak, the track's reading): P0S tau in [71, 81] (P0L 75.87 +- two snapshots: same smoothing
  variance); P0C tau in [80, 92] (lateness 55.8 x 1.23-1.50 = 69-84 per cent against 48.7) and P0C later than P0S by at
  least two snapshots (5.0).
- REFUTES the resolution reading in favour of the steps: P0S at or before tau = 68 (more than three snapshots before
  P0L) while P0C stays within two snapshots of P0L (71-81): the steps then carry the lateness, not the smoothing.
- REFUTES both readings (something else in the deposit): P0S and P0C within one snapshot of each other AND both within
  two of P0L (then neither the steps nor the 5/3 in variance move the crossing; the lateness is the sampling and the
  evolution, as NP64 allows), or P0S later than P0C.
- An overshoot (P0S before 56.83, its own slice's exact crunch) refutes my statement that no NM-like discreteness
  appears.
- PS2 (t = 0 tab of each card member, deposit_t0.py): the root-face steps of P0S below 0.6 per cent at all four faces;
  of P0C within 20 per cent of the S0 processor values below.
Processor stage S0 on the same branch (athena_cpu, serial; one cycle, finder off; P0 and P2p data; cic uniform as the
build's reference): S0a' the largest neighbouring-point jump within 0.03 of x = +-0.3125, +-0.625 (my measure, not
core's rho_c steps): pcs uniform within 30 per cent of my cic values (1.1, 2.0 per cent; core: pcs/cic = 1.02); pcs
shape below 0.6 per cent at all four faces and at least 2 times below pcs uniform at each (core: 10 to 16 times; the
leaf ripple of about 1 per cent, median 0.25, can sit in my measure). Refuted: any shape face above 1.0 per cent.
S0b: the deposited mass (nrpic.hst) shape against uniform equal to 1e-12 relative (core: 4.8e-15 per lattice cell).
S0c': E at the point nearest the peak, P0 data: pcs shape within 0.004 of cic uniform's 1.4442 (same variance);
pcs uniform lower than pcs shape by 0.002 to 0.015. P2p data: pcs shape within 0.004 of cic's 1.4795. Refuted: shape
outside 1.436-1.455 (P0), or pcs uniform at or above pcs shape. S0d: the cic uniform tab of this build equals P0L's
(v0.6) to 1e-10 (the release rule unchanged, as core's 75-of-75 regression says). Timing: one cycle of each, against P0's
93 s on v0.10 (SM1), to put a number on the card cost of pcs before the entry.

### Outcome S0 (run A-20261202-122719-9f59c46, closed; first attempt A-20261202-122611-49d79c6 FAILED: a fresh start refuses `deposit_cap_spread` given only on the command line, and my edit of the script while it ran broke its tail; deposit_t0/fig_deposit_t0.png looked at) - 04:37 PST (date printed 04:36:56)
One cycle each of the deck on core/tracks-acf athena_cpu (serial), finder off; deposit_t0.py on the t = 0 tabs of tmunu_E:
| member | E at x = -0.0098 (rho_m) | jump at +-0.3125 | jump at +-0.625 | wall of one-cycle run |
| P0L v0.6 cic uniform | 1.44424 | 1.12 % | 2.00 % | - |
| P0cic (this build) | 1.44424 | 1.12 | 2.00 | 2:30 |
| P0U pcs uniform | 1.44357 | 1.14 | 2.03 | 3:01 |
| P0S pcs shape | 1.46065 | 0.069 | 0.26 | 3:00 |
| P2pU pcs uniform | 1.43515 | 1.36 | 2.31 | 7:51 |
| P2pS pcs shape | 1.45821 | 0.082 | 0.26 | 5:57 |
- S0d HOLDS: the cic uniform tab of this build equals P0L's (v0.6) exactly (max |dE| = 0).
- S0a' HOLDS: pcs uniform within 2 per cent of cic's jumps; pcs shape below 0.6 per cent at all four faces, 16.6 and 7.8
  times below pcs uniform (core, rho_c measure: 16.5 and 10.4). [VERIFIED by the run]
- S0b FAILED as written by a factor of three: the deposited integral int_E (nrpic.hst column 9) of shape against uniform
  differs by 2.9e-12 relative at cycle 0 (predicted 1e-12); cic against pcs uniform differs by the same 2.8e-12, so this
  is summation round-off, not a leak. NEW and not predicted: the FILTERED integral (column 24, after the deck's two
  compensated binomial passes) differs by 9.4e-6 relative between shape and uniform (P2p: 9.7e-6), and by 5.6e-8
  between cic and pcs uniform. The compensated filter is not exactly conservative on this refined mesh, and the shape
  spread moves its loss by 1e-5 [VERIFIED as numbers; the cause is not tested; asked of core].
- S0c' REFUTED (both parts): the shape spread RAISES E near the peak to 1.4607, 0.0164 above cic uniform (predicted
  within 0.004 of 1.4442; refuted outside 1.436-1.455), and pcs uniform is 0.0171 below shape (predicted 0.002-0.015).
  P2p: shape 1.4582, not within 0.004 of its cic uniform 1.4795 (SM3); pcs uniform 1.4351. My variance argument was
  wrong: the figure shows that the uniform spread is a SAWTOOTH inside each root cell (falling towards the centre of the
  peak and dropping 2-3 per cent at each root face), not a constant per cell, and the shape spread gives a smooth profile
  with a flat top at 1.46 for |x| < 0.15 that lies above the sawtooth everywhere inside |x| < 0.55 except at its
  maxima. P0S and P2pS nearly coincide near the peak (1.4607 and 1.4582): with the shape spread, 1 and 8 particles per
  root cell deposit the same peak; with the uniform spread they do not (1.4436 and 1.4351).
- Cost: on processors pcs costs the same per cycle as cic within 10 per cent (cpu time 104 s cic, 114 s pcs uniform,
  116 s pcs shape for setup plus one cycle); the card step of P0L was 0.17 s (job 1).

### Card predictions RESTATED after S0 and BEFORE the entry (04:37 PST; PS1 of 04:25 stays on record as written)
What S0 changes: the premise of PS1 (P0S has P0L's smoothing and P0C has 5/3 of it) is wrong at the peak. At t = 0,
P0C's tab differs from P0L's by at most 0.0029 rho_m along the line (same sawtooth, same steps): P0C is P0L redone on
this build with the cubic cloud. P0S differs from both in two ways that cannot be separated in this pair: the steps are
gone AND the source near the centre is 1.1 per cent higher (deficit against the continuum 1.4763 halved, 0.032 -> 0.016).
So the pair tests whether the uniform spread's sawtooth (its steps and its deficit at the peak together) carries part of
the spherical lateness; it cannot say which of the two.
- PS1' P0C: tau in [73.4, 78.4] (P0L's 75.87 within one snapshot). Refuted: outside (then the build or the pcs cloud
  off the peak matters, and P0S is read against P0C only).
- PS1' P0S, the track's resolution reading (the lateness is resolution of the peak by particles and mesh together, the
  Newtonian controls; the spread can only remove the sawtooth at fixed particles and cap): P0S EARLIER than P0C by one to
  five snapshots, tau in [64, 74]. Arithmetic behind the lower end: the exact crunch of the central element moved
  58.70 -> 48.4 (-17.5 per cent) for +5.6 per cent in the central contrast (P2p (i), 10:06 of 2026-12-01); +3.7 per cent
  in the code's central contrast (0.444 -> 0.461) would give -11.5 per cent, 75.9 -> 67 [JUDGEMENT: the particles'
  velocities are the ID's and do not follow the sharper source].
- Refutes the resolution reading in favour of the sawtooth: P0S at or before tau = 60 (less than 6 per cent late against
  its own slice's 56.83), i.e. removing the sawtooth removes nearly all the evolution part of the lateness although the
  particle lattice and the cap are unchanged (against N64 -> NP64, where the particles mattered at the coarse mesh).
- Refutes that the source at the peak matters at all: P0S within one snapshot of P0C.
- An overshoot (P0S before 56.83) refutes my statement that no discreteness of the NM kind appears.
- PS2' the t = 0 tabs on the card: P0S's jumps below 0.3 per cent at all four faces and E at the peak within 0.002 of
  1.4607; P0C within 0.002 of 1.4436 (card and processor deposits differ only by rounding).
- Wall: each member is cut at 27 min; if a member is cut before its first J inversion, that is recorded and its
  continuation is a later entry (restart files every 15 and at the cut).

## 2026-12-02 06:15 PST (lead of batch 64): RR2 ended; what is read, and against what, before any number of it is computed

State: q0139 (RR2 = S1L-q on release core-v0.10, run A-20261202-062750-f188241) chain/STATUS DONE: segment 1 (job
6056) to t = 172.7 and segment 2 (job 6066) to t = 343.9 cut at the wall clock, segment 3 (job 6075) from
rst/peak.00013.rst to t = 360.0 (cycle 37215, tlim); closed with nrpic-run finish (1.7525 card-hours, 1411 files). Every
continuation is under v0.10, which writes and reads the deposit state (NRPDEP01): the chain is a gate run under 0055 item 3.
Predictions read against (2026-12-01 04:35, unchanged): (i) first min J <= 0 at t = 345 (bracket (340, 345]) or 350 at
the latest; refuted at or before 340 or after 350; (ii) along z at the centre; (iii) no found row to t = 360.
Reader: a2_invariant.py with RR3's arguments for S1L-q (A-20261128-160444-e6c646e: --reference 34.8 --band 32.0 35.5).
What clause (iii) can claim, written BEFORE counting the rows of segment 3 (RISKS 73): the deck (peak_leak_f) has
neither trapped_tol_0 nor start_scan_0 (both off when absent, finder_box.md lines 120-123), and to t = 343.5 every
search ended at reason 4 (mean radius negative) after 2 flow iterations from initial_radius 0.16. So (iii) can claim
only that the finder as configured accepted no surface (no false horizon was produced). It cannot claim that a candidate
was tested and rejected as not trapped (the trapped test is off and the mass rule was never reached), nor that no
trapped surface existed (a flow that inverts from 0.16 in two steps says nothing about smaller spheres). Reason 4 from a
sphere with positive expansion is what finder_box.md line 92 shows for a slice with nothing trapped (P0L6 t = 130). A
claim of the second kind needs an offline search with start_scan (and trapped_tol) on rst/peak.00014.rst (t = 360).

### Outcome RR2 (q0139, run A-20261202-062750-f188241, jobs 6056/6066/6075, 1.7525 card-hours, release core-v0.10, continued twice under v0.10; reader A-20261202-141539-0ec39e9, a2_invariant.py; finder counts A-20261202-141735-b0c4680; fig_a2x.png looked at) - 06:18 PST
- (i) HOLDS: forward min J over the lattice +8.0e-4 at the snapshot t = 340.008 and -1.1e-3 at t = 345.008 (2 cells <= 0;
  10 at 350, 27 at 360): first crossing (340, 345] coordinate time = (34.77, 35.28] t_H, the SAME snapshot pair as the
  v0.8 chain S1L-q (A-20261128-011607-3e2d530, continued 18 times with the deposit-restart defect). The centred J
  crosses at the same snapshot. Lattice one-to-one; W_max 12.34. The figure shows min J falling smoothly through 0
  between the two snapshots with no step at the restart points t = 172.7 and 343.9.
- (ii) the crossing is at the lattice centre (position [0, 0, 0] at 345, [0, 0, 0.01] at 355-360); this reader does
  not name the axis, so "along z" is not tested here (A2Q's axis reading of batch 41 is not repeated).
- (iii) HOLDS AS WRITTEN, in the weak sense written at 06:15: 512 searches from t = 40.33 to 359.71, found 0; reason 4
  (mean radius negative) in 512 of 512, after 2 flow iterations in every one. No surface was accepted; none was
  tested for being trapped (trapped_tol off in the deck, and the mass rule never reached).
- What it leaves of the results that rested on a chain continued under an older build: the A2Q crossing and hence
  S1L-q's c stand unchanged on a run continued only by a build that restores the deposit state (0055 item 3): with the
  measured quarter control N-q128 (29.283, 29.869] t_H, c = (2/3) ln(t_GR/t_N)/zeta_max = 1.37-1.68 (zeta_max 0.07409)
  [VERIFIED as arithmetic on the two brackets]. The defect did not set A2Q's bracket (no snapshot moved: the expected
  effect of 2026-12-01 04:35, "below the bracket width", holds). With RR1 (S1L-F), RR3 (S1L) and now RR2 (S1L-q) on
  v0.10, no number of (b), (c) or (d) rests on such a chain; P0L6's restart files serve (b) only with their build
  stated (0069 item 5), and no number of its physics enters a package.

## 2026-12-02 06:19 PST (lead of batch 64): RR2-F, the strong form of clause (iii) on processors; prediction before the run
What: the restart file rst/peak.00014.rst of RR2 (t = 360, the end of the run) continued ONE cycle on the release
core-v0.10 threaded processor build (scratch/core/exe/core_nrpic_v10/athena_cpu_omp, 3 threads), finder_probe_box.py
with a new set RR2, flow = shear, the deck's grid 16/8; restart output replaced by a log (no file written). Probes:
(1) the deck rule from 0.16 (reproduces the run's search); (2) the deck rule with trapped_tol 0.05 and start_scan 24
over [0.005, 0.6]; (3) the deck rule with trapped_tol 0.05 from 0.05; spheres (one flow iteration: the surface
integral of the expansion of the round sphere itself) at r = 0.01, 0.02, 0.05, 0.1, 0.16, 0.3.
Predictions [JUDGEMENT; the triaxial S1L at four times the amplitude found its first horizon 108 time units after its
first crossing, RR1/RR3; S1L-q crossed only 15 before this slice]:
- F1: probe (1) ends at reason 4 after 2 iterations, as every in-run search (the offline repeat reproduces the run).
- F2: probe (2) ends at reason 8 (no round sphere of the scan has a negative expansion), found 0.
- F3: every sphere probe has a positive surface integral of the expansion (no round sphere about the centre is
  trapped at t = 360).
Refuted: any found row (then a trapped surface exists and the run's "no acceptance" was a missed horizon); a sphere
with a negative expansion integral or probe (2) starting from a trapped sphere (the in-run flow missed a trapped
region); probe (1) not at reason 4 (the offline repeat does not reproduce the run's finder: then F2/F3 say nothing
about the run). If F2 and F3 hold, (iii) can be stated in the strong form for this slice only: at t = 360 no round
sphere about the centre is trapped, and the trapped test, when on, rejects; it says nothing of earlier slices.

### Outcome RR2-F (run A-20261202-142005-3900379, completed, 3 cores, 49 s per probe set; grid_16_8/fig_finder_probe_box.png looked at) - 06:21 PST
- F1 HOLDS: the deck rule from 0.16 ends at reason 4 after 2 iterations, mean radius -0.003358, expansion integral
  6.294 - the in-run last row (t = 359.71: -0.0033595, 6.2939) one cycle later. The offline repeat reproduces the run.
- F2 HOLDS: with start_scan 24 over [0.005, 0.6] and trapped_tol 0.05 the search ends at reason 8 (no round sphere of
  the scan has a negative expansion), no iteration, found 0. From 0.05 with trapped_tol: reason 4, found 0.
- F3 HOLDS: every round sphere about the centre (r = 0.01, 0.02, 0.05, 0.1, 0.16, 0.3) has a POSITIVE surface integral
  of the expansion (18.6 to 544; the figure shows it rising monotonically with r, none near zero).
- So clause (iii) holds in the strong form AT t = 360 ONLY: at the end of RR2 no round sphere about the centre is
  trapped, the scan finds no start, and the trapped test (when on) is not reached because nothing is near trapped;
  the run's 512 rows of reason 4 are the correct answer at that slice, not a missed horizon. For earlier slices the
  statement stays the weak one (no restart file before t = 360 was probed; the expansion is larger at earlier times
  only if the collapse is monotone, which is [JUDGEMENT], not tested).

## 2026-12-02 12:08 PST (lead of batch 68): P2p ended; what is read, and against what, before any number of it is computed

P2p (q0144, run A-20261202-125122-f42448f, jobs 6080 and 6088, release core-v0.10 card build) ended DONE: the first
segment stopped at its wall limit at t = 104.47 (cycle 10954; restart peak.00007.rst), the second continued it from
there to t = 105 in 19 s under the same build (deposit_adaptive continued exactly from v0.10 on, one rank). Every
snapshot before t = 104.47 comes from the uninterrupted first segment, so the crossing does not rest on a continuation.
Closed with nrpic-run finish at 12:06 PST: 0.8394 card-hours, 450 files, 14.30 GB.

Reader (registered, processors, one core): a2_invariant.py --n 128 (the 128 lattice of P2p's data; global min of the
forward and centred J over the lattice, the probe's proper time as clock), --reference 4.638 t_H (= tau 44.78, the
exact crunch of P2p's offset-1 shell from its slice, A-20261201-180611-3441b3f) --band 4.865 5.783 (= tau 47-56, (ii')).
Judged against, as written before the run (nothing new is added here):
- (ii') of 2026-12-01 10:06: first crossing on the probe's proper time at tau in [47, 56]. Refuted at or after 60.
- The cap clause of 2026-12-01 21:46: if (ii') is refuted, the root-level cap is the first candidate (test: deposit_ppc
  = 1 on P2p's data); if (ii') holds, the cap's averaging does not carry most of P0L's lateness.
- The expectation of 2026-12-02 03:02 (tau in [56, 63], (ii') fails; refuted below 55) stays on record; NP64 (03:38)
  removed its basis and gave instead, by the Newtonian twins (NP64/N64 = 0.67 of P0L's 33.5 per cent), about 22 per
  cent, tau about 55-57 [arithmetic + JUDGEMENT]. I hold to that number as the one I expect: tau in [53, 58].
- Beside the reader, from the same snapshots: the central cell's J (the checker's p0l_check.py measure) as a second
  measure; if the two measures differ by more than one snapshot interval (5) I say so and quote both.

## 2026-12-02 12:09 PST (first written as 12:10; date printed 12:09:18) (lead of batch 68): RR2-F2, the finder offline on RR2's restart file inside the crossing bracket (decision 0075 item 8); prediction before the run
Decision 0075 item 8: the finder is probed offline on the restart files of RR2 that exist between the crossing and
t = 360; none before the crossing is needed. RR2's restart files (headers read 12:09 PST): peak.00012.rst t = 330.008
(before the crossing bracket (340, 345]), peak.00013.rst t = 343.915 (cycle 35567, the wall-clock cut of segment 2,
INSIDE the bracket: min J is between +8.0e-4 at 340 and -1.1e-3 at 345, so this slice is at or just before the first
crossing), peak.00014.rst t = 360 (probed by RR2-F, A-20261202-142005-3900379). So there is ONE new file to probe:
peak.00013.rst. Same set RR2 of finder_probe_box.py and the same build (release core-v0.10 threaded processor build,
3 threads, flow = shear), on the deck grid 16/8 and on 17/16 (0059 item 1).
In-run rows next to it (horizon_status_0.txt): t = 342.83, reason 4 after 2 iterations, mean radius -0.003445,
expansion integral 6.2908 (at t = 360: 6.2939; the integral of the flow's last surface barely changes over 340-360).
Predictions [JUDGEMENT]:
- G1: the deck rule from 0.16 ends at reason 4 after 2 iterations, expansion integral within 1e-3 relative of the in-run
  row's 6.291 (the offline repeat reproduces the run at this slice too).
- G2: with start_scan 24 over [0.005, 0.6] and trapped_tol 0.05: reason 8, found 0, on both grids.
- G3: every round sphere r = 0.01, 0.02, 0.05, 0.1, 0.16, 0.3 about the centre has a positive surface integral of the
  expansion, on both grids. Low confidence, stated only to be tested: each is at least its value at t = 360 (monotone
  collapse between the two slices).
Refuted: any found row or a negative sphere integral (a trapped surface at the crossing: then the weak in-run statement
missed one); G1 not at reason 4 (the offline repeat does not reproduce the run there). If G1-G3 hold, clause (iii)
holds in the strong form at BOTH restart files after the crossing (343.9 and 360), which are all that exist.

### Outcome P2p (q0144, run A-20261202-125122-f42448f, 0.8394 card-hours; reader A-20261202-200859-69ca8b4 a2_invariant.py --n 128, fig_a2x.png looked at; pair reader A-20261202-201217-df7324a p2p_pair.py, fig_p2p_pair.png looked at) - 12:13 PST (date printed 12:13:05; first written as 12:16, a planned time)
- Lattice one-to-one (128^3). Global forward min J over the lattice: +1.78e-5 at t = 55.007 (probe proper time tau
  51.39), -4.57e-6 at t = 60.007 (tau 54.10; 88 cells <= 0, all at the centre, |x| < 0.002); the centred J crosses at
  the same snapshot pair (+1.29e-4, -2.9e-7). First crossing: tau in (51.39, 54.10], linear in J 53.55; coordinate
  (55, 60]. P0L on the same reader (P0X, A-20261201-125233-f505653/P0L_inv): tau in (71.95, 76.00], linear 75.77.
- (ii') HOLDS (tau in [47, 56]; refuted at or after 60): the whole bracket lies inside the band.
- The expectation of 03:02 ([56, 63], "(ii') fails"; refuted below 55) is REFUTED: the bracket ends at 54.10. It had
  lost its basis with NP64; it stays on record as a failed expectation.
- My expectation of 12:08 ([53, 58], from the Newtonian twins) is NOT CONFIRMED as written: the linear-J value 53.55
  is inside, the bracket (51.39, 54.10] reaches 1.6 below the band's lower edge. Its basis is REFUTED in the measure that
  matters: against the GR continuum central element (48.3-49.1) P2p is 4.7-12.0 per cent late, against 46.5-57.3 for
  P0L; its "twin" NP64 is 40.6-45.6 per cent late against the Newtonian continuum. The GR member fell far more than its
  fixed-mesh Newtonian twin when the particles per root cell went from 1 to 8.
- Against each slice's own exact crunch: P0L 26.6-33.7 per cent (reference B, 56.83); P2p 14.8-20.8 (offset-1 shell
  44.78), 10.3-16.2 (r0 = 0.30 shell 46.57), 8.6-14.4 (central element from the ID deposit 47.30).
- The cap clause of 21:46 ("if (ii') holds, the cap's averaging does not carry most of P0L's lateness") cannot be drawn
  as written: its premise was that P2p's deposit of the peak is a root-cell average like P0L's. That holds at t = 0
  (rho < 4 rho_m, core) but not during the collapse: under deposit_adaptive the cap is root + floor(log2(cbrt(N_root
  rho / rho_m / deposit_ppc))) (OPEN.md, core's outbox 2026-12-01 21:28Z), so with 8 particles per root cell the cap of
  the peak sits one level finer than P0L's at every density above a few rho_m, which the centre passes long before the
  crossing (min J 0.04 at t = 30, i.e. a comoving density contrast of order 25) [arithmetic on the formula; the cycle
  at which each member's cap leaves the root is still TO VERIFY from a run]. P2p therefore changed THREE things at once:
  the initial-data sampling (slice crunch 56.83 -> 44.8-47.3), the particle spacing, and the source scale of the
  evolution. Withdrawn: the statement of 21:46 "P2p tests the particle count and the initial data, not the deposit
  scale".
- What the GR pair and the six spherical Newtonian controls establish together [VERIFIED for the brackets; the
  decomposition is JUDGEMENT]: (1) the spherical member's lateness is a resolution effect of the peak in both theories;
  in GR it falls from about half (P0L) to about a tenth (P2p) against the continuum when the particles per root cell go
  from 1 to 8; (2) about 16-17 points of P0L's lateness are the 1-ppc sampling of the initial data (reference B against
  the continuum; P2p's slice is at or below the continuum), the rest is the evolution; (3) the evolution part falls by a
  factor of about 1.6-3 (26.6-33.7 -> 8.6-20.8 against each own slice), the same size as the Newtonian controls refined
  TOGETHER (N64 -> NP 2.33, N-P0 -> N2 2.6) and not as the fixed-mesh twin NP64 (0.67): consistent with the cap having
  moved one level finer with the particles; (4) neither the GR pair nor the controls separate the particle count from
  the source scale in GR: the spread pair P0S/P0C (q0165) changes only the source scale at 1 ppc. The reading "the GR
  spherical lateness is what a Newtonian member with the same source smoothing shows" (03:10) fits P0L and is not
  tested by P2p (no Newtonian member has P2p's adaptive source).
- Consequence for condition (c): the triaxial members (S1L, S1L-q, S1L-F; RR1-RR3) all run at one particle per root
  cell, where the spherical counterpart is late by 27-34 per cent against its slice and about half against the
  continuum (decision 0061 item 7: "a third late"). (c) stays NOT JUDGED; a fresh reader checks this reading first
  (request to the orchestrator, batch 68).

### Outcome RR2-F2 (run A-20261202-200938-c531c8c, completed, 3 cores, 52 s and 47 s per probe set; grid_16_8 and grid_17_16 fig_finder_probe_box.png looked at) - 12:13 PST (first written as 12:16)
- G1 HOLDS: on 16/8 the deck rule from 0.16 ends at reason 4 after 2 iterations, expansion integral 6.2918 (in-run
  row at t = 342.83: 6.2908, 1.6e-4 relative); on 17/16 also reason 4 after 2 iterations (0.564: the finer grid's own
  surface). The offline repeat reproduces the run at this slice.
- G2 HOLDS on both grids: start_scan 24 over [0.005, 0.6] with trapped_tol 0.05 ends at reason 8, found 0; from 0.05
  with trapped_tol: reason 4, found 0.
- G3 HOLDS in its main clause on both grids: every round sphere r = 0.01-0.3 about the centre has a positive surface
  integral of the expansion (17.98 to 527.5; 16/8 and 17/16 agree to 1e-4). Its low-confidence clause is REFUTED: every
  sphere's integral is SMALLER at t = 343.9 than at t = 360 (17.98 against 18.58 at r = 0.01, ... 527.5 against 544.2 at
  0.3): the round spheres move away from trapped as the run goes on, so "earlier slices are safer" is not a property
  that can be assumed.
- So clause (iii) of RR2 now holds in the strong form at BOTH restart files after the first crossing (t = 343.9, inside
  the bracket (340, 345], and t = 360): no round sphere about the centre is trapped, the scan finds no start, nothing
  is accepted, on the deck grid and on 17/16. These are all the restart files RR2 has between its crossing and its end
  (decision 0075 item 8 asked no file before the crossing). Condition (b): MET AS WRITTEN, with the strong form at the
  two slices that exist.

## 2026-12-02 18:59 PST (date printed 18:59:46) (lead of batch 72): q0165 ended; BOTH members cut by their wall limit before the crossing; prediction before the partial reading
Facts (run A-20261202-220619-cbbdd1b, job 6109, COMPLETED 00:54:06, closed with nrpic-run finish; logs
`P0S/athena.log`, `P0C/athena.log`): P0S stopped "on wall clock limit" at t = 32.27 (cycle 3564; snapshots to t = 30,
restart files at 0, 15, 30, 32.27); P0C at t = 53.30 (cycle 5717; snapshots to 52.5, restart files at 0, 15, 30, 45,
53.30). P0L's first J <= 0 lies in code time (80, 90] (probe tau 71.95-76.00; A-20261201-125233-f505653). So
NEITHER member reached its crossing and PS1' cannot be judged from this job. Card cost per cycle at the end (500-cycle
intervals of the logs): P0S 0.51 s, P0C 0.29 s, against P0L's 0.17 s (cic, v0.6): the shape spread costs 1.75 times
the uniform one on the card (on processors the two cost the same within 2 per cent, S0). [VERIFIED from the logs]

What can be read now without a card: the t = 0 tabs (PS2' as written) and min J over the lattice at equal code time
(a2_invariant.py, snapshots every 2.5). P0L's min J: 0.397, 0.238, 0.137, 0.0706, 0.0303 at t = 10, 20, 30, 40, 50;
d ln J/dt = -0.06 at t = 30, so a lead of 1 code unit shows as about 6 per cent lower J there.
- PJ1: P0C's min J within 2 per cent (relative) of P0L's at t = 10, 20, 30, 40, 50 (same steps and sawtooth; P0L ran
  on v0.6 with cic; t = 0 tabs differ by at most 0.0029 rho_m). Refuted: beyond 5 per cent at any of them.
- PJ2 (the resolution reading, PS1' for P0S): P0S's min J below P0C's at every snapshot from t = 10 to 30, the deficit
  growing with t, between 3 and 30 per cent at t = 30 (a lead of 0.5 to 5 code units, the part of a final lead of 2.5
  to 17 accumulated by t = 30). Refuted: deficit at t = 30 below 1 per cent or of the other sign (then the third
  refutation clause of PS1', "P0S within one snapshot of P0C", is the expectation). The sawtooth reading (P0S at or
  before tau 60, code t about 62, a lead of 20 or more) predicts a deficit above 50 per cent at t = 30.
- Rule for the ONE continuation of decision 0074 item 9 (0.5 card-hours, one job), written before the reading: if PJ1
  holds, P0L stands in for P0C's late evolution and the continuation goes to P0S (from rst/peak.00003.rst at
  t = 32.27; 0.5 card-hours take it to about t = 62 at 0.51 s per cycle: enough to see the sawtooth reading's
  crossing, not the resolution reading's); if PJ1 fails, it goes to P0C (to its crossing, about 20 minutes).

### Outcome of the partial reading (readers A-20261203-030111-216d84e P0S, A-20261203-030109-1da6b29 P0C, a2_invariant.py --n 64; pair A-20261203-030330-be45d4d spread_partial.py, fig_spread_partial.png looked at; t = 0 tabs A-20261203-030333-2d5bc06 deposit_t0.py, fig_deposit_t0.png looked at) - 19:04 PST (date printed 19:03:56)
- PS2' HOLDS: the card t = 0 tabs equal the processor S0 tabs (card P0C against S0 P0U: max |dE| = 0; card P0S: E at
  x = -0.0098 is 1.46065, jumps 0.069 and 0.26 per cent at the faces 0.3125 and 0.625, below 0.3). [VERIFIED]
- PJ1 REFUTED: P0C's min J lies 4.0, 13.4, 22.7, 31.6, 41.0 per cent BELOW P0L's at t = 10, 20, 30, 40, 50 (refuted
  beyond 5). P0C is ahead of P0L by 0.8, 2.6, 3.9, 4.5, 4.7 code units at t = 10-50 (lead at equal J; the bump at t = 2.5-5
  is the linear interpolation of P0L's ln J over its 10-unit snapshots, not a property of the runs). P0C and P0L
  differ in the cloud (pcs against cic; t = 0 tabs within 0.0029 rho_m) and the build (core/tracks-acf on v0.12
  against v0.6; S0d: cic tab at t = 0 identical); which of the two carries the 5 units is NOT separated. Consequence:
  P0L is not P0C's twin, the 04:37 premise "P0C is P0L redone" is wrong for the evolution, and every comparison of a
  v0.10 member (P2p) with P0L (v0.6) is a comparison across builds whose size here is about 5 code units by t = 45.
- PJ2 HOLDS: P0S's min J is below P0C's at every snapshot after t = 7.5, by 0.3, 2.3, 6.7 per cent at t = 10, 20, 30
  (predicted 3 to 30 at t = 30), the lead growing 0.04, 0.37, 0.63, 0.94 code units at t = 10, 20, 25, 30 and still
  accelerating. The sawtooth reading's deficit above 50 per cent at t = 30 is not seen. So removing the sawtooth (with
  its peak deficit) advances the collapse, in the direction of the resolution reading, by an amount not yet large.
- PS1' not judged (no crossing in either member).
- Continuation by the rule: PJ1 failed, so the ONE continuation (0074 item 9) goes to P0C, from rst/peak.00004.rst
  (t = 53.30 from the log's termination line; the header holds tlim 97.5, snap_dt 2.5, uniform, finder off), one job,
  athena -t 00:25:00 in a 0.5 card-hour job; at 0.30 s per cycle it reaches t = 97.5 in about 22 minutes.

### Prediction P0C-cont before its entry (19:04 PST)
- P0C's first J <= 0 in code time (72.5, 85.0] (P0L's (80, 90] less the lead of 4.5-5 code units, one snapshot of slack
  each side), probe tau in [64, 74]. So PS1' P0C as written ([73.4, 78.4]) is expected to FAIL on the early side or sit
  at its lower edge. Refuted: no crossing by t = 90 (then the lead shrinks late), or a crossing before t = 70.
- With P0C's crossing in hand, P0S's is read as P0C's minus P0S's lead; at t = 30 that lead is 0.94 and growing; by a
  linear continuation of its growth from t = 20-30 (0.057 per unit) it would reach about 3-4 code units by t = 80:
  one to two snapshots, the lower end of PS1''s "one to five", and NOT "within one snapshot" [JUDGEMENT: an
  extrapolation; a P0S crossing needs a card run of about 1.1 card-hours from t = 32.27, which nothing approves].

## 2026-12-03 14:15 PST (date printed 14:15:21) (lead of batch 74): q0172 ended; P0C joined and read against the 19:04 prediction
Facts (run A-20261203-181313-c67390c, q0172, job 6156; closed with nrpic-run finish, 201 files checksummed): P0C_cont
ran from rst/peak.00004.rst of A-20261202-220619-cbbdd1b (t = 53.30, cycle 5717) on the SAME executable as its first
part (scratch/core/exe/core_tracks-acf/athena_gpu, sha256 606aa112..., the scouting card build of core/tracks-acf on
core-v0.12) to "Terminating on time limit" at t = 97.50 (cycle 10244), exit 0, 1306 s of card time (log
P0C_cont/athena.20261203-123624.log), snapshots peak.part.00022-00039 (t = 55.0-97.5). Its nrpic.hst begins at cycle
5718 with no header: the two parts join without overlap. [VERIFIED from the files]
Join (no new data): a directory of symlinks to peak.part.00000-00021.bin of the first part and 00022-00039 of the
continuation, and peak.nrpic.hst as the two histories concatenated (a2_invariant.py keeps the last row of a repeated
time). The reading is a2_invariant.py --n 64 with P0C's earlier arguments (reference 4.638, band 4.865 5.783), then
spread_partial.py with the joined P0C against P0S (to t = 30) and P0L. Prediction: P0C-cont of 2026-12-02 19:04 PST
above, unchanged (first J <= 0 in code (72.5, 85.0], probe tau [64, 74]; PS1' P0C [73.4, 78.4] expected to fail early
or sit at its lower edge; refuted: no crossing by t = 90, or one before t = 70).

### Outcome P0C-cont (joined reader A-20261203-221538-974ef8f, a2_invariant.py --n 64, fig_a2x.png looked at; pair A-20261203-221809-55ce82c spread_partial.py after the fix below, fig_spread_partial.png looked at) - 14:20 PST (date printed 14:20:47)
- P0C's first J <= 0 lies in code time (85.0, 87.5] (min J +9.8e-8 at 85.0, -1.3e-7 with 25 cells at 87.5), probe
  tau (74.49, 75.50] (t/t_H 7.670-7.773). The joined history is continuous across the restart (probe tau 51.90 at 52.5,
  54.03 at 55.0; min J falls smoothly through the join in the figure). [VERIFIED by the runs]
- P0C-cont FAILED as written, late by one snapshot: predicted code time (72.5, 85.0] and probe tau [64, 74]. Its
  refutation clauses (no crossing by t = 90; a crossing before 70) are not met. Why it failed: the lead of P0C over P0L
  at equal min J, 4.5-5.1 code units at t = 35-55, SHRINKS late: 4.35, 4.62, 3.46, 3.38 at t = 60, 65, 70, 75 (P0L's ln J
  interpolated over its 10-unit snapshots; JUDGEMENT on the size, not on the sign of the trend). I subtracted the
  mid-time lead from P0L's bracket; the lead does not survive to the crossing at that size.
- PS1' P0C of 2026-12-02 04:37 ([73.4, 78.4] in probe tau) HOLDS: (74.49, 75.50] lies inside it.
- P0C against P0L at the crossing: P0L's bracket is code (80, 90], probe tau (71.95, 76.00]; P0C's (85, 87.5] and
  (74.49, 75.50] lie inside both. In the probe's proper time the two cannot be told apart at the crossing; with a lead
  of about 3.4 at t = 75, P0L's own crossing is near the top of its bracket, about (88, 90] [JUDGEMENT]. So the
  "five-unit lead" of P0C is a mid-time lead that mostly closes; the lateness of the spherical member against the
  continuum central element (48.7, JOURNAL 04:25) is the same for P0C as for P0L within P0L's bracket: 53-55 per cent.
- Defect found and fixed in spread_partial.py (committed before the rerun): rows() kept every positive J, and P0L's
  min J returns above zero at t = 130 after its inversion (+5.0e-7), which made a spurious lead of 18.55 at t = 80 in
  the first pair run A-20261203-221746-24f56f6 (superseded, kept on record). Now each member keeps its rows before its
  first inversion; every earlier number of the script (t <= 55) is unchanged.

## 2026-12-03 14:21 PST (lead of batch 74): predictions before the two entries of decision 0083 item 6 and their processor smoke test
Approved (0083 item 6, 0085 item 3(d)): two single jobs at priority 2, not chains (0080 item 4). Names: P0S_cont (the
shape-spread member continued) and P0K (the twin of P0C with the LINEAR cloud: P0C's deck peak_leak_pcs.athinput with
particles/deposit_shape=cic and the deck's deposit_cap_spread = uniform; peak_leak_pcs differs from P0L's
peak_leak.athinput in these two keys only).
Executables. P0S_cont: scratch/core/exe/core_tracks-acf/athena_gpu (sha256 606aa1129ccf...), the build its first part
ran on (q0165, A-20261202-220619-cbbdd1b) and that P0C's continuation used (q0172): a member is not continued across
builds (RISKS 81). P0K, a NEW member: release core-v0.13's card executable .work/build_gpu_v13/src/athena (sha256
7e741caa81c9...), which holds the spread option (core/tracks-acf merged into v0.13). P0K against P0C is then a
comparison across two card builds of the same deposit source; the smoke test below states on processors whether
v0.13 and core/tracks-acf give the same bytes on this deck.
Card cost (logs of q0165/q0172): P0S's card step rose 0.42 -> 0.51 s per cycle from t = 5 to 32 (0.445, 0.455, 0.469,
0.483, 0.510 per 500 cycles), P0C's stayed 0.27-0.30, P0L's (v0.6) 0.18; dt = 9.766e-3 in all three after t ~ 7.
- P0S_cont: from P0S/rst/peak.00003.rst (t = 32.27, the wall-clock cut), athena -t 00:56:00 in a 1-hour job,
  output7/dt = 10 (a restart file every ~10 minutes; the file's tlim 97.5 kept). With the step growing on to ~0.7 s it
  reaches about t = 78-84 in 56 minutes: it MAY be cut before its crossing. Then the rest (about 0.1-0.3 card-hours)
  is a second single job from its cut restart file on the same executable, entered by a later session after this job
  has ended (within the 1.1 card-hours approved). Not a chain, nothing held behind it.
- P0K: fresh start, P0's data, tlim 92.5 (P0L's crossing in (80, 90]), snapshots every 2.5, restart every 15, finder
  off, athena -t 00:50:00 in a 55-minute job: 0.5-0.8 card-hours at 0.18-0.29 s per cycle.
Predictions (min J over the 64^3 lattice, a2_invariant.py --n 64; snapshots every 2.5):
- PSc1: P0S's first J <= 0 in code time (80.0, 87.5], most likely (82.5, 85.0]; probe tau in [72.0, 75.5]. Basis
  [JUDGEMENT]: P0S led P0C by 0.94 at t = 30 and growing 0.057 per unit; P0C's lead over P0L grew to ~5 and then
  closed to ~3.4, so a final lead of 0-5 units. Refuted: first J <= 0 at or after t = 87.5 (P0C's snapshot), i.e. the
  shape spread does not advance the crossing although it led at t = 30; or before t = 75 (a lead above 10: the
  sawtooth reading's size).
- PSc2 (the join): P0S's min J at t = 32.5 and 35.0 lies 6.7 to 15 per cent below P0C's at the same times (continuing
  6.7 at t = 30). Refuted: outside 3-20 per cent (a jump at the restart).
- PK1 (the build carries the mid-time lead): P0K's min J within 5 per cent of P0C's at t = 10, 20, 30, 40, 50, and P0K's
  first J <= 0 in code (82.5, 90.0]. Basis [JUDGEMENT]: by the resolution reading the wider cubic cloud should DELAY the
  collapse, not advance it; the t = 0 tabs of cic and pcs uniform differ by at most 0.0029 rho_m (S0) and dt is the
  same in P0L and P0C, yet P0C's J is 4 per cent below P0L's already at t = 10. Refuted in favour of the cloud: P0K
  within 5 per cent of P0L's min J at t = 10, 20, 30, 40, 50 (PJ1 as written, with P0K in P0C's place). Anything else
  (P0K between them, beyond 5 per cent of both at some time) is a split: both carry part, recorded as such.
- Card scatter: two card runs of one deck on one build differ by grown round-off; its size in min J is not measured
  for this deck [TO VERIFY]; I take it as below 1 per cent to t = 50 [JUDGEMENT], so the 5 per cent bands hold it.
Processor smoke test before the P0K entry (scripts/spread_v13_smoke.sh, v0.13 athena_cpu, serial, one cycle each,
against S0 A-20261202-122719-9f59c46 on core/tracks-acf athena_cpu):
- SK1: K13 (P0K's deck and arguments) starts and exits 0 (no refusal of deposit_shape = cic with the uniform spread);
  its t = 0 tabs and its histories after one cycle equal S0's P0cic byte for byte (comment lines skipped).
- SU1: U13 (P0C's deck on v0.13) equals S0's P0U byte for byte. Refuted: any differing file (then v0.13 and
  core/tracks-acf differ on this deck, and P0K against P0C crosses builds as P0C against P0L does).

### Outcome of the smoke test (run A-20261203-222124-75985a3, completed, 2 cores, 2:28 and 2:56 per one-cycle member; deposit_t0/fig_deposit_t0.png looked at) and the entries - 14:25 PST (date printed 14:24:44)
- SK1 HOLDS: K13 (P0K's deck and arguments on core-v0.13 athena_cpu) exits 0; 18 of 18 files (t = 0 tabs and the
  histories after one cycle, comment lines skipped) equal S0's P0cic on core/tracks-acf byte for byte; E at the peak
  1.444236 in both; max |dE|/rho_m against P0cic 0. [VERIFIED]
- SU1 HOLDS: U13 (P0C's deck on v0.13) equals S0's P0U on core/tracks-acf, 18 of 18 files byte for byte. So on
  processors core-v0.13 and core/tracks-acf give the same bytes on both decks, which core's message of 04:24Z stated as
  expected but not tested. The figure shows K13 on P0cic and U13 on P0U along the line, the pcs sawtooth 0.0029 rho_m
  below the cic one. What it does not say: that the two CARD executables compute alike (different builds of the same
  source paths; card runs are not byte-reproducible anyway) [JUDGEMENT: P0K against P0C then differs in the cloud and
  in card rounding only].
- Entered (single jobs, priority 2, decision 0083 item 6): q0174 a-spread-p0s-cont (P0S_cont, core/tracks-acf card
  build, wall 1 h, 1.0 card-hours requested) and q0175 a-spread-p0k (P0K, core-v0.13 card build, wall 55 min, 0.92
  requested; expected use 0.5-0.8). Both WAITING behind five jobs in Slurm at 14:24 PST.

## 2026-12-04 03:47 PST (date printed 03:47:43) (lead of batch 75): q0174 ended; P0S joined and read against PSc1 and PSc2 of 2026-12-03 14:21
Facts (run A-20261204-012854-2a002f8, q0174, job 6176, COMPLETED 00:53:22; closed with nrpic-run finish, 286 files
checksummed): P0S_cont ran from rst/peak.00003.rst of A-20261202-220619-cbbdd1b (t = 32.27, cycle 3564) on the SAME
executable as its first part (batch.list.exe = scratch/core/exe/core_tracks-acf/athena_gpu, sha256 606aa112...) to
"Terminating on time limit" at t = 97.50 (cycle 10244), exit 0, 3199 s of card time, peak card memory 10417 MiB
(log footer). It was NOT cut by its wall limit: 6680 cycles at 0.48 s per cycle on average, so no second job is needed.
Snapshots peak.part.00013-00039 (t = 32.5-97.5); its nrpic.hst begins at cycle 3565 with no header, the first part
ends at cycle 3564: the parts join without overlap. [VERIFIED from the files]
Join (no new data), as for P0C: symlinks to peak.part.00000-00012.bin of the first part and 00013-00039 of the
continuation, nrpic.hst the two histories concatenated; a2_invariant.py --n 64 --reference 4.638 --band 4.865 5.783
--label P0S-joined; then spread_partial.py with the joined P0S, the joined P0C (A-20261203-221538-974ef8f) and P0L
(A-20261201-125233-f505653). Predictions PSc1 and PSc2 of 2026-12-03 14:21 above, UNCHANGED:
- PSc1: P0S's first J <= 0 in code (80.0, 87.5], most likely (82.5, 85.0]; probe tau in [72.0, 75.5]. Refuted: first
  J <= 0 at or after t = 87.5, or before t = 75.
- PSc2: P0S's min J at t = 32.5 and 35.0 lies 6.7 to 15 per cent below P0C's. Refuted: outside 3-20 per cent.

### Outcome PSc1, PSc2 (joined reader A-20261204-115456-b8eca29, a2_invariant.py --n 64, fig_a2x.png looked at; pair A-20261204-115545-4a29881 spread_partial.py, fig_spread_partial.png looked at) - 03:58 PST (date printed 03:58:04; first written as 04:03)
- Join: continuous. P0S's min J at t = 27.5 and 30.0 (first part) 0.1198, 0.0992; at 32.5, 35.0 (continuation) 0.0812,
  0.0657; the figure shows no step at t = 32.27. Lattice one-to-one at every snapshot. [VERIFIED by the runs]
- PSc2 HOLDS: P0S's min J lies 8.29 and 10.19 per cent below P0C's at t = 32.5 and 35.0 (predicted 6.7-15; refuted
  outside 3-20). [VERIFIED]
- PSc1 FAILED as written, EARLY: P0S's first J <= 0 lies in code time (75.0, 77.5] (min J +2.6e-13 at 75.0; -4.0e-6
  with 16 cells at 77.5, one in the centred J), probe tau (67.18, 68.33] (t/t_H by the probe 6.924-7.042); predicted
  code (80.0, 87.5] and probe tau [72.0, 75.5]. Its refutation clauses as written are not met (the first non-positive
  snapshot, 77.5, is not at or after 87.5 and not before 75), but the bracket's lower edge touches the second one: P0S
  crosses four snapshots before P0C ((85.0, 87.5]), a crossing lead of 7.5-12.5 code units, and the lead at equal min J
  was 8.42 at t = 70 and 9.8 at 72.5, still rising (A-20261204-115545-4a29881). Why it failed: I extrapolated the lead
  LINEARLY from its growth at t = 20-30 (0.057 per unit, 3-4 units by t = 80) and borrowed the closing of P0C's lead over
  P0L; the lead of P0S over P0C ACCELERATES instead (0.94, 1.78, 3.08, 5.24, 8.42 at t = 30, 40, 50, 60, 70), the
  opposite of the cloud-or-build lead, which closed. [VERIFIED for the numbers; the reason is JUDGEMENT]
- PS1' P0S of 2026-12-02 04:37 (the track's resolution reading: P0S EARLIER than P0C by one to five snapshots, probe tau
  in [64, 74]) HOLDS: four snapshots, (67.18, 68.33]. Its arithmetic (75.9 -> 67 for +3.7 per cent in the central
  contrast) lands within one unit. The sawtooth reading's refutation (P0S at or before tau 60) is NOT met; the clause
  "P0S within one snapshot of P0C" (the source at the peak does not matter) is refuted.
- Lateness, both members on ONE build (core/tracks-acf card build, the same executable for all four parts): against
  the exact crunch of the P0 slice's central element (56.83, JOURNAL 2026-12-02 04:37) P0S is 18.2-20.2 per cent late
  and P0C 31.1-32.9; against the GR continuum (48.7) P0S 37.9-40.3 and P0C 53.0-55.0. So the uniform spread's sawtooth
  (its steps at the root faces and its deficit at the peak together; S0 cannot separate them) carries about 13 points
  of the 31-33 points of evolution lateness at one particle per root cell; 18-20 points remain with a smooth source.
  [VERIFIED for the brackets; the attribution is JUDGEMENT: one member each, card scatter not measured]
- Beside P2p (8 ppc, cic uniform, core-v0.10: 8.6-20.8 against its own slice): P0S at ONE ppc with the shape spread
  lies in the same range against its own slice. That comparison crosses builds (RISKS 81) and slices (P2p's slice is
  not P0's) and is not a result [JUDGEMENT]. It is what the fresh reader's question (vi) and a within-build pair at 8 ppc
  (P2S/P2C on one release) decide.
- Figure defect, not fixed: the left panel's title of fig_spread_partial.png still reads "P0S cut at t = 32.27" (a
  string fixed in spread_partial.py from batch 72); the curve is the joined P0S. Recorded; the script is not edited in
  this session.
- Card cost: P0S_cont 6680 cycles in 3199 s, 0.48 s per cycle on average (0.89 card-hours of the job); P0S in all
  (q0165 share + q0174) about 1.3 card-hours to t = 97.5. Peak card memory 10417 MiB (1 ppc, 64^3 root).
- No further job: q0174 reached tlim 97.5 with its crossing at 75-77.5; the second single job of 0083 item 6 is NOT needed.

## 2026-12-05 08:11 PST (date printed 08:10:54) (lead of batch 77): q0175 (P0K) closed; the continuum reference of decision 0089 item 4; predictions before the two readings
Facts. q0175 = run A-20261204-062923-b2aaa21, job 6192, COMPLETED (00:28:01 in Slurm), "Terminating on time limit" at
t = 92.50 (cycle 9732), exit 0, peak card memory 10417 MiB (log footer); closed today with nrpic-run finish (405 files,
9.27 GB, checksummed). Executable .work/build_gpu_v13/src/athena (core-v0.13, sha256 7e741caa...). Snapshots
peak.part.00000-00037 (t = 0-92.5, every 2.5). One part, never continued. [VERIFIED from the files]
Reading P0K (no new data): a2_invariant.py --n 64 --reference 4.638 --band 4.865 5.783 --label P0K on its P0K dir; then
spread_partial.py with P0S joined (A-20261204-115456-b8eca29), P0C joined (A-20261203-221538-974ef8f) and P0K in the
P0L slot (as HANDOFF of batch 75 says; P0L stays read by A-20261201-125233-f505653). PK1 of 2026-12-03 14:21, UNCHANGED:
P0K's min J within 5 per cent of P0C's at t = 10, 20, 30, 40, 50 and P0K's first J <= 0 in code (82.5, 90.0]. Refuted in
favour of the cloud: P0K within 5 per cent of P0L's min J at t = 10-50. Otherwise a split, recorded as such.
Continuum check (decision 0089 item 4; scripts/continuum_ref.py, processors, 1 core). What I expect from reading
make_peak_ic.py and cosmo/ic/make_field.py before running anything:
- CR1: BOTH 1.4763 and 1.4695 have the box mean of psi_N removed. make_peak_ic.py:125 hands delta_N to make_field.build,
  which forms psi_N spectrally with the k = 0 mode set to zero (cosmo/ic/make_field.py:38-39) and the particle density
  rho_p = rho_m (1 + delta_N - 2 psi_N) from that zero-mean psi_N (make_field.py:117-119); make_peak_ic.py:140 records
  the removed mean, max|psi_N(tool) + 0.6 zeta| = 0.0018413 = 0.6 <zeta>. 1.4763 is the continuum value AT THE PEAK
  (r = 0: 1 + 0.4 mu + 1.2 mu - 1.2 <zeta> with mu = 0.3); 1.4695 is the same field at the mesh cell centres nearest the
  peak (r = sqrt(3) h/2 = 0.271; the mesh has no cell centre at the peak, make_peak_ic.py:39; id.json's delta_N_max and
  max_abs_psiN are mesh maxima). Without the removal: 1.4800 at the peak, 1.4732 at the nearest cell centre. Refuted:
  1.4695 reproduced only without the removal, or any of the four values off by more than 2e-4.
- CR2: the density the builder gives the central particle (tag 0 at the origin; the staggered lattice of odd ppc puts a
  particle on the peak) is the cubic-spline value of the zero-mean fields at the origin (make_field.py:117-119,
  cosmo_id.py:72-76), within 1e-3 of 1.4763; recovered from the data file itself (m of tag 0 in track.json over
  rho_m psi^6 J h^3) it agrees with that to 1e-6. Refuted: nearer 1.4695 than 1.4763.
- CR3: at fixed L the nearest-cell-centre value rises toward 1.4763 as h^2 (n = 64, 128, 256: about 1.4695, 1.4746,
  1.4759). Refuted: not monotone, or a limit other than the peak value by more than 2e-4.
- CR4: the central closed-Friedmann element reproduces the reader's 48.37 (1.4763) and 50.63 (1.4695) with its H0 =
  1.12625 (which I expect to be the analytic divergence) and CHECK.md's 49.05 with H0 = 1.1271 (finite-difference
  divergence), to 0.01. Refuted: off by more than 0.05.
If CR1-CR3 hold, the one reference is 1.4763 at the peak: the continuum the member samples (zero-mean psi_N is how the
data were built, and the only choice for which the box mean density is rho_m, the background's), evaluated at the
centre, where the central element and the probe particle sit; 1.4695 is a point 0.27 from the centre. The 4-7-point move
of the reader would then not be a convention of psi_N but the evaluation point. [JUDGEMENT until the run]

## 2026-12-05 08:21 PST (date printed 08:21:07) (lead of batch 77): P2C-a, the approved single test (decision 0089 item 4); prediction before the smoke test and the entry
What: P2p's 8-ppc data (A-20261201-172832-0d02a5e/P2p_mu0.3: 128^3 particles, 2x2x2 per root cell, staggered so that
one particle sits on the peak) on P0C's executable (scratch/core/exe/core_tracks-acf/athena_gpu, sha256 606aa112...)
and deck (inputs/peak_leak_pcs.athinput: pcs cloud, uniform spread, deposit_adaptive, deposit_ppc 2), P0C's arguments
(finder off, snapshots every 2.5, restart every 15), tlim 92.5. Name P2C-a ("a" for anta; the Delta list's P2C is the
same configuration on another machine and build). ONE job, priority 2, not a chain; the deposit_ppc = 16 variant is NOT
entered before this one is read.
Cost (measured, not estimated): P2p (cic, v0.10) 0.27 s per cycle on the card at 8 ppc (chain seg001: 2000 cycles in
540 s); P0C (pcs) against P0K (cic) at 1 ppc on the card 0.29 / 0.172 = 1.7. The processor smoke test below measures
the pcs/cic ratio at 8 and at 1 ppc on one core; card s/cycle of P2C-a ~ 0.27 x (8-ppc ratio) x (card/processor
correction from the 1-ppc pair). t = 60 needs ~6150 cycles, t = 92.5 ~9500 (dt 9.766e-3 after t ~ 7).
Smoke test (scripts/spread_p2c_smoke.sh, core/tracks-acf athena_cpu, 4 cores, 8 short runs):
- SC1: C8 (the member's start-up) exits 0 with nlim 1 and 6; no refusal of pcs + uniform with the 8-ppc data.
- SC2: pcs/cic cost per cycle on one core between 1.3 and 3.0 at 8 ppc; at 1 ppc within 30 per cent of the card's 1.7.
Prediction for P2C-a (a2_invariant.py --n 128, the lattice of P2p's reader A-20261202-200859-69ca8b4; probe = tag 0):
- PC1 (the resolution reading: the lateness falls with particles per root cell, the cloud shape matters little at the
  crossing): first J <= 0 in code (52.5, 62.5], probe tau in [48, 57] (P2p (55.0, 60.0], (51.39, 54.10]). Basis: P0C
  (pcs) and P0K (cic) at 1 ppc cross in the SAME snapshot (85.0, 87.5] although pcs leads by 3-5 code units mid-time
  (A-20261205-161846-7176a08); so pcs at 8 ppc should cross within one or two snapshots of P2p.
- PC1 is REFUTED (not a resolution effect of the particle count at fixed deck) if P2C-a's first J <= 0 is at or after
  code 80 (with P0C, 1 ppc, (85.0, 87.5]); anything in (62.5, 80) is a split, recorded as such.
- PC2 (mid-time, for a job cut by its wall before the crossing): at t = 10, 20, 30, 40 P2C-a's min J (n = 128) lies
  BELOW P2p's (pcs leads cic at 1 ppc: P0C below P0K by 4, 13, 23, 32 per cent at t = 10, 20, 30, 40) by 0-35 per cent.
  Refuted: above P2p's by more than 5 per cent at any of them, or below by more than 50 per cent.
- Lateness of P2C-a is quoted against BOTH continuum references (A 1.4763 at the peak: crunch 48.36-49.05; B 1.4695 at
  the cell centre: 50.63-51.36; run A-20261205-161711-036e9f1) until the orchestrator accepts one.
Disk: P2p's run directory (du, 08:22 PST) 14 GB: 22 snapshots of 151 MB (128^3 particles) and 10 GB of restart files.
P2C-a at snapshots every 2.5 to t = 92.5 (38 x 151 MB = 5.7 GB) and restart files every 15 (about 7 x 1.25 GB): about
15 GB, far below the 0.15 TB per entry. Card memory 10.8 GiB (P2p's peak 10781 MiB; fits a 40 GB A100).

### Outcome PK1 (reader A-20261205-161116-f2ce0d8, a2_invariant.py --n 64, fig_a2x.png looked at; pair A-20261205-161846-7176a08, spread_partial.py with P0K in the S slot, fig_spread_partial.png looked at) - 08:23 PST
- P0K's first J <= 0 in code (85.0, 87.5] (min J +3.5e-6 at 85.0, -1.4e-6 at 87.5), probe tau (74.25, 75.18], t/t_H by
  the probe 7.646-7.741; the central J one snapshot later, (87.5, 90.0]. Lattice one-to-one at every snapshot.
- P0K EQUALS P0L: at every snapshot P0L has (t = 10, 20, ..., 90) P0K's min J agrees with P0L's to 1.3e-14 (t = 10)
  growing to 2.8e-13 (t = 80) relative, and the probe tau to 1e-14 (A-20261205-161846-7176a08, spread_partial.json;
  rows printed in the session). Two card executables five releases apart (core-v0.6, core-v0.13) give the same
  evolution to round-off on this cic deck. [VERIFIED for this deck and these two builds]
- PK1 FAILED as written: P0K is NOT within 5 per cent of P0C at t = 10-50 (P0K above P0C by 4.2, 15.5, 29.4, 46.2, 69.6
  per cent at t = 10, 20, 30, 40, 50). Its refutation clause "in favour of the cloud" is MET to round-off (P0K within
  3e-13 of P0L at t = 10-50). Its crossing clause holds ((85.0, 87.5] inside (82.5, 90.0]). Why my prediction failed: I
  argued that a wider cloud should delay the collapse and so attributed P0C's 4-5-unit mid-time lead over P0L to the
  build; the cubic cloud ADVANCES the mid-time collapse at one particle per root cell. [VERIFIED: one member each, but
  the build-to-build agreement at 1e-13 bounds card scatter and build together far below the cloud's effect]
- Consequences: (1) question (vi) is answered: P0C's mid-time lead over P0L is the cloud's (pcs against cic), not the
  build's; (2) RISKS 81's concern does not apply between core-v0.6 and core-v0.13 on this cic deck, so P2p (cic,
  core-v0.10) against P0L (cic, core-v0.6) is very probably a within-physics pair [JUDGEMENT: v0.10 not run on this
  deck]; (3) P0K refines P0L's crossing: P0L's own snapshots are 10 apart ((71.95, 76.00] in probe tau), P0K's 2.5
  apart give (74.25, 75.18] for the same evolution; (4) at the crossing the cloud does not matter within one snapshot
  (P0C and P0K both (85.0, 87.5]): the cubic cloud's mid-time lead closes from 5.1 units at t = 55 to 3.3 at t = 85.

### Outcome CR1-CR4 (run A-20261205-161711-036e9f1, continuum_ref.py, fig_continuum_ref.png looked at) - 08:23 PST
- CR1 HOLDS. Continuum at the peak with the box mean of psi_N removed 1.476317 (= 1 + 0.4 mu + 1.2 mu - 1.2 <zeta>,
  <zeta> = 0.0030689); at the cell centres nearest the peak (r = 0.2706) 1.469529 = 1 + id.json delta_N_max
  (0.1175793) + 2 max_abs_psiN (0.1759748) to 1e-9: id.json's maxima are mesh values of the ZERO-MEAN psi_N. Without the
  removal 1.4800 at the peak and 1.4732 at the cell centre. The box mean of 1 + delta_N - 2 psi_N is 1.000000 with the
  removal and 1.003683 without. So the fresh reader's attribution ("1.4695 without the box-mean removal") is not what
  the data hold: BOTH numbers remove the mean; they differ in the point where the density is taken. [VERIFIED]
- CR2: the cubic spline of the zero-mean fields at the peak (what make_field.py:117-119 gives the particle there)
  1.476301, 1.6e-5 below the peak value (holds). The density recovered from the data file for tag 0
  (m / rho_m psi^6 J h^3 with fields.bin's psi) 1.475786: 5.2e-4 below the spline value, so the 1e-6 clause FAILED as
  written; it is nearer 1.4763 than 1.4695 by a factor 12 (the substantive clause holds). The ratio m / (rho_m rho_p W
  psi^6 J h^3) over all 262144 particles has median 0.99998 and spread 4.7e-4, tag 0's 0.99965: the masses were not
  formed with fields.bin's psi to better than a few 1e-4 [JUDGEMENT: the builder's outer loop stopped at a change of
  psi of 2.6e-5 (id.json outer_last_change_of_psi) and rescales the masses after each pass (make_field.py:150); not
  tested further].
- CR3 HOLDS: nearest-cell-centre value 1.469529, 1.474611, 1.475890 at n = 64, 128, 256 (fixed L = 20), linear in h^2
  toward 1.4763 (figure panel b).
- CR4 HOLDS: crunch of the central closed-Friedmann element 48.365 (1.4763, H0 = 1.12625, the reader's, which is the
  analytic divergence), 49.045 (1.4763, H0 = 1.1271, CHECK.md's finite-difference divergence), 50.627 (1.4695,
  1.12625; the reader's 50.63), 51.363 (1.4695, 1.1271); with the mean kept at the peak 47.21-47.86.
Reference named [JUDGEMENT, the lead's, not yet read by a second agent]: A = 1.4763 rho_m at the peak, crunch
48.36-49.05 (the spread is the divergence of the slice, analytic or finite-difference). Reasons: (i) the builder's
psi_N has zero box mean by construction (make_field.py:38-39) and the particle densities are formed from it
(make_field.py:117-119), so the matter and the metric the member starts from are those of the zero-mean continuum, and
only with the removal is the box mean density rho_m, the background's (1.000000 against 1.003683); (ii) the central
element and the probe particle sit at the peak (r = 0), not at the cell centre r = 0.27; (iii) the cell-centre value
tends to the peak value as h -> 0 (CR3), so 1.4695 is a resolution property of the 64^3 mesh, i.e. part of what the
lateness measures, not part of the reference. Until the orchestrator or a second reader accepts this, every lateness
against the continuum is quoted as the bracket over A and B (B = 1.4695 at the cell centre, crunch 50.63-51.36):
P0L 40.1-57.1 (A alone 46.7-57.1), P0K 44.6-55.4 (A 51.4-55.4), P0C 45.0-56.1 (A 51.9-56.1), P0S 30.8-41.3 (A
37.0-41.3), P2p 0.0-11.9 (A 4.8-11.9) per cent (run A-20261205-161711-036e9f1, lateness_percent).

### Smoke test, first half (run A-20261205-162138-0300b77, nlim = 1 members finished) and the entry of P2C-a - 08:31 PST
- SC1 HOLDS: C8 (P2p's 8-ppc data, pcs uniform, P0C's deck on core/tracks-acf athena_cpu) exits 0; no refusal.
- Cost (one core, nlim = 1, start-up plus one cycle, wall): K1 2:26, C1 3:00, K8 3:12, C8 7:40. The pcs surplus is 34 s
  at 1 ppc and 268 s at 8 ppc: it scales with the particle count (x7.9 for x8 particles). On the card the pcs surplus at
  1 ppc is 0.29 - 0.172 = 0.12 s per cycle (P0C against P0K); scaled by 8: P2C-a ~0.27 + 0.96 ~ 1.2 s per cycle
  [ESTIMATE; the nlim = 6 members measure the per-cycle ratio]. A 56-minute job then makes ~2800 cycles and reaches
  t ~ 21-31 (P2p: cycle 2000 at t = 17.0, dt 9.77e-3 after): it will be CUT long before PC1's window (55-62.5).
- Amended before the entry (nothing has run on the card): PC1 cannot be judged by this job; it is judged only if the
  orchestrator approves its continuation from its own restart files on the same executable (about 2.2 more card-hours
  to t = 62.5, 3.2 to t = 92.5 [ESTIMATE]); asked in the outbox. PC2 is what this job can judge, at t = 10 and 20 (and
  30 if reached). Restart files every 5 code units (~10 minutes of wall) so that a continuation loses little.
- Entered: ONE job, priority 2, wall 1 hour, athena -t 00:56:00, list lists/spread_p2c.list.

### Outcome SC1, SC2 (run A-20261205-162138-0300b77 closed: 234 files, 18 GB; smoke.json) - 08:59 PST
- SC1 HOLDS (all eight members exit 0; C8 = P2C-a's start-up, no refusal).
- Cost per cycle on one core (nlim 6 minus nlim 1, over 5 cycles): K1 101.8 s, C1 108.9 s, K8 127.2 s, C8 215.2 s.
  pcs/cic 1.69 at 8 ppc (SC2's 1.3-3.0 HOLDS) and 1.07 at 1 ppc: SC2's second clause ("within 30 per cent of the card's
  1.7") FAILED: on processors the mesh dominates a cycle, on the card the deposit does, so the processor ratio does not
  carry to the card. The per-cycle pcs surplus grows 12.6-fold from 1 to 8 ppc (7.0 s to 88.0 s) [VERIFIED, one core,
  load ~25 on the machine].
- What this means for q0183 [ESTIMATE]: the card's s/cycle for P2C-a lies between P2p's 0.27 x 1.69 = 0.46 (if the card
  ratio at 8 ppc were the processor's) and 0.27 + 0.12 x 12.6 = 1.8 (if the card surplus grew like the processor
  surplus): a 56-minute job reaches t ~ 16 to ~69. The 08:31 statement "cut at t ~ 20-30" was the middle of that band,
  not a bound; PC1 MAY be judged in this job if the card cost is at the low end. Nothing else changes: PC1 and PC2 stand
  as written at 08:21.
- Disk: 18 GB (eight 8- and 1-ppc members each wrote a particle snapshot and restart files), not the "under 2 GB" of
  the registration's purpose and DISK.md's first batch-77 line; corrected there.

## 2026-12-06 06:00 PST (date printed 06:00:18; first written as 06:02) (lead of batch 78): q0183 (P2C-a) closed; what its reading can judge, written before the reader runs
Facts. q0183 = run A-20261205-171255-c7546e2, job 6258, COMPLETED after 00:56:03 in Slurm, "Terminating on wall clock
limit" at t = 46.993 (cycle 5067), exit 0, peak card memory 10781 MiB; closed today 05:54 PST with nrpic-run finish (231
files, 16.08 GB, checksummed). Snapshots peak.part.00000-00018 (t = 0-45, every 2.5); restart files peak.00000-00010
(every 5 code units, the last at the wall cut, t = 46.99). Card cost 0.63 s per cycle from t ~ 20 on (0.72 at the start;
athena.log), inside the smoke test's band 0.46-1.8 [VERIFIED from the log]. Rulings: decision 0090 item 8 (continuum
reference A = 1.4763 rho_m at the peak, accepted; continuation approved up to 3.2 card-hours at priority 2).
What this reading judges, unchanged from 2026-12-05 08:21 (PC2) and 08:59 (PC1 only if the crossing is reached):
- PC2 at t = 10, 20, 30, 40, AS WRITTEN: P2C-a's min J (a2_invariant.py --n 128) BELOW P2p's (A-20261202-200859-69ca8b4,
  same lattice) by 0-35 per cent; refuted if above by more than 5 per cent at any of them or below by more than 50.
- PC1 cannot be judged: the job stopped at t = 46.99, before its window (52.5, 62.5]. One clause CAN fail now: if
  P2C-a's first J <= 0 lies at or before t = 45 (an earlier crossing than PC1's window, which PC1 did not foresee), PC1 is
  refuted on the early side and recorded so.

### Outcome PC2 (reader A-20261206-140044-af63d85, a2_invariant.py --n 128, fig_a2x.png looked at; comparison A-20261206-140412-4eab712, p2c_compare.py, fig_p2c_compare.png looked at) - 06:05 PST (date printed 06:05:05)
- No J <= 0 to t = 45 (min J forward 0.0153 at t = 45.0, centred 0.0203; lattice one-to-one at every snapshot; W_max 4.14).
  PC1's early-side clause does not fail; PC1 itself is not reached (cut at 46.99).
- PC2 FAILED, REFUTED as written at every time: P2C-a's min J is ABOVE P2p's by +20.3, +49.2, +99.7, +252 per cent at
  t = 10, 20, 30, 40 (refutation clause: above by more than 5 per cent). At equal min J P2C-a LAGS P2p by 2.0, 4.3,
  6.2, 7.7, 8.5 code units at t = 10, 20, 30, 40, 45 (lag still growing, ~0.8 per 5 units at the end). At 1 ppc the same
  pair of clouds goes the other way: P0C (pcs) LEADS P0K (cic) by 0.8, 2.8, 4.1, 4.8, 5.1 at t = 10-50 (min J 4-41 per
  cent below). [VERIFIED, one member each; the two pairs differ in the particle count only (decks peak_leak vs
  peak_leak_pcs differ in deposit_shape and deposit_cap_spread = uniform, which is the legacy spread for cic: P0K = P0L
  to 3e-13); builds: P2p core-v0.10, P2C-a core/tracks-acf (sha256 606aa112...), P0K core-v0.13, P0C core/tracks-acf;
  v0.6 and v0.13 agree to 3e-13 on the cic deck, v0.10 not run on it (JUDGEMENT that it agrees too)]
- Why my prediction failed: I carried the SIGN of the cloud's effect from 1 ppc to 8 ppc. It reverses: the cubic cloud
  advances the collapse at one particle per root cell and delays it at eight. Cause NOT named (no run in which a cause
  could have failed). Candidates, untested [JUDGEMENT]: the 8-ppc lattice reaches finer levels under the level cap
  (deposit_ppc 2) where the cubic cloud's wider support smooths the central peak more; at 1 ppc the linear cloud's
  lattice noise (the sawtooth) lowers the central density it deposits.
- Defect of the figure (cosmetic, not rerun): the right panel's title is cut at the right edge.
- Consequence for item (c): the lateness against particles per root cell cannot be read from P2p alone; at 8 ppc it
  depends on the cloud by about 8.5 code units at t = 45 already; P2p's lead over P0K at the crossing is 25-32.5 units
  (P2p first J <= 0 in (55, 60], P0K in (85, 87.5]), so the cloud is a quarter to a third of the particle-count effect
  at 8 ppc, and of the opposite sign to the cloud effect at 1 ppc. (Sentence corrected at 06:07: first written garbled.)

## 2026-12-06 06:06 PST (lead of batch 78): prediction before the continuation of P2C-a (decision 0090 item 8)
What: P2C-a continued from its own newest restart file (A-20261205-171255-c7546e2/P2C/rst/peak.00010.rst, t = 46.99,
written at the wall cut; the .prt with block NRPDEP01 beside it) on the SAME executable (core/tracks-acf athena_gpu,
sha256 606aa112..., checked against the run's batch.list.exe), tlim 92.5 as stored, snapshots every 2.5 as stored;
restart output every 9 code units instead of 5 (output7/dt = 9.0 on the command line; 922 cycles = 9.7 minutes at the
measured 0.63 s per cycle) to keep the disk at ~10 GB. ONE job of one hour (athena -t 00:56:00), priority 2, not a chain:
4660 cycles to t = 92.5 at 0.63 s = 49 minutes [ESTIMATE from athena.log; constant from t = 20 to 47]. If cut before
its crossing, ONE more single job from its newest restart file (total within the 3.2 card-hours of 0090 item 8).
PC1 stays AS WRITTEN (08:21 yesterday): first J <= 0 in code (52.5, 62.5] holds; at or after 80 refutes; (62.5, 80) is
a split. After PC2's refutation I expect it to FAIL as a split: PC1' (written now, before the run): P2C-a's first
J <= 0 in code (62.5, 75.0], i.e. 7.5-15 units after P2p's (55, 60], since the lag at equal J is 8.5 at t = 45 and
still growing; its probe tau ~ (58, 70] and its lateness against the continuum reference A (1.4763 rho_m at the peak,
crunch 48.36-49.05; decision 0090 item 8) between P2p's 4.8-11.9 and P0C's 51.9-56.1 per cent, ~20-45 per cent.
Refuted: first J <= 0 at or before 62.5, or after 77.5. The run is a no-op for the physics of restarts (deposit_adaptive
continued exactly from core-v0.10 on, from its own files, one rank).
Disk: ~10 GB (restart files at t = 54, 63, 72, 81, 90 and the final one, 6 x 1.19 GB; 19 snapshots x 151 MB); /data
had 3047 GiB free at 05:53 PST. A gate waits for it (G2 condition (c); decision 0090 items 8 and 12).
