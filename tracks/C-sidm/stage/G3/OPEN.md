# G3 of C-sidm: what is still lacking, item by item (batch 78, 2026-12-06; batch 77 below)

## Batch 78: the collapse time against particles per cell on mesh A (scope 0h, criterion C-PPC)

Decision 0090 item 9: G3 goes to review when q0181 (N/4) and q0182 (N/2) are read, with the table of the
collapse time at N/8, N/4, N/2 and the verdict on the law written before the runs; the series N to 4N on Delta
extends it and is not its condition. Member: b = 0.1, Z(0) = 0.56 (past the binding-energy maximum 0.5404),
kicked 1 per cent inward, mesh A (M/8), release card build core-v0.10, finder ntheta 33, lmax 32 every 2 M.

| Member | N | t_c / M (alpha_min = 0.3) | t_H / M (H1) | t_H - t_c | Run | Reader |
|---|---:|---:|---:|---:|---|---|
| N/8 | 125000 | 278.61 | 288.0 | 9.39 | C-20261202-165348-9a5f815 (q0164) | C-20261206-140312-6d89973 |
| N/4 | 250000 | 300.54 | 310.0 | 9.46 | C-20261205-162439-c71aa28 (q0181) | C-20261206-140312-6d89973 |
| N/2 | 500000 | none to 783 M (PARTIAL; tlim 800 M) | none in 392 searches | - | C-20261205-162440-7a2af1e (q0182, continuing as q0185) | C-20261206-140312-6d89973 (partial) |
| N, seed 1 | 1000000 | none to 600 M | none in 600 searches | - | C-20261128-140309-671b7ff | C-20261206-140312-6d89973 |
| N, seed 2 | 1000000 | none to 600 M | none in 300 searches | - | C-20261201-222241-029f6b3 | C-20261206-140312-6d89973 |

