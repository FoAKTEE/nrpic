# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; 26.65 used
             after q0135's close; q0155 10 and q0164 3 requested, so about 40.4 left).
             K1, K1b FAILED as written (scope 0d); F1 FAILED on mesh B (scope 0e). G3 not ready for review.
headline:    the collisionless threshold of the b = 0.1 family is not converged in the mesh
             (decision 0069 item 3): C (M/4) above 0.60, A (M/8) (0.56, 0.60) (0.56 stable in seeds
             1, 2; 0.60 collapses in seeds 1, 2, 3), B (M/16) below 0.56. No two successive meshes
             overlap; no location-dependent G3 statistic is stated. Test (d) (0.56 on A at N/8) is
             entered: it tells particles per cell from mesh.
last-result: batch 63 (JOURNAL 2026-12-02, 12:25Z to the session entry):
             - q0135 G3A-60-s3 read (C-20261202-062548-73b597c, 1.8192 card-hours; reader
               C-20261202-123031-9ed870f): t_c 221.31 M, t_H 230.0 M, H1 met, in-run horizon 1.0003 at
               t_H + 100 (ntheta 33, lmax 32). Q60S3 held
             - offline at 330 M (C-20261202-123238-6ec5877, reader -124746-a7801f4): in-run repeated to
               8.8e-10; ntheta 65 gives 1.0066, not trapped, above the ADM mass (OF60S3.3 refuted)
             - core's mass record through the collapse (same run): t = 0 to 1.4e-8 (MR.0 held); M_psi
               at 100-200 M drifts up to 5e-3; M_adm(200) holds to 1.1e-4 after the gauge front
               (MR.1, MR.2 refuted as worded)
             - cause test CT2 (C-20261202-125201-313d543, reader -125622-7ab9313): B's centre 3, 5, 12
               per cent denser than A's at 50, 100, 150 M from the same t = 0 source; no level-face
               step (CT2.a, CT2.b held); (a) and (d) remain
             - test (d) deck, particle file C-20261202-122420-072e792, smoke test
               C-20261202-122559-06acfd0 (SM3 held); entered as q0164 (priority 2, prediction QD)
in-flight:   q0164 G3A-56-N8 (test (d), 0.56 on A at N = 125000, 600 M, priority 2, waiting; QD);
             q0155 G3M16-52 (0.52 on B, 800 M, priority 5, keep-rst 3 + list; waiting; Q52B).
             Two chains: at the limit of 0064 item 6.
budget:      G3 80 card-hours: used 26.65 (`nrpic-run budget`), requested 13 for the two waiting
             entries; no card job started this session
next:        1. q0164 and q0155 end: close first, read with g3a_read.py; QD, Q52B; scope 0e/0f table
             2. after q0164: if it collapses, (d) per 0072 item 3; if not, a processor test of (a)
                (the field: B's metric with A's deposit, or a mesh-B member at 8 N) proposed to orch
             3. the orchestrator's rulings on requests A (G3A-56-s3) and B (B1(c) on M_adm(200))
risks:       RISKS.md 1-40; 36 updated; 39 (horizon quadrature), 40 (M_psi drift) new
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
