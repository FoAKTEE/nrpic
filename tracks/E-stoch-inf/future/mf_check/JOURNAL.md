# Journal of future/mf_check (Track E's independent check of core's several scalar fields)

Helper mf_check of E-stoch-inf, batch 51a, 2026-12-01. Predictions before each run, outcomes after,
failed predictions kept. Executable under test (read-only): `scratch/core/exe/core_multi-field/athena_cpu`
(COMMIT 1bf92df8). Tensor candidate for bytes: `scratch/core/exe/core_noise-tensor/athena_cpu`.

## Entry 1 (11:15-11:24 PST): set-up and the derivation first

- Read: CLAUDE.md, CHARTER to "Owners", decision 0062, SPEC_MULTIFIELD.md, the review's B5, core's interface
  `multi_field.md` (sections 1 to 9; this states the disagreement and core's formulas) and the release's slice
  (`coord/INTERFACES/scalar_field_2.md` section 2). NOT read: core's journal entry 1.5, core's analysis scripts.
- Derived the linearised Hamiltonian and momentum constraints for n fields on a slice with gt_ij = delta_ij and
  At_ij = 0 (`DERIVATION.md`). Result before any run: such a slice satisfies both constraints at first order iff
  psi is the Bardeen potential of the comoving density (Poisson equation), for any trajectory; the reading of
  SPEC section 4 (Psi = -eps1 H a^2 (W R)'/k^2 with the adiabatic R) differs by
  -(8 pi a^2/k^2) W sum_I (Pi'_perp)_I Q_I and leaves dH = 32 pi W sum_I (Pi'_perp)_I Q_I at first order.
  This agrees with core's statement. Core's dPi_I formula is the time shift of the flat-gauge data exactly.
- Tools: `mfref.py` (own reference; imports only Track E's twofield_ref, philox_ref), `make_cases.py` (decks
  S2, M4, T3 with own mode files), `mfcheck.py` (analyses). Nothing of core's python/nrpic is imported.

## Entry 2 (11:27 PST): prediction of item 1 (the slice on a turning trajectory), before the AthenaK run

Decks (run E-20261201-192454-4384cb9, `inputs/`): S2 = two fields, V = (phi1^2 + 81 phi2^2)/2 + 3 phi1 phi2
(model units), slice at N* = 35.5 where the trajectory turns at 0.526 H, eps1 = 0.164; Bunch-Davies mode files of
my reference (31 shells, nmax2 = 36), seed 20261201, 32^3. Reference numbers on the deck's own realisation (run
E-20261201-192718-95ad726): the specification's slice (Psi from (W R)') leaves an odd (first-order) Hamiltonian
residual of rms 0.194 of the largest first-order term (the dK term), equal to the closed form 32 pi W Pi'_perp.Q
within 7e-16; its Psi differs from the comoving-density Psi by 25 per cent rms; core's form leaves 1.9e-16
(rounding), both forms satisfy the momentum constraint exactly.

Run: S2 to t = 0.5 with `noise_mode_scale` = +1 and -1 (list `inputs/smoke.list`), dumps at t = 0.

