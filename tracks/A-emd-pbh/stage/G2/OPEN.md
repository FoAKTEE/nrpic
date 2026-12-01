# What G2 of A-emd-pbh still lacks (lead of batch 49, 2026-12-01 ~09:40 PST)

Gate G2 was NOT passed on the independent review (coord/GATES.md; decision 0047; GATE_REVIEW.md). The second review is
limited to conditions (a)-(d) of decision 0047 item 2 ((e) is done). Rulings: 0051 item 4 (how (a) is read), 0052
items 2-3, 0054 item 2 and 0055 item 3 (a gate result comes from a run started by the build that continues
deposit_adaptive exactly, or one never continued), 0056 items 1-3, 0057 item 3 and 0059 item 1 (a horizon mass states
the finder's angular grid, 17/16 or finer for a result, repeated offline from a restart file), 0061 item 7 (the
fresh-context check of DERIVATION_C.md; condition (c) is not judged on a member whose spherical counterpart is a third
late; the tests that can refute "under-resolution of the peak" run first). Release core-v0.10 carries the restart fix.
Journals: threshold_ball/JOURNAL.md entries 19-24; periodic_threshold/JOURNAL.md from "2026-11-27 23:45 PST" to
"2026-12-01 09:22 PST". Derivation for (c): DERIVATION_C.md (corrected 2026-12-01 after derivation_check/CHECK.md).

## Runs (release core-v0.10 unless said; in-run finder grid ntheta 16, lmax 8 in every box and ball deck)

| what | run id | queue / state at 09:40 PST | reads it |
|---|---|---|---|
| RR1 = S1L-F again, (b) and (d) | A-20261201-123639-06316f0 | q0124 segment 1 done (job 5995, t 0 to 166.56, 50 min) then cut at its segment cap; continued in place by q0138 (MAX_SEGMENTS 3), waiting | f_read.py; RR1 (i)-(iv) |
| RR3 = S1L to t = 75, (c) | A-20261201-154523-15ee648 | DONE (job 6007, 0.38 card-hours) | A-20261201-175652-9864136: (i) HOLDS, crossing (6.19, 6.45] t_H; (ii) HOLDS, 0 of 56 searches accepted |
| RR2 = S1L-q to t = 360, (c) | registered at dispatch | q0139 waiting (re-queued with 4 segments; was q0126 with 2) | as RR3; RR2 |
| DL = ball d0.42, mesh B, faces at 64, (a) | registered at dispatch | q0140 waiting (re-queued with 3 segments; was q0130 with 1) | rt2a_judge.py; DL1-DL3 |
| P2p = P0's spherical peak at twice the particles per direction, (c) | registered at dispatch | q0144 waiting (3 segments, ~1-1.5 card-hours, 10-30 GB); data and smoke A-20261201-172832-0d02a5e (SM1, SM2 hold; SM3 failed as written) | P2p (i) REFUTED by its slice (A-20261201-180611-3441b3f: r0 = 0.30 crunch 46.57); (ii') for the run |
| ID2 = GR data at twice the mesh, no evolution, (c) | A-20261201-172359-61173d5 (stopped by me after its data were complete) | DONE | A-20261201-182037-14dd0ae: ID2 (i), (ii) HOLD (deposit 1.4644; r0 = 0.30 crunch 53.28) |
| NB = Newton in a box of twice the side, (c) | A-20261201-172403-ac06e1b | running (processors, 3 threads, hours) | a2_crossing.py inside; NB |
| N2 = Newton at twice the particles per direction, (c) | A-20261201-182112-b4bcbab | running (processors, 3 threads, hours) | a2_crossing.py inside; N2 |
| N-q128, Newtonian quarter control, (c) | A-20261201-124942-504bda2 | finished | (29.28, 29.87] t_H: HOLDS |
| P0X + N-P0, spherical pair, (c) | A-20261201-125233-f505653 | finished | P0X REFUTED; N-P0 REFUTED (4.863-5.041 t_H) |
| Fresh-context check of DERIVATION_C.md and P0X | A-20261201-142451-ca57a5d, -142506-b190f2d, -142716-8307a10 | finished (derivation_check/CHECK.md) | applied 2026-12-01 |
Predictions: periodic_threshold JOURNAL 2026-12-01 04:35 (RR1-RR3), 04:49 (N-q128), 04:52 (P0X, N-P0), 09:22 (ID2,
N2, NB, P2p); threshold_ball JOURNAL entries 23 (DL0-DL3) and 24 (FG).

## State of the conditions and what each waits for

