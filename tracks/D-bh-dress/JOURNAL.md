# JOURNAL of D-bh-dress

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T14:55Z  session lead-wave1 (Opus)  predictions of the lead's re-checks, written before they run

Helpers' journals: `scope/JOURNAL.md`, `einstein_straus/JOURNAL.md`, `spike/JOURNAL.md`,
`secondary_infall/JOURNAL.md`, `puncture_drift/JOURNAL.md`. The lead re-checks each package
from its artefacts; scripts under `analysis/lead_checks/`, runs registered.

Already run before this entry was written (recorded honestly, no prediction on file):
the 48 symbolic identities of D-pre-1 (rerun D-bh-dress-20261115-065141-5fdc744, local-time
stamp, see below) and my own quadrature of a, m_p (scratch/D-bh-dress/tmp/lead/es_check_a.py).

- L1 (D-pre-4, `analysis/lead_checks/drift_recheck.py`, own code on the raw
  `punc.horizon_summary_0.txt`): the drift of a 20 M running mean between 50 and 490 M is
  +3.0e-4 (M/8) and +3.7e-5 (M/16) within 20 per cent; at M/16 max |D| on [50, 210] M is
  below 2.5e-5; the 5 M running mean swings about 9e-5 peak to peak in 220-255 M at BOTH
  resolutions (within 30 per cent of each other); |S|/M^2 after 5 M below 3.3e-7 / 5.7e-9.
  Refuted by: a drift that differs by more than 20 per cent, or excursions that differ by
  more than 30 per cent between resolutions (then the boundary attribution weakens).
- L2 (scope): rerunning `scope/scoping_estimates.py` reproduces every number of
  `scoping_table.txt` of run D-bh-dress-20261115-120304-795eee9 to all printed digits
  (deterministic code). Refuted by any differing digit.
- L3 (D-pre-2): rerunning `spike/spike_reference.py` reproduces the peaks 0.8699e8 GeV/cm^3
  at 7.58 Gm (constant f) and 2.44e18 at 7.75 Gm (Hernquist, canonical action) to 4 digits.
- L4 (D-pre-3, own closed form, `analysis/lead_checks/infall_recheck.py`): cold dust in
  the unperturbed Hubble flow around a seed M in EdS, shell energy E = -M/r_i, enclosed
  mass mu = M + eps^2 r_i^3/2, radial Kepler cycloid. Predicted: M_ta/M = 1.525 and 2.628
  at a/a_i = 2, 4 for every eps (to 1e-3); the mass that has reached r = 0 by a/a_i = 2 lies
  within 2 per cent below the helper's absorbed mass 1.193 (absorption at 2 M_bh happens
  slightly earlier than arrival at r = 0); coefficient (M_ta - M)/(M a/a_i) -> 0.5648.
  Refuted by: M_ta off by more than 1e-3, or the collapse mass more than 2 per cent away.
- L5 (analytic, second-agent check of `secondary_infall/RUNS.md` section 1): the LTB
  mapping E(r) = -M/r, M(r) = M + (4 pi/3) rho_i r^3 satisfies the Hamiltonian and
  momentum constraints on the dust's synchronous slice and gives K_ij = -H_i gamma_ij in
  the dust. I expect it to hold only if dust reaches r = 0 or the hole carries the mass
  of the removed core (an "over-massive" hole), otherwise E differs from -M/r.
- L6 (analytic, second-agent check of `scope/REFERENCES.md` section 2): McVittie apparent
  horizon at 1 - 2m/R = H^2 R^2, so d ln M_AH / d ln a = -12 (mH)^2 in EdS.

### Outcomes of L1-L6 (lead, 2026-11-15T15:05Z)

- D-pre-1 symbolic rerun D-bh-dress-20261115-065141-5fdc744 (this id is LOCAL time, UTC-8,
  as are the eight einstein_straus ids 0426xx-0434xx: `einstein_straus/nrun.py` used
  datetime.now(); fixed to UTC in 5259f48, ids not renamed because they are referenced):
  48 of 48 identities pass, same count as D-bh-dress-20261115-042626-f3da881. My own
  quadrature (scratch/D-bh-dress/tmp/lead/es_check_a.py, written without es_model.py):
  a = 0.9765922286441, m_p = 1.023968828206, u(0) = -0.0234077713559, rbar_throat =
  0.52425608057, equal to es.json to 1e-13. H R_w^3 check: sharp-wall ES H = 5.590e-3/M
  for R_w = 40 M against 5.581e-3 of the smooth-edge data (expected: rho_0 fixed at 44 M).
  Figures looked at: es_expansions, es_reference, check_3d, code_t0. Confirmed.
- L1 confirmed (run D-bh-dress-20261115-145546-5259f48, `lead_drift_recheck.png` looked
  at): drift 50 -> 490 M of the 20 M mean +2.95e-4 (M/8), +3.67e-5 (M/16), as the helper;
  M/16 max |D| on [50, 210] M 8.2e-6; 5 M mean peak-to-peak in 220-255 M 9.33e-5 (M/8),
  9.28e-5 (M/16); raw 300-340 M 1.52e-4 / 1.48e-4; |S|/M^2 after 5 M 1.8e-7 / 5.6e-9.
  Floor recomputed by hand from these: 8.2e-6 + D_fs 8.0e-6 + 2 sqrt(2) 3.5e-6 = 2.6e-5,
  agreeing with the helper's 2.5e-5 at T = 156 M. Defect found: `figs/drift_floor.png`
  draws the conservative floor (sigma over 50-500 M, about 5e-5), not the headline
  2.0-2.5e-5; README annotated.
- L2 confirmed (run D-bh-dress-20261115-145611-5259f48): `scoping_table.txt` identical.
- L3 confirmed (run D-bh-dress-20261115-145636-5259f48): `reference_table.txt` identical
  except the wall time; peaks 0.86990e8 GeV/cm^3 at 7.579 Gm, 2.4374e18 at 7.746 Gm.
  Source locators checked: FdRW `kerrdm.tex:918-919` footnote (missing r^2/Delta in SFW
  eq. 3.19) and SFW `SFWpaper.tex:443` ("a factor of three smaller at its peak", and the
  8Gm -> 4Gm sentence). New: SFW's "factor of three" is 2.59 from their own curve (the
  package's peak ratio); added to the kb request.
- L4 confirmed (run D-bh-dress-20261115-145610-5259f48, `lead_infall_recheck.png` looked
  at): M_ta/M = 1.52542, 2.62815, 4.87098 at a/a_i = 2, 4, 8 for all eps; mass that has
  reached r = 0: 1.19019, 1.82763, 3.21526 (0.24, 0.02, 0.12 per cent below the helper's
  absorption-at-2M values, as predicted); coefficient 0.55811 at a/a_i = 100, limit
  0.56475. The helper's M_ta = 2.630 and 4.875 are 7e-4 and 8e-4 relative above the
  closed form (shell-sampling or snapshot timing; immaterial). The secondary_infall
  helper's remark on scope/JOURNAL.md is not a defect: "over a quadrupling 1.63 M" is
  the dust that turned around (2.63 M with the hole), as the preceding sentence states.
- L5 confirmed with a condition (by hand): with E = -M/r and M(r) = M + (4 pi/3) rho_i r^3
  the dust's synchronous slice has KT = KL = -H_i, (dR/dl)^2 = 1 + 2E = 1 - 2M/r, and the
  Misner-Sharp relation (dR/dl)^2 = 1 - 2m/R + R^2 KT^2 holds identically, so both
  constraints are satisfied (momentum: KL = d(R KT)/dR with KT = -H). With a vacuum core
  of areal radius r_c the same E(r) needs a hole of Misner-Sharp mass
  M + (4 pi/3) rho_i r_c^3 = M (1 + 13.5 eps^2) for r_c = 3 M ("over-massive"), and inside
  r_c a vacuum f-slice with f(r_c) = H r_c (r_c/2M_h)^(1/2) (KT continuous), f(2M_h) = 0.
  Each shell then follows the radial Kepler law exactly in proper time and areal radius;
  the apparent-horizon mass on any spherical slice is m of the shell at R = 2m. The
  mapping in `secondary_infall/RUNS.md` section 1 is correct with this condition.
- L6 confirmed (by hand): McVittie radial null rays dR/dt = f^(1/2)(HR +- f^(1/2)),
  f = 1 - 2m/R; apparent horizon f = H^2 R^2, R_AH = 2m(1 + 4 m^2 H^2 + O(m^4 H^4)),
  d ln M_AH/d ln a = 4 m^2 d(H^2)/d ln a = -12 (mH)^2 in EdS. The REFERENCES.md text
  called the stalling family "outgoing"; corrected.
- Further review findings (no rerun): (i) the einstein_straus README said the 1+log
  lapse grows like exp(6Ht) in the dust; along the dust alpha = 1 + 6 ln a (d tau =
  alpha dt), about 4.9 at tau = 200 M (run D-bh-dress-20261115-145950-23fa1c7); README
  corrected. (ii) The D-pre-4 floor belongs to an asymptotically flat vacuum puncture with
  the boundary at 128 M and the standard puncture gauge; the first Einstein-Straus run
  has dust, a Painleve-Gullstrand exterior, the boundary at 180-256 M and possibly another
  lapse, so its floor must come from a matched vacuum control (same table without dust),
  not from D-pre-4 alone [JUDGEMENT]. (iii) The tracer side finding of puncture_drift
  (release card executable, run D-bh-dress-20261115-143918-a5c125a, figure looked at) is
  a blocker for trusting any particle push on cards until core explains it. (iv) The
  scope cost model shows that the D-pre-1 data set as generated (dust to 106 M) costs
  11.3 card-hours at M/16 for 200 M; with the outer dust edge at 60 M, 2.9 (M/16) and 1.4
  (M/8) (run D-bh-dress-20261115-145950-23fa1c7).
- Caveat on these checks: I read the helpers' reports before checking, so they are not
  an artefact-only verification in the sense of CLAUDE.md (models and roles); a fresh
  verifier is still needed for the gate (stage/G0/OPEN.md).