Verdict on L1 as written before the runs (scope 0h; JOURNAL 2026-12-05T16:13Z prediction PPC.L1, outcome
2026-12-06T14:04Z): **L1 REFUTED** by its first clause, t_c(N/4) = 300.54 M < 385.8 M. L1 fitted through N/8 and
N/4 (b = 31.6 M) puts t_c(N/2) at 322.5 M and t_c(N) at 344.4 M, against N/2 holding to 783 M (partial) and N
holding 600 M in two seeds. "t_c grows with particles per cell" holds (N/4 21.9 M after N/8). The equal-steps
clause cannot be read (N/2 has no t_c). What the table shows instead [JUDGEMENT]: N/8 and N/4 collapse in the
first compression of the radial oscillation (both before 310 M); N/2 and N survive it; N/2 enters a second,
deeper compression near tlim (central-lapse block mean -0.021 at 770 M, below its first minimum -0.012).
Horizon of N/4 at t_H + 100 = 410 M: in-run 0.99951 (ntheta 33, lmax 32); offline C-20261206-140233-9bfe1fb (see
JOURNAL outcome OF56N4). Figure: note `fig_g3_ppc` (central-lapse block means; t_c against N with L1's lines).

What the package still lacks for the review of decision 0090 item 9:
1. N/2 to 800 M: q0185 (continuation of q0182 from cc.00081.rst, one segment, about 0.2 card-hours, waiting in
   the queue); then close q0182 (`nrpic-run finish C-20261205-162440-7a2af1e`), rerun g3a_read.py and cd_read.py
   with the label G3A-56-N2 (not PARTIAL), judge PPC.2 and L1's third clause, offline horizon at t_H + 100 if it
   collapses, and rerun the note figure (common.RUNS["g3_read"] to the new reader run).
2. The stage files the harness asks for: CHECKLIST.md (`nrpic-stage collect C-sidm G3`), EVIDENCE.md and
   STAGE_REPORT.md (`report`), `verify` on the committed tip. None exists yet for G3.
3. An independent check of the table (decision 0009: a result that matters is checked by a second agent given
   the artefacts): the five histories and status files, g3a_read.py, and the law's numbers of scope 0h.
4. The note section `sec:g3` (written this session, figure and ledger table from a registered run) recompiled
   after item 1.
Not conditions (0090 item 9): the Delta series (`longruns/lists/delta_ppc.list`), F4, K2-K4, S5, B1(c).

## Card-hours after batch 78

`nrpic-run budget` 14:10Z: G3 used 37.96 (q0181 closed: 1.9294 over 3 jobs), reserved 2.95 (q0182, three
segments of 50 min run, not closed), left 39.09. q0185 adds about 0.2.

# Batch 77 state (kept)


Scope: `scope/SCOPE_G3.md` (sections 0, 0b, 0c, 5) after the independent review
(`g3/scope_review/SCOPE_REVIEW.md`) and rulings 0048, 0056, 0057, 0059, 0064. Allotment: 80
card-hours toward G3 (decision 0048). Numbers: JOURNAL entries of 2026-12-02 with their run ids;
card-hours from the manifests (`nrpic-run finish`, sacct ElapsedRaw). Batch 60: decision 0069 item 3
(a bracket per mesh; no statistic that depends on the threshold's location until two successive meshes
overlap), scope section 0e. Batch 77: decision 0082 item 1(a) redefines what G3 delivers: the collapse
time t_c against particles per cell on mesh A (scope section 0h, criterion C-PPC, law L1 with numbers).

## Card-hours

| | Card-hours |
|---|---:|
| used before this session (heat reruns 0.54, step 1a 9.73, q0116 first job, q0117 3.88) | 14.15 |
| closed this session: G3M4-60 (both jobs) 0.94, G3A-60-s2 1.83, G3A-56-s2 2.56 | 5.33 |
| used in all after these closes (`nrpic-run budget`, 06:16Z) | 19.48 |
| reserved at batch 56: G3M16-56 (q0132) and G3A-60-s3 (q0135) | 9.83 |
| batch 60: q0132 closed (5.3544 over 7 jobs); `nrpic-run budget` after it: used 24.83, reserved 3.93 (q0135) | 24.83 used |
| batch 60: G3M16-52 entered (q0155, waiting; 10 requested, reserved at dispatch) | 10 |
| batch 63: q0135 closed (1.8192 over 3 jobs); `nrpic-run budget` after it: used 26.65 | 26.65 used |
| batch 63: test (d) G3A-56-N8 entered (q0164, waiting, priority 2; 3 requested) | 3 |
| batch 71: q0164 ended (jobs 6094 50:04, 6103 33:56): 1.40 used of 3 requested | 28.05 used |
| batch 77: q0155 closed (7.9831 over 11 jobs); `nrpic-run budget` after it: used 36.03 | 36.03 used |
| batch 77: G3A-56-N4 (q0181) and G3A-56-N2 (q0182) entered, priority 5, 3 requested each | 6 |
| **left of 80 after q0181 and q0182 (6 requested, waiting)** | **about 38.0** |

## Item by item

| Item | State | What is lacking | Card-hours |
|---|---|---|---:|
| C-PPC (scope 0h; decision 0082 item 1(a)): t_c against particles per cell on mesh A | N/8 read (t_c 278.61 M, t_H 288.0 M, q0164); N stable to 600 M in seeds 1, 2; the stable member stays stable: 0.52 on B to 800 M (q0155, batch 77, Q52B held; no trapped sphere offline at 800 M) | N/4 (q0181) and N/2 (q0182) waiting; prediction PPC (JOURNAL 2026-12-05T16:13Z); then the verdict on L1. On Delta: the series N/8 to 4N to 1200 M in one build (`longruns/lists/delta_ppc.list`) | 6 requested (about 4.7 expected) |
| F1 (bracket in 3 seeds on A, seed 1 on B) | **FAILED on mesh B** (batch 60). A, seeds 1 and 2: 0.56 stable, 0.60 collapses. B, seed 1: 0.60 collapses (t_c 179.96 M), 0.56 collapses (t_c 258.89 M, t_H 268.0 M; C-20261201-175551-8a611f0, reader C-20261202-093943-a7d61a7). C: 0.60 stable. Brackets per mesh: C above 0.60, A (0.56, 0.60), B below 0.56: no two successive meshes overlap | 0.52 on B (q0155, waiting, Q52B). Test (d) READ (batch 71, scope 0g): 0.56 on A at N/8 collapses (t_c 278.61 M, t_H 288.0 M; C-20261202-165348-9a5f815, reader C-20261202-232055-43ff178): candidate (d), particles per cell, carries the difference of the brackets (0072 item 3 as set out). Seed 3 on A: 0.60 collapses (q0135, batch 63). G3A-56-s3 no longer wanted (scope 0g). Next by ruling only: t_c against particles per cell (A at N/2 or N/4; B at 8 N if it fits) | q0155: 10 requested |
| mesh C (M/4) | the 0.60 member does not collapse in 600 M; no trapped sphere at 340 or 600 M (runs C-20261202-054425-1e35f25, -054027-d9e087b) | nothing more: M/4 does not hold this core (as G1 found for King on M/4); mesh C leaves the series | 0 |
| F2 | held (step 1a) | - | 0 |
| F3 | read (0.5404 on the stable side) | - | 0 |
| F4 (monoenergetic 0.70/0.66 on A and B) | not started | deck generator (`python/nrpic/st_cluster.py` tables); four members | 12 |
| H1 | held for every collapse read (G3A-60, G3M16-60, G3A-60-s2, G3M16-56, G3A-60-s3) | - | 0 |
| K1 | FAILED as written (0.8857 on the default grid), not reworded | - | 0 |
| K1b | A: deficit -0.0006 at lmax 32. B: 0.036 at lmax 32 at t_H + 101 (OB.7), and the test of this session (FM) puts that deficit in the slice, not in the finder's flow; B's horizon still grows (0.977 at t_H + 151). C: no horizon. **K1b fails as written** (the order C > A > B cannot be read, and B > 0.6 A) | by section 0b: M_irr enters no G3 number; f_0 (rest mass swallowed) carries the scan. A later reading of B (t_H + 300, the in-run lmax 32 of G3M16-56) is reported, not claimed | 0 |
| K2 (legs at Kn = 1: N, collision step, slicing, second seed) | not started (step 2) | waits for the review after F1 | 11.7 |
| K3, K3b, K4 (the Kn scan, U and S at Kn 10, 1, 0.3; Kn 30 for S) | not started (step 2) | waits for the review after F1; collisional cost at N = 1e6 still assumed (N3) | 21 + 3.5 |
| B1 (whole-system budget) | (a), (b) per collisional run; (c) readable offline by ADM mass in shells (adm_shell.py); batch 63: core's record (branch, not released) read through a collapse: M_adm(200) holds to 1.1e-4 after the gauge front, M_psi drifts 5e-3 (scope 0f) | collisional runs; the record in a release; core's OS calibration (0073 item 3); ruling on request B. Batch 71 (0075 item 6): the filtered source integral fluctuates by 1.8e-4 to 4.6e-4 before t_c - 10 M and by 2e-3 at t_c (C-20261202-232218-234ac53), above the 1.1e-4 the record held: B1(c) needs the windows around t_c left out or core's conservative filter option first (scope 0g) | processors |
| C1b (collision count per member) | step 2 | - | 0 |
| S5 harmonic smoke test | not run | 0.60 on mesh A to 350 M with harmonic slicing | 0.5 |

## What G3 can claim now, and what it cannot

- Can: at N = 1e6 on M/8 the collisionless b = 0.1 threshold lies in (0.56, 0.60) (0.56 stable in seeds 1, 2; 0.60 collapses in seeds 1, 2, 3); the horizon of the collapsed 0.60 member
  reads 1.0003-1.0006 at ntheta 33, lmax 32 against the slice's ADM mass 1.0008-1.0012, and 1.0066 at ntheta 65 (not trapped): quoted with its quadrature (0072 item 3).
- Batch 71: at the particles per finest cell of B, the 0.56 member collapses on A too (q0164): the
  difference of the brackets of A and B is carried by particles per cell (candidate (d)); a share of
  the finer field (a) is not excluded (t_c 19.7 M later on A than on B, one seed each).
- Cannot: a mesh-converged location, nor any statistic that depends on it (decision 0069 item 3).
  M/4 holds 0.60 stable, M/8 collapses 0.60 but not 0.56, M/16 collapses both: the threshold moves
  down by at least the bracket width with each halving of the cell [VERIFIED for the fates]. Whether
  it approaches the binding-energy maximum 0.5404 at finer cells is the open question; q0155 (0.52 on
  B) is the first test.
- Step 2 (Kn scan) cannot start: its members are chosen relative to the threshold (scope 0e).
- Batch 77: below the binding-energy maximum the member is stable on both meshes (0.52 on A to 600 M,
  on B to 800 M at 1.6 particles per central cell; q0155): "a stable member stays stable" holds. What G3
  can state after q0181 and q0182: the table t_c(N) on mesh A at N/8, N/4, N/2 (N > 600 M) and the
  verdict on L1 by the numbers of scope 0h; not a threshold.

## Total wanted against what is left

Step 1 to finish as scoped: q0135 2-3.5, G3A-56-s3 2.7, 0.52 on B 10 (q0155, entered), F4 12: about 28.
Step 2 as scoped: about 36.7 (sections 4, 6, 8; with Kn 30 for S). Together about 63 against
50.7 left: step 2 does not fit whole; the scope's order of dropping applies (Kn 10 of S,
then the domain leg), and F4 is the first candidate to defer if the review keeps F1 on B.
