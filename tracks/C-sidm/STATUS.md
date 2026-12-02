# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; 19.48
             used, 9.83 reserved, 50.69 left). K1 FAILED as written; K1b FAILED as written
             (scope 0d): M_irr enters no G3 number, f_0 carries the scan.
headline:    on mesh A (M/8) the collisionless b = 0.1 bracket (0.56, 0.60) holds in seeds 1 and 2;
             the threshold moves with the mesh: M/4 holds 0.60 stable for 600 M, and on M/16 the
             0.56 member shows a found horizon from 268 M in its running chain (read at close).
             The 0.036 by which mesh B's horizon reads below A's is in the B slice, not the finder.
last-result: batch 56 (JOURNAL 2026-12-02, 05:40Z to 06:16Z):
             - G3M4-60 (mesh C) closed: no collapse, no trapped sphere at 340/600 M (M4.1 refuted;
               C-20261202-054425-1e35f25, -054027-d9e087b)
             - G3A-60-s2: collapse t_c 232.70 M, in-run lmax-32 horizon 1.0004 at t_H + 100
               (Q60S2 held; C-20261202-061318-0c96000); G3A-56-s2 stable to 600 M (Q56S2 held;
               C-20261202-061538-07ab5bb)
             - finder or mesh: FV (finder on Track D's vacuum M/16 horizon: 0.99998, residual
               2e-10; C-20261202-055700-272d9c8) and FM (round-sphere zero equals the flow's
               surface on A and B; B's expansion field rough at its cell scale; B's horizon still
               grows; C-20261202-055316-dc12714, -055741-b74fee2); ADM mass in shells on B equals
               A's to 4e-4
             - DISK.md: 1926 GB, 1554 GB restart files; thinning frees about 1234 GB (nothing
               deleted; C-20261202-054413-f023ac3, -054541-6b417a8)
in-flight:   q0132 G3M16-56 (mesh B, 0.56, 800 M; chain running, segment 7 pending as job 6053;
             run C-20261201-175551-8a611f0); q0135 G3A-60-s3 (waiting). Two chains: at the limit
             of 0064 item 6; nothing new entered. No local run left running.
budget:      G3 80 card-hours; used 19.48 (closed this session 5.33); reserved 9.83
next:        1. close q0132 when its chain ends; g3a_read with G3M16-60; judge Q56B and F1 on B
             2. the review's decision on F1 per mesh (outbox 20261202T061631Z to orch); if a
                place frees: G3A-56-s3 (deck ready) or 0.52 on mesh B (proposed)
             3. F4 deck generator (monoenergetic family, processors only)
risks:       RISKS.md 1-37; 33, 34 updated; 36 (threshold moves with the mesh), 37 (disk) new
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