## 2026-11-15T15:20Z  session lead-wave1 (Opus)  commits 5259f48..d157621  runs D-bh-dress-20261115-065141-5fdc744, -145546-5259f48, -145610-5259f48, -145611-5259f48, -145636-5259f48, -145950-23fa1c7

- did: merged main (up to date); re-checked the five helper packages from their artefacts
  (predictions L1-L6 and outcomes above); fixed three wording defects (McVittie ray family
  in scope/REFERENCES.md; 1+log lapse growth in einstein_straus/README.md; the floor
  figure note in puncture_drift/README.md) and the local-time run ids of
  einstein_straus/nrun.py; wrote stage/G0 (REPORT, EVIDENCE, OPEN, CHECKLIST) and
  stage/G1 (STATUS, CHECKLIST) with the first full-relativity run ES-1 and its
  prediction; 12 outbox files; STATUS, HANDOFF, RISKS.
- found: everything the helpers claimed that I re-ran was reproduced (symbolic identities
  48/48; drift +2.95e-4 / +3.67e-5; scoping table and spike reference identical; infall
  masses within 1e-3 by my own closed form). New: the ES data set as generated costs 11.3
  card-hours at M/16 for 200 M (dust to 106 M), 2.9 with the outer edge at 60 M; along
  the dust the 1+log lapse grows as 1 + 6 ln a, not exponentially; the McVittie drift
  formula is right but the ray family was mislabelled; the LTB mapping of D-pre-3 holds
  only with an over-massive hole when a vacuum core is cut out.
- evidence: runs above; figures looked at by the lead: einstein_straus es_expansions,
  es_reference, check_3d, code_t0; spike ref_hernquist, stationarity_profile;
  secondary_infall selfsimilar, growth; puncture_drift drift_floor, tracer_check; lead
  lead_drift_recheck, lead_infall_recheck, first_run_plan.
- changed my mind about: the D-pre-4 floor as the floor of the null test. It is the floor
  of an asymptotically flat vacuum puncture; ES-1 needs a matched vacuum control V-1.
- open: Kerr spike; AthenaK Newtonian-mode run; ES-1 and V-1 (blocked by core); working
  note v0, schematics, fresh verifier; boundary control for the D-pre-4 excursions. No
  card job submitted (no card-hours named for this session); no pending runs.
- helpers' journals: scope/JOURNAL.md, einstein_straus/JOURNAL.md, spike/JOURNAL.md,
  secondary_infall/JOURNAL.md, puncture_drift/JOURNAL.md.

## 2026-11-15T19:30Z  session lead-wave2 (Opus)  predictions of the lead's wave-2 re-checks, written before they run

Scripts in `stage/review_wave2/` (mine, written without the helpers' analysis code; they
read only registered outputs). Each check names the helper's claim and what refutes it.

- W1 (es_runs, closed forms) My own cycloid with the slice energy E = -M(1 - f^2)/R0
  (f of `es_model.EinsteinStrausBH.f`, outgoing start dR/dtau = f sqrt(2M/R0)) gives the
  crossings of R = 2M at tau = 14.83 (R0 = 6), 34.44 (10), 244.7 M (20) and the wall
  (36^1.5 + 1.5 sqrt(2) tau)^(2/3) = 46.99, 56.80, 65.84, 74.29 M at tau = 50..200 M.
  Refuted by a difference above 0.01 M from `es_runs/results/predictions.json`.
- W2 (es_runs, 1+log model) My integration of d alpha/dt = 6 alpha H(a), da/dt = alpha H a
  (EdS, H = H0 a^-1.5, H0 = 5.58116e-3) gives alpha = 1 + 6 ln a and at t = 200 M
  alpha = 10.8, tau = 1.25e3 M; refuted by more than 1 per cent from the helper's table.
  [JUDGEMENT] With zero initial shift the plateau dust is at rest in the coordinates, so
  no dust reaches the outer boundary even though its areal radius grows about fivefold.
- W3 (es_runs, data) es.nrp holds 696828 particles, of which exactly 140 have m = 1e-30
  (the tracers) and the rest sum to 1.73967 M; v1.nrp holds the same 140 tracers only.
  Refuted by any tracer with m = 0 or a dust mass off by more than 1e-6.
- W4 (es_runs, mesh) my own leaf count of the input geometry is 344 MeshBlocks, equal to
  the number in the smoke run's log; refuted by any other number.
- W5 (spike, K2) my own counts by Boyer-Lindquist radius from the Kerr-Schild snapshots of
  run D-bh-dress-20261115-172611-1e40191 (a = 0.8): late-half over early-half mean counts
  within 1 per cent in 4-6, 6-10, 10-16 Gm, mean Lz in 0-4 Gm 2.27 +- 0.05; my own C_V
  from the Carter radial potential has its local minimum 10.3 at a = 0.75, E = 0.97,
  Lz = 2 (FdRW caption). Refuted by a ratio off by more than 2 per cent or C_crit off by
  more than 0.05.
- W6 (secondary_infall) my own implementation of the definitions in nm_analyze.py
  (turned: v_r < 0 at some snapshot; passed: other side of the centre or outgoing after
  turning) on the snapshots of N128c (D-20261115-171503-4262f03) gives M_ta = 2.597 M and
  dress 0.797 M at a/a_i = 4 to 0.3 per cent; the mass inside the outermost zero of the
  mean radial velocity is within 10 per cent of M_ta [JUDGEMENT]. Refuted beyond these.
- W7 (verifier C7) McVittie: x = R_AH/(2m) solves x = 1 + 4 h^2 x^3, and
  d ln M_AH/d ln a = -12 h^2 x^2/(1 - 12 h^2 x^2) (my derivation, EdS H ~ a^-1.5):
  -1.20e-3, -1.10e-2, -0.151 at h = 0.01, 0.03, 0.1, as the verifier printed; refuted by
  a difference in the third digit.
- W8 (verifier C5) capture of a particle at radial rest at r_ta in Schwarzschild: the
  threshold L solves (1 - 2/r_ta)(1 + L^2/r_ta^2) = V_max(L); L/r_ta = 0.221 at
  16.1 M and 0.113 at 33.4 M as the verifier printed; refuted beyond 0.002.
- W9 (verifier C8) the MeshBlock counts 3200 (M/32) and 4712 (M/64) are in the logs of
  run D-20261115-171953-908afff as printed by AthenaK itself; refuted by other numbers.
- W10 (note) the note compiles from a clean copy with latexmk to 10 pages; the ledger
  script reproduces the ledger table byte for byte; three ledger numbers I pick (the drift
  +2.95e-4, the wall at tau = 200 M, the spike peak 0.8699e8) equal the run outputs.

## 2026-11-19T15:20Z  session lead-wave2b (Opus)  predictions of the lead's wave-2b re-checks, written before they run

Outcomes of W1-W10 (lead-wave2, 2026-11-15): in `stage/REVIEW-wave2.md` sections 1-5 (that
session was cut off before its journal entry; this entry and the next close it).
Script `stage/review_wave2/es_finish_check.py` (mine; written without opening the helper's
`analyse.py`, `es_extra.py` or `probe_fronts.py`); it reads only the registered outputs of
ES-1 (D-20261115-172726-60ba4c2) and V-1 (D-20261115-172730-c6d151b). Exact references from
`es_runs/results/predictions.json` (checked as W1).

- Y1 horizon mass (column 3 of the finder summaries): M_AH(100 M) - 1 = +9.55e-4 (ES-1),
  +9.37e-4 (V-1); max over 100 <= t <= 200 M of |M_AH(t)/M_AH(100 M) - 1| = 3.40e-4 and
  1.37e-4; max |drift(ES-1) - drift(V-1)| = 2.04e-4, 1.49 times V-1's floor, below the 3
  of the refutation criterion. Refuted by a relative difference above 2 per cent in any of
  these or a ratio of 3 or more.
- Y2 wall (tags 56-69): my own areal radius R = r sqrt(B), B = (tr gamma - n.gamma.n)/2
  (tangential part of gamma_ij at the particle, positions from `traj.bin`, metric and
  proper time from `trajmet.bin`), against (36^1.5 + 1.5 sqrt(2) tau)^(2/3): max relative
  error for tau <= 200 M 2.2e-3 (ES-1), 1.6e-3 (V-1), each within 10 per cent of these
  numbers, both below the 1 per cent of criterion 2. Refuted beyond either.
- Y3 crossings of R = 2M, linear interpolation in tau: groups R0 = 6 and 10 M (tags 0-27)
  14.826 and 34.437 M within 0.01 M of the helper's numbers (exact 14.8269, 34.4423 M);
  group R0 = 20 M (tags 28-41) crosses in ES-1 near t = 177 M at tau = 244.1-244.5 M and not
  in V-1 by t = 200 M. Refuted beyond 0.01 M or by another crossing pattern.
