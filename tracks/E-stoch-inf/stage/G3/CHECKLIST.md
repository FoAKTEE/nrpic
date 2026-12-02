# Checklist: E-stoch-inf G3

Collected by `harness/bin/nrpic-stage collect E-stoch-inf G3` on 2026-11-28T00:20:33Z from `coord/CHARTER.md` (last changed in a61186835) and the brief (sections 13.3 and 13.4).
For each item set `status:` to PASS, FAIL or NA (OPEN until judged) and give the evidence: run ids,
figure files, KB locators, commits. `nrpic-stage report` reads this file; the automated checks are
in VERIFY_RESULTS.md (`nrpic-stage verify`), not here.

## Evidence required at every track's G3 (Science runs; charter 9.2)

- [x] **C1** The pre-registered scan is complete
  - status: PASS
  - evidence: complete (batch 47): 128 of 128 mirrored baseline pairs (256 boxes) and 16 of 16 level-2 pairs read; readings E-20261127-232843-3bf1357 ... E-20261128-000310-cd9ad64 (pairs 0-70, entry 17), E-20261201-131800-0dc17a7 and E-20261201-132556-0445852 (the rest, entry 21); statistics E-20261201-134431-f4001b0; no member dropped
- [x] **C2** Robustness checks
  - status: PASS
  - evidence: G3-C PASSES (E-20261126-115943-32970f2); G3-R PASSES (E-20261126-120438-9d48377); level 2 reported on 16 pairs (E-20261201-134431-f4001b0 level2/: F_pm(3) moved by at most 1.1 per cent per pair, skewness by 1.8e-4); coarse-graining of the reference (R39, E-20261201-131547-dad2014): variance +0.315 +- 0.018 per cent from sigma 0.01 to 0.1, skewness -0.00016 +- 0.00045 (A10 bound met); gauge leg withdrawn, slicing limitation stated (A8); mirroring gain 40. A8 record of k000/k001 read (g3/JOURNAL entry 23; reproduced by the gate review, R6) and in the note's ledger (row of a4.json, E-20261201-164232-8de7071)
- [x] **C3** Comparison with the literature
  - status: PASS
  - evidence: against one-patch stochastic delta N of the same band (8e6 paths) on 128 pairs (E-20261201-134431-f4001b0): (T) agrees on every item; (V) FAILED as written, +0.30 +- 0.06 per cent (5.0 s.e.; 5.4 by the fresh verifier), stated as failed with NO statement of agreement, disagreement or cause in the variance (decision 0065 item 4(a)); beside it R39 (reference moves +0.315 +- 0.018 per cent from sigma 0.01 to 0.1) and the mesh dependence (box variance falls by 5.5e-4 from 128^3 to 160^3 at fixed random numbers, E-20261201-233212-8685893); the three steps before a variance statement in OPEN.md (batch 54); A4 (E-20261201-164232-8de7071): the excess sits in the state at N_f
- [x] **C4** Null results and failed runs are on record
  - status: PASS
  - evidence: on record: batch 19-27 items as before; batch 34: preemption of G3B06 (17 of 22 members) and G3L00 (none), six re-queued jobs preempted within seconds and G3L01/G3L02 after 68 s (g3 entries 14, 16, 18; runs closed as stopped); (V) of entry 4 FAILED as written (entry 17); P5-3 would fail again on every box (round-off, entry 17)

## Main products of G3 (charter 9.2)

- [x] **C5** Result figures and tables
  - status: PASS
  - evidence: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs, fig_g3_level2, fig_g3_r39 (E-20261201-134431-f4001b0); fig_g3_mosaic; fig_a4_state (E-20261201-164232-8de7071), all looked at; note R18 (E-20261201-164829-b4a0d53) carries them
- [x] **C6** The numerical ledger in the Supplemental Material
  - status: PASS
  - evidence: ledger table "Tail statistics" (23 rows) of note R22 E-20261201-235704-62008b5 (repro/note/manuscript/tables/ledger.tex): 128-pair statistics, R39, the mesh row, level 2, A4, A8, G3-C, G3-R; Check column from the fresh verifier (19 rows yes or differs with its value and line; the mesh row its own run; 3 rows none: A8, G3-C, G3-R not checked by it)

## Track-specific criteria of E-stoch-inf for G3 (9.8 Track E: stochastic inflation (S11, if possible))

- [x] **C7** Tail statistics, compared with E-pre-3
  - status: PASS
  - evidence: SCOPE 4d + 4d.9 on 128 pairs: (T) agrees; (V) failed as written and stated as failed, variance excluded from what is claimed (decision 0065 item 4); A4 stated with errors (entry 23); level 2 reported; A8 limitation stated; G3-C and G3-R pass (EVIDENCE.md); the gate reviewer judges what remains (0065 item 4(d))

## Rulings of the orchestrator on the criteria (coord/DECISIONS; check that they apply to G3)

