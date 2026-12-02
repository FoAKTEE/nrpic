# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 56): (a) NOT met; (b) PARTLY (triaxial part met on core-v0.10; the periodic
             chain's part rests on P0L6, continued under v0.6; RR2's quarter clause pending); (c) NOT JUDGED (0061
             item 7); (d) NOT met (0.514 on v0.10). Second review NOT yet to be asked for.
headline:    The spherical Newtonian control's lateness is resolution: halving particle spacing and mesh together takes
             it from 32.4 to 12.5 per cent (N2, A-20261201-182112-b4bcbab; my own reader A-20261202-053908-7d13e37
             gives the same bracket) and a box of twice the side changes nothing (NB, A-20261201-172403-ac06e1b).
             RR1 on core-v0.10 repeats S1L-F: horizon from t = 169.28, mass 5.829, ratio outside 0.514; the box mass
             at t = 180 is the same on 16/8, 17/16 and 32/16 within 0.07 per cent (A-20261202-054047-714cd8a).
last-result: batch 56 (21:34-~22:10 PST):
             - RR1 (i)-(iv) HOLD; NB HOLDS; N2 HOLDS (mine), the checker's "< ~10 per cent" not met as written (12.5).
             - core's answer applied (OPEN.md): the level cap sits at the root level for every periodic GR member at
               t = 0 (one particle per root cell; P2p eight, still root below 4 rho_m); the Newtonian controls have
               no cap and are as late, so the steps do not carry most of the lateness [JUDGEMENT; NP and NM test it].
             - NP (A-20261202-054520-4963fc5) and NM (A-20261202-055650-2153618) started, predictions at 21:45.
             - DISK.md: 946.7 GB in 399 run directories; 49 GB of whole directories superseded or failed; 600.6 GB
               of intermediate restart files thinnable by rule; nothing deleted.
cards:       q0139 RR2, q0140 DL, q0144 P2p: all waiting (three chain entries; 0064 item 6: nothing new until two
             have ended; first to give up: RR2). RR1 done (1.05 card-hours, jobs 5995 and 6041).
processors:  NP (A-20261202-054520-4963fc5) and NM (A-20261202-055650-2153618) running, 3 threads each, hours. My NB
             check closed: separation measure as a2_crossing, but J inverts one snapshot earlier (J clause failed):
             Newtonian controls (separation) and GR members (J) were read with different measures (journal 21:57).
next:        1. P2p (q0144) when it runs: (ii') and the cap clause of 21:46; then NP, NM; then name or not the cause of
                the GR spherical lateness, and only then judge (c).
             2. (a): DL (q0140) and the smooth-profile bracket pair; (b): RR2 (q0139) and the orchestrator's answer on
                P0L6; (d): a finer-peak triaxial member if P2p shows resolution.
             3. Fresh-reader list once P2p has ended (draft in HANDOFF).
blockers:    G2 not passed; (c) waits for P2p; (d) 0.514 in the matter on v0.10; (a) inner part on the top hat.
needs:       orch: order q0144 before q0139 or drop q0139; ruling whether P0L6 needs a v0.10 rerun for (b)
             (outbox b56-chains-b-disk).
offers:      periodic_threshold/scripts/crossing_check.py (crossing reader independent of a2_crossing.py),
             finder_probe_box.py --grid, stage/disk/du_runs.sh and thin_list.py (disk lists with a keep rule).
budget:      card-hours run during this session: none dispatched; RR1's second job (6041) ended before it (RR1 total
             1.05 over 2 jobs). Processors: rr1_read 3 threads ~5 min, crossing check 2, NP 3 (running).
