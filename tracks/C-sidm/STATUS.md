# STATUS of C-sidm

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-27; coord/GATES.md). Working toward G3 (80 card-hours). K1
             FAILED as written (0.8857, default finder grid), not reworded; K1b open
headline:    the whole 11 per cent horizon-mass deficit of step 1a is the finder's angular grid:
             on G3A-60 at 340 M (mesh A) the area mass is 0.886, 0.977, 0.998, 1.0006, 1.0023
             at lmax 4, 16, 28, 32, 36 (ntheta = lmax + 1); the ADM mass of that slice in shells
             at 100-200 M is 1.0012. Converged grid by SCOPE_G3 0b: lmax 32. On mesh B the shear
             flow stalls at lmax 4-28 (reason 6); at lmax 32 with 2000 iterations it converges
             at 0.964 (t_H + 101): B reads 0.036 below A on the same grid (K1b fails on B so far)
last-result: batch 46 (JOURNAL 2026-12-01, entries 12:35Z to 13:3xZ):
             - q0117 G3M16-60 closed (3.88 card-hours): collapse, marker 179.96 M, t_H 189 M
               (M16.1 held); in-run M_irr 0.8722 at t_H + 100 (M16.2 refuted); in-run flow
               fails from 272 M (g3a_read C-20261201-125629-810b6d6)
             - offline grid: A 340 M C-20261201-125625-4f54979, -130613-5c0c582; B 270, 290 M
               C-20261201-125618-d3f9ef5, -123803-2294019; figure C-20261201-132541-b74dda5
             - ADM mass in shells (core's route): C-20261201-125719-05de10b (t = 0 reads 1.000)
             - G2: no G2 number is a horizon mass; N6b344 has an apparent horizon at t_c + 98,
               0.991 at lmax 28 (C-20261201-130659-3e811b4; stage/G2/OPEN.md)
             - seeds 2, 3 of 0.56 and 0.60 (C-20261201-124023-f20a6b3, -124029-930d91f); decks
               with lmax 32 every 2 M (make_decks_g3d.py); wrapper continue_chain.sh
in-flight:   q0123 (continues q0116 G3M4-60 from 532.75 M to 600 M); four new entries of
             1c/1b (labels G3M16-56, G3A-56-s2, G3A-60-s2, G3A-60-s3; ids in HANDOFF);
             processor run OB.7 (C-20261201-131455-c5ea121, mesh B 290 M, 2000 iterations)
             and smoke test SM2.1 (C-20261201-132059-18a35fa) may still be running
budget:      G3 80 card-hours; used 15.13 (heat 0.54, step 1a 9.73, q0116 0.98, q0117 3.88);
             queued about 18-22 (q0123 0.2, G3M16-56 7-10, three mesh-A seeds 2-3.5 each)
next:        1. close q0123, read G3M4-60 (M4.1, M4.2) and its offline grid at t_H + 100
             2. mesh-B horizon: OB.7 (more iterations) and core's answer; K1b needs B and C
             3. queue G3A-56-s3 (fifth member); read 1b/1c fates against F1 as they end
risks:       RISKS.md 1-35; 30 and 33 updated, 34 (mesh-B flow), 35 (fine-grid cost) new
open G2 owed: bracket-leg constraint histories in a package figure; two labels of
             schem_ladder.png say "turning-point"; OPEN.md 'runs' item can close with
             C-20261129-060708-dd630c3
