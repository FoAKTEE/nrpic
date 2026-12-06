# OPEN: F-hills G2, as the package stands on 2026-12-06 14:30 UTC (batch 78)

What G2 still lacks, item by item (CHECKLIST ids), with what it waits for and its card-hours
[JUDGEMENT from measured rates]. Allotment 70 (decision 0088 item 4): used 62.94, reserved 0, free 7.06.
No run of this owner is in the queue or in Slurm. Both runs batch 76 entered are read (JOURNAL batch 78):
P76-1 held in all four clauses, P76-2 held, P76-3b and P76-3c failed, C8 failed by its rule, P76-3e held.

## 1. Rulings asked of the orchestrator (outbox b78-c7-c8-read)

1. **C7, the passage item, after P76-1 held.** On the m/16 family the passage is stated to 80 M (m/16
   admissible for the pair through its own first pericentre, error at most 4.14 deg and 0.082 M; the two
   passage meshes agree within 1.35 deg and 0.08 M to 40 M). The encounter with M comes after 80 M and the
   pair's pericentre in the passage (2.110 M at 76.37 M) is deeper than the 3.12 M the test covered. No
   second admissible mesh covers the encounter or the fate. Either the gate review judges the 80-M
   statement (decision 0059 item 3(b)), or a run that brings the encounter inside the admissible time is
   approved. Options and costs [JUDGEMENT, from 0.171 card-hours per M of the m/16 passage]:
   (a) none: G2 goes to review with C7 as stated (FAIL as worded);
   (b) a passage started later or wider (PHASE_PLAN options), so that the pair reaches M before its own
       pericentre; it needs new initial data and two meshes (m/16 and m/24) to the encounter: m/16 about
       15-20 card-hours to 100 M, m/24 more than one 80-GB card (26.3 MiB per slot, passage decks): beyond
       the 7.06 free and beyond one card;
   (c) m/16 passage alone, a second gauge (the gauge leg, item 4): about 3 card-hours to 30 M; it tests
       the gauge, not the mesh, and does not cover the encounter.
2. **C8 after it failed by its rule.** The rule sent to the 1e5-particle member only if C8 were UNDECIDED;
   it is FAILED, so that member was not entered. The drift is the core oscillation this model shows on
   record (docs/TESTLOG.md [BACKGROUND]: the same for 1e3 and 1e4 particles, every seed, sampler, time step
   and cell size tried); no cause is named. Two members would separate model from particle noise, each
   below 10 GB on disk and within the 7.06 free card-hours [JUDGEMENT]:
   (a) the y_c 0.819 clump at 1e5 particles, same deck: 1-2 card-hours (the 1e4 member took 0.73, mostly
       mesh), about 4.5 GB (161 snapshots of 5.6 MB, three restart files of about 1 GB). Prediction to be
       written before any entry; what it would test: a drift that falls by ten with ten times more
       particles is particle noise; a drift that stays is the model or the scheme;
   (b) the least compact clump, y_c 0.900 (compactness lower, oscillation three to four times smaller on
       record), new IC by `problems/ic/make_ic.py st`, a deck with the domain widened to its 14-M radius:
       about 1-2 card-hours, below 5 GB. It changes the clump, so the passage C9 would follow with it.
   Not entered: the rule as written does not call for them, and the orchestrator decides whether C8 is
   tested further within this allotment.

## 2. Has a deck, needs cards

3. **C9, first clump passage** (decision 0013): 2-9 card-hours after item 2; it waits for a clump that
   meets C8 (none does).
4. **C2 gauge leg**: about 3 card-hours for one member of the 1.2-m family to 30 M with another shift
   damping (0069 item 4(b)); fits the 7.06 free beside one of item 2's members, not beside both.
5. **C2 particle-number leg**: the clump members of item 2.

## 3. Needs no card

6. C3: the off-schedule row of m/12 (1.0e-2 at 123.281 M) is unexplained (asked of core, outbox b46).
7. Finder at 200 M on the finer grid (G46-2): processors, about 85 GB resident per case.
8. C10 verification-ladder schematic; C11-C13 convergence, constraint and mosaic figures in the note
   (fig_b76_pair80, fig_b78_clump as sources); C17 note v3 (passage, pair-alone study, clump alone);
   C5/C14 STAGE_REPORT.md by `nrpic-stage report`; C6 the full checksum pass (`nrpic-stage verify
   --full`; q0177 and q0178 were hashed in full at their close, batch 78).
9. **C18 a fresh verifier** (decision 0016). The package can go to one for the items that are read (C2
   mesh leg, C3, C4, C7 as stated, C8 as failed); it is NOT ready for a gate review (C9, C10-C13, C17 and
   the rulings of section 1 are open). The verifier is to be given, not told the conclusions:
   - the criteria: SCOPE.md l. 132-136; decisions 0054 item 1, 0059 item 3, 0069 item 4, 0072 item 5,
     0075 item 9, 0088 item 4; the predictions as written with their commit hashes (JOURNAL: P46, P56-*,
     P60-1, P61-1..4, P64, P76-1, P76-2 at 46cbefe1e (05:35 PST 2026-12-04); P76-3 at 29ca2c95b (05:41 PST, before q0178 was entered at 05:42); R78-0 at cd775d39f), so that
     it can check they precede the runs;
   - the run directories and manifests: A, A2, C, C2 (passage); R12 + B12, R16n + B + B2 (pair alone at
     1.8 m); q0162 F-20261202-152136-83588e1 + q0177 F-20261204-133539-46cbefe (m/24, 1.2 m, 0-80 M),
     q0166 F-20261202-225041-da61d34; the clump alone q0178 F-20261204-135740-5868ebb with its IC in
     F-20261204-133725-31ae175; the build bc-ak05-gpu (sha256 2512c8d5...) and the wrappers
     `binary_conv/scripts/athena_{keep_trackers,resume}_bc.sh`; release core-v0.13 for the clump;
   - the readers `stage/review_wave3/b46_two_res.py`, `b56_pair_alone.py`, `b60_pair_start.py`,
     `b64_pair_close.py`, `b75_pair12.py`, `b76_pair80.py`, `b78_clump.py`,
     `clump_alone/scripts/read_clump.py`, to be re-run or replaced by its own;
   - the request: recompute every number of EVIDENCE.md from the outputs with its own reader (tracker
     separation and phase, the join of q0162 and q0177 including `trk_keep/`, osculating elements, first
     minimum, constraint norms, horizon masses, Lagrangian radii and the r10 slope with its error), check
     the four P76-1 clauses and the C8 rule as written, and say whether the region swap (1.2 m against
     1.8 m) and the pair-alone proxy for the passage are carried correctly.

## 4. Not in G2 (moved or ruled)

- (G2-a) at D >= 2: moved to G3 (0054 item 1).
- Three resolutions of the passage: amended to two meshes, no order (0054 item 1).
- Delta: every pair and passage deck of this track needs more than one 40-GB A100 (P75-M; the 80-M member
  73.1 GB); the ladder stays on anta with one build (0088 item 4). The clump deck fits one (12.0 GB).
  What several cards need from core: outbox b75-delta-mpi-needs.