- Y4 1+log lapse (history column 13, probe at x = 46 M): 1.292, 1.662, 1.636 at t = 10, 25,
  50 M (A2's model 1.377, 2.096, 3.577); proper time of the +x tracer of R0 = 48 M at
  t = 200 M 279.5-279.9 M. Refuted beyond 1e-3 in the lapse or 0.5 M in tau.
- Y5 dust and wall, last snapshot of ES-1 (t = 200 M) and the snapshot at t = 100 M: for each
  of the 14 wall tracers, every dust particle within 10 degrees of its direction lies
  outside it in coordinate radius by more than 0.1 M. Refuted by any dust particle inside.
- Y6 cost from the manifests: 0.769 + 0.672 = 1.44 card-hours. ES-1G (Slurm 4636) has used
  no card time at the time of the check.

Outcome of Y1-Y6 (run D-20261119-151039-b2ce968; the same numbers and a figure with legible
titles in D-20261119-151119-58b2102, `es_finish_check.png` looked at). My first run
D-20261119-151012-b4afa8a read S_x (trajmet column 15) as the proper time (my index slip:
the proper time is column 13): its Y2-Y4 are void, Y1, Y5, Y6 are the same; it stays on
record, superseded.
- Y1 HELD: M_AH(100 M) - 1 = +9.55e-4 / +9.37e-4; max |drift| over 100-200 M 3.40e-4 /
  1.37e-4 (both at t ~ 196-200 M; over 100-165 M 9.3e-5 / 4.2e-5); max |ES-1 - V-1| 2.04e-4
  = 1.49 x V-1's floor; the two horizon masses split by more than 1e-9 from t = 19.5 M.
- Y2 HELD: wall, tau <= 200 M, max |R/R_w - 1| = 2.196e-3 (ES-1, axis tracers), 1.594e-3
  (V-1, diagonal tracers), my areal radius from the tangential part of gamma_ij.
- Y3 HELD: ES-1 14.8263 and 34.4368 M (V-1 14.8263, 34.4365) against exact 14.8269 and
  34.4423 M; group R0 = 20 M in ES-1: 14 of 14 cross, mean tau 244.33 M at mean t = 177.3 M
  (exact tau 244.74 M); in V-1 none, largest tau at the end 243.43 M.
- Y4 HELD: plateau probe 1.2921, 1.6619, 1.6355 at t = 10, 25, 50 M against my own model
  1.377, 2.096, 3.577 (the A2 failure is real); tau of group R0 = 48 M at t = 200 M
  279.49-279.88 M (V-1: 248.53-248.62 M).
- Y5 HELD: smallest margin of dust outside the wall tracer's 10-degree cone 0.154 M
  (t = 100 M) and 0.126 M (t = 200 M), on the diagonal tracers; 0.38 M on the axis tracers;
  no dust inside. (The helper's fitted-wall margin 0.136 M at 200 M is the same picture.)
- Y6 HELD: 0.7694 + 0.6719 = 1.441 card-hours; `nrpic-run budget`: G1 used 3.62, reserved
  0.98 (ES-1G, Slurm 4636 still pending at 15:12 UTC), left 25.40 of 30.

## 2026-11-19T15:35Z  session lead-wave2b (Opus)  commits 6bd89c14..(this entry)  runs D-20261119-151012-b4afa8a (superseded), D-20261119-151039-b2ce968, D-20261119-151119-58b2102

Closes the cut-off lead session of wave 2 as well (its outcomes W1-W10 are in
`stage/REVIEW-wave2.md` sections 1-5; it wrote no journal entry, STATUS or HANDOFF).
- did: merged main (decision 0016, wave-2b harness); read the brief ranges (S4, track sheet,
  gates, context protocol); rechecked the wave-2b helper `es_finish` from its artefacts with
  my own script (Y1-Y6, predictions above); looked at eleven of its figures and at mine;
  `nrpic-run verify` on ES-1, V-1 and all twelve analysis and pre-flight runs (PASS); wrote
  `stage/REVIEW-wave2.md` sections 6-9; recollected the G0 and G1 checklists, set G0 C17 to
  PASS (VERIFIER.md, 0016 items 1 and 4) and G1 C2 to PASS (ES pipeline on AthenaK output),
  rewrote G1 STATUS/OPEN/REVIEW/EVIDENCE and G0 OPEN; ran nrpic-stage verify and report for
  G0 and G1; posted two requests (orch: verifier and rulings for G1; core: the ES test outcome
  in core_gauge/READY); rewrote STATUS, HANDOFF, RISKS. No inbox messages were waiting.
- found: every number of the helper's outcome I recomputed agrees (drift windows to the
  printed digits, wall 2.196e-3 / 1.594e-3, crossings 14.8263 / 34.4368 M, the 1+log lapse,
  dust outside the wall by at least 0.126 M, 1.44 card-hours). New from my check: the
  horizon's coordinate radius stays below 2.6 M, inside the M/8 region (closes the wave-2
  [TO VERIFY]).
- evidence: runs above; figures `es_finish_check.png` (mine) and the helper's
  `horizon_mass`, `wall`, `lapse_probes`, `axis_profiles`, `extra_horizon`,
  `extra_tracers_vs_t`, `probe_fronts_t100_V-1`, `es1g_model`, `preflight`.
- changed my mind about: ES-1 as the null test. With 1+log it is a vacuum-bubble benchmark
  (wall, crossings, horizon against the control), not a null test in expanding dust; that
  needs a slicing that follows the dust (ES-1G). And the floor: on the ES mesh it is set by a
  late common drift of open cause, not by the D-pre-4 number.
- failed on my side: run D-20261119-151012-b4afa8a read S_x as the proper time (index slip);
  superseded within a minute, kept on record.
- decided: ES-1G prediction G1 judged as written on R0 = 40 and 48 M (R0 = 48 M reported
  separately); late-drift controls after ES-1G in the order V-1 with the boundary at 384 M,
  then V-1 at M/16; no card run submitted in this session (none allotted).
- open: ES-1G (Slurm 4636, queued, 0.98 card-hours reserved); cause of the late drift; G1
  items C7 (orch ruling), C9 (schematic), C17 (fresh verifier); the wave-3a package
  `flux_tools/` (unreviewed).
- addendum (15:50Z): `nrpic-stage verify` (G0 and G1, `--no-checksums`, commit b7777f44,
  after merging main again: decision 0018) fails only `runs`, for the queued ES-1G
  (status submitted); the note's claims check was rerun first (D-20261119-154336-1480741)
  because the rewrite of stage/G1/STATUS.md moved its line locators (values unchanged).
  `nrpic-stage report`: G0 verdict FAIL for that one reason only (lead's note in the
  report: complete for review); G1 FAIL (C7, C9, C17 open; no verifier). A first full G0
  verify on e3d014f was stopped by PID (stale commit) and a full G1 verify on 792b185 was
  stopped by PID after main moved.

## 2026-11-21T06:35Z  session lead-wave3-batch2a (Opus)  predictions of the lead's wave-3 re-checks, written before they run

