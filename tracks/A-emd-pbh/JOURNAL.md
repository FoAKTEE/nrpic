# JOURNAL of A-emd-pbh

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T12:57Z  session lead (wave 1)  commits 4c6c0f7..(see end of entry)  runs (see end of entry)

Lead session of wave 1. Five helpers have finished (scope, expball, criteria, newton,
gauge); their own journals hold their predictions and outcomes:
`scope/JOURNAL.md`, `expball/JOURNAL.md`, `criteria/JOURNAL.md`, `newton/JOURNAL.md`,
`gauge/JOURNAL.md`. This entry records the lead's independent check of their artefacts,
written as predictions before each check runs and outcomes after.

### Predictions L1-L6, written 12:57 UTC before any rerun or cross-check

- L1 (reruns reproduce). Rerunning, from the committed scripts at the current commit,
  each package's checks gives the numbers its report states, to the last printed digit:
  scope T1-T5 (h-hat(0.2,0) = 0.452, mu_fd = 0.048, ball limits mu <= 0.031 (q = 3) and
  0.069 (q = 2), 5.41 card-hours for jeans/n1e4_v19, ~155 card-hours for the scan);
  expball sym checks 27/27, 36/36, 11/11, unit tests 32 pass, G1 orders 2.00/4.00 for the
  flat ball momentum constraint and the top-hat; criteria 33 of 37 checks pass with the
  same four failures (T1.2b, T2.2d, T2.4a, T2.4c); newton P1-P7 numbers (top-hat collapse
  linear contrast 1.6865, event-time offsets +0.9 and +0.1 per cent for the 'added'
  placement), snapshot self-test first-collapse time to ~1e-5; gauge T1 lapse maxima
  19.01 and 3.03, T2 limits 0.618 and 0.660, T3 crossing at t = 1.203. Refuted by any
  difference beyond the last printed digit or a check that changes from pass to fail.
- L2 (two generators of the same data agree). expball's `Ball` and core's
  `python/nrpic/expanding_ball.py` (branch core/id-extrinsic, written independently) for
  the sharp marginally bound ball with M = 1, R_b = 8 (H R_b = 0.5): KL, KT, betar and u
  agree at common radii to 1e-12 absolute, except within one table row of the edge.
  Refuted by a difference above 1e-8 anywhere else.
- L3 (one table rule). core's Python evaluator of format 2 (`nrpic.io` on
  core/id-extrinsic, the same rule as its C++ reader), applied to expball's data-set-1
  table (no `breaks` line), gives expball's own `lagrange4` values to 1e-13 at every
  radius. Refuted by a larger difference: then the rules differ and expball's G1 table
  check has to be repeated with core's rule.
- L4 (exact solution, three independent codes). For core's bound test ball (M = 1,
  R_b = 5, e0 = 0.16; core's journal gives turnaround a_max = 1.25 at tau = 9.542 M),
  expball's `exact.Shells` (fed through a small adapter), core's `ltb_turnaround` and a
  closed-form cycloid written here give the same turnaround time to 1e-9; the surface
  shell is trapped (R = 2M) at tau_AH ~ 25.4 M and crunches at tau_c ~ 26.9 M (cycloid
  estimate before the run). Refuted by a disagreement above 1e-9 between the three.
- L5 (data set 2 times, independent arithmetic). For the homogeneous core of data set 2
  (Delta = 1, H = 1/16, simultaneous bang time) a closed-form computation written here,
  not importing expball, gives tau_ta = 16.894, tau_c = 44.454 and R_max/R_i = 1.340 to
  the printed digits. Refuted by any difference in those digits.
- L6 (exterior extrinsic curvature). On the Painleve-Gullstrand exterior of expball's
  ball, K = KL + 2 KT = -(3/2) sqrt(2M/R^3) to 1e-14 relative (the gauge helper's
  derivation), and K jumps from -3H inside to -(3/2)H outside at a sharp edge.

### Predictions L7-L8, written 13:06 UTC before the runs (clock read from the machine)

- L7 (data set 2t for the first scouting runs). expball's generator with the data-set-2
  core and a C^4 edge taper of half width w = 1.5 M (`--edge-width 0.1875`, matter edge
  at rbar = 9.5 M) and a lattice of n_lat = 38 across the matter (spacing exactly
  h = 0.5 M, sites at (k + 1/2) h, so they sit at the cell centres of a dx = 0.5 M mesh with
  a cell face at the origin; n_lat = 76 for dx = 0.25 M): the predicted core times are those
  of data set 2 to all digits (tau_ta = 16.894, first trapped sphere 44.349 at R_i = 2.74,
  crunch 44.454; the taper is outside the core and spherical shells outside do not act on
  the inside); M = m(R_out) ~ 1.01; check_dataset passes as for data set 2. Refuted by any
  change of the core times or a failed end-to-end check.
- L8 (gauge-dependent coordinate times, closed-form estimates before the script). For the
  homogeneous core: geodesic slicing (lapse 1, shift 0) has t = tau, and the radial
  coordinate speed of light in the core grows as R_i/R, so a fixed step cfl dx stays below
  the von Neumann limit C v <= 0.62 (gauge T2) only while R/R_i > cfl/0.62: cfl = 0.25 holds
  to R/R_i = 0.40, near tau ~ 42; reaching the first trapped sphere (R/R_i ~ 0.06) needs
  cfl <~ 0.03 in the last stage. Conformal-time lapse: alpha_core = R/R_i, coordinate time
  t = int dtau R_i/R = (T0 R_i/A) Delta-eta, giving core turnaround at t ~ 13.8 M,
  core at tau = 44.349 near t ~ 49.5 M and the crunch near t ~ 54.9 M, with the coordinate
  speed of light ~1 throughout (no step problem). Refuted if the script's values differ
  from these estimates by more than 1 per cent.

### Outcomes of L1-L8 (written 13:19 UTC)

- L1 holds for every package. First attempt failed: the five `nrpic-run local` reruns ran in
  the worktree venv, which did not exist (no matplotlib; runs A-20261115-125927-6d2c1e6 and
  A-20261115-125932-{f221206, b90223c, 5a90432, 574c747}, kept as failed). After
  `nrpic-env create --no-kokkos` (numpy 2.2.6, scipy 1.15.3, matplotlib 3.10.8, sympy 1.14.0,
  the versions the helpers used): scope A-20261115-130252-7877b7a, 291 numbers identical;
  expball A-20261115-130252-c744ff7, sym 27/27, 36/36, 11/11, 32 tests pass, convergence
  (child -130402-f5566fb) 901 values identical, noise (-130639-947c898) identical, data-set
  checks ok; criteria A-20261115-130252-01e8b64 (child -130256-a7374a4), 37 checks with the
  same four failures, 432 values identical; newton A-20261115-130252-f408a99 (children
  -130252-4290486, -130300-efc25b0), `validate.json` identical, self-test t1 to 1.2e-5;
  gauge A-20261115-130252-4290486, T1-T4 JSON identical. One traceability remark: gauge
  T4's quoted 0.068 vs 0.36 at a = 20.47 was read by hand from the history file; the
  script prints 0.12 vs 0.37 at a = 20.0 (same conclusion).
- L2 holds: expball and core generators agree to 5.4e-16 (KL), 5.3e-16 (KT), 4.8e-15
  (betar), 0 (u) at every radius, including next to the edge (run A-20261115-130257-a7374a4).
- L3 holds: the two table evaluators agree to 7e-18. Found on the way: expball's sharp-ball
  table has no `breaks` line, so the cubic smears the KL jump over two rows with an overshoot
  of about 0.1 H (figure looked at); sharp tables are for offline tests only.
- L4 holds: turnaround 9.542048138750, R = 2M at 25.407847821, crunch 26.897059616 from the
  three codes, largest disagreement 1.1e-14. (Core's `ltb_radius` fails for 0-d input; the
  script passes arrays.)
- L5 holds: y = 0.746379, R_max/R_i = 1.33980, tau_ta = 16.8938, tau_c = 44.4542,
  core edge trapped at 44.3815; expball's first horizon 44.3493 at R_i = 2.74, unchanged
  with a 1.6 M taper.
- L6 holds: exterior K/(-(3/2) sqrt(2M/R^3)) - 1 below 4.3e-15; K/H = -3 inside, -1.5 at the
  outer side of a sharp edge.
