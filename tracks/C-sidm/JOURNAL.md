# JOURNAL of C-sidm

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T13:10Z  session C-sidm lead (wave 1 review)  predictions before the review runs

Helper packages under review (their own journals hold their predictions and outcomes):
`scope/JOURNAL.md`, `collide/JOURNAL.md`, `gravothermal/JOURNAL.md`,
`equilibria/JOURNAL.md`. The lead reruns and cross-checks from the artefacts with
`review/rerun_packages.sh` (+ `review/compare_reruns.py`) and `review/crosscheck.py`.

- prediction L1 (reruns): every test suite passes (collide REFERENCES 62, collide analysis 3,
  gravothermal test_tmb all); the scope JSON outputs, the polytrope check, the equilibria
  checks (243 pass flags) and the T6-0 step analysis equal the registered outputs to 1e-12
  relative (deterministic codes, fixed seeds, the same processor executable, sha256
  91f2e2c2...); the 31 T6-0 particle snapshots are bit-identical. Refuted by any failing
  test or any number differing by more than 1e-12.
- prediction L2 (X1): the closed form <v_Mol> = 4 K3(2 zeta)/(zeta K2(zeta)^2) agrees with a
  direct 3D Gauss quadrature over both momenta (written by the lead, no Gondolo-Gelmini
  reduction) within 1e-5 relative for theta = 1e-3..100 (the limit is the kink of the
  angle-averaged speed at |p1| = |p2|); collide's rate.vmol_mean equals the closed form to
  1e-12. Refuted by a difference above 1e-5.
- prediction L3 (X2): scope's and gravothermal's truncated Maxwell-Boltzmann solvers (two
  independent codes) agree to 1e-6 relative in eps and 1e-6 absolute in Z(0) at b = 0.1 and
  0.5; their eps maxima agree in Z(0) within 1e-4; both match F21 Table 1 rows
  main.tex:492, 495, 498, 501 (transcribed by the lead) within 1.5e-4 relative in M, E_rest,
  eps, Z(0), v(0).
- prediction L4 (X3): scope's solver at b = 1 and equilibria's evstatic King model agree to
  1e-6 in E_b and Z_c; both put the first maximum at y0 = 0.33403 within 1e-5.
- prediction L5 (X4): with the track's Kn definition (lambda = 1/(rho0 sigma_m),
  H = (v1^2/(4 pi rho0))^(1/2)), Kn sigma~ of the King threshold is about 169 from both the
  scope solver and equilibria's rho0_c, H_c (agreement 1e-4); scope's definition (energy
  density in H) gives about 199; equilibria's Kn uses l = 0.77 lambda (consistency 1e-12).
- prediction L6 (X5): omega_0^2 of the b = 0.1 model with gamma = 1 + p/u is positive at
  w0 = 3.50 and 3.58 and negative at 3.595 and 3.68 for N = 600 and 1200 (gravothermal's
  onset w0 = 3.5871, Z(0) = 0.6348). Refuted by a sign pattern that moves the zero out of
  [3.58, 3.595] or depends on N.

## 2026-11-15T13:25Z  session C-sidm lead (wave 1 review)  outcome L1, prediction L1b

