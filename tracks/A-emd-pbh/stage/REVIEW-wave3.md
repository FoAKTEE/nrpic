# Lead's re-check of A-emd-pbh, wave 3 (batch 2b, 2026-11-21)

Lead session of batch 2b (window from 23:50 PST on 2026-11-20). No lead session ran between
the wave-2 lead (2026-11-15) and this one: the wave-2b lead did not return. Labels as in the
brief. Run ids are `nrpic-run` ids; outputs in `scratch/A-emd-pbh/<run id>/`.

## 0. What is reviewed

| Package | Session | State | Reviewed here |
|---|---|---|---|
| G1 verifier (`stage/G1/verifier/`, `VERIFIER.md`) | wave 2b | done | yes |
| `szekeres/` (reference solution, first AthenaK runs) | wave 3a | done | yes |
| `g1close/` (G1 close-out, note v1) | batch 1 | done | yes |
| G1 gate review (`stage/G1/GATE_REVIEW.md`) | batch 2a | done | yes (its checks), and its reservations answered in section 5 |
| `szekeres/` round 1 (card series) | wave 3 burst | cut 14:33 PST on 2026-11-20 | state; its stranded run closed and checked (L8) |
| `periodic_threshold/` round 1 | wave 3 burst | cut | state; its stranded run closed and checked (L9); four uncommitted files left alone |
| `verify_bh/` (independent check of BH-1R, BH-1) | wave 3 burst | cut, no registered run | state only |
| `runs_ball/` | batch 2b | finished during this session (00:29 PST, its entry 20) | yes: section 2b (L10-L13) |
| `conv_ball/` | batch 2b | running beside this session; card job 1 queued (Slurm 4776) | not reviewed (state in HANDOFF) |

Predictions L1-L9 were committed before any rerun (`../JOURNAL.md`, entry 2026-11-21T07:55Z,
commit 0f5972c4). Script `../analysis/review_wave3.py`. Runs: A-20261121-075605-351d611 (numbers
right, panel (a) of its figure empty because every difference was zero) and the repeat
A-20261121-075933-338a6ff with a legible figure, same numbers; figure
`fig_review_wave3.png` of the second run looked at.

## 1. Outcomes of the predictions

| # | What | Outcome | Verdict |
|---|---|---|---|
| L1 | G1 verifier `run_all.py` rerun against A-20261119-142905-c813c01 | all parts exit 0; six JSON files identical (217 + 101 + 137 + 79 row strings, 469 + 142 numbers, no difference); tallies 39/1/2, 19/19, 17/17, 12/12 | holds |
| L2 | g1close `check_findings.py` against A-20261120-222454-d16dbc6 | `findings.json` identical (133 numbers); the figure shows 9 of 14 points in the band | holds |
| L3 | g1close `wave1_sha256.py` against A-20261120-222620-0304d9d | `integrity.json` identical; 7 of 7 listings identical; 55 files, 0 mismatches | holds: the wave-1 outputs have not changed since 2026-11-20 |
| L4 | gate reviewer's `review_checks.py` against A-20261121-064537-2bcf310 | script sha256 4d72c147... as recorded; `review_checks.json` identical (111 numbers) | holds |
| L5 | Szekeres `run_ltb_limit`, `run_dipole_order`, `run_error_budget` against A-20261119-151501-9cff966, -151501-3e344a4, -153842-a1db5d6 | all three JSON files identical (22, 105, 393 numbers) | holds |
| L6 | Szekeres unit tests | 15 passed, 0 failed | holds |
| L7 | own reading of `N32/szk.cstat.hst` of A-20261119-152010-94a9461 | last finite record tau = 25.0 (largest abs(H) 60), first non-finite tau = 26.0; abs(H)_max already 1e-2 from tau = 1 and 0.58 at tau = 24 | holds (claim "fails between 24 and 28") |
| L8 | `prep_ppc1.json` of A-20261120-223422-8cc4241 | largest predicted relative E error of the deposit 1.2e-16 at every N; rest mass 1.91614944, 1.91616656, 1.91616676, 1.91616676 at N = 32 ... 256, successive differences 1.7e-5, 2.0e-7, 2.0e-10 | holds |
| L9 | P0L data run A-20261120-223123-f436c39 against the helper's prediction D3 | residuals 6.0e-12 (H), 1.0e-11 (M), at most 9.8e-12 per outer step; c = 0.088; delta_N max 0.118; alpha_min 0.805; inner iterations 29-32 (limit 60); largest offset 0.134 spacings | D3 holds |

Every rerun is bit-identical to its registered run, on processors, with the code at the tip of
the branch (only two docstrings of `szekeres/szekeres/model.py` changed since; checked with
`git diff --stat` before the run).

## 2. Per package

### G1 verifier (wave 2b)

- Confirmed: its recomputation reproduces exactly (L1), and its verdicts stand as written:
  39 confirmed, 2 WRONG, 1 NOT CONFIRMED in the ledger; criteria 19 of 19; Newtonian mode 17
  of 17; ball 12 of 12. The gate reviewer independently recomputed four further rows (A-D of
  GATE_REVIEW.md), and I reproduced those (L4).
- WRONG items and what the track did: (1) "median 0.86" for mu <= 0.15 is 0.843: corrected in
  the ledger (g1close, commit 2c115cb1), and the figure of A-20261120-222454-d16dbc6 shows both
  medians (looked at). (2) "common bang time for every shell": false in the taper (10.667 to
  13.588); corrected in the note (2c115cb1); the same figure shows the bang time rising only for
  R_i > 6.5. Both corrections confirmed by L2.
- NOT CONFIRMED: the predicted card-hours of the scouting runs (a cost model). The track keeps
  it as a prediction, not a result; at G2 it is compared with measured card time (`sacct`: job
  4642 27 min 8 s, job 4665 29 min 45 s, job 4748 1 min 28 s).
- Label defects (units M_0, thresholds row, checksum sentence): applied by g1close.
- Its open items for G2 (SR-2 turnaround estimator, a third resolution at fixed box, wave-1
  provenance): section 5, reservations 2, 3, 6.

### szekeres (wave 3a)

- Confirmed: the LTB limit against `expball` (agreement 4e-15 on the slice, 2.2e-14 in R(tau)
  up to 0.9 of the crunch), first-order dipole dependence (`fig_dipole_order.png` looked at:
  four quantities on lines of slope 1), the error budget, and the 15 unit tests, by exact
  reruns (L5, L6). The N = 32 geodesic-slicing run fails between tau = 25 and 26 by my own
  reading of its history (L7). Figures looked at: `fig_mesh_constraints.png` (order-4 stencil
  lines between slopes 2 and 4 steepening to about 4, Szekeres and LTB lines on top of each
  other, as claimed), `fig_code_geodesic.png` (E error at tau = 2 in the shell 1.2e-2 at N = 32
  and about 4e-3 at N = 64: the factor of about 3 per halving claimed).
- Not confirmed by me (not rerun, too long for this session): the symbolic checks
  (A-20261119-152233-d31f783, 200 s), the mesh-constraint orders (A-20261119-153846-81db254,
  600 s), the code runs other than the N32 failure time. The statement that the comoving
  Szekeres slice is conformally flat for arbitrary functions rests on exact random-point and
  polynomial checks in the run, not on a proof or a reference [TO VERIFY; kb request open].
- Wrong: nothing found. Failed predictions are on the package's record (P5 within 0.1 per cent
  of the crunch, P7 momentum order 3.61 < 3.7, P11 N = 32 fails, P14/P15 factor 3.2 not 4).
- Defect, cosmetic: the legend of the first panel of `fig_code_geodesic.png` covers the data.

### szekeres round 1 (cut)

Its file run A-20261120-223422-8cc4241 had ended with exit 0 and was left "running": closed by
me (`nrpic-run finish`, 14 files checksummed) and checked (L8). Choice eps = 0.2 and predictions
P16-P23 are committed (journal entries 7-8). Not done: the registered repeat of the eps choice
(P16), the card series N = 64, 128, 256 to tau = 40 (about 1.0-1.2 card-hours by the package's
estimate), the 8-particles-per-cell check. Nothing is queued.

### g1close (batch 1)

- Confirmed: the findings check and the integrity listing reproduce exactly (L2, L3). The note
  v1 was recompiled by the gate reviewer (12 pages, 0 undefined references, 0 overfull boxes);
  I did not recompile it again.
- Small defect, left: panel (c) of `fig_g1close_findings.png` (a run output, not in the note)
  has no y-axis label (it is the error of t_1).
- Requests of g1close to the lead, done in this session: STATUS/HANDOFF/JOURNAL (C20);
  `WRITING_GUIDE.md` exception 1 extended to `schem_dataflow.py` and Fig. 7 with a row in its
  figure table; C18 decided (section 4).

### G1 gate review (batch 2a)