State found: main merged (release core-v0.4); G0 signed (coord/GATES.md, 2026-11-20); no D
job in Slurm; four runs left open by the cut burst of 2026-11-20 (point shells
D-20261120-222515-c2ef5b8, R8 D-20261120-222550-e472402, drift pre-flight
D-20261120-222820-94f20b3, card run (b) V-1B D-20261120-222625-63abd72: chain DONE (tlim) at
16:43 PST) all ended with exit 0 and were closed by me with `nrpic-run finish` (V-1B: 0.7775
card-hours, drift_controls' Pb5 predicted 0.78 +- 10 per cent). Packages finished since the
wave-2b lead: es_runs (ES-1G closed), verifier_g1 (VERIFIER.md). Cut and still open:
flux_tools (ES-F not submitted), drift_controls (V-1B not analysed), secondary_infall (runs
of wave 3 not analysed), note (v1 text and figures, PDF not rebuilt).
Script `stage/review_wave3/wave3_check.py` (mine; readers copied from my predecessor's
`stage/review_wave2/es_finish_check.py`, not from the helpers' code); it reads only
registered outputs. File layouts: header of the finder summaries (`# 1:iter 2:time 3:mass
... 11:meanradius 12:minradius`), traj.bin 8 doubles and trajmet.bin 17 doubles
(`athenak/src/particles/nrpic_io.cpp:803-814`, proper time index 12), `docs/FORMATS.md`
(`.nrp`).

- Z1 ES-1G horizon (D-20261119-142633-6f72922, `es.horizon_summary_0.txt`): M_AH(100 M) - 1
  = +1.141e-3; drift M(t)/M(100) - 1 over 100-199.5 M reaches +6.96e-3 (minimum -4.17e-4);
  mean coordinate radius 1.40 M at t = 25 M and 0.78 M at 199.5 M. Refuted by a difference
  in the third digit.
- Z2 ES-1G tracers (traj/trajmet): wall tags 56-69, my areal radius r sqrt(B) against
  (36^1.5 + 1.5 sqrt(2) tau)^(2/3): max |R/R_w - 1| over the whole run at most 1.7e-4
  (tau to about 206 M); group R0 = 6 M (tags 0-13) crosses R = 2M at tau 14.8261 (exact
  14.82692, claimed error -8.6e-4 M, I accept +-2e-4 M of that); group R0 = 48 M (tags
  84-97) proper time at the last record (t = 200 M) 205.3 M +- 0.3 M. Refuted beyond these.
- Z3 V-1B (D-20261120-222625-63abd72), drift_controls' prediction Pb1 (entry 2): D(199.5 M)
  from t0 = 100 M above -5e-5. My own odds [JUDGEMENT]: 60 per cent that Pb1 holds, given
  that ES-1G's exterior mass is lost from the faces inward (es_runs K1) but V-1 has no
  exterior matter; I expect at least the sign of V-1's late drift (-1.37e-4) to be reduced
  in size by half. Also Pb2: V-1B and V-1 masses separate by more than 1e-6 between 110 and
  165 M. This is a first reading for the lead's plan; drift_controls' full judgement
  (Pb1-Pb5 with compare_runs.py) stays with the package.
- Z4 verifier V2 (dress at a/a_i = 2): the track's own table (secondary_infall/README.md
  lines 104-111) gives dress deviations at a/a_i = 2 of +0.5, +1.4, +3.4 per cent for N128c,
  N64c, N128Lc against the kernel shells, so the "0.1-0.5 per cent" wording is wrong at
  a/a_i = 2 and holds at 4 and 8; recomputed from `nm_growth_cellcentre.txt` if it carries
  both columns. Refuted if the table gives below 0.5 per cent for all three.
- Z5 flux_tools (data run D-20261119-145022-2208a19, `esf.nrp`, `energy_by_tag.npy`):
  850724 records, 140 with m = 1e-30, all u_i = 0; sum of dust masses 2.815600140293471
  (`esf.json` lattice_rest_mass) to 1e-12 relative; sum of m (1 - 2M/R0)^(1/2), i.e.
  m times energy_by_tag, 2.738654513324783 (lattice_misner_sharp) to 1e-12; both 4.1-4.3e-7
  below the continuum values. Refuted beyond 1e-10.
- Z6 figures I look at before relying on them: es_runs figs/es1g judge_horizon.png and
  slicemass_ES-1G.png; verifier_g1's v2_growth_ratio.png and v3_hern_a0.8.png; flux_tools
  check_esf_construction.png; note figures/schem_architecture.png (G1 item C9: must show
  core's wave-2 capabilities and the ES run chain, no text outside its block); my own
  wave3_check.png.

Outcome of Z1-Z6 (run D-20261121-063617-3f2036f, `wave3_check.json`, `wave3_check.png` looked
at; a development pass of the same script into scratch/D-bh-dress/tmp/w3dev was not registered
and gave the same numbers; its only change was the tick labels of panel d).
- Z1 HELD: M_AH(100 M) - 1 = +1.1410e-3; drift maximum +6.963e-3 at 199.5 M, minimum -4.167e-4
  at 126 M, range on 100-165 M [-4.17e-4, +9.46e-4]; mean coordinate radius 1.398 M (25 M),
  0.776 M (199.5 M).
- Z2 HELD: wall max |R/R_w - 1| = 1.676e-4 over the whole run (tau to 206.4 M); R0 = 6 M: 14 of
  14 cross, mean error -8.51e-4 M (range -8.62e-4 to -8.43e-4); R0 = 10 M: -4.98e-3 to
  +0.91e-3 M; R0 = 48 M at t = 200 M: tau 205.320-205.326 M.
- Z3 Pb1 HELD (my 60 per cent odds were on the right side): V-1B drift from 100 M within
  [-4.84e-5, +1.97e-5] over 100-199.5 M, D(199.5 M) = -9.2e-6 against V-1's -1.363e-4. Pb2
  HELD: V-1B and V-1 equal to rounding until ~90 M, apart by 1e-9 at 116 M and 1e-6 at 133 M.
  Pb5 HELD: 0.7775 card-hours. The late drift of V-1 is the outer boundary. Not by me: Pb3,
  Pb4 (package drift_controls).
- Z4 HELD: dress against the kernel shells at a/a_i = 2: +0.55, +1.40, +3.31 per cent (N128c,
  N64c, N128Lc); at 4: -0.01, +0.15, +0.47; at 8: +0.10; largest for a/a_i >= 3: 0.28, 0.68,
  1.03 per cent. M_ta within 0.12 per cent at 2 and 4, 0.29 at 8. The verifier's V2 is right.
- Z5 HELD exactly: 850724 records, 140 tracers, every u_i = 0; dust rest mass and the
  energy-weighted sum equal `esf.json` bit for bit (2.815600140293471, 2.738654513324783).
- Z6: all eight figures consistent with the numbers (REVIEW-wave3 sections 1-6); defects:
  judge_horizon.png top legend over the data (cosmetic, not fixed).
- Side finding (no prediction of mine): the drift pre-flight's processor re-search at 150 M
  differs from the card summary by 3.1e-8 relative, so drift_controls' C1 (1e-8) is refuted as
  written; recorded for the package.

## 2026-11-21T06:45Z  session lead-wave3-batch2a (Opus)  commits 68db5e73..(this entry)  runs D-20261121-063617-3f2036f; closed D-20261120-222515-c2ef5b8, -222550-e472402, -222820-94f20b3, -222625-63abd72

- did: merged main (release core-v0.4); read CLAUDE.md, charter to "Owners", decisions
  0016-0020, the brief ranges, the wave-3 reports and batch-1 results; found four runs left
  "running"/"submitted" by the cut burst, all ended with exit 0 (V-1B on the card DONE at
  16:43 PST), closed them; committed drift_controls' stranded step-1A outputs (byte-identical
  to D-20261120-222107-cc4937b); rechecked es_runs, verifier_g1 and the finished parts of
  flux_tools, drift_controls, secondary_infall and note from the artefacts (Z1-Z6, all held);
  wrote stage/REVIEW-wave3.md; put the verifier's report into stage/G1 (C17 PASS), marked the
  redrawn schematic (C9 PASS), corrected the D-pre-3 dress wording (verifier V2), stated the
  Kerr gap and hole mass per V3; C16 reopened (note v1 not compiled); seven outbox messages,
  eight inbox messages acknowledged; STATUS, HANDOFF, RISKS rewritten.
- found: the late common horizon drift of V-1 (R13) is the outer boundary: with the faces at
  +-384 M (V-1B) it is gone, floor 4.8e-5 over 100-200 M at M/8. ES-1G's +7e-3 growth comes
  with the exterior lost through the faces: the same cause is likely, not tested.
- evidence: D-20261121-063617-3f2036f (lead), D-20261120-222625-63abd72 (V-1B),
  D-20261119-142633-6f72922 (ES-1G); `nrpic-run verify` PASS on 17 wave-3 runs.
- changed my mind about: R13 was ranked "cause unknown, boundary hypothesis failed its probe
  tests" (wave 2b); the direct control settles it for V-1. The probe tests of wave 2b looked
  for the wrong signature.
- open: G1 NOT met (C7 ruling at orch, C16 note); packages flux_tools, drift_controls,
  secondary_infall, note unfinished (HANDOFF); no card job queued; card-hours 5.19 used.
- stage: `nrpic-stage verify D-bh-dress G1` on 9182d4d (07:07 UTC, 25 minutes, 110 GB of outputs
  hashed): FAIL on clean (untracked drift_controls tools), sync (main moved; merged 0cb321d6), runs
  (three wave-2 runs with outputs outside their sha256 lists; waiver requested), compare (the note's
  fig_newton_numbers.json not refreshed); figure scripts rerun in the clean export PASS. Report:
  FAIL with C7 and C16 open. Gates complete for review: none (G0 already signed).

## 2026-11-21T15:47Z  session lead-wave3-batch4a (Opus)  predictions of the lead's re-checks of secondary_infall (batch 2b), g2runs and note (batch 3), written before they run

Readers: the previous leads' `stage/review_wave3/wave3_check.py` (finder summaries) and
`stage/review_wave2/infall_check.py` (Newtonian-mode snapshots, turnaround and dress flags
re-implemented from nm_analyze's docstring); no helper code. Script `stage/review_wave3/batch4a_check.py`.

- Y1 (g2runs, raw finder summaries of ES-1G D-20261119-142633-6f72922, ES-1GB D-20261121-125900-ea4c442,
  V-1B D-20261120-222625-63abd72, V-1GB D-20261121-125909-06f856e): (a) ES-1GB equals ES-1G within 1e-13
  for t <= 90 M and within 1e-8 to 188 M (claim 2.9e-15, 4.2e-9); (b) ES-1GB drift M(t) - M(100 M) at
  188 M is +4.16e-3 (+-0.02e-3), so the outer boundary is not the cause of the late growth; (c) V-1GB
  drift on 100-199.5 M spans [-5.6e-4, +1.27e-3], V-1B [-4.8e-5, +2.0e-5]; (d) ES-1GB minus V-1GB below
  1e-4 up to 90 M, above 2e-4 from 137.5 M, 3.5e-3 (+-0.1e-3) at 188 M; (e) mean coordinate radius at the
  last time: V-1GB 0.875 M, V-1B 2.20 M. Refuted if any number differs beyond the stated tolerance or
  two units of the last printed digit.
- Y2 (secondary_infall Q16 D-20261121-085652-7e189a2, P192 D-20261121-075559-31835c4): (a) Q16 M_ta and
  dress at a/a_i = 4, 8, 12, 15.96 equal 2.597/0.795, 4.815/2.148, 7.047/3.541, 9.302/4.911 within
  0.3 per cent; (b) no particle of Q16 is missing at its last snapshot; (c) P192 misses 16462 dust
  particles (0.70 M) at its last snapshot and none before a/a_i = 23; (d) Q16 M_ta over the hybrid_cc
  shells (D-20261121-085600-c436f4a) at 15.96 is +0.8 per cent (+-0.2), within 0.3 per cent at 4-12.
  Refuted if my numbers differ by more than these bands.
- Y3 (note): main.pdf has 18 pages; a compile of the committed source in scratch gives no undefined
  reference or citation; the 3.43 per cent the note gives for N128Lc at a/a_i = 2 and the 3.31 of
  stage/G1/STATUS.md come from two different reference tables (my guess: 3.43 against the kernel shells
  of the wave-2 analysis -190541-e27453d, 3.31 against nm_growth_cellcentre.txt), so both are right for
  their reference and STATUS must name one. Refuted if one of them is a misprint of the same table.
- Y4: the figures I look at (compare_horizons, slicemass_ES-1GB, slicemass_V-1GB, axis_profiles,
  w3_Q16_late_profiles, w3_P192_energy, my own panel, two note pages) agree with the numbers.
- Y5 (added 16:05Z, before it runs): the Q16 dust profile at its last snapshot (a/a_i = 15.96), my own
  binning (0.1-dex bins in lambda = r/r_ta on [0.075, 0.3], rho_b(t) = rho_i (a/a_i)^-3 from setup.json,
  r_ta from the zero crossing of the mass-weighted mean radial velocity), against the verifier's seedless
  self-similar m(lambda) (verifier_g1 run D-20261121-031711-0d79cb3, v2_selfsimilar.npz; rho/rho_b =
  (9 pi^2/16) dm/dlambda^3), lies within 25 per cent in every bin (package: 16 per cent against its
  seeded solution). Refuted if any bin deviates by more than 25 per cent; a deviation that moves by more
  than 10 per cent when r_ta moves by 3 per cent is recorded as r_ta-dominated.

## 2026-11-21T16:20Z  session lead-wave3-batch4a (Opus)  outcomes of Y1-Y5; commits d794a485..(this entry)  runs D-20261121-154912-27e91c6, D-20261121-155215-0611c24 (D-20261121-154902-f2724c5 failed)

(The prediction entry above was first headed 15:55Z; it was written at 15:47Z, corrected here.)

- Y1 HELD except one clause: ES-1GB equals ES-1G to 2.9e-15 up to 90 M and 4.2e-9 up to 188 M; ES-1GB's
  drift from 100 M is +4.157e-3 at 188 M (ES-1G at 188 M: +4.157e-3), so the late growth under lapse_leak is
  not the outer boundary and the batch-2a reading is withdrawn; V-1GB [-5.60e-4, +1.265e-3], V-1B
  [-4.84e-5, +1.98e-5]; mean coordinate radius V-1GB 0.875 M, V-1B 2.196 M. Y1(d): the null test reaches
  1.005e-4 at t ~ 62 M, so "below 1e-4 up to 90 M" failed by 0.5 per cent (immaterial); above 2e-4 from
  137.5 M without return; 3.53e-3 at 188 M.
- Y2 HELD: Q16 keeps all 520048 particles; at a/a_i = 8.00 and 15.96 M_ta and dress equal the README to 4e-5;
  at "4" and "12" the snapshots are at 3.976 and 12.020, so absolute values differ (-0.5, +0.2 per cent) but
  the ratios to the hybrid_cc shells agree with the README within 0.05 points (M_ta +0.21, +0.16, +0.17,
  +0.78 per cent; dress +0.42, -0.05, +0.17, +0.10). P192 misses 16462 dust particles (0.704 M) at 29.97,
  the first at a/a_i = 23.56.
- Y3 HELD in its first part (18 pages, no undefined reference; two overfull vboxes of 6.1 pt in the page
  builder), REFUTED in its guessed cause: the two growth tables are identical; 3.43 is nm_analyze's
  interpolation of the ratio at a/a_i = 2, 3.31 my predecessor's interpolation of the masses, between
  snapshots at 1.954 and about 2.05. STATUS now says 0.5-3.4 per cent.
- Y4 HELD: batch4a_check.png, batch4a_profile.png, compare_horizons.png, axis_profiles.png,
  w3_Q16_late_profiles.png agree with the numbers (cosmetic: compare_horizons panel (c) legend on the data).
- Y5 HELD: Q16 profile at 15.96 against the verifier's seedless self-similar solution, my r_ta = 246.4 M:
  largest deviation 16.3 per cent (bin next to the outermost caustic), rms 10.6; with r_ta -3 / +3 per cent
  24.9 / 21.6 per cent (moves by 8.6 points, below my 10-point mark for "r_ta-dominated").
- Side failure: my first registered run D-20261121-154902-f2724c5 failed on a Python syntax error (a
  keyword with a minus sign); kept on record; the script was fixed and rerun.

## 2026-11-21T16:30Z  session lead-wave3-batch4a (Opus)  close of the session

- did: merged main (core-v0.6, rulings 0021-0022); read CLAUDE.md, charter to "Owners", decisions 0021-0022,
  the brief ranges, the batch 2b and 3 reports; rechecked secondary_infall, g2runs and note from their
  artefacts (Y1-Y5, two registered runs, five figures looked at); wrote stage/REVIEW-wave3.md sections 9-10;
  G1: C7 PASS (decision 0021 item 2 wording, Q16 and Y5), C16 PASS (note v1), CHECKLIST, STATUS, OPEN,
  EVIDENCE, REVIEW recollected; nrpic-stage collect, verify, report; WRITING_GUIDE exception 1 extended to
  data keys; outbox to orch and core; four inbox messages acknowledged; STATUS, HANDOFF, RISKS rewritten.
- found: lapse_leak's late growth is the gauge at the hole, not the faces (ES-1GB); D-pre-3 holds to
  a/a_i = 16 under the ruled wording, with the profile within 16 per cent of two self-similar solutions.
- changed my mind about: R13 for lapse_leak (my predecessor's boundary reading was a judgement; tested by
  ES-1GB, failed).
- open: G1 complete for review, not passed; ES-F (Slurm 4806) running since ~16:14Z; ES-1GB ends at 188 M:
  its chain was capped at one segment (MAX_SEGMENTS=1 from its 0.98 card-hour reservation), segment 2 (Slurm
  4805) stopped without running; closed by me at 16:40Z (failed, 0.83 card-hours);
  drift_controls and flux_tools packages open (HANDOFF); G2 null test without lapse_leak next (ES-1B).

## 2026-11-21T20:54Z  session lead-wave3-batch5 (Opus)  commits 7bc64213..(this commit)  runs D-20261121-202137-7bc388e, -202142-ce0f509, -202935-53afc1a, -202936-ebc09f0, -202936-992542e, -203042-82deeec, -203149-4904e96, -203124-a34cf1f, -203131-8ee2a49, -203150-15f2bad, -203151-37e7b2d, -203151-59c54fb, -205226-3cfbc20

- did: merged main (G1 signed with reservations, rulings 0025); closed ES-F (Slurm 4806, one 48.7-min
  segment, 0.81 card-hours) with g2runs/tools/finish_g2.sh and judged it from the raw outputs (finder
  file, accretion history, two figures looked at) against flux_tools entry 7 (g2runs entry 10, REVIEW-wave3
  section 11); designed the long runs toward G2 (package g2long: input builder with a self-check that
  rebuilds V-1B, criteria N and G and predictions committed before any run, entry 1); four processor smoke
  tests (all held); found and fixed the ES-F table limit (345 M, exterior = zero) before any card time
  (entry 2, data run -203042-82deeec); registered five chains on release core-v0.6 (R1 V-1L, R2 ES-1L
  pending; R3 ES-FL, R4 V-1L16, R5 ES-1L16 held behind a setsid sequencer); Q16-256 (second resolution of
  Q16) started on six threads with its prediction first; outbox info to orch (card-load-batch5).
- found: ES-F meets the track sheet's G2 matter criterion at M/8 and faces +-192 M: M_AH follows the exact
  LTB mass at the horizon to 0.25 per cent (tau <= 250 M) and the removed flux to 1.5e-3 after the
  control's finder history (raw 9.9e-3). Failed predictions: P3 (i) "holds" fails at one finder sample
  (t = 0.5 M, 449 sigma with sigma = 2.8e-5 there; the G2 refutation clause is not met); P3 (ii-tau)
  "likely fails" did not (0 violations, min margin +0.075 M). M/16 at t = 0 brings the finder offset from
  -7.6e-3 (M/8) to -1.8e-4 (S3).
- changed my mind about: the plan of batch 4a (ES-1B/V-1B at +-384 M to 200 M): replaced by ES-1L/V-1L at
  +-768 M to 500 M, which contains the same comparison and avoids the faces until ~540 M.
- open: all five chains and Q16-256 (HANDOFF); G2 package not started; drift_controls (three untracked
  tools left as found), flux_tools README, note v2. Card-hours used this session: 0 (ES-F's 0.81 was
  booked by its own run); caps registered 22.5.

## 2026-11-23T02:30Z  session lead-batch10a (Opus)  commits f1f2f92c..(this commit)  runs D-20261123-020550-f9a3482, -020606-fa0046c, -020614-7ba5874, -020626-183c254, -020756-e9922e7, -021027-e3af9b8, -020011-bd47394, -020531-6dbd75c, -020535-dccfd30, -020538-0290d15, -022715-ab5d983, -022725-a553496, -022726-1b133af, -022727-1c17e73

- did: merged main; closed R1-R4 and Q16-256 (nrpic-run finish); judged R1-R4, ES-FL and R5 to 225.6 M
  against g2long entry 1 from registered analyses (judge_long.py new; esf_criteria.py gets --tau_max) with
  four figures looked at (g2long entry 5); judged Q16-256 against QR1-QR5 (secondary_infall 02:08Z);
  constraint norms with prediction first (entry 8); follow-up design and predictions before any run
  (entry 6), four processor smoke tests (entry 9), four chains registered (FV4 eligible; FK, FE4, FF4
  held behind a new sequencer); note_v2 moved to note/ (git mv); G1 stage report Looked-at column
  filled; G2 package started (collect, checklist judged, EVIDENCE, OPEN); request to core
  ah-excision-growth-guard; kb's claims answer acknowledged.
- found: N holds at M/8 to 500 M (2.28e-4 vs 2.51e-4); G holds to tau 650 M (0.62 per cent); ES-F's
  faces at +-192 M had moved its horizon mass by up to 3e-3 after 130 M; the vacuum floor is a step at
  240-300 M shared by M/8 and M/16; the finder mass changes sign between M/8 and M/16; horizon excision
  ends at 4 x initial_radius (219 M in ES-FL) [VERIFIED by source and crossing time]; the z4c history
  norms measure the inside of the horizon. Failed predictions: V3, E2 (sharp bounds), V3/E3 radii, F2
  (400, 500 M), F3 median and D1, F4 (reason 3), H1, H2, QR3 per-bin, QR4 slope.
- changed my mind about: the late finder bias at M/8 (+9e-4) being a resolution error that shrinks
  toward zero: at M/16 it is -2.5e-4, so the series is not yet monotone; and about the floor being set at
  the horizon: it is not.
- open: R5 (job 4920), FV4 (4933), FK/FE4/FF4 held (4934-4936); G2 gaps in stage/G2/OPEN.md;
  drift_controls untracked tools. Card-hours used by this session's own jobs: 0 so far (the batch-5
  chains read here used 12.84 h); caps registered 9.0.

## 2026-11-24T12:51Z-14:20Z  session lead batch 11 (Opus)  commits fdca9208..(this)  PAUSED at 06:18 PST

did: merged main; found the batch-10a sequencer ended normally; closed R5 (ES-1L16, 300 M) and FV4 (V-1L4,
  300 M); resumed the three chains cut by preemptions from their newest restart (FF4 from 456 M, FE4 from
  t = 0, FK from 200 M; segment caps raised); new sequencer g2long_seq3 (FK, then FN4). Analyses (registered):
  judge_long with R5 (H3 holds at M/16), judge_conv (P1 holds, P2 refuted, P3 holds as description, P4 holds),
  XC exterior constraint norms (XC1 holds, XC2 narrowly), boundary/gauge figure, slice mosaic. Data at 4N and
  N/4 (D1 holds), smoke tests S7-S9 hold; FN4 (4N, 400 M) registered and held; FNQ and FL16 wait for card
  allotment (request to orch). Started the finder test FP and FP-ext (processors), still running at the pause.
  Committed the three drift_controls tools as work in progress (decision 0030 item 1). G2 ladder table
  (stage/G2/LADDER.md), new tools (probe_long, fp_analyse, xc_plane, slice_mosaic, boundary_gauge,
  schem_ladder, make_followups2), fluxio.drop_overlaps for preempted segments.
found: the vacuum excursions at 230-300 M (the "floor" of N) are plateaus of the finder's stopping rule
  (mass_tol 1e-5, warm start): the tight finder moves by <= 1.8e-5 (M/8) on the same dumps [from the FP log;
  registered judgement pending]. Exterior constraints bounded; in the dust they look like particle noise.
changed my mind about: the attribution of the D-pre-4 and g2long excursions to the outer boundary (R4).
open: judge FP/FP-ext; FE4, FF4, FK, FN4 on the cards; FNQ/FL16 allotment; note v3; G2 verifier.

## 2026-11-24T17:23Z-18:20Z  session lead batch 11b (Opus, resumed after the pause)  commits 16309595..(this)  runs D-20261124-172410-e8afc73, -172508-c847ee4, -172725-2f426b6, -172745-72472ed, -172838-3a30e48, -173137-f358715, -175356-0f40f1a, -175505-a1053fa

did: merged main (decision 0032); closed FP and FP-ext (finished after the pause) and judged them with
  fp_analyse (figure layout fixed, rerun byte-identical in numbers); posted finder-stopping-rule to core;
  registered FNQ (N/4) and FL16 (M/16 growth) under the raised allotment, held behind FK and FN4 in the
  running sequencer; restart cadence of decision 0032 through the chains' EXTRA_ARGS (FK, FN4, FNQ 25 M;
  FL16 12.5 M); test FE (predictions first, entry 16) on the early dumps; ladder schematic registered and
  redrawn; G2 checklist, evidence, ladder, open list, report; review sections 17-18; acked kb's sources
  message; info to orch closing the allotment request. Cards held all session by another user's
  priority jobs: no card run moved.