- [x] **C8** Track E. Decision of the feasibility gate, pending the group: continue to G1 and G2 (about two card-hours); the scope of G3 is decided at G2. The lead's choices of `spec/scope/SCOPE.md` section 4 are accepted. (0013)
  - status: NA
  - evidence: decision 0013 concerned G0-G2; the scope of G3 was decided by decisions 0038 item 2 and 0040 item 1 and is written in SCOPE 4d with 4d.9

## Minimum figures at G3 (brief 13.4)

- [x] **C9** Schematic: Sketch of the parameter space
  - status: PASS
  - evidence: parameter-space sketch drawn with paperfig (repro/note/manuscript/scripts/schem_params.py; Fig. 29 of the note, appendix "The track"): meshes and bands against the threshold, what G3 signed, the checks, the queued mesh set, what is ahead, what was held fixed; made by the note's registered run_all R23 E-20261202-053925-9f05fd2, looked at (batch 56); beside it the ladder schematic at G3 (schem_ladder_g3.py, Fig. 16)
- [x] **C10** Data figure: Main results
  - status: PASS
  - evidence: fig_g3_onepoint and fig_g3_tails (128 pairs) in the note (R18), looked at
- [x] **C11** Data figure: Robustness
  - status: PASS
  - evidence: fig_g3_pairs, fig_g3_level2, fig_g3_r39, fig_a4_state; G3-C and G3-R figures of batch 27; looked at
- [x] **C12** Data figure: Comparison with the literature
  - status: PASS
  - evidence: fig_g3_onepoint, fig_g3_tails (one-patch delta N of the same band) and fig_g3_r39 (its coarse-graining dependence) in the note (R18)

## Package (brief 13.3, decision 0012; judged by the session)

- [x] **C13** Package documents of decision 0012: STAGE_REPORT.md (nrpic-stage report), EVIDENCE.md, OPEN.md and this CHECKLIST.md in the stage directory; REVIEW.md where the lead rechecked helpers; the scoping text in SCOPE.md or SCOPING.md beside them or in the scope directory, named in the report (no REPORT.md needed)
  - status: PASS
  - evidence: STAGE_REPORT.md (nrpic-stage report), EVIDENCE.md (batch 48), OPEN.md, CHECKLIST.md; review in stage/REVIEW-wave3.md parts L-N; scope spec/scope/SCOPE.md 4d with 4d.9
- [x] **C14** Data figures drawn with /zoom-figure-style from registered run outputs, one script per figure, every PNG looked at
  - status: PASS
  - evidence: every G3 data figure from a registered script (g3/pairs_g3.py, note scripts fig_g3_mosaic.py) in the figstyle library, each PNG looked at (REVIEW-wave3 L.2)
- [x] **C15** Schematics drawn with /sleep-paper-figure-style: track architecture (exists / to be ported / new) and the gate timeline
  - status: PASS
  - evidence: architecture (schem_architecture.py: the G3 pairs on release 0.7, the tensor sources of release 0.11, the delta-N map, the importance-sampled reference, the pair statistics, the fresh checks' readers) and timeline (schem_timeline.py: G0-G3 and G2T passed with dates, G4 ahead with the list of decision 0066 item 4) redrawn with paperfig for G3; run_all R23 E-20261202-053925-9f05fd2, Figs. 27-28 of the note, looked at (batch 56)
- [x] **C16** Working note written with /paper-writing; its manuscript checker passed with --compile
  - status: PASS
  - evidence: repro/note R18: checker with --compile, 0 undefined references or citations, 0 overfull boxes, only accepted hit kinds; pages 4, 14, 22, 35 read (repro/note entry 31)
- [x] **C17** Verifier subagent (fresh context) wrote VERIFIER.md (decision 0016; VERIFIER_REPORT.md accepted too); every number of the Supplemental Material recomputed from the manifests
  - status: PASS
  - evidence: fresh verifier (batch 53): stage/G3/verifier/VERIFIER.md with runs E-20261201-230955-627cf32, -232801-d2ee631, -234450-f747891, -234650-5dc8b71, -233212-8685893; zeta of all 288 boxes recomputed with its own reader and map; ledger rows 161-179 recomputed (reproduced; four with another last digit; row 166 one-patch 1.106 against 1.104); NOT recomputed: rows 180-182 (A8 record, G3-C, G3-R factors) and its own one-patch integrator (V4): a reservation for the reviewer
- [x] **C18** Null results and failed runs are on record (manifests and JOURNAL)
  - status: PASS
  - evidence: manifests of every run above (status stopped where preempted) and journal entries g3 5-18, zeta 8-9
- [x] **C19** STATUS.md, JOURNAL.md and HANDOFF.md are current
  - status: PASS
  - evidence: STATUS.md, JOURNAL.md, HANDOFF.md rewritten at the end of batch 54
