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
  - evidence: G3-C PASSES (E-20261126-115943-32970f2); G3-R PASSES (E-20261126-120438-9d48377); level 2 reported on 16 pairs (E-20261201-134431-f4001b0 level2/: F_pm(3) moved by at most 1.1 per cent per pair, skewness by 1.8e-4); coarse-graining of the reference (R39, E-20261201-131547-dad2014): variance +0.315 +- 0.018 per cent from sigma 0.01 to 0.1, skewness -0.00016 +- 0.00045 (A10 bound met); gauge leg withdrawn, slicing limitation stated (A8); mirroring gain 40. Open beside it: the A8 record of k000/k001 (rms(alpha - 1)) not read
- [ ] **C3** Comparison with the literature
  - status: OPEN
  - evidence: stated with errors on 128 pairs (E-20261201-134431-f4001b0; g3 entry 21): (T) agrees on every item; (V) differs, +0.30 +- 0.06 per cent (5.0 s.e.) against sigma = 0.01, within the coarse-graining dependence of the reference (R39); A4 (box state at N_f against the reference state) NOT computed: A13 not met until it is
- [x] **C4** Null results and failed runs are on record
  - status: PASS
  - evidence: on record: batch 19-27 items as before; batch 34: preemption of G3B06 (17 of 22 members) and G3L00 (none), six re-queued jobs preempted within seconds and G3L01/G3L02 after 68 s (g3 entries 14, 16, 18; runs closed as stopped); (V) of entry 4 FAILED as written (entry 17); P5-3 would fail again on every box (round-off, entry 17)

## Main products of G3 (charter 9.2)

- [ ] **C5** Result figures and tables
  - status: OPEN
  - evidence: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs on 128 pairs, fig_g3_level2, fig_g3_r39 (E-20261201-134431-f4001b0); fig_g3_mosaic (E-20261128-001644-500a097); the note figures and ledger rows still need the registered run_all that points at E-20261201-134431-f4001b0
- [ ] **C6** The numerical ledger in the Supplemental Material
  - status: OPEN
  - evidence: ledger section 'Tail statistics' of the working note (17 rows, repro/note/manuscript/tables/ledger.tex, run E-20261128-001644-500a097); no independent check yet

## Track-specific criteria of E-stoch-inf for G3 (9.8 Track E: stochastic inflation (S11, if possible))

- [ ] **C7** Tail statistics, compared with E-pre-3
  - status: OPEN
  - evidence: SCOPE 4d + 4d.9 on 128 pairs (g3 entry 21): (T) agrees, (V) failed as written and stated within the coarse-graining dependence of the reference; level 2 reported; A4 open

## Rulings of the orchestrator on the criteria (coord/DECISIONS; check that they apply to G3)

- [x] **C8** Track E. Decision of the feasibility gate, pending the group: continue to G1 and G2 (about two card-hours); the scope of G3 is decided at G2. The lead's choices of `spec/scope/SCOPE.md` section 4 are accepted. (0013)
  - status: NA
  - evidence: decision 0013 concerned G0-G2; the scope of G3 was decided by decisions 0038 item 2 and 0040 item 1 and is written in SCOPE 4d with 4d.9

## Minimum figures at G3 (brief 13.4)

- [ ] **C9** Schematic: Sketch of the parameter space
  - status: OPEN
  - evidence: schematic of the verification ladder at G3 (schem_ladder_g3.py; Fig. 16 of the note); parameter-space sketch not drawn (one scenario, one band)
- [ ] **C10** Data figure: Main results
  - status: OPEN
  - evidence: fig_g3_onepoint and fig_g3_tails of E-20261201-134431-f4001b0 (128 pairs), looked at; in the note after run_all
- [ ] **C11** Data figure: Robustness
  - status: OPEN
  - evidence: fig_g3_pairs, fig_g3_level2 and fig_g3_r39 of E-20261201-134431-f4001b0, looked at; G3-C and G3-R figures of batch 27
- [ ] **C12** Data figure: Comparison with the literature
  - status: OPEN
  - evidence: fig_g3_onepoint, fig_g3_tails (one-patch delta N of the same band) and fig_g3_r39 (its coarse-graining dependence) of E-20261201-134431-f4001b0

## Package (brief 13.3, decision 0012; judged by the session)

- [ ] **C13** Package documents of decision 0012: STAGE_REPORT.md (nrpic-stage report), EVIDENCE.md, OPEN.md and this CHECKLIST.md in the stage directory; REVIEW.md where the lead rechecked helpers; the scoping text in SCOPE.md or SCOPING.md beside them or in the scope directory, named in the report (no REPORT.md needed)
  - status: OPEN
  - evidence: STAGE_REPORT.md (nrpic-stage report), OPEN.md, CHECKLIST.md, review in stage/REVIEW-wave3.md part L; scope in spec/scope/SCOPE.md 4d; EVIDENCE.md not yet written
- [x] **C14** Data figures drawn with /zoom-figure-style from registered run outputs, one script per figure, every PNG looked at
  - status: PASS
  - evidence: every G3 data figure from a registered script (g3/pairs_g3.py, note scripts fig_g3_mosaic.py) in the figstyle library, each PNG looked at (REVIEW-wave3 L.2)
- [ ] **C15** Schematics drawn with /sleep-paper-figure-style: track architecture (exists / to be ported / new) and the gate timeline
  - status: OPEN
  - evidence: ladder schematic at G3 drawn (paperfig); architecture and timeline schematics of the note not updated for G3
- [ ] **C16** Working note written with /paper-writing; its manuscript checker passed with --compile
  - status: OPEN
  - evidence: G3 section V of repro/note/manuscript/main.tex written with the paper-writing guide; checker run with --compile: 0 undefined references, 0 overfull boxes, only earlier hits in scripts; pages 12-15 read; interim text on 71 pairs
- [ ] **C17** Verifier subagent (fresh context) wrote VERIFIER.md (decision 0016; VERIFIER_REPORT.md accepted too); every number of the Supplemental Material recomputed from the manifests
  - status: OPEN
  - evidence: fresh verifier not yet sent: the full set exists now (128 pairs, level 2, R39); A4 first
- [x] **C18** Null results and failed runs are on record (manifests and JOURNAL)
  - status: PASS
  - evidence: manifests of every run above (status stopped where preempted) and journal entries g3 5-18, zeta 8-9
- [x] **C19** STATUS.md, JOURNAL.md and HANDOFF.md are current
  - status: PASS
  - evidence: STATUS.md, JOURNAL.md, HANDOFF.md rewritten at the end of batch 47
