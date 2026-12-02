# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; 28.05 used
             after q0164's close; q0155 requests 10, so about 42 left).
             K1, K1b FAILED as written (scope 0d); F1 FAILED on mesh B (scope 0e). G3 not ready for review.
headline:    test (d) of decision 0072 item 3 is read: the 0.56 member on mesh A with an eighth of the
             particles (the particles per finest cell of mesh B) collapses (t_c 278.61 M, t_H 288.0 M),
             while at N = 1e6 it holds 600 M in two seeds. Candidate (d), particles per cell, carries the
             difference of the brackets of A and B (0072 item 3 as set out); a smaller share of the finer
             field (a) is not excluded (A collapses 19.7 M after B at equal particles per cell, one seed).
             [JUDGEMENT] members past the binding-energy maximum (0.5404) are unstable; their fate at a
             fixed end time measures noise-driven growth, so no bracket at 600 M converges.
last-result: batch 71 (JOURNAL 2026-12-02 23:07Z predictions, 23:22Z outcomes):
             - q0164 closed (C-20261202-165348-9a5f815; 1.40 card-hours, 69.81 GB); reader
               C-20261202-232055-43ff178: QD (stable) REFUTED, QD.2 (t_c later than B's) held; H1 met,
               in-run horizon 0.99967 at t_H + 100 (ntheta 33, lmax 32)
             - central density (cd_read.py, C-20261202-232218-234ac53): N/8 on A follows B about 20 M
               behind from about 110 M on (CD.1, CD.3 held; CD.2 half)
             - filter ratio int E_filtered / int E - 1 (0075 item 6): up to 1.8e-4 (A), 2.3e-4 (B),
               4.6e-4 (A at N/8) before t_c - 10 M; -2e-3 at t_c (FL refuted as worded at the collapse);
               statements carrying it listed in scope 0g (B1(c) of S9 first)
             - offline horizon at 390 M (C-20261202-232039-2b04c0e, reader -232900-41897ab): 0.99973
               at ntheta 33 (trapped), 1.0060 at ntheta 65 (not trapped, not quoted); OF56N8 held
             - request A (third seed of 0.56 on A) withdrawn
in-flight:   q0155 G3M16-52 (0.52 on B, 800 M, priority 5, keep-rst 3 + list; waiting; Q52B). One chain.
             Nothing new entered (decision 0080 item 4).
budget:      G3 80 card-hours: used 28.05 (`nrpic-run budget`), 10 requested by q0155
next:        1. the orchestrator's ruling on what G3 delivers now that (d) is named (outbox
                20261202T232432Z, request A'); proposal: t_c against particles per cell on mesh A
             2. q0155 ends: close first, read with g3a_read.py and cd_read.py; Q52B
             3. B1(c): core's record in a release, OS calibration, conservative filter option; windows
                around t_c left out
risks:       RISKS.md 1-41; 36 updated, 41 new (the filter's integral at level faces and at collapse)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
