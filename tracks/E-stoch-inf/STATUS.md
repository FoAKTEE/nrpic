# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24; coord/GATES.md). G2T (tensor sources, release core-v0.11): every row has a verdict with a
             run id and the fresh verifier has reported (stage/G2T/verifier/VERIFIER.md): READY for its gate review,
             with T9(c) M (A10 queued on the card, q0150) and T9(a), (d) (need 256^3) open. G3: every item of A13 but
             the fresh verifier; the full checksum pass (PID 2835876) is still running: ready for the fresh verifier
             once that pass is committed, not yet for its gate review.
headline:    The tensor sector's one unexplained failure has a mechanism (a momentum residual second order in the
             tensor amplitude, mesh- and step-independent), now a criterion with a card test queued on the release;
             the several-fields specification adopts core's slice.
last-result: Lead batch 52 (2026-12-01 14:11- PST):
             - Reruns byte-identical: G2T verifier's U3 decomposition (E-20261201-222615-0a66cab) and the mf_check
               slice test (E-20261201-222616-0bd9323); figures looked at; REVIEW-wave3 part P.
             - TESTS.md A8-A10 (T10 reading, scale, A7-M replaced by A10); CRITERIA.md claims/no-claims adopted.
             - SPEC_MULTIFIELD A1-A7 accepted (section 8, dated), first runs of F7/F12 under core-v0.12 named.
             - Round B: q0150 E-t128-mech and q0151 E-fs128-r1 queued (release card executable; predictions
               future/round2 entries 1-2); FS amplitude fixed by sigma_h (E-20261201-223300-a81991d).
             - DISK.md: 3.24 TB; 0.17 TB superseded, 1.09 TB read under signed gates; nothing deleted.
open:        G3: commit the full pass, then the fresh verifier (stage/G3/VERIFIER_LIST.md); C9/C15 schematics.
             G2T: gate review; A10 on the card (q0150). F6/F10: see future/round2 entry 2 and HANDOFF.
             Future work on processors: F3 256^3 reading, F4.1 deck, F8 design note, F11 reader; the F1
             pair reader f1pair.py self-tested (E-20261201-224044-aa9af83); mech.py (q0150 reader) tested on q0137 (E-20261201-223848-f41c80b).
queue:       q0146 done (job 6024; SR128Th T8(a) holds, E-20261201-223206-d97fc46); waiting: q0147 E-f1-amp128,
             q0148 E-f3c-seeds128, q0150 E-t128-mech, q0151 E-fs128-r1; q0149 removed (returns with its partner).
card-hours:  G3 about 11.2 of 60; tensor q0137 0.11; future work 0.07 used (q0146), 2.2 requested in the queue.
risks:       RISKS.md R45 (variance), R49 (checksum time), R51 (T9(c) M: mechanism), R53 (queue wait),
             R54 (FS amplitude normalisation), R55 (disk).
