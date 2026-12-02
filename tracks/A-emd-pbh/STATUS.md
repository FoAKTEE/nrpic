# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d); state in
             stage/G2/OPEN.md (batch 68): (a) NOT met, stays as written (0075 item 8; inner leg not shown);
             (b) MET AS WRITTEN, strong form at both restart files after RR2's crossing (t = 343.9 and 360);
             (c) NOT JUDGED: fresh reader requested (0061 item 7), spread pair q0165 waiting; (d) NOT met (0.514).
             Second review NOT yet to be asked.
headline:    P2p (P0's spherical peak at 8 particles per root cell, core-v0.10) crosses at probe proper time
             (51.39, 54.10], 4.7-12.0 per cent late against the GR continuum; P0L (1 per root cell) 46.5-57.3.
             The spherical lateness is a resolution effect of the peak in GR too; P2p changed the initial-data
             sampling, the particle spacing and (through the adaptive cap) the source scale at once, so the cause
             is not separated. The fixed-mesh Newtonian twin NP64 (40.6-45.6) did not predict it.
last-result: batch 68 (12:05-~12:25 PST):
             - P2p closed (q0144, 0.8394 card-hours; reader A-20261202-200859-69ca8b4, pair reader
               A-20261202-201217-df7324a): (ii') HOLDS; the 03:02 expectation REFUTED; the 12:08 expectation's basis
               REFUTED; the 21:46 cap clause's premise withdrawn (the cap is one level finer with 8 ppc).
             - RR2-F2 (A-20261202-200938-c531c8c, processors, 16/8 and 17/16): at t = 343.9 the deck rule
               reproduces the run (reason 4), start_scan + trapped_tol reason 8, every round sphere positive.
               Low-confidence clause REFUTED (sphere integrals smaller at 343.9 than at 360).
             - Fresh-reader request to orch (outbox 20261202T201343Z): six things to compute, R1-R6 with refutations.
cards:       q0165 spread pair WAITING (priority 2; behind core's card check q0163). Nothing of A in Slurm.
             Nothing entered this batch.
processors:  none running. Closed this session: three registered runs (1, 1 and 3 cores, minutes).
next:        1. The fresh reader's check (orch to start it); (c) is judged only after it.
             2. q0165 when it ends: PS1'/PS2' (periodic_threshold JOURNAL 2026-12-02 04:37); 0074 item 9 approves
                one continuation of at most 0.5 card-hours if a member is cut before its crossing.
             3. (a) inner leg: build the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left),
                predictions and smoke test first; and cost an 8-ppc triaxial member for (c)/(d) (RISKS 79).
blockers:    G2 not passed; (c) waits for the fresh reader and q0165; (d) 0.514; (a) inner part.
needs:       orch: start the fresh reader (request b68). core: q0163 judged before any gate use of the spread pair;
             core's answer on the filtered integral received (non-conservation at level faces; acknowledged).
offers:      periodic_threshold/scripts/p2p_pair.py (GR pair beside the Newtonian controls);
             finder_probe_box.py set RR2 on any box restart file.
budget:      card-hours closed this session: 0.8394 (P2p); dispatched by this session: 0.
             Processors: two readers on 1 core (under a minute each), RR2-F2 on 3 cores (100 s).
disk:        DISK.md batch-68 update: +14.30 GB (P2p); nothing deleted; thinning candidates and keep list named.
