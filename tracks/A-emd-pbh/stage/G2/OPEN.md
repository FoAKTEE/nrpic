# What G2 of A-emd-pbh still lacks (lead of batch 44, 2026-11-28 ~22:15 PST)

Gate G2 was NOT passed on the independent review (coord/GATES.md; decision 0047; GATE_REVIEW.md). The second review is
limited to conditions (a)-(d) of decision 0047 item 2 ((e) is done). Rulings: 0051 item 4 (how (a) is read), 0052
items 2 and 3 ((c) asks for a cause; (a) reported both ways), 0054 item 2 and 0055 item 3 (a gate result comes from a
run started by the build that continues deposit_adaptive exactly, or one never continued). Journals:
threshold_ball/JOURNAL.md entries 19-22; periodic_threshold/JOURNAL.md from "2026-11-27 23:45 PST" and
"2026-11-28 22:05 PST".

## State of the conditions

| condition (0047 item 2) | state after batch 44 | met? | what it still needs |
|---|---|---|---|
| (a) section-3 ratio < 0.1 at detection over the whole exterior (0051 item 4: read as written; the part inside falls with the mesh at fixed sampling, the part at the outer faces with their distance and the face options) | RT2a done on release core-v0.9, bracket member d0.42, faces at 32 + face set + region norms. Mesh B (q0109, A-20261128-164121-9ce7b8a, 0.617 card-hours, completed; reader A-20261129-055646-5ed9a78, fig_rt2a_judge.png): persistent detection 45.94, horizon held to 51; ratio over the exterior at detection **0.977** (inner 0.972, middle 0.033, outer 0.085), and **0.43-0.58 at every row 46.25-51**, after the horizon excised the matter (the exterior then holds 50-97 per cent of the box E: the denominator no longer vanishes). Mesh A (q0108): 0.907 at 46.0, stops at the guard at 48.14. Both ways (0052 item 3): exterior norm over the box E at the same time 0.068 (B) / 0.043 (A) at detection; over the box E of t = 0: 0.373 at detection, **0.075-0.102 from t = 46.75 to 51** on B. Inner part: does NOT fall with the mesh at fixed sampling (B/A in box-E(0) units 0.96-1.14 at t = 40-41, 0.66-0.84 at 41.5-44.75, above 1 at 45-46). Outer part: 0.029-0.035 of box E(0), B/A 0.88 at every row 40-48 (does not fall with the mesh, FC repeated at late time); its dependence on the face distance at late time is UNMEASURED: every bracket member had faces at 32 (the faces at 16 were conv_ball's S2c members; OB's 16 -> 32 at t <= 1 only). Restart defect: not touching (no deposit_adaptive in the ball decks). | **NOT MET** (as written, on both meshes; neither leg of 0051 item 4 shown) | the interior: a member whose inside part falls with the mesh (top hat fails: C3's history; a smooth-profile bracket member on meshes A and B, prediction first) or a ruling; the outer part: a domain leg with faces at 64 + face set (deck from nest32_L32_fr with one more coarse level; prediction: outer part in box-E(0) units 0.032 -> <= 0.016) |
| (b) finder finds the trapped surface on the restart files of the periodic chain and the triaxial run, no false acceptance | Found on S1L's restart files (FD) and in S1L-F from t = 0 (from t = 169.28, 51 of 57 later searches). Restart audit (A-20261129-060054-fa94406): S1L was continued from t = 50, S1L-F from t = 0.35 on, both with deposit_adaptive under v0.6 / v0.8: under 0055 item 3 these are not gate results until rerun. | MET on the old runs; **to be rerun** (RR1) | RR1: S1L-F on core-v0.10 to t = 205 (~1.1 card-hours), prediction in periodic_threshold JOURNAL 22:05 |
| (c) cause of the lag of the triaxial crossing named within the class (first order in the amplitude) | Measured: c = ln lag_a / zeta_max = 1.45 (A2H, NOT touched by the restart defect: crossing at 135-140, only continuation at 160.3), 1.45-1.78 (A2Q), 1.06-1.57 (S1L): both latter rest on continued chains (RR2, RR3). The orchestrator's candidate (0052 item 2) on paper: its derivation gives exp(3 zeta/2) in TIME, i.e. c = 1 in the track's definition; A2H's time lag (1.358, 1.408] excludes 1.248: **refuted as derived**; read as the exponent in a (c = 3/2) it fits all three but is then not derived. Its constant-shift run is a no-op in this pipeline (the data take zeta only through its gradient and Laplacian) and in GR a coordinate rescaling (the same peak in a box larger by e^zeta0). | **NOT MET**: no cause named | the Newtonian quarter pair N-q / N-q-psi from S1L-q's particle state (processors, no card; predictions written): separates the data's map between coordinate and proper lengths from dynamics; RR2, RR3 on core-v0.10 |
| (d) one triaxial phase-1 run to a found horizon with the bound met | S1L-F found horizon (t = 169.28) but ratio 0.514 at detection and 0.5-0.6 to 205; the box violation does not fall with two more levels (DR; P0L uncontinued, P0L6 continued from t = 10 on). S1L-F rests on a continued chain. | **NOT MET** | the sampling leg (8x particles at fixed mesh, deck peak_leak) on core-v0.10, prediction first; then a member that meets the bound |
| (e) corrections of text and figures | done in batch 31 (0047 item 6) | MET | |

## Results that rest on chains continued with deposit_adaptive under builds older than core's candidate

From the restart audit (A-20261129-060054-fa94406, periodic_threshold JOURNAL 2026-11-28 22:05): S1L (v0.6, from
t = 50: A2 crossing, FD files, G1's "no horizon to 220"), P0L6 (v0.6, from t = 10: DR), S1L-q (v0.8, from t = 0.05:
A2Q), S1L-F (v0.8, from t = 0.35: (b), (d)). Not touched: P0L, S1L-h's crossing (A2H), every ball member (a), the
Szekeres runs (deposit_adaptive = false). G1 is signed (coord/GATES.md); its "no horizon to t = 220" for S1L rests on
a continued chain and is listed here for the record, not reopened. Reruns RR1-RR3 (~3.8 card-hours) wait for
release core-v0.10 (candidate q0115 untested on cards).

## When the second review can be asked for

Not yet. (a) fails as written on two meshes and neither leg of 0051 item 4 is shown; (b) needs RR1; (c) needs a cause
(N-q / N-q-psi) and RR2/RR3; (d) needs the sampling leg and a member that meets the bound.

Failed criteria and predictions that stay on record: C3, A2, C1 (ii) horizon part of the card run; earlier T4, T5, T6,
K, K2, K3, F1, F2, G, AZ1 (both clauses), D2-D4, A2X's bound, P17's lapse clause on N128/N256, P18 for N256 at tau 10
and at tau 40, P21 at tau 20, H's t = 0 clause, FP4, FP6; batch 34: SM-q's start-up step clause, OB's total clause at
t = 1, LF's null, OH's agreement clause, C3-G reading withdrawn; batch 40: F1 (window and stall clauses), F3, RX first
attempt; batch 41: RA2 at t = 45.75, run q0108 FAILED at the guard; batch 44: R1's first-find clause, R2 (0.688 above
the band), R3 both clauses on the line, RB5's first clause, RB6, RB7's second clause at detection; the reader run
A-20261129-060027-bf7d4b3 (header offset defect, corrected).

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
