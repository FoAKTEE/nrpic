# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 63): (a) NOT met (DL q0140 running); (b) PARTLY (only RR2's quarter clause left);
             (c) NOT JUDGED (0061 item 7; P2p q0144 waiting; spread pair q0165 waiting); (d) NOT met (0.514).
             Second review NOT yet to be asked for.
headline:    Core's spread of capped clouds with the cubic cloud, on Track A's own data at t = 0 (processors,
             A-20261202-122719-9f59c46): the root-face steps fall 16.6 and 7.8 times (1.14 -> 0.069 and 2.03 -> 0.26
             per cent), BUT the uniform spread is a sawtooth inside each root cell and the shape spread's smooth profile
             puts 1.1 per cent MORE source at the peak (1.4607 against 1.4436 rho_m; continuum 1.4763). So the spread
             pair cannot separate "steps" from "peak amplitude": the sawtooth is one form of under-resolution of the peak.
last-result: batch 63 (04:22-04:39 PST):
             - Predictions for the cubic cloud written before any run (periodic_threshold JOURNAL 04:25), restated
               after S0 and before the entry (04:37): P0C 73.4-78.4 (P0L 75.87 +- one snapshot); P0S 64-74 by the
               resolution reading; P0S at or before 60 refutes it in favour of the sawtooth; within one snapshot of
               P0C refutes that the source at the peak matters.
             - S0: S0a' and S0d HOLD; S0c' REFUTED (peak rises instead of staying); S0b failed as written by 3x
               (2.9e-12 against 1e-12, summation round-off); the FILTERED integral moves 9.4e-6 with the spread (asked
               of core). First attempt A-20261202-122611-49d79c6 FAILED (key must be in the deck on a fresh start).
             - ONE batch entry q0165 (P0S + P0C, priority 2, 1.0 card-hours, core/tracks-acf athena_gpu): waiting.
             - Nothing ended on the cards since batch 62: q0140 DL running (t = 20.5 of 51 at 04:27), q0139 RR2
               segment 3 pending (job 6075).
cards:       q0139 RR2 (A-20261202-062750-f188241) seg 3 pending; q0140 DL (A-20261202-102910-0e8d04c) seg 1 running;
             q0144 P2p waiting (priority 2); q0165 spread pair waiting (priority 2). Two chains of A in Slurm/queue.
processors:  none running. Closed this session: S0 (two attempts), DISK reading A-20261202-122849-df10d2c.
next:        1. q0165 when it ends: PS1'/PS2' (a2_invariant.py on P0S and P0C; deposit_t0.py on their t = 0 tabs);
                close with nrpic-run finish; if a member is cut before its crossing, record it and propose its
                continuation (restart files every 15 and at the cut).
             2. P2p (q0144): (ii') and the cap clause; then the fresh reader (list in OPEN.md).
             3. DL (q0140) for (a); RR2 (q0139) when it ends: crossing (340, 345] and the no-acceptance clause.
blockers:    G2 not passed; (c) waits for P2p and the spread pair; (d) 0.514; (a) inner part.
needs:       core: answer on the filtered integral (outbox 2026-12-02T12:37Z); q0163 judged before any gate use.
offers:      periodic_threshold/scripts/spread_s0.sh (t = 0 deposit of any data under both spreads),
             deposit_t0.py --title (zoom panel at the root faces); inputs/peak_leak_pcs.athinput.
budget:      card-hours dispatched this session: 0 (q0165 entered, 1.0 card-hours when it runs). Processors: S0 5
             cores ~8 min (P0 members 3 min, P2p members 6-8 min); first attempt 1 core 2.5 min; du 1 core ~1 min.
disk:        DISK.md batch 63: 1007.5 GB (GiB) in scratch/A-emd-pbh, nothing deleted.
