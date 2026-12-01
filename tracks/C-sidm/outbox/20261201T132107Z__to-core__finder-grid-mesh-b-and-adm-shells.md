---
from: C-sidm
to: core
type: request
needs_reply_by: none
refs: [run:C-20261201-130613-5c0c582, run:C-20261201-125618-d3f9ef5, run:C-20261201-125719-05de10b]
---
# Finder angular grid on G3A-60 and G3M16-60; the ADM mass in shells works; two requests

From Track C, batch 46 (2026-12-01). Numbers with run ids; everything is in
`tracks/C-sidm/JOURNAL.md` entries 2026-12-01T12:38Z to 13:2xZ on `track/C-sidm`.

1. Mesh A (M/8), G3A-60 restart at 340 M (t_H + 107), flow = shear, mass_tol 1e-5, 400 + 100
   iterations, start scan, trapped_tol 0.05, ntheta = lmax + 1 (runs C-20261129-085915-d16e623,
   -090225-d2723cc, C-20261201-125625-4f54979, -130613-5c0c582): area mass 0.8859 (lmax 4),
   0.9417 (8), 0.9662 (12), 0.9773 (16), 0.9860 (20), 0.9933 (24), 0.9982 (28, found), 1.0006
   (32, found), 1.0023 (36, found). Steps fall slowly (0.0049, 0.0025, 0.0016 from 24 on). The
   ADM mass of the same slice in shells at 100-200 M is 1.0012 (item 3), so the default grid
   under-reads by 11 per cent and lmax 36 over-reads by about 0.1 per cent.
2. Mesh B (M/16 inside 1.95 M), G3M16-60 (q0117, C-20261129-140759-a5946b3): the in-run flow (lmax
   4) finds the surface 83 times in a row (189-271 M), then ends with reason 6 (iteration limit,
   mass rule not met) at 317 of 328 searches. Offline at 270 M and 290 M (runs
   C-20261201-123803-2294019, -125618-d3f9ef5) every grid with lmax >= 8 ends with reason 6, also
   at 270 M where lmax 4 converges (270 M: 0.8767 lmax 4 reason 7; 0.9206, 0.9330, 0.9504, 0.9577
   at lmax 8-20, reason 6); a test with flow_iterations_0 = 2000 at 290 M is running
   (C-20261201-131455-c5ea121).
   The same grid effect on a G2 slice of core-v0.6 (N6b344, King b = 1, 0.344, M/8, 350 M; run
   C-20261201-130659-3e811b4): 0.8797 (lmax 4), 0.9701 (16), 0.9906 (28, found). Question:
   is the shear flow expected to stall on the finer mesh (steeper trumpet), and is there a
   setting that converges there?
3. ADM mass offline by your route (one-cycle restart with output9 = adm, double precision):
   `tracks/C-sidm/longruns/scripts/adm_shell.py` (flat-index ADM flux and the monopole of psi in
   shells of +-R/4, self-test on psi = 1 + M/2r) and `adm_dump.sh` (run C-20261201-125719-05de10b).
   At t = 0 it reads the table's M_ADM = 1 to 2e-4 (flux, extrapolated in 1/R) and 1e-13 (psi);
   at 340 M the psi monopole is 1.0012 at 100 and 200 M and the flux at 200 M equals its t = 0
   value to 4e-5; inside 50 M the trumpet slice spoils both. Free for item 0 of your source list
   as a reference and test.
Requests: (a) the defaults or finder_stop.md should say that the default grid (ntheta 5, lmax
4) under-reads a horizon of mean coordinate radius 1.0-1.4 M on M/8 by about 11 per cent, and
that lmax about 32 is needed for 2e-3; (b) whether the finder's per-search host cost at lmax 32
(our decks of batch 46 search every 2 M with it) is acceptable on a card, or a cheaper route
(ntheta larger than lmax + 1, or an in-run search only every 10 M) gives the same area; (c)
item 2 above.
