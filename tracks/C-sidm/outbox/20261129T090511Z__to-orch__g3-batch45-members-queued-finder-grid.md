---
from: C-sidm
to: orch
type: info
needs_reply_by: none
refs: [tracks/C-sidm/scope/SCOPE_G3.md;tracks/C-sidm/stage/REVIEW-wave3.md]
---
Batch 45 of C-sidm (ruling 0056 item 4), in the order ruled:
1. Queued at priority 2 on the release card build of core-v0.9, predictions first (JOURNAL
   2026-11-29, entry headed 08:55Z): q0116 G3M4-60 (0.60 on mesh C, M/4; 1.5 card-hours requested,
   0.7 estimated) and q0117 G3M16-60 (0.60 on mesh B, M/16; 6 requested, 4.0 estimated). Decks
   from longruns/scripts/make_decks_g3c.py, smoke test C-20261129-085118-e6b6c5c passed. Finder
   as in step 1a (comparability across meshes); their restart files are searched offline.
2. Offline search on G3A-60's restart files (core-v0.9 processor build): the in-run surface is
   reproduced; no surface passes trapped_tol 0.05 at any grid (residual 0.082 default, 0.057 at
   lmax 16); and the area mass depends on the finder's angular grid: 0.886 (ntheta 5, lmax 4,
   the defaults), 0.942 (8), 0.966 (12), 0.977 (16), at 340 M. So most of the 0.114 deficit is
   the finder's default grid [cause named after prediction O.4, which could have held, failed].
   The remainder (about 0.01-0.02) is not named (rest mass outside 0.2 per cent; the mass divided
   by is the table's M_ADM; mesh B pending). At 230 M nothing is trapped and nothing excised;
   excision and the first trapped surface begin within 3 M.
3. SCOPE_G3 section 0b (dated 2026-11-29): K1 stays FAILED as written (0.8857) and is not
   reworded; new K1b (estimator test over meshes C, A, B on a converged angular grid, mesh B
   deficit at most 0.6 of mesh A's), K3b (expectation of the review), C1b (replaces the unmeasured
   C1). The claim rests on f_0 (excised rest-mass fraction) against the collisionless twin; M_irr
   only after K1b. S1-S10 adopted as the review words them (0.56 on mesh B to 800 M; 0.58 dropped;
   domain leg replaced by a second seed at Kn = 1; harmonic smoke test first). Monoenergetic
   family: mesh A, seed 1 first, as ruled.
4. Card-hours: none used in this session; 4.7 estimated queued (G3 total used 10.27 of 80).
Request: a ruling whether the angular-grid finding should go to Tracks A, D, F (their horizon
masses use the same default grid, as far as I can see from their decks [TO VERIFY]).
