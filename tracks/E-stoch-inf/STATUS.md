# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24; coord/GATES.md). G3: every item of A13 exists except the fresh verifier; the full
             checksum pass runs (PID 2835876, expected end about 14:30 PST). G2T (tensor sources): processor
             check done; card rows T8/T9 read at 128^3 on the branch card build (T9(c) M fails A7); release
             core-v0.11 waits for core's q0136.
headline:    The future-work plan passed its independent review after five dated amendments; the first round
             (four entries) is queued, and the tensor sources pass their linear checks on a card at 128^3.
last-result: Lead batch 49 (2026-12-01 10:46-11:15 PST):
             - q0137 read (E-20261201-185141-cfbc687): T8(a) 7.1e-6, T8(c) 0.9849, T9(b) 1.2e-6 held;
               T8(b) 7/854 beyond 3 sigma; T9(c) H 29.1, M 9.26 (fails as written; M fails A7).
             - Plan review B1-B4 confirmed by own code (E-20261201-185650-d54361a); PLAN.md section 6.
             - future/round1: q0146-q0149 queued (2.1 card-h requested, ~59 GB); smoke held.
             - Note R21 (E-20261201-190515-3c07e93): paper B wording per ruling 0061 item 2; Sec. VII tensor
               sources; 39 pages, 4.8 MB.
open:        G3: VERIFY_RESULTS of the full pass to commit; fresh verifier (VERIFIER_LIST.md); C9/C15
             schematics. G2T: fresh verifier (VERIFIER_LIST.md) on core-v0.11; T9(a) reader for the
             inflection deck; T9(c) M cause. Future work: F3 256^3 reading, F4.1 deck, F8 design note,
             F11 reader (processors); multi-field independent check (core/multi-field).
queue:       q0146 E-f1t-half128, q0147 E-f1-amp128, q0148 E-f3c-seeds128, q0149 E-f1-mesh256s (waiting);
             next E-f1-mesh256h (future/round1/inputs/f1_mesh256h.list).
card-hours:  G3 about 11.2 of 60; tensor q0137 0.11; future work 0 used of about 52 planned (2.1 queued).
risks:       RISKS.md R45 (variance), R49 (checksum time), R50 (amplitude wording), R51 (T9(c) M), R52
             (multi-field before B5), R53 (queue wait).
