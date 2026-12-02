# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24), G2T (tensor sources of release core-v0.11) PASS with reservations for the first-order
             capability only (2026-12-01, decision 0065, tag stage/E-stoch-inf/G2T-pass-20261201), G3 PASS with
             reservations for a narrowed claim (2026-12-01, decision 0066, tag stage/E-stoch-inf/G3-pass-20261201;
             coord/GATES.md). G4 (paper) ahead: the list of decision 0066 item 4.
headline:    Signed G3 claim (GATE_REVIEW section 3): on 128 mirrored pairs of 128^3 USR boxes the tail shape of the
             delta-N curvature perturbation agrees with one-patch stochastic delta N on all eight pre-registered items
             within three combined s.e.; a null result of stated precision, since reading and reference share the
             end-surface map: what the full evolution adds to the state at N_f is below 13 per cent of the delta-N
             skewness (0.0026 at 3 s.e.). The variance is excluded ((V) failed as written).
last-result: Lead batch 59 (2026-12-02, decision 0071):
             - q0147 (F1 amplitude pair, 128^3, 0.14 card-h) closed and read (E-20261202-124838-841cc95): SR Q = 16.00
               on |n|^2 <= 4, the stencil leak Q = 4.00 above |n| = 16 (648 of 648 face/generic shells); USR FAILED as
               written (33 per cent induced, predicted >= 80): crossover to the leak near |n| ~ 10 as in SR.
             - q0148 (F3-c four USR seeds, 0.15 card-h) closed and read (E-20261202-124940-fe973d0): median r_M on
               super-Hubble shells 0.769, 0.883, 1.83 at N = 4, 5, 6; FAILED at N = 6 (> 1.2); seed independent to 1e-3.
             - Helpers reviewed (REVIEW-wave3 part S): kick2/check, repro/gaps, f4, f8, f11, f12 CONFIRMED from their
               artefacts, one number each recomputed or read back (even-K ratio 13.09 recomputed from dumps; seed
               widths U3-U9 recomputed to 2.5e-4). f7 and kick2/dn_pairs still running (not reviewed).
             - future/QUEUE_ORDER.md: all proposed card entries in order (tensor, published lattice, F4, F12, F7, F8,
               F11), about 7.0 card-h and 130 GB; 256^3 F1 deck with dump_vars written and smoke-tested
               (E-20261202-125132-2e6eadc). No entry made (four waiting). PLAN.md section 8 amendments dated.
             - Note R24 (E-20261202-125600-2fb4d49): repro/gaps verdict table and patch, section "Beyond the two papers"
               (0065/0066/0069 wording), 31 ledger rows; 44 pages, 4.88 MB; pages 19-20, 25, 41 read.
             - Outbox: core (f8 flat-well fault, kick2 requests and option variants, f4 kink velocity error), kb
               (STOLAS stop time, f_NL locators, coarse-graining of zeta), orch (state; q0146 ruling; approval of
               the 256^3 F1 pair). Inbox 16 acknowledged.
cards:       q0150 E-t128-mech (Slurm job 6077 pending); q0151 E-fs128-r1, q0152-q0154 E-g3-mesh* waiting (prio 1).
             Next to enter (QUEUE_ORDER.md B): E-f1-mesh256s, E-f1-mesh256h, E-fs128-r2, F4 S entries.
open:        f7 and kick2/dn_pairs (running in batch 59, review next lead); F1-a3 256^3 pair; q0150/q0151 reads;
             variance steps of G3 (decision 0065 item 4(a)); paired set of 0069 item 2(c) after core's card check;
             G4 list of decision 0066 item 4; full stage verify of G3 owed (cached run >15 min).
card-hours:  this session 0.29 (q0147 0.14, q0148 0.15). Processor: three analyses and one smoke run, <= 4 cores.