- L7 holds: data set 2t (run A-emd-pbh-20261115-130609-947c898; M = 1.00959, rest mass
  1.01590, 28768 lattice sites at h = 0.5 M) has the core times of data set 2 to all digits;
  end-to-end check A-emd-pbh-20261115-130846-947c898 ok. Its CIC check on the checker's own
  64^3 mesh (h = 0.3125) shows the lattice/mesh beat (rms 0.58), irrelevant on a dx = 0.5 M
  mesh where the sites sit on the cell centres (core's test 1: rounding).
- L8 holds within 0.17 per cent (run A-20261115-130948-5a2b58a): conformal-time coordinate
  times 13.823 (turnaround), 49.506 (core at tau = 44.349), 54.964 (crunch); geodesic
  slicing reaches the step limit at cfl 0.25 at tau = 42.30; four cfl stages, 0.15
  card-hours; SR-2 0.16 card-hours. First trapped sphere refined: R_i = 2.742, m = 0.0805.

### Session summary

did: re-checked the five helper packages from their artefacts (L1-L8); normalized and
committed all run manifests; created the worktree venv; wrote data set 2t and the
predictions of the first two scouting runs; G0 evidence, open list and checklist; G1 status
and checklist; lead's decisions in `scope/SCOPE.md` section 10; risks; seven outbox messages.
found: every helper number reproduces; the two independent generators (expball, core) agree
to rounding; two amplitude conventions differ by the factor e (SCOPE.md 10.1); the source
paper's OS horizon-mass error is <~ 1e-3 (main.tex:945, 1484); geodesic slicing needs a
shrinking step near the crunch.
changed my mind about: the order of the brief; the threshold line goes to the periodic box
(proposal to orch), the ball keeps the G2 tests.
open: REPORT.md of stage/G0 could not be written (the session's harness refuses report
files; content in SCOPE.md section 10, EVIDENCE.md, CHECKLIST.md); working note v0 and the
two schematics; fresh verifier; the scouting runs wait for the merge of core/id-extrinsic.
Helper journals: `scope/JOURNAL.md`, `expball/JOURNAL.md`, `criteria/JOURNAL.md`,
`newton/JOURNAL.md`, `gauge/JOURNAL.md`.

## 2026-11-15T18:50Z  session lead-wave2  commits 9290489..(this commit)  runs A-20261115-182021-6cb33de, -182210-d1478a0, -182314-bebd0cf, -182200-532a5f6, -182657-53da696, -182329-ad14d95, -182347-8ee3fcc, -182402-a46812c, -182502-dae304d, -182514-3bb6846

- prediction: written in `stage/REVIEW-wave2.md` section 0 and committed (6cb33de) before
  any check ran: every helper analysis reproduces exactly from its registered outputs; my
  own reader (`analysis/review_wave2.py`) confirms the helpers' numbers within stated bands
  (B1-B8, P1-P4, N1-N4, C1-C2); I predicted that the periodic helper's "1.5 t_H" and "45 t_H"
  were conversion errors (1.2 and 35-36 t_H) and that SR-2 at dx = M/4 would miss the eps
  bound of prediction R.
- did: closed the two dx = M/4 card runs (runreg.py finish) and analysed them with nrpic-run
  (A-20261115-182657-53da696; runs_ball/JOURNAL.md entry 6); reran every helper's analysis
  (runs_ball, periodic, newton, criteria2, verifier) from the registered outputs; wrote an
  independent reader of trajectories, histories and Newtonian moments; read the source lines
  behind the criteria2 and verifier claims; corrected SCOPE.md (10.9), the periodic DESIGN.md,
  RISKS.md, G1/STATUS.md; judged the G0 and G1 checklists, wrote G1 EVIDENCE/OPEN and VERIFY;
  posted 18 outbox messages (11 core, 3 orch, 1 kb, B, D) and acknowledged 8 inbox messages.
- found: all six reruns reproduce exactly (numbers JSON, CSV tables, results JSON, verify.json;
  PNGs byte-identical for the periodic analysis). My predictions held except my bracketed
  guess on SR-2 (its eps part of R2 holds, 3.7e-4; its turnaround part fails, +0.031 M > 0.02).
  dx = M/4: core-shell errors at tau = 16.894 fall at apparent order 3.0 (SR-1) and 4.3 (SR-2)
  from M/2; the turnaround-time error falls only from -0.022 to -0.013 M (SR-1). The SR-2
  lapse pulse is the same at three resolutions (peak 1.80, 1.86, 1.87). The time orientation of
  data set 2t is confirmed by evolution (verifier C5 limit closed). Verifier C1c and C4b are
  right: a q = 2 ball holds mu <= 0.0688 (contains the particle bracket); no horizon for
  mu = 0.045 by 250 t_H (MDPBH.tex:1102-1103). The 1707.03595 typo found by criteria2 is real
  (the source's own limit at Spin_PBH.tex:1925-1926 needs pi). nrpic_cosmo never sets
  user_ref_func (mesh_refinement.cpp:243 calls it). The KB snapshot holds all twelve S1
  references with 152 of 170 Track-A claims verified.
- corrections to earlier entries of this journal (the lines stay as written): line 94, the
  table interpolation at a sharp edge deviates from the exact step by up to 0.0855 = 1.37 H
  including the smeared jump (A-20261115-130257-a7374a4); "overshoot of about 0.1 H" was not
  what the run recorded. Line 101: the exterior K check gives 4.33e-15, not "below 4.3e-15".
- my own faults, on record: run A-20261115-182021-6cb33de ignored the time offset t0 of the
  Newtonian histories (part N void, fixed); run A-20261115-182329-ad14d95 passed
  '$NRPIC_RUN_DIR' unexpanded and wrote into a directory of that name in the worktree root
  (moved into the run directory, rerun as A-20261115-182347-8ee3fcc).
- evidence: figures looked at: runs_ball fig_resolution_summary (two versions),
  sr2_n256_horizon, sr1_n256L32_fields; periodic fig_scouting_histories, fig_t1_solve_change;
  newton fig_newton_scan_summary, fig_newton_gr_range; my fig_review_wave2 (two versions).
- changed my mind about: the reason for the periodic box (the ball can hold the particle
  bracket at q = 2; the box is chosen because it uses the source's data unchanged); data set 2t
  as the G2 horizon case (its first horizon is too small; a data set with a horizon of several
  M is needed); the turnaround time as the G2 convergence measure (the shell radius at fixed
  proper time converges cleanly, the parabola estimator of the turnaround time does not).
- open: a slicing that reaches a horizon (core); C18 verifier and C11 data-flow schematic;
  note Sec. IV with the wave-2 runs; data set 2h.

## 2026-11-21T07:55Z  session lead-batch2b (wave 3)  commits db43e4c0..(see end of entry)  runs (see end of entry)

Lead of A-emd-pbh in batch 2b. No lead session ran between 2026-11-15 and now (the wave-2b
lead did not return). Packages finished since then: the G1 verifier (wave 2b, run
A-20261119-142905-c813c01), szekeres (wave 3a, 14 runs), g1close (batch 1), the G1 gate review
(batch 2a). Cut on 2026-11-20 14:33 PST and not resumed in this batch: verify_bh, szekeres
round 1, periodic_threshold. Running beside me in this batch (same worktree, own commits):
runs_ball and conv_ball. State found: tree with four uncommitted periodic_threshold files
(left alone); no card job of A in `squeue`; two stranded local runs whose processes had ended
with exit 0 (`.nrpic/result.json`): I closed them with `nrpic-run finish`
(A-20261120-223123-f436c39 periodic P0L data, A-20261120-223422-8cc4241 Szekeres files).

### Predictions of the lead's re-check (written before any of it ran)

Rerun code checked first: no script, module or reference these reruns call changed since each
run's commit except two docstrings of `szekeres/szekeres/model.py` (`git diff --stat`).

- L1. G1 verifier, `stage/G1/verifier/run_all.py` rerun into my run directory: all four parts
  and the schematic exit 0; every number of `ledger.json`, `criteria.json`, `newton.json`,
  `ball.json` (and the two `*_recomputed.json`) equals the registered run's to 1e-9 relative;
  tallies 39 confirmed / 1 not confirmed / 2 wrong (ledger), 19/19, 17/17, 12/12. Refuted by
  any larger difference or another tally.
- L2. g1close `check_findings.py` rerun: `findings.json` equal to that of
  A-20261120-222454-d16dbc6; the band holds 9 of 14 Newtonian points. Refuted otherwise.
- L3. g1close `wave1_sha256.py` rerun: the same 55 files with the same sha256 as
  A-20261120-222620-0304d9d (nothing changed since). Refuted by any change.
- L4. Gate reviewer's `review_checks.py` (script in scratch, sha256 4d72c147... as its manifest
  records) rerun: checks A-F give the values of A-20261121-064537-2bcf310; 10 of 10 raw files
  match their checksums.
- L5. Szekeres `run_ltb_limit.py`, `run_dipole_order.py`, `run_error_budget.py` rerun (figure
  directory redirected so that no tracked figure is rewritten): JSON equal to
  A-20261119-151501-9cff966, -151501-3e344a4, -153842-a1db5d6 to 1e-9 relative.
- L6. Szekeres unit tests: 15 pass.
- L7. Own reading of the raw history `N32/szk.cstat.hst` of A-20261119-152010-94a9461: the first
  record with a non-finite or sentinel (1.8e308) value lies at tau in (24, 28] (the package's
  claim "fails between tau = 24 and 28"). Refuted outside that interval.
- L8. Szekeres file run A-20261120-223422-8cc4241 (which I closed): `prep_ppc1.json` gives a
  predicted relative E error of the deposit below 1e-14 at every N, and total rest masses at
  N = 32..256 that agree to 1e-2 and approach each other with N. Refuted otherwise.
- L9. Periodic P0L data run A-20261120-223123-f436c39 (which I closed) against the helper's
  prediction D3 (`periodic_threshold/JOURNAL.md`): residual below 1e-10, c in [0.05, 0.2],
  delta_N max 0.10-0.14, alpha_min 0.78-0.82, no inner solve at the 60-iteration limit. (I read
  its log while closing it, so this is a check of the helper's prediction, not a prediction of
  mine.)

### Outcomes L1-L9 (runs A-20261121-075605-351d611 and its repeat A-20261121-075933-338a6ff)

All nine hold. Every rerun is bit-identical to its registered run (L1-L5: twelve JSON files,
1 375 numbers and 680 strings, no difference); the Szekeres tests pass 15 of 15; the N32
Szekeres history is last finite at tau = 25.0 and non-finite from 26.0; the Szekeres files
conserve the rest mass to 2e-10 between N = 128 and 256 with a deposit error of 1.2e-16; the
P0L data meet every bound of D3 (residuals 6e-12 and 1e-11, c = 0.088, delta_N 0.118,
alpha_min 0.805, at most 32 inner iterations). My own fault, on record: the first run's figure
had an empty panel (every difference was exactly zero, below the axis floor); the repeat
draws the zero differences as markers. Figures looked at: fig_review_wave3 (second run),
szekeres fig_code_geodesic, fig_dipole_order, fig_mesh_constraints, g1close
fig_g1close_findings. Per-package verdicts: `stage/REVIEW-wave3.md`.

A wrong judgement of mine, corrected before it left the review: I first wrote that the
fixed-box job A-20261120-223310-a9ce31a (1 min 28 s) "probably failed early"; its status file
and logs show all three members reached t = 24 with rc = 0 (30 s each on the card).

### Predictions L10-L13 (runs_ball finished during this session; written before its re-check ran)

runs_ball closed its runs and analyses at 00:29 PST (its journal entry 20). Re-check from the
registered outputs, with the figure directory redirected to my run directory:
- L10. compare.py and fields.py on BH-1R as in A-20261121-080558-02c3188: `bh_smr_numbers.json`
  equal to 1e-9 relative. Refuted by a larger difference.
- L11. excision.py, turnaround.py --breakdown and compare.py --line-hmax as in
  A-20261121-081153-b92c08c: `excision.json`, `bd/turnaround.json`, `bh_smr_numbers.json` equal
  to 1e-9 relative.
- L12. Own reading of `bh_smr/ball.horizon_summary_0.txt` (A-20261119-164634-f1fe887): the first
  converged search is at t = 10.875 with area mass 0.701 and mean coordinate radius 0.44 M, and
  every later search converges (no NaN row after it: a persistent horizon, entry 12's claim).
- L13. Own reading of `bh_n256/ball.horizon_summary_0.txt` (A-20261119-144419-13d5601): every
  search of BH-1 at uniform M/8 returns NaN (entry 11, B2).

### Outcomes L10-L13 (run A-20261121-082814-6fadb30; figure fig_review_runs_ball looked at)

- L10 holds for every value, refuted on structure: the 1 652 numbers of `bh_smr_numbers.json`
  equal those of A-20261121-080558-02c3188 exactly; the rerun has three keys more
  (`finder_g2`, `line_hmax`, `line_light_speed`), which compare.py gained in commit ebe70b41
  after that run. I did not foresee the code change.
- L11 holds: `excision.json` (2 396 numbers), `bd/turnaround.json` (53), `bh_smr_numbers.json`
  (2 678) identical to A-20261121-081153-b92c08c. The rerun's exit status 1 is my own fault:
  I pointed `--figdir` at the output directory, and compare.py's copy of its figures then
  failed with SameFileError after the JSON files were written.
- L12 holds: BH-1R's first converged search at t = 10.875 (area mass 0.70106, mean coordinate
  radius 0.4425 M); all 41 later searches to t = 15.875 converge; the mass falls to 0.686 near
  t = 11.4 and then grows to 0.708. runs_ball's figure `bh_smr_horizon.png` (looked at) puts
  the finder mass within 1e-3 of the exact mass on the same slice from t of about 11.7 on, and
  2e-2 above it at the first detection.
- L13 holds: all 64 searches of BH-1 at uniform M/8 return NaN.

### End of the session (lead, batch 2b), 2026-11-21 ~00:50 PST

- did: re-checked every package finished since 2026-11-15 from its registered outputs (G1
  verifier, szekeres, g1close, gate review; runs_ball when it finished during the session):
  runs A-20261121-075605-351d611, -075933-338a6ff, -082814-6fadb30; closed the two stranded runs
  of cut packages; wrote `stage/REVIEW-wave3.md`; closed C20 (STATUS, JOURNAL, HANDOFF, RISKS);
  decided C18; re-collected, verified (full, with checksums) and reported stage G1; extended
  WRITING_GUIDE exception 1; copied the reviewer's script into the package; posted six outbox
  messages (orch 3, core 1, kb 1, B 1) and acknowledged 16 inbox messages.
- found: every rerun is bit-identical to its registered run (16 JSON files); my predictions
  L1-L13 hold, L10 only on values (three keys added to compare.py after the run). BH-1R has a
  persistent apparent horizon from t = 10.875 whose mass follows the exact slice mass to better
  than 1e-3 after t ~ 11.7 (runs_ball, re-checked). Every deck of the track carries
  hmean_tol_0 = 100, which core reports can stop the finder; BH-1 at M/8 never converged.
- evidence: figures looked at: fig_review_wave3 (second run), fig_review_runs_ball,
  bh_smr_horizon (L11 rerun), szekeres fig_code_geodesic, fig_dipole_order,
  fig_mesh_constraints, g1close fig_g1close_findings.
- changed my mind about: the fixed-box card job (1 min 28 s is a complete run, not an early
  failure); the Newtonian energy drift (core names its cause: deposit and gather kernels
  differ); the waiver I asked for the runs_ball manifests (not needed, they were closed).
- my faults, on record: an empty figure panel in the first re-check run; a SameFileError in the
  runs_ball rerun from my own `--figdir` redirect; a first wrong judgement of job 4748.
- open: G1 sign-off (orchestrator); verify_bh, szekeres card series, periodic_threshold
  (cut, not resumed); conv_ball card job 1 queued (Slurm 4776, run A-20261121-075926-d10c2c1).
- card-hours this session: 0. Commits 0f5972c4 .. (this commit).

## 2026-11-21T20:55Z  session lead-batch5 (wave 3)  commits 349447ac..(this commit)  runs (see end of entry)

Aim (decision 0025 items 4-5): leave the cards loaded with this owner's long runs, registered and
chained, with a HANDOFF from which a later session reads them.

- Periodic job 4799 (run A-20261121-131600-02b5d41) closed: failed, exit 3 (guard) at t = 4.815
  (P0L) and 15.076 (S1L). Own reading A-20261121-203120-eaba95f (figure looked at): norm(H) jumps by
  ~1e4 at t = 2.506 in both members. Predictions P3, P4, S1, S2 refuted (periodic_threshold journal
  entry 20:44Z). Decision: no periodic long run; request to core; note to B.
- verify_bh's open point, as far as it decides runs: horizon masses are judged on the median over
  detections (first detection +2e-2 at BH-1R, +4.5e-2 at conv_ball B); the clock item is REFUTED
  as its section 4 recommends; the slice-or-finder question stays [TO VERIFY] and the scan writes
  the dumps that answer it.
- New package threshold_ball. Reasoning [JUDGEMENT]: the top-hat core of the ball always traps
  before its crunch, so the spherical scan has only the finite-duration threshold of SCOPE
  section 3; t_end = 45 M gives the exact bracket delta_c in (0.40, 0.42]. Design run
  A-20261121-202520-3164672, data A-20261121-202812-cae4436, smoke tests A-20261121-203156-d094c56
  (FAILED: `diagnostics` not declared in conv_ball's decks; my oversight, fixed by package decks)
  and A-20261121-203211-6d3ce73 (exit 0). Predictions T1-T6 committed (c48bd33b, 12:41:43 PST)
  before the first submission (12:41:49).
- Sequencer started (pid 2666191), queue of 12 card runs (model 15 card-hours, 32.7 requested).
  Submitted by it: A-20261121-204149-c48bd33 (Slurm 4838, B-d0.42), A-20261121-204250-0bf45c7
  (Slurm 4845, B-d0.40), both PENDING at 12:45.
- Posts: core periodic-relaxed-lapse-blowup, core bh1r-inte-deficit-two-levels, B-emd-gw
  periodic-spherical-test-status, orch cards-loaded-threshold-scan; acks: kb
  re-szekeres-conformal-flatness, orch release-core-v0.6.
- Gates: G0, G1 signed; G2 not ready for review (scan running; second agent owed on conv_ball's G2
  reading; schematic names core-v0.3).
- Card-hours used this session: 0 (two chains pending). Processors: 1-4 cores for about 8 min.
- Runs: A-20261121-202520-3164672, A-20261121-202812-cae4436, A-20261121-203120-eaba95f,
  A-20261121-203156-d094c56 (failed), A-20261121-203211-6d3ce73; card A-20261121-204149-c48bd33,
  A-20261121-204250-0bf45c7 (pending).

## 2026-11-21 15:11-15:30 PST, batch 7 (short lead session, decision 0027 items 2 and 6)

Aim: three things only. (1) Post periodic_diag's request to core; (2) the periodic deck at
cfl_number 0.5 and the corrected periodic job into the sequencer's queue; (3) HANDOFF.

- Posted `outbox/20261121T231546Z__to-core__periodic-gamma-driver-step.md` (type request; the
  draft of periodic_diag unchanged, one closing paragraph added). It closes our request
  periodic-relaxed-lapse-blowup (20261121T204327Z): core need not answer that one.
- `periodic_threshold/inputs/peak_leak.athinput`: cfl_number 1.0 -> 0.5, header CORRECTION
  (cause, run ids, margin gt^xx <= 1.9). The only periodic deck of this owner with a Gamma-driver
  and a step above 0.6: peak_smr, peak_smr4, peak_amr and the Szekeres decks run zero shift at
  0.25, punc_box16 (nrpic_cf) runs 0.25; the ball decks (threshold_ball, conv_ball) run 0.25 with
  the Gamma-driver. periodic_diag's diag_uniform decks keep 1.0 on purpose: they are the
  reproducer of the instability (G0) handed to core; their cases set cfl on the command line.
- Prediction before queueing: periodic_threshold/JOURNAL.md entry 2026-11-21 23:15Z (Q1 no jump
  of norm(H) by more than 10x between history records in t in [1.5, 6], H_max < 0.1 to t = 5,
  level-4 step <= 0.5 dx, no grid-scale pattern in beta^x / alpha lines; Q2 no guard stop
  before t = 20; Q3 about 0.17 s per step, P0L ~41 min, S1L ~65 min within 2x; then P1-P4, S1-S3
  of 13:20Z unchanged). Refuted by a job-1-like jump or guard stop at a later time, grid-scale
  growth on level 4 or at a level boundary; a late failure where gt^xx > 1.9 at the centre
  refutes the margin, not the remedy. The remedy is tested on the uniform mesh only; this job is
  its test on the refined mesh. Committed (aa254891) before the lines can be submitted.
- Queue: lines 14 (P0L, chain, 2.0 card-hours requested = 2 segments) and 15 (S1L, chain, 3.0 =
  3 segments) of `threshold_ball/queue.txt`, release core-v0.6, --package periodic_threshold,
  data files checksummed as inputs (same sha256 as job 1). Both members run on the refined mesh to
  a horizon (P3: expected at coordinate 80-130 < tlim 140; S2: 97-213 < tlim 220), within the
  allotment (G2: 5.51 used, 3.93 reserved, 50.56 left; the whole queue asks 37.6, model 16.8).
  Dry runs of both lines through nrpic-run passed (clean package, inputs, 2 and 3 segments).
- Mistake on record: I first inserted a comment line at line 3 of queue.txt, which shifts the
  line numbers that done.txt keys on (old line 4 would have been resubmitted as line 5). Removed
  within a minute, before any submission (both A-jobs were pending, so the sequencer did not act;
  sequencer.log shows no entry after 12:42:50); the note now sits at the end of the file and says
  that new lines go at the end only.
- Not done (task: three things only): no review, no stage package, no RISKS update, no analysis.
  Inbox: 0 unacknowledged. Card-hours used: 0. Processors: none.

## 2026-11-24 04:51-07:30 PST, batch 11 (lead; analysis round of the card runs, decisions 0026, 0027, 0030)

First analysis session of this owner since the cards were loaded (decision 0030 item 5 put A's
round after the reset; A had no session in batch 10a). Commits a123ee24 (merge of main) to the
end of this session; runs listed below. Pause flag absent at every check.

Did:
- State: the batch-5 sequencer had submitted all 13 lines and ended normally (2026-11-23 10:40).
  Eleven runs had ended (ten DONE at tlim; the A-mesh batch exit 3 at the guard); two were cut by
  the preemptions of 2026-11-23 and closed FAILED with MAX_SEGMENTS reached: C-d0.42 at t = 42 of
  51, S1L at 66 of 220. Both continued in place from their newest restart (same run ids, notes in
  the package journals first), Slurm 5150 and 5149, PENDING. All other runs closed with
  nrpic-run finish (7.32 card-hours recorded for the eleven plus P0L).
- Periodic job 2 judged (periodic_threshold journal 2026-11-24): the cfl 0.5 remedy holds on the
  refined mesh (Q1a, c, d, Q2, Q3; A-20261124-130507-10510ac); P0L ran to 140 but no horizon was
  found (P3 refuted); F1 (A-20261124-131430-d1a2ee6): the slice traps only from t = 132, at
  coordinate r 0.075 under four finest cells; F2 (A-20261124-131232-e7b58f8): the finder converges
  from no start radius. Posted to core (refined-mesh-cfl05-result). Follow-up P0L6 on six levels
  queued with D0-D5 (D0 smoke A-20261124-133457-9264c61 passed).
- Threshold scan judged (threshold_ball entries 3-10): analysis A-20261124-131120-5c974ce. T1-T3
  hold; the code's finite-duration threshold on mesh B is 0.41033 against the exact 0.41026
  (A-20261124-140131-48c636c). T4 holds only through guard stops on mesh A; T5 and T6 partly
  refuted. The first-detection mass excess is in the slice, not the finder (verify_bh's open
  point closed). Follow-up C-d0.40 queued (T7; nestC data A-20261124-133456-2d00507).
- Constraint floor (G2 item C3): K (A-20261124-132249-2e6b5f2), K2 (-132342-d5dc06e) and K3
  (-134637-bd0d6eb) refuted: the early constraint norms fall with neither mesh nor particle
  number and are not localized at refinement boundaries or density jumps. K4 (step and source
  extrapolation) runs on processors at the end of the session.
- A-mesh guard stop: G1 (processor restart from t = 44) repeats the card stop exactly; G2 (no
  lapse_leak) stops 0.5 M later at another cell; G3 see threshold_ball entry 5 outcome.
- Stage: interim G2 package (collect, checklist judged: 9 PASS, 10 OPEN, 1 FAIL; EVIDENCE, OPEN,
  report; verify: all checks pass except open runs). REVIEW-wave3 section 7. RISKS rows 27-28
  updated, 31-35 new. Sequencer now logs why it waits (decision 0030 item 4); sequencer_b11 started.
- Outbox: core refined-mesh-cfl05-result (info); orch constraint-bound-ruling (request). Inbox:
  three messages acknowledged (kb refutation and Szekeres locators; core's two answers).

Changed my mind about: (1) mesh A at threshold: I predicted it could not hold a horizon; it finds
it and then the run dies at the guard; (2) the constraint floor: I expected mesh truncation or
particle noise; it is neither, and not localized; (3) the periodic finder: the failure is not the
initial radius alone, the horizon sits under four cells.

Mistakes of my own, no damage: a constraint-ratio range first written as 1.6-3.8 (it is 1.6-5.9),
corrected before use; a `git commit -am` that could have swept a manifest of the finish loop (it
did not; later commits path-limited).

Stopped at 06:19 PST on the pause flag (five-hour window at 80 per cent): nothing new started.
Still running by itself: processor run A-20261124-132016-ecf12c3 (G3, ~20 min left), its manifest
open. Not started: K4 (threshold_ball entry 10, command written there). Card jobs 5149, 5150 PENDING;
sequencer_b11 (pid 207327) waits for them, then submits P0L6 and C-d0.40.

## 2026-11-24 13:30 PST, batch 12 (short session): card runs handed to the shared queue

Aim, one only: decision 0033 (cap of five queued jobs of the account) and the shared queue
`harness/bin/nrpic-queue`. No analysis, no review, no stage package. Merged main first.

Found (sacct from 11:30, chain events, sequencer state): the orchestrator's cancellation at 11:57 PST
hit two pending segments of this owner, 5177 (S1L, A-20261123-025907-97bab8d) and 5178 (C-d0.42,
A-20261122-173202-f98c79f). Both chains had computed in segments 5149/5150 (09:43-10:33 PST, wall-clock
stops at t = 198.7 of 220 and t = 45.96 of 51; newest restarts peak.00016.rst and ball.00020.rst).
So neither run was closed as stopped: both are continued in place. The sequencer (pid 207327) is gone;
its done.txt is empty, so queue_b11 lines 1 (P0L6) and 2 (C-d0.40) were never submitted or registered.

Done: `threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS> [--dry-run]` (one job, same run,
exe cmp-checked, deck checked against chain/input.athinput, refuses outside the dispatcher; records the
continuation in the manifest notes and commits that path). Dry runs on both chains printed the
expected submit_chain.sh lines; the refusals outside the dispatcher and with no segment left fired;
the notes writer was tried on a scratch copy of a manifest (other fields unchanged, bytes reproduced).
Queue entries: q0012 a-cd042-cont (p2), q0013 a-p0l6 (p2), q0014 a-cd040 (p2), q0015 a-s1l-cont (p5);
p2 for the runs that stage/G2/OPEN.md items 2 and 3 wait for. No --after (no dependency). The
predictions written before these runs stand unchanged (threshold_ball entries 1 and 8: T4, T7;
periodic_threshold 2026-11-21 13:20Z: S1-S3; 2026-11-24 13:40Z: D1-D5).
Not done (outside this session's aim): judging and closing processor run A-20261124-132016-ecf12c3
(ended exit 0 at 06:31 PST); K4.

## 2026-11-25 03:46-05:00 PST, lead of batch 17 (about an hour)

- q0012 a-cd042-cont ended DONE (job 5216, t = 51). C-d0.42 (A-20261122-173202-f98c79f) closed with
  nrpic-run finish; analysed with the registered analyse.py (A-20261125-115027-17b419e) after restating
  the rule of entry 1 (threshold_ball entry 11, committed before the analysis). Outcome: black hole by
  the rule (163 of 163 searches from t = 45.906), tau_det 43.705 < 45: the mesh-C upper end of the
  bracket holds. T4 mesh-C half REFUTED as written (ddet -0.0135 vs bound 0.0075; dmmed +2.36e-2 vs
  1.4e-3); the measures were not comparable (search quantum; unequal reference windows), shown by a
  common-window measurement made after seeing the figures (A-20261125-115550-fe60ff1: 2.1e-3 vs 5.2e-3).
  A first run of that script (A-20261125-115530-a4f7dcd) had a NaN defect; fixed, kept on record.
- Queue: q0014 (C-d0.40, 14 card-h) removed: no G2 item waits for it (T7 untested, on record). Added
  q0040, q0041: the Szekeres card series (C1 iii), v0.7 executable, predictions P17-P21 standing
  (szekeres entry 10). q0013 (P0L6, C1 ii) and q0015 (S1L, SCOPE's triaxial phase-1 G2 criterion) kept.
- Stage G2: collect (20 items kept), CHECKLIST evidence for C1, C3, C7, C19, C20; OPEN.md rewritten
  item by item with the queue entry per item; verify (--no-checksums) and report rerun. Not complete.
- Inbox: eight info messages acknowledged (kb sources, core step limit dt_gauge and its refined-deck
  result, SIGTERM restarts, release v0.7). Outbox: request to orch (oblate/prolate row, C18 verifier).
- Not done: K4; closing A-20261124-132016-ecf12c3 (G3); threshold_ball/README.md.

## 2026-11-25 07:04-07:25 PST, lead of batch 19 (about an hour asked)

- Merged main; read decisions 0039, 0040, the orch note on the finder's summary file and the fresh verifier's
  report stage/G2/VERIFIER-C18.md.
- C18: predictions P12a-d written and committed before the analysis (threshold_ball entry 12); registered
  analysis c18_answer.py (A-20261125-151126-7f79a83; two failed first attempts kept: a member without a status
  file, then the figure). P12a, P12b hold; P12c, P12d refuted. The verifier is right on the masses: README
  medians near threshold lie outside the bracket the tracked particles allow; A medians were built on repeated
  summary rows. READMEs of conv_ball and threshold_ball corrected; CHECKLIST C1 (time measure), C2, C7, C8, C18.
- K4 closed (nrpic-run finish) and judged (A-20261125-150851-5545f8e, fig_k4.png): K4a-c hold. Noted that
  0039 item 2(c) calls K4 the smoothed-edge test; it is not; C3 stays FAILED; request to orch.
- A2: decided that S1L serves (prediction written first, periodic_threshold JOURNAL 07:15 PST); analysis
  a2_crossing.py (A-20261125-151629-bb77171, clocks added A-20261125-151715-66f198f): z first (holds), time
  refuted (6.1-6.4 t_H against [3.4, 5.0]).
- Stage G2: collect, verify, report; REVIEW-wave3 section 9; OPEN.md rewritten. Inbox: 4 acknowledged. Outbox:
  info c18-answered-k4-a2, request c3-smoothed-edge-test.
- Not done: Newtonian control of A2; smoothed-edge test; reading P0L6 and Szekeres (still in the queue).

## 2026-11-25 07:54-09:10 PST, lead of batch 20 (processors only; decision 0040 items 6, 7)

- Merged main (0040 items 6-9). Predictions first, committed before every run: threshold_ball entry 13 (C3S a-e,
  amended before any AthenaK run when `--edge-w` proved inadmissible on data set 3; then D and F) and
  periodic_threshold 2026-11-25 08:10 PST (second derivation of the Zel'dovich reference; AZ1, AZ2).
- C3: data S1, S2 (smooth_tophat; prep_bh.py gained --profile); t = 0 slices on M/16, M/32; test D (cloud), F1
  (CIC). Outcomes: (a) refuted, (c) holds, (e) as predicted, D holds, F1 holds. The floor is the jumps (momentum)
  and the PCS deposit at refinement boundaries (Hamiltonian). C3 stays FAILED as written. Runs:
  A-20261125-160221-b68396f and -160306-280d150 (failed, on record), -160436-462452d, -160633-594a474,
  -160849-8c01b54, -161039-cb046d7, -161154-62ce3dc (running), -161248-eecc672. S1-A and S2-B (PCS) stopped by hand
  (PIDs 2597153, 2597154) to keep six cores. Figures fig_edge.png (two versions) and fig_edge_d.png looked at.
- A2: N-z (Newton, Zel'dovich velocities) crosses at 4.55 t_H, Zel'dovich 4.35, S1L 6.35: AZ1 narrowly refuted
  (band edge 4.5); the reference, clock and reader are confirmed to 5 per cent by a run that could have failed;
  S1L departs from 1-2 t_H on. Runs A-20261125-160633-e38d321 (N-f, N-z128 continuing), -162905-d0ef1d7,
  -162951-bb0fb26; fig_a2_crossing.png, fig_a2_compare.png looked at.
- P0L6 (q0013): chain not ended (Slurm 5296 pending), the find at t = 118.1 not read (task condition).
- Stage G2: collect, verify (--no-checksums: six cores busy; FAIL only on the five unfinished runs), report.
  CHECKLIST C1 (A2) and C3, OPEN.md, EVIDENCE.md, REVIEW-wave3 section 10. Outbox: core
  pcs-deposit-refinement-boundary, orch c3-smoothed-edge-result. Inbox: nothing unacknowledged.
- Brief analyses (seconds) ran on a seventh core while the six run threads were busy.
- Later in the session: F2 REFUTED on M/16 (A-20261125-165215-e3fe168: S2 with CIC 0.129 at t = 1; PCS twin 0.53 at
  t = 4): the evolution rebuilds the floor; the mesh leg S2c-B decides (running). AZ2: N-f crosses at 0.43 t_H
  (A-20261125-165125-1640161): direction holds, band refuted. Consequence as fixed: the lag of S1L is not in the
  reference, clock, reader or initial positions; relativistic evolution or coordinates, not named further.
  Outbox: info c3-f2-refuted to orch.

## 2026-11-25 18:17-18:55 PST, lead of batch 23 (analysis round; no card time)

- Merged main (0041, 0042). Closed every ended run before reading it (`nrpic-run finish`): S2c (completed), the PCS
  twin (failed, exit 143: two members stopped by hand in batch 20), N-z/N-f/N-z128 (completed), Szekeres N64/N128
  batch (failed: guard stops, exit 3), P0L6 chain (completed, 4.87 card-hours), Szekeres N256 chain (stopped: the
  queue entry ran one segment, tau 21.2 of 40).
- Predictions written and committed before any reading: threshold_ball entry 14 (G, the C3 mesh leg) and
  periodic_threshold 18:21 PST (A2X, a crossing measure free of the coordinates).
- C3: G REFUTED (A-20261126-022624-c663e0f): orders 1.5, 1.07, 0.34, 0.36 at t = 0.25-1; C3 stays FAILED; a defect
  to explain under 0039 2(c).
- A2: A2X (i) holds; (ii) as written not decidable (the dust-clock bound from snapshots is empty; three runs kept);
  the probe column turned out to be a coordinate point's clock (source read; prediction PC, A-20261126-023551-f800cf5:
  reading withdrawn), but the central particle is at rest and a vertex of the crossing cells, so its proper time
  on the last uncrossed slice is >= int alpha_min dt = 5.99 t_H. The lag is not a coordinate effect. N-z128 crosses at 3.62 t_H (AZ1 second clause refuted): the 64^3 Newtonian control was late
  by 26 per cent. No card member queued. Runs A-20261126-022220-99b7be8, -022338-0edc27c, -022438-a08cc5f,
  -022545-5af99fb, -022631-dafbb4f; fig_a2x.png, fig_a2_compare.png looked at.
- P0L6: D1, D5 hold; D2, D3, D4 refuted; the one "found" at t = 118.1 is a false acceptance (status file read
  critically); finder stalls on a resolved horizon from t = 136 (A-20261126-022753-f9e9c40; three figures looked at).
  Outbox to core: finder-false-accept-and-stall-p0l6.
- Szekeres: the three-member analysis was too slow (~1 h per N256 dump) and was stopped by hand and closed
  (A-20261126-022804-0bc68c2, stopped), and so was the in-session N64/N128 run (A-20261126-023242-f3f0578, ~15 min
  per N128 dump); both readers now run detached (A-20261126-024724-425ed7f, A-20261126-023245-1dd80ad). P17 refuted
  for N128, holds for N64; P18 holds for N64 at tau 10 (szekeres entry 11).
- Inbox: B's gr-particle-mass-weight acknowledged (it is the reading of AZ2's N-f: psi^6 masses read as density).
  Outbox to orch: g2-state-after-batch-23 (four rulings asked).
- PC (A-20261126-023551-f800cf5): the 'probe particle' was a misreading (source: the probe is a coordinate
  point); the central particle is at rest, so int alpha_min dt bounds its proper time: crossing after 5.99 t_H on
  a crossing worldline. Correction posted to orch (a2x-probe-correction).
- Stage G2: collect, verify --no-checksums (FAIL only on three unfinished runs: S1L chain awaiting q0015 and the
  two detached Szekeres readers), report with the decision text; CHECKLIST C1, C3, C19, C20; OPEN.md rewritten;
  EVIDENCE rows; REVIEW-wave3 section 11. G2 not listed as complete: four rulings asked, note work follows them.
- Processors: up to four cores at a time (load 87-97). Detached at the end: A-20261126-024724-425ed7f,
  A-20261126-023245-1dd80ad (one core each).

## 2026-11-25 19:17-19:50 PST, lead of batch 24 (short: queue the two card runs of decision 0043 items 1(c), 1(d))

- Merged main (0043). Pause flag absent throughout. No review, no stage package, no note (as asked).
- Predictions first, committed before any run (f1060e7ad): szekeres entry 12 (P17 for N256 as written; new P24 on the
  shell K error at tau 30 and 40) and periodic_threshold 19:25 PST (A2H: the half-amplitude member's first crossing
  in [12.5, 15.2] t_H under the candidate, 10.2 t_H under the linear relation with Newtonian dynamics, 12.3 for
  first-order Zel'dovich, 16.3-21.2 if the lag does not depend on the amplitude; refutation bands written there).
- `threshold_ball/scripts/continue_chain.sh` now appends the `continuations` record nrpic-run reads (decision 0039
  item 5; tested on a copy of the N256 manifest; dry run of the N256 continuation passes).
- Queued q0067 `a-szk-n256-cont` (priority 2): N256 chain A-20261125-231808-0784bc9 continued in place from
  rst/szk.00005.rst (tau 21.2), MAX_SEGMENTS 3; field dumps 3 and 4 at tau 30, 40 (no overwrite of dumps 0-2).
- Data of the half-amplitude member: A-20261126-032537-f1060e7 (mu = 0.15; D-h holds except the clause on the solve
  change, c = 0.014 below the predicted 0.03-0.14: refuted as written). Processor smoke test A-20261126-032800-48a3825
  (v0.7, 4 cycles): starts, finite, finder status file written; first step 2.83e-3 against the predicted 3.36e-3:
  SM-h's step clause refuted (the light speed at the shallower peak, alpha psi^-2, is 1.21 times larger).
- Queued q0068 `a-s1l-half` (priority 2): S1L-h, peak_leak.athinput unchanged except tlim 220, snapshots every 5,
  restarts every 30; card build v0.7; --gpu-hours 2.0 (two segments).
- Closed the ended N64/N128 Szekeres reader A-20261126-024724-425ed7f (completed) and committed its four figures
  unread (P18-P21 at N128 are judged by the next session with A-20261126-023245-1dd80ad's).
- Inbox: acknowledged B gr-particle-mass-halos (the a2 readers use positions only) and orch finder-diagnostics-in-continued-runs.
- Card-hours used this session: 0 (both entries waiting). Processors: one core for ~20 min (load 79-111).

## 2026-11-26 13:19-14:30 PST, lead of batch 28 (judge q0067, q0068, H and the Szekeres readers; assemble the G2 package)

- Merged main (core-v0.8, rulings 0044-0045). Pause flag absent throughout. Closed with `nrpic-run finish` before
  reading: A-20261126-023245-1dd80ad (reader), A-20261126-024922-97a2f14 (C3 particle leg), A-20261125-231808-0784bc9
  (N256 chain incl. continuation, 1.60 card-hours total), A-20261126-125306-0653547 (S1L-h, 1.18 card-hours).
- Judged by the rules written before the runs (figures looked at): A2H HOLDS (periodic_threshold 13:36 PST; crossing
  (13.85, 14.36] t_H); H holds for the evolution, its t = 0 clause REFUTED (threshold_ball entry 15 outcome); P17
  completion holds for N256, its lapse clause REFUTED on N128/N256 (round-off 1.4e-15 per cycle); P18 holds N64/N128,
  REFUTED N256 at tau 10 (better than predicted); P19, P20 hold to tau 20; P21 REFUTED at tau 20 (szekeres entry 13).
- C3 (0043 1(a)): sampling excluded by the x8 leg; cause UNEXPLAINED; retest after core's deposit fixes (OPEN.md).
- Script defects found and fixed with reruns: edge_compare.py figure without the x8 members; a2 scripts drawing S1L's
  band and labels for S1L-h. Old runs kept on record.
- G2 package: note v2 Sec. "Verification of the code paths" (Figs. ladder, ball convergence, Szekeres mosaic; Table V
  from ledger_g2.py), architecture schematic on core-v0.8; registered runs A-20261126-213903-08eaf25 and
  A-20261126-214059-b32377a; compiled, checker clean but for dictionary preferences; RERUN.md, VERIFY, OPEN.md,
  CHECKLIST judged (C1, C3 FAIL on record; C18 OPEN); stage verify and report run (see STATUS).
- Detached at the end: Szekeres N256 readers A-20261126-212138-49b9a2d (tau 30) and A-20261126-212141-7eeb046 (tau 40),
  one core each, P24 for the next session (entry 14).
- Card-hours used by this session's submissions: 0 (nothing queued). Processors: up to 5 cores (load ~50).

## 2026-11-26 15:30-16:05 PST, lead of batch 31 (processors only, 0 card-hours; after the failed G2 review)

Gate G2 NOT passed (decision 0047). Did, in the order the task set: (1) the finder of core-v0.8 on the restart files of
P0L6 and S1L (predictions FP0-FP8 first, periodic_threshold JOURNAL): P0L6's horizon found at t = 140 with 4000 flow
iterations from the deck radius (6.309 at r 0.104; line 6.28 at 0.103), S1L's at t = 220 only from r 0.16 (10.73 at
0.161); no acceptance without a trapped round sphere; first trapped round spheres P0L6 (130, 140], S1L (180, 190].
Polishing cannot cure reason 6; the card runs failed on the 400-iteration cap. FP4 and FP6 refuted. Runs
A-20261126-233542-fd9f9f0, A-20261126-234232-84f3e98, figures A-20261126-234818-3c83420 (A-20261126-234811-9e42dae
failed on a required argument, kept). (2) C3 tests of the review, predictions first (threshold_ball entries 16, 17): no
first-step jump; the early H rise is the t = 0 momentum residual and converges (A-20261126-234222-dbf8624,
A-20261126-234642-8a4784b); with the gauge frozen and particles at rest the floor stays (line ratio 0.21 at t = 1;
A-20261126-235005-d58354f, A-20261126-235421-58014f6, A-20261126-235445-452a93a): G1 refuted; CF1 refuted as written.
(3) Records: CHECKLIST C1, C3, C9, C18 (PASS: both verifier reports, six findings answered), C21-C23 (SCOPE section 7,
open); note corrections of the review section 6 (V.A-V.D, VI, Summary, Fig. 7(a), Table V), run
A-20261126-234358-f761d8d, compiled clean; READMEs; S1-S3 of S1L judged (A-20261126-234332-ec02d47); A2X (ii)
corrected (dust clock from the snapshots, verifier's numbers); EVIDENCE, OPEN, REVIEW-wave3 section 13, STATUS,
HANDOFF, RISKS 45-47; outbox to core finder-slow-convergence-box, to orch g2-after-batch-31. The full checksum pass of
the stage check left by the gate reviewer (3fcd428, PASS, every byte read) kept beside the cached result.

## 2026-11-27 16:32-17:35 PST, lead of batch 34 (first round of the new usage week; processors, cards queued)

Gate G2 NOT passed (0047); this session worked conditions (a)-(d), predictions first in the package journals.
(b) FD (A-20261128-004123-bc1fcf8): with core's `flow = shear` and the new deck lines the finder finds S1L's horizon at
t = 190.0/198.7/220.0 and P0L6's at 140 from every start, nothing at P0L6 t = 130: met on the existing restart files
except the t = 118.1 event (no file). New deck periodic_threshold/inputs/peak_leak_f.athinput.
(c) A2Q designed (quarter amplitude: refutes the first-order class and the gradient-expansion coefficient; cannot
separate the zeta-delta relation from (aH/k)^2), data D-q held (A-20261128-003940-60a3521), smoke SM-q (step clause
refuted, queued anyway), queued q0089 (submitted 17:16, run A-20261128-011607-3e2d530).
(d) F1-F3 written, smoke SM-F held (A-20261128-004246-1c854c6), queued q0090 (waiting at 17:17).
(a) C3-G's reading withdrawn (frozen matter); R-split (A-20261128-004947-8fc6ba9): the failing ratio is dominated by
the outermost cells next to the outflow faces; OB (A-20261128-004659-f512816; reader A-20261128-010702-44edae6) holds:
faces at 32 cut that part 300-fold (its total clause refuted at t = 1); LF (A-20261128-005331-874ec88; readers
A-20261128-011658-019b3f8 failed on a figure colour, A-20261128-011717-7db1434) refuted: a level face in the matter keeps
the interior residual 2.4x higher at t = 2; OH (A-20261128-005454-eb7b26b) undecided; FR (A-20261128-011908-0e41713 after a failed start A-20261128-011804-365c88b:
overrides cannot create parameters): core-v0.6's outer-face set cuts the outer part 70-100-fold to t = 2. Failed predictions: SM-q step clause, OB total clause at t = 1, LF null, OH agreement clause; FD1's t = 180
clause untested (file mapping wrong in the prediction).
Records: OPEN.md, REVIEW-wave3 section 14, STATUS, HANDOFF, RISKS 48-51; outbox to core (b34-finder-confirmed-outer-
faces) and orch (g2-conditions-after-batch-34); core's answer acknowledged. Card-hours used: 0 (4.2 capped in queue).

## 2026-11-27 23:26 - 2026-11-28 00:40 PST, lead of batch 40 (q0090 read; condition (a) on processors; RT2a queued)

No helper package; worktree clean at start (merge of main). Predictions first in the package journals
(periodic_threshold 2026-11-27 23:45/23:47 PST; threshold_ball entries 19, 20).
(d) q0090 S1L-F: jobs completed (chain DONE, 9 segments), closed (1.063 card-hours). Reader f_read.py
(A-20261128-073739-d0bfd67 first pass, superseded-segment comparison, kept; A-20261128-073831-fce5805): horizon found
from t = 169.28 (m 5.83 -> 9.12 at 205), ratio outside it 0.514 at detection: (d) NOT met. F1 REFUTED (early find;
6 of 57 later searches at the iteration cap), F2 HELD, F3 REFUTED (history departs from S1L's at t = 50, S1L's
restart point, by ~1e-3 in alpha_min).
(a) FC (A-20261128-073120-9feebf2; reader A-20261128-080645-b3c9c7c): FC0 and FC1 held, FC2 REFUTED: the outer-face part
does not converge with the mesh with or without core-v0.6's face set (~100x lower with it). Ruling asked of orch on
what the bound of 0047 2(a) covers. RT2a decks (faces at 32 + set + region norms) smoke-tested on core-v0.9
(A-20261128-075804-b2908e4) and queued q0108/q0109 (priority 2, caps 0.5/1.2) with predictions R1-R3.
RX (restart exactness of the box deck on processors): first attempt A-20261128-074045-15a6f1e stopped by me on cost
(failed, kept); second A-20261128-074500-daf8285, HOLDS as a bound (A-20261128-082812-53d2583): continued run = straight run within 2.5e-15 on v0.6 and v0.8 at t ~ 0.02; S1L's restart step at t = 50 stays unexplained (card path or late state).
Records: OPEN.md, REVIEW-wave3 section 15, CHECKLIST C23, STATUS, HANDOFF, RISKS 52-54; acks of four messages; outbox
to orch (b40 state, ruling on (a)) and core (FC answer to item 4, restart observation). Card-hours ran: 0.

## 2026-11-28T16:40Z  session A-emd-pbh lead batch 41  commits 8ad529cec..77830556d+  runs A-20261128-160444-e6c646e, A-20261128-160446-6c171f3, A-20261128-160447-c41d66a, A-20261128-160727-0d75d4e, A-20261128-160831-6fd1da1, A-20261128-161728-cabd2c5

did: closed q0089 (S1L-q, A-20261128-011607-3e2d530, completed, 2.2517 card-hours) and q0108 (RT2a-A,
A-20261128-081045-1e001cd, FAILED at the guard, 0.0908 card-hours; marked done in the queue). Read q0108's chain log
(not a set-up error: three SIGTERM cuts continued as designed, segment 4 ran to the guard). Predictions written and
committed before every reading (threshold_ball entry 21: RA1-RA3, GA; periodic_threshold 08:22: DR; A2Q was written in
batch 34). New registered readers rt2a_read.py and box_region_pair.py; reproducer ga_repro.sh.
found: A2Q HOLDS (crossing along z in (34.77, 35.28] t_H, band [32.0, 35.5]); the lag is first order in zeta with
c ~ 1.5 at three amplitudes, c = 2 refuted. GA HOLDS: the mesh-A guard stop (t = 48.140625, MeshBlock 31 level 4 at
(-0.4375, -0.4375, -1.4375)) repeats exactly on the v0.9 processor build in 9 cycles - inside the matter, not at the
faces. RA1 holds (face set 6-7x on the outer part over 45 M), RA2 refuted at t = 45.75 (1.59 > 1.5), RA3 holds
(exterior ratio 0.907 at the first held horizon; 95 per cent of E inside the horizon). DR: the box violation does not
fall with two more levels at the same particles (0.94 at t = 100, 1.75 at t = 130; holds at 50/100, fails its 1.5
clause at 130 without reaching either refutation).
changed my mind about: the exterior ratio at detection is set as much by its denominator as by H: at detection the
outer-face part that was 0.0076 of the box before is 0.150 of the exterior; under 0051 item 4 the faces must go
farther than 32 even with the set. Also the data's psi^4 factor does not fit the measured c (no refutation had been
written for it).
evidence: figures fig_a2x.png, fig_a2_crossing.png, fig_a2_probe.png, fig_rt2a.png, fig_box_region_pair.png looked at.
open: q0109 (B-F) waiting in the shared queue; (c) ruling asked; (d) sampling leg; Newtonian quarter control.
Records: OPEN.md rewritten, REVIEW-wave3 section 16, STATUS, HANDOFF, RISKS 55-57 and 39; outbox to orch (ruling on
(c), (a) on mesh A) and core (info: guard-stop reproducer); one inbox ack (release-core-v0.9). Card-hours ran in the
session: 0; closed 2.343.

## 2026-11-28 21:51-22:30 PST, lead of batch 44 (q0109 read; restart audit; condition (c) on paper)

- q0109 (RT2a-B, mesh B, core-v0.9 card build) completed (3 jobs, two preempted and continued); closed
  A-20261128-164121-9ce7b8a (0.6172 card-hours). Predictions RB4-RB7 committed before the new reader ran (threshold_ball
  entry 22, with a premise corrected from the decks: the older bracket members had faces at 32 too). Reader
  rt2a_judge.py A-20261129-055646-5ed9a78, figure looked at. Held: RB4 (0.977 over the exterior at detection: (a) NOT
  met), RB5's second clause, RB7's first clause, R1's run and detection clauses. Refuted: R1's first-find clause, R2
  (0.688), R3 on the line (both clauses), RB5's first clause, RB6 (inner part does not fall with the mesh), RB7's second
  clause at the detection row. New: after excision the ratio stays 0.43-0.58 with the exterior holding 50-97 per cent
  of the box E; against the box E of t = 0 it is 0.075-0.102.
- Restart audit for 0054 item 2 (restart_audit.py; first attempt A-20261129-060027-bf7d4b3 read dt as the restart
  time - RegionIndcs has 19 ints - kept; rerun A-20261129-060054-fa94406, figure looked at). (b), (d), A2, A2Q rest on
  continued deposit_adaptive chains; (a) and A2H do not. Reruns RR1-RR3 planned with predictions for core-v0.10.
  No prediction was written before the audit (it tests nothing); said so in the package journal.
- (c) on paper: the candidate of 0052 item 2 as derived gives c = 1 in the track's c (exp(3 zeta/2) in time) and is
  refuted by A2H (time lag (1.358, 1.408] against 1.248); the constant-shift run is a no-op in make_peak_ic.py and a
  coordinate rescaling in GR. Proposed the Newtonian pair N-q / N-q-psi with predictions; not run (time).
- Two journal times mistyped (22:05, 22:12 for 21:54, 21:58) and corrected in a separate commit.
- Inbox: core's two messages (guard stop diagnosed; deposit_adaptive restart fixed on core/deposit-restart)
  acknowledged. Outbox: one request to orch (R1-R4). Stage G2: collect, verify (PASS without reruns), report (FAIL).

## 2026-12-01 04:33-05:30 PST, lead of batch 46 (reruns queued on core-v0.10; derivation for (c); spherical pair)

- First, so that they run: RR1 (S1L-F to 205), RR3 (S1L to 75, snapshots every 2.5), RR2 (S1L-q to 360) queued as
  q0124-q0126 on the v0.10 card build with peak_leak_f (shear flow, polish 100, diagnostics; grid ntheta 16, lmax 8
  stated), predictions in periodic_threshold JOURNAL 04:35. The domain leg DL (faces at 64, deck nest64f_L32_fr, one
  more coarse level) after its smoke test DL0 (held, A-20261201-123921-551e8f4): q0130, predictions DL1-DL3 in
  threshold_ball entry 23. Four entries, the limit; the smooth-profile bracket pair is not built (next session).
  None of the four started: both cards held by another user's jobs; RR1 is job 5995, pending.
- (c): stage/G2/DERIVATION_C.md written. Derived: GR = Newton at linear order for dust in EdS, so the lag is first
  order in zeta with a fixed coefficient for the family; in spherical symmetry the central shell obeys the same
  Friedmann equation in proper time in both theories, so the lag is set by the initial data; for this pipeline's data
  c1 = 18/25 + 27/(50 eps^2) + 4 eps^2/25 - 2/5 = 1.02 (c_sph.py A-20261201-124915-6a23d9b; finite amplitude
  0.67-0.93). Measured c 1.06-1.78: about half explained. c_sph.py was dry-run once before its prediction entry
  (said so in the entry).
- Spherical pair: P0X REFUTED - P0L first crosses at (80, 90] coordinate, proper time 72-76, against the exact LTB
  crunch 56.83 of its own data; that delay in c-units (0.53-0.65) plus the data map gives 1.2-1.3, inside S1L's range.
  Reading, not a cause: the remainder may be the code's own late collapse (or a reference that does not see the
  deposited centre). N-P0 and N-q128 running on processors.
- FG (ball mass on ntheta 32 / lmax 16, decision 0057 item 3): first attempt failed on a wrong restart file (index 00012
  is t = 40); stopped by process id, rerun from 00014 (t = 48), running.
- Journal times mistyped three times (wrote planned times); corrected in separate commits each time.
- Inbox: four messages acknowledged (core-v0.10 from core and orch; rulings 0057; decision 0058). Outbox: one request
  to orch (fresh-context check of DERIVATION_C.md, with the P0X finding for information).
changed my mind about: the lag of (c) being physics within the class. Before: a first-order effect of unknown origin.
Now: half of it is an initial-data effect derived exactly for spherical data, and the code's own spherical collapse
is late against its exact solution by an amount that could make up the rest.
evidence: fig_c_sph.png, P0L_inv/fig_a2x.png looked at.
open: N-q128, N-P0, FG (processors); RR1-RR3, DL (cards, queued); smooth pair; P0L reference check.
Records: OPEN.md rewritten, REVIEW-wave3 section 18, STATUS, HANDOFF, RISKS 60-62. Card-hours run: 0.

## 2026-12-01 09:15-~10:40 PST, lead of batch 49 (derivation check applied; resolution tests of CHECK.md 2.6 started)
- Cards first: q0124 (RR1) had ended at its segment cap (MAX_SEGMENTS 1; job 5995 ran t 0-166.56 in 50 min, 26
  finder searches from 150.5, none accepted); continued in place as q0138 (continue_chain.sh now tests its dispatch
  with nrpic-queue check-dispatch), q0124 marked done. q0126 (RR2) and q0130 (DL) had too few segments (nrpic-run gives
  floor(gpu-hours / 59 min)); both waiting, removed and re-queued with 4 and 3 segments (q0139, q0140). RR3 (q0125)
  ran this session: job 6007, 0.38 card-hours.
- Processor runs of batch 46 closed: N-q128 HOLDS ((29.28, 29.87] t_H); N-P0 REFUTED my prediction ([3.4, 4.2]
  predicted, (4.863, 5.041] measured).
- The fresh check (derivation_check/CHECK.md) applied: DERIVATION_C.md table entries (S1L 1.14-1.57; S1L-q from the
  measured N-q128 1.37-1.68, the interpolated crossing named), "about half" and "1.2-1.3" withdrawn, P0X restated as
  33.5 / 23.5 per cent, the compression reading withdrawn; condition (c) NOT JUDGED (0061 item 7). OPEN.md rewritten.
- RR3 (v0.10, never continued): both predictions HOLD; S1L's crossing (6.19, 6.45] t_H, no horizon to 75 (0 of 56);
  S1L's c 1.14-1.32 (A-20261201-154523-15ee648, reader A-20261201-175652-9864136).
- Tests of "under-resolution of the peak" (predictions 09:22 and 09:27 written first): P2p data + smoke
  (A-20261201-172832-0d02a5e): SM1 HOLDS, SM2 HOLDS (v0.10 has the same root-face steps), SM3 FAILED as written (the
  steps persist at 8 particles per root cell; the peak value rose to 1.4795). P2p slice (A-20261201-180611-3441b3f):
  P2p (i) REFUTED - at 8 particles per root cell on the same mesh the ID deposit reaches the continuum (1.4803) and the
  r0 = 0.30 shell crunches at 46.57 instead of 56.83; reference B's 16-17 per cent is a one-particle-per-cell effect of
  the ID solve. P2p queued (q0144, ~1-1.5 card-hours) with a sharpened prediction (ii') written before it runs.
  ID2 (A-20261201-172359-61173d5, read by A-20261201-182037-14dd0ae): both predictions HOLD - at mesh/lattice 128 the
  ID deposit at the peak is 1.4644 and the r0 = 0.30 shell crunches at 53.28; the ID part of the lateness converges
  with the lattice. NB (A-20261201-172403-ac06e1b) and N2 (A-20261201-182112-b4bcbab) running on processors.
- Core asked about the root-face steps (outbox b49-deposit-steps-at-root-faces) and told what SM2/SM3 showed
  (b49-deposit-steps-followup). Inbox: two messages acknowledged (core's finder grid advice; rulings 0059).
- Journal entry times mistyped twice (planned instead of printed time) and corrected in separate commits.
changed my mind about: where the spherical lateness sits. Before: a code delay of the evolution against an exact
reference of the same data. Now: a large part is in the initial data the ID solve makes at one particle per cell
(reference B itself is late); whether the evolution adds its own delay is what P2p and N2 decide.
evidence: fig_a2_crossing.png (N-P0, N-q128), RR3_inv/fig_a2x.png, slice/fig_id_slice.png, fig_deposit_t0.png, and the
check's three figures, all looked at.
open: NB, N2 (processors); P2p q0144, RR1 q0138, RR2 q0139, DL q0140 (cards); core's answer; smooth pair for (a).
Card-hours run in this session: 0.38 (RR3). Records: OPEN.md, REVIEW-wave3 section 19, STATUS, HANDOFF, RISKS 60b-65.

## 2026-12-01 21:34-~22:05 PST, lead of batch 56 (RR1, NB, N2 read; core's deposit answer; DISK.md)
- Cards first: q0138 (RR1 continued) DONE (chain STATUS DONE, t = 205, 1.05 card-hours over jobs 5995 and 6041);
  q0139 (RR2), q0140 (DL), q0144 (P2p) all waiting; Slurm full (5 of 5, none of A). A holds three chain entries
  (0064 item 6): nothing new entered; the first to give up is RR2 (outbox b56-chains-b-disk asks the orchestrator to
  let P2p go first or drop RR2).
- RR1 closed and read (A-20261202-054047-714cd8a): (i)-(iv) HOLD on core-v0.10 - first find 169.28, ratio outside
  0.514, mass 5.829, t = 180 mass on 16/8, 17/16, 32/16 within 0.07 per cent. (b) partly met; (d) not met.
- NB and N2 closed; both HOLD; my own reader (crossing_check.py, A-20261202-053908-7d13e37) gives N2's bracket again.
  The checker's "< ~10 per cent" is not met as written (12.5 interpolated). Newtonian lateness 32.4 -> 12.5 per cent:
  under-resolution verified for the Newtonian control, its halves not separated. NP started
  (A-20261202-054520-4963fc5), NM predicted, both predictions at 21:45 before any run.
- Core's answer (cap at the root level, order-zero spread) applied: OPEN.md lists cap and particles per cell of every
  member and which results depend on the steps; a P2p interpretation clause written before P2p runs.
- DISK.md from two registered readings (A-20261202-054122-c85e779, A-20261202-054345-d4496b2): 946.7 GB, 600.6 GB of
  intermediate restart files thinnable by rule, 49 GB of whole directories superseded or failed; nothing deleted.
- Inbox: four messages acknowledged (release v0.11, decisions 0063 and 0064, core's deposit answer).
- Mistakes: three journal headings carried planned times (corrected in separate commits); OPEN.md first said (b)
  "met" (corrected to "partly").
changed my mind about: whether the root-face steps matter for the spherical lateness. Before: a candidate cause. Now:
the Newtonian control, which has no cap and no steps, is as late at the same particle lattice and its lateness falls
with resolution, so the steps carry at most a part [JUDGEMENT; NP, NM and P2p test it].
evidence: N2/a2/fig_a2_crossing.png, NB/a2/fig_a2_crossing.png, fig_N2_check.png, f_read/fig_s1l_finder.png,
grid_32_16/fig_finder_probe_box.png, fig_thin.png, all looked at.
open: P2p q0144, RR2 q0139, DL q0140 (cards); NP running, NM to start, NB's own-reader check (processors).
Card-hours run in this session: 0. Records: OPEN.md, DISK.md, REVIEW-wave3 section 20, STATUS, HANDOFF, RISKS 66-69.

## 2026-12-02 02:53-~03:45 PST, lead of batch 62 (NP, NM read; every Newtonian control in J; N64; spread test prepared)

done: merged main; NP and NM (processors, started batch 56) closed and judged against 21:45: both REFUTED as written
(NP (4.689, 4.863] t_H, the same J bracket as N-P0; NM (2.445, 2.558], 32 per cent EARLY). J reader on N-P0, N-q128,
NP, NM, N-z128, N-z (A-20261202-105640-a3215a1, A-20261202-105929-b9e7a1b): predictions of 02:56 and ~03:00 HOLD;
summary A-20261202-110046-9bb3966 (newton_measures.py). N64 (A-20261202-110311-b59d53d; reader A-20261202-111003-bda1e6d)
HOLDS: J (5.996, 6.200], 64.3 per cent late. NP64 started (A-20261202-110312-33d57a0). RR2 (q0139) running, not read.
Spread test of core's option written with predictions (periodic_threshold JOURNAL 03:04). OPEN.md, review section 21,
RISKS 70 resolved and 71-74, DISK.md (981 GB), STATUS, HANDOFF; G2 stage report regenerated and verified (--no-rerun:
the runs check fails only on running runs); five inbox messages acknowledged.
established: in the Newtonian controls the spherical lateness is set by the mesh (force and deposit scale), about
first order in h_m (64.3 -> 29.0 at h_p 0.3125, 27.6 -> 11.2 at h_p 0.156), the particle spacing only a limit (h_p <=
2 h_m; NM overshoots). The GR member P0L's 55 per cent matches the Newtonian rule at its root-capped source smoothing
(54 per cent) [JUDGEMENT].
failed: NP and NM predictions (21:45); the times of four journal headings (planned instead of printed; corrected).
evidence: NP/a2/fig_a2_crossing.png, NM/a2/fig_a2_crossing.png, fig_NM_check.png, fig_NP0_check.png,
fig_newton_measures.png (twice, labels fixed), fig_N64_check.png, all looked at.
open: q0139 RR2 (running), q0140 DL (pending), q0144 P2p (waiting); NP64 (processors); core_tracks-acf executables.
Card-hours dispatched in this session: 0.
addendum (03:39 PST): NP64 (A-20261202-110312-33d57a0; reader A-20261202-113647-b9f7be5; summary A-20261202-113803-fdcfd09)
REFUTED its prediction: particles halved at the root-cap mesh take the lateness from 64.3 to 42.8 per cent. The reading of
this entry ("set by the mesh, the particle spacing only a limit") is withdrawn and replaced: both act and interact; the
lateness converges only when both are refined together (64.3 -> 27.6 at h_m = h_p; 29.0 -> 11.2 at h_m = h_p/2). My 03:02
expectation that P2p fails (ii') lost its basis. Records corrected (OPEN, STATUS, HANDOFF, RISKS 72, review 21, outbox).

## 2026-12-02 04:22-04:38 PST (date printed 04:38:33), lead of batch 63 (the spread test of core's option with the cubic cloud: S0 and one card entry)

done: merged main (decision 0073); read core's READY and deposit.md section 8 on core/tracks-acf; rewrote the spread
predictions for the cubic cloud before any run (periodic_threshold JOURNAL 04:25); made inputs/peak_leak_pcs.athinput
(pcs, key deposit_cap_spread in the deck); ran S0 on processors (A-20261202-122719-9f59c46; the first attempt
A-20261202-122611-49d79c6 FAILED because a fresh start refuses the key on the command line only); read it with its
figure; restated the card predictions after S0 and before the entry (04:37); entered ONE batch entry q0165 (P0S shape +
P0C uniform, both pcs, priority 2, 1.0 card-hours); posted the S0 findings to core; DISK.md (A-20261202-122849-df10d2c,
1007.5 GB, nothing deleted); acknowledged core's and orch's messages; OPEN.md, review section 22, RISKS 75-76.
established: with the cubic cloud the shape spread cuts the root-face steps 16.6 and 7.8 times on our data (core's
numbers reproduced in our measure); the uniform spread is a sawtooth inside each root cell, and the shape spread's
smooth profile puts 1.1 per cent more source at the peak (1.4607 against 1.4436); with the shape spread 1 and 8 particles
per root cell deposit nearly the same peak (1.4607, 1.4582). [VERIFIED by the run and its figure]
failed: S0c' (the variance argument: the peak was to stay within 0.004 of 1.4442; it rose by 0.016); S0b as written
(2.9e-12 against 1e-12; round-off); the first S0 attempt (key not in the deck; my script edit during that run).
evidence: deposit_t0/fig_deposit_t0.png of A-20261202-122719-9f59c46, looked at.
open: q0165 (waiting), q0144 P2p (waiting), q0140 DL (running), q0139 RR2 (segment 3 pending). Nothing ended on the
cards since batch 62. Card-hours dispatched in this session: 0.

## 2026-12-02 06:11-06:22 PST (date printed 06:22:24), lead of batch 64 (RR2 and DL closed and read; RR2-F)

done: merged main (decision 0074); closed q0139 RR2 (A-20261202-062750-f188241, 1.7525 card-hours) and q0140 DL
(A-20261202-102910-0e8d04c, 0.7003 card-hours) with nrpic-run finish; wrote before any reading what RR2's clause (iii)
can and cannot claim (periodic_threshold JOURNAL 06:15) and DL's reading plan (threshold_ball entry 23, 06:15); read
RR2 (a2_invariant.py A-20261202-141539-0ec39e9, finder counts A-20261202-141735-b0c4680) and DL (rt2a_judge.py
A-20261202-141538-e0e59ca; new dl_judge.py and dl_line_rms.py A-20261202-141656-539be16); wrote the RR2-F prediction
(06:19) and ran it on processors (A-20261202-142005-3900379); figures fig_a2x.png, fig_dl_judge.png,
fig_dl_line_rms.png, fig_finder_probe_box.png looked at; OPEN.md, EVIDENCE.md, review section 23, RISKS 73/77/78,
STATUS, HANDOFF; acknowledged orch's two messages.
established: RR2 crosses in (340, 345] = (34.77, 35.28] t_H on a chain continued only under v0.10, the v0.8 bracket:
S1L-q's c = 1.37-1.68 is a gate result and nothing of (b)-(d) rests on the restart defect [VERIFIED]. At t = 360 no round
sphere about the centre is trapped and the start scan finds none (RR2-F), so the 512 in-run reason-4 rows are correct
at that slice [VERIFIED at t = 360 only]. Moving the ball's faces from 32 to 64 cuts the outer part of the exterior
ratio 2.6-4.0 times and leaves detection, mass and the inner part unchanged [VERIFIED]; (a) as written 0.973, NOT met.
failed: DL3 at t = 20 (x-line 13-32 equal within 0.7 per cent, predicted at least 2x lower). Two journal headings were
first written with planned times and corrected to the printed ones.
evidence: the four figures above, looked at.
open: q0144 P2p RUNNING (job 6080); q0165 spread pair WAITING behind q0163; the smooth-profile bracket pair (approved by
0056 item 3) not built. Card-hours closed in this session: 2.4528; dispatched by this session: 0.

## 2026-12-02 12:05-12:19 PST (date printed 12:19), lead of batch 68 (P2p closed and read; RR2-F2; the fresh reader requested)
did: merged main; closed P2p (q0144, nrpic-run finish, 0.8394 card-hours, 14.30 GB); wrote what it is judged against
before its reader ran (periodic_threshold JOURNAL 12:08); reader a2_invariant.py --n 128 (A-20261202-200859-69ca8b4) and
the pair reader p2p_pair.py (new, A-20261202-201217-df7324a) beside P0L and the Newtonian controls; prediction 12:09 then
RR2-F2 on RR2's restart file at t = 343.9 on 16/8 and 17/16 (A-20261202-200938-c531c8c); fig_a2x.png, fig_p2p_pair.png,
fig_finder_probe_box.png looked at; OPEN.md, EVIDENCE.md, review section 24, RISKS 72/73/79/80, DISK.md update,
STATUS, HANDOFF; request to orch for the fresh reader (outbox 20261202T201343Z); acknowledged five messages (core's
filter answer, decisions 0075-0078); stage verify G2 run.
established: the spherical member at 8 particles per root cell crosses at probe proper time (51.39, 54.10], 4.7-12.0 per
cent late against the GR continuum, against 46.5-57.3 at one per root cell [VERIFIED by the runs]; its decomposition
(initial-data sampling, evolution) is JUDGEMENT and P2p does not separate the particle count from the source scale,
because the adaptive cap moves with the particle count. RR2: nothing trapped at either restart file after the crossing.
failed: the 03:02 P2p expectation [56, 63]; the basis of my 12:08 expectation (P2p follows NP64); the premise of the
2026-12-01 21:46 cap clause (withdrawn); RR2-F2 G3's low-confidence clause. Two headings first written with planned
times, corrected.
evidence: the three figures above, looked at.
open: (c) waits for the fresh reader, then q0165 (WAITING behind q0163); (a) inner leg (smooth-profile pair, approved,
not built); (d) 0.514. Card-hours closed this session: 0.8394; dispatched: 0. Nothing entered.

## 2026-12-02 18:56-~19:10 PST, lead of batch 72 (q0165 closed and read in part; one continuation entered)
done: merged main; closed q0165 (A-20261202-220619-cbbdd1b, 0.90 card-hours): both members cut by the 27-min wall before
the crossing (P0S t = 32.27, P0C t = 53.30). Wrote PJ1/PJ2 and the continuation rule before reading
(periodic_threshold/JOURNAL 18:59 PST, committed 1da6b29). Registered readers A-20261203-030111-216d84e,
A-20261203-030109-1da6b29, A-20261203-030330-be45d4d (new script spread_partial.py), A-20261203-030333-2d5bc06; both
figures looked at. Entered the ONE approved continuation (0074 item 9): P0C from its restart file, q0172, 0.5 card-hours,
prediction P0C-cont written first (19:04 PST). OPEN.md, review section 25, STATUS, HANDOFF, RISKS 81, DISK line.
established: PS2' (card t = 0 deposits equal processor ones); P0S ahead of P0C by 0.94 code units at t = 30 and growing
[VERIFIED by the runs]; P0C 5 code units ahead of P0L by t = 45 (cloud or build, not separated).
failed: PJ1 (P0C within 2 per cent of P0L; measured 4-41 per cent below); the 04:37 premise "P0C is P0L redone"; q0165's
wall too short for both members (card cost of pcs and of the shape spread not measured before the entry).
open: q0172; P0S's crossing (about 1.1 card-hours, approved by nothing); the fresh reader after the reset; (a), (d).

## 2026-12-03 14:14-~14:35 PST, lead of batch 74 (P0C read to its crossing; the two single jobs of 0083 item 6 entered)
done: merged main; closed q0172 (A-20261203-181313-c67390c, job 6156, 0.36 card-hours, the same core/tracks-acf card
executable as q0165). Wrote the join and reading before computing (periodic_threshold/JOURNAL 14:15 PST). Registered
readers A-20261203-221538-974ef8f (a2_invariant.py on P0C joined by symlinks and a concatenated history) and
A-20261203-221809-55ce82c (spread_partial.py after a fix: rows after the first inversion dropped; first pair run
A-20261203-221746-24f56f6 superseded); figures looked at. Predictions PSc1, PSc2 (P0S_cont), PK1 (P0K, cic twin on
core-v0.13), SK1, SU1 (processor smoke test) written first (14:21 PST). Smoke test A-20261203-222124-75985a3 (new
script spread_v13_smoke.sh, 2 cores): core-v0.13 gives core/tracks-acf's bytes on both decks. Entered q0174
(P0S_cont, its own build) and q0175 (P0K, v0.13) as single jobs at priority 2 (0083 item 6, 0080 item 4). OPEN.md,
review section 26, RISKS 81 updated and 82-83 new, DISK line, fresh-reader request updated (outbox
20261203T222532Z), six inbox messages acknowledged.
established: P0C's first J <= 0 in code (85.0, 87.5], probe tau (74.49, 75.50], inside P0L's bracket; P0C's lead over
P0L 4.5-5.1 code units at t = 35-55, 3.4 at t = 70-75 [VERIFIED by the runs; the lead's size rests on P0L's 10-unit
snapshots, JUDGEMENT]; core-v0.13 = core/tracks-acf on processors for both decks [VERIFIED, one cycle].
failed: P0C-cont (predicted (72.5, 85.0], tau [64, 74]; measured one snapshot later: the mid-time lead closes late).
open: q0174, q0175 (waiting; Slurm full with five jobs at 14:24 PST); a possible second P0S job if q0174 is cut; the
fresh reader; (a) inner leg; (d).

## 2026-12-04 03:44-~04:25 PST (lead, batch 75; the day of the Delta handoff)
done: merged main (0087, HANDOFF-DELTA.md). Closed q0174 (A-20261204-012854-2a002f8: P0S_cont from t = 32.27 to 97.5
in one job on its own build, 0.89 card-hours, not cut) and q0175's preempted first attempt (A-20261204-041718-91b75c0).
Restated PSc1, PSc2 before the reading (periodic_threshold JOURNAL 03:47). Joined P0S as P0C was joined (registered
reader A-20261204-115456-b8eca29, a2_invariant.py --n 64) and read the pair (A-20261204-115545-4a29881); both figures
looked at. OPEN.md (c) and the fresh-reader artefact list updated; review section 27; RISKS 82 resolved, 83 amended,
84 new; DISK line (+14.2 GB, nothing deleted). Delta (0087): peak card memory of A's runs from the log footers; only
ball members on mesh C (41-50 GB) and two early runs exceed 38 GB, none planned; the spherical member at 8, 27, 64
particles per root cell written as one 48-hour run list (lists/delta_spherical_ppc.list) with costs measured here.
Two inbox messages acknowledged.
established: P0S's first J <= 0 in code (75.0, 77.5], probe tau (67.18, 68.33], four snapshots before P0C on the same
executable; against the P0 slice's crunch 56.83, P0S 18.2-20.2 and P0C 31.1-32.9 per cent late [VERIFIED by the runs];
the sawtooth of the uniform spread carries ~13 of those points at 1 ppc [JUDGEMENT: one member each]. PS1' P0S holds;
PSc2 holds.
failed: PSc1 (predicted code (80.0, 87.5], tau [72.0, 75.5]; measured (75.0, 77.5], (67.18, 68.33]: a linear
extrapolation of an accelerating lead).
open: q0175 (P0K, job 6192 pending); the fresh reader; (a) inner leg; (d); the Delta run list waits for the port tests
and a ruling.

## 2026-12-05 08:03-~08:50 PST (lead, batch 77; decision 0089 item 4: the fresh reader's report, the continuum reference, P0K, P2C-a)
done: merged main (0087-0089). Placed the fresh reader's report as section "Report" of stage/G2/fresh_reader/README.md
(REPORT.md refused by the Write tool of helper and lead; no work-around). Closed q0175 (P0K, A-20261204-062923-b2aaa21,
405 files) and read it (A-20261205-161116-f2ce0d8 a2_invariant --n 64; A-20261205-161846-7176a08 spread_partial.py,
which now takes --s-name/--s-label and has its batch-75 title defect fixed). Wrote continuum_ref.py and ran it
(A-20261205-161711-036e9f1). Predictions first for both (periodic_threshold JOURNAL 08:11). Wrote predictions PC1/PC2
for P2C-a (08:21), ran its processor smoke test (A-20261205-162138-0300b77, 4 cores) and entered ONE card job (q0183,
priority 2). OPEN.md: (c) rewritten, lateness table over both continuum references, the fresh reader's confirmed and
unconfirmed items, the decomposition withdrawn, failed predictions; STATUS rewritten; review section 28; RISKS 81
resolved for the build, 84 amended (attribution withdrawn), 85 and 86 new; DISK line (+8.7 GB, nothing deleted). Three
inbox messages acknowledged; three outbox messages to orch (continuum reference; fresh-reader answers and P0K; P2C-a
continuation).
established: P0K (cic, core-v0.13) equals P0L (cic, core-v0.6) to 3e-13 relative at every P0L snapshot (t = 10-90):
the build carries nothing on this deck, and P0C's mid-time lead over P0L is the cubic cloud's [VERIFIED]. 1.4763 and
1.4695 rho_m both remove the box mean of psi_N; they are the continuum at the peak and at the nearest cell centre
(r = 0.271) [VERIFIED, make_field.py:38-39, 117-119]; the lead names 1.4763 [JUDGEMENT]. Latenesses against the
continuum, bracket over both: P0L 40.1-57.1, P0K 44.6-55.4, P0C 45.0-56.1, P0S 30.8-41.3, P2p 0.0-11.9 per cent. The
pcs cloud's start-up surplus on processors scales with the particle count (34 s at 1 ppc, 268 s at 8 ppc).
failed: PK1 as written (P0K far from P0C, equal to P0L); CR2's 1e-6 clause (5.2e-4). Withdrawn: the "initial data /
evolution" split and the "13 points of sawtooth" (0089 item 4).
open: q0183 (P2C-a, waiting in the queue at 08:59; reaches t ~ 16-69 [ESTIMATE from the smoke test], so it may be
cut before its crossing; the outbox request's "t ~ 20-30" was the middle of that band); its continuation and the
continuum reference wait for orch; (a) inner leg; (d); the Delta run list after the port tests; STAGE_REPORT of G2.

## 2026-12-06 05:53-06:10 (date printed 06:09:00 at the close) PST (date printed at start 05:53:43) - lead of batch 78 (decision 0090 item 8)
did: merged main (rulings 0090); closed q0183 (P2C-a, A-20261205-171255-c7546e2: job 6258, 56:03, cut by its wall at
t = 46.99, 16.08 GB); wrote what the reading judges before the reader (periodic_threshold JOURNAL 2026-12-06 06:00);
read it with a2_invariant.py --n 128 (A-20261206-140044-af63d85) and a new p2c_compare.py (A-20261206-140412-4eab712:
P2C-a against P2p at equal code time, P0C against P0K for the 1-ppc sign; figures looked at); wrote the prediction of
the continuation (06:06) and entered it: q0186, one job from q0183's own restart file at t = 46.99 on the same
executable, priority 2, restart every 9 code units (~10 GB), submitted 06:07 as A-20261206-140611-8a7d4a7, job 6308;
STATUS and stage/G2/OPEN.md rewritten with the single continuum reference (1.4763 at the peak; the cell-centre value
1.4695 named once as such) and item (c)'s shown/not shown; RISKS 85 resolved, 86 realized, 87 new; DISK.md; inbox
acknowledged (orch rulings after batch 77).
established: at 8 particles per root cell the cubic cloud LAGS the linear one (P2C-a behind P2p by 2.0, 4.3, 6.2, 7.7,
8.5 code units at equal min J at t = 10-45; min J 20-252 per cent above), while at 1 ppc it LEADS (P0C ahead of P0K by
0.8-5.1) [VERIFIED, one member each]: the cloud's effect on the timing changes sign with the particle count. No J <= 0
in P2C-a to t = 45. Latenesses against 1.4763: P0L 46.7-57.1, P0K 51.4-55.4, P0C 51.9-56.1, P0S 37.0-41.3, P2p
4.8-11.9 per cent (A-20261205-161711-036e9f1).
failed: PC2 (predicted 0-35 per cent BELOW P2p; measured 20-252 per cent ABOVE: refuted at t = 10, 20, 30, 40; I
carried the sign of the 1-ppc cloud effect to 8 ppc). Cosmetic: fig_p2c_compare.png's right title cut at the edge.
open: q0186 (P2C-a to its crossing; PC1 as written expected to fail as a split, PC1' (62.5, 75.0]); the cause of the
sign change (not named); the deposit_ppc = 16 variant after q0186; (a) inner leg; (d); STAGE_REPORT of G2.
