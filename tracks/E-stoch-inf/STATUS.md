# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24), G2T (tensor sources of release core-v0.11) PASS with reservations for the first-order
             capability only (2026-12-01, decision 0065, tag stage/E-stoch-inf/G2T-pass-20261201; coord/GATES.md).
             G3: package corrected after its fresh verifier (decision 0065 item 4) and ready for its gate review;
             harness report FAIL only for the schematics C9 and C15 (not drawn); (V) failed as written and stated
             without any agreement or cause statement; the variance is excluded from what the gate can sign.
headline:    The tail shape of zeta in ultra slow roll agrees with one-patch delta N of the same band on every judged
             item at 128^3 (reproduced by a fresh verifier on all 288 boxes); the variance excess of (V) rests on
             one mesh and moves by 5.5e-4 per mesh step at fixed random numbers, so no variance statement is made.
last-result: Lead batch 54 (2026-12-01 15:52-16:09 PST):
             - Note R22 (E-20261201-235704-62008b5): Check column of Table XVII from the G3 verifier (19 rows),
               row 163 names its lattice sum, the mesh row (2.713e-3 -> 2.162e-3, run E-20261201-233212-8685893),
               (V) as failed with the three steps first, 1.1 per cent, tensor section on the release; 39 pages,
               compiled, pages 14, 19, 35, 36 read.
             - G3 EVIDENCE, OPEN (three steps), CHECKLIST (C3, C6, C7, C17, C19); cached verify PASS; report.
             - Paired mesh set queued (0065 item 4(b)): q0152 E-g3-mesh160, q0153 E-g3-mesh192a, q0154
               E-g3-mesh192b (g3/JOURNAL entry-24, P24-1..4; about 1.9 card-hours, about 63 GB).
             - G2T: OPEN.md (T9, T8(b), T6 second clause, A6 pair; 0065 item 3 points (a)-(f) with owners); claim
               list refined (CRITERIA.md); the measured momentum field (U32TO of E-20261201-211309-cf82fa8) posted
               to core with its reader.
open:        G3: gate review (orch); C9, C15 schematics; the three steps before a variance statement (mesh limit:
             q0152-q0154; the reference at vanishing coarse-graining width: processors; each side's deviation from
             the common lattice sum). G2T carried items: stage/G2T/OPEN.md. Future work: HANDOFF.
queue:       waiting: q0147 E-f1-amp128, q0148 E-f3c-seeds128, q0150 E-t128-mech, q0151 E-fs128-r1,
             q0152 E-g3-mesh160, q0153 E-g3-mesh192a, q0154 E-g3-mesh192b (all priority 2, no chains).
card-hours:  this session 0 used, about 1.9 requested (q0152-q0154); G3 about 11.2 of 60 used; tensor q0137
             0.11; future work 0.07 used (q0146), 2.2 requested.
risks:       RISKS.md R45 (variance, now with the mesh dependence), R51 (tensor momentum residual: derivation
             owed by core), R53 (queue wait), R54 (FS amplitude), R55 (disk), R56 (G3 schematics).
