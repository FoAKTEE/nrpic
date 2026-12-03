# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 72): (a) NOT met, stays as written (0075 item 8; inner leg not shown);
             (b) MET AS WRITTEN, strong form at both restart files after RR2's crossing (t = 343.9 and 360);
             (c) NOT JUDGED: fresh reader after the reset (0079 item 7); spread pair cut, P0C continued (q0172); (d) NOT met.
             Second review NOT yet to be asked.
headline:    The spread pair q0165 (P0S shape spread, P0C uniform; cubic cloud, core/tracks-acf, scouting) RAN but
             BOTH members were cut by the 27-min wall before the crossing (P0S at t = 32.27, P0C at 53.30). Read at
             equal code time: removing the uniform spread's sawtooth advances the collapse (P0S ahead of P0C by 0.94
             code units at t = 30, growing); and P0C (pcs, this build) is 5 code units AHEAD of P0L (cic, v0.6) by
             t = 45, so P0L is not P0C's twin and every P2p-P0L comparison crosses builds (cloud or build: not
             separated). P2p: (51.39, 54.10], 4.7-12.0 per cent late; P0L 46.5-57.3 (batch 68).
last-result: batch 72 (18:56-~19:10 PST):
             - q0165 closed (A-20261202-220619-cbbdd1b, job 6109, 0.90 card-hours). PS2' HOLDS (card t = 0 tabs equal
               processor S0). PJ1 REFUTED (P0C 4-41 per cent below P0L at t = 10-50). PJ2 HOLDS (P0S 0.3, 2.3, 6.7
               per cent below P0C at t = 10, 20, 30). PS1' not judged (no crossing).
             - Readers: A-20261203-030111-216d84e (P0S), A-20261203-030109-1da6b29 (P0C), A-20261203-030330-be45d4d
               (spread_partial.py, fig_spread_partial.png), A-20261203-030333-2d5bc06 (deposit_t0.py); figures looked at.
             - The ONE continuation of 0074 item 9 entered by the rule written first: P0C from t = 53.30, q0172.
cards:       q0172 a-spread-p0c-cont WAITING (priority 2, one batch job, 0.5 card-hours, core/tracks-acf athena_gpu).
             Nothing else of A in the queue or Slurm.
processors:  none running. Closed this session: four registered readers (1 core each, under a minute).
next:        1. q0172 when it ends: P0C-cont (JOURNAL 2026-12-02 19:04 PST: first J <= 0 in code (72.5, 85], tau
                [64, 74]); reader: a2_invariant.py on a directory joining P0C's snapshots 0-21 with q0172's, then
                spread_partial.py; P0S's crossing = P0C's minus P0S's lead (extrapolated, JUDGEMENT).
             2. The fresh reader's check (scheduled after the usage reset, 0079 item 7); (c) only after it. Give it
                the q0165 reading and the cross-build caveat.
             3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left); a cic-uniform
                member on this build would separate cloud from build in PJ1 (needs a ruling).
blockers:    G2 not passed; (c) waits for the fresh reader and q0172; (d) 0.514; (a) inner part.
needs:       orch: a ruling on whether P0S's crossing (about 1.1 card-hours from t = 32.27) and a cic-uniform twin on
             this build are wanted; the fresh reader after the reset. core: q0163 judged before any gate use.
offers:      periodic_threshold/scripts/spread_partial.py (min J and lead at equal code time between members).
budget:      card-hours closed this session: 0.90 (q0165); entered: 0.5 (q0172). Processors: four 1-core readers.
disk:        DISK.md batch-72 line: +9.5 GB (q0165: P0S 4.2, P0C 5.3); nothing deleted.
