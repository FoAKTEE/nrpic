# CHECK: Track E's independent check of core's several scalar fields (branch `core/multi-field`)

Helper `future/mf_check` of E-stoch-inf, batch 51a, 2026-12-01 (decision 0062 item 1(b), (c)). Executable under test:
`scratch/core/exe/core_multi-field/athena_cpu` (COMMIT 1bf92df8, read-only, processors only, 0 card-hours). Tools:
Track E's own (`mfref.py`, `mfcheck.py`, `make_cases.py`, `make_tensor.py` in this directory; Track E's `twofield_ref.py`,
`philox_ref.py`, `ladder_lib.py`, `tensor_ref.py`). Core's analysis scripts were not used; core's journal entry 1.5
was read only after my derivation and my item-1 run (it agrees, section 1). Decks are Track E's own (S2, M4, T3, SP,
SP1 and variants, `inputs/`), with mode files from my reference. Labels as CLAUDE.md. Every number has its run id;
predictions and outcomes, failed ones included, are in `JOURNAL.md`.

## 1. Verdict on the slice (the one disagreement, decision 0062 item 1(c))

**Core is right; SPEC_MULTIFIELD section 4 as worded is wrong on a turning trajectory.** [VERIFIED]

- Derivation (`DERIVATION.md`, written before reading core's): on the slice the code writes (gt_ij = delta_ij,
  At_ij = 0) the momentum constraint fixes dK = 12 pi sum_I Pi_I dphi_I and the Hamiltonian constraint becomes the
  Poisson equation -(k^2/a^2) Psi = 4 pi rho_m with the comoving density rho_m = sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I)
  A_I] (A_I = W Q_I, B_I = (W Q_I)'), for any n and any trajectory. That is core's `MultiInitialSlice` line for line,
  and core's dPi_I is the time shift of the flat-gauge data. The adiabatic R = H sum Pi_I Q_I/P2 obeys
  R' = (H/P2) rho_m + (2H/P2) Pi'_perp . Q, so the specification's reading Psi_spec = -eps1 H a^2 (W R)'/k^2 leaves a
  first-order Hamiltonian residual dH = 32 pi W Pi'_perp . Q (turn rate times entropy perturbation).
- Test in which either could fail (deck S2: two fields, bilinear coupling, turn rate 0.53 H at the slice, mode scales
  +1 and -1; runs E-20261201-192730-aee6734 (AthenaK), E-20261201-192718-95ad726 (prediction),
  E-20261201-192843-69d6fdb (analysis), figure `fig_slice_S2.png`):

| Quantity at t = 0 (relative to the largest first-order term) | Core's slice: the code | Spec's slice: my reference on the same realisation |
|---|---|---|
| odd part of the code's own H | 1.6e-9 | 0.20 (closed form 32 pi W Pi'_perp.Q, equal to my constraint evaluation within 7e-16) |
| odd part of M_i | 7.0e-10 | 0 (both forms satisfy the momentum constraint by construction) |
| my linear H on the dumped fields, stencil / continuum k^2 | 1.8e-11 / 8.4e-8 | 0.19 |
| dumped Psi per mode against the form | 8.0e-13 (core's form) | 0.22 (spec form) |

  The same on three rolling fields (T3, turn 0.147 H; run E-20261201-194211-9aa91f0): code 1.9e-9, spec form 0.051.
  Core reports 6.1e-9 (H) and 2.3e-9 (M) on its own deck (multi_field.md section 7, T6). No third reader is needed.

## 2. Per test: my number beside core's

Held = the criterion as written holds; failed as written = it does not (the reason follows); not run = not done here.

### 2a. Review item B5: the direct test of the noise correlation (coupled deck S2, bilinear coupling and turn)

| Test | My number (run) | Core's number | Verdict |
|---|---|---|---|
| Kick fields I_1, I_2 and J at every dump against my synthesis from the code's own `.modes` src column and my draws (dof 0, 3) | 4.4e-16 to 6.4e-16 rms-relative, 7 dumps (E-20261201-194049-8e0d254) | mesh against lattice response 3e-5 (T2, T3) | held (1e-10 asked) |
| Mode matrices u, u' against my independent DOP853 integration from the same mode file | 7.3e-5 to 1.3e-4 / 9.6e-5 to 1.6e-4 (same run) | lockstep against exact 1.1e-4 (T2, T3, T5) | held (3e-4 asked) |
| ... at half the step (is the 1e-4 the RK4 step error?) | 4.5e-6 and 8.2e-6: ratios 16.3, 16.3 (u), 16.2, 16.5 (u') (E-20261201-194728-416abe5) | orders 4.03 to 4.09 for the fields (T7) | held: fourth order |
| Control: my integration with M_IJ diagonal (a code without the coupling) against the code | 7.8e-3 (min over shells, t = 0.54) to 5.7e-2 | 13 per cent against diagonal M at t = 4.5 (T5) | discriminates (50-500 x the code's deviation); my "above 1e-2" failed as written at the first dump |
| Kick fields from my own integration, window and background | 1.2e-6 to 1.3e-4 (E-20261201-194049-8e0d254) | - | held (1e-3 asked) |
| Q_I = dphi_I + (Pi_I/H) psi per wave vector of the mesh against W sum_alpha u_I^alpha a^alpha | 3.1e-6 to 3.8e-5 for abs(n)^2 <= 9, at most 1.5e-4 for all shells, 7 dumps (E-20261201-194104-85dde1e) | 5.1e-5, 5.2e-5 (T5) | held |
| Cross power of the two fields per shell at t = 3 against the realisation's own | 6.2e-6 (abs(n)^2 <= 9), 2.2e-4 (all) of sqrt(P11 P22) (same run) | within 3.1e-4 (T3) | held |
| ... against the expectation with its sampling error | chi-square 12.6 for 31 shells, p = 0.9987; expected correlation -0.9 (abs(n) = 1) to -0.2 (abs(n) = 6) (same run, `fig_cross_S2.png`) | -0.51 to -0.35 (T3) | held; a per-field draw would miss the negative correlation |
| The same on three rolling fields (T3: kick fields, 3x3 mode matrices, Q_I, cross power of the pairs 12, 13, 23) | 3.9e-16 to 6.5e-16; 5.2e-5 to 1.1e-4 (control 8.4e-3 to 5.9e-2); 5.5e-6 / 1.0e-4; p = 0.82, 0.26, 0.77 (E-20261201-194211-9aa91f0) | T16: 5.4e-5 to 6.8e-5 | held |

### 2b. SPEC_MULTIFIELD tests M0 to M8

| Test | My number (run) | Core's number | Verdict |
|---|---|---|---|
| M0 options absent: bytes | not the 75 items (core's script); my own: Track E's SR deck at 32^3, 40 cycles, branch against the tensor candidate: 22 of 22 files identical (E-20261201-194236-d163067) | 75 of 75, 42 files of 11 decks (core-20261201-181426-6e72bf2) | held on my deck; the 75 items not rerun by me |
| M0' `nfields = 1` in the deck | 20 of 22 files identical; the 2 restart files differ only in the deck text that heads them (one added line) and are identical past `<par_end>` (same run) | 4 of 4 files | held (with that reading of a restart file) |
| M1 spectator: Khat, At kicks of field 2 exactly 0 | J - Pi_b,1 I_1 at most 8.5e-22 absolute at all 12 dumps (field 2 adds nothing to J) (E-20261201-194635-5f94d4c) | u_1^1, I_1, J identical bits at spectator scales 0, 1, 2 (T4) | held |
| M1 inflaton sector differs from n = 1 at second order only, rms difference/rms field <= 10 (rms dchi)^2 | against the single-field twin: phi 2e-7, Pi 2.5e-6, gxx 2.5e-5, At_ij 3.7e-4 against the bound 5e-11 (E-20261201-194635-5f94d4c); the code-path part alone (two fields with the spectator off against n = 1): at most 5.8e-7 (E-20261201-195450-83cd158); the spectator's part (on against off): the 3.7e-4 (E-20261201-195335-48ad790); its order: see M1' | 5.6e-7 (phi), 1.7e-6 (Pi) for the path; "1.4e-3 of its bound" (T4) | FAILED AS WRITTEN; the bound is mis-scaled (section 4, A3), not the code: the spectator's part is exactly second order (M1') and the path part converges with the step (M1'') |
| M1' order of the spectator's effect: (scale 2 - off)/(scale 1 - off) | K, chi, gxx, At_ij 4.0000 at every dump; phi 3.953 then 3.993 to 3.998; Pi 3.839 at t = 0.54, then 3.961 to 3.9996 (AthenaK E-20261201-195430-2c7cff7, analysis E-20261201-200204-66ac14a, `fig_ratio_M1.png`); the same 3.67e-4 at half the step (E-20261201-194720-1f4408c, E-20261201-195818-3d14d53) | ratio 4.0000 for phi, Pi, K, chi at scales 200/100 (T4) | held: second order (Pi 3.84 at the first dump, where its difference is smallest; [JUDGEMENT] rounding-level there, not measured) |
| M1'' the code-path part (spectator off against one field) at half the step | at most 7.7e-8 against 5.8e-7 at the full step: phi, K, chi, gxx fall by 14 to 16 (fourth order), At_ij by 4 to 7 and late Pi by 7 to 16 (AthenaK E-20261201-195817-ea02418, E-20261201-194720-1f4408c; analysis E-20261201-201119-c1ab47b) | agreement "at the truncation error of the lockstep integrator" (core journal 1.6) | the two paths converge to each other; a part of the At_ij, Pi difference at about second order in the step, not explained (request to core) |
| M2 spectator shell power at N_k + 3 against the realisation's own linear field | 1.1e-5 for abs(n) <= 3, 5.9e-4 at all 31 shells (E-20261201-194635-5f94d4c) | 1.6e-4 (abs(n) <= 4, continuum), 3.9e-4 against the lattice response | held (1e-3, 5e-3) |
| M3 phi-chi correlation, abs(r) < 3/sqrt(count) at 99 per cent of shells | 31 of 31; chi-square 24.4 for 31, p = 0.79 (same run) | 46 of 46 shells | held |
| M4 (Track E's deck: double quadratic, turn peak 1.45 H about 2.4 e-folds after the last crossing), 32^3 | per-shell P_R after the turn against the paired reference within 7.9e-4 (all 31 shells); growth through the turn (factors 3.3 to 20.6 across shells) within 3.7e-4 (E-20261201-195036-69a78b1, run E-20261201-193446-43641ed, `fig_m4.png`) | T13 on core's deck: 5.3e-4, growth 1.1e-4 | held at 32^3 (1e-2, 2 per cent) |
| M4 sensitivity (review B5 TO VERIFY) | with M_IJ diagonal the late shell P_R changes by 1.4 to 40 per cent (same run) | - | M4's 1e-2 sees a missing coupling at every shell, only just at one |
| M4 at 64^3 | not run (about 4 h on one core) | - | not run |
| M5 even parts at scale 1/2 over 1 (coupled deck S2) | 0.2499982 to 0.2500004 (H - <H>), 0.2499996 to 0.2500014 (M_i) (E-20261201-194122-ae91062) | 0.2500 to 0.2507 | held |
| M5 odd parts | H 1.6e-9 (t = 0) to 5.6e-5, M_i 7.0e-10 to 1.2e-4 of the first-order terms (same run) | 4.6e-5, 1.3e-4 | held (first order nil at t = 0; while the top shells enter, the level of the single-field release) |
| M5 negative control noise_pi_sign = -1 | odd H 0.60, odd M_i 0.73 at t = 0.54 (15000 times) (same run) | 0.19, 0.49 without the Khat kick | held: the test is sensitive |
| M5 per quantum mode (four sign combinations) | linear in mode 1 alone: H 5.7e-5, M_i 1.24e-4; mode 2 alone: 4.1e-5, 5.1e-5; mixed a_1 a_2 part 4.6e-6 to 1e-7 (E-20261201-194728-416abe5) | - | held at the global odd level |
| M6 restart, two fields | R1 from t = 1.03 to 2: dumps, `.modes` at t = 1.52, 2.01, the 5 history and 5 constraint rows identical (E-20261201-194236-d163067) | identical with the tensor sector (T8) | held |
| M7 spectator one-point variance | against the expectation of the lattice sum -0.31 per cent (criterion as written 3/sqrt(462) = 0.14; box scatter 0.157); against the realisation's own lattice sum 5.7e-5 (E-20261201-194635-5f94d4c) | 1.00014 against its own sum | held (the criterion as written is weak, review B5) |
| M8 (card) | not run (0 card-hours) | queued, q0145 | not run |

### 2c. Bytes, restart, lean dump (item 3)

| Test | My number (run) | Verdict |
|---|---|---|
| Options absent / `nfields = 1` against the tensor candidate on Track E's SR deck | see M0, M0' | held |
| Deck variant with `noise_mode_scale_1, _2 = 1` present against the deck without them | 16 of 16 files identical (E-20261201-194236-d163067) | held |
| Exact restart with two fields | see M6 | held |
| Lean dump (17 named columns) against the full dump, column by column with Track E's reader | 17 of 17 columns byte-identical at t = 0 and 0.54; 4.46 MB against 8.39 MB (same run) | held |

### 2d. What neither side tested (item 4)

| Test | My number (run) | Verdict |
|---|---|---|
| Three fields with rolling backgrounds (T3, bilinear g23, turn 0.15 H) against my independent integration | section 2a last row and section 1 | held |
| Tensor sector beside two fields (S2 with `noise_tensor`; tensor mode file from Track E's tensor solver on the two-field background, run E-20261201-194011-0396d7f) | tensor lockstep h, h' against Track E's solver within 1.1e-4, 1.2e-4 at all 7 records; ln a within 5.3e-9; scalar `.modes` 7 of 7 identical to the scalar-only twin; scalar fields within 7.5e-6 of their perturbation (E-20261201-194422-8612a3e, `fig_tensor_S2.png`) | held; the scale test that would show the 7.5e-6 to be second order was not run |

## 3. Blocking for a release

blocking for a release: none

Every failure above is a failure of a criterion as written (M1's bound is mis-scaled; my own thresholds for the
decoupled control in the first half e-fold, for per-mode M_i at one dump, for the order of the path difference in
At_ij), not of the code: the slice satisfies the constraints on a turning trajectory, the noise of every field is
drawn per quantum mode and contracted with a mode matrix that my independent integration reproduces at the RK4
step error (fourth order), the cross power and the turn's growth of P_R agree with my paired reference, the
spectator acts on the inflaton at second order exactly, restart and the lean dump are byte-exact, and the options
absent leave the tensor candidate's bytes on my deck. Not covered by this check (and therefore not cleared by it):
the card build (q0145), 64^3 and 128^3 (M4's resolution leg, M8), four rolling fields, the 75 regression items
(core's run).

## 4. Amendments proposed to SPEC_MULTIFIELD.md (2026-12-01; the earlier wording stays, struck through by the lead)

- A1 (section 4, the slice). Was: "dphi_I and dPi_I of the geodesic slice from Q_I with the gauge shift that the
  release applies to the single field, using the adiabatic combination R = H sum_I Pi_I Q_I / sum Pi^2 for the metric
  (the entropy combination s ... enters the fields only)". Proposed: "the slice is the zero-shear (longitudinal) slice
  with gt_ij = delta_ij, At_ij = 0: Psi = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I],
  dphi_I = A_I - (Pi_I/H) Psi, dPi_I = B_I - (Pi_I'/H) Psi - (4 pi Pi_I/H) sum_J Pi_J A_J, dK = 12 pi sum_I Pi_I dphi_I,
  chi = chi_b (1 + 2 Psi) (A_I = W Q_I, B_I = (W Q_I)'). The single-field form Psi = -eps1 H a^2 (W R)'/k^2 with the
  adiabatic R holds only on a straight trajectory: it leaves dH = 32 pi W Pi'_perp . Q (DERIVATION.md)." Add test
  M9: the odd part of H at t = 0 below 1e-6 of the first-order terms on a deck turning at 0.1 H or more, and the slice
  per mode against the reference within 1e-9 (measured: 1.6e-9, 8e-13).
- A2 (B5; new tests M10-M12, on a coupled deck: bilinear coupling and a turn): M10 kick fields of every field and J
  at a dump against the synthesis from the code's `.modes` src and the reference draws, 1e-10 (measured 6e-16); M11
  the `.modes` matrices against an independent integration from the mode file, 3e-4 at cfl 0.25, falling by 16 at
  half the step, and the control with M_IJ diagonal at least 10 times further off after half an e-fold (measured
  1.3e-4, ratio 16.3, control 7.8e-3 to 5.7e-2); M12 the cross power per shell against the expectation by a
  chi-square over shells (p > 0.01) and against the realisation's own within 1e-3 of sqrt(P_II P_JJ).
- A3 (M1). Was: "rms difference / rms field <= 10 (rms dchi)^2 at every dump". The bound compares a relative
  difference with an absolute square; the spectator's gradient energy enters the metric at about
  4 pi (k/a)^2 dchi^2 against the inflaton's first-order (Pi_b/H) dphi, i.e. about 1e-4 to 1e-3 of the inflaton
  sector's perturbation at dchi = dphi = 2e-6 (measured: up to 3.7e-4 in At_ij, exactly second order). Proposed:
  "(i) J = Pi_b,1 I_1 to rounding; (ii) two fields with the spectator's quantum mode off
  (`noise_mode_scale_2 = 0` in the deck) against the single-field run: within 1e-5 of the perturbation (the two
  paths integrate R and Q, which differ at the lockstep step error; measured 5.8e-7); (iii) with the spectator on,
  the difference to (ii) scales by 4.00 +- 0.05 when the spectator's mode scale is doubled, at every dump from t = 1
  on (measured 4.0000 for K, chi, gxx, At_ij at every dump; phi, Pi 3.961 to 3.9996 from t = 1.03 on; Pi 3.84 at
  t = 0.54)".
- A4 (M3): replace "abs(r) < 3/sqrt(count) at 99 per cent of the shells" by a chi-square over shells, p > 0.01 (the
  review's B5; measured p = 0.79 here).
- A5 (M5): state the deck (a coupled, turning deck: S2 or M4), the odd/even split by the signs of the mode scales,
  the negative control noise_pi_sign = -1 (odd H above 0.1 of the terms), and the per-quantum-mode split by the four
  sign combinations of noise_mode_scale_1, _2 (a single flip keeps the mixed a_1 a_2 terms). Note that
  noise_mode_scale_<alpha> must be in the deck: on a fresh start the command line cannot add it.
- A6 (M7): compare with the realisation's own lattice sum within 1e-3 (measured 5.7e-5); against the expectation
  state the box-to-box scatter (0.157 at 32^3) instead of 3/sqrt(N).
- A7 (M4): state that the reference is the paired realisation, and that 64^3 on processors costs about 4 h on one
  core (M8 on a card).

## 5. Not done here

The 75 regression items (core's script; M0 by my own deck only); M4 at 64^3 and M8; the card build; four rolling fields;
the scale test of the tensor sector's effect on the scalars; refined meshes and several ranks (the branch stops);
noise level 2 for several fields (stops); a comparison with core's analysis scripts.

## 6. Requests

- To the lead (E-stoch-inf): accept or reject A1-A7 into `../plan/mf/SPEC_MULTIFIELD.md` (dated, earlier wording
  kept); copy the blocking line to the outbox for core and orch (decision 0062 item 1(b), (c)).
- To core: (1) one sentence in `multi_field.md` section 2 that `noise_mode_scale_<alpha>` (and every new key) must be
  in the deck on a fresh start (the command line refuses it; my first f1m stopped, run E-20261201-193018-b602f35).
  (2) Not blocking: the difference between the two-field path (spectator off) and the single-field path converges
  at fourth order in the step for phi, K, chi, gxx but only at about second order for At_ij (and late Pi) (M1'',
  7.7e-8 of the perturbation at cfl 0.125): say whether either path applies the At_ij kick (or the source in it) with
  a first-order time interpolation.
- To orch: decision 0062 item 1(c) is settled without a third reader: core's slice is the one that satisfies the
  linearised constraints (section 1).