found: FP2, FP3 hold - the vacuum floor of 1.2e-4 is the finder's stopping rule; converged-finder drift
  1.8e-5 (M/8, to 500 M), 3.9e-6 (M/16). FP4 refuted (offset changes sign over three meshes). FP-ext (ii),
  FE1, FE2 missed their bounds without being refuted. FE: the bubble's horizon mass dips by 4-6e-5 at
  100 M at both meshes; the null difference has no trend after 150 M (<= 7.3e-5 at M/8 over 100-500 M).
  A16 against A32 is a constant -1.8e-4 on every mesh.
changed my mind about: the "step by 150 M, halving at M/16" of entry 14 (it was the reference time
  falling into a dip); the meaning of D's noise floor (the finder's, not the slice's).
open: six card runs (HANDOFF table); FE4 dumps for the dip at M/4; note v3; G2 verifier; rerun script.
  Card-hours used this session: 0.

## 2026-11-24T21:00Z-21:15Z  session batch 12 (Opus, short: card runs into the shared queue)  commits 27e96397..(this)  runs none (no run registered or closed)

did: merged main (decision 0033, nrpic-queue); found the four jobs cancelled at 12:00 PST under the cap of
  five (sacct): 5181 FK (pending resubmission after the preemption of 5144, which had run 3.5 min from
  rst/esflk.00005), 5170 FN4, 5174 FNQ, 5175 FL16 (never ran). FF4 (job 5152) and FE4 (job 5153) had
  reached tlim before (chain STATUS DONE). Wrote g2long/tools/continue_chain.sh (continues a registered
  chain in place: one job via scripts/submit_chain.sh on the run directory with JOB_NAME = run id and the
  chain's own PROC_NAME, MAX_SEGMENTS, EXTRA_ARGS and executable, byte-checked; records the continuation
  in the manifest); dry runs pass on the four, refusals on a DONE chain and a malformed id. Continued the
  four in place rather than closing them as stopped and registering anew: nrpic-run cannot pass PROC_NAME,
  and the run ids, manifests, predictions and reservations stay as written. Queue entries, priority 2
  (stage/G2/OPEN.md item 1): q0008 D-FK, q0009 D-FN4, q0010 D-FNQ, q0011 D-FL16, no --after. Acked the
  two orch messages of 2026-11-24.
