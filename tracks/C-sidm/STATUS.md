# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; 36.03 used after
             q0155's close; q0181 and q0182 request 3 each, so about 38 left). G3 redefined by decision
             0082 item 1(a): t_c against particles per cell on mesh A (scope 0h). G3 not ready for review.
headline:    q0155 read: the 0.52 member (below the binding-energy maximum 0.5404) holds 800 M on mesh B
             (Q52B held; no trapped surface offline at 800 M on 33 and 65 angular points). A stable
             member stays stable on A and B; the members past the maximum (0.56, 0.60) collapse at times
             set by particles per cell. The law of 0082 (L1: t_c linear in ln N) needs t_c(N/4) >= 385.8 M
             and t_c(N/2) >= 492.9 M given N/8 at 278.61 M and N > 600 M (scope 0h); my prediction PPC says
             N/4 collapses at 295-385 M and N/2 holds 800 M, which would refute L1 [JUDGEMENT].
last-result: batch 77 (JOURNAL 2026-12-05 16:05Z predictions, 16:11Z outcomes, 16:13Z PPC):
             - q0155 closed (C-20261203-024021-8922c3a; 7.98 card-hours, 11 jobs, 50.3 GB); g3a_read
               C-20261205-161012-6da7ff3: Q52B HOLDS (400 searches none found, alpha_min >= 0.6416,
               block means within +-0.016)
             - offline horizon at 800 M (C-20261205-160519-1237419, figure -160957-aef541e): OF52B holds
             - cd_read C-20261205-161024-3e2472f: B-52 centre about 10 per cent denser than A-52, saturating
               (Q52B-CD holds but for one block); filter ratio below 2.92e-4 (Q52B-FL holds)
             - particle files N/4, N/2 (C-20261205-160656-8c51476); decks; smoke test C-20261205-161216-39336cb
in-flight:   q0181 G3A-56-N4 and q0182 G3A-56-N2 (mesh A, 800 M, priority 5, keep-rst 3 + list; waiting;
             prediction PPC). Two chains of this owner, the most allowed.
budget:      G3 80 card-hours: used 36.03 (`nrpic-run budget`), 6 requested by q0181, q0182
delta:       (decision 0087; nothing of it run here)
             Peak card memory of every card member of this track since 2026-11-25 (log footers,
             gpu_mem_peak_MiB, anta's 80 GB A100): 13243 to 17103 MiB. Mesh A at N = 1e6 15203-15445
             (C-20261128-140309-671b7ff, C-20261201-222241-029f6b3), at N/8 15253 (C-20261202-165348-9a5f815);
             mesh B at N = 1e6 16817-17103 (C-20261129-140759-a5946b3, C-20261203-024021-8922c3a); mesh C 13243
             (C-20261129-104548-586c485); G2 King members 14135-15889. NONE exceeds 38 GB.
             Planned runs above 38 GB on the card: none.
             Particles-per-cell series as ONE 48-hour job on an A100: `longruns/lists/delta_ppc.list`
             (members P8, P4q, P2h, P1, P2x, P4x: the 0.56 member on mesh A at N/8, N/4, N/2, N, 2N, 4N to
             1200 M in one build). Memory 15.2 to 16.1 GiB [ESTIMATE, 15230 MiB + about 230 bytes a particle
             from the two mesh-A counts]. Card-hours 2.8, 3.1, 3.8, 5.2, 7.9, 13.4 = 36.3 [ESTIMATE: line
             1.23 + 1.37 N/1e6 per 600 M through C-20261202-165348-9a5f815 (1.40), C-20261128-140309-671b7ff
             (2.63), C-20261128-150913-51d43ec (2.66), C-20261201-222241-029f6b3 (2.56), doubled]; wall time
             asked 45.5 h. Second job: mesh B at 8N to 800 M, about 18.6 GiB and 34 card-hours [ESTIMATE].
             Before it: port tests, one build for all members, a 20-minute timing job of P4x.
next:        1. q0181, q0182 end: close first, read with g3a_read.py and cd_read.py beside N/8 and N; judge PPC
                and the clauses of scope 0h (L1); offline horizon at t_H + 100 on 33 and 65 points if they collapse
             2. the orchestrator's answer to requests A (when G3 goes to review) and B (Delta list in step 4)
             3. B1(c) (S9): core's record is a mass only on large spheres before the gauge passage (core's
                outbox 20261204T132537Z); the conservative filter option; windows around t_c left out
risks:       RISKS.md 1-43; 36 updated, 42 (the series may not decide the law), 43 (Delta numbers estimated)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of schem_ladder.png say
             "turning-point"; OPEN.md 'runs' item can close with C-20261129-060708-dd630c3
small defect: g3a_read.py panel (d) legend prints "no horizon to 600 M" for every stable member (q0155 ran 800 M)