- outcome L1 (run C-sidm-20261115-131135-3077a99, 608 s, 4 threads): FAILED in two items,
  held in the rest. Held: collide 62 + 3 tests pass; gravothermal unit tests pass; the
  three scope outputs (948, 2451, 2853 numbers) and the equilibria checks (318 numbers,
  243/243 pass flags) are identical to the registered outputs. Failed: (1) gravothermal's
  polytrope check differs at 5e-10 relative in omega^2 (N = 600) and 1.5e-10 in the zero
  location; its conclusion (FEM zero at the mass maximum to 2.7e-8, 1.5e-8, 2.5e-8) is
  unchanged; the original ran with one thread, the rerun with four. (2) The T6-0 rerun
  differs: 0/31 snapshots identical and the analysis' noise statistic changes by 28 percent,
  although the analysis still passes ("pass_collisionless": true). Positions in step.nrp are
  identical, momenta are not; `make_box.py` changed after the original run (commit abd9c2e:
  for an odd population, n//2 mirrored pairs plus one particle at rest instead of
  (n+1)//2 pairs truncated; the step box has n1 = 33333), so the rerun at HEAD used other
  initial momenta. No cause is claimed yet; L1b tests both explanations.
- prediction L1b (`review/rerun_followup.sh`): (a) the polytrope check with one thread is
  byte-identical to run C-sidm-20261115-121524-5cebcf5; (b) T6-0 with the collide code of
  commit 313d399 (git archive) reproduces step.nrp, the 31 snapshots and the history of run
  C-sidm-20261115-121302-313d399 byte for byte with the same processor executable. Refuted
  by any differing file.

## 2026-11-15T13:30Z  session C-sidm lead (wave 1 review)  outcome L1b, prediction L7

- outcome L1b (run C-sidm-20261115-132327-eab8e41): held. With one thread the polytrope
  check is byte-identical to run C-sidm-20261115-121524-5cebcf5; with the collide code of
  commit 313d399 all 33 T6-0 files (step.nrp, 31 snapshots, history) are byte-identical to
  run C-sidm-20261115-121302-313d399. The two differences of L1 are therefore the LAPACK
  thread count and the change of make_box.py in abd9c2e, not a defect of the codes.
- found: core committed the operator at 13:19Z (3436846 on `core/collisions`: design,
  kernels `nrpic_collide.hpp`, task `nrpic_collide.cpp`, predictions; "nothing is tested
  yet"). The kernel header is standalone (NRPIC_STANDALONE).
- prediction L7 (`review/t0_kernel.py 3436846`): core's committed kernels CollGammaRelM1,
  CollMoller and CollScatter pass T0 of collide/TESTS.md on all 208 equal-mass test vectors
  with -O0, -O2 and -O3 -march=native -ffp-contract=fast: every component of u' within
  1e-13 max(1, |u|) of the 60-digit reference (expected ~1e-15, like the oracle), pair
  four-momentum conserved to 4 eps of the pair energy, v_Mol within 1e-13 relative.
  Refuted by any failing case. The unequal-mass vector is outside an equal-mass kernel.

## 2026-11-15T13:40Z  session C-sidm lead (wave 1 review)  commits 06a05c7..(this entry's commit)  runs C-sidm-20261115-131130-3077a99, -131135-3077a99, -132327-eab8e41, -132624-13a77db

- outcome L7 (run C-sidm-20261115-132624-13a77db, 2 s): held for the T0 criteria: all 208
  equal-mass vectors pass at -O0, -O2 and -O3 -march=native with contraction; largest
  error 3.2e-16 of max(1, |u|), pair four-momentum within 1.32 eps. Refuted in my own
  extra v_Mol criterion for one vector: "identical_velocities" returns v_Mol = 0 exactly
  against a reference of 4.3e-31, which is the round-off of the 60-digit evaluation of an
  exact zero (207 others within 1e-13). Core found the same and compares absolutely there
  (a7dc8ab); its own T0 (1a050f3, run core-20261115-132556-a7dc8ab) gives 3.3e-16 and 1.4 eps.
- did: reviewed the four helper packages from their artefacts (`stage/G0/REVIEW.md`);
  reran every test and reference run (L1, L1b); independent cross-checks X1-X5 (L2-L6, all
  held); re-read 27 source statements at file:line; opened 29 of 35 figures; wrote the G0
  package (`stage/G0/REPORT.md`, `EVIDENCE.md`, `OPEN.md`, `CHECKLIST.md`), the G1 status,
  11 outbox messages, STATUS, HANDOFF, RISKS.
- decided [JUDGEMENT, REPORT section 2]: S3 family = F21 truncated Maxwell-Boltzmann at
  b = 0.1 (King b = 1 and monoenergetic for verification); Kn = lambda_c/H_c with
  lambda = 1/(rho0 sigma_m), H = (v1^2/(4 pi rho0))^1/2 (K = 168.9 for the King threshold
  model); Kn -> 0 anchor = exact pulsation onset; collisionless scans are G2 work in wave 2.
- changed my mind about: scope's G1 item (a) (moved to G2); scope's Kn (energy density in H,
  factor 1.18) and equilibria's Kn (transport mean free path, factor 0.77) replaced by one
  track definition.
- open: `stage/G0/OPEN.md` (working note, schematics, fresh verifier, Juttner Gamma_1 onset,
  F21 b = 0.1 particle files, growth-rate pipeline, literature); G1 waits for core's tested
  executable (T0b-T12); helper journals: `scope/JOURNAL.md`, `collide/JOURNAL.md`,
  `gravothermal/JOURNAL.md`, `equilibria/JOURNAL.md`.

## 2026-11-15T19:40Z  session C-sidm lead (wave 2 review)  commits 5f5767da..(this session)  runs (below)

Predictions of the lead's independent rechecks, written before any of them ran. Code:
`stage/review_wave2/` (own readers of the AthenaK files, own Maxwell-Juttner functions;
the track's references `collide/REFERENCES/` only where TESTS.md names them).

- L8 box tests (`rv_box.py`, registered outputs of runs -165500, -170155, -165902,
  -170539, -170741, -170814, -174651): (a) T2: for all 16 runs, accepted collisions vs
  summed sum_P |z| < 4; mean sum_P per step over (1/2) N rho0 sigma <v_Mol>(theta from
  <W - 1> of the first snapshot) dt within 2e-4 of 1 and |z| < 4 (helper: 0.99991-1.00010);
  (c) theta of the last snapshot equal to the first to < 1e-10. (b) T1: max |dE|/sum_MW per
  step <= 1e-18, exactly rounded sum M W of first and last snapshot equal to the bit in all
  T2, T1-long and T3-T5 runs. (c) T10: final snapshots of mb1, mb8, mb64, rst0-rst2 byte-
  identical in the particle records; seed 8 differs in > 99 percent of particles. (d) T4:
  my own quadratic fit over [0, 0.15 tau_rel] with relax.dtheta_dt of the sample's initial
  temperatures gives slope/exact within 1 se of the helper's 0.9924, 0.9792, 0.9959,
  1.0088. (e) T9: final class temperatures equal within 4 se in all 8 seeds; mean energy
  drift z between 1.5 and 3.5 (helper +2.42). (f) T0b: the helper's replay on the six
  registered dumps passes again (same numbers). (g) T11: accepted vs sum_P |z| < 2.
  Refuted by any T2/T1/T10 criterion failing or any recomputed number differing from the
  helper's beyond its stated precision.
- L9 models (`rv_models.py`): (a) my reader of the 13 particle files at N = 1e5 (own cubic
  table interpolation) gives sum m W/psi - 1 within 1e-6 of the JSON value (-2.2e-5 to
  -4.0e-5), E/E0 <= 1 for every particle, equal masses, |sum m u_i| < 1e-15. (b) The fluid
  onset with the Juttner Gamma_1 = 1 + 1/c_v at the energy-matched temperature, computed
  with the verifier's Rayleigh-Ritz operator (not the models helper's FEM) and my own
  Juttner functions, lies at Z(0) = 0.5331 +- 0.0005 for b = 0.1, and with theta = p/n at
  0.5317 +- 0.0005; with F21's gamma = 1 + p/u at 0.6348 +- 0.0002 (V4: 0.63482). Refuted
  if the Juttner onset differs by more than 0.002 (that would change the anchor decision).
  (c) The rerun of validate_growth.py reproduces growth_validation.json (G1 18/18).
- L10 threshold scan (`rv_scan.py`, histories of runs -171058, -171059-4b70228,
  -171059-35441e3): alpha_min < 0.3 first at 72.5, 77.8, 184.3, 206.8 M (+-0.5 M, the
  record spacing); controls keep N = 1e5 and never fall below 0.3; sum_m + m_excised +
  m_escaped equal to the initial rest mass to < 1e-13; excised fraction 20 M after the first
  excision 0.82-0.91; alpha_probe of the controls rises by 0.033 and 0.018 (+-0.002);
  collisions per particle before alpha_min < 0.3 (2 n_coll/N summed) 13.4, 15.3, 2.5, 2.9
  (+-0.2). Refuted by any number outside these bands.
- L11 note claims (`rv_note.py`): the three differences of note/tables/claims.md are
  confirmed from the run outputs (Table 1 B at w0 = 4.5 above 1.1e-4; fastest phase bound
  8.5e4 < 1e5; R/M and r_core/M ranges wider than 20-26 and 1.5-2.1 for Z(0) = 0.40-0.80).
  Refuted if the files support the lead's original wording.
- outcome L8-L11 (run C-20261115-193332-48771b4, 30 min on 2 cores; figures rv_box,
  rv_models, rv_scan, rv_note looked at): all held. Details in `stage/REVIEW-wave2.md`.
  Beyond the predictions: the T4 ratio moves by up to 0.4 percent (0.5-1.4 se) when the
  0.15 tau_rel window takes one snapshot more (sample tau_rel vs design tau_rel); the
  J_pu onset (1 + p/u of an untruncated Juttner gas at the Tolman temperature) coincides
  with the eps maximum to 3e-5 in Z(0) (0.54038 vs 0.54041), not explained; my E/E0 maxima
  of the particle files (0.99997 for tmb01_Z0p5404) differ from the JSON's 0.99992 (both
  below 1; not chased). The verifier suite rerun gives byte-identical JSON (5/5).
- prediction L12 (`rv_kn.py`, K = 1/(rho_0c H_c) of the 13 wave-2 models from their JSON):
  King y0 = 0.334032 gives 168.9 +- 0.1 (run C-sidm-20261115-131130-3077a99) and
  tmb01_Z0p5404 142.6 +- 0.1 (verifier, run C-20261115-170630-1037f6a); K falls with Z(0)
  along each family. Refuted by either value off by more than 0.1.
- outcome L12 (run C-20261115-193751-d3872ff, `rv_kn.png` looked at): held. K = 168.895 for
  the King threshold model and 142.6 for tmb01_Z0p5404; K falls with Z(0) along each family
  (written into `equilibria/CONVERSION.md` section 5 by the wave-2 lead). The wave-2 lead was
  cut off by the account's usage limit after this outcome; its STATUS, HANDOFF, outbox posts
  and the commit of the stage files were not done (done in wave 2b, entry below).

## 2026-11-19T15:15Z  session C-sidm lead (wave 2b review)  predictions before the review runs

Predictions of the lead's rechecks of wave 2b, written before any of them ran. Code:
`stage/review_wave2/rv_box2b.py`, `rv_cc.py`, `rv_king_onset.py` (own readers of `rvlib.py`;
the helpers' scripts are not imported, except `gravothermal/tmb.py` and
`models/fluid_onset.py` for L15, which are the track's reference solvers).

- L13 box_rerun (registered outputs of C-20261119-141502-95f0200, -141711-7db7a6a,
  -141806-af19c1c, -143041-f94e350, -143049-0cf699a, -141431-a351ac7, -143146-226b0e0
  against the release runs C-20261115-170155-13ff01f, -165500-c67e036, -165902-f9b1c8f,
  -172003-6422b6a): (a) R1: every one of the 6 x 6 output files byte-identical to the release
  run. (b) R2: n_tested, n_coll, n_updated, max_nsub, n_trunc of every coll.hst record equal
  to R1 in all six cases; n_noroot = n_balance = 0 and max_dlam = 0. (c) R3: in all 16 T2
  runs the integer columns equal the release run in every one of the 200 steps; my T2(b)
  ratio (sum_P over (1/2) N rho0 sigma <v_Mol>(theta of <W - 1> of the first snapshot) dt)
  in [0.9999, 1.0002] and within 1e-9 of my wave-2 recheck of the release run (same sum_P to
  1e-14, same first snapshot); T1 bound held. (d) R4: final particle records of mb8, mb64,
  rst0-rst2 byte-identical to mb1; seed 8 differs in > 99 percent; 385554 collisions.
  (e) R5: n_tested and n_coll of the curved run and its flat twin identical in all 200 steps
  of all four pairs; my own expectation 0.5 N^2 M sigma <v_Mol>(theta) alpha0 dt / psi0^6
  (theta from <W - 1> of the orthonormal momenta u/psi0^2 of the first snapshot) gives a
  ratio within 2e-4 of 1 and |z| < 4 in each, and within 1e-6 of the helper's ratios.
  (f) R6 from coll.hst alone: with coll_energy = particle the canonical energy changes per
  collision by +1e-21 to +3e-21 of sum M H_p at each Kn and step; in cell mode at Kn = 0.01
  the sum M W_p changes per collision (both steps pooled) by +4e-11 to +1.2e-10 of its sum;
  columns 1-29 of the cell-mode Kn = 1 record equal the release smoke run's; columns 30-31
  differ by less than 1e-13 absolute. (g) Timing: collision part per tested pair, particle
  over cell, 1.68 +- 0.02 from the wall times of `timing.json`. Refuted by any mismatch.
- L14 the collisional cluster runs (histories of C-20261115-171058-c26cfad,
  -171059-4b70228, -171059-35441e3; `rv_cc.py`): (a) the accumulated change of sum M W_p
  (coll.hst dE_particles) up to alpha_min < 0.3, over its initial value, is 1.6e-3, 1.7e-3
  (Kn = 1) and 1.8e-4, 2.2e-4 (Kn = 10) within 10 percent (helper's numbers); (b) so the
  accumulated defect at the time of collapse differs by a factor 7-10 between Kn = 1 and 10,
  and so do the collisions per particle (13.4, 15.3 against 2.5, 2.9); neither a fixed
  injected energy nor a fixed number of collisions per particle marks the collapse
  [refuted if either ratio is within a factor 2 of 1]; (c) at Kn = 10 the injected energy
  before collapse, in units of the rest mass M0 (sum_M of the history), exceeds the
  binding-energy difference between CC2 (y0 = 0.314, E_b = 0.035489) and the threshold
  model (E_b = 0.035589), 1.0e-4 of M0 [refuted if below it]. Reading, not a test: such a
  defect cannot be dismissed on size grounds as a cause of the Kn = 10 collapses.
- L15 fluid onset of the King family (b = 1 of the F21 kernel, V3), `rv_king_onset.py`
  with `tmb.py` and the omega^2 operator of `models/fluid_onset.py`: (a) tmb at b = 1 with
  w0 = 1 - exp(-y0) reproduces the King rows of `equilibria/README.md` (Z_c and R/M at
  y0 = 0.314 and 0.334032) to 1e-4 relative [refuted beyond 1e-3: then tmb is not the King
  model and L15 stops]; (b) the onset with F21's gamma = 1 + p/u and with the Juttner
  Gamma_1 at the energy-matched temperature (J_E) both lie below the collisionless E_b
  maximum y0 = 0.334 (as for b = 0.1-0.5), with J_E in y0 in [0.20, 0.334); whether J_E lies
  below y0 = 0.314 (CC2 fluid-unstable) I give 50 percent. The N = 600 and 1200 roots agree
  to 1e-5 in y0.
- prediction L16 (written after looking at `rv_cc.png` of run C-20261119-151502-cb831a8, before
  the run below): the accumulated defect at Kn = 10 reaches the binding margin only in the
  last 10-20 M before alpha_min < 0.3. Test of "trigger or consequence" from the histories
  (`rv_cc_onset.py`): t_dep = first time the central lapse alpha_probe of the collisional run
  falls 0.01 below that of its collisionless control (same model). Prediction: Kn = 10,
  t_dep in [100, 170] M for both models, injected energy at t_dep below 0.3 of the margin
  (< 3e-5 M0); Kn = 1, t_dep in [20, 50] M, injected energy at t_dep below the margin.
  Refuted if the injected energy at t_dep exceeds the margin in either Kn = 10 run. If it
  holds: the contraction starts before the defect reaches the size of the stability margin,
  so the defect is not needed to start it [JUDGEMENT; a smaller contribution is not
  excluded].
- outcome L13-L15 (run C-20261119-151502-cb831a8, 4 min on 2 cores; figures `rv_box2b.png`,
  `rv_cc.png`, `rv_king_onset.png` looked at). L13 held in every clause: (a) R1 36/36 files
  byte-identical; (b) R2 integer columns equal in all 25 records of the six cases, n_noroot
  = n_balance = 0, max_dlam = 0, dumps NRPCOLD2; (c) R3 integer columns identical to the
  release in all 3200 steps, my T2(b) ratio 0.999906-1.000096 (z_b -2.20..+2.92, z_a
  -2.10..+1.58), within 4.4e-16 of my recheck of the release run, sum_P within 7.8e-16, T1 at
  1.05e-7 of the bound, theta unchanged to 3.3e-13; (d) R4 mb8, mb64, rst0-rst2 byte-identical,
  seed 8 differs in every particle, 385554 collisions; (e) R5 identical n_tested and n_coll in
  all 200 steps of all four pairs, twin rate ratio 1.4172488 = alpha0 psi0^6, my analytic
  ratios 1.0000896, 0.9999717, 1.0000718, 1.0000525 (|z| <= 2.35), equal to the helper's to
  1e-6; (f) R6 particle mode: canonical energy +1.73 to +1.99e-21 of the sum per collision
  (both steps, all Kn); cell mode at Kn = 0.01, both steps pooled: +9.1e-11 of sum M W_p
  (+1.44e-10 of sum M H_p); columns 1-29 of the cell-mode Kn = 1 record identical to the
  release smoke run, columns 30, 31 differ by 1.7e-14, 1.3e-15; (g) collision part per tested
  pair particle/cell 1.676 (1.57-1.81 over the repeat combinations). Cosmetic: the third panel
  of rv_box2b.png has a clipped y-label and x-tick.
  L14 (a) held: accumulated defect to alpha_min < 0.3 is 1.567e-3, 1.749e-3 (Kn = 1),
  1.766e-4, 2.161e-4 (Kn = 10) of sum M W_p. (b) FAILED in one clause: the defect ratio
  Kn = 1 / Kn = 10 is 8.9 and 8.1 (in 7-10) but the ratio of collisions per particle is 5.4
  and 5.3 (13.44/2.48, 15.26/2.88), not 7-10; the refutation condition (a ratio within a
  factor 2 of 1) is not met, so neither a fixed injected energy nor a fixed number of
  collisions per particle marks the collapse. (c) held: at Kn = 10 the injected energy before
  alpha_min < 0.3 is 1.93e-4 and 2.34e-4 M0, 1.9 and 2.3 times the binding margin 1.000e-4 M0.
  L15 (a) held: tmb at b = 1 reproduces Z_c, R/M and E_b of the five King JSON models to
  3e-10; its eps maximum is at y0 = 0.3340322 (V3: 0.334032). (b) partly FAILED: the onset
  with the Juttner Gamma_1 at the energy-matched temperature lies at y0 = 0.321433 (Z_c =
  0.49105, R/M = 13.839; N = 600 and 1200 agree to 1.8e-8), with theta = p/n at 0.320542,
  inside the predicted [0.20, 0.334); but with F21's gamma = 1 + p/u the onset lies at
  y0 = 0.372062, ABOVE the collisionless maximum, not below (my prediction misremembered
  b = 0.1, where F21's 0.6348 also lies above the eps maximum 0.5404). The 50-percent call:
  J_E lies above 0.314, so CC2 is on the stable side of the fluid onset (by 0.0074 in y0,
  0.0055 in alpha_c), CC1 beyond it.
- outcome L16 (run C-20261119-151944-08f3220, `rv_cc_onset.png` looked at): the reading
  held, one clause FAILED. The central lapse of every collisional run falls steadily below
  its control's from the start; the drop reaches 0.01 at t_dep = 44.25 M (cc1_kn10), 46.0 M
  (cc2_kn10), 20.25 M (cc1_kn1), 21.25 M (cc2_kn1), after 0.35 and 1.6 collisions per
  particle; I predicted t_dep in [100, 170] M at Kn = 10 (FAILED, it is three times earlier).
  The injected energy at t_dep is 0.016 and 0.013 of the binding margin (Kn = 10) and 0.12,
  0.11 (Kn = 1), below the predicted bounds; it reaches the margin only at 180.4 and 201.6 M
  (Kn = 10), 54.0 and 58.7 M (Kn = 1), i.e. during the final run-up. So the release
  operator's defect is not what starts the contraction relative to the control; whether it
  speeds up the late phase is not decided by these runs. Reading [JUDGEMENT]: collisional
  heat transport out of the King core (gravothermal contraction) moving a model that lies
  within 0.006-0.015 in alpha_c of the onsets over the relativistic threshold is the leading
  physical hypothesis; the decisive runs are in `stage/REVIEW-wave2.md` section 7.

## 2026-11-19T15:40Z  session C-sidm lead (wave 2b)  commits 89522594..(this entry's commit)  runs C-20261119-151502-cb831a8, C-20261119-151944-08f3220

- did: merged main (decision 0016, harness of wave 2b); inspected and committed the wave-2
  lead's uncommitted stage files and manifest fields (0559b367; its C19/C20 PASS claims were
  premature and are corrected); checked the wave-2b box_rerun helper from its registered
  outputs (L13) and the first collisional cluster runs (L14, L16) with own readers; computed
  the Juttner fluid onset along the King family (L15); review sections 6-8 in
  `stage/REVIEW-wave2.md`; G0 and G1 checklists re-collected and filled, OPEN and EVIDENCE
  brought to wave 2b; TESTS.md 2a T12 twin note; nine outbox messages (kb, core x5, F-hills,
  orch x2); all eight inbox messages acknowledged; STATUS, HANDOFF, RISKS rewritten.
- found: every box_rerun number recomputed agrees (L13). The release operator's energy defect
  does not start the core contraction of the collisional King runs: the relative lapse drop
  reaches 0.01 at 44-46 M (Kn = 10) when 1.3-1.6 percent of the binding margin has been
  injected (L16). The King-family fluid onset (Juttner Gamma_1) is y0 = 0.32143, so CC1 is
  fluid-unstable and CC2 fluid-stable by 0.0055 in alpha_c, a margin smaller than the
  controls' numerical drift (0.018-0.033).
- changed my mind about: the defect as the likely cause of the Kn = 10 collapse (the helper's
  suggestion to rerun with coll_energy = particle stays, as D1, but for the late phase and
  the seed scatter); threshold_scan's reading "collisional threshold below y0 = 0.314" is not
  supported while the mesh drift exceeds the margin.
- failed predictions: L14(b) collisions-per-particle ratio (5.3-5.4, not 7-10); L15(b) F21
  gamma onset above, not below, the collisionless maximum; L16 t_dep at Kn = 10 (44-46 M, not
  100-170 M). Readings kept, as stated in the outcomes.
- open: D1-D3 (no card job submitted: the collisions-2 card executable awaits core's
  statement and the heat helper holds both card slots); review of the heat package when it
  ends; G1 remainder (`stage/G1/OPEN.md`). Card-hours used this session: 0.

## 2026-11-21T07:51Z  session C-sidm lead (wave 3, batch 2b)  predictions before the review runs

State found: worktree merged with main (core-v0.5); G0 signed (coord/GATES.md, 2026-11-20).
Packages of round 1 since the last lead: heat (closed), decisive (closed, job 5 pending),
drift and models (paused at the usage flag of 2026-11-20 22:33 UTC), note (cut at 22:35 UTC,
uncommitted files), verify_g1 (cut at 22:35 UTC; a helper of batch 2b works on it now in this
worktree). Card jobs: decisive job 5 (Slurm 4770, run C-20261121-062408-49fa14a) and drift (i)
(Slurm 4741, run C-20261120-222533-ce50a86) both COMPLETED (sacct), both closed by me with
`nrpic-run finish` at the start of this session. No card job of the owner queued. This lead
session spends no card time (none named in its task).

Predictions (written before the runs; own code in `stage/review_wave3/`):
- L17 decisive job 5 (helper's prediction, decisive/JOURNAL.md entry 10, stands as written):
  the cell seeds 2 and 3 of CC1 at Kn = 10 collapse (linear crossing of alpha_min = 0.3)
  within 1.5 M of each other and of 184.02 M. Mine [JUDGEMENT]: both in [182.5, 186.5] M;
  the mode effect is NOT shown by the decision rule (|mean(part) - mean(cell)| < 3 sigma),
  and the difference is below 1.5 M. Refuted if a cell seed lies outside [181, 187] M or if
  the rule shows a mode effect.
- L18 own reader of `cc.nrpic.hst` (time, alpha_min; linear interpolation of the first
  crossing of 0.3) reproduces the t_c of every D1/D3 run in the helper's summary.json within
  0.01 M; the D3 control d3_kninf cosine fit A(1 - cos 2 pi t/P) + c gives P within 5 percent
  of 282 M and A within 10 percent of 0.0022. Refuted by a larger difference.
- L19 drift (i) cc2_kninf_M8 (helper's M8.1-M8.4 of drift/JOURNAL.md entry 2 stand as
  written). Mine [JUDGEMENT, 50 percent]: R = A(M/8)/A(M/4) in [0.4, 1.0]; the period
  P(M/8) within 15 percent of 355 M; the run reaches 300 M with np = 1e5 and sum_m
  bit-identical. Refuted if R is outside [0.4, 1.0] (sharp side: R > 1.0 means the finer mesh
  does not reduce the excursion).
- L20 drift entry 6 on decisive's d3_kninf: P(0.26) in [260, 380] M and below P(CC2) = 355 M,
  A(0.26) < 0.0086 (helper's prediction; judged here from L18's fit).
- L21 heat: a rerun of `heat/scripts/summary_c6.py` reproduces the numbers of
  C-20261121-030328-e3ffc6d exactly (same inputs); my own weighted mean of the per-seed T7
  values at theta 0.003 agrees with 1.0250 +- 0.0025 to 1e-4. Refuted by a difference.
- L22 models: a rerun of the unit tests `models/test_growth_v2.py` passes U1-U5 with the
  numbers of C-20261120-222454-8721534; figures drawn by me from the two npz files show
  (a) the v2 synthetic fits centred on the true rate with the 'first' reference biased high
  by 2-5 percent, (b) concave ln|d| on the three y_c = 0.5 compensated samples. Refuted by a
  different U-test outcome or by figures that contradict the helper's numbers.

## 2026-11-21T08:05Z  session C-sidm lead (wave 3, batch 2b)  outcomes L17-L22

Runs: decisive analysis C-20261121-075202-1a37fb9, own recheck C-20261121-075336-49f92da,
drift analysis C-20261121-075359-26e3b31, own heat/models recheck C-20261121-075535-b35b8fb;
figures `rv_clusters.png`, `fig_cc2_M8.png`, `rv_heat.png`, `rv_models.png` looked at.
- L17 FAILED. CC1 Kn = 10 cell seeds 2, 3: t_c = 185.29 and 178.86 M; s3 lies outside my
  [182.5, 186.5] M and outside the refutation bound [181, 187] M. The mode effect is not shown
  (ratio 1.32 < 3), as I predicted, but the difference 2.66 M is above my 1.5 M. Reading: the
  collapse time of the threshold model scatters by about 3 M from seed to seed (sd of five
  runs 2.83 M), fifteen times CC2's 0.21 M.
- L18 HOLDS. My t_c equal the package's to the last digit for all 15 runs; my grid cosine
  fits give P = 399.25, 355.5, 282.25 M and A = 0.01541, 0.00859, 0.00221 (package 399, 355,
  282 M; 0.0022).
- L19 FAILED. R = A(M/8)/A(M/4) of CC2's control is 0.22 (cosine), 0.25 (sine with trend),
  0.10 (largest 20 M mean), below my [0.4, 1.0]; the M/8 record has no cosine form (my grid
  fit runs to the edge) and contracts slowly after 200 M (alpha_c -0.0041 at 300 M). The
  helper's M8.1 holds, M8.2 fails (drift/JOURNAL.md entry 8). The M/4 excursion is numerical.
- L20 HOLDS (P(0.26) = 282 M in [260, 380] and below 355 M; A = 0.0022 < 0.0086).
- L21 HOLDS. Rows and extrapolations of T7 equal the package's within 3e-16: 1.02497 +-
  0.00251, 1.09571 +- 0.00514, 0.99145 +- 0.00350 at theta 0.003, 0.1, 1.
- L22 HOLDS. v2 medians on synthetic signals within 0.04 percent of the truth; 'first' biased
  high (+7.5, +6.1, +1.6 percent in the median); ln|d_s| of the three y_c = 0.5 compensated runs
  concave from the start (local slope 0.07-0.08 falling below 0.01 per M by 100 M).

## 2026-11-21T08:20Z  session C-sidm lead (wave 3, batch 2b)  commits f96faec0..(this entry's commit)  runs C-20261121-075202-1a37fb9, C-20261121-075336-49f92da, C-20261121-075359-26e3b31, C-20261121-075535-b35b8fb

- did: merged main (core-v0.5); closed the two finished card jobs (decisive job 5, drift run
  (i)) with `nrpic-run finish` and analysed them with the packages' scripts; rechecked heat,
  decisive, drift and models from their registered outputs with own code
  (`stage/review_wave3/`); drew the models validation figures the paused package lacked;
  committed the note's figures and schematics that are byte-identical to its registered run
  (the rest of the note's uncommitted work left to it); review `stage/REVIEW-wave3.md`;
  outcome entries in `decisive/JOURNAL.md` (15) and `drift/JOURNAL.md` (8), their READMEs;
  `collide/TESTS.md` section 2b (wording of T6-T8, no criterion loosened); G1 checklist
  re-collected and judged (C2, C6, C9, C10, C14 now PASS; C16, C17 open), EVIDENCE, OPEN,
  REVIEW updated, verify and report; five outbox messages (orch x2, core x2, kb); eight inbox
  messages acknowledged; STATUS, HANDOFF, RISKS rewritten.
- found: heat confirmed to the last bit (C6 met). The threshold model's collapse time scatters
  by about 3 M between seeds (cell seed 3 at 178.86 M). The outward excursion of the M/4
  controls is a mesh effect (0.10-0.25 of it left at M/8), and the M/8 control contracts
  slowly after 200 M instead. The growth rate on the first paper's runs is window-dependent
  (concave ln d), so rates are quoted with their interval.
- changed my mind about: the reading of wave 2b that the controls' excursion is a physical
  pulsation of the model (drift D1): at M/8 it is mostly gone; and about one seed being
  enough for collapse times (true for CC2, not near the threshold).
- failed predictions: L17 (CC1 cell seeds within [182.5, 186.5] M), L19 (R in [0.4, 1.0]);
  the helpers' decisive entry 10 (job 5) and drift M8.2 failed as well.
- open: note G1 sections (C16), VERIFIER.md (C17, verify_g1 working), models step 5, drift
  runs (iii) and (v), decisive D2, T10b for T4, the CE deficit series at G2. Card-hours used
  this session: 0 (round 1 of wave 3 in total 4.13).

## 2026-11-21T15:50Z  session C-sidm lead (wave 3, batch 4a)  predictions before the review runs

State found: worktree clean, merged with main (core-v0.6, rulings 0021, 0022; nothing in them
for Track C). Packages finished since the lead of batch 2b: verify_g1 (VERIFIER.md, commit
8329cf06), note v1 (batch 3, commit 2484c878), drift (batch 3, partial: run (vi) Slurm 4804
RUNNING since about 15:37 UTC, run (v) not submitted). Pause flag absent. This lead spends no
card time of its own; run (v) of drift (0.3 card-hours, inside the package's cap of 3.0) may be
submitted when (vi) has ended.

Predictions (own code in `stage/review_wave3/rv_batch4a.py`, written before it runs):
- L23 (verifier item 1) My own reader of `box.coll.hst` of the T10 runs (release
  C-20261115-165902-f9b1c8f): total n_coll of mb1, mb8, mb64 = 385554, of seed8 = 385838.
  Refuted if seed8 has 385554 (then REVIEW-wave2.md:49 was right).
- L24 (verifier item 2) Rerunning `verify_g1/v5_t9ks.py` from the registered T9 outputs
  reproduces its JSON numbers to the printed digits: KS p = 1.7e-4 for the light class of seed 3
  against the temperature of the initial energy, p >= 0.084 against the other two references.
  Refuted if a number differs.
- L25 (note) The checker of note/README.md with --compile reports 0 undefined references and
  citations and the PDF has 16 pages; six ledger rows (decisive t_c 184.02, 185.29, 178.86 M;
  drift ratios 0.22, 0.25, 0.10; card T8 changes -0.0052, -0.0001, -0.0104; growth-fit bias
  6.9e-4) equal the JSON of their runs to the printed digits. Refuted by any mismatch.
- L26 (drift run (iii), own reader of `cc.nrpic.hst`, centred 20 M running mean): largest 20 M
  mean of alpha_probe - alpha_probe(0) for CC1 on M/8 0.0046 +- 0.0003 at 196 +- 6 M, on M/4
  0.0330 +- 0.0005; ratio 0.138 +- 0.01; +-5 M mean at 300 M -0.0020 +- 0.0003; H-norm2 mean
  over 100-300 M 7.9e-3 +- 0.3e-3 (M/8) and 8.5e-4 +- 0.3e-4 (M/4). Refuted outside.
- L27 (drift D2, own reader of traj.bin/trajmet.bin from docs/FORMATS.md and a different
  coherent part: 800 cells of 20 x 20 quantiles in E_K(0) and |x x u|(0) times the sign of x.u):
  D over 25-300 M within 25 percent of the package's (4.04, 6.47, 3.79, 5.83 e-8 per M) for
  all four controls; D(M/8)/D(M/4) in [1.2, 2.2] for both models. Refuted otherwise; a D of
  mine well below the package's would mean its 200 cells leave coherent motion in the
  'incoherent' part.
- L28 (drift run (vi), if it ends in this session; the helper's VI.1-VI.4 stand as written).
  Mine [JUDGEMENT, 55 percent, against the helper's VI.2]: the slow contraction of CC2 on M/8
  does not turn within the segment; the 40 M mean of alpha_c - alpha_c(0) at the segment end
  (about 650-700 M) lies in [-0.015, -0.004], and alpha_c stays above 0.5 (no collapse).
  Refuted by a minimum of the 40 M mean before the end followed by a rise of more than 0.002,
  or by a value outside the interval.

## 2026-11-21T15:55Z  session C-sidm lead (wave 3, batch 4a)  outcomes L23-L27

- L23 HOLDS (run C-20261121-155049-ecf8893): T10 collisions 385554 (mb1, mb8, mb64), 385838 (seed8).
- L24 HOLDS (run C-20261121-155116-ba83d16): the rerun of verify_g1/v5_t9ks.py gives a JSON
  identical to the verifier's run C-20261121-081415-b8c9d29 (light class, seed 3: KS p 1.72e-4
  at the theta of the initial energy).
- L25 HOLDS (run C-20261121-155226-8ea9e47; the first attempt C-20261121-155220-5c0d480 FAILED on
  a JSON key of my script): checker --compile 0 undefined references and citations, 1 overfull
  box of 1.09 pt, 16 pages; six ledger rows equal their runs' JSON.
- L26 HOLDS: CC1 M/8 largest 20 M mean 0.00455 at 195.75 M, M/4 0.03295, ratio 0.138; at 300 M
  -0.00202; H-norm2 7.86e-3 (M/8), 8.53e-4 (M/4).
- L27 HOLDS: D with my 800 equal-count (E_K, |x x u|, sign x.u) cells is 0.97-1.01 of the
  package's (25-300 M); D(M/8)/D(M/4) = 1.67 (CC1), 1.54 (CC2).

## 2026-11-21T16:36Z  session C-sidm lead (wave 3, batch 4a)  outcome L28

- L28 FAILED on its interval, held otherwise (runs C-20261121-163109-c8fff37 own reader;
  C-20261121-163135-57f9296 package's compare.py; first attempt C-20261121-163051-16356b2 FAILED
  on the header-less history of the restarted run): CC2 on M/8 does not turn by 680 M and does
  not collapse (alpha_c >= 0.652), but the 40 M mean at the end is -0.0216, below the predicted
  [-0.015, -0.004]. The helper's VI.2 (bounded) failed as well; VI.1, VI.3, VI.4 hold
  (drift/JOURNAL.md entry 16).

## 2026-11-21T16:45Z  session C-sidm lead (wave 3, batch 4a)  commits bf279bd3..(this entry's commit)  runs C-20261121-155049-ecf8893, C-20261121-155116-ba83d16, C-20261121-155226-8ea9e47, C-20261121-163109-c8fff37, C-20261121-163135-57f9296 (failed: C-20261121-155220-5c0d480, C-20261121-163051-16356b2)

- did: merged main (core-v0.6; rulings 0021, 0022, nothing for Track C); predictions L23-L28
  before any check; own recheck script `stage/review_wave3/rv_batch4a.py` (own readers of the
  histories and trajectory files, own coherent part for D2) and `rv_note_b4a.py`; reviewed
  verify_g1, note v1 and drift batch 3 into `stage/REVIEW-wave3.md` sections 9-12; answered
  every item of VERIFIER.md (REVIEW-wave2 count corrected, `collide/TESTS.md` 2c, heat README,
  box_tests README, scope/REFERENCES, G0 locator appended); closed run (vi) (Slurm 4804) and
  analysed it with the package's compare.py and own code (drift entry 16); G1 checklist C9,
  C14, C16-C19 updated, OPEN, EVIDENCE, REVIEW, STATUS of G1 rewritten, collect, verify (one
  FAIL: the (vi) manifest was still 'submitted' at the snapshot commit; rerun after finishing
  it); four inbox messages acknowledged; outbox to orch (next batch; G1 review); STATUS,
  HANDOFF, RISKS rewritten.
- found: the verifier's numbers stand; no number of the track recomputed by it or by me is
  wrong. The CC1 control on M/8 keeps 0.138 of its M/4 excursion (both models: the excursion
  is the mesh). The package's energy-diffusion rates survive a different coherent part
  (0.97-1.01). The stable CC2 control on M/8 contracts steadily to 680 M (alpha_c -0.022, r50
  -6.3 percent), no turn, no runaway.
- changed my mind about: whether M/8 at N = 1e5 is fit for block A; it is not until the
  contraction's source is known (run (v) next).
- failed predictions: L28 (interval); drift VI.2; earlier in batch 3, M8.2', M8.5', D2.2. Failed
  runs: C-20261121-155220-5c0d480 and C-20261121-163051-16356b2 (my scripts).
- open: run (v); block A; decisive D2; models step 5; T5/T8 second check (G2 verifier); the G1
  review. Card-hours used by this session: 0 (run (vi), 0.87, was the drift package's).

## 2026-11-21T20:25Z  session C-sidm lead (wave 3, batch 5: cards first)  predictions before any submission

Aim of the session (decision 0025 items 3-5): leave the cards loaded with this owner's long
runs, registered and sequenced. All runs below are collisionless or collisional King
clusters without a black hole at the start, so the relaxed lapse (`<z4c> lapse_leak`) is not
used in any of them (item 3). Executable: release core-v0.6 card build
(`/data/haiyangw/nrpic/.work/build_gpu_v06/src/athena`) except run (v), which forms a pair
with the N = 1e5 control of wave 2 (C-20261115-171059-4b70228, core-v0.3) and keeps its
executable so that only N differs. Package of the new runs: `tracks/C-sidm/longruns/`
(README there has the run table and the sequencer).

Reference quantities, windows and noise model, named now, before any of the runs:
- alpha_c(t): central lapse of the history (`cc.nrpic.hst`), as in drift; alpha_min(t);
  areal half-mass radius r50 of the trajectory files (drift `compare.py`).
- Collapse: alpha_min < 0.3 (SCAN.md), time t_c by linear crossing of the history.
- Kick signal: Delta(t) = alpha_c,kick(t) - alpha_c,ctrl(t), kicked run minus the unkicked
  control of the same model, seed, mesh, N and executable; window means over the 100 M
  windows [0,100], ..., [500,600] M.
- Noise model: sigma_w = max(sample sd of the window mean of Delta over the three seeds of
  the threshold model, rms ripple of the control about a 50 M running mean); a signal is a
  window mean beyond 3 sigma_w. Until the seeds exist, sigma_w = 2.5e-3 [JUDGEMENT: the
  ripple of N = 1e5 on M/8 is 8e-4 (drift N.2) and the two-model ripple is only weakly
  shared (drift M8.5', +0.25), so three times the ripple].

R(v) drift run (v): cc2_kninf at N = 1e4 on M/4, 300 M, core-v0.3 (the drift package's
deck `drift/inputs/cc2_kninf_N1e4.athinput`, list `job_v.list`). Predictions N.1-N.6 of
`drift/JOURNAL.md` entries 5, 11 and 14 stand unchanged; the decisive ones are N.4 and N.6
(contraction of the N = 1e4 run against the N = 1e5 control below -0.003 in alpha_c at
280-300 M and dE_K below -0.005 if noise relaxation; within +-0.003 / +-0.002 if not).
Criterion for block A: if N.4 and N.6 say noise relaxation, block A at N = 1e5 is read
only through Delta (control subtracted) and the threshold seeds are repeated at N = 1e6
later; if not, N = 1e5 stands.

H heat series (conductivity against cell size and step, `heat/README.md` "Open, for G2"):
theta = 0.003, eps = 0.2, 4e6 particles, transverse 16 x 16 cells; k lambda = 0.2 with two
new seeds (6, 7) at dx = lambda/8, lambda/4, lambda/2 and dt = 0.05 t_coll at lambda/8
(8 cases); k lambda = 0.1 with seed 6 at dx = lambda/8, lambda/4, lambda/2 (3 cases).
Predictions [JUDGEMENT, from heat finding 8: c = 0.115 +- 0.025 per (dx/lambda)^2]:
H.1 kappa(lambda/2)/kappa(lambda/8) - 1 in [+0.010, +0.050] at k lambda 0.2 (seed mean);
H.2 zero-cell extrapolation kappa_0/kappa_1 in [0.975, 1.020]; H.3 dt 0.05 against 0.1 at
lambda/8 changes kappa by less than 1 percent (|z| < 2 with the seed scatter); H.4 the
k lambda 0.1 slope agrees with the 0.2 slope within 2 sigma. Refuted: H.1 outside the
interval (no trend or a trend twice that of the card T8), H.3 above 2 percent.

D2 decisive D2 (is the collisional contraction set by the collision cell?): CC2 (y0 = 0.314,
seed 1 particle file of wave 2) on the M/8 mesh (drift `m8_deck`), Kn = 10,
`coll_energy = particle`, `coll_cell_factor` f = 1, 2, 4 (collision cells M/8, M/4, M/2;
mean occupation about 0.3, 2.3, 18 particles at the centre), collision seed 1; f = 2 also
with collision seed 2; collisionless control cc2_kninf_M8 of the same particle file on the
same executable; 300 M each. On M/4 with f = 1 (cells M/4) CC2 collapsed at t_c = 206.64 M
(mean of the particle-mode seeds, decisive README) after 2.89 collisions per particle.
D2.1 [JUDGEMENT] collisions per particle per M independent of f within 5 percent (the
operator samples pairs without bias when cells are far below the mean free path); D2.2
t_c(f = 2) on M/8 within 10 percent of 206.64 M; D2.3 t_c(f = 1) and t_c(f = 4) within 10
percent of t_c(f = 2), and the f = 2 seed pair within 2 M. Refuted (the contraction is a
cell artefact) if t_c or the collision rate moves by more than 20 percent between f = 1
and f = 4. The control: no collapse in 300 M; alpha_c - alpha_c(0) at 280-300 M in
[-0.010, +0.002] (drift run (i) on v0.3: -0.004 at 300 M).

A block A of the threshold scan (collisionless threshold of the King b = 1 sequence, y_max
= 0.334032): M/8 mesh, N = 1e5, 600 M, coherent one-percent radial kicks of make_scan.py;
models y0 = 0.324, 0.334032, 0.344; seeds 1, 2, 3 at 0.334032 and seed 1 at the two others;
for every (model, seed) the unkicked control and the kicks in and out (15 runs). Predictions
[JUDGEMENT]:
A.1 y0 = 0.344 (unstable side): kin collapses (alpha_min < 0.3) before 600 M; kout has
Delta > +3 sigma_w in the windows 400-600 M and rising (migration outward).
A.2 y0 = 0.324 (stable side): neither kick collapses; |Delta| of the window means 400-600 M
below 3 sigma_w or not growing from window to window (bounded oscillation).
A.3 y0 = 0.334032: no collapse of any of the nine runs before 600 M; the signs of Delta of
kin (negative) and kout (positive) hold in at least two of the three seeds in the window
500-600 M; the seed sd of Delta at 500-600 M is below 3e-3.
A.4 controls: none collapses; alpha_c - alpha_c(0) at 500-600 M in [-0.040, -0.005] for all
three models (the M/8 contraction of drift run (vi), -0.019 at 600 M for y0 = 0.314,
larger for the more compact models).
Refuted: A.1 by no collapse and no falling Delta of 0.344 kin (threshold above 0.344 on this
mesh, or growth slower than 600 M); A.2 by a collapse of 0.324 kin (threshold below 0.324 or
the mesh contraction destabilises); A.4 by a control that collapses on its own (then M/8 at
N = 1e5 is unfit for the scan and the bracket cannot be read from it).

T timing: before the long chains, one batch job of short segments on core-v0.6 (the
threshold control and the three D2 decks, 20 M and 10 M) measures the step time. Prediction:
8.2-8.4 s per M for the collisionless M/8 deck (core-v0.3: 8.22-8.30, drift entry 9);
collisional f = 1 at most 1.5 times that. If the collisionless step is above 12 s per M the
sequencer is stopped and the chains re-sized (MAX_SEGMENTS 4 holds up to 20 s per M at 600 M).
Card-hours expected: (v) 0.3, T 0.15, H 0.5, D2 5 x 0.8 = 4, A 15 x 1.4 = 21; about 26 of the
37.6 left in the allotment of 45 toward G2.

## 2026-11-21T20:35Z  session C-sidm lead (wave 3, batch 5: cards first)  commits 12183c5d..(this entry's commit)  runs C-20261121-202459-12183c5 (card, pending), C-20261121-202552-8f91fb3, C-20261121-202552-883e2c2, C-20261121-203004-c2c14e7 (card, pending), C-20261121-203340-75ea9bc

- did: merged main (decision 0025: G1 of C signed with reservations; cards first); wrote the
  predictions, criteria, windows and noise model of every run before submission (entry
  20:25Z); submitted drift run (v) (Slurm 4826, core-v0.3); made the particle files of seeds
  2 and 3 of the threshold model (C-20261121-202552-8f91fb3) and the heat-series particle
  files and lists (C-20261121-202552-883e2c2); wrote 15 block A decks (M/8, 600 M, control
  and kicks, seeds 1-3 at y0 = 0.334032, seed 1 at 0.324 and 0.344), five D2 decks (M/8,
  Kn = 10, coll_cell_factor 1, 2, 4, and the control) and a timing list; wrote the sequencer
  `longruns/seq/seq.sh` and its queue (23 items) and started it with setsid nohup (pid in
  scratch/C-sidm/seq/seq.pid); it submitted the timing job (Slurm 4829); wrote the block A
  reader `longruns/scripts/blockA_delta.py` and smoke-tested it on two drift M/8 controls
  relabelled as a pair (C-20261121-203340-75ea9bc, figure read: the control's alpha_c -
  alpha_c(0) is -0.004 at 300 M as in drift entry 16, ripple rms 7.6e-4 against the 8.0e-4 of
  N.2; code path only, no block A result); review section 13; outbox to orch
  (cards-loaded-batch5); STATUS, HANDOFF, RISKS (rows 5, 18-20).
- changed before submission, recorded here: the sequencer's stop rule for the timing job is
  "slower than about 18 s per M" (0.45 of the core-v0.3 zone-cycle rate), not the 12 s per M
  of prediction T, because four 50-min segments hold 600 M up to about 20 s per M; T's
  predicted interval (8.2-8.4 s per M) is unchanged and is judged when the job ends.
- found: nothing new in science; the decks and kicks check (review section 13).
- failed predictions: none judged this session (no run ended). Failed runs: none.
- open: everything queued; judge R(v), T, H, D2, A as the runs end; G2 stage package; the
  question to orch on the pause flag. Card-hours used by this session: 0 so far (all jobs
  pending at 20:35 UTC); expected about 26 over the coming days.

## 2026-11-24T12:59Z  session C-sidm lead (batch 11, analysis round)  state found; resume rule before any resubmission

State found at 12:51Z: the sequencer (pid 2542601) had submitted all 23 queue items; 13 card
runs ended DONE (run (v), timing, heat_C1, heat_C2, A334s1c/i/o, A344s1c/i, A324s1i, D2ctl,
D2f1s1, D2f2s1, D2f4s1), ten chains closed FAILED with "MAX_SEGMENTS reached" and one
(A334s3o) was on its last allowed segment. Cause of the ten failures, from the chain event
logs and `sacct -a`: from 2026-11-23 about 13:00 PST another user submitted short jobs to
the higher-priority partition `priority` every 5-20 min (still at 04:54 PST today);
`PreemptMode = CANCEL` and AthenaK writes no restart on SIGTERM, so each preemption threw
away the work since the last restart (every 100 M, about 14 min of card time) and used one of
the 4 (or 2) segments. None of the ten failed by the physics or by the guard: each event log
ends "STATUS FAILED (MAX_SEGMENTS=4 reached)" (D2f2s2: 2). t_end of the cut runs: A344s1o
420.5, A324s1c 19.5, A324s1o 407.8, D2f2s2 116.5, A334s2c 249, A334s2i 245, A334s2o 190,
A334s3c 0.25, A334s3i 103.8, A334s3o 101.3 M.

Rule for the continuation, fixed now, before any resubmission (task: continue a cut run from
its newest restart file, never repeat it):
- each cut chain is continued in place (same run directory, same executable, same deck, same
  process name, JOB_NAME = its run id) from its newest restart file (last_time read from the
  file: 0, 400, 400, 100, 200, 200, 100, 100, 0 M for the nine above, in that order), with
  `output2/dt=10` on the command line so that a restart is written every 10 M (about 80 s of
  card time; disk about 1.1 GB per restart, 18 TB free) and with 12-20 more segments allowed;
  the manifest gets a `continuations` entry and is re-closed with `nrpic-run finish --status`
  when the chain ends. A334s3o (pending job 5147, which would have failed at once on its
  segment cap) had its chain/config.sh edited at 12:55Z: MAX_SEGMENTS 4 -> 24 and
  EXTRA_ARGS output2/dt=10 (original kept in scratch/C-sidm/tmp/config.A334s3o.orig).
- the restart cadence changes no physics; restarts are exact for the particle state and the
  mesh state differs at round-off with outflow faces and refinement (decision 0027 item 3), so
  a continued run is read like any card run with deposition: against its control, never byte
  for byte. The history reader (blockA_delta.py read_hist) keeps the later segment where a
  restart rewrote times already written.
- the predictions of the continued runs are those written before the first submission
  (entry 2026-11-21T20:25Z: A.1-A.4, D2.1-D2.3); nothing in them is changed.
- the sequencer is changed (decision 0026 item 2): it submits while the pause flag exists and
  logs that it does; it logs why the next item waits whenever the reason changes (decision
  0030 item 4); it knows `resume` items (queue.txt, batch-11 block).
- card-hours: 17.59 used by the batch-5 queue so far (sum of the closed manifests) plus about
  0.6 for A334s3o; remaining work about 3850 M, about 9 card-hours at 8.3 s per M plus the
  preemption overhead; 45 - 7.41 - 17.59 = 20.0 left of the G2 allotment before it.

## 2026-11-24T13:12Z  session C-sidm lead (batch 11)  outcomes of R(v), T, H, D2 and block A (interim), judged against entry 2026-11-21T20:25Z

Every number below comes from a registered analysis run of this session; the figures were
read before the judgement.

R(v), drift run (v) (C-20261121-202459-12183c5, N = 1e4 on M/4, against the N = 1e5 control
C-20261115-171059-4b70228; analyses C-20261124-130021-5c9c207 compare.py, -130222-6a4924d
diffusion.py; figures fig_cc2_N.png, fig_diffusion.png read):
- N.1 H-norm2(0) ratio 9.95 (and 9.97 over 100-300 M): in [5, 20]. HOLDS.
- N.2 ripple ratio 3.22: in [2, 5]. HOLDS.
- N.3 amplitude ratio 1.51 (cosine fit; 1.44 sine with trend, 1.51 maximum of the 20 M
  mean): in neither interval ([0.75, 1.33] mesh-set, about 3 noise response). FAILED. The
  period part holds (310 M against 355 M, 13 per cent shorter, within 20).
- N.4 alpha_c(1e4) - alpha_c(1e5): about -0.009 at 300 +- 5 M (-0.0049 against +0.0041),
  below -0.003, with sum mW/sum m rising relative to the control (+0.0025 against -0.0016 at
  300 M). HOLDS by its letter (noise-relaxation branch). The caveat written with it applies in
  a form it did not foresee: the difference is not monotonic; the N = 1e4 run pulsates with a
  1.5 times larger amplitude and a 13 per cent shorter period (it is above the control until
  about 230 M), so the 280-300 M window reads phase as well as trend [JUDGEMENT].
- N.5 D(1e4)/D(1e5) = 11.07 (25-300 M) and 11.41 (25-75 M): in [5, 15]. HOLDS: the energy
  diffusion of the particles scales as 1/N.
- N.6 mean dE_K of (v) minus that of the control at 300 M = -0.00507: below -0.005. HOLDS,
  by 1.4 per cent of the bar; at 275 M it was -0.0044 and at 250 M -0.0018, i.e. the same
  phase effect as N.4.
- Criterion R(v) (entry 20:25Z): N.4 and N.6 say noise relaxation, so block A at N = 1e5 is
  read only through Delta against its control, and the threshold seeds are to be repeated at
  N = 1e6. Recorded as decided by the rule; the reservation (phase, one seed, M/4 not M/8) is
  carried, and the N = 1e6 control on M/8 queued below tests the reading where it matters.

T, timing (C-20261121-203004-c2c14e7; analysis C-20261124-131129-e93be29, fig_step_time.png
read): collisionless M/8 deck 8.29 s per M: in [8.2, 8.4]. HOLDS. Collisional f = 1, 2, 4:
8.55, 8.53, 8.57 s per M, ratio 1.03 at most 1.5. HOLDS. Production segments of eight chains:
medians 7.7-8.3 s per M.

H, conductivity series (heat_C1 C-20261121-210524-36a658e, heat_C2 C-20261122-183030-2f3a471;
reductions C-20261124-130338-43b5ffa, -130338-c4ac85e; analysis C-20261124-131012-f920f45,
fig_heat_series.png read; noise of one case sqrt(s2/N) from the T7 seeds of
C-20261120-223001-eb81eb7, 0.0031 at N = 4e6):
- H.1 f(lambda/2)/f(lambda/8) - 1 at k lambda 0.2, seed mean: +0.0196 +- 0.0042: in
  [+0.010, +0.050]. HOLDS.
- H.2 f0 of f = f0 + c (dx/lambda)^2 at k lambda 0.2: 1.0149 +- 0.0026, c = 0.101 +- 0.017
  (chi^2 6.3 for one degree of freedom: seed 7 at lambda/4 lies 2.6 sd low): in
  [0.975, 1.020]. HOLDS.
- H.3 dt 0.05 against 0.1 at lambda/8: +0.45 +- 0.42 per cent (z 1.07; seeds +0.63 and
  +0.27): below 1 per cent and |z| < 2. HOLDS.
- H.4 c at k lambda 0.1: 0.055 +- 0.017 against 0.101 +- 0.017 at 0.2: z = -1.85, within 2
  sigma. HOLDS (narrowly).
- Consequence [JUDGEMENT, arithmetic on the two f0]: extrapolated to zero cell and to
  k lambda -> 0 in (k lambda)^2, kappa/kappa_1 = (4 x 1.0187 - 1.0149)/3 = 1.020 +- 0.004,
  equal to the G1 value 1.0208 +- 0.0034 (unweighted processor seeds). The cell term is
  quadratic, about +2 per cent at dx = lambda/2. G1 reservation 1 (conductivity not settled
  at the per-cent level) is answered by this series.

D2, collision-cell size (D2ctl C-20261122-103854-4670b59, f1s1 -144455-6e0992e, f2s1
-141414-399ad97, f4s1 -181011-60baef9, f2s2 -20261124-035054-c06503f cut at 116.5 M;
analysis C-20261124-130442-0819c88, fig_d2.png read; one failed analysis run of my own
script, C-20261124-130433-e84cb43, tuple unpacking, rerun):
- t_c (alpha_min = 0.3): f = 1 164.01 M, f = 2 163.41 M, f = 4 165.97 M; collisions per
  particle before t_c 2.23, 2.21, 2.19; collision rate per particle 0-100 M 8.85e-3,
  8.86e-3, 8.68e-3 per M.
- D2.1 rate independent of f within 5 per cent: f1/f2 0.999, f4/f2 0.979. HOLDS.
- D2.2 t_c(f = 2) on M/8 within 10 per cent of 206.64 M (M/4): 163.41 M, 21 per cent
  earlier. FAILED. The collisional collapse time depends on the mesh between M/4 and M/8.
- D2.3 t_c(f = 1), t_c(f = 4) within 10 per cent of t_c(f = 2): 0.4 and 1.6 per cent. HOLDS.
  The seed pair at f = 2 is open (seed 2 cut at 116.5 M; D100 0.0504 against 0.0536).
- Refutation rule (t_c or rate moving by more than 20 per cent between f = 1 and f = 4):
  not met (1.2 and 2.0 per cent). The collisional collapse of CC2 at Kn = 10 is not an
  artefact of the collision cell between cells of M/8 and M/2.
- Control: no collapse in 300 M (alpha_min >= 0.671), alpha_c - alpha_c(0) at 280-300 M =
  -0.0049: in [-0.010, +0.002]. HOLDS.

A, block A, interim (all 15 runs; ten were cut by preemption and are being continued;
analyses C-20261124-130506-2ddce1f and, with the ripple taken before 400 M,
C-20261124-130634-3338d9b; fig_blockA.png read):
- Controls collapse on their own: y0 = 0.334032 seed 1 at t_c = 534.8 M (alpha_c change
  +0.0024, +0.0044, -0.0024, -0.0188, -0.093 at 100-500 M), y0 = 0.344 at 549.3 M (+0.0031,
  +0.0073, +0.0045, -0.0076, -0.060). The y0 = 0.324 control is being continued from t = 0.
- Kicked runs, seed 1: y0 = 0.334032 kin t_c = 294.5 M, kout t_c = 449.0 M (the outward kick
  first expands, +0.016 at 100 M, then contracts and collapses 86 M before its control);
  y0 = 0.344 kin t_c = 229.8 M, kout not collapsed at 420.5 M (alpha_c -0.046 at 400 M and
  falling; being continued); y0 = 0.324 kin no collapse to 600 M (alpha_c between -0.007 and
  -0.028), kout -0.054 at 400 M and falling (cut at 407.8 M; being continued).
- A.4 (controls do not collapse; contraction at 500-600 M in [-0.040, -0.005]): FAILED (two of
  the three controls collapse before 600 M). By the refutation written with it, M/8 at
  N = 1e5 over 600 M is unfit for the scan, and the bracket cannot be read from block A.
- A.3 (no collapse of the nine threshold runs before 600 M): FAILED (seed-1 control, kin and
  kout all collapse). Seeds 2 and 3 are being continued.
- A.1 (y0 = 0.344: kin collapses before 600 M; kout has Delta > +3 sigma_w and rising in
  400-600 M): kin part HOLDS (229.8 M); kout part FAILED on the windows that exist (Delta
  +0.0089, +0.0183, +0.0076, -0.0167, -0.0463: falling and negative from 300 M).
- A.2 (y0 = 0.324: neither kick collapses; |Delta| 400-600 M bounded): kin part HOLDS so far
  (no collapse to 600 M); kout and Delta wait for the control and kout continuations.
- Noise model: the rule named before the runs (sigma_w = max(seed sd, ripple)) gives 0.07
  over the whole record because two controls and the seed-1 kin collapse inside windows; with
  the ripple before 400 M (post hoc, labelled in the reader) the ripple is 8e-4 and the seed
  sd of the pre-collapse windows 1.3e-4 (0-100 M) and 4.7e-3 (100-200 M, kin, two seeds).
- What block A does show [JUDGEMENT]: on this mesh and N the inward kick advances the collapse
  by 240 M at y0 = 0.334032 and by 320 M at 0.344, i.e. more for the more compact model, as an
  instability with a shorter growth time would; but the control collapse means that the
  secular contraction of the scheme (or of the particle noise) decides the fate within 600 M.
  No cause is named: the N = 1e6 and M/16 runs below are the ones in which each reading can
  fail.

## 2026-11-24T13:14Z  session C-sidm lead (batch 11)  follow-up runs: predictions before submission

Why these runs: block A failed A.3 and A.4 because the controls of the threshold model and of
y0 = 0.344 collapse on their own on M/8 at N = 1e5 (534.8 and 549.3 M), and D2 failed D2.2
because the collisional collapse comes 21 per cent earlier on M/8 than on M/4. Run (v) says,
by its written rule, that the control drift is particle-noise relaxation (D scales as 1/N,
N.5), but only on M/4 and with a phase confound (entry 13:12Z). Two readings remain for the
M/8 control collapse, and a run exists in which each can fail:
- relaxation: the drift is set by the particle noise (rate about 1/N);
- scheme: the drift is set by the discretisation on this mesh, independent of N.
Decks: tracks/C-sidm/longruns/inputs/{A8N_y0p33403_N1e6_s1_ctrl, A8N_y0p33403_N1e4_s1_ctrl,
D2M16_cc2_kn10_f4_s1}.athinput (make_decks_b11.py, run C-20261124-131231-74f067d; particle
files C-20261124-130731-e1d24de, N = 1e6, and -130732-a383ef5, N = 1e4, stratified seed 1);
release core-v0.6 card build; restart every 10 M; no lapse_leak (no black hole at the start);
cfl_number 0.25 with the Gamma-driver shift (decision 0027 item 2: at most 0.6).

N-series, reference the N = 1e5 control A8_y0p33403_s1_ctrl (C-20261121-214601-40dc927):
t_c = 534.8 M; alpha_c - alpha_c(0) = -0.0024 at 300 M, -0.0188 at 400 M.
- NS.1 [JUDGEMENT, 60 per cent] relaxation: the N = 1e6 control does not collapse by 600 M,
  and its alpha_c change at 400 M (20 M mean) is above -0.005.
- NS.2 scheme: t_c(N = 1e6) in [455, 615] M (534.8 +- 15 per cent).
- Decision: N = 1e6 decides between them. Between the two (no collapse but contraction at
  400 M below -0.005, or a collapse after 615 M within 600 M impossible) is reported as
  partial N dependence. If NS.1: the threshold reading needs N >= 1e6 (or collapse times only,
  against controls of the same N), and the seeds at N = 1e5 measure the noise of the drift;
  if NS.2: more particles do not help, the next test is the mesh (M/16 control) and the
  gauge or boundary leg, and core is asked about a secular error of the scheme.
- NS.3 N = 1e4 control: relaxation predicts a collapse before 300 M; scheme predicts
  [455, 615] M. A weak test: a 1e4 sample deviates from the model in its radial balance by
  about 1/sqrt(N), comparable to the one-per-cent kicks (the 1e5 kick-in collapsed at 294 M),
  so an early collapse alone does not name relaxation.
- Cost: N = 1e6 at most 1.5 times the N = 1e5 step (12.5 s per M; refuted above 16), about
  2 card-hours for 600 M; N = 1e4 at most 1.4 card-hours.

M/16 member of D2 (CC2, Kn = 10, coll_energy = particle, collision seed 1, coll_cell_factor 4,
so collision cells of M/4 as in the M/4 runs, f = 1, and the M/8 run f = 2; 220 M):
mesh series of t_c with collision cells of M/4: 206.64 M (M/4, mean of the particle-mode
seeds), 163.41 M (M/8, f = 2, seed 1).
- M16.1 [JUDGEMENT] t_c(M/16) in [140, 170] M (second order from M/8 would give 152.6, first
  order 141.8; most of the M/4 -> M/8 shift is the outward push of the M/4 mesh, drift entry
  12). Refuted above 170 M (the M/8 value is not in the asymptotic range) or below 140 M (no
  convergence: the collapse time keeps falling as the mesh is refined).
- M16.2 collisions per particle per M over 0-100 M within 5 per cent of 8.86e-3 (M/8, f = 2).
- Step time at most 3 times the M/8 deck (25 s per M), about 1.5 card-hours.

Queue order (seq.sh, two slots): the running A324s1c+ and A334s3o, then A344s1o+, A324s1o+,
N6c (N = 1e6), M16, A334s2c+, A334s3c+, N4c (N = 1e4), D2f2s2+, A334s2i+, A334s2o+,
A334s3i+. New chains get MAX_SEGMENTS 20 (SEG_FLOOR of seq.sh) because a preemption uses a
segment; the harness reserves only the gpu-hours of the queue line (2.5, 2.0, 1.5).
Card-hours: G2 used 25.00 by the closed manifests at 13:00Z (nrpic-run budget), about 11 more
for the continuations and about 6 for these three; 45 allotted.

## 2026-11-24T13:36Z  session C-sidm lead (batch 11, analysis round)  commits e1913da9..(this entry's commit)  runs C-20261124-130021-5c9c207, -130222-6a4924d, -130338-43b5ffa, -130338-c4ac85e, -130442-0819c88, -130506-2ddce1f, -130634-3338d9b, -130731-e1d24de, -130732-a383ef5, -131012-f920f45, -131129-e93be29, -131231-74f067d, -131249-b06c218, -132113-52c2abe (failed, own bugs, rerun: -130433-e84cb43, -130951-36beb5c, -131113-b196c0e, -131221-49d5fcc)

- did: merged main; found the batch-5 queue run through, with ten chains cut by preemption
  (cause verified from event logs and sacct); continued them in place from their newest
  restarts with a restart every 10 M (resume rule written first, entry 12:59Z); changed the
  sequencer (submits through the pause flag, logs why it waits, resume items, segment floor
  20) and restarted it (pid 4068739); judged R(v), T, H, D2 and block A (entry 13:12Z) with
  registered analyses and figures read; rechecked every collapse time with a reader of its
  own; made the N = 1e6 and 1e4 particle files and three follow-up decks, smoke-tested them
  on processors, wrote their predictions (entry 13:14Z) and queued them; opened stage/G2
  (checklist judged, evidence, what the gate lacks, what a G2 verifier must cover); review
  section 14; outbox to orch (card-hours, segment cap) and core (control drift, SIGTERM
  restart); acknowledged kb's conductivity-sources answer.
- found: the controls of the threshold model and of y0 = 0.344 collapse on their own on M/8
  at N = 1e5 (534.8, 549.3 M); the collisional collapse time does not depend on the collision
  cell (2 per cent between cells M/8 and M/2) but moves 21 per cent from M/4 to M/8; the
  conductivity is 1.020 +- 0.004 of the first Chapman-Enskog value at zero cell size and
  k lambda; the energy diffusion of the particles scales as 1/N.
- changed my mind about: block A at N = 1e5 on M/8 as the threshold scan (it cannot be, by
  its own refutation rule); the noise model of block A as written (it does not survive a
  collapse inside a window; ripple now taken before 400 M, labelled post hoc).
- failed predictions: N.3, D2.2, A.1 (kout part), A.3, A.4. Failed runs: four analysis runs of
  my own scripts (listed in the header), each rerun; ten card chains cut by preemption (not
  failures of the physics; continued).
- open: the continuations and follow-ups in the queue (HANDOFF.md table); the N6c verdict
  decides the next scan; a G2 verifier; card-hours (asked).
- card-hours: none submitted by hand this session; the sequencer's batch-5 queue used 17.59
  card-hours since 2026-11-21 (closed manifests) plus the running chains.

## 2026-11-24T21:08Z  session C-sidm batch 12 (card runs into the shared queue)  commits fa47d3fb..(this entry's commit)  runs: none new (one closed: C-20261124-120250-9e6a3ba)

- did: merged main (decision 0033 and the shared queue); found what the 12:00 PST stop left:
  the sequencer (pid 4068739) gone; A334s3o (C-20261124-120250-9e6a3ba) stopped with the chain
  helper after 2 min of segment 6 (job 5164, sacct CANCELLED; newest restart cc.00003.rst,
  history to 124 M); A324s1c+ (C-20261123-032324-938ecbd) left running as job 5206; the other
  eleven sequencer items had never reached Slurm, so no other C job was cancelled. Closed
  A334s3o as stopped (`nrpic-run finish --status stopped`) and added a resume line for it to
  queue.txt (cap 24 kept). Wrote `longruns/seq/qitem.sh` (one item of queue.txt -> one job:
  a new chain through nrpic-run submit with the sequencer's process name and segment floor 20,
  or an in-place resume through submit_chain.sh with a committed `continuations` entry;
  refuses outside the dispatcher; `close <run_id>`), dry-ran all twelve items (all pass,
  refusal outside the dispatcher checked), retired `seq.sh run`, and queued twelve entries:
  q0016 N6c, q0017 M16, q0018 N4c at priority 2 (stage/G2/OPEN.md items 1-2 wait for them),
  q0019-q0027 the nine continuations at priority 5 in the batch-11 order, no --after.
- found: nothing about the physics (no analysis in this session).
- changed my mind about: nothing; the order now puts N6c, M16, N4c ahead of A344s1o+ and
  A324s1o+ (priority rule of 0033 item 6), which the batch-11 order had first.
- failed predictions: none tested. Failed runs: none.
- open: all twelve entries waiting (HANDOFF.md table); A324s1c+ in Slurm; closing each run when
  its entry is done (`qitem.sh close <run_id>`).
- card-hours: none used by this session.

## 2026-11-25T11:56Z  session C-sidm lead (batch 17)  follow-up runs: predictions before submission

Written before the registered analyses of N6c and M16 of this session are run. A peek at the
history of N6c (C-20261124-221122-928c9eb), made with the reader `nseries.py` into
scratch/C-sidm/tmp before the run was closed and not a result, showed no collapse in 600 M;
these predictions are conditional on that reading being confirmed by the registered analysis
(if it is not, the entries below are removed again). Decks: make_decks_b17.py; executable of
their series, core-v0.6 card build (qitem.sh), no `dt_gauge` (cfl_number 0.25 below 0.47).

N6i, N6o: the threshold model y0 = 0.334032 at N = 1e6 on M/8, seed 1, kicked one percent
inward / outward (particle files of C-20261124-130731-e1d24de), 600 M; control N6c.
At N = 1e5 (seed 1): kin collapsed at 294.5 M, kout at 449.0 M, control at 534.8 M.
- B17.1 [JUDGEMENT, 55 per cent] N6i collapses before 600 M, later than the N = 1e5 kin
  (t_c in (294.5, 600) M). Refuted if it does not collapse by 600 M: then the N = 1e5 kin
  collapse was noise-assisted and the threshold model is on the stable side on M/8 (the
  numerical threshold above 0.334032), or the kick is too small to decide at N = 1e6.
- B17.2 N6o does not collapse by 600 M, and alpha_c(t) - alpha_c(0) is positive (expanded)
  over 100-300 M (20 M means). Refuted by a collapse before 600 M (as at N = 1e5) or by a
  negative change at 200 M.
- B17.3 Delta_i = alpha_c(N6i) - alpha_c(N6c) at 200 M (20 M means) below -0.01, and
  Delta_o = alpha_c(N6o) - alpha_c(N6c) at 200 M above +0.005: the kicks are resolved
  against the control's pulsation at this N. Refuted if either has the wrong sign.
D2eta1: D2 at f = 2, collision seed 1, on M/8 with shift_eta 1.0 (D2 has 2.0), 220 M.
- B17.4 t_c(alpha_min = 0.3) within 5 per cent of 163.41 M (f = 2) and collisions per
  particle per M over 0-100 M within 5 per cent of 8.86e-3. The 1+log lapse and its
  advection are unchanged; the cell-factor series spread t_c by 1.6 per cent at most, a
  bound for the run-to-run noise of cards. Refuted above 5 per cent: the collapse time read
  from the lapse depends on the shift damping, and the gauge leg of C2 needs a slicing-
  independent collapse marker (an apparent horizon) before it can pass.
Cost [JUDGEMENT, from N6c and D2]: N6i, N6o about 2.5 card-hours each, D2eta1 about 0.6.

## 2026-11-25T12:01Z  session C-sidm lead (batch 17)  the three entries chosen; predictions B17.5, B17.6 before submission

Changed before anything was queued: the cap is three new entries, and the gate item C9 reads
"the collisionless threshold is located ... and compared with the turning-point criterion".
The kicks of the threshold model itself (B17.1-B17.3) do not bracket it: a model at the turning
point is marginal and either outcome is consistent with y_max = 0.334032. So B17.1-B17.3 are
withdrawn unqueued (on record; decks A8N_y0p33403_N1e6_s1_kin/kout kept for the next round), and
the bracket models of block A are run at N = 1e6 instead, kicked inward. The particle files are
made in this session by make_ic_seeds.py --tag (runs C-20261125-115759-77a6999 for 0.344 and the
next one for 0.324; same stratified sampler and seed 1 as N6c). The entries: N6b344, N6b324 and
D2eta1 (B17.4 stands as written at 11:56Z).

At N = 1e5 on M/8 (seed 1): y0 = 0.344 kin collapsed at 229.8 M (control 549.3 M); y0 = 0.324
kin did not collapse to 600 M (alpha_c change between -0.007 and -0.028); JOURNAL 13:12Z of
2026-11-24, run C-20261124-130634-3338d9b.
- B17.5 [JUDGEMENT, 75 per cent] N6b344 (y0 = 0.344, kin, N = 1e6) collapses before 600 M,
  t_c in [200, 400] M. Refuted if it does not collapse by 600 M: then 0.344 is on the stable
  side on M/8 at N = 1e6, the N = 1e5 collapse was noise-assisted, and the numerical threshold
  lies more than 3 per cent above the turning point.
- B17.6 [JUDGEMENT, 80 per cent] N6b324 (y0 = 0.324, kin, N = 1e6) does not collapse by 600 M
  and alpha_c(t) - alpha_c(0) stays in [-0.03, +0.03] (20 M means, 0-600 M). Refuted by a
  collapse before 600 M (the scheme destabilises a model 3 per cent below the turning point)
  or by a contraction below -0.03.
- If both hold: on M/8 at N = 1e6 the threshold lies in (0.324, 0.344), which contains
  y_max = 0.334032; this is item C9 at one mesh and one N, and the mesh and gauge legs of the
  bracket stay open (they are the next card request, not queued here).
Cost [JUDGEMENT]: 2.5 card-hours each (the N6c line), D2eta1 0.6; the six N = 1e5 kicked
continuations removed in this session (stage/G2/OPEN.md) free more than that.

## 2026-11-25T12:21Z  session C-sidm lead (batch 17)  outcomes of N6c and M16, judged against entry 2026-11-24T13:14Z

Runs closed with nrpic-run finish before any analysis: N6c C-20261124-221122-928c9eb (q0016),
M16 C-20261125-044843-2d048b6 (q0017). Analyses: C-20261125-122010-fb3cc08 (nseries.py,
fig_nseries.png read) and C-20261125-122020-031b67e (d2_analysis.py with m16, fig_d2.png read).
- NS.1 HOLDS: the N = 1e6 control of y0 = 0.334032 on M/8 does not collapse in 600 M
  (alpha_min never below 0.6586, at 563.25 M); alpha_c(t) - alpha_c(0) at 400 M (20 M mean)
  = +0.0054, above -0.005. Over 600 M it stays in [-0.0022, +0.0115] (20 M means at 100-500 M
  +0.0038, +0.0104, +0.0115, +0.0054, -0.0010; 580-600 M -0.0022): a slow pulsation, no
  secular contraction. The N = 1e5 control of the same sample size seed collapsed at 534.8 M.
- NS.2 FAILED as a prediction (no t_c in [455, 615] M): the scheme reading is refuted.
- Also read: H-norm2 floor (100-300 M) 7.90e-4 against 7.86e-3 at N = 1e5, ratio 9.95 for an
  N ratio of 10; the mean Lorentz factor of N1e6 moves by at most 0.005.
- Consequence by the rule written with NS.1: the control collapse at N = 1e5 on M/8 is set by
  the particle noise (relaxation), not by a secular error of the scheme; the threshold reading
  needs N = 1e6 (or collapse times against controls of the same N). The cause is named after a
  run in which it could have failed (NS.2 would have held for a scheme drift). [JUDGEMENT: one
  seed at N = 1e6; N4c (q0018) is the third point of the particle-number leg.]
- M16.1 HOLDS: t_c(M/16) = 158.42 M, in [140, 170]. Mesh series with collision cells of M/4:
  206.64 (M/4), 163.41 (M/8), 158.42 M (M/16); differences 43.23 and 4.99 M, ratio 8.7
  (arithmetic on the three numbers): faster than second order, i.e. M/4 is outside the
  asymptotic range, as written. The M/8 -> M/16 shift is 3.1 per cent; the seed scatter of t_c
  at M/8 is not known yet (D2f2s2 cut at 116.5 M; q0024), so whether 3 per cent is resolved is
  open.
- M16.2 HOLDS: collisions per particle per M over 0-100 M 8.8646e-3 against 8.8572e-3 (f = 2
  on M/8), ratio 1.0008. Collisions per particle before t_c 2.109 (M/8: 2.213); energy budget
  of the collisions 3.0e-16 of sum MH to the first excision.
- Not judged here: A324s1c+ (C-20261123-032324-938ecbd) ended its chain at 600 M (DONE), but
  qitem.sh close fails on it: nrpic-run finish now refuses a manifest with a `continuations`
  field ("hand-written manifest"); it is to be closed by hand next session. A look at its
  history (nseries.py into scratch/C-sidm/tmp, not registered, not a result) shows the
  y0 = 0.324 control at N = 1e5 crossing alpha_min = 0.3 at about 600 M [TO VERIFY].
Failed predictions of this entry: NS.2 (by design one of NS.1/NS.2 had to fail).

## 2026-11-25T12:25Z  session C-sidm lead (batch 17)  commits 6d674afd..(this entry's commit)  runs C-20261125-115759-77a6999, -120426-f261c3e, -120516-36dc9b8, -122010-fb3cc08, -122020-031b67e (closed: C-20261124-221122-928c9eb, C-20261125-044843-2d048b6)

- did: merged main (core-v0.7); closed N6c and M16 (q0016, q0017) with nrpic-run finish
  (checksums of about 90 GB took 20 min); wrote the N-series reader nseries.py, checked it on
  the closed N = 1e5 control against the batch-11 numbers, and judged NS.1/NS.2 and
  M16.1/M16.2 with registered analyses and figures read (entry 12:21Z); wrote predictions
  B17.1-B17.4 (11:56Z), then replaced the threshold-model kicks by the bracket models
  (B17.5, B17.6, 12:01Z) before anything was queued; made N = 1e6 samples of y0 0.344 and 0.324
  (make_ic_seeds.py --tag), decks (make_decks_b17.py), a processor smoke test (passed); removed
  six queue entries and added q0046-q0048; updated stage/G2 (checklist, OPEN.md, collect,
  verify --no-checksums, report), REVIEW-wave3 section 15, outbox to orch and core, six acks.
- found: the N = 1e5 control collapse is particle-noise relaxation (N = 1e6 holds 600 M); the
  collisional collapse time converges with the mesh (158.42 M on M/16 vs 163.41 on M/8);
  nrpic-run finish refuses runs continued in place, so qitem.sh close fails for them.
- changed my mind about: the threshold-model kicks at N = 1e6 as the next runs (a model at the
  turning point cannot bracket the threshold); the six kicked N = 1e5 continuations (removed).
- failed predictions: NS.2. Failed runs: none (the first attempt to start the 0.324 sample was
  refused by nrpic-run because the tree was dirty; rerun after a commit).
- open: q0046, q0047, q0048, q0018, q0022-q0024 in the queue; A324s1c+ to close by hand; the
  convergence legs of the bracket (card-hours asked); figures, note and a G2 verifier.
- card-hours: none submitted by this session; closed this session N6c 2.71 and M16 1.19
  card-hours (nrpic-run budget: G2 29.62 used, 30.38 left).

## 2026-11-25T16:02Z  session C-sidm lead (batch 20)  predictions before the runs of this session

Written before the registered rerun of blockA_delta.py and before anything is queued.
A324s1c+ (C-20261123-032324-938ecbd) was closed with `nrpic-run finish` (completed, 1.7733
card-hours over 11 jobs). An unregistered look of batch 17 (not a result) put its crossing of
alpha_min = 0.3 near 600 M, so BA.1 is a check of the reader more than a prediction.
- BA.1 The registered reader gives A324s1c (y0 = 0.324 control, N = 1e5, M/8) t_c in [570, 600]
  M or no crossing by 600 M. Refuted by a crossing before 570 M.
- BA.2 [JUDGEMENT, 70 per cent] A.2 kin part: Delta(A324s1i - A324s1c) over 500-600 M is
  positive (the control contracts more than the inward-kicked run at the end). Refuted if <= 0.
- BA.3 A.4 stays FAILED, now with all three seed-1 controls: each crosses 0.3 before 600 M or
  contracts below -0.040 over 500-600 M. Refuted if A324s1c's 500-600 M mean change lies in
  [-0.040, -0.005] without a crossing.
- State found while preparing (not an outcome of a test): A334s3c (C-20261124-082221-7f03a8e)
  has only the t = 0 restart file (rst/cc.00000.rst); its four segments each restarted from
  t = 0 and the history ends at 0.25 M. Its queue entry q0023 therefore reruns it from t = 0,
  not from 28 M as HANDOFF said.

Mesh and gauge legs of the N = 1e6 bracket (ruling 0039 item 3; decks make_decks_b20.py, commit
8ca580f7; smoke test C-20261125-155959-866b049). All on the core-v0.6 card build with
cfl_number 0.25 (the executable and step rule of their controls N6b344 q0046, N6b324 q0047), no
`dt_gauge`, no horizon finder (as the controls: collapse is read from alpha_min = 0.3 only, and
the fate, not a horizon time, is what the legs judge). M/16 = cells of M/16 inside
|x|_inf < 1.95 M (the core of a cluster of isotropic radius 12.5 M), as D2M16.
- B20.1 [JUDGEMENT, 80 per cent] A16b324 (y0 = 0.324, kin, M/16) does not collapse by 600 M and
  alpha_c(t) - alpha_c(0) stays in [-0.03, +0.03] (20 M means). Refuted by a collapse before
  600 M or a contraction below -0.03.
- B20.2 [JUDGEMENT, 60 per cent] A16b344 (y0 = 0.344, kin, M/16) has the fate of N6b344 on M/8.
  If N6b344 collapses, t_c(M/16) lies within 20 per cent of t_c(M/8) (the collisional series
  moved 3.1 per cent from M/8 to M/16, but the growth time near a threshold is more sensitive
  to a shift of the numerical threshold). Refuted by a different fate, or by a shift above 20
  per cent (then M/8 is outside the asymptotic range for the threshold and a third mesh is
  needed before C7 can pass).
- B20.3 [JUDGEMENT, 70 per cent] Gauge leg, shift_eta 1.0: N6b344e1 has the fate of N6b344 and,
  if both collapse, t_c within 5 per cent (at the centre the shift vanishes by symmetry, so the
  advection of the 1+log lapse there hardly depends on the shift damping); N6b324e1 does not
  collapse by 600 M and alpha_c differs from N6b324 by less than 0.01 (20 M means, 0-600 M).
  Refuted by a different fate, or by t_c moving more than 5 per cent (then the lapse marker is
  gauge-sensitive and the gauge leg needs a slicing-independent marker, as B17.4 says).
- If B20.1-B20.3 and B17.5, B17.6 all hold: the bracket (0.324, 0.344), which contains the
  turning point y_max = 0.334032, holds at N = 1e6 on two meshes and in two gauges, and with
  the N = 1e5 kin members of block A (0.344 kin collapsed at 229.8 M, 0.324 kin held 600 M;
  C-20261124-130634-3338d9b) at two particle numbers: C7/C9 as a bracket of +-3 per cent.
Cost [JUDGEMENT]: M/16 at N = 1e6 about 6.5 card-hours each (N6c 2.71 h on M/8 for 600 M times
the M/16 to M/8 cost ratio 2.4 of the collisional pair M16 1.19 h / 220 M against D2f4 0.68 h /
300 M), gauge members 2.7 each: about 18.4 of the 20 granted.

## 2026-11-25T16:08Z  session C-sidm lead (batch 20)  prediction before the horizon recheck (decision 0040 item 3)

Reader: longruns/scripts/horizon_audit.py (dev check on two runs into scratch/C-sidm/tmp, not a
result). A search of scratch/C-sidm before writing found no horizon_summary or horizon_status file.
- H.1 No simulation run named in stage/G2 (CHECKLIST, EVIDENCE, OPEN) or in block A has a
  <fastflow> block or a horizon status file, so no collapse time of the package rests on a
  horizon search; every t_c of the package is the alpha_min = 0.3 crossing, and the recomputed
  values agree with the numbers the package quotes (534.8, 549.3, 294.5, 449.0, 229.8 M block A;
  163.41, 158.42, 206.64 M D2 series) to 0.1 M. Refuted by any horizon file (then its status
  lines are matched before the number stays) or by a quoted t_c off by more than 0.1 M.

## 2026-11-25T16:14Z  session C-sidm lead (batch 20)  outcomes BA.1-BA.3 and H.1

Block A close-out (analysis C-20261125-160056-a5b7282, fig_blockA.png read; A324s1c+ closed as
completed, C-20261123-032324-938ecbd, 1.7733 card-hours over 11 jobs):
- BA.1 HOLDS: A324s1c crosses alpha_min = 0.3 at 599.99 M, the last record of its 600 M; its
  alpha_c change is +0.0017, +0.0024, -0.0047, -0.0168, -0.0387 at 100-500 M (20 M means) and
  -0.102 over 500-600 M.
- BA.2 HOLDS: Delta(A324s1i - A324s1c) window means +0.0013 (300-400), +0.0173 (400-500),
  +0.0847 (500-600 M): the inward-kicked 0.324 run stays between -0.007 and -0.014 at 100-500 M
  and does not collapse while its control does.
- BA.3 HOLDS: A.4 FAILED with all three seed-1 controls at N = 1e5 on M/8 (t_c 534.8 M for
  y0 0.334032, 549.3 M for 0.344, 599.99 M for 0.324).
- Reading [JUDGEMENT]: the three control collapse times differ by 65 M while y0 spans 6 per cent
  and they are not ordered by compactness (0.334 first), and a kicked 0.324 run outlives its
  control: at N = 1e5 the controls' fate is set by the noise relaxation that N6c removed at
  N = 1e6, not by the instability. The kin members alone (0.344 collapses at 229.8 M, 0.324
  holds 600 M) bracket y_max at N = 1e5 as well; this is the second particle number of the
  bracket, with the caveat that its controls fail.
- Block A is complete for seed 1; seeds 2 and 3 stay partial (q0022 continues A334s2c from
  249 M; q0023 reruns A334s3c from t = 0, see 16:02Z).

Horizon recheck, decision 0040 item 3 (analysis C-20261125-160207-05b6db1,
fig_horizon_audit.png read):
- H.1 HOLDS: 36 run ids of stage/G2 and block A, 24 of them simulations; none has a <fastflow>
  block, `diagnostics = true`, or a horizon summary or status file. Every collapse time of the
  package is the alpha_min = 0.3 crossing, recomputed from the histories: 534.81, 549.26, 294.47,
  448.96, 229.79 M (block A), 599.99 M (A324s1c), 158.42 M (M16), 165.97 M (D2 f4); 163.41 M
  (D2 f2) was checked only in the unregistered dev run (163.407; its id is abbreviated in the
  checklist, so the regex missed it), and 206.64 M (M/4, mean of the decisive part runs of
  wave 2) was not rechecked here (no deck of decisive/ has a <fastflow> block: grep of all
  C-sidm decks finds one only in threshold_scan/inputs/scan/scanC_amr_*, never run).
- So the package makes no horizon claim; the statement to carry beside every t_c is "lapse
  marker, run made without the horizon finder".
Failed predictions of this entry: none.

## 2026-11-25T16:11Z  session C-sidm lead (batch 20)  commits 8ca580f7..(this entry's commit)  runs C-20261125-155959-866b049, -160056-a5b7282, -160207-05b6db1 (closed: C-20261123-032324-938ecbd)

- did: merged main (0039/0040 rulings, finish for continued runs); closed A324s1c+ with
  `nrpic-run finish` (completed, 1.7733 card-hours); wrote predictions BA.1-BA.3, B20.1-B20.3
  (16:02Z) and H.1 (16:08Z) before the runs; reran blockA_delta.py on the 15 block A runs and
  wrote horizon_audit.py for decision 0040 item 3 (both registered, figures read); built the
  decks of the mesh and gauge legs (make_decks_b20.py), smoke-tested them on processors (four
  decks, three cycles each, all rc 0; M/16 step M/64) and queued q0055-q0058 (priority 2);
  updated stage/G2 (checklist, OPEN.md), REVIEW-wave3 section 16, RISKS rows 3, 5, 18, 19, 23,
  24, 25; acknowledged four messages; posted to orch (budget allotment 80).
- found: all three N = 1e5 controls of block A collapse (534.8, 549.3, 599.99 M), not ordered by
  compactness; no C-sidm run ever had the horizon finder; A334s3c's only restart file is at
  t = 0 (HANDOFF of batch 17 said 28 M).
- changed my mind about: nothing.
- failed predictions: none this session (BA.1-BA.3, H.1 held). Failed runs: none.
- open: q0046-q0048, q0018 (job 5297 pending), q0055-q0058 (priority 2), q0022-q0024 (5);
  N4c not read (not ended); figures, note and a G2 verifier after the bracket and legs.
- card-hours: none used by this session's runs (processors only: smoke 4 cores x 583 s;
  analyses 1 core); closed this session A324s1c+ 1.7733; queued about 18.6 for the legs.
  nrpic-run budget: G2 31.09 used (allotment shown 60; 80 by ruling 0039 item 3).

## 2026-11-26T11:48Z  session C-sidm lead (batch 27)  state found; how the ended runs are judged

Written before any registered analysis of this session. Ended since batch 20 (queue `done`):
q0018 N4c C-20261125-132112-edf3fbc, q0046 N6b344 C-20261125-224959-d1d4494, q0047 N6b324
C-20261126-020831-fabf2d7, q0048 D2eta1 C-20261126-034500-4b34b1c, q0056 N6b344e1
C-20261126-050124-00e10ae, and the priority-5 continuations q0022 A334s2c+ (C-20261124-053105-2fcc8af),
q0023 A334s3c+ (C-20261124-082221-7f03a8e), q0024 D2f2s2+ (C-20261124-035054-c06503f). q0055 A16b344
runs (job 5376); q0057 A16b324 and q0058 N6b324e1 wait.
Disclosure (not a result): while checking the chain states before closing, I saw the last row of
each history: np = 0 at 600 M for N4c, N6b344, N6b344e1 (all particles excised, i.e. a collapse
somewhere before 600 M), np = 1e6 at 600 M for N6b324, and D2eta1's chain FAILED: the guard
(<z4c_guard>) stopped it at 190.375 M with non-finite Z4c fields (cc.guard.txt), 27 M after the
M/8 f = 2 collapse time 163.41 M. No collapse time, alpha_c value or collision count was seen.
The predictions stand as written (NS.3 2026-11-24T13:14Z; B17.4 2026-11-25T11:56Z; B17.5, B17.6
12:01Z; B20.3 16:02Z, the 0.344 half only: N6b324e1 has not run).
Reader change before the analyses: nseries.py gains --title, --control (alpha_c(run) -
alpha_c(control), 20 M block means) and the range of the 20 M block means of alpha_c - alpha_c(0)
over [0, min(t_end, t_c)] (the band of B17.6); nothing else changes. Every t_c below is the
alpha_min = 0.3 lapse marker; none of these runs had the horizon finder.
Rules applied: D2eta1 is judged on its record up to the guard stop (t_c and the 0-100 M collision
rate lie before it); the run stays FAILED on record (chain status FAILED, exit 3 of the guard).

## 2026-11-26T12:10Z  session C-sidm lead (batch 27)  outcomes B17.4 and NS.3

Runs closed with nrpic-run finish before the analyses: D2eta1 C-20261126-034500-4b34b1c (FAILED on
record: guard stop at 190.375 M, non-finite Z4c fields, 0.4453 card-hours); N4c
C-20261125-132112-edf3fbc (completed, 1.2892 card-hours over 5 jobs). Every t_c is the
alpha_min = 0.3 lapse marker of a run made without the horizon finder.
- B17.4 HOLDS (d2_analysis.py C-20261126-114801-ea62ac3; fig_d2.png read; the first drawing gave
  m16 and eta1 the same black line, fixed in the script and redrawn in the next D2 analysis):
  D2 f = 2 seed 1 with shift_eta 1.0 collapses at t_c = 164.01 M against 163.41 M with shift_eta
  2.0 (+0.37 per cent, bar 5); collisions per particle per M over 0-100 M 8.782e-3 against
  8.857e-3 (ratio 0.992, bar 5 per cent); collisions per particle before t_c 2.191 (2.213);
  collision energy budget 3.3e-16 of sum MH to the first excision (171.5 M). The guard stop at
  190.4 M lies 26 M after t_c and 19 M after the first excision: the post-collapse evolution with
  shift_eta 1.0 on this static mesh ends in non-finite fields, which the shift_eta 2.0 run
  (C-20261122-141414-399ad97) did not do to 300 M [VERIFIED from cc.guard.txt; cause not named].
  So the gauge leg of the collisional collapse time passes at 0.4 per cent; what happens after
  the collapse depends on the shift damping.
- NS.3 HOLDS in its relaxation branch (nseries.py C-20261126-120656-f5c62bb; fig_nseries.png
  read): the N = 1e4 control of y0 = 0.334032 on M/8 collapses at t_c = 295.78 M, before 300 M;
  the scheme branch ([455, 615] M) is refuted. The N-series of the control on M/8 now reads
  t_c = 295.78 M (1e4), 534.81 M (1e5), none by 600 M (1e6, alpha_min >= 0.6586). H-norm2 floors
  (100-300 M) 7.68e-2, 7.86e-3, 7.90e-4: ratios 9.78 and 9.95 for N ratios of 10. As written
  with NS.3, an early collapse at 1e4 is a weak test alone (the 1e4 sample's radial balance is
  off by ~1/sqrt(N)); with NS.1 it completes the three-point particle-number leg of the control.
  [JUDGEMENT] t_c grows with N much more slowly than N (factor 1.81 from 1e4 to 1e5), so the
  collapse is not set by a relaxation time proportional to N/ln N alone.
Failed predictions of this entry: none (NS.3's scheme branch was the alternative meant to fail).

## 2026-11-26T12:20Z  session C-sidm lead (batch 27)  outcomes B17.5, B17.6 (the bracket at N = 1e6 on M/8) and the D2 seed pair

Runs closed before the analyses: N6b344 C-20261125-224959-d1d4494 (completed, 1.7747 card-hours,
3 jobs), N6b324 C-20261126-020831-fabf2d7 (completed, 2.6283 card-hours, 4 jobs), D2f2s2+
C-20261124-035054-c06503f (closed again after its continuation in place: completed to 300 M,
0.7228 card-hours over 4 jobs). Lapse markers, no horizon finder.
- B17.5 HOLDS (nseries.py C-20261126-121836-c7a76c1, control N6c; fig_nseries.png read):
  N6b344 (y0 = 0.344, kicked in, N = 1e6, M/8) collapses at t_c = 252.31 M, inside [200, 400] M.
  The N = 1e5 member of the same model collapsed at 229.79 M (C-20261122-220118-ab099ac).
- B17.6 HOLDS (same analysis): N6b324 (y0 = 0.324, kicked in, N = 1e6) does not collapse by 600 M
  (alpha_min >= 0.6562); the 20 M block means of alpha_c - alpha_c(0) lie in [-0.0119, +0.0150],
  inside [-0.03, +0.03]; its largest 20 M difference from the control N6c is 0.0179. H-norm2
  floor 7.88e-4 (the control's 7.90e-4). The N = 1e5 member held 600 M too, with block means in
  [-0.0248, -0.0024] (C-20261123-221955-a773578).
- Consequence, as written with B17.5/B17.6: on M/8 at N = 1e6 the collisionless threshold of the
  King b = 1 family lies in (0.324, 0.344), which contains the turning point y_max = 0.334032; a
  bracket of +-3 per cent at one mesh and one N (C7/C9 at one mesh). The same two members bracket
  it at N = 1e5 (0.344 collapses at 229.79 M, 0.324 holds 600 M), so the fates agree at two N.
  [JUDGEMENT] One seed per member; a kick of one per cent; the bracket is the fate of two models,
  not a located number inside it.
- D2.3 seed-pair part (d2_analysis.py C-20261126-121702-b6b1eda; fig_d2.png read, now with the
  M/16 member dashed and the gauge member dotted): f = 2 collision seed 2 collapses at 165.65 M
  against 163.41 M for seed 1, a difference of 2.24 M against the bar of 2 M: FAILED (by 0.24 M).
  The collapse times of the five M/8 runs that differ only in collision seed, cell factor or
  shift damping (163.41, 165.65, 164.01, 165.97, 164.01 M) have mean 164.61 M and sample standard
  deviation 1.13 M (arithmetic on the five numbers; corrected from 1.14 at 12:24Z); the M/16 member (158.42 M) lies 6.2 M below
  that mean. [JUDGEMENT] The M/8 -> M/16 shift of the collisional collapse time (3.8 per cent of
  the mean) is resolved against the run-to-run scatter at M/8, if the cell-factor and gauge
  variants count as realisations (their effects were each below 2 per cent: D2.1, D2.3, B17.4).
Failed predictions of this entry: D2.3 seed-pair part (2.24 M against 2 M).

## 2026-11-26T12:34Z  session C-sidm lead (batch 27)  outcome B20.3, first half (gauge member of y0 = 0.344)

N6b344e1 C-20261126-050124-00e10ae closed before the analysis (completed, 1.7831 card-hours, 3 jobs).
- B20.3 (0.344 half) HOLDS (nseries.py C-20261126-123219-f734997, control N6b344; fig read):
  with shift_eta 1.0 the kicked y0 = 0.344 model collapses at t_c = 252.41 M against 252.31 M
  with 2.0 (+0.04 per cent, bar 5); the central lapse of the two runs differs by at most 3.1e-4
  (20 M means) up to the collapse, as written (the shift vanishes at the centre by symmetry).
  After the collapse the lapse floor and the constraint norm differ between the gauges.
- The other half of B20.3 (N6b324e1, q0058) and B20.1/B20.2 (q0057, q0055) are not run yet.
Failed predictions of this entry: none.

## 2026-11-26T12:40Z  session C-sidm lead (batch 27)  commits 46f40a1e..(this entry's commit)  runs C-20261126-114801-ea62ac3, -120656-f5c62bb, -121702-b6b1eda, -121836-c7a76c1, -123219-f734997 (closed: C-20261126-034500-4b34b1c (failed), C-20261125-132112-edf3fbc, C-20261125-224959-d1d4494, C-20261126-020831-fabf2d7, C-20261126-050124-00e10ae, C-20261124-035054-c06503f, C-20261124-082221-7f03a8e, C-20261124-053105-2fcc8af)

- did: merged main; closed eight ended card runs with nrpic-run finish (two parallel streams; I
  stopped one duplicate finish of A334s2c by PID when both streams reached it); five registered
  analyses with figures read; judged NS.3, B17.4, B17.5, B17.6, B20.3 (first half) and the D2
  seed pair; nseries.py and d2_analysis.py extended (control, band, styles) before use; wrote the
  G2 section of the note (Sec. V, table VI; checker with --compile clean apart from the accepted
  G1 exceptions; pages read); stage G2 checklist, OPEN, collect, verify --no-checksums (FAIL only
  on the two unfinished M/16 runs), report; REVIEW-wave3 section 17; RISKS rows 5, 7, 18, 24, 26;
  three acks; one request to orch.
- found: the bracket (0.324, 0.344) around y_max holds on M/8 at N = 1e6 and at N = 1e5; the lapse
  marker is insensitive to the shift damping before collapse (0.04 and 0.4 per cent); D2eta1 ends
  non-finite after its collapse; A16b344 (q0055) ended at 600 M with all particles excised.
- changed my mind about: C1, C2, C7, C9 are OPEN (waiting for legs), no longer FAIL: the N = 1e5
  failures stay on record but no longer decide them.
- failed predictions: D2.3 seed-pair part (2.24 M vs 2 M). Failed runs: D2eta1 (guard stop after
  collapse, exit 3).
- open: close and read A16b344 (finish started 12:32Z, log scratch/C-sidm/tmp/finish_a16b344.log);
  q0057 (job 5382 pending), q0058 waiting; G2 figures; fresh verifier.
- card-hours: none submitted by this session; closed this session 12.33 card-hours (0.4453 +
  1.2892 + 1.7747 + 2.6283 + 1.7831 + 0.7228 + 1.6789 + 2.0081); nrpic-run budget at 12:35Z: G2
  41.78 used, 11.80 reserved, 26.42 left of 80.

## 2026-11-26T12:43Z  session C-sidm lead (batch 27)  outcome B20.2 (mesh member of y0 = 0.344)

A16b344 C-20261126-043714-8ea1c35 closed before the analysis (completed, 3.9744 card-hours over 5
jobs; the estimate was 6.5).
- B20.2 HOLDS (nseries.py C-20261126-124143-b485eac, control N6b344; fig read): on M/16 the
  kicked y0 = 0.344 model also collapses, at t_c = 217.97 M against 252.31 M on M/8, a shift of
  -13.6 per cent, inside the 20 per cent bar. As in the collisional series, the finer mesh
  collapses earlier. The H-norm2 floor on M/16 (4.5e-3 over 100-300 M) is about six times the M/8
  floor at the same N, as expected from fewer particles per cell [JUDGEMENT].
- With this, the unstable side of the bracket is repeated on two meshes, two gauges and two N.
  The stable side has M/8 at N = 1e5 and 1e6 only; q0057 (A16b324, B20.1) and q0058 (N6b324e1,
  B20.3 second half) decide it. Card-hours closed this session: 12.33 + 3.97 = 16.30.
Failed predictions of this entry: none.

## 2026-11-27T08:46Z  session C-sidm lead (batch 32)  outcomes B20.1 and B20.3 (stable member on M/16 and with shift_eta 1.0)

Closed before the analysis (nrpic-run finish): A16b324 C-20261126-121449-1d37e77 (completed,
6.3844 card-hours over 16 jobs; nine attempts cut by SIGTERM, not counted), N6b324e1
C-20261126-130519-1a79a66 (completed, 2.6175 card-hours over 4 jobs). Both reached 600 M.
- B20.1 HOLDS (nseries.py C-20261127-084538-8e98060, control N6b324; fig read): on M/16 the kicked
  y0 = 0.324 model does not collapse by 600 M (smallest lapse 0.651 at its lowest; the lapse
  marker 0.3 is never approached) and the 20 M block means of alpha_c - alpha_c(0) stay in
  [-0.0171, +0.0107], inside +-0.03. Its pulsation is slower than on M/8 (the minimum of <W> at
  about 470 M against 370 M on M/8; fig panel 3) [observation, cause not tested]. H-norm2 floor
  over 100-300 M 5.03e-3 on M/16 against 7.88e-4 on M/8 at the same N (ratio 6.4, as for the
  unstable member).
- B20.3 second half HOLDS (nseries.py C-20261127-084417-79c0e4d, control N6b324; fig read): with
  shift_eta 1.0 the model does not collapse by 600 M (smallest lapse 0.6562) and its central
  lapse differs from the shift_eta 2.0 run by at most 1.4e-5 (20 M block means, 0-600 M), far
  inside the 0.01 bar; the two curves lie on top of each other in every panel.
- C7/C9: with B17.5, B17.6, B20.2, B20.3 (first half) and the N = 1e5 members, the bracket keeps
  its fates at N = 1e6 on both meshes (M/8, M/16) and in both gauges (shift_eta 2.0, 1.0), and at
  N = 1e5 on M/8: y0 = 0.344 collapses (lapse marker t_c 252.31 M on M/8, 217.97 M on M/16,
  252.41 M with shift_eta 1.0, 229.79 M at N = 1e5), y0 = 0.324 holds 600 M in all four. The
  threshold lies in (0.324, 0.344), which contains the turning point y_max = 0.334032: located to
  +-3 per cent with three-way convergence of the fates. The collapse time of the unstable member
  is not converged in the mesh (-13.6 per cent from M/8 to M/16); the gate criterion reads the
  location, not the time [JUDGEMENT]. Every t_c is the alpha_min = 0.3 lapse marker; none of
  these runs carried the horizon finder.
Failed predictions of this entry: none.

### Prediction before note run N5 (registered run_all.py with the G2 figures; note/JOURNAL.md)

- N5.1 fig_g2_threshold prints the marker crossings of the analyses above to their digits:
  295.78, 534.81 M, none (controls); 252.31, 217.97, 252.41 M (y0 = 0.344 members); none for the
  y0 = 0.324 members. Refuted by any other value (then the figure reader differs from nseries.py).
- N5.2 fig_g2_mosaic: the t = 220 M slab of the y0 = 0.344 member on M/16 has a central density
  in the smallest window at least ten times that of the y0 = 0.324 member at the same time;
  refuted if not (then the lapse marker would not be matched by matter concentration).
- N5.3 every other figure and the ledger are byte-equal in their PNG/tex outputs to run
  C-20261121-130335-d0cfe2e except schem_architecture and schem_timeline (changed by design).

## 2026-11-27T08:58Z  session C-sidm lead (batch 32)  commits 36b1ecb3..(this entry's commit)  runs C-20261127-084417-79c0e4d, -084538-8e98060, -084609-36b1ecb, -084828-b6ca5ce (closed: C-20261126-121449-1d37e77, C-20261126-130519-1a79a66)

- did: merged main; closed A16b324 and N6b324e1 with nrpic-run finish (two streams, different
  runs); two registered nseries.py analyses, figures read; judged B20.1 and B20.3 (both held);
  wrote fig_g2_threshold.py (one panel per leg), fig_g2_mosaic.py (particle-slab mosaic, the runs
  have no mesh dumps), schem_ladder.py; redrew architecture and timeline at the G2 state; two
  registered note runs (the first a layout draft with the same numbers); note Sec. V, abstract,
  plan and summary updated, Table VI rows added, compiled, checker clean apart from the G1
  exceptions, pages 11-12 read; stage G2 collect, checklist item by item, OPEN.md, RERUN.md,
  verify --no-checksums PASS, report; verify --full started detached; RISKS 5, 18, 24; one ack;
  one request to orch (fresh verifier).
- found: N5 outcomes: N5.1 held; N5.2 held on the central cell (27 times), the window mean is only
  3.5 times; N5.3 held for figures and ledger (runinfo.tex differs by construction, not written in
  the prediction). The stable member pulsates more slowly on M/16 (min of <W> at ~470 vs 370 M).
- changed my mind about: nothing; C1, C2, C7, C9 now pass as the batch-27 entry said they would
  if both legs held.
- failed predictions: none. Failed runs: none new.
- open: C18 (fresh verifier); verify --full results (log scratch/C-sidm/tmp/verify_full_g2.log).
- card-hours: none submitted by this session; closed 6.3844 + 2.6175 = 9.00; nrpic-run budget at
  08:53Z: G2 54.76 used, 0 reserved, 25.24 left of 80.

## 2026-11-28T01:59Z  session C-sidm lead (batch 35): predictions before the heat reruns HR (decision 0048 item 1)

What runs: heat_C1 and heat_C2 again (the eight and three cases of
`longruns/inputs/heat_C1.list`, `heat_C2.list`, unchanged: same deck, same particle files of prep
run C-20261121-202552-883e2c2, same seeds 6 and 7) on the release card build of core-v0.8
(`.work/build_gpu_v08/src/athena`, sha256 a95fcaf61f55e6c4...) instead of core-v0.6. Two queue
entries at priority 2, about 0.4 card-hours together. Nothing in the collision path changed after
core-v0.4 (CHANGELOG: v0.5-v0.8 list no collision change; serial byte regressions 75 of 75). The
reduction afterwards is `heat/scripts/run_mode.py reduce --out '$NRPIC_RUN_DIR'`: it writes
case.json, reduced.npz and summary.json into its own run directory and deletes nothing (the
v0.6 reduction wrote into the card runs' directories and deleted the intermediate snapshots,
GATE_REVIEW section 1). The series is read by the unchanged `longruns/scripts/heat_series.py`
on the two reduction run directories. Reference values (H, entry of 2026-11-24, analysis
C-20261124-131012-f920f45): f0 = 1.0149 +- 0.0026 at k lambda 0.2, 1.0187 +- 0.0026 at 0.1,
kappa/kappa_1 = (4 f0(0.1) - f0(0.2))/3 = 1.020 +- 0.004; per-case f_S in heat_series.json with
noise sd 0.00432 (k lambda 0.2) and 0.00305 (0.1) from the T7 seeds.

- HR.0 both batch jobs end COMPLETED in sacct with all 11 cases exit 0 and 16 snapshots each
  (00000-00016). Refuted by a preempted job (then re-added, not read).
- HR.1 per case: |f_S(v0.8) - f_S(v0.6)| < 2 sqrt(2) sd for each of the 11 cases (0.0122 at
  k lambda 0.2, 0.0086 at 0.1); the bound is that of two independent realisations, which is
  conservative because the initial particles are the same. Refuted by any case beyond 3 sqrt(2)
  sd or by more than one case beyond 2 sqrt(2) sd.
- HR.2 the reproduced value: f0(0.2) within 0.0074 of 1.0149, f0(0.1) within 0.0074 of 1.0187,
  and kappa/kappa_1 within 0.0113 (2 sqrt(2) x 0.004) of 1.020, i.e. in [1.009, 1.031]. Refuted
  outside. (If HR.3 finds the runs bit-identical, HR.1 and HR.2 hold trivially and the rerun only
  repairs provenance; then the statement stays "one seed per point, no second realisation".)
- HR.3 [JUDGEMENT, I give it even odds] the last snapshot heat.part.00016.bin of each case is
  NOT byte-identical to the one the v0.6 run kept (the card collision path has not been shown to
  be deterministic from run to run). Either outcome is recorded; neither refutes HR.1/HR.2.
- HR.4 the reduction changes no byte of the card runs: `nrpic-run verify` of both card runs
  passes after their reduction, and the reduction run's own sha256sums lists the reduced.npz it
  wrote. Refuted by any change in a card run directory.
- HR.5 cost: each batch 0.15 to 0.30 card-hours (v0.6: 0.19 and 0.21). Refuted outside.

## 2026-11-28T02:10Z  batch 35: predictions before the particle files of G3 step 1a (b = 0.1, N = 1e6)

Four registered processor runs of `longruns/scripts/make_ic_seeds.py --maker models --seeds 1
--N 1000000 --tag <tag>` for tmb01_Z0p5200, tmb01_Z0p5404, tmb01_Z0p5600, tmb01_Z0p6000 (the
models README table, w0 3.069027, 3.165241, 3.255887, 3.435919). Expected (refuted otherwise):
P1a.1 each writes the unkicked .nrp, the _kin and _kout files and the .tab, with Z_c equal to the
tag within 1e-5 and |sum m W/psi / M - 1| below 1e-3 (the 1e5 builds: models README M3);
P1a.2 mean radial velocity of the _kin file negative, of order -0.01 times the mean speed, net
momentum below 1e-6; P1a.3 wall time 2 to 6 minutes each on one core (the King 1e6 build took
186 s, C-20261125-120426-f261c3e).

## 2026-11-28T02:12Z  batch 35: predictions before G3 step 1a (scope/SCOPE_G3.md section 2a, committed 74e08a5d6)

Four card chains on the release card build of core-v0.8 (`.work/build_gpu_v08/src/athena`),
decks `longruns/inputs/G3A_tmb01_Z0p<z>_N1e6_s1_<kind>.athinput` (make_decks_g3a.py: the G2
deck of N6b324 with the b = 0.1 model and the finder: num_horizons 1, flow = shear, mass_tol
1e-5, 100 polishing iterations, diagnostics, a search every 1 M), N = 1e6, seed 1, mesh M/8,
tlim 600 M, 4 card-hours reserved each. Labels G3A-C (Z(0) = 0.5404, unkicked), G3A-52, G3A-56,
G3A-60 (kicked one percent inward). Readers: nseries.py for the lapse and the 20 M block means
(as in G2) and the finder's status and summary files (H1 of the scope).

- G3A.1 (F2) G3A-C holds 600 M: no found horizon, alpha_min above 0.3 throughout, 20 M block
  means of alpha_c - alpha_c(0) within +-0.03 [JUDGEMENT, about 70 per cent: the King b = 1
  control held at N = 1e6 on this mesh, and the b = 0.1 core has a similar number of particles
  per core cell]. Refuted by a found horizon or a marker crossing before 600 M.
- G3A.2 G3A-52 holds 600 M with an interior maximum of the block means after the kick (the
  kicked contraction turns back), like N6b324. Refuted by a found horizon before 600 M.
- G3A.3 G3A-56 collapses: a found horizon (H1: five consecutive found searches, polished)
  before 600 M, first found between 150 and 450 M. Refuted by no found horizon by 600 M (then
  the b = 0.1 threshold lies beyond 0.56: the core-halo shift of arXiv:2105.05556).
- G3A.4 G3A-60 collapses before G3A-56: t_H(0.60) < t_H(0.56). Refuted otherwise (or if
  G3A-60 does not collapse).
- G3A.5 the finder: in each collapsing member the first found search lies within 30 M after the
  first crossing of alpha_min = 0.3; no search of the two stable members ends found (no false
  acceptance); M_irr non-decreasing within 1e-3 after the first found search. Refuted by any
  false acceptance, a marker crossing without a found horizon within 50 M, or a falling M_irr.
- G3A.6 the horizon mass at t_H + 50 M of each collapsing member is at least 0.8 of M_ADM (the
  core takes most of the cluster, as the collisionless King and monoenergetic collapses do,
  SCOPE.md:96-100) [JUDGEMENT, low confidence for a core-halo model]. Refuted below 0.8.
- G3A.7 cost 2.0 to 3.5 card-hours per member (G2 M/8 members: 2.63-2.71 for 600 M). Refuted
  outside.
So the bracket I expect is (0.52, 0.56), containing the binding-energy maximum 0.5404 (F3).

## 2026-11-28T02:20Z  batch 35: smoke test of the G3A decks (C-20261128-021146-0f3b8f2), and what it caught

Both decks (control 0.5404, kicked 0.60) load 1e6 particles and the table and run three cycles at
dt = M/32 on the threaded processor build of core-v0.8 (exit 0; about 40 s per cycle on four
threads). But the finder wrote only the header of its summary file and no status file: in
z4c/fastflow.cpp:177-179 `start_time_<n>` defaults to the largest double and `stop_time_<n>` to
-1, so a deck without them never searches (the condition at :445, :529, :620 returns at once).
`problems/puncture/horizon_calib.athinput:109-110` sets both; the core-v0.8 READY and the scope's
first block did not. Without the smoke test all four card runs would have had no finder, the
very defect decision 0048 corrects. Decks and scope now set start_time_0 = 0, stop_time_0 = 1e4;
the smoke test is repeated before anything is queued. To core (outbox): name both keys in the
READY of the finder.

## 2026-11-28T02:20Z  session C-sidm lead (batch 35)  commits 987d33c03..(this entry's commit)  runs C-20261128-020723-f3d27b8, -020724-5fb45c3, -020724-14139b1, -020724-3fb58bb, -021146-0f3b8f2, -021714-46cc308

- did: merged main; recorded G2 as signed (pass with reservations, decision 0048 item 1);
  committed the lead's full-pass VERIFY_RESULTS (987d33c03); queued the heat reruns on core-v0.8
  (q0092, q0093) after predictions HR.0-HR.5, with a reduction that writes into its own run
  directory and deletes nothing; applied the gate review's corrections (VERIFIER.md copied where
  the stage tool reads it, C18 PASS, verifier requests a-e, note wording, SCOPE.md G2 clause
  amended with the date, EVIDENCE.md rewritten, OPEN.md, STAGE_REPORT regenerated); wrote
  scope/SCOPE_G3.md before any production run; sampled the b = 0.1 models at N = 1e6 (four
  registered runs), wrote decks and smoke-tested them; queued step 1a (q0096-q0099) after
  predictions G3A.1-G3A.7; REVIEW-wave3 section 19; two outbox requests (orch, core).
- found: P1a.1-P1a.3 held (Z_c to 1e-5, sum m W/psi - 1 about -1e-5, kick -0.0034 to -0.0035,
  214-216 s). The first smoke test showed the finder never searching: start_time_<n> and
  stop_time_<n> default to "never" (z4c/fastflow.cpp:177-179); the scope's own deck block had
  the same gap. Fixed in decks and scope; second smoke test writes status rows ("mean radius
  negative" at t = 0, nothing trapped, no false acceptance). The literature value 0.334 is the
  first binding-energy maximum and the source rejects the turning-point principle
  (2009.08163 paper.tex:952-972), read by me.
- changed my mind about: the note's "location is converged" and "particle noise drives the
  control collapse" overstated what the runs show (reviewer and verifier were right).
- failed predictions: none judged this session (HR and G3A are pending). Failed runs: none; the
  first smoke test passed its own purpose (load) but exposed the finder defaults.
- open: q0092 (C-20261128-021624-9c11a74, job 5567), q0093, q0096-q0099 pending; G2 owed: the
  bracket legs' constraint histories in a package figure and two schem_ladder labels; the
  independent review of SCOPE_G3.md; the monoenergetic deck generator.
- card-hours: none used by this session; reserved 0.6 + 16 toward G3 (80).

## 2026-11-29T06:12Z  session C-sidm lead (batch 44): what the readers of step 1a and of the heat reruns compute, before they run

Written after closing the runs and after two looks I record here so the readings are not taken
for blind: (i) the finder status files of the four G3A members (only G3A-60 has found rows; first
found at t = 233 M); (ii) the per-case f_S of the core-v0.8 heat series equal the core-v0.6 ones
to all printed digits (registered run C-20261129-060708-dd630c3), and the histories and reduced.npz
of the 11 cases are byte-identical. The predictions being judged are HR.0-HR.5 (2026-11-28T01:59Z)
and G3A.1-G3A.7, F2, F3 (2026-11-28T02:12Z), all written before the runs.

- `longruns/scripts/hr_compare.py` (new): per case byte comparison of heat.coll.hst,
  heat.nrpic.hst and reduced.npz between the v0.6 and v0.8 card runs; |f_S(v0.8) - f_S(v0.6)|
  against 2 sqrt(2) sd and 3 sqrt(2) sd (HR.1); f0 at k lambda 0.2, 0.1 and the extrapolated
  kappa/kappa_1 against the HR.2 windows; a figure. Expected from (ii): every difference 0, HR.1
  and HR.2 hold trivially, HR.3 (not byte-identical) refuted in the sense that the card collision
  path repeated itself; the v0.6 run kept no snapshot (its reduction deleted all 17), so HR.3 is
  judged on histories and reduced fields, not on heat.part.00016.bin.
- `longruns/scripts/g3a_read.py` (new): per member the first crossing of alpha_min = 0.3, the
  20 M block means of alpha_c - alpha_c(0) and of the mean Lorentz factor (nseries.py's reader),
  the status file (found rows, first found t_H, H1: five consecutive found from t_H, longest run
  of found, reasons), M_irr = (A/16 pi)^(1/2) of found searches at t_H, t_H + 50, t_H + 100 and
  the last, its largest relative fall after t_H (H1: below 1e-3), the residual rms(H) M_irr =
  sqrt(hrms) M_irr of the summary file and the mean expansion times m of the status file,
  excised and escaped mass from the history, and the cost from the chain logs. Figure: lapse
  minimum, block means, M_irr with residual, and the binding-energy curve of the b = 0.1 grid with
  the four fates. A refutation of G3A.3 is already visible in (i): G3A-56 has no found horizon.

## 2026-11-29T06:32Z  batch 44: outcomes HR.0-HR.5 (heat reruns) and G3A.1-G3A.7, F2, F3 (step 1a of G3)

Closed first (`nrpic-run finish`): heat_C1r C-20261128-063612-67482e6 (job 5623 COMPLETED, 0.1950
card-hours), heat_C2r C-20261128-120100-747d6d3 (job 5686 COMPLETED, 0.2128), the four preempted
attempts C-20261128-021624-9c11a74, -055059-e9ee83d, -060533-5216046, -072021-54e1d1e (failed,
0.1321 together, not read), and the chains G3A-C C-20261128-074030-b15f0fe (2.6247, 11 jobs),
G3A-56 -140309-671b7ff (2.6347, 12), G3A-52 -150913-51d43ec (2.6644, 12), G3A-60 -155317-6cf328f
(1.8033, 11), each chain/STATUS DONE at tlim 600. Card-hours of these ten runs: 10.27.

Heat (reductions C-20261129-060432-4fc281c, -060617-8d34351; series C-20261129-060708-dd630c3;
comparison C-20261129-060856-4248a2c; both figures looked at):
- HR.0 HOLDS for the final attempts (11 cases rc=0, 17 snapshots each); the preempted attempts
  were retried by the queue, as the prediction allowed, and are not read.
- HR.1 HOLDS: every per-case difference is exactly 0 (0 of 11 beyond 2 sqrt(2) sd).
- HR.2 HOLDS: f0 = 1.01491 (k lambda 0.2), 1.01874 (0.1), kappa/kappa_1 = 1.0200 +- 0.0036.
- HR.3 REFUTED (I gave it even odds): heat.coll.hst, heat.nrpic.hst and reduced.npz of all 11
  cases are byte-identical to the core-v0.6 runs; the card collision path repeated bit for bit
  across two releases and two card jobs. (The v0.6 run kept no heat.part file at all, so the
  comparison is on histories and reduced fields, not on snapshot 16.) Consequence: the rerun
  repairs provenance and is not a second realisation; one seed per point stays the statement.
- HR.4 HOLDS: `nrpic-run verify` PASS on both card runs after their reductions (from the
  checksum cache: size and mtime unchanged); each reduction's sha256sums lists its reduced.npz.
- HR.5 HOLDS: 0.195 and 0.213 card-hours (window 0.15-0.30); with preempted attempts 0.540.

G3 step 1a (g3a_read.py, C-20261129-062957-904ff3d; fig_g3a.png looked at):
- G3A.1 / F2 HOLDS: the unkicked control at 0.5404 has no found search in 600, alpha_min >= 0.648,
  20 M block means in [-0.0009, +0.0109].
- G3A.2 HOLDS: 0.52 kicked holds 600 M, no found search, block means in [-0.0091, +0.0130]; the
  kick's contraction turns back (minimum near 90 M, maximum near 310 M).
- G3A.3 REFUTED: 0.56 kicked has no found search in 600 and no marker crossing (alpha_min >= 0.626
  at 187 M); block means in [-0.0150, +0.0223], minimum near 190 M, then a rise to +0.022 at
  550 M, 0.020 at 590 M. So the threshold of this family lies beyond 0.56, the outcome the
  refutation clause named (core-halo shift, arXiv:2105.05556 [BACKGROUND]).
- G3A.4 holds only vacuously (0.60 collapses, 0.56 does not): not informative.
- G3A.5 SPLIT: no false acceptance (0 found of 1800 searches in the three members without
  collapse) HOLDS; the first found search (233.0 M) lies 8.2 M after the marker crossing
  (224.79 M) HOLDS; M_irr non-decreasing within 1e-3 after t_H REFUTED over the whole run (largest
  fall 4.9e-3 relative, from its maximum 0.88600 at 345 M to 0.88165 at 599 M), holds over
  [t_H, t_H + 100] (fall 0). Every search from 233 M to 599 M is found (367 in a row).
- G3A.6 HOLDS: M_irr(t_H + 50) = 0.8710 M_ADM (>= 0.8). But M_irr never exceeds 0.886 although
  99.9994 per cent of the rest mass is excised by 600 M (97.4 per cent at t_H + 50); the residual
  rms(H) M_irr of the accepted surfaces is 0.110 at t_H, median 0.083, 0.087 at the end; the mean
  expansion times m stays below 1.3e-4. Not explained; no cause named [TO VERIFY: mesh B; offline
  finder with trapped_tol on restart files; question to core].
- G3A.7 PARTLY REFUTED: 2.62, 2.63, 2.66 card-hours in the window 2.0-3.5; G3A-60 1.80 below it
  (after the collapse the particles are excised and the push costs nothing).
- F3 (my reading before the runs: bracket (0.52, 0.56) containing 0.5404) REFUTED: the bracket is
  (0.56, 0.60) and the binding-energy maximum lies on its stable side.
- deposit_adaptive: false in all four decks; each chain was continued 10-11 times from restart
  files written on SIGTERM (decision 0054 item 2 concerns deposit_adaptive only).
Scope updated (scope/SCOPE_G3.md section 0, dated), review requested; nothing queued.

## 2026-11-29T06:40Z  session C-sidm lead (batch 44)  commits a258815df..(this entry's commit)  runs C-20261129-060432-4fc281c, -060617-8d34351, -060708-dd630c3, -060856-4248a2c, -062957-904ff3d (closed: C-20261128-021624-9c11a74, -055059-e9ee83d, -060533-5216046, -072021-54e1d1e, -063612-67482e6, -120100-747d6d3, -074030-b15f0fe, -140309-671b7ff, -150913-51d43ec, -155317-6cf328f)

- did: merged main; closed the ten card runs of q0092, q0093, q0096-q0099 (sacct COMPLETED for
  every final attempt); reduced the heat reruns into their own run directories and compared them
  with the core-v0.6 runs (new hr_compare.py); read step 1a with a new reader (g3a_read.py);
  looked at both figures; wrote SCOPE_G3 section 0 (dated) with the amendments for the review;
  REVIEW-wave3 section 20; RISKS 5, 16, 28, 29 changed, 30, 31 new; acknowledged four inbox
  messages; two outbox posts (orch: review request and card-hours; core: horizon residual and
  mass deficit).
- found: bracket (0.56, 0.60) for b = 0.1 at N = 1e6, M/8, seed 1; the horizon of 0.60 at
  0.886 M_ADM with residual 0.08-0.11; the card collision path bit-identical across releases.
- changed my mind about: the threshold of the b = 0.1 family sitting at its binding-energy
  maximum (it lies past 0.56 here); the heat reruns being a second realisation (they are not).
- failed predictions: HR.3; G3A.3; F3 (bracket (0.52, 0.56)); G3A.5 in part (M_irr falls 4.9e-3
  after 345 M); G3A.7 in part (G3A-60 1.80 card-hours). Failed runs: the four preempted heat
  attempts (retried by the queue).
- open: the independent review of SCOPE_G3.md; 1b/1c/1c' after it; offline trapped-surface
  check on G3A-60 restart files; monoenergetic deck generator; G2 leftovers.
- card-hours: 10.27 used by the runs closed here (heat 0.54, step 1a 9.73); none queued.

## 2026-11-29T08:55Z  session C-sidm lead (batch 45): predictions before G3M4 and G3M16 (steps 1c', 1c of the 0.60 member) and their smoke test

Why: the independent review (g3/scope_review/SCOPE_REVIEW.md, B1 and S1, order 1-2) and ruling
coord/DECISIONS/0056 item 4: run the 0.60 member on mesh C (M/4) and mesh B (M/16) first, because
they decide whether the horizon reading of step 1a measures anything. Decks
`longruns/inputs/G3M4_tmb01_Z0p6000_N1e6_s1_kin.athinput` and `G3M16_...` from the new
`longruns/scripts/make_decks_g3c.py`: the deck of G3A-60 with refined_region2 removed (C) or
refined_region3 (level 8 inside 1.95 M, the G2 geometry of A16N) added (B), cycle cadences
scaled so the cadences in time are equal; same particle file, table, gauge, deposit, finder
(no start scan, no trapped_tol: the estimator of 1a is compared as it was run; the review says no
deck sets trapped_tol before its floor is measured). Release card build of core-v0.9
(`.work/build_gpu_v09/src/athena`); v0.9 changes no deposit of these decks (no deposit_comp_c,
no deposit_fine_shape: CHANGELOG core-v0.9 line 118, nrpic.cpp:99) [VERIFIED by reading].

Smoke test (threaded processor build of core-v0.9, three cycles, finder every cycle):
- SM.1 both decks load, run three cycles and write `cc.horizon_status_0.txt` with every
  search "not found" (nothing is trapped at t = 0); the log shows 1e6 particles; mesh C has no
  level 7 and mesh B has level 8. Refuted: a parse error, a missing file, a found search at t = 0.

Card runs (reference: G3A-60 on mesh A, C-20261128-155317-6cf328f: marker 224.79 M, first found
233.0 M, M_irr/M_ADM 0.5616 at t_H, 0.8857 at t_H + 100, residual sqrt(<H^2>) M_irr 0.050-0.110):
- M4.1 (fate) G3M4 collapses: a found horizon (H1) before 600 M, with the marker crossing later
  than on mesh A, in [225, 400] M (the G2 collisional member collapsed later on M/4 than on M/8:
  206.64 against 163.41 M, C-20261126-121702-b6b1eda). Refuted: no found horizon by 600 M (then
  mesh C does not hold the unstable side; recorded, not a failure of the bracket on A).
- M4.2 (B1, the deficit) 1 - M_irr/M_ADM at t_H + 100 on mesh C is larger than on A (0.114):
  in [0.13, 0.40]; the median residual of its found surfaces is larger than A's 0.083.
  Refuted: a deficit at most 0.114 or a residual at most A's (then the deficit does not grow on
  the coarser mesh, and resolution of the horizon is not its main cause).
- M16.1 (fate) G3M16 collapses, the marker earlier than on A, in [170, 224] M (G2: -13.6 per
  cent from M/8 to M/16 for the unstable King member). Refuted: no found horizon by 600 M.
- M16.2 (B1 and the review's K1 clause) 1 - M_irr/M_ADM at t_H + 100 on mesh B is at most 0.6
  of A's, i.e. M_irr/M_ADM >= 0.932, and the median residual is below A's 0.083. My own
  expectation is weaker: the deficit falls, to between 0.03 and 0.09 [JUDGEMENT: an 11 per cent
  deficit with nine cells across the horizon radius is more than the truncation error of the
  mesh alone; the offline search of this session may name a part that the mesh cannot fix].
  Refuted (as the review words it): deficit on B above 0.6 of A's; then M_irr is not used for any
  number of G3 and the deficit goes to core as a defect.
- M.3 (cost) G3M4 0.5-1.0 card-hours, G3M16 3.0-5.0 (scope 0.7 and 4.0; G3A-60 cost 1.80 on A,
  cheaper than the stable members once its particles were excised).

## 2026-11-29T09:10Z  batch 45: SM.1 outcome; queue entries; predictions before the offline finder search on G3A-60's restart files

SM.1 HOLDS (run C-20261129-085118-e6b6c5c, core-v0.9 threaded build): both decks read 1e6
particles, ran three cycles (dt = 0.0625 = M/16 on mesh C, 0.015625 = M/64 on mesh B, so the
finest levels are as intended), wrote the status file, every search "mean radius negative"
(not found). Queued, priority 2, release card build core-v0.9, chain launcher: q0116 G3M4-60
(1.5 card-hours requested), q0117 G3M16-60 (6 requested).

Offline search (ruling 0056 item 4; review B1, N5). Restart files of G3A-60
(C-20261128-155317-6cf328f/rst; times read from the binary header, offset 232 after the
parameter dump): cc.00027 (230 M, nothing found yet, nothing excised: history column 18 = 0 at
230 M, 0.1903 at 233 M), cc.00029 (240 M), cc.00040 (340 M, t_H + 107), cc.00070 (600 M). Each
is continued for one cycle with the processor build of core-v0.9 and `find_every = 1`; after a
found search the restart file holds `last_a0_0` and `ah_found_a0_0 = true`, and the finder then
starts from the last surface and skips the scan (fastflow.cpp:585-591), so the scan cases set
`fastflow/ah_found_a0_0=false`. Cases: (a) the deck's finder as it ran; (b) start scan of 24
round spheres from 0.1 to 4 M, `trapped_tol_0 = 0.05`, verbose (scan table: radius, area, mean
expansion); (c) as b with `trapped_tol_0 = 0.01`; (d) as b with `ntheta = 9, lmax = 8` (the
defaults are 5 and 4, fastflow.cpp:59-61). In-run reference at 340 M: area mass 0.88594, mean
radius 1.0406, smallest radius 0.9413 (status file); residual sqrt(<H^2>) M_irr about 0.08.

- O.1 (a, 340 M) reproduces the in-run surface: area mass within 1e-4 of 0.88594. Refuted: a
  different surface from the same start (then the in-run reading is not reproducible offline).
- O.2 (b, 340 M; the question "is the finder's surface the horizon?") round spheres are trapped
  from 0.1 M up to a radius below the found surface's smallest radius 0.94, and no round sphere
  with area mass above 0.886 is trapped. Refuted: a trapped round sphere with area mass above
  0.896 (then a trapped surface lies outside the found one, the finder's surface is not the
  apparent horizon, and that is (part of) the deficit).
- O.3 (b, c at 340 M) with `trapped_tol` 0.05 the search ends with reason 7 (no surface passes:
  the residual on mesh A with lmax 4 stays near 0.08); with 0.01 reason 7 as well. Refuted for
  0.05: a surface passes (then its area mass is the answer to "a trapped surface with residual
  below tolerance": I expect it within 2e-3 of 0.886 if it exists).
- O.4 (d, 340 M; angular truncation) with lmax 8 the residual falls below half of the lmax-4
  value and the area mass changes by less than 2e-3. Refuted: area mass up by more than 0.01
  (the angular truncation then carries part of the deficit), or no fall of the residual (the
  residual is then set by the mesh fields, not by the surface's expansion in l <= 4).
- O.5 (b, 230 M; when the horizon forms against when excision starts) the scan finds trapped
  round spheres at 230 M, i.e. a trapped region exists before the first found search (233 M)
  and before any particle is excised (0 at 230 M). Refuted: reason 8 (nothing trapped at 230 M);
  then excision (from 230-233 M on) and the first found surface begin within 3 M of each other
  and matter may be removed from outside every trapped surface [a candidate cause of the
  deficit, testable only by a run with a smaller alpha_exc, not in this session].
- O.6 (b, 240 and 600 M) the same pattern as O.2: outermost trapped round sphere inside the found
  surface, no trapped sphere above the found area mass by more than 0.01.
What would name a cause: O.2 or O.4 refuted names the finder (its start or its angular
truncation); O.2, O.4 holding leaves the slice and the evolution (excision, mesh, the mass
divided by), which this search cannot separate.

## 2026-11-29T09:03Z  batch 45: first offline cases read; prediction O.7 before an angular-resolution follow-up

Correction of labels: the two entries above headed 08:55Z and 09:10Z were written at about 08:50Z
and 08:58Z (commits 12a29f41a before the smoke test registered at 08:51:18Z; 227815c3b at
08:59:00Z before the offline run registered at 08:59:15Z); the clock in the headings was ahead.

Read so far (run C-20261129-085915-d16e623, still running for b230, b240, b600):
- a340: found, area mass 0.8859434709 = the in-run value to all printed digits: O.1 HOLDS.
- b340 (scan, trapped_tol 0.05): scan start 1.0505, 12 trapped round spheres (0.162 to 0.944);
  the flow from there ends on the same surface (area mass 0.88594) with column 16 = 0.0820 and
  reason 7: the mass rule is met, the surface is not trapped to 0.05. O.3 HOLDS (0.05); c340
  (0.01) reason 7 as well. Round spheres with ntheta 5: r = 0.944 trapped (m_A 0.858), r = 1.109
  not (m_A 0.900). O.2 HOLDS as worded (no trapped round sphere above 0.886).
- d340 (ntheta 9, lmax 8): the flow ends on another surface, area mass 0.94168, mean radius 1.237,
  smallest 1.154, column 16 = 0.0630, reason 7; its scan finds r = 1.109 trapped (mean expansion
  -0.068, m_A 0.905) and r = 1.302 not (m_A 0.958). O.4 REFUTED: the area mass rises by 0.056
  with the angular grid (prediction: below 2e-3), and the residual falls by a quarter only
  (prediction: by half). With the default grid (ntheta 5, lmax 4, fastflow.cpp:59-61) both the
  expansion integral of a round sphere and the surface are under-resolved at this horizon.

Prediction O.7, before cases e340 (ntheta 13, lmax 12) and f340 (ntheta 17, lmax 16), same scan
and trapped_tol 0.05 as b340: the area mass rises further and levels off: e340 in [0.95, 1.00],
|f340 - e340| < 0.01; column 16 falls with lmax (f340 below d340's 0.063). Refuted: the area mass
falls back below 0.942, or moves by more than 0.02 from e340 to f340 (no convergence in the
angular grid; then the finder's surface is not a measurement at any grid I can afford), or
column 16 does not fall (then the residual is set by the mesh fields).
If O.7 holds, the cause of most of the 0.114 deficit of step 1a is the finder's default angular
grid [a cause named after O.4 could have failed and did]; the remainder, if any, is what mesh B
and the mass divided by must answer.

## 2026-11-29T09:06Z  batch 45: outcomes O.5-O.7 (offline finder search, runs C-20261129-085915-d16e623, -090225-d2723cc; reader C-20261129-090346-4c3c299, fig_offline.png looked at)

- O.5 REFUTED: at 230 M no round sphere is trapped (reason 8, ntheta 5), and nothing is excised
  (history column 18 = 0); at 233 M the first surface is found with 0.190 of rest mass excised.
  Excision and the first trapped surface start within 3 M of each other. Not decided: whether
  matter was removed outside every trapped surface (the 230 M scan used the default grid, which
  O.4 showed to under-read trapping; no restart file lies between 230 and 233 M).
- O.6 HOLDS: 240 M reason 7, area mass 0.72327 = the in-run value, residual 0.0825, outermost
  trapped round sphere 0.700; 600 M reason 7, 0.88164 (in-run 0.88165), residual 0.0869,
  outermost trapped round sphere 0.865.
- O.7 HOLDS in part: area mass at 340 M against the finder grid (ntheta, lmax) = (5, 4) 0.88594,
  (9, 8) 0.94168, (13, 12) 0.96617, (17, 16) 0.97730; e340 in [0.95, 1.00] HOLDS; column 16
  0.0820, 0.0630, 0.0576, 0.0573, so f340 below d340 HOLDS; |f340 - e340| = 0.0111 against the
  predicted < 0.01: FAILED narrowly (not converged at lmax 16). Steps 0.056, 0.024, 0.011 fall by
  a factor of about 0.45 per step of 4 in lmax; a geometric extrapolation gives about 0.986
  [JUDGEMENT: three differences]. The residual levels off at 0.057 from lmax 12 on: it is set by
  the slice on mesh A, not by the angular grid, and no surface passes trapped_tol 0.05 on mesh A
  at any grid tried.
- The scan with ntheta 17 has round spheres trapped out to r = 1.302 (area mass 0.959).
Cause named, with the test that could have refuted it (O.4): most of the 0.114 deficit of step 1a
is the finder's default angular grid (ntheta 5, lmax 4; fastflow.cpp:59-61), which under-reads
both the area and the expansion of a surface of mean radius 1.0-1.4 on mesh A. The remainder
(about 0.01-0.02 by the extrapolation) is not named: rest mass outside 0.2 per cent at t_H + 100;
the mass divided by is the table's M_ADM = 1, not a measured mass of the evolved data; mesh B
will say whether the residual floor 0.057 and the remainder fall with the mesh.
Consequence: K1 stays failed as written (0.8857); K1b (SCOPE_G3 0b) is read on the converged grid
over the three meshes. Every G3 horizon reading of this track (and of any deck that keeps the
default grid) under-reads the area mass by several per cent at this resolution: to core and orch.

## 2026-11-29T09:12Z  session C-sidm lead (batch 45)  commits 12a29f41a..(this entry's commit)  runs C-20261129-085118-e6b6c5c, -085915-d16e623, -090225-d2723cc, -090346-4c3c299

- did: merged main (decision 0056); wrote decks of the 0.60 member on meshes C and B
  (make_decks_g3c.py), predictions, smoke test, queued q0116 and q0117 (priority 2, core-v0.9
  card build); offline finder search on G3A-60's restart files (scan, trapped_tol, angular grid)
  with predictions O.1-O.7; reader and figure (looked at); SCOPE_G3 section 0b answering the
  review (B1-B3, S1-S10, N1, N3, N4; K1 kept failed; K1b, K3b, C1b new); REVIEW-wave3 section 21;
  RISKS 30 rewritten, 32, 33 new; outbox to core (finder grid default) and orch (batch summary,
  ruling asked on telling A, D, F); inbox empty.
- found: the finder's default angular grid (ntheta 5, lmax 4) under-reads the horizon of G3A-60
  by most of the 0.114 deficit (0.977 at lmax 16, not converged); no surface on mesh A passes
  trapped_tol 0.05 at any grid; nothing trapped and nothing excised at 230 M.
- changed my mind about: the deficit being a mesh or excision effect (it is mostly the finder's
  grid); M_irr as the G3 statistic (f_0 now, M_irr only after K1b).
- failed predictions: O.4 (grid change below 2e-3), O.5 (trapped region at 230 M), O.7 in part
  (lmax 12 to 16 step 0.011 against < 0.01). Failed runs: none. Mislabelled journal headings
  (08:55Z, 09:10Z) corrected in the 09:03Z entry.
- open: q0116, q0117 to close and read (K1b); the remainder 0.01-0.02 of the deficit; the
  in-run grid for later decks; monoenergetic generator; G2 leftovers.
- card-hours: none used in this session; 4.7 estimated queued.

## 2026-12-01T12:42Z  session C-sidm lead (batch 46): continuation of q0116 (G3M4-60), prediction

q0116 (run C-20261129-104548-586c485, job 5833) ended with chain/STATUS FAILED: MAX_SEGMENTS = 1
reached at t = 532.75 M (cycle 8524) of tlim 600 M (chain/events.log). The run is registered with
segments_max 1 (0.98 card-hours), so the chain stopped after its only segment; nothing failed in
the code. Continued in place from its own newest restart file rst/cc.00054.rst by the new wrapper
`longruns/scripts/continue_chain.sh` (adapted from Track D's g2long/tools/continue_chain.sh: one
job, JOB_NAME = run id, same executable byte-checked, manifest `continuations` record), queued as
one `--cmd` entry with max_segments 2; q0116 then marked done (harness/RULES.md, shared queue).
- CQ.1 the continuation reads cc.00054 and reaches tlim 600 M within its one segment (rate of
  segment 1: 532.75 M in 50 min, so about 7 min of wall time for 67 M), chain STATUS DONE, history
  rows from 532.75 M on replace nothing earlier. Refuted: a restart error, a second segment
  needed, or rows before 532.75 M rewritten.

## 2026-12-01T12:38Z  batch 46: predictions before the offline angular-grid search on G3M16-60 (q0117) and the lmax 20-28 extension on G3A-60

Correction: the entry above headed 12:42Z was written at 12:35Z (date -u at commit 9424091e5).
Seen before writing this entry (so not predicted): q0117 (run C-20261129-140759-a5946b3, mesh B,
chain DONE at 600 M, closing in the background) has its first found search at 189 M (area mass
0.486, rising to 0.614 at 191 M). Nothing at t_H + 100 has been looked at. M16.1, M16.2 stand as
written (entry 2026-11-29T08:55Z) and are judged with g3a_read.py after the close.

Offline search (new script `longruns/scripts/offline_grid.sh`, processor build core-v0.10 threaded
(identical bytes to v0.9 for decks without deposit_adaptive: CHANGELOG core-v0.10), one cycle per
case, start scan and trapped_tol 0.05 as in batch 45, ntheta = lmax + 1):
mesh B: restart cc.00031.rst (290 M = t_H + 101; 64 cycles per M), case a (in-run finder) and lmax
4, 8, 12, 16, 20, 24, 28. Mesh A (G3A-60, C-20261128-155317-6cf328f, cc.00040.rst, 340 M): lmax 16,
20, 24, 28 (16 repeats batch 45's f340).
- OB.1 case a reproduces the in-run row at 290 M of the status file (area mass within 1e-6).
  Refuted: another surface from the same start.
- OA.0 lmax 16 on A reproduces f340 (0.97730) within 1e-5 with the v0.10 build.
- OB.2 on B the area mass rises with lmax as on A: lmax 16 minus lmax 4 in [0.04, 0.10] (A: 0.091).
  Refuted: a rise below 0.02 (the under-reading of the default grid would then belong to mesh A's
  slice, not to the grid) or a fall.
- OB.3 the residual (status column 16) at lmax >= 12 on B is below 0.040 (A's floor 0.057; one
  halving of the cell). Refuted: 0.050 or more (then the floor is not set by the mesh: particle
  noise or the excised interior).
- OA.1/OB.4 the area-mass steps keep falling by about 0.45 per step of 4 in lmax: on A lmax 20 in
  [0.979, 0.986], |m(24) - m(20)| < 0.004, |m(28) - m(24)| < 0.002. The converged grid by the rule of
  SCOPE_G3 0b (the coarsest lmax whose area mass is within 2e-3 of the next finer) is lmax 24 on
  both meshes [JUDGEMENT: 0.011 x 0.45^2 = 0.0022 for 20 -> 24]. Refuted: a step that does not fall
  (no convergence in the grid), or the rule met already at lmax 16 (then batch 45's 0.011 was noise).
- OB.5 (half of K1b; mesh C waits for q0116) on the converged grid 1 - M_irr/M_ADM at t_H + 100 on B
  is at most 0.6 of A's at t_H + 107; my number: A about 0.014, B in [0.003, 0.010] [JUDGEMENT].
  Refuted: B above 0.6 of A (then K1b fails: M_irr enters no G3 number, f_0 carries the scan).

## 2026-12-01T12:41Z  batch 46: particle files of seeds 2 and 3 (step 1b), before they are made

Two registered processor runs of `longruns/scripts/make_ic_seeds.py --maker models --seeds 2 3
--N 1000000` for tags tmb01_Z0p5600 and tmb01_Z0p6000 (the maker of seed 1, runs
C-20261128-020724-14139b1 and -3fb58bb; 208 s per seed there).
- SD.1 each writes s2/ and s3/ with the kicked file `_kin.nrp` of 1e6 particles and a `.tab`
  byte-identical to seed 1's table (the model does not depend on the seed); the index json of each
  seed reports a sample whose kinetic and potential sums differ from seed 1's by less than 0.5 per
  cent. Refuted: a table that differs from seed 1's (then the decks of seeds 2, 3 do not run the
  same model), or a sum off by more than 1 per cent.

## 2026-12-01T12:46Z  batch 46: first offline cases on mesh B read; predictions OB.6-OB.7 (follow-up), AD.0-AD.2 (ADM mass in shells), G2.F (one G2 restart file)

Read so far (run C-20261201-123803-2294019, still running): case a at 290 M reproduces the in-run
row (area mass 0.87141143 against 0.87141122, both reason 6: iteration limit without convergence of
the mass): OB.1 HOLDS (2e-7, card against processor build). Seen in the in-run status file of q0117
while checking OB.1 (not predicted): the in-run finder (lmax 4) finds the surface at every search
from 189 to 271 M (83 in a row; area mass 0.486 -> 0.877), then fails with reason 6 at 317 of the
remaining 328 searches (found ones scattered to 450 M). So t_H + 100 = 289 M lies in the failing
stretch on mesh B, and g4, g8, g12 at 290 M also end with reason 6 (area masses 0.873, 0.900, 0.928;
column 16 0.102, 0.180, 0.142): the flow does not converge at 290 M on any grid read so far.

Follow-up (a second registered run of offline_grid.sh once the first ends; an option OFF_EXTRA for
parameters added to every case is added to the script after the first run has ended):
- OB.6 at 270 M (cc.00029, the last restart file inside the found stretch, t_H + 81) case a
  reproduces the in-run found surface (area mass within 1e-6 of the 270 M row), and every grid lmax
  4-28 converges (found or reason 7 with the mass rule met); the area mass rises with lmax with
  lmax 16 minus lmax 4 in [0.04, 0.10]. Refuted: finer grids fail with reason 6 where lmax 4 converges.
- OB.7 at 290 M with flow_iterations_0 = 2000 the flow converges at lmax 4 and 16 (found or reason
  7), lmax 4 within 2e-3 of 0.8714. Refuted: reason 6 again (then the flow oscillates on this slice
  instead of being slow, and mesh B's horizon cannot be read after 272 M with this finder: to core).

ADM mass in shells (new `longruns/scripts/adm_shell.py`, `adm_dump.sh`; core's route): G3A-60
(mesh A) restart files cc.00000 (t = 0) and cc.00040 (340 M), one cycle each with a double-precision
dump of the ADM variables; shells at R = 25, 50, 100, 200 M, width +-R/4.
- AD.0 self-test (synthetic psi = 1 + M/2r, 8 M cells): M_psi = M within 1e-3 at R >= 50;
  flat-index ADM flux = M (1 + M/2R)^3 within 1.5e-3 at R >= 50 (development run gave 1.0003 for
  the extrapolated M_inf; the registered run repeats it).
- AD.1 at t = 0 (conformally flat, time-symmetric table data, table header M_ADM = 1.0): M_psi at
  R = 50-200 within 1e-2 of 1, and M_inf of the flux within 1e-2 of 1. Refuted: off by more than
  2e-2 (then the dump route, the reader or the table's M_ADM is wrong; nothing at 340 M is read).
- AD.2 at 340 M: the shells at 25-100 M give a mass within [0.97, 1.01] and within 0.02 of each
  other (rest mass escaped 0.2 per cent; gauge pulse of the collapse may still cross R = 200 M at
  340 M, so 200 M is reported, not judged). Against the area mass of the converged grid (0.977 at
  lmax 16, about 0.986 extrapolated): M_ADM(340) - m_A in [0.005, 0.03]. Refuted: M_ADM below
  the area mass (impossible for a horizon inside the shell by the Penrose inequality, so a defect of
  the route) or above 1.01 (energy gained).

G2 (ruling 0057 item 3): no number of the G2 package is a horizon mass (stage/G2/CHECKLIST.md,
RERUN.md: every t_c is the lapse marker; no G2 run carried the finder, C-20261125-160207-05b6db1),
so the ruling touches none of them. One G2 restart file exists for an offline repeat: N6b344
(C-20261125-224959-d1d4494, 0.344 at N = 1e6, M/8, core-v0.6 card build, t_c 252.31 M).
- G2.F the finder (deck settings of G3A plus a start scan) on its restart file nearest t_c + 100 M
  finds a trapped surface at lmax 4 and at lmax 16; area mass at lmax 16 above lmax 4 by 0.03-0.10.
  Refuted: no trapped surface on either grid (then the G2 "collapse" reading of the marker has no
  horizon behind it on this slice), or a restart file of core-v0.6 that the v0.10 build cannot read
  (then recorded, not a failure of G2).

## 2026-12-01T12:58Z  batch 46: outcomes M16.1, M16.2 (q0117 closed), OB.2-OB.3 at 290 M, SD.1, CQ.1 pending

q0117 closed (run C-20261129-140759-a5946b3, 5 jobs, 3.8783 card-hours, 226 outputs checksummed).
Reader g3a_read.py, run C-20261201-125629-810b6d6 (fig_g3a.png looked at: mesh B's lapse falls
about 45 M earlier; its in-run M_irr curve rises faster and levels at 0.87, below mesh A's 0.886;
its residual rises to 0.15 after 300 M):
- M16.1 HOLDS: G3M16-60 collapses; marker t_c = 179.96 M (A: 224.79), in [170, 224]; first found
  189.0 M, five in a row (H1); 83 found in a row to 271 M.
- M16.2 REFUTED (as the review words it, and my weaker number too): in-run (ntheta 5, lmax 4)
  M_irr/M_ADM at t_H + 100 = 0.8722 (deficit 0.128; A 0.114; required <= 0.6 x 0.114 = 0.068);
  median residual 0.0764 below A's 0.0835 (that half holds). From 272 M the in-run flow ends
  with reason 6 (iteration limit, mass rule not met) at 317 of 328 searches: on mesh B the
  default-grid reading after t_H + 83 is not a converged surface. Consequence named in SCOPE_G3
  0b ("M_irr is not used for any number of G3; the deficit goes to core"): applies to the in-run
  default grid; K1b (converged grid) is judged separately.
- OB.2 HOLDS at 290 M (unconverged flows, reason 6 at every grid): area mass 0.8725 (lmax 4),
  0.9005 (8), 0.9276 (12), 0.9383 (16), 0.9543 (20), 0.9542 (24), 0.9592 (28); lmax 16 - 4 = 0.066.
- OB.3 REFUTED: residual (column 16) at lmax >= 12 is 0.142, 0.130, 0.117, ... above 0.050, but on
  surfaces whose flow did not converge, so it does not measure the slice.
- SD.1 HOLDS: the tables of seeds 2 and 3 are byte-identical to seed 1's for both tags; sum m
  identical (1.036236); the table constraint sum differs by 1e-5 relative (runs
  C-20261201-124023-f20a6b3, C-20261201-124029-930d91f).

## 2026-12-01T13:07Z  batch 46: outcomes OA.0, OA.1, AD.0-AD.2; prediction OA.2 (lmax 32, 36)

Mesh A, G3A-60 restart at 340 M (run C-20261201-125625-4f54979; ntheta = lmax + 1, scan,
trapped_tol 0.05): area mass lmax 16 0.977298, 20 0.985983, 24 0.993314, 28 0.998190; column 16
0.0573, 0.0556, 0.0531, 0.0499; lmax 16-24 end with reason 7, lmax 28 is FOUND (passes 0.05 at
0.04995, 102 iterations). Mean radius 1.362, 1.392, 1.417, 1.433.
- OA.0 HOLDS: lmax 16 gives 0.977298 against batch 45's f340 0.97730 (core-v0.10 processor build).
- OA.1 lmax 20 in [0.979, 0.986] HOLDS (0.98598, at the edge); |m(24) - m(20)| = 0.0073 > 0.004 and
  |m(28) - m(24)| = 0.0049 > 0.002: REFUTED. The steps (0.056, 0.024, 0.011, 0.0087, 0.0073,
  0.0049) do not fall geometrically after lmax 12; no grid up to lmax 28 meets the rule of SCOPE_G3
  0b (2e-3 to the next finer grid). The converged grid is not found yet.
ADM mass in shells (run C-20261201-125719-05de10b; json and fig_adm_shell.png):
- AD.0 HOLDS: self-test M_psi = 1.0000 at R = 25-200; flux 1.03155, 1.01527, 1.00778 against
  exact 1.0303, 1.0151, 1.0075 (1.3e-3, 2e-4, 3e-4); M_inf 1.00029.
- AD.1 HOLDS: one cycle after t = 0 (t = 0.03125), M_psi = 1.00000 at every R (1e-13), flux
  1.03079, 1.01542, 1.00779 at 50, 100, 200 M, M_inf 1.00016: the table's M_ADM = 1 is read back.
- AD.2 REFUTED as worded: at 340 M, M_psi = 0.982, 1.0115, 1.0012, 1.0012 and the flux 1.1216,
  1.0557, 1.0249, 1.0078 at R = 25, 50, 100, 200 M: the inner shells (25-50 M) disagree by more
  than 0.02 (the slice there is the 1+log trumpet, far from isotropic coordinates); at 100-200 M
  M_psi = 1.0012 and the flux at 200 M equals its t = 0 value to 4e-5. M_ADM(340) - m_A(lmax 28)
  = 1.001 - 0.998 = 0.003 [two outer shells], below the predicted [0.005, 0.03]: the deficit left
  after the grid is smaller than I predicted. Penrose inequality respected at every grid.
Reading [JUDGEMENT, from the two runs]: the whole 0.114 deficit of step 1a is the finder's angular
grid; the area mass of the 340 M horizon approaches the total mass (0.998 of the table's M_ADM,
whose evolved value at 100-200 M is 1.001) as lmax rises, slowly (steps of 5e-3 at lmax 28).

Prediction OA.2 before lmax 32 and 36 (ntheta 33, 37) on the same file: the area mass stays at or
below 1.0012 (the outer-shell mass), m(32) in [0.999, 1.0012], |m(36) - m(32)| < 2e-3, both found
(residual below 0.05). Refuted: an area mass above 1.002 (then the finder over-reads at high lmax:
quadrature or interpolation, a defect for core) or a step above 3e-3 (no convergence by 36).

## 2026-12-01T13:17Z  batch 46: outcome OA.2; the converged grid; decks of 1c (0.56 on B) and 1b (seeds 2, 3); predictions before their smoke test and card runs

OA.2 (run C-20261201-130613-5c0c582): lmax 32 area mass 1.000644 (found, residual 0.0459), lmax
36 1.002288 (found, 0.0409). |m(36) - m(32)| = 1.6e-3 < 2e-3: HOLDS for the step; m(32) in
[0.999, 1.0012] HOLDS; m(36) = 1.0023 > 1.002: the refutation clause is met (marginally): the area
mass at lmax 36 exceeds the outer-shell ADM mass 1.0012 by 1.1e-3, so at fine grids the area mass
over-reads by about 0.1-0.4 per cent (steps 0.0049, 0.0025, 0.0016 extrapolate to about 1.005)
[JUDGEMENT: of the order of the truncation error of the M/8 mesh at a horizon of radius 1.44 M].
Converged grid by the rule of SCOPE_G3 0b (coarsest lmax within 2e-3 of the next finer): lmax 32,
ntheta 33, on mesh A at 340 M. K1b on mesh A: 1 - M_irr/M_ADM at t_H + 107 on that grid = -0.0006
(M_ADM = the table's 1; the evolved outer-shell value is 1.0012): the deficit of step 1a is gone.
Cost: one cycle with a search at lmax 32 took 159 s of one processor thread against 144 s at
lmax 16 (C-20261201-125625-4f54979, -130613-5c0c582), so a fine-grid search costs seconds to tens
of seconds of host time; the new decks search every 2 M instead of every 1 M.

Decks (make_decks_g3d.py --lmax 32, seed runs C-20261201-124023-f20a6b3, -124029-930d91f;
--check: same): G3M16_tmb01_Z0p5600_N1e6_s1_kin (0.56, mesh B, tlim 800 M), G3A_tmb01_Z0p5600_
N1e6_s{2,3}_kin, G3A_tmb01_Z0p6000_N1e6_s{2,3}_kin (mesh A, 600 M); each differs from its seed-1
deck only in particle file, table, rng_seed, finder grid (ntheta 33, lmax 32) and cadence (2 M),
and for mesh B in refined_region3, cadences and tlim (diff read).

- SM2.1 (smoke test, threaded processor build core-v0.10, three cycles, finder every cycle) on
  G3M16-56 and G3A-60-s2: both load 1e6 particles, run three cycles (dt M/64 and M/32), and every
  search ends "mean radius negative" (nothing trapped at t = 0) with lmax 32 accepted (no parse
  error). Refuted: a parse error, a missing file, a found search at t = 0.
Card runs (release card build core-v0.10, chain, priority 2), against F1 of SCOPE_G3 section 5:
- Q56B (G3M16-56): stable to 800 M: no found search, alpha_min > 0.3, 20 M block means of
  alpha_c - alpha_c(0) within +-0.03 [JUDGEMENT, about 60 per cent: on mesh B the 0.60 member
  collapsed 45 M earlier than on A and its block means fell twice as fast before t_c]. Refuted:
  H1 before 800 M or alpha_min below 0.3 (then F1 fails on mesh B: the bracket is not located on
  B). Cost 7-10 card-hours (G3M16-60 took 3.88 for 600 M with its particles excised from 230 M on).
- Q56S2 (G3A-56 seed 2): stable to 600 M as seed 1 (no found search, alpha_min > 0.3, block means
  within +-0.03, extremes inside [-0.02, +0.03]). Refuted: a found horizon (F1 fails at seed 2).
  Cost 2.6-3.2.
- Q60S2, Q60S3 (G3A-60 seeds 2, 3): collapse, H1 before 600 M; marker t_c within 15 M of seed 1's
  224.79 M [JUDGEMENT: particle noise at N = 1e6]; the in-run area mass at t_H + 100 on lmax 32
  within 0.005 of 1 (the M_ADM of the table) and found (not reason 6). Refuted: no horizon (F1
  fails), |t_c - 224.79| > 30 M, or an in-run area mass below 0.99 (then the in-run grid does not
  reproduce the offline reading). Cost 2.0-3.5 each (searches after t_H at lmax 32 every 2 M).
The fifth member (G3A-56 seed 3) is queued by the next session (at most four entries at a time).

## 2026-12-01T13:34Z  batch 46: outcomes SM2.1, OB.6, OB.7, G2.F; figure of the grid

- SM2.1 HOLDS (run C-20261201-132059-18a35fa): G3M16-56 and G3A-60-s2 read 1e6 particles, ran
  three cycles (dt M/64, M/32), every search "mean radius negative" with ntheta 33, lmax 32 taken
  (no unused-parameter warning for them; rng_seed is reported unused: collisionless decks).
- OB.6 REFUTED (run C-20261201-125618-d3f9ef5): at 270 M case a reproduces the in-run found
  surface to all digits (0.8766757034) and lmax 4 meets the mass rule (reason 7), but every grid
  lmax 8-28 ends with reason 6: 0.9206, 0.9330, 0.9504, 0.9577, 0.9622, 0.9642.
- OB.7 REFUTED (run C-20261201-131455-c5ea121, lmax 4 and 16 read; 32 still running at this
  entry): with flow_iterations_0 = 2000 at 290 M the area masses equal the 400-iteration values
  to 1e-10 (0.8724772, 0.9383017) and the searches still end with reason 6: the flow sits on a
  fixed surface that the convergence test refuses, not a slow flow. Mesh B's horizon cannot be read
  with this finder after 272 M; added to core's request (outbox 20261201T132107Z, item 2).
- G2.F HOLDS in part (run C-20261201-130659-3e811b4): the core-v0.6 restart file of N6b344 is read
  by core-v0.10; at 350 M the flow meets the mass rule at lmax 4 (0.8797) and 16 (0.9701), not
  trapped to 0.05 (reason 7), and finds a trapped surface at lmax 28 (0.9906, residual 0.049);
  lmax 16 - lmax 4 = 0.090 in [0.03, 0.10]. "Trapped at lmax 4 and 16" as worded is refuted.
- Figure (run C-20261201-132541-b74dda5, grid_fig.py, fig_grid.png looked at): mesh A rises to
  the shell mass 1.0012 and crosses it at lmax 36; the mesh-B curves (crosses, not converged) lie
  0.03-0.04 below A at equal lmax; G2's N6b344 follows A's curve. Panel (b) labels the G2 steps as
  steps of 4 although they are steps of 12 (label defect, noted).
- Core's answer of 13:22Z (finder_stop.md section 8; acknowledged): recommended ntheta 17, lmax 16
  from a vacuum puncture (0.58 per cent under-count at the default). On G3A-60's horizon lmax 16
  still under-reads by 2.3 per cent; the new decks keep lmax 32 (this track's converged grid),
  stated in each deck.

## 2026-12-01T13:36Z  batch 46: OB.7 lmax 32 read; OB.5 and K1b on mesh B

OB.7, third case (run C-20261201-131455-c5ea121, closed): lmax 32 at 290 M with 2000 iterations
meets the mass rule (reason 7; residual 0.0586; mean expansion 3e-5), area mass 0.9642. So the
stall of the mesh-B flow is not universal: at lmax 32 more iterations suffice (400 iterations at
lmax 32 were not tried). The OB.7 outcome above ("refuted") stands for lmax 4 and 16.
- OB.5 REFUTED: mesh B's deficit at t_H + 101 on lmax 32 is 1 - 0.9642 = 0.036, above A's
  -0.0006 at t_H + 107 (prediction: B in [0.003, 0.010] and at most 0.6 of A's). K1b as written
  (deficit falls from C to A to B; B at most 0.6 of A) fails on B on this one reading. Not tested:
  lmax 36 on B, later times on B (the area may still grow on B, whose horizon formed 44 M
  earlier relative to the marker... t_H - t_c is 9.0 M on B against 8.2 M on A), 400 iterations.
  Cause not named. SCOPE_G3 0c, STATUS, RISKS 34 and HANDOFF updated the same minute.

## 2026-12-01T13:37Z  session C-sidm lead (batch 46)  commits 9424091e5..(this entry's commit)  runs C-20261201-123803-2294019, -124023-f20a6b3, -124029-930d91f, -125618-d3f9ef5, -125625-4f54979, -125629-810b6d6, -125719-05de10b, -130613-5c0c582, -130659-3e811b4, -131455-c5ea121, -132059-18a35fa, -132541-b74dda5 (closed: C-20261129-140759-a5946b3)

- did: merged main (0057); new wrapper continue_chain.sh and queue entry q0123 continuing q0116
  (q0116 marked done); closed q0117 and read it (g3a_read); offline finder over the angular grid
  on meshes A (lmax 16-36) and B (lmax 4-32, 270 and 290 M, 2000 iterations) and on the G2 restart
  of N6b344; ADM mass in shells by core's route (adm_shell.py, adm_dump.sh, self-test and t = 0
  check); grid figure; seeds 2, 3 of 0.56 and 0.60; decks of 1b/1c with lmax 32 every 2 M and
  their smoke test; queued q0132-q0135; SCOPE_G3 0c; G2 OPEN note; REVIEW-wave3 section 22;
  outbox to core (finder grid, mesh-B flow, ADM shells) and orch (summary); acks 5 messages.
- found: the step-1a deficit is the finder's angular grid (mesh A converges at lmax 32 to 1.0006
  against an ADM mass of 1.0012 in shells); on mesh B the flow stalls below lmax 32 and the one
  converged reading (0.964) lies 0.036 below mesh A; the G2 collapse marker of N6b344 has an
  apparent horizon behind it.
- changed my mind about: the remaining 0.01-0.02 after the grid (there is none on mesh A); the
  finer mesh B being the better horizon reading (its flow stalls and reads lower).
- failed predictions: M16.2, OB.3, OB.5, OB.6, OB.7 (lmax 4, 16), OA.1 (steps), OA.2 refutation
  clause (marginal), AD.2 (inner shells; size of the remaining deficit), G2.F in part. Failed
  runs: none (one submit refused on a dirty tree and repeated after the commit).
- open: q0123 and q0132-q0135 in the queue; G3A-56-s3 not queued; K1b on meshes B and C; core's
  answer on the mesh-B flow.
- card-hours: none run in this session (q0117's 3.88 closed); about 18-22 queued.

## 2026-12-02T05:40Z  batch 56: predictions before the offline searches of this session (finder or mesh on B; mesh C)

Seen before writing this entry (not predicted): (i) the in-run finder of G3M4-60 (mesh C, run
C-20261129-104548-586c485, default grid, no scan) reports 600 searches to 599 M, none found, every
one "mean radius negative" (status file only; the reader has not run, the run is being closed).
(ii) In the existing offline runs the start scan (24 round coordinate spheres, 0.1-4 M, log spaced)
prints area and mean expansion per sphere (`cc.horizon_verbose_0.txt`). Interpolated linearly to
zero mean expansion, the round spheres give an area mass of about 1.003 on A at 340 M and 0.978 on
B at 290 M at lmax 32 (C-20261201-130613-5c0c582/g32, C-20261201-131455-c5ea121/g32); at fixed
coordinate radius the round-sphere areas of A and B agree within 0.3 per cent; the mean expansion
of one round sphere moves with lmax (A, r = 1.3016: -0.028 at lmax 16, -0.061 at lmax 32).

Test FM (finder or mesh, the open question of HANDOFF item 3). The scan reads the slice without the
flow: the same quadrature grid, no iteration, no convergence test. If the slices of A and B differ,
the zero of the round-sphere expansion moves between meshes by about what the flow's surface moves
(0.036); if they agree, the 0.036 belongs to the flow on B. Finder-free second reading: the ADM mass
in shells on B at 290 M. Third: B at 340 M (t_H + 151). One registered processor run
(`longruns/scripts/fm_test.sh`, threaded core-v0.10 build, one thread per case, six cases at a
time): fine scan of 48 round spheres, log spaced from 1.1 to 1.8 M (1 per cent in r), at lmax 16 and
32, flow_iterations 1 (the scan is the measurement; the flows of OA.2 and OB.7 are the flow
readings), on A 340 M, B 290 M, B 340 M; ADM in shells on B at 290 M; and mesh C (OC) below.
- FM.1 (the test) at lmax 32 the area mass m0 at zero round-sphere mean expansion is lower on B
  (290 M) than on A (340 M) by 0.015 to 0.035, and the lmax-16 difference lies within 0.01 of the
  lmax-32 one. Refuted: |m0(B) - m0(A)| < 0.008 at lmax 32: the slices agree in the flow-free
  reading and the 0.036 belongs to the flow on B ("finder"). A difference of 0.015 or more puts it
  in the slice of B ("mesh", or the gauge state at equal t - t_H), not in the flow.
- FM.2 at fixed coordinate radius in [1.2, 1.6] M the round-sphere areas of A and B agree within
  0.5 per cent. Refuted: more than 1 per cent.
- FM.3 (judged on the existing flows OA.2, OB.7 at lmax 32) the flow ends within 0.015 of m0 on each
  mesh. Refuted: on B more than 0.015 below m0 while on A within 0.005 (the flow leaves the round
  zero on B only: a property of the flow on a distorted surface).
- FM.4 ADM mass in shells on B at 290 M, R = 100 and 200 M: within 2e-3 of A's 1.0012. Refuted:
  below 0.995 (mesh B lost energy).
- FM.5 (reading, about 50 per cent [JUDGEMENT]) m0(B, 340) - m0(B, 290) > +0.005 (B's slice still
  evolving). Either sign is recorded.
Mesh C (OC; 16 cycles per M): restart files at 340 M (cc.00034, A's reading time) and 600 M
(cc.00061), case a (in-run finder) and lmax 32 with the scan of batch 45 (0.1-4 M), 400 iterations.
- OC.1 case a reproduces the in-run "mean radius negative" at both times.
- OC.2 M4.1 (written 2026-11-29T08:55Z) is judged by the reader; if the lapse marker 0.3 is crossed
  before 600 M, the scan at lmax 32 finds trapped round spheres at 600 M and the flow converges
  (found or reason 7) to an area mass in [0.95, 1.01]: the in-run failure is the default flow from
  r = 1 without a scan. Refuted: no trapped sphere (mesh C forms no horizon on that slice; K1b
  cannot be read on C). If the marker is never crossed: no trapped sphere at either time; refuted by
  a trapped sphere (the in-run finder then missed a horizon).

## 2026-12-02T05:43Z  batch 56: first FM run refused its scan cases (failed run, on record)

Run C-20261202-054027-d9e087b: the five scan cases (A340 g16/g32, B290 g16/g32, B340 g32) stopped at
start-up with "<fastflow> polish_iterations_0 must be at least 0 and below flow_iterations_0 (1)":
flow_iterations_0 = 1 is below the decks' polish_iterations_0 = 100. My error in the driver, not a
code defect. The mesh-C cases (OC) and the ADM dump of the same run go on. The scan part is repeated
as its own registered run (`fm_scan.sh`: flow_iterations_0 = 2, polish_iterations_0 = 0) once the
cores are free; FM.1-FM.5 stand as written at 05:40Z.

## 2026-12-02T05:45Z  batch 56: G3M4-60 (mesh C) closed and read: CQ.1 holds, M4.1 refuted, M4.2 has nothing to read

q0116 + q0123 (run C-20261129-104548-586c485) closed: 211 outputs checksummed (70.2 GB), 0.9433
card-hours over its two jobs. Reader g3a_read.py, run C-20261202-054425-1e35f25, beside G3A-60 (A)
and G3M16-60 (B); fig_g3a.png looked at: mesh C's lapse minimum never falls below its t = 0 value
(0.627) and rises to about 0.69; the central lapse block means rise to +0.067 at 230 M and swing back
to +0.009 at 450 M (an oscillation of period about 450 M), outside the +-0.03 band from 130 M on.
- CQ.1 HOLDS: the continuation read cc.00054 (532.75 M) and reached tlim 600 M in its one segment
  (events.log: job 6001, cycle 9600, STATUS DONE); the reader's series ends at 600 M without a gap.
- M4.1 REFUTED: no found search in 600 (all "mean radius negative"), no marker crossing, nothing
  excised (1e6 particles at 600 M). On M/4 the 0.60 member does not collapse in 600 M.
- M4.2 cannot be read (no horizon on C). K1b's first clause ("the deficit falls from C to A to B")
  cannot be read either; section 6's mesh leg ("f_BH of U on the three meshes converges or each
  difference is at most 0.03") fails: C has no collapse.
Reading [JUDGEMENT]: the M/4 mesh does not hold this core: its lapse rises from the start, as the G1
reservation found for the King family on M/4 ("does not hold the equilibrium within the stability
margin"); with about four cells across H_c the deposit smooths the core's gravity. Mesh C is not an
admissible mesh for the b = 0.1 family; the mesh series is A and B, and no order is claimed from two.

## 2026-12-02T05:48Z  batch 56: prediction FV before the finder on a known horizon at M/16 (finder or mesh, second test)

FM compares my slices with each other; FV asks the finder about a horizon whose answer is known, on a
mesh with an M/16 level, with the settings of my G3 decks. Track D's vacuum unit-mass punctures
V-1L16 (M/16 on +-3 M; D-20261121-203151-37e7b2d, restart v1l16.00006 at 200 M) and V-1L (M/8;
D-20261121-203124-a34cf1f, v1l.00005 at 200 M), read-only, one cycle each on the threaded core-v0.10
processor build (`longruns/scripts/fv_test.sh`): flow = shear, mass_tol 1e-5, polish 100, the start
scan of batch 45, trapped_tol 0.05, 400 iterations; V-1L16 at lmax 8, 16, 32; V-1L at lmax 32.
- FV.1 on V-1L16 the flow converges (found) at lmax 8, 16 and 32; the area mass at lmax 16 lies
  within 2e-3 of 1.0010 (core's FG value on V-1L at (17,16), finder_stop.md section 8). Refuted:
  reason 6 at lmax >= 8, as on mesh B: then the shear flow fails on M/16 data whatever the matter,
  and the mesh-B stall is the finder's ("finder").
- FV.2 on V-1L at lmax 32 the flow converges (found), area mass within 2e-3 of V-1L16's at lmax 32.
If FV.1 holds, the stall on mesh B belongs to the collapsed-cluster slice on M/16 (deposit noise of
the remnant, the surface's distortion), not to the finder on an M/16 level ("mesh/slice").

## 2026-12-02T05:53Z  batch 56: outcomes OC.1, OC.2, FM.4 (run C-20261202-054027-d9e087b, closed: 47 outputs, 5.9 GB)

- OC.1 HOLDS: case a (the in-run finder) at 340 and 600 M on mesh C ends "mean radius negative"
  (reason 4, 2 iterations) as in the run.
- OC.2 HOLDS (branch "the marker is never crossed"): the scan at lmax 32 finds no trapped round sphere
  at 340 or 600 M (reason 8; mean expansion of the 24 spheres from +3.3 at 0.42 M to +0.36 at 4 M,
  e.g. +1.06 at 1.30 M and +0.90 at 1.53 M at 600 M). Mesh C forms no horizon in 600 M.
- FM.4 HOLDS: ADM mass in shells on mesh B at 290 M (adm_shell.json; fig_adm_shell.png looked at:
  flux and psi monopole follow the self-test from R = 100 M out, the 25 M shell departs as on A):
  M_psi = 0.9726, 1.0023, 1.0010, 1.0008 at R = 25, 50, 100, 200 M; flux at 200 M 1.00779 against
  the self-test's 1.00778. Against A's 1.0012 at 100-200 M: within 4e-4. Mesh B lost no energy; the
  mass of its slice equals A's, so a horizon of 0.964 on B leaves 3.6 per cent of M_ADM unaccounted
  either outside the horizon (rest mass outside: 2.6e-5 at the end of G3M16-60, g3a_read) or in the
  reading of the horizon.

## 2026-12-02T05:59Z  batch 56: outcomes FM.1-FM.3, FM.5 (scan run C-20261202-055316-dc12714, closed; reader C-20261202-055741-b74fee2, fig_fm.png looked at)

Fine scan (48 round spheres, 1.1-1.8 M), area mass m0 where the round-sphere mean expansion crosses
zero: A 340 M 0.9771 (lmax 16), 1.0005 (32); B 290 M 0.9429 (16), 0.9643 (32); B 340 M 0.9767 (32).
- FM.1 the sign and the conclusion hold, the band is missed by 1.2e-3: m0(B290) - m0(A340) = -0.0362
  at lmax 32 (predicted -0.015 to -0.035), -0.0342 at lmax 16 (within 0.01 of the lmax-32 value:
  holds). The refutation clause (|difference| < 0.008, "finder") is far from met: the round-sphere
  reading, which uses no flow, puts mesh B's zero-expansion sphere 0.036 below mesh A's. As worded
  FM.1 is REFUTED (outside the band); the reading it was to decide goes to "the slice".
- FM.2 REFUTED as worded, its refutation clause not met: round-sphere areas at equal coordinate
  radius differ between B and A by -0.49 per cent on average over 1.2-1.6 M, at most 0.79 per cent
  (predicted within 0.5; refuted above 1). The 3.6 per cent in m0 is not in the areas at fixed r but
  in where the expansion vanishes: r0 = 1.329 on B against 1.4415 on A (lmax 32).
- FM.3 HOLDS, more closely than predicted: the converged flows end on the round zero on both meshes,
  A 1.000644 (OA.2) against m0 1.0005, B 0.964212 (OB.7) against 0.9643: the flow is not what puts B
  below A.
- FM.5 HOLDS: m0(B, 340) - m0(B, 290) = +0.0124 > 0.005: B's horizon still grows from t_H + 101 to
  t_H + 151 (A at t_H + 107 already reads 1.0005).
Seen in panel (a), not predicted: mesh A's round-sphere expansion against area mass is a smooth
straight line; mesh B's (290 and 340 M, both grids) is ragged on the scale of one M/16 cell, with
wiggles of 0.02-0.05 in the mean expansion and, at lmax 16, several zero crossings. A flow cannot
meet a 1e-5 mass rule on such an expansion field; that is the likely mechanism of the reason-6 stalls
at lmax 8-28 on B [JUDGEMENT; FV tests the finder on a smooth M/16 horizon]. Rest mass not yet
excised at t_H + 100: A 1254 particles (1.3e-3), B 2254 (2.3e-3) (cc.nrpic.hst); whether these, the
excision, or noise of the field at M/16 make the roughness is not decided.
Panel (b): m0 rises with lmax on both meshes as the flow masses did (the lmax dependence sits in
the mean expansion of a round sphere, not in its area: A, r = 1.30 M, area 46.23 vs 46.24, mean
expansion -0.028 vs -0.061 at lmax 16 vs 32), so the grid dependence of the horizon mass is in how
the finder integrates the expansion; for core.
Answer to the open question of HANDOFF item 3, as far as these runs go [JUDGEMENT]: the 0.036 by
which mesh B reads below mesh A at lmax 32 is in the mesh-B slice at t_H + 100 (its horizon still
growing, its expansion field rough at the cell scale), not in the finder's flow; K1b as written fails
on B on that reading. The stalls of the flow on B are a property of the rough field; FV decides
whether a smooth M/16 field lets the same flow converge.

## 2026-12-02T06:14Z  batch 56: G3A-60-s2 (q0133) closed and read: Q60S2 holds

q0133 (run C-20261201-214830-32ec9c4) closed: 216 outputs checksummed, 1.825 card-hours over three
jobs. Reader g3a_read.py, run C-20261202-061318-0c96000, beside seed 1; fig_g3a.png looked at
(seed 2 collapses about 8 M after seed 1; its in-run horizon at lmax 32 rises to 1.000 and stays
flat to 600 M, seed 1's default-grid reading stays at 0.886).
- Q60S2 HOLDS in every clause: marker t_c = 232.70 M (seed 1 224.79; difference 7.9 M < 15);
  first found 242.0 M, H1 met (179 found searches in a row to 598 M, none lost); in-run area mass on
  lmax 32 at t_H + 100 = 1.0004 (within 0.005 of 1), found, no reason 6; largest relative fall after
  the maximum 8.4e-4 (below H1's 1e-3 over the whole run); median residual 0.048. Rest mass excised
  0.9749 at t_H + 50, 0.999997 at the end.
K1b on mesh A, second seed: deficit 1 - M_irr/M_ADM at t_H + 100 = -0.0004 on the in-run grid
(seed 1 offline: -0.0006). F1 on mesh A: the unstable side holds in seeds 1 and 2.

## 2026-12-02T06:15Z  batch 56: outcomes FV.1, FV.2 (run C-20261202-055700-272d9c8, closed; reader C-20261202-061412-8e5f5ae, fig_fv.png looked at)

- FV.1 HOLDS: on Track D's vacuum horizon with an M/16 level (V-1L16, 200 M) the G3 finder settings
  find the horizon at lmax 8, 16 and 32 in 108 iterations each: area mass 0.99888, 0.99983,
  0.99998, residual rms(H) m 5e-9, 3e-10, 2e-10; lmax 16 lies 1.3e-3 from core's 1.0010 (within 2e-3).
- FV.2 HOLDS: V-1L (M/8) at lmax 32 found, 1.00118 (residual 3e-8), 1.2e-3 above V-1L16 at lmax 32.
Reading, with FM [JUDGEMENT on the mechanism, VERIFIED for the numbers]: the finder and its flow work
on M/16 data: on a smooth horizon they converge in about 100 iterations at every grid and the mass
hardly depends on lmax (1.1e-3 from 8 to 32). On the collapsed-cluster slices the residual is
0.04-0.18, eight orders of magnitude above vacuum, the mass climbs with lmax by 0.03-0.09, and on B
the flow does not converge below lmax 32. What separates the two is the slice: the expansion field
of the remnant on the matter slices is rough (FM panel (a)), more so on M/16 at fixed N. So the
answer to the open question: not the finder; the mesh-B slice (rough at its cell scale, horizon still
growing at t_H + 100). The roughness's source (2254 remnant particles, excision of matter on M/16,
or Z4c noise at M/16) is not separated by these runs.

## 2026-12-02T06:16Z  batch 56: G3A-56-s2 (q0134) closed and read: Q56S2 holds; F1 on mesh A for seeds 1 and 2

q0134 (run C-20261201-222241-029f6b3) closed: 220 outputs checksummed, 2.5644 card-hours over four
jobs. Reader g3a_read.py, run C-20261202-061538-07ab5bb, beside seed 1 (G3A-56) and the control
G3A-C; fig_g3a.png looked at (seed 2 follows seed 1: a dip of the central lapse to -0.013 near
170 M, a rise to +0.023 at 490 M and back to +0.013 at 590 M; lapse minimum never below 0.628).
- Q56S2 HOLDS: no found search in 300 (every one "mean radius negative"), no marker crossing
  (alpha_min >= 0.628), 20 M block means of alpha_c - alpha_c(0) in [-0.0127, +0.0227], inside the
  predicted [-0.02, +0.03]; nothing excised.
F1 on mesh A: seeds 1 and 2 both give 0.56 stable and 0.60 collapsed. Seed 3 of 0.60 waits (q0135);
seed 3 of 0.56 is not queued (chain limit). Mesh B: G3M16-56 (q0132) is still running; its status
file shows a found horizon from 268 M (seen for the chain-limit statement, not read with the reader;
judged at its close). Prediction Q56B (stable to 800 M on B) is therefore expected to fail; if it
does, F1 fails on mesh B as written.

## 2026-12-02T06:16Z  session C-sidm lead (batch 56)  commits 31643bd3a..(this entry's commit)  runs C-20261202-054027-d9e087b, -054413-f023ac3, -054425-1e35f25, -054541-6b417a8, -055316-dc12714, -055700-272d9c8, -055741-b74fee2, -061318-0c96000, -061412-8e5f5ae, -061538-07ab5bb (closed: C-20261129-104548-586c485, C-20261201-214830-32ec9c4, C-20261201-222241-029f6b3)

- did: merged main (0059-0066); closed q0123 (G3M4-60), q0133 (G3A-60-s2), q0134 (G3A-56-s2) and read
  them; tests FM (round-sphere scans, ADM in shells on B) and FV (finder on Track D's vacuum
  horizons at M/16 and M/8) with predictions first; mesh-C offline scans; DISK.md with a registered
  disk reading; stage/G3/OPEN.md (lacks with card-hours); acks 5; outbox to core and orch.
- found: M/4 does not collapse the 0.60 member (no horizon, no trapped sphere in 600 M); seed 2 on
  mesh A repeats seed 1's fates (0.56 stable, 0.60 collapsed; horizon 1.0004 on the in-run lmax-32
  grid); the 0.036 by which mesh B reads below A is in the B slice (round-sphere zero equal to the
  flow's surface on both meshes; B's expansion field rough at its cell scale; B's horizon still
  growing), not in the finder, which converges on a vacuum M/16 horizon in 108 iterations.
- changed my mind about: the finder as the likely culprit on mesh B; M/4 as a usable third mesh.
- failed predictions: M4.1 (mesh C collapses), M4.2 (nothing to read), FM.1 (band missed by 1.2e-3;
  its conclusion holds), FM.2 (areas differ by up to 0.79 per cent, not 0.5); Q56B expected to fail
  (q0132 not yet closed). Failed runs: C-20261202-054027-d9e087b's five scan cases refused at
  start-up (flow_iterations below polish_iterations; my error), repeated as C-20261202-055316-dc12714.
- open: q0132 (running, segment 7 pending, job 6053) and q0135 (waiting); F1 on mesh B; K1b failed
  as written; the review's decision on the bracket per mesh.
- card-hours: none started in this session; closed this session 5.33 (0.94 + 1.83 + 2.56); G3 used
  19.48 of 80, reserved 9.83.

## 2026-12-02T09:22Z  batch 60: prediction Q52B before the 0.52 member on mesh B (decision 0069 item 3)

Seen before writing this entry (not predicted): G3M16-60 (q0117, mesh B) marker t_c = 179.96 M
(A: 224.79 M); G3M16-56 (q0132, mesh B, ended at 800 M, being closed now) shows a found horizon from
268 M in its status file (not yet read with the reader). On mesh A the 0.52 member (G3A-52,
C-20261127-150913-51d43ec) held 600 M with block means in [-0.0091, +0.0130] (G3A.2).
Deck `longruns/inputs/G3M16_tmb01_Z0p5200_N1e6_s1_kin.athinput` (make_decks_g3d.py --only-b52 with
the --why text of the batch-46 decks; --check of the five batch-46 decks: same). It differs from
G3M16-56 only in the model (particle file, table of tmb01_Z0p5200, seed run C-20261128-020723-f3d27b8)
and its name (diff read): mesh B (cells of M/16 inside 1.95 M), tlim 800 M, finder ntheta 33, lmax 32
every 2 M, release card build core-v0.10 (the series' build; a comparison never mixes releases).
- Q52B (about 60 per cent [JUDGEMENT]): stable to 800 M on mesh B: no found search, alpha_min > 0.3,
  20 M block means of alpha_c - alpha_c(0) within [-0.04, +0.04]. Reasons: 0.52 lies below the
  binding-energy maximum 0.5404 of the family (a turning-point argument places the onset there in
  the continuum); on B the collapse is later at lower Z (0.60: 180 M, 0.56: about 260 M), and
  t ~ (Z - Z_c)^(-1/2) through those two times gives Z_c near 0.53 [JUDGEMENT, crude: it ignores the
  kick's own amplitude and the same rule fails on A]. Refuted: a found search or alpha_min below 0.3
  before 800 M; then the threshold on B lies below 0.52, the bracket on B is not located, and the
  meshes A (0.56, 0.60) and B (<0.52) do not overlap.
- Q52B.2 if it collapses: marker t_c later than 300 M (later than 0.56 on B). Refuted: t_c < 300 M.
Cost: 0.56 on B ran 83 M per 50-min segment before its collapse (events.log of
C-20261201-175551-8a611f0); a stable member keeps 1e6 particles: about 10 segments, 8.5 card-hours;
requested 10. Chain longer than four card-hours: priority 5, KEEP_RST 3 with every third restart file
number 0 to 90 named (about 30 M apart at a 10 M cadence plus one file per wall-clock stop), so that
offline scans and horizon searches can be made at any time to within 30 M after the run (about 43 GB
kept instead of about 112 GB).

## 2026-12-02T09:25Z  batch 60: prediction WD before the dry test of the two chain wrappers (decision 0070 item 3)

longruns/scripts/continue_chain.sh and longruns/seq/qitem.sh now pass KEEP_RST and KEEP_RST_LIST
on (from chain/config.sh, else from the manifest's resources). wrapper_drytest.sh builds three fake
chains (run ids of 2099; nothing in Slurm, no real run touched) and runs both wrappers with --dry-run.
- WD: all six cases hold: K1 (config.sh KEEP_RST=3 with a list) passes 3 and the list; K2 (config.sh
  without, manifest 4 and "0,5") passes 4 and "0,5"; K3 (neither) passes nothing. Refuted: any case
  that drops a retention given, or adds one where none was given (the wrapper then either keeps every
  file of a thinned chain or thins a chain that was to keep all).

## 2026-12-02T09:25Z  batch 60: outcome WD; predictions OF56B and AD56B before the offline readings of q0132

- WD HOLDS (run C-20261202-092457-ef73e7d, closed, 28 outputs): six of six. continue_chain.sh passes
  KEEP_RST=3 with the list from config.sh, KEEP_RST=4 "0,5" from the manifest when config.sh has
  none, nothing when neither has it; qitem.sh (resume) the same three. Both start
  scripts/submit_chain.sh with the variables in its environment, so the restarted chain writes them
  into chain/config.sh again. No figure: the test has no quantity, only command lines (printed in
  the run's log).

q0132 (G3M16-56, mesh B, run C-20261201-175551-8a611f0) is being closed; its status file showed a
found horizon from 268 M (seen at batch 56, not read). After the reader (g3a_read.py, Q56B), two
processor readings of the restart file cc.00040.rst (370.000 M, about t_H + 100), threaded
core-v0.10 build as in batches 46 and 56:
- OF56B (offline_grid.sh, scan of batch 45, trapped_tol 0.05, grids lmax 32 and 36): the flow ends
  found or reason 7 at both grids; area mass at lmax 32 within 0.005 of the in-run lmax-32 mass of
  the search nearest 370 M; |m(36) - m(32)| < 0.005; the mass lies in [0.95, 1.0] (mesh B reads
  below mesh A, as for 0.60 on B at t_H + 100: 0.964) [JUDGEMENT]. Refuted: reason 6 at lmax 32 or
  36, or a mass outside [0.93, 1.01].
- AD56B (adm_dump.sh + adm_shell.py at 370 M): M_psi at R = 100 and 200 M within 2e-3 of 1.0012
  (mesh A's outer value; B for 0.60 read 1.0010 and 1.0008). Refuted: below 0.995 (mesh B lost
  energy in this member).

## 2026-12-02T09:39Z  batch 60: decision 0069 item 3, the question put to the track (G2's King bracket) and the candidates for the mesh dependence

### Was the bracket signed at G2 for the King family (b = 1) checked on M/16? Yes, on two meshes.

[VERIFIED from stage/G2/EVIDENCE.md lines 20-27 and JOURNAL 2026-11-27 (nseries.py runs
C-20261127-084538-8e98060, -084417-79c0e4d)] The bracket (0.324, 0.344) was measured on M/8 (N = 1e5:
A344s1i C-20261122-220118-ab099ac collapses 229.79 M, A324s1i C-20261123-221955-a773578 holds 600 M;
N = 1e6: N6b344 C-20261125-224959-d1d4494 collapses 252.31 M, N6b324 C-20261126-020831-fabf2d7 holds;
shift_eta 1: N6b344e1 252.41 M, N6b324e1 holds) AND on M/16 (N = 1e6: A16b344
C-20261126-043714-8ea1c35 collapses 217.97 M, A16b324 C-20261126-121449-1d37e77 holds 600 M, smallest
lapse 0.651, block means in [-0.0171, +0.0107]). The M/16 decks have the geometry of mesh B (level 8,
|x| < 1.95 M; deck A16N_y0p32400_N1e6_s1_kin lines 62-65 against G3M16 lines 64-67). Two successive
meshes give the same bracket, which is the condition decision 0069 item 3 sets for b = 0.1.
What the b = 0.1 finding does to it [JUDGEMENT]: it does not refute it, and no new run is owed by the
rule. It sharpens two reservations G2 already carries: (i) "holds 600 M" is stability to 600 M, not
stability: on M/16 the unstable King member collapses 13.6 per cent earlier than on M/8, the same
direction as b = 0.1 (0.60: 179.96 M on B against 224.79 M on A); (ii) a converged location inside
(0.324, 0.344) is not claimed (G2 GATE_REVIEW already says "the note's 'converged location'
overstates"). Why the King bracket can hold where b = 0.1's moves: the core scale H_c =
(v1^2/(4 pi rho_0))^(1/2) from the tables (p_c/n_c, n_c; models' json files) is 1.456 M (King 0.324)
and 1.418 M (0.344) against 1.144 (b = 0.1, 0.52), 1.087 (0.56), 1.035 (0.60): cells across H_c on
M/4, M/8, M/16 are 5.8, 11.6, 23.3 for King 0.324 and 4.3, 8.7, 17.4 for b = 0.1 0.56. King's M/8 lies
between b = 0.1's M/8 and M/16. Both King brackets contain King's turning point (0.334); b = 0.1's
bracket moves toward its turning point (0.5404) from above as the cell halves (M/4: above 0.60; M/8:
(0.56, 0.60); M/16: below 0.56 if q0132 confirms) [JUDGEMENT; a pattern, not a cause]. The cheapest
run that would test King on a finer mesh is M/32 (the 0.324 member to 600 M; at about four times the
6.38 card-hours of A16b324, about 25 card-hours): not entered (not owed by the rule, beyond this
batch's chain limit, and the G3 allotment is for b = 0.1).

### Why the threshold moves with the mesh: candidates, none named a cause, and the cheapest refuting test of each

(a) Central resolution of the core against its scale: 4.3, 8.7, 17.4 cells across H_c (0.56) on C, A,
    B. A coarse deposit plus the binomial filter (nfilter 4, compensated) softens the core's gravity,
    which stabilises; the threshold then falls toward the continuum value as cells shrink. Cheapest
    test (processors, minutes): one cycle of the 0.56 deck on A and on B from t = 0 with a dump of the
    deposited density and the Hamiltonian constraint; compare the central deposited rho_0 with the
    table's n_c. Refuted if A and B agree with each other within 0.5 per cent in the central 1 M (then
    the initial core is not under-resolved on A in its source). A card test that could refute it as
    the cause of the fate: 0.56 on mesh A with the filter passes halved (nfilter 2), 600 M, about 2.6
    card-hours: refuted if it stays stable.
(b) The deposit of capped clouds on the root level (decision 0064 item 5): it does not act in these
    decks [VERIFIED, deck lines 106-110 of G3M16_tmb01_Z0p5200_N1e6_s1_kin: deposit_adaptive = false,
    deposit_max_level = 31, deposit_min_level = 6: every cloud is deposited on its own leaf level, never
    capped to the root]. What remains of it is the level faces inside the matter: |x| = 1.95 M on B
    (about 1.8 H_c) and 3.9 M on A, crossed by particles with clouds of two sizes and no deposit_comp_c.
    Cheapest test: the same one-cycle dumps as (a); refuted if the deposited density shows no step at
    the faces above 0.5 per cent of its local value against the table's smooth profile.
(c) The gauge (1+log, Gamma driver with shift_eta 2): the same on every mesh; the King gauge leg
    changed the central lapse by 1.4e-5 (C-20261127-084417-79c0e4d). Cheapest test: 0.56 on mesh B with
    shift_eta 1.0 to 320 M (about 3 card-hours; the 0.56 member found its horizon at 268 M): refuted if
    the first found search lies within 10 M of the base run's.
(d) The constraint residual and the particle noise per cell: at N = 1e6 the 0.56 core holds about
    6.6e3 particles per M^3 at the centre (N n_c / M0), i.e. about 100, 13 and 1.6 particles per central
    cell on C, A, B; the H floor on M/16 is 6.4 times that on M/8 at fixed N (G2, B20.1). More noise
    per cell is an extra perturbation that can push a marginal member over. Cheapest test: 0.56 on
    mesh A at N = 1.25e5 (B's particles per central cell on A's mesh), 600 M, about 1.5 card-hours
    [estimate]: if it collapses, noise per cell suffices; refuted as sufficient if it holds 600 M.
    Against it already: King on M/16 has about 1 particle per central cell and kept its bracket.
None of these runs is entered in this batch (two chains of this owner in Slurm and the queue:
q0135, q0155). Order I propose: (a)+(b) on processors first (no card), then (d), then (c).

## 2026-12-02T09:40Z  batch 60: G3M16-56 (q0132) read: Q56B REFUTED, F1 fails on mesh B; the bracket per mesh

Run C-20261201-175551-8a611f0: the chain ended DONE at tlim 800 M (2026-12-01 22:56, events.log, seven
segments). Its close (`nrpic-run finish`, checksums of about 106 GB) was started at 09:20Z and runs at
about 25-40 MB/s under the machine's I/O load; I read the run with the registered reader before the
close ended (deviation from "close before you analyse", taken because the chain's outputs have been
final for ten hours; the close is checked at the end of this session). Reader C-20261202-093943-a7d61a7
(g3a_read.py over G3M4-60, G3A-52, G3A-56, G3A-60, G3M16-60, G3M16-56); fig_g3a.png looked at: on B the
0.56 member's lapse minimum falls through 0.3 near 259 M, 79 M after B's 0.60 and 34 M after A's 0.60;
its central-lapse block means fall from the first blocks on, as B's 0.60 does (panel b); its in-run
horizon (lmax 32) rises to 0.96-0.98 (panel c). Panel (d) draws the fates on the binding-energy curve
but A's and B's markers at 0.56 and 0.60 overlap (cosmetic: the mesh is not separable there).
- Q56B REFUTED: the 0.56 member collapses on mesh B: lapse marker t_c = 258.89 M, first found search
  t_H = 268.0 M (t_H - t_c = 9.1 M, as 9.0 for B's 0.60 and 8.2 for A's 0.60), H1 met (five found in a
  row from t_H; 224 found of 400 searches, the longest run 98; 42 later searches end on the iteration
  limit, as on B's 0.60); smallest lapse minimum 0.008; rest mass excised 0.9798 at t_H + 50,
  0.99999 at the end. In-run area mass (lmax 32): 0.6460 at t_H, 0.9561 at t_H + 50, 0.9642 at
  t_H + 100, largest 0.9804 at 610 M, 0.9756 at the last search (798 M); residual rms(H) m median 0.061.
  My refutation clause is met: "H1 before 800 M ... then F1 fails on mesh B: the bracket is not
  located on B".
- F1 (SCOPE_G3 section 5) FAILS on mesh B as written: the 0.56 member holds 600 M on mesh A (seeds 1
  and 2) and collapses on mesh B (seed 1). Decision 0069 item 3 already reads it so.

The bracket per mesh (b = 0.1, kicked 1 per cent inward, N = 1e6, seed 1 unless named; "stable" =
no found search and no lapse-marker crossing to tlim). Card builds as the manifests record them:
core-v0.8 (A seed 1: 0.52, 0.56, 0.60), core-v0.9 (C 0.60; B 0.60), core-v0.10 (A seed 2; B 0.56;
q0155). The table therefore spans three releases. For these decks (refined mesh, no deposit_comp_c,
no deposit_fine_shape, no deposit_adaptive) the changelog says v0.9 keeps the bytes of v0.8 and
v0.10 those of v0.9, except that v0.10 removes a particle whose Lorentz factor is not finite (inside
a collapsed centre) [VERIFIED for the text: tracks/core/CHANGELOG.md lines 224-230, 289-296, 366-367;
card runs are not byte-reproducible in any case]. Seed 2 on A (v0.10) repeats seed 1's fates (v0.8).

| Mesh (cells across H_c of 0.56) | 0.52 | 0.56 | 0.60 | Bracket |
|---|---|---|---|---|
| C, M/4 (4.3) | - | - | stable to 600 M (C-20261129-104548-586c485) | threshold above 0.60 (one member: a lower bound only) |
| A, M/8 (8.7) | stable to 600 M (C-20261128-150913-51d43ec) | stable to 600 M, seeds 1, 2 (C-20261128-140309-671b7ff, C-20261201-222241-029f6b3) | collapses, t_c 224.79 / 232.70 M, seeds 1, 2 (C-20261128-155317-6cf328f, C-20261201-214830-32ec9c4) | (0.56, 0.60) |
| B, M/16 (17.4) | waiting (q0155, prediction Q52B) | collapses, t_c 258.89 M (C-20261201-175551-8a611f0) | collapses, t_c 179.96 M (C-20261129-140759-a5946b3) | below 0.56 (upper bound only until q0155) |

Readers: C-20261202-093943-a7d61a7 (this session, all six members), -061538-07ab5bb and -061318-0c96000
(seed 2). No two successive meshes overlap: C says above 0.60, A says (0.56, 0.60), B says below 0.56.
The threshold falls with each halving of the cell by at least 0.04 in Z(0) between A and B
[VERIFIED for the fates; JUDGEMENT that this is a trend]. The binding-energy maximum of the family,
0.5404 (F3), lies below A's bracket and is consistent with B's upper bound. No G3 statistic that
depends on the threshold's location is stated (decision 0069 item 3).

## 2026-12-02T09:49Z  batch 60: outcomes OF56B (refuted as worded) and AD56B (holds)

Offline run C-20261202-094001-9a8f1af (closed, 32 outputs, 5.4 GB), reader C-20261202-094940-d68edb1;
fig_of56b.png looked at: the in-run area mass (lmax 32) of G3M16-56 rises to about 0.97 by 340 M,
jumps to 0.98 near 380 M, drifts down to 0.96 by 580 M with most not-found searches between 440 and
580 M, jumps back to 0.98 near 585 M and drifts to 0.976 at 798 M (seen, not predicted: jumps of
0.015 between neighbouring searches, the flow landing on different surfaces of a ragged expansion
field, as FM found on B's 0.60 member).
- OF56B REFUTED as worded: at lmax 32 the flow ends with reason 6 (iteration limit) in case a and in
  the scan case, as the in-run search at 370 M did (its found neighbours are at 366 and 368 M); my
  refutation clause "reason 6 at lmax 32 or 36" is met. Its mass clauses hold: lmax 32 area mass
  0.963776 offline, equal to the in-run 0.963776 at 370 M to 1e-10 (case a reproduces the run);
  lmax 36 0.967394 (reason 7: the surface is not trapped within trapped_tol 0.05; residual rms(H) m
  0.0573 against 0.0594 at lmax 32); |m(36) - m(32)| = 0.0036 < 0.005; both in [0.95, 1.0].
- AD56B HOLDS: ADM monopole of psi at 370 M 1.00086 (R = 100 M) and 1.00095 (200 M) against A's
  1.0012 (within 3.5e-4); flux at 200 M 1.00783 against the self-test's 1.00778 (fig_adm_shell.png
  looked at; tick labels overlap, cosmetic).
Reading [JUDGEMENT]: as for B's 0.60 member, the horizon on mesh B reads 2-4 per cent below the ADM
mass of its slice and the flow does not settle; by scope 0b/0d M_irr enters no G3 number. The fate
(collapse) rests on H1 and the lapse marker, which do not depend on the flow's convergence.

## 2026-12-02T09:51Z  batch 60: predictions CT.a and CT.b before the first processor cause test (deposited source at t = 0 on A and B)

Test CT (candidates (a) and (b) of 09:39Z), no card: continue the t = 0 restart files of the 0.56 member
on mesh A (G3A-56, C-20261128-140309-671b7ff, cc.00000.rst) and on mesh B (G3M16-56, q0132,
C-20261201-175551-8a611f0, cc.00000.rst) for one cycle with a double-precision dump of tmunu and the
constraints (threaded core-v0.10 processor build). Both decks read the same particle file
(C-20261128-020724-14139b1, seed 1), so the particle noise is common and the ratio B/A isolates the
deposit kernel, the filter and the level faces. Reader `ct_read.py`: E = tmunu_E averaged over cube
shells |x|_inf in [s, s + 0.0625] and over balls r < R; ratio A/B; figure.
- CT.a (candidate (a)): the deposited energy density in r < 1 M on A is lower than on B by 1 to 5 per
  cent (8.7 against 17.4 cells across H_c; the compensated binomial filter removes the widening to
  second order only) [JUDGEMENT, about 60 per cent]. Refuted: |E_A/E_B - 1| < 1 per cent in r < 1 M
  (then the source on A is not softer at t = 0 and (a) must act through the evolution, if at all).
- CT.b (candidate (b)): no step above 1 per cent in E_B/E_A across the cube face |x|_inf = 1.95 M,
  nor in E_A/E_B across 3.9 M (difference of the means over 0.25 M on each side) [JUDGEMENT, about 50
  per cent]. Refuted: a step of 1 per cent or more at a face (then the level face deposits a
  discontinuous source inside the matter).
- CT.c (reading): the Hamiltonian constraint con_H at t = 0 in r < 1 M is larger on B than on A
  (deposit noise rises with refinement at fixed N; G2 B20.1 saw 6.4 times in the H floor). Either
  ratio is recorded.

## 2026-12-02T09:52Z  batch 60: CT first start stopped (failed run, on record): started above the load limit

Run C-20261202-095135-1ff302f (ct_test.sh, two cases of three threads) was started at a one-minute
load of 137 without looking at `uptime` first (CLAUDE.md: above 110 use 2 cores). Stopped after 13 s
(`nrpic-run stop`, the two athena processes killed by their numeric ids), closed as stopped; no output
read. My error. CT is repeated with one thread per case (two cores); predictions CT.a-CT.c stand.

## 2026-12-02T10:01Z  batch 60: outcomes CT.a (refuted), CT.b (holds), CT.c (read): the source at t = 0 is the same on A and B; |H| is not

Run C-20261202-095208-d06a14f (two cores; closed, 21 outputs, 3.6 GB, including the restart file each
case writes at its end), reader C-20261202-100050-d832c84; fig_ct.png looked at. A first reading
(C-20261202-100004-4b11acb) binned cube shells of 0.0625 M, half of A's cell: it compared A cells and
B cells at different |x|_inf and showed a spurious E_B/E_A of 0.96-0.98 inside 2 M with a "step" of
1.7 per cent at the face (my binning, seen in its figure: A's curve broken into isolated points);
superseded by the second reading with bins aligned to A's cells (0.125 M), which is the one judged.
- CT.a REFUTED: E_A/E_B in cubes |x|_inf < 0.25, 0.5, 1, 2, 4 M = 0.9923, 1.0002, 0.9987, 1.0002,
  1.0001; within 1 per cent everywhere (shell ratios within +-0.5 per cent inside 2 M, +1 per cent in
  the innermost shell, exactly 1 outside 2 M; fig panel b). The deposited source of the initial
  slice is the same on A and B: candidate (a) does not act through the initial deposited density;
  if it acts, it acts through the evolution (field resolution of the metric, later deposits).
- CT.b HOLDS: across the face near 2 M the shell ratio moves by +0.23 per cent; across 3.9 M by
  -0.002 per cent. No step of 1 per cent at either face at t = 0. Candidate (b) is weakened for the
  initial slice; a face effect that grows with time is not tested.
- CT.c (reading): mean |con_H| in cubes |x|_inf < 0.25, 0.5, 1, 2 M is 2.38, 2.51, 3.06, 2.78 times
  larger on B than on A (1.49 inside 4 M), and equal outside the M/16 region (panel c). The ratio is
  close to sqrt(8) = 2.83, the factor in shot noise per cell for eight times fewer particles per
  cell [JUDGEMENT]: at t = 0 the constraint residual on B is deposit noise at the cell scale, while
  the cell-averaged source agrees with A. This is consistent with candidate (d) (more noise per
  cell on B) and is not a cause: whether that noise moves the threshold needs the card test (d).

## 2026-12-02T10:05Z  session C-sidm lead (batch 60)  commits c7ee1d607..(this entry's commit)  runs C-20261202-092457-ef73e7d, -093943-a7d61a7, -094001-9a8f1af, -094102-2339b69, -094114-cdcc86a, -094940-d68edb1, -095135-1ff302f (stopped), -095208-d06a14f, -100004-4b11acb (superseded), -100050-d832c84 (closed: C-20261201-175551-8a611f0)

- did: merged main (0069-0071); entered q0155 G3M16-52 first (0.52 on mesh B, prio 5, keep-rst 3 with
  every third file named; prediction Q52B); closed q0132 (5.3544 card-hours, 296 outputs, 113 GB)
  and read it with the five other b = 0.1 members; offline finder (lmax 32, 36) and ADM in shells at
  370 M; answered 0069 item 3 (G2's King bracket on M/8 and M/16; candidates (a)-(d) with tests);
  first cause test CT on processors; wrappers pass KEEP_RST on (dry test); DISK.md; scope 0e, OPEN,
  review 24, RISKS 36-38; acks 4; outbox to orch (two requests).
- found: 0.56 collapses on M/16 (t_c 258.89 M, t_H 268.0 M): brackets C above 0.60, A (0.56, 0.60),
  B below 0.56, no overlap; the initial deposited source is the same on A and B to 1 per cent, no
  step at level faces at t = 0, |H| on B about sqrt(8) times A's; B's horizon reads 0.964-0.98 of
  its ADM mass (1.0009) and the flow does not settle (as for B's 0.60); the King bracket of G2 holds on
  two meshes.
- changed my mind about: (a) as a source-level effect at t = 0 (refuted); whether the mesh dependence
  could threaten G2's signed bracket (it was measured on two meshes and stands).
- failed predictions: Q56B (0.56 stable on B), OF56B as worded (reason 6 at lmax 32), CT.a (A's source
  softer by 1-5 per cent). Failed or stopped runs: C-20261202-095135-1ff302f stopped (started above
  the load limit, my error); C-20261202-100004-4b11acb superseded (bins at half of A's cell, my error).
  Deviation on record: q0132 was read before its close finished (chain DONE ten hours earlier; the
  close ended 10:04Z, completed). Journal times were written ahead of `date -u` three times and
  corrected in the following commits.
- open: q0155 (waiting), q0135 (running, job 6062); the orchestrator's ruling on what G3 delivers with
  disjoint brackets and on test (d); cause tests through the evolution.
- card-hours: none started this session; closed this session 5.3544 (q0132); G3 used 24.83 of 80,
  reserved 3.93 (q0135), q0155 requests 10 at dispatch.

## 2026-12-02T12:25Z  batch 63: predictions QD (test (d) of decision 0072 item 3) and SM3 (its smoke test)

Particle file: run C-20261202-122420-072e792 (make_ic_seeds.py --maker models --N 125000, seed 1;
the sampler reports 42.2 particles per M/4 cell, so 5.3 per M/8 cell, which is what mesh B has per
M/16 cell at N = 1e6). Deck `longruns/inputs/G3A_tmb01_Z0p5600_N125k_s1_kin.athinput`
(make_decks_g3e.py): the deck of G3A-56 seed 2 (mesh A, finder ntheta 33, lmax 32 every 2 M, tlim
600 M) with only the particle file, its table, rng_seed and the problem line changed. Release card
build core-v0.10 (as q0134 and q0155). Seen before writing (not predicted): on A at N = 1e6 the 0.56
member is stable to 600 M in seeds 1 and 2 (central-lapse block means in [-0.013, +0.023], alpha_min
>= 0.628); on B at N = 1e6 it collapses (t_c 258.89 M); at t = 0 the deposited source agrees on A and
B to 1 per cent while |H| on B is 2.4-3.1 times A's (CT, 10:01Z).
- SM3 (smoke test, threaded processor build core-v0.10, three cycles, finder every cycle): the deck
  loads 125000 particles, three cycles run (dt M/32), every search ends "mean radius negative".
  Refuted: a parse error, a missing file, a count other than 125000.
- QD (card): the 0.56 member on mesh A with N = 125000 stays stable to 600 M: no found search, no
  lapse-marker crossing (alpha_min > 0.3), central-lapse 20 M block means within +-0.05 [JUDGEMENT,
  about 55 per cent: the threshold moves toward the binding-energy maximum 0.5404 as the cell
  halves, which reads as the field resolution of the central metric (candidate (a) through the
  evolution) more than as noise; the block-mean band is widened from N = 1e6's because the noise per
  cell is sqrt(8) times larger]. Refuted: a found horizon (H1) or a marker crossing before 600 M; then
  decision 0072 item 3 reads it: the threshold's movement is a matter of particles per cell, the remedy
  more particles on the finer mesh. QD.2 if it collapses: t_c later than B's 258.89 M (the mesh field
  on A is still coarser) [JUDGEMENT, 60 per cent].
- Cost 1.2-2.5 card-hours (q0134 at N = 1e6 took 2.56; the particle work falls by 8, the mesh work
  does not), so under four card-hours: priority 2 as decision 0072 item 3 says, no retention
  (restart files 1.11 GB of mesh plus 9.5 MB of particles each, about 67 GB for 60 files, below the
  0.3 TB bound; the cause tests at 50-150 M may read them).

## 2026-12-02T12:32Z  batch 63: G3A-60-s3 (q0135) closed and read: Q60S3 holds; F1's unstable side on mesh A in three seeds

q0135 (run C-20261202-062548-73b597c) closed at 12:29Z: 216 outputs checksummed (74.0 GB), 1.8192
card-hours over three jobs (chain DONE at tlim 600 M, events.log). Reader g3a_read.py, run
C-20261202-123031-9ed870f, beside seeds 1 and 2 of 0.60 and the 0.56 members on A (seeds 1, 2) and B;
fig_g3a.png looked at (seed 3 falls through the marker first, 3.5 M before seed 1; its in-run horizon
on ntheta 33, lmax 32 rises to 1.000 and stays flat to 598 M, on top of seed 2's curve).
- Q60S3 HOLDS in every clause: lapse marker t_c = 221.31 M (seed 1 224.79; |difference| 3.48 M < 15);
  first found search t_H = 230.0 M (t_H - t_c = 8.69 M), H1 met: 185 found searches in a row to 598 M,
  none lost; finder status columns 3 and 4: found = 1, reason 0 from 230 M on, every earlier search
  "mean radius negative" (115); in-run area mass at t_H + 100 (330 M) 1.00032 (within 0.005 of 1),
  found, not reason 6; largest relative fall after the maximum 7.7e-4 (maximum 1.00126 at 372 M);
  residual rms(H) m median 0.048 (16 per cent of searches above 0.05; the deck sets no trapped_tol, so
  the status file has 15 columns and no column 16); rest mass excised 0.9736 at t_H + 50, 0.999999 at
  the end (one particle left).
- Three seeds of 0.60 on A: t_c = 221.31, 224.79, 232.70 M (spread 11.4 M), t_H = 230, 233, 242 M;
  in-run horizon at t_H + 100: seeds 2 and 3 on lmax 32: 1.0004, 1.0003 (seed 1 ran the default grid,
  0.886; offline lmax 32: JOURNAL 2026-12-01). F1's unstable side on mesh A holds in three seeds; its
  stable side in two (0.56 seeds 1, 2; seed 3 of 0.56 not run). The bracket on A stays (0.56, 0.60);
  q0135 does not move it.

## 2026-12-02T12:32Z  batch 63: predictions OF60S3 (offline horizon at 330 M) and MR (core's record of the mass on spheres against my shells)

Script longruns/scripts/mr63.sh (one registered processor run, six cores). Seen before writing:
the in-run search at 330 M (ntheta 33, lmax 32) gives 1.000315, residual median 0.048; core found
on G3A-60 seed 1 at 340 M (core-20261202-100149-059158f) that the round-sphere zero moves from 1.0005
(ntheta 33) to 1.0070 (ntheta 65); my ADM shells on A (0.60 seed 1, 340 M) read 1.0012, on B 1.0009.
- OF60S3.1: case a reproduces the in-run status row at 330 M (1.000315) to 1e-8. Refuted: a larger
  difference (then the offline route does not repeat the run).
- OF60S3.2: g32 (ntheta 33, lmax 32, start scan, trapped_tol 0.05) is found and trapped (column 16
  below 0.05 or reason 0) with area mass within 1e-3 of case a [JUDGEMENT, 70 per cent]. Refuted:
  reason 6 or 7, or a mass more than 1e-3 from case a.
- OF60S3.3: g32n65 (ntheta 65, lmax 32): the flow's surface is a horizon, not a round sphere, so the
  quadrature moves its area mass by less than the 6.5e-3 core saw for the round sphere: |m(65) -
  m(33)| < 2e-3, and m(65) does not exceed the ADM mass in shells at the same time by more than 1e-3
  [JUDGEMENT, 60 per cent]. Refuted: |m(65) - m(33)| >= 2e-3 (then the horizon mass of this family
  carries the quadrature error decision 0072 names, and every G3 mass is quoted at ntheta 65).
- MR.0 (t = 0, the table's initial slice, conformally flat): core's M_psi = 1 within 1e-6 at r = 25,
  50, 100, 200 (outside the matter; core read 0.99999999 on the 0.56 deck); M_adm = (1 + 1/2r)^3
  within 1e-5; m_out = 0 at r >= 25. My shells: M_psi within 2e-4 of 1, M_ADM within 2e-3 of the
  record (the shell average of a 1/r^3 tail; the self-test shows 1.0774 against 1.0612 at R = 25).
  Refuted: core's M_psi off 1 by more than 1e-5 at r >= 25, or the record and my shells' M_psi
  differing by more than 3e-4.
- MR.1 (t = 330 M, after the collapse, 1+log and Gamma-driver slice): record and shells differ in
  definition (flux of psi against the monopole of psi), equal for psi = 1 + M/2r only; prediction:
  their M_psi agree within 2e-3 at r = 100 and 200, and both lie within 2e-3 of the t = 0 value 1;
  M_adm(200) = 1.0075 +- 0.002. At r = 25 a gauge term of up to 3 per cent (my B shell at 370 M read
  0.9706 at R = 25). Refuted: |M_psi(record) - M_psi(shell)| > 2e-3 at r = 100 or 200.
- MR.2 (through the collapse, 0 to 330 M): M_psi at r = 100 and 200 stays within 2e-3 of 1 at every
  sample (the gauge pulse of the collapse, which leaves the centre near t_c and moves outward at
  about sqrt(2), passes r = 25 near 240 M and r = 50 near 260 M: there M_psi may depart by up to 5e-2
  during the passage) [JUDGEMENT, 50 per cent on the timing]; m_out(5) falls from its t = 0 value
  toward 0 as the matter falls in, m_out(10) likewise, both 0 at 330 M (one particle left).
  Refuted: M_psi(100) or M_psi(200) departing from 1 by more than 2e-3 at any sample (then the record
  cannot stand in for the ADM mass at those radii on these slices), or m_out not monotone.

## 2026-12-02T12:48Z  batch 63: outcomes OF60S3 (two hold, one refuted) and MR (MR.0 holds, MR.1 and MR.2 refuted as worded)

Run C-20261202-123238-6ec5877 (mr63.sh, six cores, closed: 86 outputs, 14.5 GB, of which 12 restart
files written at the cases' ends), reader C-20261202-124746-a7801f4 (mr_read.py); fig_mr.png looked at
((a) record and shells on top of each other at t = 0 and apart at 330 M; (b) the gauge pulse crossing
r = 25 near 240 M and r = 50 near 260 M; (c) m_out falling monotonically; (d) ntheta 65 alone, 6e-3
above the others). Core's record (branch core/tracks-acf, serial build) continues the core-v0.10 card
restart files of q0135 without complaint (the new keys "added on restart", one line each).
- OF60S3.1 HOLDS: case a at 330 M: area mass 1.000315245309 against the in-run 1.000315246184
  (8.8e-10).
- OF60S3.2 HOLDS: g32 (ntheta 33, lmax 32, scan, trapped_tol 0.05): found, reason 0, 107 iterations,
  the same area mass as case a (1.0003152453), column 16 (rms(H) m) = 0.0455, 14 trapped round
  spheres in the scan, start radius 1.432.
- OF60S3.3 REFUTED: g32n65 (ntheta 65, lmax 32): not found, reason 7 ("mass rule met, surface not
  trapped to trapped_tol"), 400 iterations, column 16 = 0.0734, area mass 1.006594, mean radius 1.451
  against 1.431: |m(65) - m(33)| = 6.28e-3 (bound 2e-3); it lies 5.8e-3 above my shell M_psi(200) at
  330 M (1.00083) and 6.6e-3 above the record's M_adm(200)/(1 + 1/400)^3 = 1.00004. Core's round-sphere
  numbers on seed 1 (1.0005 to 1.0070 from 33 to 65 points) are reproduced on seed 3 by the flow's
  surface. My refutation clause said "every G3 mass is then quoted at ntheta 65"; I do not apply it as
  written [JUDGEMENT]: the ntheta-65 surface is not trapped to 0.05 and its area mass exceeds the ADM
  mass of the slice, which an apparent horizon cannot (Penrose inequality), so it is not a horizon
  mass. What the track does instead: a horizon mass of this family is quoted as "1.0003 (ntheta 33,
  lmax 32, trapped to 0.046) and 1.0066 (ntheta 65, not trapped to 0.05)" beside the ADM mass of the
  slice, as decision 0072 item 3 asks, and enters no G3 number (scope 0b, 0d).
- MR.0 HOLDS (t = M/32, the table's slice): record M_psi = 1 - 1.4e-8 at r = 25, 50, 100, 200 (bound
  1e-6); M_adm = (1 + 1/2r)^3 within 1.5e-8; m_out = 0 at r >= 25, 0.0398 at r = 10, 0.248 at r = 5.
  My shells: M_psi 1 within 1e-11 (so record minus shells -1.4e-8 to -1.5e-8, bound 3e-4); my flux
  shells read 2.7e-4 (r = 200) to 7.8e-4 (r = 25) above the record, the bias of the shell average of
  the 1/r^3 tail that the self-test shows; it is that estimator, through its M_inf of 1.00016, that
  read "1 to 2e-4 off" in batch 46 (AD.1), not the conformal-factor one.
- MR.1 REFUTED as worded: at 330 M record minus shells in M_psi is +2.07e-3 at r = 100 and +3.76e-3
  at r = 200 (bound 2e-3); -0.127 at 25 and +9.1e-3 at 50 (gauge, as predicted for 25). The two are
  different integrals of psi (flux against monopole), equal only for psi = 1 + M/2r; on this slice
  psi is not of that form even at 200 M. The record's M_adm(200) = 1.00756 (predicted 1.0075 +- 0.002:
  holds), within 4e-5 of (1 + 1/400)^3; my flux shell 1.00783 (the same 2.7e-4 bias as at t = 0).
- MR.2 REFUTED as worded: record M_psi at r = 100: 1.00078, 1.0012, 1.0012, 1.0017, 1.0032, 1.0025 at
  200, 220, 230, 240, 260, 330 M; at r = 200: 0.99863, 1.0009, 0.99996, 1.0004, 1.0003, 1.0046: both
  leave the 2e-3 band (by 260 M at 100, by 330 M at 200). The timing part held: the pulse crosses
  r = 25 near 240 M (+1.1e-2) and r = 50 near 260 M (+4.5e-2), within "up to 5e-2". m_out falls
  monotonically: r = 5: 0.248, 0.163, 0.117, 0.088, 0.062, 0.027, 4.7e-4; r = 10: 0.040 to 0 by 330 M.
  The record's M_adm(200) over the same samples: 1.00752 (t = 0), 1.00622, 1.00816, 1.00731, 1.00746,
  1.00747, 1.00756: it departs from (1 + 1/400)^3 by -1.3e-3 at 200 M and +6.4e-4 at 220 M (a pulse
  passing r = 200; the Gamma-driver shift mode moves at about 1, so its front from t = 0 reaches 200 M
  near t = 200 [JUDGEMENT, not tested]) and stays within 1.1e-4 of it from 230 to 330 M.
Reading for scope review item S9 (B1(c), the drift of the system's energy) [JUDGEMENT]: at finite
radius on these slices M_psi is not a usable energy (it drifts by 5e-3 at 200 M with no physical
cause: no radiation of that size in a spherical collapse), while M_adm(200) / (1 + M/400)^3 holds to
1e-4 outside the passage of a gauge front. B1(c) can therefore be evaluated from the record as the
difference, collisional minus collisionless twin, of M_adm at r = 200 sampled every 1 M, with the
windows of a gauge front's passage (near t = r) left out; whether M_adm at 200 M holds the mass through
a collapse with a known answer is what core's Oppenheimer-Snyder entry with the record (decision
0073 item 3) must show first. Request to core in outbox (this session).

## 2026-12-02T12:50Z  session C-sidm lead (batch 63)  commits f8b58d73b..(this entry's commit)  runs C-20261202-122420-072e792, -122559-06acfd0, -123031-9ed870f, -123238-6ec5877, -124746-a7801f4, -125201-313d543, -125622-7ab9313 (closed: C-20261202-062548-73b597c)

- did: merged main (0072, 0073); entered test (d) of 0072 item 3 first (IC, deck make_decks_g3e.py,
  smoke test, prediction QD; q0164, priority 2, 3 card-hours requested); closed q0135 (1.8192
  card-hours, 74.0 GB) and read it (Q60S3); offline horizon at t_H + 100 on ntheta 33 and 65 and ADM
  shells at 0 and 330 M; core's mass record (branch core/tracks-acf) on processors from q0135's
  restart files at seven times through the collapse; acks 4; outbox to core (record, needs a-c) and
  to orch (report, requests A and B); scope 0f, OPEN.md, review 25, RISKS 36/39/40, DISK.md.
- found: 0.60 on mesh A collapses in three seeds (t_c 221.31, 224.79, 232.70 M); A's bracket stays
  (0.56, 0.60). The horizon at t_H + 100 reads 1.0003 at ntheta 33 (trapped) and 1.0066 at ntheta 65
  (not trapped, above the ADM mass). Core's record reads the table mass to 1.4e-8 at t = 0; through the
  collapse its M_psi at 100-200 M drifts up to 5e-3, its M_adm(200) holds (1 + M/400)^3 to 1.1e-4 once
  the gauge front has passed.
- after this entry was first written: cause test CT2 (entries 12:52Z, 12:57Z): B's centre is 3, 5, 12 per
  cent denser than A's at 50, 100, 150 M from the same t = 0 source, no level-face step; CT2.a and CT2.b held.
- changed my mind about: M_psi as the energy column for B1(c) (it drifts; M_adm(200) is the candidate);
  the expectation that the flow's surface would be less quadrature-sensitive than a round sphere (it
  is not: 6.3e-3 from 33 to 65 points).
- failed predictions: OF60S3.3 (|m(65) - m(33)| = 6.3e-3 against 2e-3), MR.1 and MR.2 as worded (record
  vs shells 2.1e-3 and 3.8e-3; M_psi leaves the 2e-3 band). Failed runs: none. Deviation on record: the
  refutation clause of OF60S3.3 is not applied as written (reason in the 12:48Z entry).
- open: q0164 and q0155 waiting (two chains, at the limit); requests A (G3A-56-s3) and B (B1(c) on
  M_adm(200)) to the orchestrator; cause tests through the evolution on processors.
- card-hours: none started this session; closed this session 1.8192 (q0135); G3 used 26.65 of 80
  (`nrpic-run budget`), 13 requested by q0155 and q0164.

## 2026-12-02T12:52Z  batch 63: predictions CT2 before the cause test through the evolution (CT at 50, 100, 150 M)

Test CT2 (HANDOFF next 2; candidates (a), (b), (d) of scope 0e): ct_test.sh's one-cycle dumps of tmunu and
con from the restart files of the 0.56 member on A (G3A-56, C-20261128-140309-671b7ff) and B (G3M16-56,
C-20261201-175551-8a611f0) at 50, 100 and 150 M (B collapses at t_c 258.89 M; A holds 600 M), read
with ct_read.py (bins of A's cell). Seen before writing: at t = 0 the source agrees to 1 per cent (CT.a
refuted) and |H| on B is 2.4-3.1 times A's; the histories (fig_g3a.png, C-20261202-123031-9ed870f
panel b) show B's central-lapse block means falling below A's from the first 20 M blocks on (by
about 0.01 at 100 M, 0.02 at 150 M).
- CT2.a: the central energy density of B grows away from A's: E_A/E_B in |x|_inf < 0.25 M is 0.97-1.01
  at 50 M, 0.92-0.99 at 100 M and 0.80-0.95 at 150 M (B more concentrated as its lapse falls)
  [JUDGEMENT, about 60 per cent]. Refuted: |E_A/E_B - 1| < 1 per cent in |x|_inf < 0.5 M at all three
  times (then the matter on B does not concentrate before 150 M, and the lapse departs first: the
  metric, not the source, leads).
- CT2.b: no step of 1 per cent or more in the shell ratio across the faces at 1.95 M and 3.9 M at any of
  the three times [JUDGEMENT, 60 per cent]. Refuted: a step of 1 per cent or more (then a level face
  acts on the matter during the evolution, candidate (b)).
- CT2.c (reading): |con_H| on B against A inside 2 M at each time (2.4-3.1 at t = 0).

## 2026-12-02T12:57Z  batch 63: outcomes CT2.a (holds), CT2.b (holds), CT2.c (read): B's centre concentrates from the first 50 M on

Run C-20261202-125201-313d543 (ct2_test.sh, six one-thread cases, closed: 55 outputs, 10.8 GB, of which
the restart files each case writes at its end), reader C-20261202-125622-7ab9313 (ct_read.py per time);
fig_ct.png of 50 and 150 M looked at (100 M read from its numbers): the panels' titles say "at t = 0"
(written for test CT; cosmetic, the times are those of the directories).
- CT2.a HOLDS: E_A/E_B in |x|_inf < 0.25 M = 0.969 (50 M), 0.951 (100 M), 0.882 (150 M), each inside its
  predicted band (0.97-1.01, 0.92-0.99, 0.80-0.95); inside 0.5 M 0.983, 0.952, 0.894 (the refutation,
  agreement within 1 per cent inside 0.5 M at all times, is not met). In shells (fig, panel b) B's
  energy density rises above A's toward the centre (+5 per cent in the innermost shell at 50 M, more
  than +10 per cent inside 0.5 M at 150 M) and falls below it outside about 1.8 M (0.994 at 2-6 M at
  50 M; 0.96 at 3-4 M and 0.94 at 4-6 M at 150 M).
- CT2.b HOLDS: the shell ratio moves across the faces at 1.95 and 3.9 M by -0.02 and -0.02 per cent
  (50 M), -0.26 and -0.25 (100 M), -0.31 and -0.56 (150 M): no step of 1 per cent; the curve is smooth
  through both faces (panel b), the small values are its slope over the 0.5 M window.
- CT2.c (read): |con_H| B/A in cubes |x|_inf < 0.25, 0.5, 1, 2 M: 3.1, 3.5, 3.7, 3.9 (50 M), 4.1, 4.1,
  4.0, 4.0 (100 M), 3.5, 4.0, 4.0, 3.9 (150 M), against 2.4-3.1 at t = 0: B's constraint residual grows
  relative to A's in the first 50 M and then stays at about 4.
Reading [JUDGEMENT]: the source at t = 0 is the same on A and B, and by 50 M B's centre is already 3 per
cent denser; the departure starts at once and grows, rather than appearing at an instability. A level
face does not act on the matter (CT2.b). Both candidates that remain, (a) the finer field and (d) the
noise per cell, predict this; test (d) (q0164) separates them. No cause is named.

## 2026-12-02T23:07Z  batch 71: q0164 ended; seen before writing; predictions OF56N8, CD, FL

q0164 (G3A-56-N8, run C-20261202-165348-9a5f815, test (d) of decision 0072 item 3) ended: chain DONE
at tlim 600 M, last job 6103 COMPLETED (queue history 22:08:31Z); being closed now. Seen before
writing (finder status file only, read with awk): 300 searches, the first found at t = 288 M (area
mass 0.694, reason 0), found in every search from 288 M to 598 M (156 found, none lost after the
first), the 144 earlier ones "mean radius negative"; the in-run area mass at 390 M (ntheta 33,
lmax 32) 0.999728. So QD (stable to 600 M) is REFUTED by H1; the outcome entry follows the reader.
History columns seen: int_E and int_E_filtered at t = 0 (1.130118, 1.130278: the filtered integral
1.4e-4 above). Nothing else seen (lapse, probe, other members' histories not read this session).
- QD.2 (written 12:25Z, before the run): t_c (alpha_min = 0.3) later than B's 258.89 M.
- OF56N8 (offline horizon at t_H + 102 = 390 M, the nearest restart file cc.00040.rst; offline_grid.sh
  "32 32n65", threaded core-v0.10 processor build, six cores):
  OF56N8.1: case a reproduces the in-run row at 390 M (0.9997278188) to 1e-8. Refuted: a larger
  difference.
  OF56N8.2: g32 (ntheta 33, lmax 32, scan, trapped_tol 0.05) found, reason 0, column 16 below 0.05,
  area mass within 1e-3 of case a [JUDGEMENT, 70 per cent: as q0135's g32]. Refuted: reason 6/7/8 or
  a mass more than 1e-3 away.
  OF56N8.3: g32n65 (ntheta 65) not trapped to 0.05 (reason 7) with area mass 4e-3 to 8e-3 above g32,
  as on q0135 (6.3e-3) [JUDGEMENT, 65 per cent]. Refuted: found and trapped with |m(65) - m(33)| <
  2e-3 (then the quadrature does not move this member's surface as it moved q0135's, and the
  difference is a property of the N = 1e6 slice).
- CD (central density history, new reader cd_read.py: 20 M block means of E_probe, the energy density
  at the probe at the centre, history column 14, of q0164 beside the full-particle 0.56 members G3A-56
  (A, seed 1) and G3M16-56 (B); the probe gives a point value, CT2 gave cube means, so the levels
  differ and only the ratios are compared):
  CD.1: B/A(full) block means above 1 from 40-60 M on and rising (CT2 read 0.969^-1, 0.951^-1,
  0.882^-1 in the 0.25 M cube at 50, 100, 150 M) [JUDGEMENT, 70 per cent]. Refuted: B/A within 1 per
  cent of 1 up to 150 M (then the probe does not show what the cubes showed).
  CD.2: q0164/A(full) above 1 by at least half of B's excess at 100 and 150 M, i.e. the N/8 member on
  A follows B before either collapses [JUDGEMENT, 55 per cent: (d) acting from the start, as CT2 read
  for B]. Refuted: q0164/A(full) within 1 per cent of 1 at 50-150 M (then the N/8 member departs
  late, at an instability, not from the start).
  CD.3: the scatter of single samples about the 20 M block mean of q0164 is 2 to 4 times that of
  A(full) (noise per cell sqrt(8)) [JUDGEMENT, 60 per cent]. Refuted: a ratio below 1.5.
- FL (decision 0075 item 6, the source filter at level faces; read from the histories:
  delta_f = int_E_filtered / int_E - 1, columns 24 and 9 of cc.nrpic.hst, over the run, for q0164,
  G3A-56, G3M16-56 and G3A-60 seed 1): FL.1: |delta_f| on every member between 5e-5 and 1e-3 before
  collapse (core's two-level flat-space test read 1.4e-4 to 6.5e-4) [JUDGEMENT, 65 per cent]. FL.2:
  after collapse, with the matter inside the innermost level (no face in the matter), |delta_f| falls
  below 5e-5 [JUDGEMENT, 50 per cent]. Refuted: |delta_f| above 1e-3 at any time (then the filter's
  loss exceeds every bound of section 7 that it enters, and B1(c) needs it subtracted first).

## 2026-12-02T23:22Z  batch 71: outcomes QD (REFUTED), QD.2 (holds), CD (CD.1 and CD.3 hold, CD.2 half), FL (refuted as worded at the collapse)

q0164 = run C-20261202-165348-9a5f815 (G3A-56-N8): chain DONE at 600 M in two jobs, 6094 (50:04) and 6103
(33:56), 1.40 card-hours (predicted 1.2-2.5). Its close (`nrpic-run finish`) was still hashing at
23:20Z, slowed by two closes of Track B on the same disk; the readers below read its history and
status files, which the chain had finished writing at 22:08Z (deviation from "close first", noted).
Reader g3a_read.py: run C-20261202-232055-43ff178 (fig_g3a.png looked at: the N/8 member's lapse falls
through the marker 19.7 M after B's and 54 M after 0.60 seed 1 on A; its central-lapse block means
follow the full-particle members on A to about 110 M and then fall away beside B's; its in-run horizon
rises to 1.000 and stays flat). Reader cd_read.py: runs C-20261202-232108-484b281 (first),
-232153-c8e80ab (with the filter extremes to t_c - 10 M), -232218-234ac53 (figure with the filter panel
to t_c + 5 M; fig_cd.png looked at; the numbers of the three are the same).
- QD REFUTED (H1): the 0.56 member on mesh A with N = 125000 collapses. Finder status columns 3 and 4:
  found = 1, reason 0 at every search from t_H = 288.0 M to 598 M (156 in a row, none lost); the 144
  earlier searches "mean radius negative", no candidate surface before t_H. Lapse marker t_c = 278.61 M
  (alpha_min = 0.3), t_H - t_c = 9.39 M. Central-lapse 20 M block means fall monotonically from -0.002
  to -0.106 (block at 250 M), never turned back. In-run area mass (ntheta 33, lmax 32): 0.694 at t_H,
  0.9861 at t_H + 50, 0.99967 at t_H + 100 (388 M), maximum 0.99992 at 406 M, largest relative fall
  after it 7.5e-4 (at the end; S8 bound 1e-2); residual rms(H) m median 0.047, maximum 0.0498. Rest mass
  excised 0.9813 at t_H + 50, all at the end. By decision 0072 item 3 as written before the run: the
  movement of the threshold is a matter of particle number per cell.
- QD.2 HOLDS: t_c = 278.61 M, later than B's 258.89 M by 19.72 M.
- CD.1 HOLDS: B/A(seed 1) block means of the central energy density 1.015, 1.020, 1.044, 1.036, 1.053,
  1.085, 1.104, 1.150 at 10 to 150 M, rising (the cube ratios of CT2 read 1.032, 1.052, 1.134 at 50,
  100, 150 M); seed 2 of A against seed 1: 0.987 to 1.003 to 150 M, falling to 0.935 at 290 M.
- CD.2 HALF: N8/A(seed 1) 0.994, 0.986, 1.001, 1.035, 1.029, 0.994, 1.064, 1.093, 1.111, 1.203,
  1.294, 1.482, 1.998 at 10 to 250 M. At 150 M its excess 0.093 exceeds half of B's (0.075): holds. At
  100 M (blocks 90, 110) its mean excess 0.011 is below half of B's (0.035): fails. The refutation
  (within 1 per cent of 1 at 50-150 M) is not met (1.035 at 70 M, 1.093 at 150 M). Reading: the N/8
  member stays with the full-particle members on A to about 110 M and then follows B's course, about
  20 M behind it.
- CD.3 HOLDS: the scatter of single probe samples about their block mean, median before 200 M, is 2.42
  times A(seed 1)'s on N8 and 2.54 times on B (sqrt(8) = 2.83; seed 2 of A 0.81, 0.60 seed 1 1.13): the
  N/8 member on A has the noise per central cell of B at N = 1e6, as designed.
- FL REFUTED as worded, at the collapse: delta_f = int E_filtered / int E - 1 up to t_c - 10 M:
  |delta_f| at most 1.74e-4 and 1.79e-4 (A seeds 1, 2, no collapse, 0-600 M), 2.34e-4 (B), 2.44e-4
  (0.60 seed 1 on A), 4.56e-4 (N8; above 3e-4 first at 19 M); it fluctuates about zero with both signs
  (panel c), it is not a steady loss. Within about 5 M of t_c every collapsing member passes |delta_f| =
  1e-3 (N8 at 276.75 M, 0.60 s1 at 222.75 M, B at 262.5 M) and reaches -1.8e-3 to -2.1e-3 at t_c;
  after the collapse, with a few per cent of the particles left outside the excised region, it swings
  by up to 1 (FL.2 refuted). FL.1 holds before t_c - 10 M (5e-5 < |delta_f| < 1e-3 on every member).
  No cause is named for the excursion at t_c: the matter is then inside the finest level, away from the
  level faces at 3.9 and 7.9 M that decision 0075 item 6 names [JUDGEMENT].

## 2026-12-02T23:29Z  batch 71: outcome OF56N8 (all three hold): the 0.56 N/8 horizon at 390 M, 33 and 65 angular points

Run C-20261202-232039-2b04c0e (offline_grid.sh "32 32n65", threaded core-v0.10 processor build, 3 cases x 2
threads, 452 s, closed by nrpic-run), reader C-20261202-232900-41897ab (of_grid_fig.py, new; offline_read.py
did not fit these case names: C-20261202-232837-6dd3f49 failed, on record); fig_of_grid.png looked at
(panel b: g32 below the 0.05 line, g32n65 above it).
- OF56N8.1 HOLDS: case a 0.9997278179 against the in-run 0.9997278188 at 390 M (8.7e-10).
- OF56N8.2 HOLDS: g32 (ntheta 33, lmax 32, scan, trapped_tol 0.05): found, reason 0, 106 iterations,
  the same area mass as case a, column 16 = 0.0457, scan start radius 1.438, 14 trapped round spheres.
- OF56N8.3 HOLDS: g32n65 (ntheta 65): not found, reason 7 ("mass rule met, surface not trapped to
  trapped_tol"), 400 iterations, column 16 = 0.0737, area mass 1.006039: m(65) - m(33) = +6.31e-3
  (predicted 4e-3 to 8e-3; q0135 at 330 M: 6.28e-3). By decision 0074 item 9 the ntheta-65 surface (not
  trapped, above the slice's mass 1) is not quoted as a horizon. The horizon of the N/8 member at
  t_H + 102 is quoted as 0.99973 (ntheta 33, lmax 32, trapped to 0.046) beside 1.0060 (ntheta 65, not
  trapped); it enters no G3 number (scope 0b, 0d).

## 2026-12-02T23:30Z  session C-sidm lead (batch 71)  commits 188a2b5d7..(this entry's commit)  runs C-20261202-232039-2b04c0e, -232055-43ff178, -232108-484b281, -232153-c8e80ab, -232218-234ac53, -232837-6dd3f49 (failed), -232900-41897ab (closed: C-20261202-165348-9a5f815)

- did: merged main (0076-0081); closed q0164 (1.40 card-hours, 69.81 GB) and read it (QD, QD.2) with the
  finder status columns, the central density beside A and B (new cd_read.py), the filter ratio (0075
  item 6) and the offline horizon on 33 and 65 points; scope 0g, OPEN.md, review 26, RISKS 36/41, DISK.md;
  ten acks; outbox to orch 20261202T232432Z (report; requests A' and B; request A withdrawn).
- found: the 0.56 member on A at N/8 collapses (t_c 278.61 M, t_H 288.0 M): candidate (d) carries the
  difference of the brackets of A and B (0072 item 3 as set out); a share of (a) is not excluded (A
  19.7 M after B at equal particles per cell, one seed each). Its horizon reads 0.99973 at ntheta 33
  (trapped) and 1.0060 at ntheta 65 (not trapped). The filter ratio stays below 4.6e-4 to t_c - 10 M and
  reaches -2e-3 at t_c on every collapsing member.
- changed my mind about: the reading of the brackets as a location that might converge in the mesh. They
  look like the growth time of an unstable mode seeded by deposit noise [JUDGEMENT].
- failed predictions: QD (stable to 600 M, 55 per cent), CD.2 at 100 M (half), FL as worded at the
  collapse (FL.2 refuted). Failed runs: C-20261202-232837-6dd3f49 (offline_read.py does not parse these
  case names; replaced by of_grid_fig.py). Deviation on record: the readers read q0164's history and
  status files before its close ended (the close then hashed every file).
- open: the orchestrator's ruling on what G3 delivers (A'); q0155 waits; B1(c) waits for the record's
  release, its OS calibration and a conservative filter.
- card-hours: none started this session; closed this session 1.40 (q0164); G3 used 28.05 of 80
  (`nrpic-run budget`), 10 requested by q0155.

## 2026-12-05T16:05Z  batch 77: q0155 ended; seen before writing; predictions for the readings (Q52B stands as written 2026-12-02T09:22Z)

q0155 (G3M16-52, run C-20261203-024021-8922c3a, 0.52 on mesh B, N = 1e6) ended: chain DONE (tlim) at
800 M in 11 segments, last job 6220 (events.log 2026-12-04 15:31:32). Being closed now (nrpic-run finish
started 16:03Z). Seen before writing (finder status file only, awk): 400 searches 0 to 798 M, none found,
every one reason 4 "mean radius negative". Nothing else seen (no lapse, probe or history column read). 34
restart files kept (every third number 0 to 90 plus 88, 89, 90; 800 M is cc.00090.rst).
Q52B (stable to 800 M: no found search, alpha_min > 0.3, 20 M block means of alpha_c - alpha_c(0) within
[-0.04, +0.04]) and Q52B.2 are judged by g3a_read.py as written. Added now, before the readers:
- Q52B-CD (cd_read.py, reference A-52 = G3A-52 on mesh A, C-20261128-150913-51d43ec, beside B-56 and
  A-56): the 0.52 member on B has central energy density block means above A-52's by 2 to 15 per cent at
  50-150 M (B denser at the centre from the start, as CT2 and CD.1 read for 0.56), and the ratio does not
  run away (below 1.3 at every block to 300 M) [JUDGEMENT, 60 per cent]. Refuted: B/A within 1 per cent
  of 1 to 150 M, or a ratio above 1.3 before 300 M without a collapse. The scatter ratio of single
  samples B-52/A-52 lies between 1.8 and 3.5 (sqrt(8) noise per cell) [JUDGEMENT, 65 per cent].
- Q52B-FL: |int_E_filtered / int_E - 1| below 3e-4 over 0-800 M (as A and B before collapse)
  [JUDGEMENT, 70 per cent]. Refuted: above 1e-3 at any time.
- OF52B (offline_grid.sh on cc.00090.rst at 800 M, grids "32 32n65", 64 cycles per M, threaded
  core-v0.10 processor build, the series' release): case a reproduces the in-run row (not found, reason
  4); g32 (ntheta 33) and g32n65 (ntheta 65) not found with reason 8 (no trapped round sphere among the
  24 of the scan, 0.1 to 4 M) [JUDGEMENT, 85 per cent]. Refuted: any trapped round sphere, or a found
  surface on either grid (then a horizon the in-run finder missed exists at 800 M and Q52B's "no found
  search" is not a fate).

## 2026-12-05T16:11Z  batch 77: outcomes Q52B (HOLDS), OF52B (holds), Q52B-CD (holds but for one block), Q52B-FL (holds)

q0155 = run C-20261203-024021-8922c3a (G3M16-52, 0.52 on mesh B, N = 1e6): chain DONE at tlim 800 M in 11 jobs
(6136 to 6220). Its close (`nrpic-run finish`, started 16:03Z) was still hashing when the readers ran; they read
the history and status files the chain had finished writing at 2026-12-04 15:31Z (the same deviation as batch 71,
noted). Readers: g3a_read.py C-20261205-161012-6da7ff3 (fig_g3a.png looked at: B-52's lapse minimum flat at
0.64-0.66 to 800 M; its central-lapse block means swing within +-0.016 with a period of about 500 M, like A-52's;
panel d's legend says "no horizon to 600 M" for B-52, a fixed string of the reader, the run went to 800 M);
cd_read.py C-20261205-161024-3e2472f (fig_cd.png looked at); offline horizon C-20261205-160519-1237419 with
of_grid_fig.py C-20261205-160957-aef541e (fig_of_grid.png looked at); a smaller run of the particle files below.
- Q52B HOLDS: 400 searches 0 to 798 M, none found (all "mean radius negative"); alpha_min >= 0.6416 (at 637.25 M);
  20 M block means of alpha_c - alpha_c(0) in [-0.0160, +0.0094] (bound +-0.04), turned back. Q52B.2 not
  applicable. With this run mesh B's bracket is (0.52, 0.56) at 800 M, and it overlaps A's (0.56, 0.60) only at
  the point 0.56; by scope 0g and decision 0082 neither bracket is a converged threshold (the fates of members past
  the binding-energy maximum 0.5404 move with particles per cell). The 0.52 member lies below the maximum and is
  stable on both meshes: the test of decision 0082 item 1(a) ("a stable member stays stable") HOLDS on mesh B at
  N = 1e6 (1.6 particles per central M/16 cell) to 800 M.
- OF52B HOLDS: case a at 800 M: not found, reason 4 (as the in-run rows); g32 (ntheta 33) and g32n65 (ntheta 65):
  not found, reason 8, "no round sphere of the start scan has a negative expansion integral" (the scan's outer
  sphere, r = 4 M, area mass 2.4639 and 2.4640, is a round sphere, not a horizon). No trapped surface at 800 M.
- Q52B-CD HOLDS except one block: B-52 / A-52 central energy density block means 1.013, 1.018, 1.034, 1.011, 1.047,
  1.043, 1.062, 1.075 at 10 to 150 M (the 70 M block, +1.1 per cent, lies below the stated 2 per cent lower edge),
  then 1.064, 1.087, 1.103, 1.100, 1.104, 1.091, 1.078 to 290 M: no run-away (maximum 1.104 at 250 M, falling
  after it). The refutation (within 1 per cent to 150 M, or above 1.3) is not met. Scatter ratio 2.58 (predicted
  1.8-3.5). Reading [JUDGEMENT]: on B the 0.52 centre settles about 10 per cent denser than on A, as the 0.56
  centre did before it ran away; below the binding-energy maximum the excess saturates.
- Q52B-FL HOLDS: |int E_filtered / int E - 1| at most 2.92e-4 over 0-800 M (at 578 M; A-52 1.73e-4), never above
  3e-4 (B-56 before its collapse 2.34e-4).

## 2026-12-05T16:13Z  batch 77: prediction PPC before the 0.56 member on mesh A at N/4 and N/2 (scope 0h, decision 0082 item 1(a))

Decks G3A_tmb01_Z0p5600_N250k_s1_kin and _N500k_s1_kin (make_decks_g3e.py --N; particle files run
C-20261205-160656-8c51476; tlim 800 M; release card build core-v0.10, the series' build). Known before: N/8 t_c
278.61 M, t_H 288.0 M (q0164); N = 1e6 stable to 600 M in seeds 1 and 2; seed spread of t_c 11.4 M (0.60, three
seeds). Seen before writing: nothing of these two members (not yet run). Smoke test SM77 runs now (three cycles each
on processors; refuted if a deck, table or particle file fails to load or the finder writes no status file).
- PPC.1 (N/4, 250000): collapses before 800 M with t_c in [295, 385] M [JUDGEMENT, 50 per cent]; stable to 800 M
  [25 per cent]; collapses at t_c > 385 M [25 per cent]. Reason: the members oscillate radially with a period of
  about 500-750 M (central-lapse block means of A-52, A-56, B-52); N/8 collapsed in the first compression; a
  member that collapses at all with half the noise does so in the same compression, a little later, or survives it
  and then holds to 800 M. Refuted: t_c < 279 M (earlier than N/8) by more than 11.4 M.
- PPC.2 (N/2, 500000): stable to 800 M (no found search, alpha_min > 0.3) [JUDGEMENT, 65 per cent]. Refuted: a
  found search before 800 M.
- PPC.L1 (the law of decision 0082 as written in scope 0h): refuted [JUDGEMENT, 55 per cent], most likely through
  t_c(N/4) < 385.8 M. Refuted (i.e. L1 survives) if t_c(N/4) >= 385.8 M and the other two clauses of scope 0h hold.
- PPC.H: every collapsing member meets H1 with t_H - t_c between 5 and 15 M (q0164 9.39, q0132 9.11)
  [JUDGEMENT, 80 per cent].
- Cost: 2.1 (N/4) and 2.6 (N/2) card-hours to 800 M if stable (line through the measured members, scope 0h);
  3 requested each. Disk about 36 and 39 GB with --keep-rst 3 and every third restart file named.

## 2026-12-05T16:26Z  session C-sidm lead (batch 77)  commits 1237419af..(this entry's commit)  runs C-20261205-160519-1237419, -160656-8c51476, -160957-aef541e, -161012-6da7ff3, -161024-3e2472f, -161216-39336cb (closed: C-20261203-024021-8922c3a); entered q0181 (C-20261205-162439-c71aa28, job 6254), q0182 (C-20261205-162440-7a2af1e, job 6255)

- did: merged main (0082-0089 read: 0082 item 1 redefines G3; 0087/0088 the Delta move and measured memory);
  closed q0155 (7.98 card-hours, 50.3 GB) and read it (Q52B, OF52B, Q52B-CD, Q52B-FL); wrote scope 0h (G3 as
  t_c against particles per cell on mesh A, law L1 with numbers, criterion C-PPC, cost, disk); particle files
  and decks at N/4, N/2 (make_decks_g3e.py --N), smoke test SM77, prediction PPC, then entered both chains at
  priority 5 with --keep-rst 3; Delta: peak card memory of every member from the log footers (13.2-16.7 GiB,
  none above 38 GB) and the run list longruns/lists/delta_ppc.list; review 27, OPEN.md, DISK.md, RISKS 36/42/43;
  thirteen acks; outbox 20261205T162454Z (to orch, requests A and B).
- found: the 0.52 member holds 800 M on mesh B with nothing trapped at 800 M; below the binding-energy maximum
  the member is stable on A and B, and its centre on B settles about 10 per cent denser than on A.
- changed my mind about: nothing new; the reading of 0g (fates past the maximum measure noise-driven growth)
  gains one consistent case and is still a judgement until q0181/q0182.
- failed predictions: none refuted this session; Q52B-CD held except one block (70 M, +1.1 per cent against a
  stated lower edge of 2 per cent). Failed runs: none. Deviations on record: the readers read q0155 before its
  close ended (as in batch 71); two journal headers first written from an estimate, corrected (16:05Z, 16:11Z).
- open: q0181, q0182 (waiting/running); requests A, B; B1(c) waits for the conservative filter and core's
  record on large spheres; the g3a_read legend string.
- card-hours: closed this session 7.98 (q0155); G3 used 36.03 of 80; 6 requested by q0181, q0182.

## 2026-12-06T13:54Z  batch 78: q0182 cut at 783.19 M by its segment cap; continuation entered; q0181 ended (seen before writing: events.log only)

Seen before writing: chain/events.log of both runs only (no history, status or probe column read).
- q0182 (G3A-56-N2, run C-20261205-162440-7a2af1e, N/2): three segments of 50 min (jobs 6255, 6262, 6267, each
  exit 0:0), wall-clock stops at t = 262.16, 521.59, 783.19 M; chain/STATUS FAILED only because MAX_SEGMENTS = 3
  was reached (the run did not fail). Measured speed: 261.6 M per segment (segment 3: 521.59 -> 783.19 M in
  50 min; segment 2 259.4 M). Remaining 16.8 M: about 3.3 min of card time, ONE segment. Continuation by
  `longruns/scripts/continue_chain.sh C-20261205-162440-7a2af1e 4` (dry run read: newest restart cc.00081.rst,
  exe sha256 a26c33771408 = chain/athena, KEEP_RST=3 and the list passed on from chain/config.sh), priority 5,
  0.2 card-hours. Expected further disk: two restart files of 1.15 GB and particle outputs, about 3 GB, the
  chain's retention then trims to about 37 GB in all.
  Prediction for the continuation (CONT82): the chain reaches tlim 800 M in segment 4 (STATUS DONE) without
  a found search in 783-800 M [JUDGEMENT, 85 per cent: a segment ends cleanly in all three so far]. Refuted:
  STATUS other than DONE after segment 4, or a found search after 783 M. PPC.2 stands as written
  (2026-12-05T16:13Z) and is judged on the whole run once it has ended; what is read before is labelled PARTIAL.
- q0181 (G3A-56-N4, N/4): ended (queue: done). Its close comes next, then the readers and PPC.1, PPC.L1, PPC.H.

## 2026-12-06T13:56Z  batch 78: q0181 ended; seen before writing; predictions OF56N4, CD4, FL4 (PPC stands as written 2026-12-05T16:13Z)

q0181 (G3A-56-N4, run C-20261205-162439-c71aa28, N/4 = 250000) ended: chain DONE (tlim) at 800 M, cycle 25600, in
three jobs (6254, 6261, 6266; events.log 2026-12-05 14:03:24 PST). Being closed now (nrpic-run finish started
13:55:11Z; this header was first written as 14:03Z from an estimate and corrected from `date -u`, 13:56Z). Seen before writing: the finder status file, columns 2 and 3 only (awk): 400 searches 0 to 798 M, 245
found, the first found at t = 310.0 M (245 = all searches from 310 to 798 M); restart file times (rst_times.py):
cc.00042.rst is 410.000 M = t_H + 100 if t_H = 310. Nothing else seen (no lapse, probe, filter or mass column).
So the N/4 member collapses; PPC.2 (N/2 stable) is not touched by this. PPC.1, PPC.L1 and PPC.H are judged by
g3a_read.py as written. Added now, before the readers:
- OF56N4 (offline_grid.sh on cc.00042.rst at 410 M, grids "32 32n65", 32 cycles per M, threaded core-v0.10
  processor build, 2 threads x 2 cases at a time): OF56N4.1 case a reproduces the in-run row at 410 M to 1e-8.
  OF56N4.2 g32 (ntheta 33, lmax 32, scan, trapped_tol 0.05) found, reason 0, column 16 below 0.05, area mass
  within 1e-3 of case a [JUDGEMENT, 70 per cent; N/8 at t_H + 102: 0.0457]. OF56N4.3 g32n65 not trapped to
  0.05 (reason 7) with area mass 4e-3 to 8e-3 above g32 [JUDGEMENT, 65 per cent; N/8 +6.31e-3, q0135 +6.28e-3].
  Refuted: case a off by more than 1e-8; g32 not found or more than 1e-3 off; g32n65 trapped with |dm| < 2e-3.
- CD4 (cd_read.py, reference A-56-s1 = C-20261128-140309-671b7ff, members N/4, N/8, seed 2): CD4.1 the scatter
  of single central probe samples about their 20 M block means, median before 200 M, is 1.4 to 2.8 times A-56-s1's
  (noise per cell sqrt(4) = 2; N/8 read 2.42 for sqrt 8) [JUDGEMENT, 65 per cent]. Refuted: below 1.4 or above 3.
  CD4.2 the N/4 block means stay within 3 per cent of A-56-s1 to 110 M, then rise, and do not exceed N/8's by more
  than 3 per cent in any block before N/8's t_c - 20 M [JUDGEMENT, 55 per cent]. Refuted: above N/8 by more than 3
  per cent in three or more blocks before 250 M, or within 3 per cent of A-56-s1 to t_c - 20 M.
- FL4: |int E_filtered / int E - 1| up to t_c - 10 M lies between A-56-s1's maximum (1.74e-4) and N/8's
  (4.56e-4) [JUDGEMENT, 55 per cent]. Refuted: above 1e-3 before t_c - 10 M.

## 2026-12-06T14:04Z  batch 78: outcomes PPC.1 (holds), PPC.L1 (L1 REFUTED, as predicted), PPC.H (holds), CD4.1 (holds), CD4.2 (failed as worded in two blocks), FL4 (holds); N/2 read PARTIAL to 783 M

q0181 = run C-20261205-162439-c71aa28 (G3A-56-N4) closed 14:02Z (completed; 1.9294 card-hours over jobs 6254, 6261, 6266;
170 files, 34.57 GB). Readers after the close: g3a_read.py C-20261206-140312-6d89973 (fig_g3a.png looked at: N/4's
lapse minimum leaves the full-particle members at about 150 M and falls through 0.3 about 22 M after N/8's; its
central-lapse block means follow N/8's to about 230 M; panel d's legend now names each member's own end, "found
horizon at 310 M", "no horizon to 783 M"); cd_read.py C-20261206-140330-242cde1 (fig_cd.png looked at). The N/2 member
(q0182, C-20261205-162440-7a2af1e) is read in both as G3A-56-N2-PARTIAL: its chain stopped at 783.19 M (segment cap),
the run is not closed and its continuation q0185 waits; every N/2 number below is PARTIAL to 783 M.
- PPC.1 HOLDS: N/4 collapses with t_c = 300.54 M (alpha_min = 0.3), inside the predicted [295, 385] M. H1: the first
  found search at t_H = 310.0 M, all 245 searches from 310 to 798 M found, none lost; the 155 before "mean radius
  negative". Central-lapse 20 M block means fall monotonically from -0.002 to -0.203 (290 M), not turned back.
  In-run area mass (ntheta 33, lmax 32): 0.697 at t_H, 0.98641 at t_H + 50, 0.99951 at t_H + 100, maximum 0.99982 at
  440 M, largest relative fall after it 1.83e-3 at 756 M (S8 bound 1e-2), 0.99823 at the last search (798 M);
  residual rms(H) m median 0.0491, maximum 0.0511 (30 per cent of the found searches above 0.05, all late).
- PPC.H HOLDS: t_H - t_c = 9.46 M (predicted 5 to 15; N/8 9.39, q0132 9.11).
- PPC.L1: L1 (scope 0h) is REFUTED, as predicted (55 per cent), by its first clause: t_c(N/4) = 300.54 M < 385.8 M.
  Through N/8 and N/4 the law gives b = 21.92 / ln 2 = 31.6 M (s = 0.0158 per M) and puts t_c(N/2) at 322.5 M and
  t_c(N) at 344.4 M, against N/2 without a found search to 783 M (PARTIAL) and N stable to 600 M in two seeds. The
  clause "t_c grows with particles per cell" HOLDS (N/4 21.9 M after N/8, not earlier by more than 11.4 M). The
  equal-steps clause cannot be read (N/2 has no t_c); its third clause (N/2 stable to 800 M while L1 puts t_c(N/2)
  below 777 M) is met to 783 M and is judged when q0185 has run.
- PPC.2 PARTIAL (not judged): N/2 to 783.19 M: 392 searches, none found (all "mean radius negative"), alpha_min >=
  0.6177 (at 783 M, falling), central-lapse block means between -0.021 and +0.021, turned back at 450 M. Reading
  [JUDGEMENT]: N/2 survives the first compression (about 150-200 M) that N/8 and N/4 collapse in, as PPC's reason
  expected; but its lapse minimum falls from 0.665 near 500 M to 0.618 at 783 M and its central-lapse block mean is at
  -0.021 at 770 M, already below its first-compression minimum (about -0.012 near 150 M): a second, deeper compression
  is under way at tlim. 800 M does not settle whether N/2 holds; the series to 1200 M (Delta list) does.
- CD4.1 HOLDS: scatter of single central probe samples, median before 200 M, 1.72 times A-56-s1's (predicted 1.4-2.8;
  N/8 2.42, seed 2 0.81, N/2 PARTIAL 1.15).
- CD4.2 FAILED as worded, refutation not met: N/4 / A-56-s1 block means 0.998, 0.996, 1.032, 1.015, 1.019, 1.050 at 10
  to 110 M (the 50 M and 110 M blocks exceed the stated 3 per cent), then 1.035, 1.092, 1.105, 1.152, 1.210, 1.328,
  1.503, 1.928, 3.891 to 290 M; N/4 / N/8 1.004, 1.010, 1.031, 0.981, 0.990, 1.056, 0.973, 0.999, 0.995, 0.958,
  0.935, 0.896, 0.752 at 10 to 250 M: above N/8 by more than 3 per cent in two blocks (50 and 110 M), not the three
  of the refutation. Reading: N/4 runs with N/8 to about 170 M and then falls behind it, as its t_c says.
  N/2 PARTIAL / A-56-s1: 0.982 falling to 0.892 at 290 M; seed 2 / seed 1 0.997 to 0.935 at 290 M: the seeds at N
  already differ by 6.5 per cent at 290 M, so the central density does not order N/2 against N.
- FL4 HOLDS: |int E_filtered / int E - 1| up to t_c - 10 M at most 3.01e-4 on N/4 (between A-56-s1's 1.74e-4 and
  N/8's 4.56e-4); above 3e-4 first at 290.25 M, above 1e-3 at 298.75 M (t_c - 1.8 M), as on every collapsing
  member. N/2 PARTIAL: at most 2.63e-4 to 783 M.

## 2026-12-06T14:09Z  batch 78: outcome OF56N4 (all three hold): the N/4 horizon at t_H + 100 = 410 M on 33 and 65 angular points

Run C-20261206-140233-9bfe1fb (offline_grid.sh "32 32n65" on cc.00042.rst of C-20261205-162439-c71aa28, threaded core-v0.10
processor build, 2 threads x 2 cases; started after the close of q0181 had begun hashing, before it ended: the restart file it
reads was not written by anything after 2026-12-05 14:03 PST); figure of_grid_fig.py C-20261206-140940-cbc1c53 (fig_of_grid.png
looked at: case a and g32 on the in-run curve at 0.99951, g32n65 above it; panel b: g32 below the 0.05 line, g32n65 above).
- OF56N4.1 HOLDS: case a 0.9995104270 against the in-run 0.9995104278 at 410 M (8.4e-10).
- OF56N4.2 HOLDS: g32 (ntheta 33, lmax 32, scan, trapped_tol 0.05): found, reason 0, 105 iterations, the same area mass as
  case a, column 16 = 0.0456, start radius 1.433 from the scan, 14 trapped round spheres.
- OF56N4.3 HOLDS: g32n65 (ntheta 65): not found, reason 7 (mass rule met, not trapped to 0.05), 400 iterations, column 16 =
  0.0735, area mass 1.005806: m(65) - m(33) = +6.30e-3 (predicted 4e-3 to 8e-3; N/8 +6.31e-3, q0135 +6.28e-3). By decision
  0074 item 9 the ntheta-65 surface is not quoted as a horizon; the N/4 horizon at t_H + 100 is 0.99951 (ntheta 33, lmax 32,
  trapped to 0.046). It enters no G3 number (scope 0b, 0d): G3's statement is t_c and H1.
- q0185 (continuation of q0182) was dispatched as job 6307 (pending at 14:09Z); CONT82 and PPC.2 wait for it.

## 2026-12-06T14:11Z  session C-sidm lead (batch 78)  commits a573e9fb5..(this entry's commit)  runs C-20261206-140233-9bfe1fb, -140312-6d89973, -140330-242cde1, -140638-d24e24b (superseded), -140704-d2e4349, -140940-cbc1c53 (closed: C-20261205-162439-c71aa28); entered q0185 (continuation of C-20261205-162440-7a2af1e, job 6307)

- did: merged main (0090 read: item 9 sends G3 to review when q0181/q0182 are read); continued q0182 (cut by its
  segment cap at 783.19 M) as q0185 with the wrapper (prediction CONT82), marked q0182 done; closed q0181 and read it
  with g3a_read.py and cd_read.py beside N/8 and N (both seeds) and N/2 PARTIAL; offline horizon at 410 M on 33 and
  65 points; fixed the g3a_read legend; stage/G3/OPEN.md table and lacks; scope 0i; note sec:g3 with fig_g3_ppc and
  ledger_g3 (compiled, pages read); review 28; RISKS 42, 44; one ack; outbox 20261206T141018Z (requests A, B).
- found: N/4 collapses at t_c 300.54 M (t_H 310.0 M), 21.9 M after N/8; L1 refuted; N/2 survives the first
  compression and is in a deeper second one at 783 M (partial).
- changed my mind about: the shape of t_c(N): not a logarithm (L1) and not a slow drift (L2) but a step set by
  which compression the noise carries over the edge [JUDGEMENT]; risk 42 rewritten, 44 added.
- failed predictions: CD4.2 failed as worded (two blocks above the stated 3 per cent; refutation not met). None
  of PPC.1, PPC.H, PPC.L1, CD4.1, FL4, OF56N4 failed. Failed runs: none (the first note-figure run is superseded,
  its table overflowed by 41.6 pt). Deviations: the offline horizon started while q0181's close was hashing; one
  journal header first written from an estimate (14:03Z for 13:56Z), corrected.
- open: q0185 (job 6307); requests A, B; G3 harness files; independent check; B1(c).
- card-hours: closed this session 1.9294 (q0181); G3 used 37.96 of 80; q0182 (about 2.5) and q0185 (about 0.2)
  not closed.