found: nothing new about the physics (no analysis in this session). The predictions written before the
  runs (g2long entries 6, 10, 12, 15) stand unchanged.
open: the four entries wait (account at 5 of 5 jobs at 13:05 PST); FF4 and FE4 to be closed with
  nrpic-run finish and read. Card-hours used this session: 0.

## 2026-11-25 03:46-04:35 PST, lead of batch 17 (Opus; analysis round, decision 0038)
did: merged main; acked five messages (kb claims 682 -> 862 and 409: D's texts already quote the corrected
  wording - 15 per cent is the 8Gm -> 4Gm variant, Gondolo-Silk a factor three below; core SIGTERM restarts;
  orch release core-v0.7 x2; kb superseded claims). Closed FK by hand (new g2long/tools/close_by_hand.py:
  nrpic-run finish refuses manifests with `continuations`), FF4 and FE4 with nrpic-run finish, FN4 by hand
  (04:28). Registered readings: fk_compare (new) D-20261125-115637-7ee26c1,
  esf_criteria FK -115647-fd2f3f7, np_partial (new) -115729-011d028, esf_criteria FF4 with control V-1L
  -121034-8f82998 and V-1L4 -121123-143a007, judge_conv with FE4 -122227-3eb563a, esf_criteria FN4
  -122827-c5735f8, xc_plane XN -122849-43db157; every figure looked at.
  Wrote g2long entries 18-21, stage/G2 OPEN (item by item, queue mapping, relaxed-lapse table), CHECKLIST,
  EVIDENCE, REVIEW-wave3 sections 19-20; posted finish-refuses-continued-chains to orch.
found: FK confirms the mechanism: with horizon excision kept on, the (iii) medians stay at 0.16-0.24 per
  cent (ES-FL steps to 0.6 at tau_rem ~285 M), D3 after 220 M stays below 3e-3, and the horizon mass is
  unchanged (2.2e-5 at 399.5 M): P7-P10 hold. Criterion G holds for FK and at M/4 (own-mesh control).
  FN4 (4N) agrees with FK in removed m E_K to 0.4 per cent and in M_AH to 5e-4 (N2, N3, read before its
  close; N1, N4 and XN hold after it: the exterior residual is particle noise, N^-1/2). The null test FAILS at M/4: 4.6e-3 by 300 M against 2e-4 at M/8 and M/16 (P5 refuted).
failed: P5 (refuted), P6, P11 (costs), P13 as written, P12 with the M/8 control. Unexplained: FK removes
  29.5 per cent of its dust before the exact crossing (ES-FL 0.23 per cent) [TO VERIFY].
changed my mind about: "the null difference does not depend on the horizon resolution" (entry 5, H3) -
  true for M/8 and M/16 only.
open: FN4's sphere norms; FNQ (q0010, running) and FL16 (q0011, waiting); note v3; G2
  verifier; rerun script. Card-hours closed this session: 8.06 (FK 2.70, FF4 1.34, FE4 0.83, FN4 3.19), all
  run before it; no new card run registered.

## 2026-11-25 07:54-08:30 PST, lead of batch 20 (Opus; processors only, about an hour)
did: merged main; read decisions 0039 item 4 and 0040 items 3-9, core's finder-rule-and-excision-guard-done
  and orch's horizon-summary message; acked four messages (kb claims, finish/checksum cache, core's finder
  answer, horizon summary). Predictions H, R, T and the ruling-0039 decision written first (g2long entry 23,
  acf204b81). Registered readings (all one core, seconds each): hz_check D-20261125-160142-b1c51b5 and its
  figure of record -160241-2b7ba3b (first attempt -160123-f86d73c failed on the status-line comment),
  region_norms -160355-bda7e38, d4_timing -160450-9326390, rerun test -160651-29a730e; each PNG looked at.
  New tools: g2long/tools/hz_check.py, region_norms.py, d4_timing.py; stage/G2/rerun_g2.py (C6).
  Stage G2: CHECKLIST (C6, C11 PASS; C2, C3, C7, C8 evidence), OPEN, EVIDENCE, REVIEW.md pointer;
  REVIEW-wave3 sections 21-22; posted to core (plateaus found, guard test next) and orch (recheck done,
  null-test mesh leg with two members).
found: no G2 horizon number rests on a failed search (none after 20 M in 13 summaries; V-1L plateaus are
  found surfaces; N unchanged); every D run lacks `<fastflow> diagnostics`. Region shells: FNQ/FN4 = 3.4-4.4
  on [1.2 r_AH, 30 M], particle noise. D4: FK = ES-FL before 219 M (no early removal); FK's early removals
  all after 235 M.
failed: R1 as written (one NaN of the empty horizon sphere at t = 0); T1's 1 per cent for FN4 (3.4 per cent
  before 219 M, from 170 M); run D-20261125-160123-f86d73c (parser).
changed my mind about: "FK's early removal is unexplained" - its location is now known (after 235 M, the
  excision rule), its mechanism is not.
open: FNQ (q0010, 353 M, job 5293 pending) and FL16 (q0011); note v3; G2 verifier; core's guard test on a
  card. Card-hours used this session: 0.

## 2026-11-25 21:40-22:20 PST, lead of batch 25 (Opus; FNQ and FL16 ended, G2 package)  commits 1fdfb6719..(this)  runs D-20261126-054616-a13a888 .. D-20261126-055502-fbb1bec

did: merged main; wrote g2long entry 25 (predictions C2a-C2c, reading plan) and committed it before any
  reading; closed FNQ (D-20261124-172725-2f426b6, 1.90 card-hours) and FL16 (D-20261124-172745-72472ed,
  3.66) with nrpic-run finish; nine registered readings (esf_criteria x2, np_partial, xc_plane x2,
  region_norms, hz_check, conv3 x2), every figure looked at; new reader g2long/tools/conv3.py; note v3
  (section V, fig_g2conv, ledger part 11, schematics on core-v0.7; build D-20261126-055502-fbb1bec;
  checker clean; pages 11-14 looked at); stage collect, verify --no-checksums (PASS), report; rerun plan;
  acks of four messages; outbox request to orch for the G2 verifier.
