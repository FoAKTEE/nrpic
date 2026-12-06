# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours; 37.96 used after
             q0181's close, q0182 not closed). G3 as redefined by decision 0082 item 1(a): t_c against particles
             per cell on mesh A (scope 0h, 0i). G3 NOT complete for review: N/2 to 800 M, harness files, check.
headline:    The 0.56 member (past the binding-energy maximum 0.5404) on mesh A collapses at N/8 (t_c 278.61 M)
             and N/4 (t_c 300.54 M, t_H 310.0 M) and survives at N/2 (to 783 M, PARTIAL) and N (600 M, two
             seeds). The law L1 written before the runs (t_c linear in ln N; needs t_c(N/4) >= 385.8 M) is
             REFUTED, as predicted. Reading [JUDGEMENT]: N/8 and N/4 collapse in the first compression of the
             radial oscillation, N/2 and N survive it: a step in N, not a logarithm. N/2 is in a second, deeper
             compression at 783 M (risk 44).
last-result: batch 78 (JOURNAL 2026-12-06 13:54Z CONT82, 13:56Z predictions, 14:04Z and 14:09Z outcomes):
             - q0181 closed (C-20261205-162439-c71aa28; 1.9294 card-hours, 3 jobs, 34.6 GB)
             - g3a_read C-20261206-140312-6d89973: PPC.1 holds (300.54 in [295, 385]), PPC.H holds (9.46 M),
               PPC.L1 holds (L1 refuted); N/2 PARTIAL: 392 searches none found, alpha_min >= 0.618 falling
             - cd_read C-20261206-140330-242cde1: CD4.1 holds (scatter 1.72x), CD4.2 FAILED as worded (50 M and
               110 M blocks +3.2 and +5.0 per cent; refutation not met), FL4 holds (3.01e-4)
             - offline horizon at 410 M C-20261206-140233-9bfe1fb, figure -140940-cbc1c53: OF56N4 holds
               (0.99951 on 33 points, trapped to 0.046; 65 points +6.30e-3, not trapped)
             - note sec:g3 + fig_g3_ppc (C-20261206-140704-d2e4349); stage/G3/OPEN.md table and lacks
             - g3a_read.py legend fixed (each member's own end and horizon time)
in-flight:   q0185 G3A-56-N2-cont: continuation of q0182 (run C-20261205-162440-7a2af1e) from cc.00081.rst
             (783.19 M) to 800 M, one segment, job 6307 (pending 14:09Z), priority 5; about 0.2 card-hours,
             about 3 GB more. The only chain of this owner.
budget:      G3 80 card-hours: used 37.96 (`nrpic-run budget` 14:10Z), reserved 2.95 (q0182), left 39.09
delta:       (decision 0087; nothing of it run here) Peak card memory of every card member since 2026-11-25:
             13243 to 17103 MiB (log footers; anta's 80 GB A100); none above 38 GB. Particles-per-cell series as
             ONE 48-hour A100 job: `longruns/lists/delta_ppc.list` (0.56 on mesh A at N/8 .. 4N to 1200 M; 36.3
             card-hours, 15.2-16.1 GiB [ESTIMATES]; a 20-minute timing job of P4x first). After batch 78 its
             purpose is the fate per compression (L1 is refuted); its list is unchanged.
next:        1. q0185 ends: close q0182 (nrpic-run finish C-20261205-162440-7a2af1e), judge CONT82 and PPC.2,
                rerun g3a_read/cd_read with label G3A-56-N2 (not PARTIAL), offline horizon if it collapsed,
                rerun note fig_g3_ppc (common.RUNS["g3_read"]) and stage/G3/OPEN.md's table
             2. the orchestrator's answer to requests A (N/2 to 1000 M or not) and B (independent check; stage
                files) of outbox 20261206T141018Z; then nrpic-stage collect/verify/report for G3
             3. B1(c) (S9): waits for core's conservative filter; windows around t_c left out
risks:       RISKS.md 1-44; 42 updated (L1 refuted), 44 new (N/2 censored at 800 M in a second compression)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of schem_ladder.png say
             "turning-point"; OPEN.md 'runs' item can close with C-20261129-060708-dd630c3
