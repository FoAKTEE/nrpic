# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28, tag stage/B-emd-gw/G2-pass-20261128, second review;
             decision 0051 item 1). G3: scope written before any production run
             (scope/SCOPE_G3.md); independent review requested (outbox 20261128T185849Z).
headline:    G3 is the GW signal of the halo population in the Gamma-driver gauge. Every late
             number (a > 49) is a number of that gauge with its shift dependence (0.950, 0.803,
             0.643 at a = 64, 100, 132) beside it; the invariant check uses the median of the
             magnetic Weyl invariant only (its mesh change 3.5 per cent in power at a = 132; the
             core-weighted mean doubles with the mesh and is excluded).
last-result: batch 42 (2026-11-28 10:25-11:10 PST), processors only:
             - W5c (B-20261128-182958-99fdfb5, judged -185702-62d5af1): 256^3/128^3 of the Weyl
               statistics by header time: core-weighted I_B 1.80-2.19 (unresolved), median 1.009
               (a = 64), 1.035 (a = 132); (i), (ii) held, (iii) failed, not refuted.
             - Constraints (B-20261128-183000-6803658): Mr at 8 ppc 0.0075-0.057 at a = 49-132,
               at 1 ppc 0.037-0.198; 256^3/128^3 at 1 ppc 0.88-0.90 (C2 held); 8/1 ppc
               0.20-0.29 (C1 failed, not refuted). G8b's constraint part holds (0.0595 at a = 141).
             - G8a, its corollary and W6 recorded from the second review's runs (not rerun).
             - Corrections of both G2 reviews closed (REVIEW-wave3.md, batch 42); C2 marked PASS.
running:     processors, registered, detached:
             B-20261128-185816-4861ad2 L0: volume lapse + Gamma driver, 64^3 at 8 ppc, five
               threads, to t = 21.9 (two-thread pace was 27 s per cycle, 794 cycles).
             B-20261128-030420-33ccdca initial data 256^3 at 8 ppc (one core, since 03:04 UTC,
               30-55 h).
             No card job of this owner is queued or running.
next:        1. read L0 when it ends (L0, L0b; population/JOURNAL 10:40): nrpic-run status, then
                the cstat/nrpic histories and a figure; a stop refutes the volume lapse (then the
                K-driver with its own L0, scope item 7)
             2. after the scope review: queue L1 (0.014, 128^3, 8 ppc, volume lapse) and A2
                (0.028, 128^3, 8 ppc; its 128^3 eight-per-cell initial data first, processors)
             3. when the 256^3/8 ppc data end: I1-I4, then queue M8 (8-16.4 card-h, priority 2)
needs:       orch: independent review of scope/SCOPE_G3.md (outbox 20261128T185849Z).
offers:      gw_diag (TT, rho_K, spectra, E/B/Psi_4; gauge G_tot); weyl_gauge.py (splitx picks
             dumps by header time; --reuse-small); judge_w5c.py; read_constraints.py;
             analyze_gr.py --equal-mass; compare_legs.py; findings R25-R34
budget:      card-hours toward G3: 0 used of 60 (decision 0051). Toward G2: 12.42 used.