- Confirmed: its checks A-F reproduce exactly (L4). Its script lived only in
  `scratch/A-emd-pbh/gate_review_G1/`; copied unchanged into `G1/gate_review/review_checks.py`
  (sha256 equal to its manifest's record), so the run can be redone from the repository.
- Its recommendation (PASS WITH RESERVATIONS once C20 is closed) is answered in sections 4-5.

### periodic_threshold round 1 (cut)

Its data run A-20261120-223123-f436c39 had ended with exit 0; closed by me and checked against
the helper's prediction D3, which holds (L9). Uncommitted and left alone (work in progress):
a one-line change of `JOURNAL.md` (time of entry D3), `inputs/peak_leak.athinput`,
`scripts/ltb_reference.py`, `scripts/ltbref.py` (LTB reference in box units, not yet run).
Remaining: the LTB reference run, the leak decks' smoke tests, predictions and the card job
(PLAN-wave3 row 6).

### verify_bh (cut)

No registered run, no verdict. Predictions P1-P5 are committed (99911b42) and its readers exist.
Its unregistered debug notes point at four places where the runs_ball claims about BH-1R and
BH-1 may not hold (first-detection mass about 2e-2 above the exact mass of its slice against
the claimed 3e-3; first trapped point of BH-1 at t = 11.25 rather than 11.0 depending on the
stencil; core |eps| at tau = 3.37 about 2.8e-3 and 5.3e-3 against the claimed bounds). They are
not results until its registered runs C1-C5 exist.

## 2b. runs_ball (batch 2b, finished during this session)

Predictions L10-L13 in `../JOURNAL.md` (written after the helper's entry 20, before my run);
run A-20261121-082814-6fadb30, script `../analysis/review_wave3_runs_ball.py`, figure
`fig_review_runs_ball.png` looked at (legend of panel c overlaps the markers; cosmetic).

- Confirmed: the BH-1R analysis (A-20261121-080558-02c3188) and the excision and breakdown
  analysis (A-20261121-081153-b92c08c) rerun with identical numbers (L10, L11; 1 652, 2 396,
  53 and 2 678 numbers). From the raw finder files with my own reader: BH-1R has a first
  apparent horizon at t = 10.875 (area mass 0.701, mean coordinate radius 0.44 M) and every one
  of the 41 later searches converges to t = 15.875 (L12); BH-1 at uniform M/8 never converges
  (L13). `bh_smr_horizon.png` (looked at): the finder mass follows the exact mass of the same
  slice to better than 1e-3 from t of about 11.7 M, after a first detection 2e-2 high; the
  largest 2m/R on the line passes 1 at t of about 10.9.
- Not confirmed by me: the exact-mass reference itself (runs_ball's `expball`-based mapping of
  the slice), the excision verdicts, prediction T's estimators and the fixed-box orders (entries
  18-19; reproduced only where L11 covers them). The independent check of BH-1R is verify_bh's
  (cut; its debug notes point at the first-detection mass, which this figure confirms is 2e-2
  high, so that point of runs_ball's claim stands as "2e-2 at first detection, below 1e-3 after
  t = 11.7").
- Wrong: nothing found. Its own failed predictions are on record (B1, B2, B5 refuted; S3
  second part refuted; R2 for SR-2 holds for the secular turnaround +0.0178 M and fails for the
  local maximum +0.035 M, entry 18).
- Defect noted for its next round: runs_ball attributes BH-1's missed detection to the start
  radius (entry 11, [JUDGEMENT]); core's message points at `hmean_tol` (section 3). Neither is
  tested; one finder rerun on the BH-1 M/8 data with BH-1R's settings and `hmean_tol_0 = 1e30`
  decides it (needs a restart file or a rerun of the card job).
- My own fault, on record: the rerun's exit status 1 came from my redirect of `--figdir` onto
  the output directory (SameFileError after the JSON files were written).

## 3. A finding for the packages in progress (not from a helper)

Core's message 20261120T223017Z (item 1) says that `<fastflow> hmean_tol_<n>` is compared with
the surface integral of the expansion, not its mean, so a value of 100 can stop every search at
its first flow iteration. Every deck of this track carries `hmean_tol_0 = 100` (`runs_ball/*`,
`conv_ball/decks/*`, `periodic_threshold/inputs/peak_smr4.athinput`). In BH-1 at uniform M/8
(`bh_n256` of A-20261119-144419-13d5601, initial radius 3 M) every search in
`ball.horizon_summary_0.txt` ends at iteration 4 with nan; in BH-1R (initial radius 1 M) the
finder does converge from t = 10.875. So "no finder detection at uniform M/8" is not evidence of
no horizon [JUDGEMENT; to be settled by the finder's status file]. Action for runs_ball,
verify_bh and conv_ball: set `hmean_tol_0 = 1e30` and `<fastflow> diagnostics = true` (core-v0.5)
in every new deck, and base the BH-1 verdict on the line diagnostics until a finder rerun exists.
Core's item 3 applies to the periodic decks: `alpha_exc` is an absolute lapse, of order a there.

## 4. Gate G1: what this session decides

- C18: PASS (lead's judgement). The fresh verifier recomputed the ledger, the criteria and the
  Newtonian mode; the gate reviewer recomputed four of the five rows added in note v1; L1 and L4
  show both recomputations reproduce. Rows recomputed by nobody independent, named in OPEN.md:
  SR-2 compactness on the axes and the horizon count, the predicted card-hours, the four
  cross-check differences.
- C20: closed by this session's STATUS.md, JOURNAL.md, HANDOFF.md, RISKS.md (the sentences
  g1close and the reviewer listed are corrected: G0 passed; C11, C18 closed; 9 of 14 points;
  41 of 41 with its history; units M_0; SR-1 breakdown times with their criterion; SR-2
  turnaround estimator-dependent).
- Stage package regenerated with `nrpic-stage collect`, `verify`, `report` (G1/STAGE_REPORT.md).

## 5. The gate reviewer's reservations, and what the track does

| # | Reservation | Answer |
|---|---|---|
| pre-1 | close C20 | done in this session (section 4) |
| pre-2 | stranded manifests | all four closed: A-20261120-223123-f436c39 and A-20261120-223422-8cc4241 by me (both exit 0), A-20261119-164634-f1fe887 and A-20261120-223310-a9ce31a by the runs_ball helper of this batch (both completed); no waiver needed |
| pre-3 | verify on a clean commit | run in this session (G1/VERIFY_RESULTS.md); `clean` fails only on files of packages in progress (periodic_threshold, and the two helpers running beside me) |
| 1 | no horizon yet | stays the main G2 risk; BH-1R (one static level, M/16) has a finder detection from t = 10.875 (raw file; runs_ball's registered analysis is in progress); conv_ball designs the three-mesh series around it |
| 2 | SR-2 turnaround estimator | runs_ball entry 13 (prediction T) is the window-independent estimator; its run is runs_ball's task in this batch; until then the note quotes the three-point value only and makes no pass/fail statement |
| 3 | mesh against box | fixed-box job A-20261120-223310-a9ce31a (Slurm 4748, 1 min 28 s) finished all three members with rc = 0, each to t = 24 (the dx = M/2 member: 192 cycles in 30.6 s, its `athena.log`); its analysis against prediction F is runs_ball's task in this batch. The constraint maximum is located there and in conv_ball, before G2 claims "constraints behave" |
| 4 | constraints of data set 2t as a whole | G2 item, kept in OPEN.md; core-v0.5 region norms (`<particles> region_dcycle`) give AthenaK's own t = 0 norms inside and outside the ball |
| 5 | rows nobody recomputed | listed in OPEN.md (C18) |
| 6 | wave-1 provenance | L3: unchanged since 2026-11-20; rerunning the wave-1 producers through nrpic-run is a G2 next action (minutes on processors) |
| 7 | Newtonian energy drift | cause named by core (message 20261121T081909Z, item 1; `newtonian_mode.md` section 7 on core/newton-2): the history's W is not an invariant of the scheme unless deposit and gather kernels coincide; the drift over a shell crossing is a property of the space discretisation (unchanged at half the step); with `deposit_shape = pcs` and `interp = bspline` the constant holds to 3.7e-6. The track re-tests one scan point with those settings before G2 [TO VERIFY by our own run] |
| 8 | "41 of 41" with history | STATUS.md quotes it with the two restated bands, two diagnostics and F5 partly refuted |
| 9 | architecture schematic names core-v0.3 | redraw against core-v0.5 before G2 (note scripts; HANDOFF next) |
| 10 | horizon-mass criterion may be unreachable | RISKS row 17 kept; conv_ball reports the error with its N and dx dependence; if it stalls the track asks the orchestrator to restate the criterion (to be sent with G2 evidence, not now) |
| note | App. B cites an unfinished manifest | A-20261119-164634-f1fe887 is finished (runs_ball, 00:05 PST, 2026-11-21) |

## 6. Batch 5 (2026-11-21 afternoon, lead; decision 0025 items 4-5: cards first)

Reviewed only what decided the next runs, from the artefacts.

| Package (batch) | Confirmed | Not confirmed | Wrong | What the track does |
|---|---|---|---|---|
| conv_ball (2b, finished 12:02 UTC) | the registered final table and figure of A-20261121-120257-a2eb839 (convergence.md, fig_convergence.png looked at) carry the reported numbers: ddet 0.193, 0.068, 0.017 M; dmmed +7.4e-3, -2.1e-3, -2.1e-4; dm at first detection +4.5e-2 on B; boundary leg identical | the analysis was not rerun by the lead (decision needed only the numbers); the G2 reading of JOURNAL entry 12 still lacks a second agent | none found | mesh B (M/32) is taken as the working mesh of the scan; the missing C-R1.25 member is queued (threshold_ball queue line 12, core_gauge as the series) |
| verify_bh (3) | its four findings bear on the scan: horizon-mass errors are judged on the median over detections, not at first detection (+2e-2 at BH-1R, +4.5e-2 at conv_ball B agree that the first-detection mass is not a usable measure); the C3 clock item is decided REFUTED (-0.046 M), as section 4 recommends | slice-or-finder origin of the first-detection excess: stays [TO VERIFY]; the scan writes field dumps at tau_AH - 2, tau_AH, tau_AH + 4 and lines every 0.25 M, from which the finder's radius can be checked on the line at first detection (the verifier's request) | "non-finite near 15.5" (runs_ball) is 15.03: corrected in the record by the verifier; nothing further | G2 tables state the particle selection of shell errors (edge band separately); int_E deficit of BH-1R at t = 0 (7.9e-4) posted to core (outbox bh1r-inte-deficit-two-levels) |
| periodic_threshold (3) and its card job 1 (Slurm 4799, ran 07:16-07:21 PST) | both members failed (exit 3, guard); the lead's reading A-20261121-203120-eaba95f: a common jump of norm(H) by ~1e4 at t = 2.506 in both members | cause (deck/step vs data) | P3, P4, S1, S2 refuted (periodic_threshold/JOURNAL.md, entry 20:44Z) | no periodic long run; request to core periodic-relaxed-lapse-blowup; note to B (do not take the deck) |

New package threshold_ball (this session): design run A-20261121-202520-3164672, data run
A-20261121-202812-cae4436 (nine data sets, all rc 0), smoke tests A-20261121-203156-d094c56
(failed: decks lacked `diagnostics`; fixed by copying the decks into the package) and
A-20261121-203211-6d3ce73 (exit 0), predictions T1-T6 committed before the first submission.
Twelve card runs queued behind a sequencer; at 12:43 PST two were submitted
(A-20261121-204149-c48bd33, Slurm 4838; A-20261121-204250-0bf45c7, Slurm 4845).

Gates: G0 and G1 are signed (coord/GATES.md); nothing to redo in stage/G0 and stage/G1. G2 is
not ready for review: the threshold scan and C-R1.25 are on the cards, the second-agent check of
conv_ball's G2 reading is owed, the architecture schematic still names core-v0.3.

## 7. Batch 11 (2026-11-24, lead; analysis round of the card runs, decisions 0026, 0027, 0030)

No helper package finished since batch 7; what ran were the sequencer's twelve card runs (queue
lines 3-15) and nothing else. The lead closed them, wrote the analysis scripts, ran every analysis
registered from the run outputs, looked at every figure and judged against predictions written
before the runs. Per package:

| Package | Confirmed (with run) | Not confirmed | Wrong / refuted | What the track does |
|---|---|---|---|---|
| threshold_ball | T1-T3 hold (A-20261124-131120-5c974ce): persistent horizons on mesh B for delta_c >= 0.35; ddet <= 0.14 M; the code's finite-duration bracket (0.40, 0.42] at t_end = 45 equals the exact one, the interpolated threshold 0.4103 equals the exact 0.4103 on mesh B; slice-or-finder answered (the excess at first detection is in the slice) | mesh C at threshold (C-d0.42 still running; C-d0.40 not run); the A-mesh guard stop's cause | T4's reason (A finds the horizon, then stops at the guard), T5 at its 0.02 bound (ball-radius effect on C 0.024 M), T6 (A guard stops; line constraint ratio 0.11-0.21 at t = 0, 0.3-3 later, bound 0.1) | C-d0.42 continued in place; C-d0.40 queued (T7); processor test G1-G3 of the guard stop running; orch asked to rule on the constraint bound |
| periodic_threshold | the cfl 0.5 remedy on the refined mesh (Q1a, Q1c, Q1d, Q2, Q3; A-20261124-130507-10510ac); P1 (far lapse to 2.2e-5); spherical symmetry kept to 1e-12 | S1-S3 (S1L at t = 66 of 220, continued); F2 (finder restarts) partly read | Q1b (data's own H_max 0.49 at t = 0), P2 in part, P3 (no horizon found), P4 in part, F1 (slice traps only from t = 132, at r ~ 0.075, under four finest cells) | outcome posted to core; six-level rerun peak_leak6 queued with predictions D0-D5 |
| conv_ball / G2 | constraint norms on three meshes and three particle numbers (A-20261124-132249-2e6b5f2, -132342-d5dc06e) | | K and K2 refuted: the early constraint floor falls with neither mesh nor particle number | C3 marked FAIL in stage/G2; smoothed-edge test proposed |

Own mistakes of this session, no damage: a first table of the journal gave the constraint-ratio
range as 1.6-3.8 (it is 1.6-5.9; corrected from threshold_series.json before the entry was used).

## 8. Batch 17 (2026-11-25, lead; analysis round of the queue entries that ended overnight)

No helper packages finished since batch 11; the lead's own work is checked from the artefacts.
- C-d0.42 (q0012): checked from the run's own files, not from a summary: chain events.log ends
  "finished: time=5.100000e+01 cycle=13056 ... DONE (tlim)"; the raw status file shows the first found
  search at t = 45.906 and every later search found (163 of 1119). analyse.py numbers agree with the
  raw file (first_found_t 45.906, n_found 163). Figures looked at: fig_threshold_slice_or_finder.png,
  C-d0.42_horizon.png, B-d0.42_horizon.png, fig_t4_common.png. CONFIRMED: black hole, tau_det 43.705,
  bracket upper end on M/64. WRONG (prediction, not code): T4's halving bounds were below the
  measure's resolution; recorded as refuted, the common-window measure beside it, labelled as a
  measurement made after the figures.
- t4_common.py defect (NaN for C, finder-row spacing taken for the search interval) found by reading
  its own output; fixed and rerun; the defective run stays on record.
- Not confirmed this session: G3 of the A-mesh guard-stop test (A-20261124-132016-ecf12c3); K4.

## 9. Batch 19 (2026-11-25, lead; the fresh verifier of C18 and K4)

Package checked: `stage/G2/verifier-c18/` (fresh verifier, batch 18; report `stage/G2/VERIFIER-C18.md`).
The lead did not rerun the verifier's own scripts; it answered each finding with its own registered
analysis from the card outputs (`threshold_ball/scripts/c18_answer.py`, run A-20261125-151126-7f79a83;
the two first attempts A-20261125-150848-401a271 and A-20261125-150943-69ea256 failed on a member
without a status file and in the figure, kept on record) and looked at fig_c18_mass_bracket.png.

| Verifier finding | Lead's recheck | What the track does |
|---|---|---|
| Classification, persistence times, tau_det, bracket reproduced | CONFIRMED from horizon_status_0.txt for every member; B-d0.35 has 14 isolated finds before 58.3125; C-d0.42 163 of 936 unique searches (batch 17's "1119" counted restart repeats) | READMEs keep the numbers; the "1119" corrected |
| Summary file repeats stale finds (5a) | CONFIRMED: A-d0.42 and A-d0.40 have 16 of 19 summary rows repeated; the committed analysis built A's mass medians (-3.8e-2, -4.6e-2) on them: WRONG | A medians withdrawn; brackets of 3 finds instead |
| Mass medians of B-d0.42, B-d0.40, B-d0.35, C-d0.42, conv_ball A not reproduced (NOT CONFIRMED by the verifier) | CONFIRMED the verifier: the committed convention (running median of 9, sign change linear in R_i) reproduces the README values, but they lie outside the bracket between the outermost trapped tracked particle and the next one outward; my brackets agree with the verifier's within 6e-4 (largest: C-d0.42 upper end 5.9e-3 against 6.5e-3) | READMEs and checklist C2, C8 carry the brackets; values below the bracket width are not measurements; C8's verdict (order 1e-3 on M/64) stands |
| ddet interpolation spread at the core edge (5e) | CONFIRMED and larger than I predicted (P12d refuted): 0.02-0.08 M on B threshold members over three interpolations, 0.058 M on C-d0.42, 0.001 M on conv_ball C | conv_ball orders stated as 1.2-1.5 and 1.75-2.1; T4's time half fails under every interpolation |
| Exact mass resolution of the tracked set (5f) | CONFIRMED: bracket widths 1.1e-3 to 9.9e-3 relative | T4's mass half is not decidable; named in OPEN.md; a denser tracked set near the core edge for G3 |
| C3 FAILED, also at t = 0 (5b) | not recomputed at t = 0 by the lead; K4 (below) consistent | C3 stays FAILED as written |
| Time measure (5g) | CONFIRMED: outer layers 46.52 M, core edge 43.76 M at B-d0.42's first detection | the gate text (CHECKLIST C1, threshold_ball README) names the core-edge proper time |
| A-R1.35 ddet 0.175 vs 0.164 | not rechecked | left open in conv_ball README and OPEN.md |

K4 (threshold_ball entry 10; run A-20261125-120525-8fb946e on processors, analysis A-20261125-150851-5545f8e,
fig_k4.png looked at): K4a, K4b, K4c HOLD (step 0.2 per cent, source extrapolation 0.8 per cent, card vs
processor 1e-3). K4 is not the smoothed-edge test named in decision 0039 item 2(c); that test has not run.

A2 (decision 0039 item 2(a)): the lead decides that S1L (A-20261123-025907-97bab8d, 20 particle snapshots
through the Zel'dovich epoch) serves as A2, with the prediction written before any snapshot is read
(periodic_threshold JOURNAL 2026-11-25 07:15 PST); no card time; the fallback (one oblate member, <= 6
card-hours) only if the snapshots cannot bracket the first crossing within the band.

## 10. Batch 20 (2026-11-25 morning, lead; processors only; decision 0040 items 6 and 7)

No helper package finished since batch 19; this section records the lead's own two tests, each with its
prediction committed before its runs (threshold_ball entry 13; periodic_threshold JOURNAL 2026-11-25 08:10 PST),
and what the track does about the open verifier finding on C3 (VERIFIER-C18 5b: "C3 FAILED, also at t = 0").

### 10.1 C3, the smoothed-edge test (in the place of K4, 0040 item 6)

| Step | Run | Outcome | What the track does |
|---|---|---|---|
| Data: `--edge-w` on data set 3 | A-20261125-160221-b68396f | FAILED: expball needs R2 <= R_b - w, so data set 3 admits w <= 0.204 M only (it has 0.168) | members S1 (smooth core, outer edge kept), S2 (smooth core, outer taper 0.8 M) instead; amendment dated before any AthenaK run |
| Data S1, S2 | A-20261125-160436-462452d | completed | lattices nestA, nestB |
| t = 0 slices on M/16, M/32 (PCS, the decks as they are) | A-20261125-160633-594a474, analysis A-20261125-160849-8c01b54 (fig_edge.png looked at) | ratio 0.278 / 0.185 / 0.134 (top hat / S1 / S2) on M/16, 0.174 / 0.146 / 0.116 on M/32: (a) REFUTED; the volume momentum norm of S2 falls 60-fold, (c) HOLDS | the momentum floor is the jumps [VERIFIED]; the Hamiltonian remainder is not |
| Test D: cloud at t = 0 | A-20261125-161039-cb046d7 (fig_edge_d.png looked at) | CIC 0.0064, PCS without compensation 0.089, repeat identical: the remainder is the PCS deposit at the level boundaries (spikes 0.33-0.61 against 0.44 in 16 pi E at x = 0.9-1.3) | request to core (outbox pcs-deposit-refinement-boundary) |
| Test F1: S2 with CIC, t = 0 | A-20261125-161154-62ce3dc phase 1, analysis A-20261125-161248-eecc672 | 6.4e-3 (M/16), 5.8e-4 (M/32): order 3.5; volume Hamiltonian norm order 4.0: HOLDS | F2 (evolution) read next session |
| Test F2: S2 with CIC evolved (M/16 to t = 5, M/32 to t = 1) and the PCS twin | A-20261125-161154-62ce3dc, A-20261125-160633-594a474 (running), partial reading A-20261125-165215-e3fe168 | REFUTED on M/16: ratio 0.129 at t = 1 (0.156 at 1.25); volume norm 57 times below the top hat's; PCS twin 0.53 at t = 4 | the mesh leg S2c-B decides whether the evolution's floor falls with the mesh |

Judgement under 0039 item 2(c): at t = 0 the floor of the top-hat members comes from the density jumps (momentum
constraint) and from the PCS deposit at the static refinement boundaries (Hamiltonian), shown on two meshes by runs
that could have failed. But the evolution rebuilds a floor of 0.1-0.6 within 1-5 M on M/16 whatever the data and the
cloud (F2 refuted). Smoothed members do NOT meet the bound; C3 stays FAILED, and unless the mesh leg (S2c-B) shows the
violation falling with the mesh, the review decides with the failure on record (0039 item 2(c)). The bound is not moved.
Two of the session's runs were stopped by hand to free cores (S1-A, S2-B with PCS, PIDs 2597153, 2597154), on record
in entry 13.

### 10.2 A2, the Newtonian control (0040 item 7)

| Step | Run | Outcome |
|---|---|---|
| Second derivation of the reference | periodic_threshold JOURNAL 08:10 PST | D = a on every scale for dust in EdS; a_H = r_m^2 = 6; lambda_z = 0.063: first crossing 4.35 t_H (DESIGN's 4.2 with 0.064) |
| N-z: S1L's positions, equal masses, Zel'dovich velocities, Newton (64^3 Fourier) | A-20261125-160633-e38d321; A-20261125-162905-d0ef1d7, -162951-bb0fb26 (figures looked at) | z first at 4.55 t_H, follows Zel'dovich to 0.02: AZ1 narrowly refuted (band edge 4.5) |
| N-f: S1L's file as it is under Newton | same run; A-20261125-165125-1640161 (figure looked at) | 0.43 t_H: direction holds, band refuted (the psi^6 masses read as a density excess of order one) |
| N-z128 | same run, continuing | next session |

What the track does: the lag of S1L (6.35 t_H, factor 1.46) is not in the reference, the clock, the reader or the initial
positions; it lies in the relativistic evolution or in the coordinates of the GR run, not named further. A2 stays
FAILED as written. Next: a gauge-invariant crossing measure in S1L or a GR member with zero shift, prediction first.
P0L6 (q0013): its chain has not ended (Slurm 5296 pending), so the find at t = 118.1 was not read this session.

## 11. Batch 23 (2026-11-25 evening, lead; analysis round of the entries and processor runs that ended)

No helper package. Ended since batch 20: q0013 (P0L6), q0040 and q0041 (Szekeres series), and the session's own
detached processor runs. Each was closed (`nrpic-run finish`) before its analysis, judged by a registered analysis
against the prediction written before it ran, and its figure looked at. Predictions written this session before any
reading: threshold_ball entry 14 (G), periodic_threshold 2026-11-25 18:21 PST (A2X).

| Run (closed as) | Prediction | Analysis | Outcome | What the track does |
|---|---|---|---|---|
| S2c-A, S2c-B: A-20261125-161154-62ce3dc (completed) | G (entry 14) | A-20261126-022624-c663e0f, fig_edge.png | REFUTED: orders 1.5, 1.07 at t = 0.25, 0.5 but 0.34, 0.36 at 0.75, 1.0; S2c-B 0.101 at t = 1 | C3 FAILED as written; defect to explain (0039 2(c)); next: particle-number leg of S2c-A on processors, prediction first |
| PCS twin A-20261125-160633-594a474 (failed, exit 143: S1-A, S2-B stopped by hand in batch 20) | F2 (twin) | same | S2-A reaches 0.64 by t = 5 | on record |
| N-z128: A-20261125-160633-e38d321 (completed) | AZ1 second clause | A-20261126-022631-dafbb4f, fig_a2_compare.png | REFUTED: 3.62 t_H against N-z 4.55 (26 per cent) | the converged Newtonian time is ahead of Zel'dovich; GR lag factor 1.65-1.9 |
| S1L snapshots (A-20261123-025907-97bab8d) | A2X | A-20261126-022220-99b7be8, -022338-0edc27c, -022438-a08cc5f (bound empty), -022545-5af99fb; fig_a2x.png | (i) holds: J changes sign between 6.19 and 7.21 t_H; (ii) not decidable as written; the probe column is a coordinate point's clock (PC, A-20261126-023551-f800cf5: reading withdrawn); the central particle, at rest and a vertex of the crossing cells, is older than 5.99 t_H on the last uncrossed slice | lag is not a coordinate effect; no card member for it; candidate (nonlinear zeta-delta at zeta 0.3) to test at half amplitude, prediction first |
| P0L6: A-20261125-044641-7d5bd16 (completed, 4.87 card-hours) | D1-D5 | A-20261126-022753-f9e9c40, three figures | D1, D5 hold; D2, D3, D4 refuted; the 't = 118.1 found' is a false acceptance | request to core (finder); C1 (ii) stated as a failure on record |
| Szekeres N64, N128: A-20261125-213939-0ad9f29 (failed, guard exit 3 at tau 30.25, 37.47); N256: A-20261125-231808-0784bc9 (stopped at tau 21.2, MAX_SEGMENTS = 1 of the queue entry) | P17-P21 (entry 8) | A-20261126-022804-0bc68c2 and A-20261126-023242-f3f0578 (stopped by hand: too slow at N >= 128); detached A-20261126-024724-425ed7f, A-20261126-023245-1dd80ad | P17 refuted for N128 (non-finite at 37.47), holds for N64; P18 holds for N64 at tau 10; P18-P21 at N128/N256 not yet read (szekeres entry 11) | next session reads the detached analyses; N256 continuation asked of orch |

The verifier findings of VERIFIER-C18 were answered in batch 19; nothing new from a verifier this batch. Card time
used by this session: none (q0013, q0040, q0041 were dispatched earlier: 4.87, 0.09 and 0.98 card-hours by their manifests).

## 12. Batch 28 (2026-11-26 afternoon, lead; the runs ruled for in 0043 item 1 and the G2 package)

No helper package. Ended since batch 24: q0067 (Szekeres N256 continued, A-20261125-231808-0784bc9, 0.76 card-hour
in segment 2), q0068 (S1L-h, A-20261126-125306-0653547, 1.18 card-hours over two jobs), the detached processor runs
A-20261126-023245-1dd80ad (Szekeres reader N128/N256) and A-20261126-024922-97a2f14 (C3 particle-number leg). Each was
closed with `nrpic-run finish` before its analysis, judged by a registered analysis against the prediction written
before it ran, and its figures looked at.

| Run (closed as) | Prediction | Analysis | Outcome | What the track does |
|---|---|---|---|---|
| Szekeres N256 to tau 40 (completed) | P17 (entry 8), P24 (entry 12) | history files; readers A-20261126-212138-49b9a2d, -212141-7eeb046 (running) | P17 completion holds (finite to 40); lapse clause refuted on N128 and N256 (max 1.7e-12, 3.6e-12; 1.4e-15 per cycle); P24 not yet read | entry 13; P24 in entry 14 next session |
| Szekeres readers N64/N128, N128/N256 (completed) | P18-P21 | their JSON and figures (convergence, errors) | P18 holds N64, N128 at tau 10; refuted N256 at tau 10 (2.8e-4 vs 1e-3, better); P19 holds to tau 20 (orders 2.3-5.2); P20 holds (ratios 5.9-1376); P21 refuted at tau 20 (H order 4.65 vs K 3.62) | entry 13; C1 (iii) passes with clauses refuted on record |
| C3 particle-number leg S2c-A8 (completed) | H (entry 15) | A-20261126-212216-967f547 (figure lacked S2c-A8: script defect), A-20261126-212340-4ea9fb2 (fixed) | evolution clause holds (t = 1, 1.5, 2 within 8, 2, 4 per cent); t = 0 clause refuted (x9.6, CIC smoothing inside the ball) | sampling excluded; floor UNEXPLAINED; retest after core's deposit fixes (OPEN.md) |
| S1L-h (completed) | A2H (2026-11-25 19:25 PST) | A-20261126-213147-f274b2e, -213150-1441107, -213153-563fb0a; label reruns -213414-261dd64, -213459-0ce5ee6 | HOLDS: crossing (13.85, 14.36] t_H in [12.5, 15.2]; z first at the centre; no horizon; alpha_min 0.921 | A2 stays FAILED; the lag is first order in the amplitude, the effect not named |

Defects found and fixed in scripts this session: edge_compare.py did not draw extra members (fixed, rerun); a2_invariant.py
and a2_crossing.py drew S1L's band and reference for every member (now arguments; reruns). Not fixed: a2_probe_check.py
titles its figure "S1L" (cosmetic). Card time used by this session: none submitted; the two queue entries that ended
used 0.76 + 1.18 card-hours by their manifests (q0067's chain total 1.60 over both segments).

## 13. Batch 31 (2026-11-26 late afternoon, lead; processors only; after the gate review of batch 30)

Gate G2 was NOT passed (coord/GATES.md, decision 0047, stage/G2/GATE_REVIEW.md). This session did the cheap tests the
review named and the corrections it listed. No helper package finished since batch 28; nothing of another package was
left uncommitted. The worktree held one uncommitted pair, the full checksum pass of the stage check (started by the gate
reviewer at 14:18, on 3fcd428): kept as stage/G2/VERIFY_RESULTS_FULL-3fcd428.{md,json} (PASS, 31,404 files, every byte
read), the cached result of 6d1d18a restored.

### 13.1 Condition (b), the finder on restart files (FP, FPb)

Predictions FP0-FP8 in periodic_threshold/JOURNAL.md before the runs; outcomes there. Confirmed from the status files
(the only place 'found' is read): P0L6 t = 140 found with 4000 flow iterations, two start radii, masses 6.298-6.309 at
mean radius 0.104 against the line's 6.28 at 0.103 [VERIFIED, A-20261126-233542-fd9f9f0]; S1L t = 220 found from 0.16
with 1927 iterations, m 10.73 at 0.161 [VERIFIED, A-20261126-234232-84f3e98]; no acceptance anywhere without a trapped
round sphere. Not confirmed: that the finder works from the decks' start radii in S1L (it does not in 4000
iterations), and that polishing rejects the divergent flow of P0L6 at t = 118.1 (no restart file there). Wrong on
record and corrected: the verifier's "tracked shells trapped in the code from t = 122.2" is not a trapped surface of
the slice (at t = 130 no round sphere at r 0.005-0.5 is trapped; FP3); S1L's first trapped round sphere is earlier
than predicted (FP6 refuted). The track's action: condition (b) is partly met; the request to core is updated (outbox
finder-slow-convergence-box) with S1L's file as the reproducer; G3 decks get flow_iterations >= 4000 with polishing.

### 13.2 Condition (a), the constraint floor (C3-F)

Predictions in threshold_ball entries 16 and 17 before the runs; outcomes there. Confirmed from the history and table outputs: C3-F (A-20261126-234222-dbf8624) repeats S2c-A at t = 0.25 to the printed digits; no first-step jump; the early H rise is the t = 0 momentum residual (converging 60-fold in M, 18-fold in H at 0.25 from M/16 to M/32). C3-G (A-20261126-235005-d58354f): with the gauge frozen and particles at rest the line ratio at t = 1 is 0.210 (0.129 with the live gauge): the prediction that the floor would fall is refuted. Not confirmed: a cause; the candidates left are the level faces in the matter, the vacuum exterior and boundary, and the ball edge. Wrong on record: CF1's normalization (S_x = 0 at t = 0).

### 13.3 Second verifier's findings (VERIFIER.md section 4) and the gate review's corrections (section 6)

1. Dust clock from the snapshots' proper time: adopted. S1L's first crossing is (5.99, 6.94] t_H on the dust's own clock
   (verifier run A-20261126-223151-8310871), replacing the lead's bound from int alpha_min dt; A2X (ii) "not decidable"
   and the HANDOFF trap "particle files hold x, u_i, m only" are withdrawn (the snapshots carry each particle's proper
   time; periodic_threshold JOURNAL correction entry of batch 31).
2. P0L6 stall dated from t = 121.4 (finder) and 136 (line): both stated, as different events (note V.D, OPEN).
3. "Through turnaround and collapse" -> "to their turnaround within 3.3 per cent, up to 42 per cent apart in collapse"
   (note V.D, CHECKLIST C21).
4. Table V names the same-cell signal; the invariant one (3.5-15 times smaller) is stated beside it in the text (note V.B).
5. "With finite fields" (note V.B).
6. K4c: the processor member and the card member agree to 13 digits in the line ratio (verifier); CHECKLIST C3 keeps "to
   1e-3" as the lead's measure and the verifier's 13 digits as the stronger one [record only, no verdict changes].
Gate review section 6: items 1-7 done in note main.tex and the scripts (run A-20261126-234358-f761d8d, compiled, checker
0 undefined, 0 overfull; page 7 read), item 8 done (STAGE_REPORT regenerated, EVIDENCE header, C9 text, C18 set,
OPEN adds P18 at tau 40 and AZ1's first clause, S1-S3 of S1L judged: A-20261126-234332-ec02d47).

## 14. Batch 34 (2026-11-27 afternoon, lead; first round of the new usage week; conditions (a)-(d) of 0047)

No helper package finished since batch 31; the worktree was clean at the start (merge of main only). One message
received: core's answer `finder-box-and-level-faces` (core/faces-finder, 2026-11-28 00:13Z), acknowledged. What I
checked from artefacts, not from conclusions:

### 14.1 Core's finder answer, checked on our files (FD, A-20261128-004123-bc1fcf8; prediction first)

Confirmed independently, with the release v0.8 threaded processor build and only `flow = shear` added to our new deck
lines: S1L t = 220 area mass 10.73958040610838 from three starts (core: 10.73958041, five starts), P0L6 t = 140
6.303242134205 (core: 6.30324213), nothing at P0L6 t = 130 (core: reason 4, 16-18 iterations; ours 14-18). New, not
in core's message: S1L is found at t = 190.0 (m 7.6056, r 0.0912) and 198.7 (m 8.3362, r 0.1004), inside radii where
no round sphere is trapped. Not checked: core's trapped_tol (faces-finder build; card build unchecked until q0086) and
its claim that our standard-flow masses carry ~1e-3 (consistent with our 10.73 at 1927 iterations against 10.7396).
Track action: the new deck peak_leak_f carries flow = shear; condition (b) is met on the existing files except the
t = 118.1 event, which has no restart file.

### 14.2 The batch-31 test C3-G, re-read (threshold_ball entry 18)

WRONG as a reading: with the gauge frozen and the particles held at rest the matter cannot follow the evolving
geometry, so that test makes a constraint violation whatever the cause; R-split (A-20261128-004947-8fc6ba9) shows it
did: C3-G's matter part at t = 1 is 0.174, three times the live member's 0.059. The outcome numbers stand; the reading
"neither the gauge nor the motion makes the floor" is withdrawn (it is quoted in decision 0047 item 6; outbox to orch).

### 14.3 What the failing line ratio is made of (R-split; OH)

Confirmed from the registered tables: the SCOPE section-3 line ratio (weight x^2 dx, the same as edge_compare.py) is
dominated from t ~ 1 by the outermost cells next to the outflow faces, in S2c-A/B and in the bracket members
B-d0.42/B-d0.40 alike, and that part does not fall with the mesh; the matter part of the smooth CIC member falls at
order 1.9. Not confirmed: that the outer faces CAUSE it (OB, outer faces at 32, running) and that level faces in the
matter do not add to it (LF, running). OH (offline H on the line, A-20261128-005454-eb7b26b) could not decide between
fields and diagnostic: the line reader is not accurate enough once the source puts grid-scale structure into the
fields; the gate review's 3D version remains undone.

### 14.4 Conditions (c) and (d) designed and queued (predictions A2Q and F1-F3 written and committed first)

q0089 a-s1l-quarter (S1L at a quarter amplitude, data A-20261128-003940-60a3521 checked against D-q, smoke
A-20261128-004246-89d4d0b) and q0090 a-s1l-finder (S1L on the new deck, smoke A-20261128-004246-1c854c6). The quarter
member can refute the first-order class and the gradient-expansion coefficient; it cannot separate the nonlinear
zeta-delta relation from an (aH/k)^2 correction (written before the run). SM-q's start-up step clause was refuted and I
queued nonetheless, with the reason on record (periodic_threshold JOURNAL, 16:52 PST).

### 14.5 Outcomes that ended after 14.3 was written (17:08-17:29 PST)

OB holds on its cause clause (faces at 32 cut the 13-16 part 300-fold; A-20261128-004659-f512816, reader
A-20261128-010702-44edae6), its total clause refuted at t = 1; LF refuted (a level face in the matter keeps the
interior residual 2.4x higher at t = 2; A-20261128-005331-874ec88, reader A-20261128-011717-7db1434 after the failed
A-20261128-011658-019b3f8); FR (core-v0.6 face set, A-20261128-011908-0e41713 after the failed start
A-20261128-011804-365c88b, reader A-20261128-012759-577c95b) cuts the outer part 70-100-fold to t = 2. Figures of all
three readers looked at. Not confirmed: that the face set holds over ~45 M (core's own ball says it weakens with time).

## 15. Batch 40 (2026-11-27 night, lead; q0090 read, condition (a) on processors, core-v0.9 released)

No helper package finished since batch 34; the worktree was clean at the start (merge of main only). Messages
received and acknowledged: core `outer-faces-of-the-ball-and-finder-answered` (02:10Z) and
`core-v09-released-executable-for-retests` (07:40Z), orch `queue-done-means-completed-audit`, kb
`claims5-cited-claims-read`. What I checked from artefacts, not from conclusions:

### 15.1 q0090 (S1L-F, condition (d)): jobs, closing, outcome against F1-F3

The entry is done with its jobs completed (chain STATUS DONE at tlim 205 after nine segments, eight cut by SIGTERM and
continued; `nrpic-queue audit` lists it completed). Closed with `nrpic-run finish` (827 files, 1.063 card-hours).
Read with a new registered reader (f_read.py; A-20261128-073831-fce5805 after a first pass A-20261128-073739-d0bfd67
that compared rows of a superseded chain segment of S1L, kept): the finder finds S1L's horizon from t = 169.28 (area
mass 5.83, mean radius 0.067), earlier than F1's window (178, 195]; six of the 57 later searches stop at the
iteration cap. The section-3 ratio outside the found horizon at detection is 0.514: condition (d) is NOT met (F2 held
as predicted). F3 refuted: the history departs from S1L's by ~1e-3 in alpha_min in one step at t = 50, S1L's own
restart point (RX below). The find at 169.3 is consistent with S1L's restart-file probes (FD) at 190.0 within 1.1e-3
in mass; it has no second check of its own (no restart file probed between 169 and 178).

### 15.2 kb's claims5 note

Four superseded claims are cited, by the classifier, at lines that quote paper locators, not claim ids
(periodic_threshold/DESIGN.md:180, conv_ball/DESIGN.md:153, scope/SCOPE.md:285, criteria/JOURNAL.md:10-11, G0 stage
files): read; each line states the paper at its locator and none states the one-particle-per-cell reading as the
paper's. No edit; journals and the signed G0 package stay as written.

### 15.3 Condition (a): does the face part converge? (FC, threshold_ball entry 19; core's item 4)

A full-mesh pair to t = 45 does not fit processors (S2c-B alone took 9987 s to t = 1 on two threads). I used a pair
with coarse inner levels and EVERY cell halved, since the band 13-16 cannot see the matter before t ~ 5.7; checked
first that the proxy stands for the full meshes (FC0: N4F = FR within 1e-3, N8 = S2c-B within 1e-4 in that band) and
that the nests of the earlier pair S2c-A/S2c-B do halve the outer cells (root 32^3 vs 64^3 over [-16, 16]). Outcome
(A-20261128-073120-9feebf2, reader A-20261128-080645-b3c9c7c; figure looked at): the face part does not converge, stock
(0.70-0.92 coarse/fine) or with core-v0.6's face set (0.64-0.87; level ~100x lower). FC2 refuted toward no gain from
refinement. Track action: the whole-line bound of 0047 2(a) cannot be met by refinement in any member with outflow
faces; ruling asked (outbox to orch); every part read separately; RT2a measures distance plus set over 45 M.

### 15.4 Condition (a): the retest on core-v0.9, queued (RT2a, threshold_ball entry 20)

core-v0.9 is released by core (card check PASS; scratch/core/exe/core_nrpic_v09). Predictions R1-R3 written and
committed before the entries; decks nest16_L32_fr and nest32_L32_fr smoke-tested on core's v0.9 processor build
(A-20261128-075804-b2908e4: three cycles each, face set and region keys accepted, region.hst written); queued q0108
(mesh A, cap 0.5) and q0109 (mesh B, cap 1.2), priority 2. Mesh C (8.6 card-hours on v0.6) is not queued: the pair A/B
at B's detection time answers "falling with the mesh at fixed sampling" for the part that can fall.

### 15.5 S1L's restart step and RX

F3 failed because S1L's history jumps by ~1e-3 in alpha_min at t = 50, S1L's restart point, while S1L-F agrees with S1L's superseded uninterrupted segment to 1e-11 up to t = 66. RX (A-20261128-074500-daf8285, reader A-20261128-082812-53d2583, figure looked at; prediction first) shows that on processors (v0.6 and v0.8) a continued run of the box deck repeats the straight one within 2.5e-15 at t ~ 0.02. Confirmed: restart exactness at round-off on processors at an early state. Not confirmed: the cause of the card step at t = 50 (card path or a late state); next test written in the periodic_threshold journal (processors from S1L's rst at t = 50); question to core. Track action: every horizon time or mass from a continued card chain carries this ~1e-3 spread until it is explained (risk 54).

## 16. Batch 41 (2026-11-28 morning, lead; q0089 and q0108 read, after decision 0051)

No helper ran in this batch; the lead read the two card runs that had ended, from their registered outputs, with
readers registered this session; every number below has its run id, every figure was looked at. Card-hours: 2.2517
(q0089, 19 jobs) and 0.0908 (q0108, 4 jobs) closed this session; none newly queued.

### 16.1 Condition (c): A2Q (periodic_threshold, prediction 2026-11-27 16:39 PST)

Confirmed from the artefacts: chain DONE at tlim 410 (events.log), 592 finder searches none found (status file),
first crossing along z in (34.77, 35.28] t_H (a2_invariant.py A-20261128-160444-e6c646e, sign of det(dx/dq);
a2_crossing.py A-20261128-160447-c41d66a), central particle at rest (a2_probe_check.py A-20261128-160446-6c171f3).
A2Q HOLDS; c = 2 REFUTED as written; c measured 1.45-1.78 at the quarter amplitude. Could not confirm: the Newtonian
quarter-amplitude crossing (a scaled premise, not a run). Figure defects seen: fig_a2_probe.png is titled "S1L"
(known, cosmetic). Track action: (c) recorded as PARTLY met in OPEN.md - the class confirmed at a third amplitude
and the coefficient measured, the mechanism within the class not separated (as written before the run).

### 16.2 Condition (a): RT2a-A (threshold_ball entry 21)

q0108 ended FAILED at the NRPIC guard (t = 48.140625). From the chain's events.log and segment logs: not a set-up
error (segments 1-3 cut by SIGTERM and continued as designed; segment 4 ran 4.3 min to the stop). Prediction GA
written before the processor run; GA HOLDS (A-20261128-160727-0d75d4e: same cycle, cell and count of non-finite
values from the t = 48.0 restart file in 9 cycles). Finding: the known mesh-A blow-up of entry 5 repeats on the release
build with faces at 32 and the face set, inside the matter, not at the faces. Reader rt2a_read.py (new; registered
A-20261128-160831-6fd1da1; fig_rt2a.png looked at): RA1 holds (face set 6-7x on the outer part over 45 M), RA2 refuted
at t = 45.75 (interior part 1.59x lower on v0.9), RA3 holds (exterior ratio 0.907 at the first row with a held
horizon; 95 per cent of E inside the horizon). Judged against 0051 item 4 as written: mesh A misses the bound by 9x;
the outer part, normalised by the exterior, is 0.150 even with faces at 32 and the set. Defect of the reader seen and
not fixed: none. Limitation: region rows every 0.25 M, the finder every 0.125 M; the region row holds a horizon only
where the latest search found one (46.0 and 47.0 here).

### 16.3 What is still pending

q0109 (B-F, mesh B, cap 1.2 card-hours) waits in the shared queue (five jobs of other owners in Slurm at 08:00 PST).
It is read with rt2a_read.py (add B-F=<run dir>) and analyse.py at its detection; R1-R3 of entry 20 are judged then.

## 17. Batch 44 (2026-11-28 night, lead; q0109 read, restart audit, condition (c) on paper)

No helper ran in this batch; the lead read the card run that had ended from its registered outputs with a reader
registered this session (predictions RB4-RB7 committed before it ran, threshold_ball entry 22); every number has its
run id; both figures were looked at. Card-hours closed this session: 0.6172 (q0109, 3 jobs, two cut by preemption and
continued by the chain). None newly queued (the reruns wait for release core-v0.10).

### 17.1 Condition (a): RT2a-B (threshold_ball entries 20, 22)

Confirmed from the artefacts: chain/STATUS DONE at t = 51, cycle 6528 (events.log); 468 finder searches, 81 found,
persistent from 45.9375 (status file; detection rule of entry 1, analyse.persistence). Reader rt2a_judge.py (new;
A-20261129-055646-5ed9a78; fig_rt2a_judge.png). Outcomes: R1 partly refuted (first-find clause), R2 refuted (0.688,
the matter part, not the faces), R3 refuted on the line on both clauses (line normalisation differs between meshes;
in region norms the outer clause holds), RB4 holds (0.977 at detection: NOT MET), RB5 first clause refuted (finer
mesh higher), RB6 refuted (inner part does not fall with the mesh), RB7 first clause holds, second refuted at the
detection row only. New fact the earlier sessions could not see: after the horizon excises the matter (t > 47.1) the
exterior holds 50-97 per cent of the box E, and the ratio as written is still 0.43-0.58; the normalisation argument
of decision 0052 item 3 explains the value at detection, not the value after it. Against the box E of t = 0 the
exterior norm is 0.075-0.102 from 46.75 to 51. Premise corrected from the decks: the older bracket members also had
faces at 32. Defect of the reader seen and not fixed: none; limitation: rt2a_judge.py reads only region rows (every
0.125 M on B, 0.25 on A) and the line outputs (every 0.25).

### 17.2 Restart defect (0054 item 2, 0055 item 3)

restart_audit.py (new; A-20261129-060054-fa94406 after a defective first attempt A-20261129-060027-bf7d4b3 that read
dt as the restart time - RegionIndcs has 19 ints - kept; fig_restart_audit.png). Cross-checked: core's message of
18:58Z continued S1L from t = 50, which the audit lists. Results resting on continued chains with deposit_adaptive:
(b), (d), A2 and A2Q of (c), DR's P0L6 half. Not touched: (a), A2H, P0L, Szekeres. Reruns RR1-RR3 (~3.8 card-hours)
planned for core-v0.10 with predictions (periodic_threshold JOURNAL 2026-11-28 22:05).

### 17.3 Condition (c): the orchestrator's candidate, on paper

As derived (t ~ a^(3/2), local scale factor e^zeta) the candidate gives exp(3 zeta/2) in time, c = 1 in the track's
definition; A2H (not touched by the restart defect) measures a time lag (1.358, 1.408] against 1.248: refuted as
derived, under the premise of the scaled Newtonian reference. Read as the exponent of a (c = 3/2) it fits all three
measurements but is not derived. Its constant-shift run is a no-op in this pipeline (make_peak_ic.py lines 119-121)
and a coordinate rescaling in GR. Not run this session: the Newtonian pair N-q / N-q-psi that separates the data's
length map from dynamics (predictions written; processors only). A second agent has not checked this derivation.

### 17.4 What is still pending

No card run of A is queued or running. RR1-RR3 wait for core-v0.10 (q0115 is core's card check of the candidate).

## 18. Batch 46 (2026-12-01 morning, lead; reruns queued on core-v0.10, derivation for (c), spherical pair)

No helper package ended since batch 44; this section reviews the lead's own new artefacts for the next reader.
- Queued first (priority 2, predictions committed before each entry): RR1 q0124, RR3 q0125, RR2 q0126 on the v0.10
  card build with the shear-flow finder (grid ntheta 16, lmax 8), and the domain leg DL q0130 after its smoke test
  (DL0 held, A-20261201-123921-551e8f4: the faces-at-64 deck equals mesh B inside |x| < 29 at t = 0, con_Mx differs
  at 29.5-31.5 only, where RT2a-B's stencils met its ghost fill). None started in the session: both cards ran another
  user's jobs.
- DERIVATION_C.md: checked by the lead in two ways only - the analytic first-order coefficient against finite
  differences of the exact cycloid (1.020 against 1.0199, c_sph.py A-20261201-124915-6a23d9b, fig_c_sph.png looked
  at) and the locators of every input line. Not checked: the second-order algebra by a second person (asked of orch),
  and whether the dust expansion at the peak is the one the code evolves (the deposit smooths the centre).
- P0X (prediction committed 04:52) REFUTED: the code's spherical first crossing is 27-34 per cent late on the dust
  clock against the exact LTB of its own data. fig_a2x.png of P0L_inv looked at: the probe's proper time separates
  from coordinate time from t ~ 50 (central lapse collapse); min J ~ 0.01 at t = 60 and 7.9e-5 at 80 before turning
  negative at 90. What is NOT known: whether reference B reproduces P0L's deposited central density (the deposit and
  filter smooth the peak); until that is checked the 27-34 per cent mixes a reference defect and a code delay.
- FG first attempt failed on my own arithmetic (restart index 00012 is t = 40); stopped by process id, kept on record,
  rerun with 00014 (t = 48).
- Card-hours: none ran. Processor runs: 3 completed or failed (smoke, c_sph, FG-1), 3 running (N-q128, P0 pair's
  N-P0, FG-2).

## 19. Batch 49 (2026-12-01 morning, lead; the fresh-context check of DERIVATION_C.md applied, resolution tests started)

Package reviewed: stage/G2/derivation_check/ (helper of batch 48b; CHECK.md, JOURNAL.md, scripts c1_check.py and
p0l_check.py, runs A-20261201-142451-ca57a5d, -142506-b190f2d, -142716-8307a10). Checked from the artefacts:
- Confirmed: the slice part of p0l_check.py, called from my own wrapper id_slice.py on P0's data (dry run in
  scratch/A-emd-pbh/tmp/idslice_try), reproduces the checker's table: LTB crunch 56.83 / 61.45 / 69.71 / 82.55 /
  101.65 for r0 = 0.30-1.52 on +x and 59.94 on the diagonal; ID deposit at the peak 1.45122; central crunch 49.05 (target,
  finite-difference div v) and 58.70 (ID deposit). Not independent of the checker's code (imported), but the inputs and
  the call are mine.
- Confirmed by arithmetic: S1L c = (2/3) ln(6.19/3.73)/0.29636 = 1.14 and ln(7.21/3.59) gives 1.57; S1L-q with the
  printed bracket 1.39-1.86; with the measured N-q128 bracket (29.28, 29.87]: 1.37-1.68 (1.58 interpolated).
- Figures looked at: fig_c1_check.png (measured bars above the proxy curves; first-order line 1.02), fig_p0l_shells.png
  (code shells turn around later and higher than LTB for r0 <= 0.91; r0 = 1.52 follows LTB; the inner shells pass the
  centre together near tau 76), fig_p0l_centre.png (code's t = 0 E sawtooth with jumps at x = +-0.3125, +-0.625 below the
  ID deposit; felt mass of r0 = 0.30 dips to ~0.78 near tau 12), and the a2_crossing figures of N-P0 and N-q128 (both
  runs finished and closed this session).
- Not confirmed (not rechecked): the trajectory reading of the shells' passage times (75.87 etc.) - taken from the
  check; my own reader of the trajectory file was not written this session.
- What the track does about each finding: the two table entries corrected and the S1L-q interpolated crossing named
  (DERIVATION_C.md section 1); "about half" withdrawn for 0.1-0.5 against the code's spherical pair (sections 0, 6);
  P0X restated as 33.5 / 23.5 per cent, "27-34" and the reading of a small coordinate Jacobian as compression withdrawn
  (section 7); N-P0's crossing recorded as refuting my prediction; the sum 1.2-1.3 withdrawn; condition (c) not judged
  until the lateness is explained (OPEN.md); the deposit steps asked of core (outbox b49-deposit-steps-at-root-faces);
  the four tests of CHECK.md 2.6 written with predictions (periodic_threshold JOURNAL 09:22, 09:27) and started:
  ID2 + P2p data (A-20261201-172359-61173d5), NB (A-20261201-172403-ac06e1b), P2p data + smoke (A-20261201-172832-0d02a5e);
  N2 after ID2's data; P2p on a card after its smoke test.
Card queue: q0124 (RR1) ended at its segment cap after 50 min (t 0 to 166.56, 26 finder searches from 150.5, none
found, reason 4 each: no false acceptance; prediction (i) window starts at 168.28, not yet reached); continued in place
as q0138. q0126 and q0130 re-queued with enough segments (q0139, q0140). continue_chain.sh now tests its dispatch with
nrpic-queue check-dispatch, as harness/RULES.md asks.

## 20. Batch 56 (2026-12-01 night, lead; RR1, NB and N2 read; core's answer on the deposit steps; DISK.md)

No helper packages finished since batch 49; this section checks the runs that ended against their predictions, from
the artefacts, with readers run by me.

- RR1 (q0124 + q0138, A-20261201-123639-06316f0, chain DONE, 1.05 card-hours): closed; read by A-20261202-054047-714cd8a
  (f_read.py; finder_probe_box.py with the new --grid on peak.00007.rst, t = 180.004, header read). CONFIRMED: (i)
  first find 169.28, (ii) ratio outside the horizon 0.514 at t = 169.59, (iii) mass 5.829, (iv) 16/8, 17/16, 32/16
  give 6.679, 6.684, 6.682 from two start radii. Figures f_read/fig_s1l_finder.png and grid_32_16/fig_finder_probe_box.png
  looked at. Not explained: the whole-box ratio jumps to ~1.5 near t = 187 (recorded, not a gate quantity).
- NB (A-20261201-172403-ac06e1b) and N2 (A-20261201-182112-b4bcbab): closed (92 and 87 files checksummed). Their own
  reader (a2_crossing.py, run inside the script) gives NB (4.863, 5.041] t_H and N2 (4.036, 4.193] t_H. CONFIRMED for N2
  with my own reader (crossing_check.py, no shared code: forward neighbour separation and J), A-20261202-053908-7d13e37:
  same bracket for both measures; NB's check was still reading at 21:51 (outcome in periodic_threshold JOURNAL when it
  ends). Both figures fig_a2_crossing.png looked at; small figure defect: the y label and the right end of the x label
  are clipped (figure layout of a2_crossing.py), not fixed this session.
- Predictions: NB HOLDS, N2 HOLDS (mine), the checker's "below ~10 per cent" NOT MET as written (12.5 interpolated).
- What the track does with it: "under-resolution of the peak" is VERIFIED for the Newtonian control (N2 could have
  refuted it); not separated between particles and mesh: NP started (A-20261202-054520-4963fc5) and NM to be started,
  predictions 21:45 written first. The GR evolution part waits for P2p (q0144); an interpretation clause for P2p after
  core's answer (cap at the root level at P2p's density) was written before P2p runs.
- Core's answer (0064 item 5) applied in OPEN.md: cap and particles per cell of every member; which gate results depend
  on the steps.
- DISK.md written from two registered readings; nothing deleted.
- Defects found in my own records this session: three journal headings carried a planned time instead of the time
  `date` printed; corrected in separate commits. OPEN.md first said (b) "met"; corrected to "partly" (P0L6's files are
  from a chain continued under v0.6, decision 0055 item 3).
- Addendum 21:57: my NB check ended: the separation measure gives a2_crossing's bracket (CONFIRMED), but J inverts one
  snapshot earlier (my own J clause FAILED). WRONG as a comparison until restated: GR members were read in J, the
  Newtonian controls in the axis separation; the track restates the Newtonian crossings in J before (c) (RISKS 70).

## 21. Batch 62 (2026-12-02 early morning, lead; NP and NM read; every Newtonian control in the J measure; the spread test prepared)

No helper packages finished since batch 56. This section checks what ended against its predictions, with readers run
by me, and records what the track does with each failure.

- NP (A-20261202-054520-4963fc5) and NM (A-20261202-055650-2153618): closed (87 files checksummed each). Their own
  reader a2_crossing.py gives NP (4.689, 4.863] and NM (2.445, 2.558] t_H; CONFIRMED with my reader crossing_check.py
  (A-20261202-105640-a3215a1, which shares no code with it) in the separation measure, and in J. Figures
  NP/a2/fig_a2_crossing.png, NM/a2/fig_a2_crossing.png, fig_NM_check.png, fig_NP0_check.png looked at.
  WRONG (my predictions of 2026-12-01 21:45): NP was to fall in [3.95, 4.45] (particles alone cure the lateness): it did
  not (same J bracket as N-P0). NM was to stay in [4.60, 5.10]: it crossed 32 per cent BEFORE the continuum; the reading
  attached to its refutation clause ("the mesh alone cures most of it") is withdrawn, because NM overshoots rather than
  converging. What the track does: both stay on record as failed; the judgement of batch 49 ("under-resolution by the
  particle lattice and its deposit") is narrowed for Newton to the deposit and force scale (h_m), with the particle
  spacing a limit (h_p <= 2 h_m); the cause of NM's early crossing (discreteness at h_m = h_p/4) is JUDGEMENT, untested.
- Risk 70 (measure mismatch) CLOSED: every Newtonian control is now stated in both measures (A-20261202-105640-a3215a1,
  A-20261202-105929-b9e7a1b; summary A-20261202-110046-9bb3966, fig_newton_measures.png looked at). Only the spherical
  N-P0/NB move (one snapshot earlier in J, at an off-centre cell); the triaxial references N-z128, N-z, N-q128 do not, so
  every c of S1L and S1L-q stands. NOT CONFIRMED: c_sph in the global J on both sides (the checker read the central
  cell's J); left to the fresh reader (OPEN.md list, item 6 (iv)).
- Found while reading [VERIFIED by reading the two scripts]: a2_invariant.py (GR) takes the minimum of J over the
  lattice, the checker's p0l_check.py the central cell; they differ by one snapshot on N-P0. Every GR crossing of the
  track used a2_invariant.py; the checker's c_sph is the one number read the other way.
- RR2 (q0139, A-20261202-062750-f188241): running (segment 2 of 4, t = 297 at 03:04), not closed, not read. Its
  in-run finder status file shows 412 searches, none accepted, every one ending at reason 4 (mean radius negative):
  the no-false-acceptance clause will hold in the weak sense only (no trapped test reached). The crossing prediction
  ((340, 345], 350 at the latest) is judged when it ends.
- Two Newtonian twins of the root-capped GR source started with predictions (03:02): N64 (A-20261202-110311-b59d53d)
  and NP64 (A-20261202-110312-33d57a0). Their outcome is in periodic_threshold/JOURNAL.md if they ended in this session,
  else for the next lead.
- Core's continuous spread of capped clouds (0072 item 7): members and predictions written before the executables
  exist (JOURNAL 03:04): processors first (S0a-S0d), then P0S with its control P0C (about 1.0 card-hours, priority 2),
  then P2pS, then RR1 with the option for (d). Nothing entered.
- Messages acknowledged: decisions 0069 (item 5: (b) needs no rerun of P0L6), 0070, 0072; release core-v0.12; core's
  item-14 answer (the change and its cost).
- Addendum 03:39 PST, NP64 read (A-20261202-110312-33d57a0, reader A-20261202-113647-b9f7be5, summary
  A-20261202-113803-fdcfd09; figures looked at): WRONG (my prediction of 03:02, "within one snapshot of N64"): NP64 is
  four snapshots earlier (42.8 against 64.3 per cent). The intermediate reading of this section ("a matter of the mesh,
  not of the particles") and my 03:02 P2p expectation are withdrawn: the six Newtonian controls show a resolution effect
  that converges when particles and mesh are refined together; neither alone cures it. What the track does: OPEN.md,
  STATUS, HANDOFF, RISKS 72 and the request to the orchestrator corrected in this session; P2p (ii') stands as written.

## 22. Batch 63 (2026-12-02 04:22-04:39 PST, lead; the spread test of core's option with the cubic cloud)

No helper package finished since batch 62; nothing ended on the cards (q0140 DL running its first segment, q0139 RR2
segment 3 pending). Checked from the artefacts, by the lead, this session:
- Core's claim (deposit.md section 8 on core/tracks-acf; run core-20261202-112116-314c2c7): steps 2.47 and 4.80 per cent
  with pcs uniform, 0.15 and 0.46 with pcs shape, on P0's data at t = 0. CONFIRMED in our own measure on our own deck
  (A-20261202-122719-9f59c46): 1.14 -> 0.069 and 2.03 -> 0.26 per cent, ratios 16.6 and 7.8 (core 16.5 and 10.4).
  CONFIRMED: the cic uniform tab of this build equals release v0.6's (byte for byte), so the option absent changes
  nothing on our deck; the unfiltered deposited integral agrees to 2.9e-12.
- NOT in core's text and found here: (i) the shape spread raises the source at the peak by 1.1 per cent (1.4436 ->
  1.4607 rho_m), because the uniform spread is a sawtooth inside each root cell, not a constant (fig_deposit_t0.png);
  (ii) the filtered integral (column 24) moves by 9.4e-6 relative with the spread. Both posted to core
  (outbox 2026-12-02T12:37Z). What the track does: the spread pair (q0165) is read as a test of the uniform spread's
  sawtooth as a whole (steps and peak deficit together), not of "the steps" (RISKS 75).
- Wrong in my own work: the 04:25 prediction S0c' (variance argument) is refuted; the first S0 attempt failed because
  the key must be in the deck (now inputs/peak_leak_pcs.athinput); editing a script while a run executes it broke that
  run's tail (do not edit a running script; recorded in HANDOFF traps).

## 23. Batch 64 (2026-12-02 06:11-06:22 PST, lead; RR2 and DL closed and read; RR2-F)

No helper package this round; the lead closed two card chains and read them against predictions written before they
ran (RR2: periodic_threshold JOURNAL 2026-12-01 04:35, restated 2026-12-02 06:15 with the scope of clause (iii);
DL: threshold_ball entry 23 of 2026-12-01 04:39). Every number below is from a registered reader run whose figure I
looked at.
- RR2 (A-20261202-062750-f188241, 1.7525 card-hours): CONFIRMED (i) crossing (340, 345] = (34.77, 35.28] t_H, the v0.8
  bracket, on a chain continued only under v0.10 (reader A-20261202-141539-0ec39e9; fig_a2x.png: min J smooth through
  zero, no step at the restarts 172.7 and 343.9). CONFIRMED (iii) as written, weak sense only: 512 searches, found 0,
  reason 4 after 2 iterations in all (A-20261202-141735-b0c4680). NOT TESTED: (ii)'s axis (the reader gives the
  centre, not the axis); the strong form of (iii) (a trapped test). Consequence: S1L-q's c = 1.37-1.68 now rests on a
  gate-valid run; nothing of (b)-(d) rests on a chain continued with the deposit-restart defect.
- DL (A-20261202-102910-0e8d04c, 0.7003 card-hours): CONFIRMED DL1 (outer part 0.0084-0.0110 of box E(0) over 40-48,
  2.6-4.0x below faces at 32) and DL2 (detection, area mass to 1.4e-5, inner part to 1e-4) (A-20261202-141538-e0e59ca,
  A-20261202-141656-539be16; fig_dl_judge.png, fig_dl_line_rms.png). WRONG (my prediction): DL3 at t = 20, line rms
  13-32 equal within 0.7 per cent (predicted at least 2x lower): the line violation there is made inside before the
  faces' signal arrives. Condition (a) as written: 0.973, NOT MET; the outer leg of 0051 item 4 is shown, the inner
  leg is not (inner part identical on both domains).
- RR2-F (A-20261202-142005-3900379, processors, prediction 06:19 before the run): CONFIRMED F1-F3: the offline repeat
  reproduces the run's search; start_scan + trapped_tol ends at reason 8; every round sphere r = 0.01-0.3 has a
  positive expansion integral (fig_finder_probe_box.png). (b)'s quarter clause holds in the strong form at t = 360.
- Small defect fixed: none. Large one listed: the inner leg of (a) (the smooth-profile bracket pair, approved by 0056
  item 3 and not yet built).

## 24. Batch 68 (2026-12-02 12:05-~12:25 PST, lead; P2p closed and read; RR2-F2; the fresh reader requested)

No helper package finished in this batch; I checked the card member P2p and two processor runs against predictions
written before them (periodic_threshold JOURNAL 2026-12-01 10:06 (ii'), 21:46 cap clause, 2026-12-02 03:02, 12:08, 12:09).
Every number below is from a registered run whose figure I looked at.
- P2p (q0144, A-20261202-125122-f42448f, 0.8394 card-hours, release v0.10; its one continuation at t = 104.47 is after
  every snapshot used): CONFIRMED (ii'): first J <= 0 on the probe proper time in (51.39, 54.10] (band [47, 56]; reader
  A-20261202-200859-69ca8b4, fig_a2x.png; lattice one-to-one, crossing at the centre, centred J the same snapshot).
  Against the GR continuum 4.7-12.0 per cent late (P0L 46.5-57.3), against its own slice 8.6-20.8 (P0L 26.6-33.7)
  (A-20261202-201217-df7324a, fig_p2p_pair.png; tick labels of panel b crowd, the numbers are in p2p_pair.json).
- WRONG (mine): the 03:02 expectation [56, 63]; the basis of the 12:08 expectation (P2p follows the fixed-mesh twin
  NP64; NP64 is 40.6-45.6 per cent late, P2p 4.7-12.0); the premise of the 21:46 cap clause ("P2p does not test the
  deposit scale"): under deposit_adaptive the cap with 8 particles per root cell is one level finer at every density
  above a few rho_m. Withdrawn in the journal; the conclusion the clause would have drawn is not drawn.
- NOT CONFIRMED (cannot be, from these runs): which of the three things P2p changed (initial-data sampling, particle
  spacing, source scale) carries the fall. The decomposition (about 16-17 points initial data, the evolution part
  falling 1.6-3x as the Newtonian controls refined together) is JUDGEMENT; the fresh reader is asked to test it (R3-R5).
- RR2-F2 (A-20261202-200938-c531c8c, processors, grids 16/8 and 17/16; figures looked at): CONFIRMED G1-G3 at t = 343.9:
  the offline repeat reproduces the run (6.2918 against 6.2908 in-run), start_scan + trapped_tol ends at reason 8,
  every round sphere positive. WRONG (low confidence, stated to be tested): the sphere integrals are smaller at 343.9 than
  at 360. (b) now has the strong form at both restart files after the crossing (0075 item 8).
- Condition (c) NOT JUDGED (0061 item 7): request to the orchestrator for a fresh reader, with artefacts, six things to
  compute and R1-R6 with what refutes each (outbox 20261202T201343Z). Nothing entered on the cards (batch rule).
- Small defects fixed: journal heading times corrected to what date printed (12:09, 12:13). Large ones listed: none new.

## 25. Batch 72 (2026-12-02 18:56-~19:10 PST, lead; the spread pair q0165 closed and read in part)

No helper package ran. The lead's own reading, from the artefacts:
- q0165 (A-20261202-220619-cbbdd1b, job 6109 COMPLETED 54:06, 0.90 card-hours): both members stopped "on wall clock
  limit" (logs): P0S at t = 32.27, P0C at 53.30; P0L's crossing lies at code t in (80, 90]. CONFIRMED from the logs:
  neither member crossed, PS1' is not judged. The card step of the shape spread (0.51 s) is 1.75 times the uniform
  one (0.29 s) and 3.0 times P0L's (0.17 s, cic, v0.6); S0 showed no such ratio on processors.
- PS2' CONFIRMED (A-20261203-030333-2d5bc06; fig_deposit_t0.png looked at): the card t = 0 tabs equal the processor
  S0 tabs to the printed digits (P0C against S0 P0U max |dE| = 0).
- PJ1 REFUTED (A-20261203-030330-be45d4d; fig_spread_partial.png looked at): P0C runs ahead of P0L, about 5 code
  units by t = 45. WRONG in the batch-63 design: "P0C is P0L redone on this build" held at t = 0 only. What the track
  does: the q0165 members are read against each other (same build) and never against P0L; the P2p-P0L reading of
  batch 68 is marked as crossing builds (v0.10 against v0.6), with a size of order 5 code units here; separating cloud
  from build needs a cic-uniform member on this build (not approved; asked of orch).
- PJ2 CONFIRMED (same run): P0S's min J below P0C's from t = 7.5, lead 0.94 code units at t = 30 and growing.
  What the pair says: removing the uniform spread's sawtooth (its root-face steps AND its 1.1 per cent peak deficit
  together) advances the collapse at fixed particles and cap. What it does NOT say: which of the two parts carries
  it (they change together in this pair), how large the advance is at the crossing (P0S not continued), or anything
  about the 8-ppc member P2p, whose cap is one level finer. Beside the Newtonian controls: the direction is the one
  of the resolution reading (smoother, less depressed peak source collapses sooner), and its size so far (about 1 unit
  by t = 30 against P0C's 3.9 over P0L) is small against the 20 units the sawtooth reading needs.
- The one continuation of 0074 item 9 entered by the rule written before the reading: P0C, q0172 (0.5 card-hours).

## 26. Batch 74 (2026-12-03 14:14-~14:40 PST, lead; P0C read to its crossing; the two single jobs of 0083 item 6)

Checked from the artefacts (no helpers this batch; every number recomputed by a registered reader, figures looked at):
- q0172 (A-20261203-181313-c67390c, job 6156) CLOSED with nrpic-run finish: P0C_cont ran on the SAME executable as its
  first part (core/tracks-acf athena_gpu, sha256 606aa112...) from t = 53.30 to tlim 97.5, exit 0, 1306 s of card time
  (0.36 card-hours of job). Its history starts at cycle 5718 without a header: the parts join without overlap.
- CONFIRMED: P0C's first J <= 0 in code (85.0, 87.5], probe tau (74.49, 75.50] (joined reader
  A-20261203-221538-974ef8f; fig_a2x.png: min J falls smoothly through the join at 53.30, the bracket marked).
- WRONG (my prediction P0C-cont, 2026-12-02 19:04): (72.5, 85.0] and tau [64, 74], late by one snapshot. The mid-time
  lead of P0C over P0L (4.5-5.1 at t = 35-55) closes to 3.4 by t = 70-75 (A-20261203-221809-55ce82c,
  fig_spread_partial.png); I had subtracted it whole. PS1' P0C ([73.4, 78.4]) CONFIRMED. RISKS 83 new.
- DEFECT fixed: spread_partial.py kept P0L's positive J after its inversion (t = 130), which gave a spurious lead of
  18.55 at t = 80 in A-20261203-221746-24f56f6 (superseded; kept on record). Fixed, committed, rerun.
- CONFIRMED on processors (A-20261203-222124-75985a3, SK1 and SU1): core-v0.13 gives core/tracks-acf's bytes on P0C's
  deck and on P0K's (18 of 18 files each, one cycle; fig_deposit_t0.png). Not confirmed: card arithmetic of the two
  card builds (not testable on processors).
- What the track does: P0C is read against P0S (same build) and, at the crossing, against P0L only through P0L's
  bracket; P0K (q0175, v0.13) separates cloud from build; P0S_cont (q0174, its own build) gives the shape spread's
  crossing. The fresh reader's request is updated with the pair and RISKS 81 (outbox 20261203T222532Z).

## 27. Batch 75 (2026-12-04 03:44-~04:25 PST, lead; P0S read to its crossing; the Delta plan)

Checked from the artefacts (no helpers this batch; numbers recomputed by registered readers, figures looked at):
- q0174 (A-20261204-012854-2a002f8, job 6176, COMPLETED 00:53:22) CLOSED with nrpic-run finish (286 files checksummed):
  batch.list.exe has the sha256 of scratch/core/exe/core_tracks-acf/athena_gpu (606aa112...), the build of P0S's first
  part. It ran from rst/peak.00003.rst (t = 32.27, cycle 3564) to tlim 97.5 (cycle 10244), exit 0, NOT cut; its
  history begins at cycle 3565 without a header. The second single job allowed by 0083 item 6 is not needed.
- q0175's first attempt A-20261204-041718-91b75c0 (job 6184, PREEMPTED after 24:36) closed as failed; the dispatcher
  resubmitted it (A-20261204-062923-b2aaa21, job 6192, PENDING at 04:00 PST). PK1 is not read.
- CONFIRMED: the join is continuous (min J 0.0992 at t = 30.0 from the first part, 0.0812 at 32.5 from the
  continuation; fig_a2x.png and fig_spread_partial.png show no step). PSc2 (8.3 and 10.2 per cent below P0C at
  t = 32.5, 35.0) holds.
- CONFIRMED: P0S's first J <= 0 in code (75.0, 77.5] (16 cells at 77.5), probe tau (67.18, 68.33] (joined reader
  A-20261204-115456-b8eca29). PS1' P0S of 2026-12-02 04:37 holds (earlier than P0C by four snapshots, inside 1-5; tau
  inside [64, 74]); the sawtooth reading (tau <= 60) and "within one snapshot of P0C" are refuted.
- WRONG (my prediction PSc1, 2026-12-03 14:21): (80.0, 87.5] and tau [72.0, 75.5]: early by two snapshots of its lower
  edge. I extrapolated P0S's lead over P0C linearly from t = 20-30; it accelerates (8.42 at t = 70, 9.8 at 72.5;
  A-20261204-115545-4a29881). RISKS 83 amended.
- DEFECT recorded, not fixed: the left title of fig_spread_partial.png is a fixed string ("P0S cut at t = 32.27"); the
  plotted P0S is the joined one (the json and the run.log say so).
- NOT CONFIRMED, and said so in OPEN.md: that the ~13 points the shape spread removes at 1 ppc are the steps alone
  (RISKS 75: the shape spread also raises the peak source by 1.1 per cent) and that one card realisation of each member
  is representative (card scatter not measured). The comparison of P0S (1 ppc, shape) with P2p (8 ppc, uniform, v0.10)
  crosses builds and slices and is not a result.
- What the track does: (c) stays NOT JUDGED; the fresh reader's request stands with P0S added; P0K is read when it
  ends; the within-build ladder of particles per cell with both spreads becomes the Delta run list
  periodic_threshold/lists/delta_spherical_ppc.list (nothing run). RISKS 82 resolved, 84 new.

## 28. Batch 77 (2026-12-05 08:03-~08:45 PST, lead; the fresh reader's report placed; the continuum reference; P0K read; P2C-a entered)

Package reviewed: `stage/G2/fresh_reader/` (helper of batch 76; committed e9e03dea6 and before). Checked from the
artefacts, not from its summary:
- CONFIRMED by rerunning against its outputs: its brackets of the four GR members (fresh_reader.json `gr`) equal the
  ones my readers print (a2x.json of A-20261201-125233-f505653/P0L_inv, A-20261203-221538-974ef8f,
  A-20261204-115456-b8eca29, A-20261202-200859-69ca8b4); its crunch function reproduces in my own continuum_ref.py
  (48.37 at 1.4763 and 50.63 at 1.4695 with its H0 1.12625; A-20261205-161711-036e9f1, CR4). Its figures
  fig_fresh_reader.png and fig_levels.png were looked at in batch 76 by the helper; I relied on its json, not on them.
- WRONG in the reader's attribution (my finding, with locator, run A-20261205-161711-036e9f1): "1.4695 rho_m (id.json
  maxima ... no box-mean removal)". id.json's max_abs_psiN (0.1759748) is the maximum of the builder's ZERO-MEAN psi_N
  (cosmo/ic/make_field.py:38-39, 171); 1 + delta_N_max + 2 max_abs_psiN = 1.469529 equals the mesh value at the cell
  centres nearest the peak (r = 0.2706; make_peak_ic.py:39 puts no cell centre on the peak) to 1e-9. Without the removal
  the numbers would be 1.4800 (peak) and 1.4732 (cell centre). So the 4-7-point difference is the evaluation point, not
  the convention of psi_N. The reader's own json key ("continuum_dictionary_grid_max_1p4695") says grid maximum; its text
  says box mean. The reader's Richardson value 1.4688 extrapolates deposits whose evaluation point moves with h (the
  nearest cell centre is at sqrt(3) h/2), so it is not an estimate of the peak density [JUDGEMENT].
- What the track does about each NOT CONFIRMED item: (1) continuum: reference A named with its reason and locators
  (OPEN.md section "Latenesses against the references"), bracket over A and B quoted until a second reader accepts it
  (request to orch); (2) the decomposition into "initial data" and "evolution" points and the "13 points of sawtooth":
  withdrawn from STATUS.md and OPEN.md; the "own slice" reference is named (the r0 = 0.30 shell from the slice's metric)
  with the two central elements carried as a bracket; (3) P0S-P0C as a t = 0 source difference: recorded as the reader's
  JUDGEMENT, not tested; P2C-a (and, after it, deposit_ppc = 16) is the test of the resolution reading.
- REPORT.md: the helper's Write tool refused it; my Write tool refused it in the same way (the guard keeps report files
  for session replies). Its text is placed unchanged in substance as section "Report" of fresh_reader/README.md (commit
  c80d0da5f). No shell work-around was used; orch is told.

Own work of this batch, checked by its own predictions (periodic_threshold JOURNAL 2026-12-05 08:11, 08:21):
- q0175 (P0K, A-20261204-062923-b2aaa21, job 6192, COMPLETED 28:01) CLOSED with nrpic-run finish (405 files, 9.27 GB).
  Read: P0K equals P0L to 1.3e-14..2.8e-13 relative in min J at t = 10-80 and to 1e-14 in the probe's tau (two card
  builds, v0.6 and v0.13); first J <= 0 in (85.0, 87.5]. PK1 FAILED as written, refuted in favour of the cloud;
  figures fig_a2x.png and fig_spread_partial.png (P0K in the S slot; the script now takes --s-name/--s-label and its
  fixed-title defect of batch 75 is fixed) looked at.
- CR1, CR3, CR4 HOLD; CR2's 1e-6 clause FAILED (5.2e-4; the substantive clause holds). fig_continuum_ref.png looked at
  (panel (c)'s legend overlaps the P0L bars slightly; readable).
- P2C-a: smoke test A-20261205-162138-0300b77 (SC1 holds; SC2 holds at 8 ppc, its card clause failed: the processor
  ratio pcs/cic 1.07 at 1 ppc against the card's 1.7) and one card job, q0183 (reaches t ~ 16-69 [ESTIMATE]).

## 29. Batch 78 (2026-12-06 05:53-~06:10 (date printed 06:09:00 at the close) PST, lead; P2C-a read to t = 45; its continuation entered; one continuum reference)

No helper ran in this batch; the lead's own work was checked against its predictions written before each run.
- q0183 (A-20261205-171255-c7546e2) CLOSED: job 6258 COMPLETED after 56:03, "Terminating on wall clock limit" at
  t = 46.993 (cycle 5067), peak card memory 10781 MiB; card cost 0.63 s per cycle from t ~ 20 (athena.log), inside the
  smoke test's band 0.46-1.8. 231 files, 16.08 GB.
- Reader A-20261206-140044-af63d85 (a2_invariant --n 128, P2p's lattice): lattice one-to-one; min J 0.0153 at t = 45;
  no J <= 0. fig_a2x.png looked at (forward and centred J fall smoothly, no crossing; probe clock equals coordinate
  time to t = 45).
- Comparison A-20261206-140412-4eab712 (p2c_compare.py, new; inputs the four registered a2x.json files): checked
  against its own json at t = 10 and 40 (min J P2C-a 0.3606 and 0.0292, P2p 0.2997 and 0.0083: +20.3 and +252 per
  cent, as printed) and against the reader's rows (P2C-a's 0.0292 at t = 40 is the reader's printed +0.0292).
  PC2 REFUTED at every time (+20 to +252 per cent). fig_p2c_compare.png looked at: left panel shows P2C-a above P2p
  and between P2p and the 1-ppc pair; right panel the opposite signs of the two leads. Its right title is cut at the
  edge (recorded, not rerun).
- NOT CONFIRMED / not done: P2C-a's crossing (q0186); whether v0.10 (P2p) and tracks-acf agree on the cic deck (only
  v0.6 = v0.13 is shown); the cause of the sign change; a second member of either pair.
- What the track does: OPEN.md (c) and STATUS.md carry the reading with its limits; RISKS 87 asks that no 8+-ppc
  member picks its cloud before q0186 is read; the deposit_ppc = 16 variant waits for q0186.
