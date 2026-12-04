# OPEN: F-hills G2, as the package stands on 2026-12-04 14:00 UTC (batch 76)

What G2 still lacks, item by item (CHECKLIST ids), with what it waits for and its card-hours
[JUDGEMENT from measured rates]. Allotment 70 (decision 0088 item 4): used 53.02, reserved 12 (q0177),
free 4.98. The passage item decides the shape of the rest, so it comes first.

## 1. Waits for a run that is entered

1. **C2 mesh leg and C7, the 80-M member** (q0177 `F-m24r12-to80`, run F-20261204-133539-46cbefe,
   chain on bc-ak05-gpu, 12 segments, keep-rst 3). Judged against P60-1 as written (P76-1 in JOURNAL
   batch 76; four clauses, m/24 1.2 m against bin_m16 0-80 M). Reader to write: `stage/review_wave3/
   b76_pair80.py` from b75_pair12.py (chain join, TS to 80, first-minimum clauses by the b56 rule).
   - P76-1 holds: m/16 is admissible for the pair to 80 M. C7 is then judged on the m/16 passage (A + A2,
     0-200 M) by what the meshes agree on (0059 item 3(b)): the passage item is met to the time up to
     which m/16 is admissible, and the fate after the first pericentre rests on one admissible mesh.
     A second admissible passage mesh (m/24 passage, 25-33 card-hours per 100 M, more than one card)
     stays beyond the allotment.
   - P76-1 fails: the passage at D = 1.23 ends as an item of this track's gates (0072 item 5); C7 FAIL
     with that reason; G2 is proposed on the clump items (section 2) and the pair-alone resolution study.
   - If the chain stops at 12 segments before 80 M (P76-2: at a rate above 0.200 card-hours per M), one
     or two segments more by the continuation wrapper, inside the 12-card-hour cap.

## 2. Has a deck, needs cards

2. **C4, C8, C2 particle-number leg: the clump alone** (PLAN 4.4; `clump_alone/DESIGN.md`; deck
   `clump_alone/inputs/clump_alone_m2.athinput`, core-v0.13; IC and processor smoke test
   F-20261204-133725-31ae175). One member (1e4 particles, cells M/2, 1600 cluster masses = one P1b
   passage time for a clump of 0.125 M_BH) about 1 card-hour [JUDGEMENT]; the particle leg (1e5) and the
   mesh leg (M/4) about 2 and 4 more. Criterion (SCOPE l. 135-136): numerical relaxation time at least
   ten passage times (16000 cluster masses), from the drift of the 10-per-cent radius. Entry state: see
   JOURNAL batch 76 (P76-3); the free 4.98 card-hours hold the first member and the particle leg, not
   the mesh leg as well.
3. **C9, first clump passage** (decision 0013): 2-9 card-hours after item 2; beyond the free allotment
   unless q0177 ends well below its cap.
4. **C2 gauge leg**: about 3 card-hours for one member of the 1.2-m family to 30 M with another shift
   damping; decided after item 1 (0069 item 4(b)); beyond the free allotment beside item 2.

## 3. Needs no card

5. C3: the off-schedule row of m/12 (1.0e-2 at 123.281 M) is unexplained (asked of core, outbox b46).
6. Finder at 200 M on the finer grid (G46-2): processors, about 85 GB resident per case.
7. C10 verification-ladder schematic; C11-C13 convergence, constraint and mosaic figures in the note;
   C17 note v3 (with the passage and the pair-alone study); C5/C14 STAGE_REPORT.md by `nrpic-stage
   report`; C6 the full checksum pass (`nrpic-stage verify --full`).
8. **C18 a fresh verifier** (decision 0016), to be given, not told the conclusions:
   - the criteria: SCOPE.md l. 132-136, decisions 0054 item 1, 0059 item 3, 0069 item 4, 0072 item 5,
     0075 item 9, 0088 item 4; the predictions as written (JOURNAL: P46, P56-*, P60-1, P61-1..4, P64,
     P76-1..3) with their commit hashes, so that it can check they precede the runs;
   - the run directories and manifests: A, A2, C, C2 (passage), R12 + B12, R16n + B + B2 (pair alone at
     1.8 m), q0162, q0166, q0177 (1.2 m), the clump-alone runs; the build bc-ak05-gpu (sha256
     2512c8d5...) and the wrappers `binary_conv/scripts/athena_{keep_trackers,resume}_bc.sh`;
   - the readers `stage/review_wave3/b46_two_res.py`, `b56_pair_alone.py`, `b60_pair_start.py`,
     `b64_pair_close.py`, `b75_pair12.py` (and b76 when written), to be re-run or replaced by its own;
   - the request: recompute every number of EVIDENCE.md from the outputs with its own reader (tracker
     separation and phase, osculating elements, first minimum, constraint norms, horizon masses),
     check the four P76-1 clauses, and say whether the region swap (1.2 m against 1.8 m) is carried
     correctly.

## 4. Not in G2 (moved or ruled)

- (G2-a) at D >= 2: moved to G3 (0054 item 1).
- Three resolutions of the passage: amended to two meshes, no order (0054 item 1).
- Delta: every pair and passage deck of this track needs more than one 40-GB A100 (P75-M); the ladder
  stays on anta with one build (0088 item 4). What several cards need from core: outbox
  b75-delta-mpi-needs.