found: Q1-Q3, XQ, L1-L5 hold; C2a (ordering 4 of 4, scatter ratio 1.9-3.1 against 2 for N^-1/2 noise),
  C2b (M/16 - M/8 <= 4.4e-4), C2c (no failed search after 20 M) hold. D3 fails at N/4 after ~220 M.
evidence: g2long/JOURNAL.md entries 26-27; stage/REVIEW-wave3.md sections 23-24; stage/G2/EVIDENCE.md.
changed my mind about: nothing that a criterion rests on; the scatter ratio makes "particle noise" a
  measured statement for the horizon mass, not only for the constraints.
open: C17 (fresh verifier) and the gate review; full-checksum verify; G3 design (excision guard test after
  core's q0049). Card-hours submitted this session: 0. Failed: D3 at N/4; conv3 first reading.

## 2026-11-27 15:21-16:05 PST, lead of batch 34 (Opus; G2 signed, corrections, G3 scope, guard test)  commits 81d5e6b68..(this)  runs D-20261127-232517-6111945, D-20261127-233719-db5be88, D-20261127-234333-5720e3c, D-20261127-234652-5b9af43
- Recorded: gate G2 signed 2026-11-26, pass with reservations (coord/GATES.md, decision 0045).
- FIRST, the excision-guard test: input excguard/inputs/esflg8.athinput (ES-FL + ah_exc_max_growth 8 at
  initial_radius 0.8, polish 100, mass_tol 1e-5, diagnostics, 260 M, restart 25 M), predictions E1-E8
  committed before any run (excguard entry 1, 6111945a6). Processor smoke test S1 D-20261127-232517-6111945
  HELD (entry 2). Queued at priority 2: q0085, run D-20261127-233719-db5be88, job 5536, pending.
- The eight corrections of GATE_REVIEW section 6 applied (REVIEW-wave3 section 25); note v3.1 built
  (D-20261127-234333-5720e3c), compiled, checker clean, pages 12-13 read; ladder schematic redrawn
  (D-20261127-234652-5b9af43, looked at). Stage G2 collect, verify, report rerun.
- G3 scope written before any production run: scope/SCOPE_G3.md (claims G, D, N; criteria with numbers;
  members G-8, G-12, G-16, G-8-4N, G-8-16N, G-8-e1, V-8; shell lead carried as a bias with test G3-L1;
  budget 36.8 estimated, 60 with caps and reserve). Guard factor 10 for the 400 M members per core's advice.
  Found while writing it [JUDGEMENT, TO VERIFY]: G2's M/16 member refined only +-3 M, so its horizon likely
  left the finest level near 200 M (risk R29).
- Outbox: orch g3-scope-ready-for-review; core excguard-eg8-queued. Inbox: core v08-guard-and-polishing and
  orch release-core-v0.8 acknowledged.
- Predictions this session: S1 held; the sign of the polishing offset at t = 0 was not predicted (entry 2).
open: EG8 (q0085) pending; the independent review of SCOPE_G3; no production run before it. Card-hours
  used this session: 0 (EG8 had not started at 15:48 PST).

## 2026-11-27 17:55-18:29 PST, lead of batch 35 (Opus; G3 scope review checked, scope amended, first step queued)  commits c4079e991..(this)  runs D-20261128-020346-c4079e9, D-20261128-020622-50e2cb6
- The independent review of the G3 scope (g3/scope_review, decision 0048 item 4) checked from its artefacts
  with my own code (g3/amend/tools/check_review.py; predictions C1-C6 committed first in c4079e991):
  B1 confirmed (athena -m: G-16 3648 blocks, G-12 2176 with finest +-4 M; t = 0 masses 0.99152 / 0.99981);
  B2 confirmed (FK at 200 M: nearest-tracer-label clock off by up to 12.5 M; own proper times of one label
  bin spread 6.2 M); B3 confirmed (written G3-G3 passes a true signal of 5.8e-4 with 0.14) and extended (the
  review's amended form has power 0.0 at 1.2e-3 if the noise has a 10 M correlation time). Figure looked at.
- Failed predictions: g12s block count (2472 over +-3 M, not 3648 over +-6 M); C3's spread > 2 M at 27-30 M.
- SCOPE_G3 amended (section 11, A1-A5, acee85249): uniform mesh family G-8/G-12u/G-16u (456 blocks of
  24/36/48 cells, finest +-6 M, VERIFIED); FK's excision guard in every member (factor 10 withdrawn); smoke
  rule rewritten; Claim D on per-particle clocks with D1* fixed on G2 snapshots first; G3-G2 with the vacuum
  offset; G3-G3 a criterion only at power >= 0.8 on measured noise; V-8 withdrawn; budget with G-16u capped
  at 20 card-hours (t_16 rule). Predictions for the amended criteria: g3/amend entry 4.
- S-G8 smoke test D-20261128-020622-50e2cb6 HELD (456 blocks; t = 0 mass equals EG8's polished one).
- Queued (priority 2): q0095 D-T12u16u (timing runs, cap 0.6), q0100 D-G3-G8 (production, cap 3.5).
- EG8 (q0085): chain preempted four times, at 120 M of 260 M, job 5560 pending; not judged (not ended).
- Outbox: orch g3-scope-amended-first-step; core g3-decks-memory-question. Inbox: core
  restart-parameters-and-finder-check acknowledged (no G3 deck uses deposit_comp_c).
- Journal times of g3/amend entries 1-4 were first written ahead of the clock and corrected to the commit
  times before push.
open: T-12u/T-16u and G-8 results; Claim D reader, vacuum offsets and G3-G3 power on processors before the
  later members; EG8. Card-hours submitted this session: 0 run yet (two entries waiting).

## 2026-11-27 23:26-23:48 PST, lead of batch 40 (Opus; the guard test and the timing runs read)  commits e6aef4d75..(this)  runs D-20261128-074210-aa0a37a, D-20261128-074025-07d95a4, D-20261128-074128-24b2565
- q0085 EG8 (D-20261127-233719-db5be88): 11 jobs, chain DONE, sacct of the last COMPLETED; closed (1.47
  card-hours). Reader excguard/tools/eg8_read.py committed before it ran (entry 3). E1, E3-E8 HOLD: with
  `ah_exc_max_growth = 8` and `initial_radius_0 = 0.8` every dust removal is by the horizon rule to 260 M
  (13352 after 219.5 M); (iii) in [+0.175, +0.250] per cent after the first bin; polished minus FK +8.6e-5.
  E2 FAILED as written (first bin +0.056 per cent; my band ignored FK's own first bin, +0.050). Entry 4.
- q0095 timing (D-20261128-055309-41ea07a): job 5610 COMPLETED; t12u exit 0, t16u exit 134; closed. Reader
  g3/amend/tools/timing_read.py committed before it ran (entry 6); its first run had a parse defect (no G-8
  segment), fixed and rerun. T-12u held (fits, 456 blocks, found at t = 0, 3.81 x G-8's s per M) except its mass
  band (0.99975); T-16u REFUTED (does not fit one card: about 133 GiB); P-A1 refuted. Entry 7.
- Mesh leg: G-8 2.5, G-12u 9.4, G-16u 25.9 card-hours to 400 M (the last an estimate at one card's speed);
  with G-16u the G3 total is about 51 of 60: memory, not card-hours, is the obstacle. SCOPE_G3: dated note under
  A1 (t_16 not fixed; options a-d). Outbox: orch g3-mesh-leg-ruling; core eg8-read-and-g16u-memory.
- Queued nothing: A5 holds the later members until the processor work is committed (not started), and G-16u
  until the ruling. q0100 (G-8) pending in Slurm as job 5632.
- Inbox acked: orch queue-done-means-completed-audit (audit: all six D entries completed), kb claims5 (rd_checks.py
  cites 931 with the kb lead's hedge; older places left as written), core v0.9 executable (G3 decks stay on v0.8).
- Journal times of this session were written from `date`, two first written a few minutes ahead and corrected.
open: the ruling; the three processor items of A5; G-8 at 400 M. Card-hours used this session: 0 new jobs (EG8's
  last segments, 0.79, and the timing job, 0.05, ran between sessions).

## 2026-11-28 07:58-08:43 PST, lead of batch 41 (Opus; G-8 read, the mesh leg by decision 0051 item 3)  commits f176e6fbe..(this)  runs D-20261128-160553-b500509, D-20261128-160544-089d6f8, D-20261128-160418-b618bff, D-20261128-162112-e80048d
- q0100 G-8 (D-20261128-062142-c5666c4): ten jobs (seven PREEMPTED and resumed, 5673/5684/5691 COMPLETED), chain
  DONE at 400 M; closed with nrpic-run finish (242 files, 2.1986 card-hours). Predictions (g3/amend entry 8)
  committed before the reader g8_read.py was written and run; figure looked at. G3-G1 HOLDS (45 bins +0.172 to
  +0.254 per cent), P-G1 holds raw and with the lead; lead-bias size band FAILED at its low end; G-8 - FK rises
  with time (not predicted). Entry 9.
- Ruling 0051 item 3: SCOPE_G3 amendment A6 (members G-6u if it qualifies, G-8, G-12u; Q1/Q2; G3-G2 and G3-G3 for
  h = 1/6, 1/8, 1/12 with R = ((4/3)^p - 1)/(1 - (2/3)^p); G-12u the finest member; builds per family; budget).
- A6 checks on processors (entry 8 predictions first; run D-20261128-160418-b618bff, four cores): K1 held (456
  blocks); K2 REFUTED: the search at t = 0 is not found at M/6 (reason 6) in G-6u and in both null-pair decks;
  K3 held: core-v0.9 = core-v0.8 byte for byte on the G-8 deck, restart files included. By A6: G-6u not run,
  null pair not queued, mesh error = |e-bar_8 - e-bar_12| without order, FL16 beside it. Entries 10-12.
- Queued (priority 2, core-v0.9): q0110 D-T6u (the ruling's literal test, cap 0.2), q0111 D-G3-G12u (chain,
  cap 11), q0112 D-G3-G8-4N (chain, cap 4). Particle- and gauge-leg decks written (g3g84n, g3g8e1); smoke test
  D-20261128-162112-e80048d (two cores): t = 0 masses equal G-8's; FAILED in letter: 4N count (the 140 tracers)
  and S-e1's "identical row" (expansion columns differ at round-off). Entry 13.
- Outbox: orch g3-mesh-leg-m6-not-qualified (request: confirm the reading of Q1). Inbox: release-core-v0.9 acked.
- Journal times from `date`; three headers first written a minute or two ahead and corrected before push.
open: G-8-e1 when a D chain ends; the processor work of A5; G-12u's and G-8-4N's reads. Card-hours this session:
  none run (G-8's jobs ran between sessions, 2.20).

## 2026-12-01 04:33-05:50 PST, lead of batch 46 (Opus): the mesh and particle legs read; the finder grid; G-8-e1 queued

- Queued first (prediction in g3/amend entry 14): q0128 D-G3-G8-e1 (chain, cap 3.5, core-v0.10, priority 2). Slurm was
  at the cap of five (A and B) at 05:00, so it waits.
- Closed with `nrpic-run finish`: T-6u (q0110), G-12u (q0111, 8.547 card-hours), G-8-4N (q0112, 2.871). G3 total 15.15.
- K4 (D-20261201-124227-ba1334a): core-v0.10 gives the bytes of core-v0.8 on the G-8 deck. The first K4 submission
  (D-20261201-124101-171bc5d) was cut by a 60 s timeout I put on the submit call: failed, on record.
- Note under A6 in SCOPE_G3 (committed before the read): G3-G1 and G3-G5 read now; the mesh error with A3's vacuum
  offsets re-searched first; G3-G3 lapses; Claim D and G3-L1 wait for A2's reader. Sent to orch for confirmation.
- Read (legs_read.py, D-20261201-133352-d1a0523, figure looked at): G3-G1 holds at G-12u (+0.04 to +0.13 %) and
  G-8-4N (+0.22 to +0.24 %); G3-G5 holds (4.4e-3); e8/e12 = 2.1-3.5; mesh error 1.7e-3 raw, 9.9e-4 corrected, an offset
  of M_AH set in the first 20 M. Failed: the mesh-difference band, the particle-leg direction (4N above N late), the
  G-12u bin band at its low end; PR1 on G-8 not testable as written.
- Decision 0057 item 3 (D-20261201-124242-d313a1c, figure D-20261201-133715-bd0780f looked at): the deck grid (16,8)
  lies 2.2e-4 below (48,24) at both meshes, equal to 3e-6; the vacuum probes reproduce G2's tight values to 7e-9.
- stage/G3/OPEN.md written (claim by claim, card-hours); REVIEW-wave3 section 29; RISKS R30, R31.
- Outbox: orch g3-mesh-leg-read-and-a6-reading (request). Acked: release-core-v0.10, rulings-0057, decision-0058,
  core finder-angular-grid.
- Note: section "Growth law on two meshes" written in note/main.tex with the reader's figure; compiles (26 pages, pages
  14-15 looked at); main.pdf not committed (1.34 MB); ledger rows and a note-style figure owed (HANDOFF item 3).
open: G-8-e1 (q0128) read; A2's reader and D1*; Claim N probes; G-8-16N data and smoke test; the note section.

## 2026-12-02 01:18-02:10 PST, lead of batch 60 (Opus): the gauge leg read; 16N prepared; wrapper, disk, ledger

- Closed q0128 G-8-e1 (D-20261201-134058-85c7b81; 206 files, 52.9 GB, 2.1936 card-hours) and read it with the new
  gauge_read.py (D-20261202-094032-e24dab7, figure looked at; predictions entries 14 and 18 written before):
  run items held; G3-G1 holds (+0.19 to +0.34 %); G3-E1 REFUTED (up to 9.9e-4 against 3e-4), P-E1b/c/d refuted; the
  difference is a smooth drift, below the mesh difference everywhere; the horizon's coordinate radius halves with
  shift_eta 1. Section 8: the gauge dependence is quoted as a systematic. G-12u-e1 proposed to orch, not entered.
- 16N data D-20261202-092427-3136ab0 (prediction held: 13613248 dust, table and growth law equal to N's); deck
  g3g816n; smoke S-16N D-20261202-092657-5d187c5 (entry 21).
- Wrapper continue_chain.sh: KEEP_RST/KEEP_RST_LIST from chain/config.sh (decision 0070 item 3); dry test 11/11 PASS.
- DISK.md from D-20261202-092720-6481ed2 (1145 GiB; 624 GiB of intermediate restart files of ended runs).
- Note: ledger part 12 (D-20261202-094238-f278326 failed in one row by a doubled backslash; D-20261202-094259-acf2af5);
  gauge paragraph; compiled, pages 13 and 27 looked at; main.pdf 1.35 MB not committed.
- Failed and recorded: G3-E1 and its reason; G-8-e1's band top; two journal headers written ahead of the clock.
- Card-hours run this session: none (q0128's 2.19 ran before it). Acked seven messages.

## 2026-12-02 02:28-02:45 PST, lead of batch 61 (Opus, short session): decision 0072 item 4 entered

- Ruling 0072 item 4 read and acked: G3-E1 failed as written, stays recorded as failed, quoted as a systematic of
  1.0e-3 at M/8; the M/12 gauge leg approved as a chain at priority 5 with retention. Recorded in stage/G3/OPEN.md.
- Prediction first (g3/amend entry 22, committed dd33d23 before the queue entry): r = Delta_12/Delta_8 over the six
  windows 200-450 M; reading A (mesh error carried by the coordinates) r about q = e-bar_12/e-bar_8 = 0.32-0.47, holds
  if median r <= 0.60 and r <= 0.75 in five of six; reading B (slicing change) r about 1, holds if median r >= 0.75 and
  r >= 0.60 in five of six; between: mixed, split per window; median above 1.33 or opposite sign in three windows:
  neither. sigma(r) about 0.1. My expectation: A (about two chances in three). Plus run items, radius ratio [0.40,
  0.60], G3-G1 band, later readings R1-R3 and the restart files they need.
- Deck g3g12ue1 (make_g3_decks.py --only12ue1; G-12u's deck with shift_eta 1; grid 16/8; core-v0.9 card build as
  G-12u). Dry run of nrpic-run held (KEEP_RST=3 KEEP_RST_LIST=12,13,14). Entered q0161 (chain, cap 12, priority 5).
  Card-hours: cap 12, expected about 8.5 (G3 then at most 37.3 of 60). Disk: at most about 65 GB (bound 0.3 TB).
  Chains of this owner: q0159 and q0161, the limit of two.
- Note PDF: rebuilt from the current source (latexmk -g; 27 pages, 1347901 bytes; text identical to batch 60's build,
  pages 13 and 27 looked at then) and committed under 0072 item 4 (hook limit 5 MB).
- DISK.md: R2/R3 partner restart files named (g3g8e1.00018, .00009; g3g12u.00013; g3g8.00016, the 200 M numbers
  deduced from each chain's restart sequence, to be confirmed before R3); the two queued chains' disk.
- Card-hours run this session: none. No local run left running.
open: q0159 and q0161 waiting; A2's reader; Claim N probes; note figures in the note's style.

## 2026-12-05 08:03 PST on (entry written 08:31), lead of batch 77 (Opus): G-8-16N and G-12u-e1 closed and read; R2 at M/8; Delta sizing

- Merged main (core-v0.14, Delta handoff); read decisions 0087-0089 (none names D since 0072); acked 20 messages.
- Closed with `nrpic-run finish` before any read: q0159 G-8-16N D-20261203-023747-73b83c7 (196 files, 27.32 GB, 5.13
  card-hours over 7 jobs, one preempted attempt) and q0161 G-12u-e1 D-20261203-222421-27e4f97 (226 files, 43.79 GB,
  8.43 card-hours over 11 jobs). G3 total 30.90 of 60; nothing queued.
- Reader `g3/amend/tools/g4r_read.py` and the R2 prediction committed first (entry 23, 465898a); read run
  D-20261205-162620-187076f (figures g4_read.png, gauge12_read.png looked at); outcomes in g3/amend entry 24:
  G3-G4 HOLDS as written (ratio 2.38-3.84 in [1.2, 4], ordering 7/7, means within 3.7e-4); entry 19's band [1.4, 3]
  failed in three windows. G-12u-e1: every run item held; r per window NEITHER (Delta_12 opposite in sign to Delta_8 in
  6/6 windows, median r -0.66): readings A and B refuted, my expectation A failed; entry 22's G3-G1 band and mass bands
  failed. Horizon-mass part of the gauge difference +2.0e-3 (M/8), -2.9e-4 (M/12).
- R2 at M/8 (D-20261205-160825-465898a, 6 cores, 7 min): held (grid offset 2.04e-4 against 2.20e-4). R2 at M/12
  (D-20261205-162551-a00a5dd, 3 cores, 30 min): held (2.05e-4 against 2.22e-4; reproduction 4.1e-7); figure
  D-20261205-165659-f19f26e looked at; g3/amend entry 25: the finder grid is not a candidate; R3 not needed.
- Card memory of every card run from the log footers (gpumem_read.py, D-20261205-161441-3a3bfd8, figure looked at):
  above 38 GB only G-12u, G-12u-e1 and the T-16u timing; Delta table in STATUS.md (G-16u fits no single Delta card).
- stage/G3/OPEN.md rewritten (claim by claim; G3 waits on no card run); REVIEW-wave3 section 31; DISK.md batch 77;
  RISKS R35 updated, R37 closed, R38 and R39 new; outbox to orch g3-16n-and-gauge-m12-read (asks whether Claim G may go
  to a partial verifier).
- No new card entry (OPEN.md names no card run G3 waits for). First submission of the reader refused (production
  needs --preregistered; trap 34) and resubmitted; one OPEN.md header written 5 min ahead of the clock, corrected.
open: A2's per-particle reader; Claim N probes; note text and figures; package and verifier.
