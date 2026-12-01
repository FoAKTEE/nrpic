# What G2 of A-emd-pbh still lacks (lead of batch 46, 2026-12-01 ~05:10 PST)

Gate G2 was NOT passed on the independent review (coord/GATES.md; decision 0047; GATE_REVIEW.md). The second review is
limited to conditions (a)-(d) of decision 0047 item 2 ((e) is done). Rulings: 0051 item 4 (how (a) is read), 0052
items 2-3, 0054 item 2 and 0055 item 3 (a gate result comes from a run started by the build that continues
deposit_adaptive exactly, or one never continued), 0056 items 1-3 ((c): the track's own derivation, checked by a fresh
reader; (a): all normalisations on both meshes; reruns on the release with the fix), 0057 item 3 (a horizon mass
states the finder's angular grid and is repeated once offline on a finer grid). Release core-v0.10 carries the fix.
Journals: threshold_ball/JOURNAL.md entries 19-24; periodic_threshold/JOURNAL.md from "2026-11-27 23:45 PST" to
"2026-12-01 04:52 PST". Derivation for (c): DERIVATION_C.md (this directory).

## Runs of this batch (all release core-v0.10 unless said; finder grid ntheta 16, lmax 8 in every deck)

| what | id | queue / state | reads it |
|---|---|---|---|
| RR1 = S1L-F again, (b) and (d) | A-20261201-123639-06316f0 | q0124, job 5995, pending at 05:00 | f_read.py; RR1 (i)-(iv) |
| RR3 = S1L to t = 75, (c) | not yet registered | q0125 waiting | a2_invariant.py, a2_crossing.py; RR3 |
| RR2 = S1L-q to t = 360, (c) | not yet registered | q0126 waiting | as RR3; RR2 |
| DL = ball d0.42, mesh B, faces at 64, (a) | not yet registered | q0130 waiting | rt2a_judge.py; DL1-DL3 |
| DL0 smoke test of the DL deck | A-20261201-123921-551e8f4 | completed | DL0 HOLDS |
| c_sph.py, spherical data-map coefficient, (c) | A-20261201-124915-6a23d9b | completed | checks hold |
| N-q128, Newtonian quarter control, (c) | A-20261201-124942-504bda2 | running (processors, background) | a2_crossing.py inside |
| P0X + N-P0, spherical pair, (c) | A-20261201-125233-f505653 | P0X done (REFUTED); N-P0 running | p0_pair.sh |
| FG, ball mass on ntheta 32 / lmax 16 | A-20261201-125919-3034cec (first attempt -125540-b9fe3fd FAILED) | completed; FG HOLDS (+2.3e-4) | fg_read.py A-20261201-131253-0e37274 |
Predictions: periodic_threshold JOURNAL 2026-12-01 04:35 (RR1-RR3), 04:49 (c_sph, N-q128), 04:52 (P0X, N-P0);
threshold_ball JOURNAL entries 23 (DL0-DL3) and 24 (FG).

## State of the conditions

| condition (0047 item 2) | state after batch 46 | met? | what it still needs |
|---|---|---|---|
| (a) section-3 ratio < 0.1 at detection over the whole exterior (0051 item 4; 0056 item 3: as written, after the matter is removed, and against the box E at the same time and at t = 0, each on both meshes) | Unchanged numbers (entry 22, reader A-20261129-055646-5ed9a78), all normalisations: AS WRITTEN at detection mesh B 0.977, mesh A 0.907 (46.0); AFTER EXCISION (B, t = 46.25-51) 0.43-0.58 (A stops at the guard 48.14: no such rows); BOX E SAME TIME at detection B 0.068, A 0.043; BOX E(0) at detection B 0.373, A 0.223 (first horizon row 46.0; box E had grown 5.2x on A), and B 0.075-0.102 from 46.75 to 51 (A has no rows after 48.14) - rt2a_judge.json of A-20261129-055646-5ed9a78. Legs: inner part does not fall with the mesh at fixed sampling (B/A 0.66-1.14 in box-E(0) units at 40-46); outer part 0.029-0.035 of box E(0) on both meshes, B/A 0.88. NEW: domain leg DL deck written, smoke test DL0 holds (A-20261201-123921-551e8f4: identical to mesh B inside |x| < 29 at t = 0), queued q0130 (~0.72 card-hours). FG (finer angular grid of the ball's mass) running. | **NOT MET** on both meshes in every normalisation that has a bound; no leg of 0051 item 4 shown yet | DL (q0130) judged against DL1-DL3; the smooth-profile bracket pair on meshes A and B (approved 0056 item 3; data and decks not yet made: next session, prediction first, after a queue slot frees: at most four entries at a time); FG outcome |
| (b) finder finds the trapped surface on the restart files of the periodic chain and the triaxial run, no false acceptance | The v0.8 results (S1L-F find at 169.28, FD on S1L's files) rest on chains continued with deposit_adaptive under old builds (restart audit A-20261129-060054-fa94406): not gate results (0055 item 3). RR1 queued (q0124, job 5995 pending) on core-v0.10 with flow = shear, polish 100, diagnostics, grid 16/8, and an offline repeat on 32/16 from its t = 180 restart file. RR2 and RR3 run the same finder from t = 40 (no-false-acceptance clause). | **NOT YET** (to be rerun) | RR1-RR3 outcomes; the offline 32/16 repeat |
| (c) cause of the lag of the triaxial crossing named within the class | NEW: DERIVATION_C.md. Derived: the lag is first order in zeta (GR = Newton at linear order for dust in EdS); in spherical symmetry it is a property of the initial data only, with c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02 (0.67-0.93 at the members' amplitudes; c_sph.py A-20261201-124915-6a23d9b). Measured triaxial c 1.06-1.78: the data map explains about half. P0X (A-20261201-125233-f505653) REFUTED its prediction: the code's spherical central collapse (P0L) is 27-34 per cent late on the dust clock against the exact LTB of its own data, which in c-units at zeta 0.296 is 0.53-0.65; with the data map that gives 1.2-1.3, inside S1L's measured range [arithmetic; reading JUDGEMENT]. N-q128 and N-P0 running. | **NOT MET**: a cause is derived for part of the lag; the remainder is unnamed and may be the code's own late collapse (numerics), which no run has yet been able to refute | fresh-context check of DERIVATION_C.md (0056 item 1); N-q128, N-P0, RR2, RR3 outcomes; P0L's centre on a finer mesh or with more particles (prediction first); reference B's central density against P0L's deposited one |
| (d) one triaxial phase-1 run to a found horizon with the bound met | S1L-F (v0.8, continued chain): horizon from 169.28, ratio outside the horizon 0.514 at detection, 0.5-0.6 to 205; not a gate result until RR1. DR: two more levels did not lower the box violation. | **NOT MET** | RR1; the sampling leg (8x particles at fixed mesh, deck peak_leak_f) on core-v0.10, prediction first; then a member that meets the bound. If P0X's late collapse is numerical (c above), the same under-resolution of the peak may set (d)'s violation: one finer-peak member could serve both |
| (e) corrections of text and figures | done in batch 31 (0047 item 6) | MET | |

## Horizon masses and their angular grid (decision 0057 item 3)

Every horizon mass of this track was found on ntheta 16, lmax 8 (all nest*_fr and peak_leak* decks). Offline repeats
on ntheta 32, lmax 16: the ball DONE (FG, A-20261201-125919-3034cec read by A-20261201-131253-0e37274: at t = 48 on
RT2a-B's restart file the 32/16 mass is larger by 2.3e-4 relative, 0.39484 against 0.39475; the 16/8 processor
member equals the card run to 3.9e-9); the periodic box (RR1's restart file at t = 180) planned as RR1 (iv). Until
then every periodic-box mass in this package is "ntheta 16, lmax 8, not repeated on a finer grid".

## Results that rest on chains continued with deposit_adaptive under builds older than core-v0.10

From the restart audit (A-20261129-060054-fa94406): S1L (A2 crossing, FD files, G1's "no horizon to 220"), P0L6 (DR),
S1L-q (A2Q), S1L-F ((b), (d)). Reruns RR1-RR3 queued (q0124-q0126). Not touched: P0L (and so P0X), S1L-h's crossing
(A2H), every ball member (no deposit_adaptive), the Szekeres runs.

## When the second review can be asked for

Not yet. (a) fails as written on two meshes and no leg of 0051 item 4 is shown (DL queued, smooth pair not built);
(b) needs RR1; (c) has a derivation for part of the lag and a refuted spherical prediction that points at the code's
own late collapse - it needs the fresh-context check and the runs named above; (d) needs RR1, the sampling leg and a
member that meets the bound.

Failed criteria and predictions that stay on record: batch 46: P0X (spherical first crossing predicted in (50, 60],
measured (80, 90]); batch 44: R1's first-find clause, R2, R3 both clauses, RB5's first clause, RB6, RB7's second clause
at detection, reader run A-20261129-060027-bf7d4b3; batch 41: RA2 at 45.75, q0108 FAILED at the guard; batch 40: F1
(window and stall clauses), F3, RX first attempt; batch 34: SM-q's start-up step clause, OB's total clause at t = 1,
LF's null, OH's agreement clause, C3-G reading withdrawn; earlier C3, A2, C1 (ii) horizon part of the card run, T4, T5,
T6, K, K2, K3, F1, F2, G, AZ1 (both clauses), D2-D4, A2X's bound, P17's lapse clause on N128/N256, P18 for N256 at tau
10 and 40, P21 at tau 20, H's t = 0 clause, FP4, FP6.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
