# draws/check journal (Track E helper, batch 74)

Second-agent check of the two-draw ensemble of release core-v0.13 (`<scalar_field> noise_draws`),
decision 0080 item 2(c). Processors only, at most 6 cores, 0 card-hours.

## Entry 0 (2026-12-03 14:15 PST): order of work

Merged main (2cfc1e73d). Read before writing my derivation: CLAUDE.md, CHARTER to "Owners",
decisions 0010, 0016-0019, 0080; the knowledge base's reading of the papers
(`origin/kb/main:tracks/kb/lead_b68/DRAWS.md`); the lead's `stage/DRAWS.md` and `draws/JOURNAL.md`.
NOT read yet: core's `JOURNAL-noise-draws.md`, `coord/INTERFACES/noise_draws.md`,
`coord/INTERFACES/rng.md` section 6.2 (changed by the release), the source. `DERIVATION.md`
is committed first.

## Entry 1 (2026-12-03 14:19 PST; time corrected from date): prediction for the Monte Carlo check of the algebra

Run: `scripts/mc_derivation.py` (numpy, one core, seconds). Lattice 16^3 in index space, a
complex (u, p) per |k| chosen at random with a fixed Im(u p^*) per shell, three ensembles: (i),
(ii) in the operator form (2.2), (ii) in the form (7.2) with the first draw kept.
Prediction: every number of the formulas of DERIVATION.md sections 3-5 and 9 items 5-6 is met
within 4 Monte Carlo standard errors: power per mode equal in the three; Im of the per-mode
cross-spectrum on H = Im(u p^*) in (i), 0 in both forms of (ii); same-point covariances equal;
<Pi d_x phi> mean and variance of (5.2); coherence 1 vs cos^2; Var Re(phi Pi^*) Re^2 vs
Re^2 + Im^2/2. The two forms of (ii) agree with each other within 4 s.e. on every statistic.
Refuted by any statistic beyond 5 s.e.

Outcome of entry 1 (run E-20261203-222116-6e4a389, `results/mc_derivation.json` there, figure
`fig/fig_mc_derivation.png` looked at): HOLDS. 4000 realisations, 128 modes on H. Power per
mode over |u|^2: 1.0032, 1.0008, 1.0045 for (i), (ii) operator form, (ii) first draw kept
(largest 3.2 s.e., the kept form shares the alpha of (i), whose sample is high by 2.3 s.e.);
Im of the per-mode cross-spectrum over Im(u p^*): 1.0032 (i), 0.0009 and -0.0005 (ii); per-mode
coherence 1.0000 (i) against formula 1, 0.3473 and 0.3488 (ii) against 0.3487; Var Re(phi Pi^*)
over formula 1.006, 0.999, 1.008; box mean of Pi d_x phi -468.0 against formula -465.4 (z =
-0.8) for (i), +1.1 and +0.4 against 0 (z = 0.5, 0.2) for (ii); its variance over formula 0.98,
0.97, 1.03; the real-space FFT reading of (5.1) equals the mode sum to 4.6e-16. Largest z of the
bulk statistics 3.2 (prediction: < 4). Paired correlation E[phi^(i) phi^(ii)*] = u u_r to 0.045
(sampling).

## Entry 2 (2026-12-03 14:25 PST; time corrected from date): core's derivation and source read against mine

Read after the commit of DERIVATION.md (907ced03c): `origin/core/noise-draws:tracks/core/
JOURNAL-noise-draws.md` entries 2-11, `coord/INTERFACES/noise_draws.md`, the source
`athenak/src/scalar_field/scalar_field_draws.cpp` (whole) and the hooks in
`scalar_field_noise.cpp` (NoiseInit 385, NoiseDrawAlpha 524-549, NoiseSynthesize 726-800,
NoiseStage 807-835, NoiseFieldsOfState 919-927), `scalar_field_multi.cpp` 630-633,
`scalar_field_noise_tensor.cpp` 215-269, 365-372, 700-760, `scalar_field_slice.cpp` 95-235,
`utils/rng_mesh.hpp` 96-125. Term by term in CHECK.md section 2; source findings in section 3.
Summary: core's (1) is my (7.2); its (2) is my (5.2); its tensor and several-field statements
are my section 8; its 2.3 is my section 6 (core adds level 2: stopped). Core's text has what I
have not: the sign pair, restart, level 2. Mine has what core's has not: the odd-derivative
one-point moments (core's and decision 0080's "every one-point moment of any first-order
fields is the same" is true for parity-even quantities only; <Pi d_a phi> itself is a one-point
moment that differs), the unequal-time spectra, the per-mode coherence and the scatter of the
cross-power estimator, the self-conjugate modes. No disagreement in any formula.
Source: the three two-draw syntheses compute Re(X) A + i Im(X) B exactly (draws.cpp 218-219,
253-254, 289-290 against the pair lines noise.cpp 769-770); second-draw keys dof | 256 on the
streams of the first draws, same entity and epoch (scalar) or step 0 (tensor, as its first
draws), scaled by sqrt(1/2) as the first: E|B|^2 = 1; every kicked scalar quantity (Pi, Khat,
At_ij) and the three passes of the slice (A, B, Psi -> phi, Pi, Khat, chi) share one shell factor
per stage times a REAL projector, so one (A, B) per mode; the tensor polarisation table of the
second draw is a copy of the first's formulae (FirstSymbol = DrawsFirstSymbol, e1/e2 identical);
pair keeps the three original bodies (early return only for non-pair). Findings: none that
changes a number; three of wording or record (CHECK.md section 3).

