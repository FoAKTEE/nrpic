# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (plan `stage/G2/PLAN.md`, section 6 is the state of batch 46; checklist
             `stage/G2/CHECKLIST.md` collected, C7 FAIL as amended, C19 and C20 PASS, the rest
             open). G2 is NOT complete and cannot pass with a verified passage at D = 1.23. No gate
             passed by the lead.
headline:    The second mesh of the passage gives a different fate. P1b at m/12 (C + C2, to 200 M):
             the two members merge WITH EACH OTHER (common surface 137.75 M, area mass 0.2445 on
             the grid ntheta 16, lmax 8) and M captures nothing; at m/16 (A + A2) m1 merges with M
             (137.5 M) and m2 recedes. Newton from the deck: m1 ejected, m2 bound. The pair's
             phase differs between the meshes by 47-94 deg at 80-120 M.
last-result: - C2 closed (q0113 DONE; jobs 5811-5878, 8.10 card-hours, none preempted); reader
               b46_two_res F-20261201-124822-9949682 (figure read): C42-1, -2, -3 refuted, -4, -5
               met; B46-1..3 met (B46-1's "orbit mean" was a 20-M window: the pair's period is 140 M)
             - Newtonian phase map F-20261201-124414-d5e5447: fate constant within +-15 deg of the
               deck's phase; a close-approach band 20 deg wide at -40..-18 deg (N46-1 and N46-3
               refuted in one clause each, N46-2 met)
             - finder grid (0057 item 3) F-20261201-124133-a982379, figure F-20261201-132708-494b444:
               at A2's 110-M file the grid (32, 16) gives polished area masses +1.70e-4 (M),
               +1.76e-4 (m1), +1.89e-4 (m2) relative above (16, 8) (G46-1 met); the 200-M cases
               (remnant, merged pair) did not run (outside SIGTERM, then stopped): G46-2 open
             - pair phase F-20261201-130203-a828483 (PP46 met): meshes agree to 1 deg until 40 M
             - core-v0.10 reproduces core-v0.9's polished heavy-hole mass at 110 M to 1e-10
             - C2's history has one off-schedule row at 123.281 M with rms H 1.0e-2 (asked of core)
decision:    the gauge leg is held (its criterion lost its object); q0129 first decides whether the
             m/12 pair merges by itself; orch asked what G2's passage item is judged on
card jobs:   q0129 F-B12-to140 = F-20261201-132855-a0e2e04, Slurm job 5998 (pending): pair alone at m/12 from R12's restart
             (21.06 M) to 140 M, build bc-ak05-gpu; prediction P46; output in a new run directory
             scratch/F-hills/F-20261201-132855-a0e2e04/; read with b46_two_res.py (B, R12)
next:        1. when q0129 ends: finish it, judge P46 (does the m/12 pair merge alone by 140 M?)
             2. finder grid at 200 M (A2 remnant, C2 merged pair): rerun the four cases of
                b46_finder_grid.py on a quiet machine or as one-cycle card jobs (G46-2)
             3. clump alone (PLAN 4.4, clump_alone/DESIGN.md): deck, smoke test, prediction, queue;
                then orch's ruling on the passage item (gauge leg or D >= 2)
readers:     stage/review_wave3/b46_two_res.py, b46_newton_phase.py, b46_finder_grid.py,
             b42_finder_branches.py, b11_passage.py, b34_horizons.py
blockers:    orch's ruling on the passage item (outbox b46-g2-passage-fates-differ-between-meshes)
needs:       orch: rulings (a)-(c) of that message; core: the history row at a stop and the
             status/summary mass columns after polishing (outbox b46-hst-row-...)
offers:      b46_finder_grid.py (one-cycle polished searches on restart files on two angular grids,
             final outputs reduced to 2D slices: 6 MB per case), b46_newton_phase.py
budget:      G2 60 card-hours: 34.6 used (26.49 + C2's continuation 8.10); q0129 about 9.5 more.
             This session: 0 card-hours used by new runs; processors: 6 threads about 25 min
             (finder grid), 1 core for a few minutes (readers, Newtonian scan)