Prediction (core's slice is the right one): the odd part of the code's own H field at t = 0 is below 1e-6 of the
largest first-order term (core reports 6e-9 on its deck; my bound allows rounding and the mismatch between the
code's Ricci operator and the stencil symbol of the slice); my own linear H on the dumped odd fields with the
sixth-order stencil k^2 below 1e-6 and with the continuum k^2 at the level of (k2_stencil - k^2)/k^2 (about 1e-5 at
|n| = 1 on 32^3); the dumped Psi equals core's form per mode within 1e-6 and differs from the spec form by
about 25 per cent; the odd part of M_i below 1e-6 of 8 pi |sum Pi grad dphi|.
Refuted if: the code's odd H is above 1e-3 of the largest term (then the slice is not the comoving-density one, or
my derivation is wrong; the spec form would give 0.19), or the dumped Psi matches the spec form instead.

Outcome of entry 2 (11:29 PST; runs E-20261201-192730-aee6734 (AthenaK, S2 +1/-1), analysis
E-20261201-192843-69d6fdb, figure `fig_slice_S2.png` looked at): prediction HELD.
- Code's own H at t = 0, odd part: 1.6e-9 of the largest first-order term; odd M_i: 7.0e-10 of 8 pi |sum Pi grad dphi|.
- My linear H on the dumped odd fields: 1.8e-11 (sixth-order stencil k^2), 8.4e-8 (continuum k^2; the stencil
  mismatch, largest at |n| = 1 where W = 1/2); my M1: 9.4e-12.
- The dumped slice per mode against my reference with core's form (comoving density): Psi 8.0e-13, dK 5.6e-12,
  dphi1 3.1e-11, dPi1 1.6e-13, dphi2 4.0e-13, dPi2 9.2e-13 (rms-weighted); against the spec form: Psi 0.22,
  dK 0.095, dPi2 0.19. The gauge-invariant Q_I of the dump equals my W Q_I (my mode file, my draws: Philox
  re-implementation, dof 0 and 3) within 3.6e-11 and 8.7e-13: the slice and the draws of quantum mode 2 are
  the specification's.
- The spec form on this realisation: 0.20 of the largest term (closed form 32 pi W Pi'_perp.Q).
Verdict: the code's slice satisfies the linearised constraints on a turning trajectory to rounding; the
specification's section 4 wording ("the adiabatic combination R for the metric") would not (first-order residual
0.2 of the terms at turn rate 0.53 H). Core is right; SPEC section 4 needs an amendment (CHECK.md).

## Entry 3 (11:32 PST): predictions of item 2 on the coupled deck S2 (list `inputs/list_s2.list`), before the runs

Runs: S2 to t = 3 (about 2.9 e-folds; dumps every 0.5 with the noise fields) at mode scales +1, -1, +0.5, -0.5;
negative control `noise_pi_sign = -1` at +-1; quantum mode 1 flipped alone (`noise_mode_scale_1 = -1`).
Predictions:
- P3.1 (kick fields, contraction): the dumped I_1, I_2 and J = sum Pi_b,I I_I at every dump equal my synthesis
  L^-1.5 sum_H 2 Re[sum_alpha src_I^alpha a^alpha e^{ik.(x-x0)}] built from the src column of the code's own
  `.modes` record and my draws within 1e-10 rms-relative. Refuted by anything above 1e-6 (wrong draws, wrong dof
  of mode 2, a per-field draw, wrong sign or weight in J).
- P3.2 (mode matrix): the `.modes` u, du of every shell equal my independent DOP853 integration from the same mode
  file within 3e-4 relative (per shell, max over the matrix, relative to its largest element) at every dump; the
  same comparison with my M_12 set to zero deviates by more than 1e-2 (the test sees a missing coupling).
- P3.3 (sources from my integration): I_1, I_2 from my own u(t), window and background within 1e-3 rms.
- P3.4 (Q per wave vector): Q_I = dphi_I + (Pi_I/H) psi of the mesh (psi from chi and the longitudinal part of
  gt_ij) against W sum_alpha u_I^alpha a^alpha of my reference within 1e-3 rms at every dump for |n|^2 <= 9, and
  1e-2 at every shell (stencil dispersion of the top shells).
- P3.5 (cross power): per shell at t = 3, mesh P_12 against the realisation's own within 1e-3 of sqrt(P_11 P_22)
  for |n|^2 <= 9; against the ensemble expectation a chi-square over shells with p > 0.01. My reference's
  correlation coefficient of the two fields is non-zero (|r| > 0.1 at the shells that crossed), so a per-field
  draw would fail P3.1, P3.4 and P3.5.
- P3.6 (M5 even/odd): even parts of H - <H> and of M_i at scale 0.5 are 0.250 +- 0.005 of those at scale 1 at every
  dump t >= 0.5; odd parts at most 1e-3 of the first-order terms (core: 4.6e-5, 1.3e-4 on its deck).
- P3.7 (negative control): with noise_pi_sign = -1 the odd part of H reaches at least 100 times the P3.6 value
  by t = 1 (first-order violation): the test is sensitive.
- P3.8 (each quantum mode alone): the part of H and M_i odd in quantum mode 1 alone ((p1 - f1m)/2) is at most 1e-3 of
  the first-order terms.

## Entry 4 (11:34 PST): predictions of items 2 (M4), 3 and 4 (three fields), list `inputs/list_b.list`

The quantum-mode-1 flip of list S2 (f1m) stopped at start (exit 1): "Parameter 'noise_mode_scale_1' ... on command
line not found". The branch reads `noise_mode_scale_<alpha>` with GetOrAddReal, so a fresh start takes it from the
deck only; rerun with the deck variant `S2q.athinput` (both keys present at 1.0). Not a defect (the release refuses
unknown command-line names on a fresh start by design); a line in the interface would help (Requests).

Predictions:
- P4.1 (M4, Track E's deck, 32^3): per-shell P_R of the mesh after the turn (N - N* >= 5.75) against the paired linear
  reference within 1e-2 at every shell (SPEC M4), probably within 3e-3; growth of the shell P_R from before the turn
  (N - N* about 3) to the end within 2 per cent of the reference's at every shell. The control with M_IJ diagonal
  (no coupling; review B5's TO VERIFY) changes the reference's late shell P_R by more than 5 per cent: M4's 1e-2 does
  see a missing off-diagonal mode matrix on this deck. 64^3 is not run (about 3.7 h on one core: 666 cycles of
  about 20 s), so M4's resolution leg and M8 stay open.
- P4.2 (S2q at default values = p1): every output file byte-identical to p1 of list S2.
- P4.3 (f1m): the part of H and M_i odd in quantum mode 1 alone at most 1e-3 of the first-order terms (P3.8).
- P4.4 (bytes): Bnt (tensor candidate) against Bmf (branch, options absent) and Bmf1 (nfields = 1 in the deck) on
  Track E's SR deck at 32^3, 40 cycles: every common output file byte-identical.
- P4.5 (restart): R1 continued from R0's restart file at t = 1 to t = 2: every dump, `.modes` record and the history
  and constraint records after t = 1 byte-identical to R0's.
- P4.6 (lean dump): each of the 17 columns of L's dumps at t = 0, 0.5, 1 byte-identical to the same column of p1's
  full dump; the file smaller in proportion (17 of 32 variables).
- P4.7 (three fields T3, item 4): odd H at t = 0 below 1e-6 of the first-order terms; Q_I at t = 0 equal to my
  reference within 1e-9 (draws of dof 0, 3, 4); kick fields equal the synthesis from the code's src within 1e-10;
  the 3 x 3 mode matrices equal my independent integration within 3e-4 to t = 3 and differ from the control with
  M_IJ diagonal by more than 1e-2; Q_I of the mesh against my reference within 1e-3 rms for |n|^2 <= 9.

## Entry 5 (11:41 PST): predictions of list C (tensor beside two fields, spectator deck, restart)

- Tensor mode file of S2 from Track E's tensor solver (`tensor/spec/ref/tensor_ref.py` ModeSolver) on the two-field
  background through an adapter (run E-20261201-194011-0396d7f).
- P5.1 (tensor beside two fields, S2T to t = 3): the `.tmodes` h, h' of every shell equal Track E's solver integrated on
  my two-field background to each record time within 3e-4 (lockstep RK4 against DOP853; core's single-field tensor
  lockstep reached 1e-4 level); the background of the tensor record (a, H) equals mine within 1e-6; the scalar
  sector differs from the scalar-only twin p1 (list S2) by at most 1e-4 of its perturbation (the tensor sources act
  on the scalars only at second order; core: 3.5e-7); the scalar `.modes` records byte-identical to p1's.
- P5.2 (M1, SP against SP1): J = Pi_b,1 I_1 exactly (Pi_b,2 = 0: no metric kick from the spectator); the inflaton
  sector (phi, Pi, K, chi, gxx, Axx, Axy) differs from the single-field twin by less than the spec bound
  10 (rms dchi)^2 relative (about 1e-9 at Hs = 1e-5) at every dump. Risk: the two code paths may differ at rounding
  of the background (1e-16 relative to the background, i.e. 1e-11 of a perturbation of 1e-5), still below the bound;
  core reports 5.6e-7 and 1.7e-6 for this comparison, which would FAIL the bound as written if it holds here.
- P5.3 (M2): spectator shell power at N_k + 3 against the realisation's own linear field within 1e-3 for
  |n| <= 3 and 5e-3 at every shell judged (core: 1.6e-4 at |n| <= 4, 7.6e-3 at the top shell against the continuum).
- P5.4 (M3): |r| < 3/sqrt(count) at 99 per cent of the shells (as written) and a chi-square p > 0.01.
- P5.5 (M7): box variance of the spectator against the expectation of the lattice sum: as written within
  3/sqrt(N_ind); against the realisation's own lattice sum within 1e-3.
- P5.6 (M6 restart): R1's dumps at t = 1.5, 2, `.modes` and the later history rows byte-identical to R0's.

Outcome of entry 3 (11:45 PST; AthenaK runs E-20261201-193018-b602f35 (list S2; member f1m failed at start, see
entry 4) and E-20261201-193446-43641ed (f1m rerun); analyses E-20261201-194049-8e0d254 (kicks),
E-20261201-194104-85dde1e (cross), E-20261201-194122-ae91062 (con); figures fig_kicks_S2, fig_cross_S2, fig_con_S2
looked at):
- P3.1 HELD: dumped I_1, I_2, J equal my synthesis from the code's src column and my draws within 4.4e-16 to
  6.4e-16 rms-relative at all 7 dumps (rounding).
- P3.2 HELD for the code (u 7.3e-5 to 1.3e-4, u' 9.6e-5 to 1.6e-4 relative to the largest element per shell, max
  over shells); the control part FAILED AS WRITTEN at the first dump: with M_IJ diagonal my integration deviates
  from the code by 7.8e-3 (minimum over shells) at t = 0.54, below my 1e-2, then 2.3e-2 to 5.7e-2 from t = 1.03.
  The control is 50 to 500 times the code's deviation at every dump, so the test discriminates; my threshold was
  too high for the first half e-fold.
- P3.3 HELD: I_I from my own integration and window within 1.2e-6 (t = 0.54) to 1.3e-4 (t = 3).
- P3.4 HELD: Q_I of the mesh against W sum u a of my reference: |n|^2 <= 9 within 3.1e-6 to 3.8e-5, all shells
  within 1.5e-4, at every dump.
- P3.5 HELD: cross power at t = 3 against the realisation's own within 6.2e-6 (|n|^2 <= 9) and 2.2e-4 (all) of
  sqrt(P11 P22); against the expectation chi-square 12.6 for 31 shells (p = 0.9987). The expected correlation is
  strongly negative (about -0.9 at |n| = 1 to -0.2 at |n| = 6): a per-field draw would miss it.
- P3.6 HELD: odd parts of H 1.6e-9 (t = 0) to 5.6e-5, of M_i 7.0e-10 to 1.2e-4 of the first-order terms; even parts
  at scale 1/2 over scale 1: 0.2499982 to 0.2500004 (H - <H>), 0.2499996 to 0.2500014 (M_i).
- P3.7 HELD: with noise_pi_sign = -1 the odd part of H is 0.60 and of M_i 0.73 of the first-order terms at t = 0.54
  (15000 times the regular run), decaying to 0.015 and 0.022 at t = 3 as the shells leave the window.
- P3.8 HELD as written (part odd in quantum mode 1 alone at most 5.7e-5 of the terms) but the measure is not clean:
  at t = 0 it is 4.6e-6 against 1.6e-9 for the global flip, because flipping one quantum mode keeps the mixed
  second-order terms a_1 a_2, which are odd in a_1. The clean first-order part of each mode needs the fourth sign
  combination (list D, f2m).

Outcome of entry 4 so far (analyses E-20261201-194147-4fee0d5, E-20261201-194211-9aa91f0,
E-20261201-194236-d163067; figures fig_slice_T3, fig_kicks_T3, fig_cross_T3 looked at):
- P4.2 HELD: S2q at default values: 16 of 16 files byte-identical to p1.
- P4.4 HELD with a qualification: branch with the options absent against the tensor candidate on Track E's SR deck:
  22 of 22 files identical. With `nfields = 1` in the deck: 20 of 22 identical; the two restart files differ only
  in the text of the input deck that heads them (one added line); past the marker <par_end> they are identical.
- P4.5 HELD: R1 (continued from t = 1.03) against R0: dumps and `.modes` at t = 1.52, 2.01 byte-identical; the 5
  history and 5 constraint rows after t = 1 identical text.
- P4.6 HELD: lean dump L (17 named columns) against p1's full dump: 17 of 17 columns byte-identical at t = 0 and 0.54;
  4.46 MB against 8.39 MB.
- P4.7 HELD (three fields T3): odd H at t = 0 1.9e-9, odd M 6.6e-10; my linear H 2.0e-11 (stencil), 1.0e-7
  (continuum); Q_I at t = 0 equal to my reference within 3.4e-11, 9.7e-13, 6.4e-12 (draws dof 0, 3, 4); the
  spec form would leave 0.051 at turn rate 0.147 H; kick fields 3.9e-16 to 6.5e-16; 3 x 3 mode matrices 5.2e-5 to
  1.1e-4 (u), control with M_IJ diagonal 8.4e-3 (min, t = 0.54) to 5.9e-2; Q_I of the mesh within 5.5e-6 (|n|^2 <= 9)
  and 1.0e-4 (all shells); cross power of the pairs 12, 13, 23 against the expectation p = 0.82, 0.26, 0.77 and
  against the realisation within 6.6e-6 (|n|^2 <= 9) and 1.7e-4 (all).

## Entry 6 (11:46 PST): predictions of list D (`inputs/list_d.list`)

- P6.1 (each quantum mode alone, with f2m): the part of H and M_i linear in quantum mode 1 alone and in quantum mode
  2 alone (four sign combinations) is at most 1e-4 of the first-order terms at every dump (the size of the global odd
  part, P3.6); the mixed a_1 a_2 part is of the size of the even part (about 1e-5 of the first-order terms).
- P6.2 (lockstep step error): at cfl 0.125 the deviation of the `.modes` u from my DOP853 integration at t = 0.54 and
  1.03 falls by 16 +- 3 against cfl 0.25 (7.3e-5 and 1.3e-4): fourth order in the step, so the 1e-4 of P3.2 is the
  RK4 step error and not a wrong term. Refuted if it does not fall (a wrong coefficient of order 1e-4 would not).

Outcome of entry 5 (11:50 PST; AthenaK run E-20261201-194044-9f0a156 (list C); analyses E-20261201-194422-8612a3e
(tensor), E-20261201-194635-5f94d4c (spectator), E-20261201-194236-d163067 (restart, item 3); figures fig_tensor_S2,
fig_spect looked at):
- P5.1 HELD: tensor lockstep h, h' of every shell against Track E's tensor solver on my two-field background within
  1.1e-4 and 1.2e-4 (max over shells) at all 7 records; ln a within 5.3e-9, H within 1.5e-9; the scalar sector beside
  the tensor sector differs from the scalar-only twin by at most 7.5e-6 of its perturbation (K and Pi largest);
  scalar `.modes` 7 of 7 byte-identical to the twin's. Not done: the scale test that would show the 7.5e-6 to be
  second order in the tensor amplitude.
- P5.2 FAILED AS WRITTEN for the inflaton sector, HELD for J: J - Pi_b,1 I_1 at most 8.5e-22 (rounding of the header's
  17 digits; J itself about 1e-7), so no metric kick from the spectator. The inflaton sector against the single-field
  twin: 3.6e-12 at t = 0 (bound 7.8e-12, held), then phi 2e-7, Pi 2.5e-6, K and chi a few 1e-6, gxx 2.5e-5,
  At_ij 3.7e-4 relative to their perturbations, against the bound 10 (rms dchi)^2 = 5e-11: failed by 1e4 to 1e7.
  The two code paths integrate different linear variables (R in the single-field path, the Q mode matrix in the
  several-field path) with the same RK4 step, so their sources differ by the step error of the lockstep (1e-4, P3.2)
  at first order; the bound assumes the only difference is the spectator's second-order back-reaction, which is
  false for two different integrators. Cause NOT yet established: list E tests it (entry 7).
- P5.3 HELD (M2): spectator shell power at N_k + 3 against the realisation's own within 1.1e-5 for |n| <= 3 and
  5.9e-4 at every one of the 31 shells (core: 1.6e-4 at |n| <= 4, 3.9e-4 against the lattice response).
- P5.4 HELD (M3): |r| < 3/sqrt(count) at 31 of 31 shells; chi-square 24.4 for 31 (p = 0.79).
- P5.5 HELD (M7): box variance of the spectator at t = 5.5 against the expectation of the lattice sum -0.0031 (as
  written within 3/sqrt(462) = 0.14; the box-to-box scatter is 0.157, the review's point); against the realisation's
  own lattice sum 5.7e-5 (core: 1.00014).
- P5.6 HELD (M6): see entry 4 outcome (R1 against R0).

## Entry 7 (11:51 PST): prediction of list E (M1 cause)

If the M1 difference is the step error of the two lockstep integrators, halving the step (cfl 0.125 for both SP and
SP1) reduces every field's difference at t >= 1 by 16 +- 5 (fourth order); refuted if it falls by less than 4 at
the dumps after t = 2 (then the two paths differ by something else, e.g. a source term, and M1 would be a finding).

Outcome of entry 6 (11:53 PST; AthenaK run E-20261201-194347-44317eb (list D); analysis E-20261201-194728-416abe5;
figure fig_con_S2 (new) looked at):
- P6.1 HELD for H, FAILED AS WRITTEN for M_i at one dump: the part linear in quantum mode 1 alone is at most 5.7e-5
  (H) and 1.24e-4 (M_i, t = 2.5) of the first-order terms, in mode 2 alone at most 4.1e-5 and 5.1e-5; my bound 1e-4
  was the size I expected of the global odd part, which at t = 2.5 is itself 1.23e-4 for M_i (P3.6). The mixed
  a_1 a_2 part is 4.6e-6 at t = 0 and falls to 1e-7, of the size of the even part as predicted.
- P6.2 HELD: at cfl 0.125 the `.modes` u deviates from my integration by 4.5e-6 (t = 0.515) and 8.2e-6 (t = 1.006),
  u' by 8.9e-6 and 6.5e-6, against 7.3e-5, 1.3e-4, 1.4e-4, 1.1e-4 at cfl 0.25: ratios 16.3, 16.3, 16.2, 16.5. The
  lockstep's 1e-4 is the fourth-order step error of RK4, not a wrong term.

## Entry 8 (11:54 PST): prediction of list F (M1 within one code path)

SPoff = SP with `noise_mode_scale_2 = 0` (the spectator's quantum mode off; deck variant SPq). Against SPp (spectator
on), the inflaton sector differs only through the spectator's second-order back-reaction: rms difference over rms
perturbation below the spec bound 10 (rms dchi)^2 (5e-11) at every dump. Refuted if above it (then the spectator
acts on the inflaton at first order).

Outcome of entry 4, M4 (11:53 PST; AthenaK run M4 of E-20261201-193446-43641ed, 333 cycles, 931 s on one core;
analysis E-20261201-195036-69a78b1; figure fig_m4 looked at: the turn peaks at N - N* = 4.75, 1.45 H, after the last
shell has crossed at about 2.3):
- P4.1 HELD: per-shell P_R of the mesh against the paired linear reference after the turn (N - N* >= 5.75, dumps to
  t = 16.0, N - N* = 7.26) within 7.9e-4 at every one of the 31 shells (my 3e-3, the spec's 1e-2); growth of the shell
  P_R from N - N* = 3.16 to 7.26 (factors 3.3 to 20.6 across shells of this realisation) equal to the reference's
  within 3.7e-4 (spec 2 per cent).
- Control (review B5 TO VERIFY): my reference with M_IJ diagonal changes the late shell P_R by 1.4 to 40 per cent:
  M4's 1e-2 would see a missing off-diagonal mode matrix at every shell of this deck, but only just at the least
  sensitive one; my "more than 5 per cent" FAILED AS WRITTEN for some shells (minimum 1.36e-2).
- 64^3 not run (cost about 16 times the 32^3 run, about 4 h on one core); M4's resolution leg and M8 stay open.

Outcome of entry 8 (11:55 PST; AthenaK run E-20261201-194807-9fad71f (SPoff); analysis E-20261201-195335-48ad790, see
CHECK.md): prediction FAILED. SPp against SPoff (one code path, spectator's quantum mode on/off) differs by the
same amounts as SPp against the single-field twin SP1 (phi 2e-7, Pi 2.5e-6, gxx 2.5e-5, At_ij 3.7e-4 of their
perturbations, the same numbers to three digits), far above the spec bound 10 (rms dchi)^2 = 5e-11. So the
difference of entry 5 is the spectator's effect, not the code path, and my entry-5 hypothesis (step error of two
integrators) is not the cause (list E will measure the path difference SPoff against SP1 directly).
Reading [JUDGEMENT, to be tested]: the bound is mis-scaled, not the code. The spectator enters the metric at second
order, about 4 pi (k/a)^2 dchi^2 (gradient energy), while the inflaton's own metric perturbation is first order but
suppressed by Pi_b/H = 0.03: their ratio is about 113 dchi^2/(0.37 dphi) = 6e-4 for dchi = dphi = 2e-6 at k = 3,
the size seen in At_ij. The spec's 10 (rms dchi)^2 compares a relative difference with an absolute square.

## Entry 9 (11:56 PST): prediction of list G (is the spectator's effect second order?)

SP2x = SP with `noise_mode_scale_2 = 2`. If the spectator acts on the inflaton sector at second order only, the
difference SP2x - SPoff is 4.00 +- 0.05 times SPp - SPoff for every inflaton-sector field at every dump t >= 0.5
(core's T4: 4.0000 at scales 200/100). Refuted if the ratio is near 2 (first order) or wanders.

## Entry 10 (11:58 PST): list E is the wrong pair for entry 7; prediction of list H

Entry 8 showed that SPp - SP1 is the spectator's effect, not the code path; so the halved step of list E (SPp125, SP1125;
run E-20261201-194720-1f4408c) will NOT show the factor 16 of entry 7 (that prediction fails by construction; it is
read anyway as a check that the spectator's effect does not depend on the step). The path difference alone (SPoff
against SP1: at most 5.8e-7 of the perturbation, run E-20261201-195450-83cd158) needs SPoff at half the step: list H.
Prediction: SPoff125 against SP1125 falls to 5.8e-7/16 = 3.6e-8 +- 30 per cent at the dumps t >= 1 (the lockstep step
error of the R and Q integrators); refuted if it stays near 5.8e-7.

Outcome of entry 9 (12:04 PST; AthenaK run E-20261201-195430-2c7cff7 (SP2x); analysis E-20261201-200204-66ac14a;
figure fig_ratio_M1 looked at): the spectator's effect on the inflaton sector is SECOND ORDER. (SP2x - SPoff) over
(SPp - SPoff): K, chi, gxx, Axx, Axy 4.0000 at every dump (K 3.9983 at the last); phi 3.953 (t = 0.54), 3.993,
then 3.997 to 3.998; Pi 3.839 (t = 0.54), 3.961, then 3.991 to 3.9996. The prediction (4.00 +- 0.05 at every dump
t >= 0.5) FAILED AS WRITTEN for Pi at the first dump (3.84) and held everywhere else. [JUDGEMENT, not tested:] at
t = 0.54 the second-order difference of Pi is about 4e-8 of its perturbation, a few 1e-15 absolute, within a decade
of the rounding that two runs accumulate differently over 11 steps; the ratio settles to 4 as the difference grows.
Entry 7 (list E) as read in entry 10: SPp125 against SP1125 differs by the same 3.67e-4 (At_ij) as at the full step
(analysis E-20261201-195818-3d14d53): the spectator's effect does not depend on the step (entry 7's factor 16 failed,
as entry 10 foresaw).
Consequence for M1: as written it fails (3.7e-4 against 5e-11) because its bound is mis-scaled; the code passes
(i) J = Pi_b,1 I_1 to rounding, (ii) the code path alone (spectator off against one field) within 5.8e-7, (iii) the
spectator's effect exactly second order. Amendment A3 of CHECK.md.

Outcome of entry 10 (12:14 PST; AthenaK runs E-20261201-195817-ea02418 (SPoff125) and E-20261201-194720-1f4408c
(SP1125); analysis E-20261201-201119-c1ab47b, figure fig_spect panel (a) looked at; panels (b), (c) are empty by
construction for a run without the spectator): prediction FAILED AS WRITTEN. The code-path difference (two fields
with the spectator off against one field) at half the step is at most 7.7e-8 of the perturbation against 5.8e-7 at
the full step: a factor 7.5 for the maximum over fields, not 16. Per field: phi, K, chi, gxx fall by 14 to 16 from
t = 1.5 on (fourth order in the step); At_ij by 4 to 7 from t = 2.5 on and Pi by 16 falling to 6.6 at late times,
i.e. a part of the At_ij and Pi difference converges at about second order in the step. Both paths converge to each
other; which path carries the slower part is not established (cause not named: no run separates it). Size: at most
7.7e-8 of the perturbation at cfl 0.125, 5.8e-7 at cfl 0.25, against 1e-4 of the lockstep's own step error.

Correction (12:16 PST): entry 5's outcome says "J itself about 1e-7"; that size was not measured (no run printed the rms
of J on SP). Withdrawn; CHECK.md states the 8.5e-22 as an absolute number only. Entry 9's "a few 1e-15 absolute" for
the Pi difference at t = 0.54 is likewise an estimate, labelled [JUDGEMENT] in CHECK.md.

## Entry 11 (12:16 PST): close

CHECK.md written: core's slice confirmed (section 1); per test my number beside core's (section 2); "blocking for a
release: none" (section 3); amendments A1-A7 to SPEC_MULTIFIELD.md (section 4); not done (section 5); requests
(section 6). Not run: 64^3 (M4 resolution leg), M8 (card), four rolling fields, the 75 regression items, the scale
test of the tensor sector's effect on the scalars. Disk: about 1.6 GB under scratch/E-stoch-inf/ (on /data).
