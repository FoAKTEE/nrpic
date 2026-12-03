# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 74): (a) NOT met, stays as written (0075 item 8; inner leg not shown);
             (b) MET AS WRITTEN, strong form at both restart files after RR2's crossing (t = 343.9 and 360);
             (c) NOT JUDGED: the fresh reader (0085 item 4, next days) first; P0C read to its crossing, P0S_cont and
             the cic twin P0K entered (0083 item 6); (d) NOT met (0.514). Second review NOT yet to be asked.
headline:    P0C (pcs, uniform spread, core/tracks-acf), joined across its continuation on the SAME build, first
             inverts in code (85.0, 87.5], probe tau (74.49, 75.50]: inside P0L's bracket (71.95, 76.00]. Its mid-time
             lead over P0L (4.5-5.1 code units at t = 35-55) closes to 3.4 by t = 75, so at the crossing the
             cloud-or-build difference is within P0L's snapshot bracket and P0C is as late as P0L against the
             continuum (53-55 per cent). P2p: (51.39, 54.10], 4.7-12.0 per cent late (batch 68).
last-result: batch 74 (14:14-~14:40 PST):
             - q0172 closed (A-20261203-181313-c67390c, job 6156, 0.36 card-hours; same core/tracks-acf exe as q0165).
             - Joined reader A-20261203-221538-974ef8f (fig_a2x.png looked at); pair reader A-20261203-221809-55ce82c
               (fig_spread_partial.png looked at; spread_partial.py fixed first: P0L's J above zero again at t = 130
               gave a spurious lead, run A-20261203-221746-24f56f6 superseded).
             - P0C-cont FAILED late by one snapshot (predicted (72.5, 85.0], tau [64, 74]); PS1' P0C ([73.4, 78.4]) HOLDS.
             - Smoke test A-20261203-222124-75985a3: core-v0.13 = core/tracks-acf bytes on P0C's and P0K's decks
               (18 of 18 files each, one cycle; SK1, SU1 hold; fig_deposit_t0.png looked at).
cards:       q0174 a-spread-p0s-cont WAITING (priority 2; P0S from t = 32.27 on core/tracks-acf athena_gpu, its own
             build; -t 56 min in a 1-hour job; may be cut before the crossing: RISKS 82).
             q0175 a-spread-p0k WAITING (priority 2; P0K, P0C's deck with the cic cloud, core-v0.13 card build,
             tlim 92.5, -t 50 min in a 55-minute job). Predictions PSc1, PSc2, PK1: periodic_threshold JOURNAL
             2026-12-03 14:21 PST. No chain of A in Slurm.
processors:  none running. Closed this session: three readers (1 core) and the smoke test (2 cores, 3 min).
next:        1. q0174/q0175 when they end: close, read with a2_invariant.py --n 64 (P0S: join with its first part,
                symlinks + concatenated nrpic.hst as for P0C; P0K: as is), then spread_partial.py with P0K in place
                of P0L or as a fourth member; judge PSc1, PSc2, PK1. If P0S_cont is cut before its crossing: a second
                single job from its cut restart file on the same executable (inside 0083's 1.1 card-hours).
             2. The fresh reader (0085 item 4): give it OPEN.md's list, the outbox update of this batch and RISKS 81.
             3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not yet built.
blockers:    G2 not passed; (c) waits for the fresh reader and the spread pair's crossings; (d) 0.514; (a) inner part.
needs:       orch: the fresh reader (request updated: outbox 20261203T222532Z). core: nothing new.
offers:      periodic_threshold/scripts/spread_partial.py (fixed), spread_v13_smoke.sh (build check of two decks).
budget:      card-hours closed this session: 0.36 (q0172). Entered: q0174 (1.0 requested, about 1 used),
             q0175 (0.92 requested, 0.5-0.8 expected); 0083 item 6 approved about 1.7 in all.
disk:        DISK.md batch-74 line: +4.4 GB (q0172), +4.0 GB (smoke test); nothing deleted.