## Entry 3 (2026-12-03 14:27 PST; time corrected from date): predictions for my runs, before any of them

Runs: list `inputs/check.list` (50 members) on the release processor executable
`.work/build_cpu_v13/src/athena`, decks `inputs/sr_check.athinput` (= sr_stochastic with con_signed
and noise_draws in the deck) and `inputs/ut_check.athinput` (= usr_stochastic_tensor to t = 1),
seeds 20261301-20261308. Reader `scripts/check_read.py` (mine: own NRSFDMP2 and .modes parsers,
own FFT with the cell-centre phase, own slice transfer from the .modes record and the slice
formulae of scalar_field_slice.cpp).

Slice members s* (all 1067 modes on H at full amplitude, slice_window = false, t = 0 dump):
- S1 pair: the (xi, eta) solved per mode from (phi_k, Pi_k) with T^f, T^P of the slice satisfy
  eta = xi to 1e-6 of the rms draw. Refuted if not: then my transfer or phase is wrong.
- S2 independent: xi equals the pair member's alpha of the same seed to 1e-6 (the first draw is
  kept); |eta - xi| of order one.
- S3 equal: every output file except the log identical bytes to the pair member.
- S4 draws of the independent members (8 x 1067 = 8536 per statistic): <|eta|^2> = 1 within 3
  s.e. (0.011), <xi eta^*> and <eta eta> within 3 s.e. of zero (0.008 each part), correlation of
  |xi|^2 and |eta|^2 within 0.033 of zero, Re eta and Im eta each N(0, 1/2) (Kolmogorov p > 0.01),
  eta of one seed uncorrelated with xi and eta of the others.
- S5 per-mode coherence of (phi_k, Pi_k) per shell: pair > 0.999999; independent = cos^2 arg(T^f
  T^P^*) per shell within sampling (8 seeds x modes of the shell).
- S6 box mean <Pi d_x phi> (real space, spectral derivative): every run equals its own mode sum
  2 k Im-form with its own draws to 1e-8; seed mean of pair within 3 s.e. of the ensemble formula
  -2 sum_H k_x Im(T^f T^P^*) and more than 5 s.e. from zero; independent within 3 s.e. of zero.

Evolved members e* (slow roll to t = 2, kicks on; dumps 0, 1, 2 at t = 0, 0.98, 1.96):
- E1 power per shell of phi and Pi: independent over pair consistent with 1 (pooled chi-square of
  the shell ratios against their sampling errors, chi2/dof < 2).
- E2 per-mode coherence at t = 1.96, shells with W > 0.5: pair > 0.99; independent = cos^2 of the
  phase of the pair members' ratio r_s = Pi_k / phi_k within 0.05.
- E3 Im of the shell cross-spectrum on H: independent within 3 s.e. of zero (chi2/dof < 2);
  pair at its rank-one value.
- E4 <Pi d_x phi>: pair seed mean within 3 s.e. of 2 sum_H k_x Im-form built from the INDEPENDENT
  members' power per shell and the pair members' phase (not circular per run); many s.e. from zero
  (core: -23 one-draw scatters at t = 1.96); independent within 3 s.e. of zero.
- E5 con.hst column 22: <M_x> / (8 pi <Pi d_x phi>) within 2 per cent of 1 for the pair members at
  t = 1.96.
- E6 equal ee1: every output file but the log identical bytes to ep1.

Tensor members t* (both sectors, t = 0, 0.5, 1):
- T1 .sf.tens.hst columns 5/3 and 6/4 (realisation sums over mesh variances): within 1e-3 of 1 at
  t = 0 and 1e-2 at t = 1 in both ensembles (this reads the two-draw weight with t_betax).
- T2 box mean of At_ij d_x gt_ij (odd-derivative bilinear of the tensor and scalar sectors): pair
  four of four seeds one sign at t = 1 and |mean| > 3 s.e.; independent within 3 s.e. of zero.
  [weakest prediction: four seeds; size not computed beforehand]
- T3 power of gtTF (column 3) independent over pair within the seed scatter.
- T4 equal te1: identical bytes to tp1.