| condition (0047 item 2) | state | met? | waits for |
|---|---|---|---|
| (a) section-3 ratio < 0.1 at detection over the whole exterior, every normalisation, both meshes | Unchanged since batch 46 (reader A-20261129-055646-5ed9a78): as written at detection B 0.977, A 0.907; after excision B 0.43-0.58; box E same time B 0.068, A 0.043; box E(0) B 0.373, A 0.223. Inner part does not fall with the mesh at fixed sampling; outer part 0.029-0.035 of box E(0) on both meshes. Ball mass repeated on 32/16: +2.3e-4 (FG holds). | **NOT MET** | DL (q0140) judged against DL1-DL3; the smooth-profile bracket pair on meshes A and B (approved 0056 item 3; data and decks not yet made). |
| (b) finder finds the trapped surface on the restart files of the periodic chain and the triaxial run, no false acceptance | The v0.8 results rest on chains continued under old builds: not gate results. RR1's first segment reached t = 166.56 (finder from 150: no find expected before ~168). | **NOT YET** | RR1 to t = 205 (q0138) and its offline repeat on 32/16 from the t = 180 restart file; RR2 and RR3 for the no-false-acceptance clause. |
| (c) cause of the lag of the triaxial crossing named within the class | Derivation checked (CHECK.md): sections 2-5 hold step by step; c1 = 1.02 exact. Corrected measured c: S1L 1.14-1.57, on v0.10 (RR3, never continued) 1.14-1.32; S1L-h 1.38-1.54; S1L-q 1.37-1.68 (measured N-q128). The code's own spherical pair gives 0.99-1.07 at 0.296; both spherical members are late against their own exact central collapse: GR 33.5 per cent (first-crossing shell; 23.5 for the next), Newton 31-36 per cent. Judgement of the check, not yet tested: under-resolution of the peak by the particle lattice and its deposit. | **NOT JUDGED** (0061 item 7): not judged on a member whose spherical counterpart is a third late | ID2, N2, NB (processors) and P2p (card) against the 09:22 predictions; core's answer on the deposit steps at root-cell faces (outbox b49-deposit-steps-at-root-faces); then RR2/RR3 crossings and the triaxial remainder (0.1-0.5 in c against the code's spherical pair). |
| (d) one triaxial phase-1 run to a found horizon with the bound met | S1L-F (v0.8, continued chain): horizon from 169.28, ratio outside 0.514 at detection; not a gate result until RR1. | **NOT MET** | RR1 (q0138); if the late collapse proves to be resolution (c), a finer-peak triaxial member (the P2p settings on S1L's data) may serve (c) and (d) together. |
| (e) corrections of text and figures | done in batch 31 | MET | |

## Horizon masses and their angular grid (0057 item 3, 0059 item 1)

Every in-run horizon mass of this track is on ntheta 16, lmax 8. Offline repeats: the ball on 32/16 DONE (FG,
A-20261201-125919-3034cec read by A-20261201-131253-0e37274: +2.3e-4 relative at t = 48); the periodic box on 32/16
from RR1's t = 180 restart file is RR1 (iv). Until then every periodic-box mass is "ntheta 16, lmax 8, not repeated on
a finer grid" and enters no result. Continued chains keep their deck (continue_chain.sh refuses a changed deck), so
the grid of RR1-RR3 stays 16/8 in the run; the 17/16-or-finer number comes from the offline repeat.

## Results that rest on chains continued with deposit_adaptive under builds older than core-v0.10

S1L (A2 crossing, FD files), P0L6 (DR), S1L-q (A2Q), S1L-F ((b), (d)): reruns RR1-RR3. Not touched: P0L (and so P0X
and the check's shell table), S1L-h (A2H), every ball member, the Szekeres runs.

## When the second review can be asked for

Not yet: (a) has no leg of 0051 item 4 shown (DL waits for a card, the smooth pair is not built); (b) waits for RR1;
(c) is not judged until the spherical members' lateness is explained by the runs above; (d) waits for RR1 and a
member that meets the bound.

Failed criteria and predictions that stay on record: batch 49: N-P0 (predicted [3.4, 4.2] t_H, measured (4.863,
5.041]); the P0X addendum's sum 1.2-1.3 and the lower end 27 of "27-34 per cent" withdrawn after the check; the S1L
entry 1.06 of DERIVATION_C.md's table (no number gives it); batch 46: P0X (predicted (50, 60], measured (80, 90]);
batch 44: R1's first-find clause, R2, R3 both clauses, RB5's first clause, RB6, RB7's second clause at detection,
reader run A-20261129-060027-bf7d4b3; batch 41: RA2 at 45.75, q0108 FAILED at the guard; batch 40: F1 (window and
stall clauses), F3, RX first attempt; batch 34: SM-q's start-up step clause, OB's total clause at t = 1, LF's null,
OH's agreement clause, C3-G reading withdrawn; earlier C3, A2, C1 (ii) horizon part of the card run, T4, T5, T6, K, K2,
K3, F1, F2, G, AZ1 (both clauses), D2-D4, A2X's bound, P17's lapse clause on N128/N256, P18 for N256 at tau 10 and 40,
P21 at tau 20, H's t = 0 clause, FP4, FP6.

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
