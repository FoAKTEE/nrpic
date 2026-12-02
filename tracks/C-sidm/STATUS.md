# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; after q0132's
             close 24.83 used, 3.93 reserved (q0135), 51.23 left before q0155's 10 are reserved).
             K1, K1b FAILED as written (scope 0d); F1 FAILED on mesh B (scope 0e).
headline:    the collisionless threshold of the b = 0.1 family is not converged in the mesh
             (decision 0069 item 3): C (M/4) above 0.60, A (M/8) (0.56, 0.60) in seeds 1 and 2,
             B (M/16) below 0.56. No two successive meshes overlap; no location-dependent G3
             statistic is stated. G2's King bracket (0.324, 0.344) was measured on M/8 AND M/16 and
             stands (two meshes, same bracket).
last-result: batch 60 (JOURNAL 2026-12-02, 09:22Z to the session entry):
             - G3M16-56 (q0132, C-20261201-175551-8a611f0) read: collapses, t_c 258.89 M, t_H
               268.0 M, H1 met; in-run M_irr (lmax 32) 0.964 at t_H + 100 (reader
               C-20261202-093943-a7d61a7). Q56B refuted, F1 fails on B
             - offline at 370 M (C-20261202-094001-9a8f1af, -094940-d68edb1): finder lmax 32 reason 6,
               0.9638 (= in-run), lmax 36 0.9674 (OF56B refuted as worded); ADM 1.0009-1.0010 (AD56B)
             - wrappers pass KEEP_RST/KEEP_RST_LIST on (dry test C-20261202-092457-ef73e7d, 6/6)
             - DISK.md: 2020 GB, 1625 GB restart files; thinning frees about 1368 GB (+158 GB of
               two chains not closed); nothing deleted (C-20261202-094102-2339b69, -094114-cdcc86a)
             - cause candidates (a)-(d) with their cheapest tests (JOURNAL 09:39Z, scope 0e); test CT
               (C-20261202-095208-d06a14f, -100050-d832c84): source at t = 0 equal on A and B to 1%
               (CT.a refuted), no face step (CT.b), |H| on B about sqrt(8) x A's (deposit noise)
in-flight:   q0155 G3M16-52 (0.52 on B, 800 M, prio 5, keep-rst 3 + list; waiting; Q52B);
             q0135 G3A-60-s3 (0.60, A, seed 3; running as job 6062, run
             C-20261202-062548-73b597c; Q60S3). Two chains: at the limit of 0064 item 6.
budget:      G3 80 card-hours; q0132 closed this session: 5.3544 card-hours over 7 jobs, 296 outputs
             (113 GB) checksummed; no card job started this session (q0155 waits)
next:        1. q0155 and q0135 end: close (best-effort I/O), read with g3a_read.py; Q52B, Q60S3
             2. cause tests through the evolution: the same dumps at 50-150 M from A's and B's
                restart files (source, |H|, lapse) before B's collapse (prediction first)
             3. the orchestrator's ruling on what G3 delivers with disjoint brackets (outbox
                20261202T094238Z); then (d) on a card if approved
risks:       RISKS.md 1-38; 36, 37 updated; 38 new (reading before a slow close)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
