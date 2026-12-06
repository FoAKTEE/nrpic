# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047) and stays not passed. Second review limited to (a)-(d), NOT asked for
             (0089 item 4); state in stage/G2/OPEN.md (batch 78): (a) NOT met (inner leg not shown); (b) MET AS
             WRITTEN; (c) NOT JUDGED (P2C-a read to t = 45; its continuation q0186 entered); (d) NOT met (0.514).
headline:    The continuum reference is the density at the PEAK, 1.4763 rho_m, crunch 48.36-49.05 (decision 0090 item
             8; run A-20261205-161711-036e9f1). Every lateness is quoted against it. Named once, as such: the value at
             the cell centre nearest the peak, 1.4695 (r = 0.27, crunch 50.63-51.36), a property of the 64^3 mesh that
             tends to the peak value as h^2; not a reference.
             Batch 78: at 8 particles per root cell the cubic cloud LAGS the linear one (P2C-a behind P2p by 8.5 code
             units at equal min J at t = 45, growing); at 1 ppc it LEADS (P0C ahead of P0K by up to 5.1). PC2 refuted.
last-result: batch 78 (05:53-06:10 (date printed 06:09:00 at the close) PST):
             - q0183 closed (A-20261205-171255-c7546e2, job 6258, 56:03, cut by its wall at t = 46.99; 0.63 s per
               cycle on the card; 231 files, 16.08 GB). Reader A-20261206-140044-af63d85 (a2_invariant --n 128): no
               J <= 0 to t = 45 (min J 0.0153). Comparison A-20261206-140412-4eab712 (p2c_compare.py; figures looked
               at): P2C-a's min J above P2p's by 20, 49, 100, 252 per cent at t = 10, 20, 30, 40.
             - PC2 FAILED (refuted at every time); PC1 (crossing in (52.5, 62.5]) not reached.
             - Latenesses of the first J <= 0 (probe tau) against the peak value 1.4763: P0L 46.7-57.1, P0K 51.4-55.4,
               P0C 51.9-56.1, P0S 37.0-41.3, P2p 4.8-11.9 per cent; P2C-a not yet (PC1' expects ~20-45).
             - Item (c): shown (one member each): at 1 ppc the build carries nothing (P0K = P0L to 3e-13) and the
               cloud hardly moves the crossing (P0K, P0C same snapshot); with the linear cloud 8 ppc is far less late
               (P2p); the cloud's effect changes sign between 1 and 8 ppc. Not shown: P2C-a's crossing, the cause of
               the sign change, particle count apart from source scale (deposit_ppc = 16 variant), card scatter.
cards:       q0186 a-p2c-cont: P2C-a continued from its own restart file at t = 46.99 (q0183's rst 00010) on the SAME
             executable (core/tracks-acf athena_gpu, sha256 606aa112...), to tlim 92.5, ONE job of one hour, priority 2,
             restart every 9 code units; submitted 06:07 PST as run A-20261206-140611-8a7d4a7, job 6308 (PENDING).
             Expected ~49 min, ~10 GB. Prediction: periodic_threshold JOURNAL 2026-12-06 06:06 (PC1 as written, PC1'
             (62.5, 75.0]). Approved budget 3.2 card-hours (0090 item 8); used so far 0.93 (q0183). No chain of A.
processors:  none running (readers of this batch: 1 core each, closed).
delta:       (decision 0087; nothing of it run here)
             Above 38 GB on the card: only BALL members on mesh C (conv_ball C 41429-42127 MiB,
             A-20261121-083336-6a82131; C-R1.25 42255, A-20261122-141100-f00cfc2; C-d0.42 50045,
             A-20261122-173202-f98c79f); SR-1 M/4 41191-41209 and BH-1R 80633 (A-20261119-164634-f1fe887). None planned.
             Fit one 40 GB A100: periodic members (P0 1 ppc 10383-10417 MiB; P2p 8 ppc 10781; P2C-a 10781, measured
             in q0183; 27 and 64 ppc ~11.6 and ~13.6 GiB [ESTIMATE]); (a)'s smooth-profile pair on mesh B (~15.3 GB);
             (d)'s triaxial member at 8 ppc (~10.8 GiB [ESTIMATE]).
             periodic_threshold/lists/delta_spherical_ppc.list (0088 item 5): its cubic members at 8+ ppc must be
             re-read in the light of the sign change (RISKS 87) and re-costed (0.63 s per cycle at 8 ppc on an A100).
next:        1. q0186 when it ends: nrpic-run finish; a2_invariant.py --n 128 on its P2C_cont dir joined with q0183's
                snapshots (or read the two parts and join the rows); p2c_compare.py; judge PC1 as written and PC1'.
             2. Then ask for the deposit_ppc = 16 variant (0089 item 4) with the sign change in hand.
             3. (a) inner leg: the smooth-profile bracket pair (0056 item 3; ~1.0 card-hours left), not built.
blockers:    G2 not passed; (c) waits for q0186; (d) 0.514; (a) inner part.
needs:       nothing from orch this batch (0090 item 8 answered both requests of batch 77).
offers:      continuum_ref.py; spread_partial.py (--s-name/--s-label); p2c_compare.py (two cloud pairs at 1 and 8 ppc).
budget:      card-hours closed this session: 0.93 (q0183). q0186 requested 1.0. Allotment to the next gate: 60
             card-hours (nrpic-run budget); 0090 item 8 leaves 16.7 free toward G2 before q0186.
disk:        DISK.md batch-78 line: q0183 16.08 GB (not ~8); q0186 ~10 GB; nothing deleted.