Item 5 of the task (the open number of stage/DRAWS.md row 2, from the lead's eight seeds, not new
seeds): my reader on the lead's members (E-20261202-124925-ab2a243 fp/fm, E-20261202-220215-015ea59
ip/im), dump 4: I expect to reproduce the lead's var(phi) paired difference -2.97 +- 1.21 per cent
to 0.1 per cent (same data). From the derivation, the paired difference of the variance of a frozen
first-order field has per-seed sd = sqrt(8 sum_H |T|^4 sin^2 theta)/(2 sum_H |T|^2), theta the
phase of the coarse-grained mode in the code's convention (Var Delta|phi_k|^2 = 2|T|^4 sin^2 theta);
I evaluate it from the .modes record at N_f with the window. Prediction: the derived per-seed sd is
within a factor 1.5 of the observed 3.4 per cent; the -2.97 per cent is then |z| < 3 against the
derived s.e. Refuted if |z| > 3 against the derived s.e.

## Entry 4 (2026-12-03 14:38 PST): outcomes of entry 3

Runs: members E-20261203-222814-03f48b1 (50 of 50 rc = 0, 6 cores, about 7 min); readings
E-20261203-223550-67906ea (slice), E-20261203-223553-a3667c9 (evolved), E-20261203-223556-bb21e38
(tensor), E-20261203-223350-ed897b0 (lead's members). Figures fig_slice, fig_evolved, fig_tensor,
fig_vzeta looked at.

- S1 HOLDS: pair eta = xi to 6.8e-9 of the rms draw (my transfer and phase are right).
- S2 HOLDS: independent xi = pair alpha of the same seed to 3.1e-9; |eta - xi| rms 1.37-1.44 (sqrt 2).
- S3 HOLDS: equal, 4 of 4 files identical in all 8 seeds.
- S4 HOLDS: <|eta|^2> = 0.978 +- 0.011 (-2.0 s.e.); <xi eta^*> = (-0.0060, +0.0062), <eta eta> =
  (+0.0029, +0.0101), s.e. 0.0077; corr(|xi|^2, |eta|^2) = -0.010; Kolmogorov p 0.82, 0.34; largest
  cross-seed correlation 0.070 (s.e. 0.031, the largest of 112).
- S5 HOLDS: pair coherence >= 1 - 3.2e-11; independent minus cos^2 of the transfer: mean +0.004
  over 54 shells, largest 0.15 in a shell of 6 modes (rough z <= 1.4).
- S6 HOLDS: real space = own draw sum to 3e-12 (pair), 5e-13 of the scatter (independent); pair mean
  on the formula at z = 0.59 and 76 s.e. from zero; independent at z = 0.53.
- E1 HOLDS: chi2/dof 0.74 (t = 1.03) and 1.08 (t = 2.0), 94 shell ratios each.
- E2 FAILED AS WRITTEN, not refuted: three shells per dump (3-12 modes) deviate from cos^2 of the
  pair phase by 0.05-0.21; mean deviation -0.0001 and -0.003, rough z rms 0.48 and 0.44, at most 1.96.
  The bound 0.05 per shell ignored the sampling of small shells. Pair coherence >= 1 - 1.0e-7 held.
- E3 HOLDS: Im of the independent members' shell cross-spectrum chi2/dof 0.96, 0.97.
- E4 HOLDS: pair -6.45 and -24.87 one-draw sd (formula from the independent power and the pair
  phase -5.90 and -24.72, z = -1.57 and -0.43); independent +0.015 and -0.064 sd (z = 0.06, -0.26);
  identity residual <= 1.2e-10 sd.
- E5 HOLDS: <M_x>/(8 pi <Pi d_x phi>) = 1.0020-1.0041 (t = 1.03), 1.0002-1.0009 (t = 2.0). Not
  predicted, noted: no isotropic residual of <M> in the independent members at t <= 2.
- E6 HOLDS: 8 of 8 files identical.
- T1 HOLDS: col 5/3 and 6/4 = 1 to < 1e-6 at t = 0; 0.992-0.998 at t = 1, both ensembles.
- T2 HOLDS: pair 4 of 4 positive at t = 0.54 and 1.0 (17.9, 22.6 s.e.; 3.3 at t = 0); independent
  -0.46 and -2.59 s.e. (four seeds; inside the bound of 3, the closest call of the set).
- T3 HOLDS: mesh <gtTF gtTF> at t = 1, means 2.98e-11 (pair) and 2.99e-11 (independent).
- T4 FAILED: te1 against tp1, 11 of 12 files identical; `usrt.sf.tens.hst` columns 5-6 differ in 11
  of 22 rows by <= 2.8e-16 relative. Cause read in the source after the run: line 755 of
  scalar_field_noise_tensor.cpp routes `equal` through DrawsTensorRealised (another order of the
  products). Finding F2 of CHECK.md; no physics.
- Item 5 HOLDS: var phi -2.969 +- 1.212 per cent (the lead's number reproduced; var Pi the same);
  observed per-seed sd 3.43 per cent, derived 3.77 (factor 1.10); derived s.e. 1.33, z = -2.22.
  Weighted sin^2 of the frozen phases 0.74: the paired design has a larger sd than one member (3.10).
Not done: no new seeds; several fields, restart, MeshBlocks, kick option and card with two draws not
run by me.
