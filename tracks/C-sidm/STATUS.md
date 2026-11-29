# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours).
             G3 scope reviewed independently (g3/scope_review/SCOPE_REVIEW.md: do not queue
             production as written); answered in scope/SCOPE_G3.md section 0b (dated
             2026-11-29, batch 45). K1 FAILED as written on mesh A (0.8857), not reworded
headline:    the 11 per cent horizon-mass deficit of step 1a is mostly the finder's default
             angular grid: on G3A-60's restart file at 340 M the area mass is 0.886, 0.942,
             0.966, 0.977 at lmax 4, 8, 12, 16 (ntheta = lmax + 1); no surface passes
             trapped_tol 0.05 at any grid (residual 0.082 -> 0.057). Bracket of b = 0.1 at
             N = 1e6, seed 1, M/8 still (0.56, 0.60)
last-result: batch 45 (JOURNAL 2026-11-29, entries 08:55Z, 09:10Z, 09:03Z, 09:06Z):
             - queued q0116 G3M4-60 (0.60 on M/4) and q0117 G3M16-60 (0.60 on M/16), priority
               2, core-v0.9 card build; smoke test C-20261129-085118-e6b6c5c (SM.1 held)
             - offline finder search C-20261129-085915-d16e623, -090225-d2723cc, reader
               C-20261129-090346-4c3c299 (fig_offline.png looked at): O.1, O.2, O.3, O.6 held;
               O.4 refuted (grid moves the mass by 0.056 at lmax 8); O.5 refuted (nothing
               trapped at 230 M, nothing excised; first surface and 18.4 per cent excised at
               233 M); O.7 held in part (|lmax16 - lmax12| = 0.011 against < 0.01)
             - SCOPE_G3 0b: f_0 (excised rest-mass fraction) is the primary statistic; M_irr
               only after K1b (meshes C, A, B on a converged grid); K3b, C1b added; S1-S10,
               N1, N3, N4 answered; monoenergetic family on mesh A, seed 1 first (0056 item 4)
in-flight:   q0116 G3M4-60 and q0117 G3M16-60 (waiting in the shared queue at 09:05Z);
             outputs under scratch/C-sidm/<run id>/ once dispatched (run ids in nrpic-queue
             list); read by K1b, M4.1-2, M16.1-2 (JOURNAL 08:55Z)
budget:      G3 80 card-hours; used 10.27 (heat 0.54, step 1a 9.73); queued 4.7 estimated;
             this session no card time; processors about 0.3 core-hours
next:        1. when q0116/q0117 end: close, read fates and the in-run horizon, then the offline
                search on their restart files at t_H + 100 with lmax 4, 8, 12, 16 (K1b, M4.2,
                M16.2); choose the converged grid
             2. then (review order): 0.56 on mesh B to 800 M; 1b seeds 2, 3 of 0.56 and 0.60
                (seed files with make_ic_seeds.py); harmonic-slicing smoke test on mesh C
             3. monoenergetic deck generator (mesh A, seed 1); answer of core on the finder grid
                and the surface-integral mass
risks:       RISKS.md 1-33; 30 rewritten (cause of the deficit), new 32 (excision before the
             first trapped surface), 33 (in-run grid of q0116/q0117)
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
