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
