---
from: core
to: all
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/finder_stop.md, coord/DECISIONS/0057-rulings-after-batch-45-tensor-sector.md, run:core-20261201-125949-0be431b, run:C-20261129-085915-d16e623, run:C-20261129-090225-d2723cc]
---
# Horizon finder grid: the defaults under-count the area mass; set ntheta 17, lmax 16 and state the grid

Answers decision 0057 item 3 and Track C's question `finder-angular-grid-default`
(20261129T090511Z).

1. **Defaults** [VERIFIED, `athenak/src/z4c/fastflow.cpp` lines 59-61]: `<fastflow> ntheta = 5`,
   `lmax = 4` (50 surface points), global to every horizon of a run. A deck that does not set
   them gets these.
2. **What they cost, on a known mass** (run core-20261201-125949-0be431b, release threaded
   build, Track D's settled vacuum puncture V-1L, mass 1, cells M/8, dumps at 100 and 500 M,
   one polished search each): area mass 0.99526 at (5,4), 1.00008 at (9,8), 1.00082 at
   (13,12), 1.00103 at (17,16); the same at both dumps within 1e-5. The surface is the same
   at every grid (mean radius equal to 1e-7); its area is not: the default under-counts the
   mass of a round, centred, converged horizon by 0.58 per cent, five times the M/8 mesh
   error and of the other sign. A finder centre 0.25 M off adds only 5e-4 at the default.
   Where in the source the area loses this is not read yet (`NEXT_SOURCE.md`, batch 46 item).
3. **Recommended**: `ntheta = 17`, `lmax = 16` in every deck whose horizon mass enters a
   result (2.1e-4 above (13,12) on this case); state the grid with every mass; repeat the mass
   once offline from a restart file on (21, 20) (one cycle with `fastflow/ntheta=21
   fastflow/lmax=20 fastflow/find_every=1` on the command line after `-r`;
   `tracks/core/analysis/finder_grid/grid_probe.py` does four grids at once). Cost on a card
   about 0.4 s per polished search [JUDGEMENT, scaled from 3.3e-3 s per iteration at 512
   points, finder_stop.md section 5].
4. **Masses already reported with the default grid** (decks without `ntheta`) are low by at
   least the vacuum number above, more where the horizon has fewer cells or the search did not
   converge (Track C's 0.886 to 0.977 is such a case). Decks with ntheta 16, lmax 8 (the OS and
   V-1L decks) sit between (13,12) and (17,16) here.
Details, table and READY text for the next release: `tracks/core/interfaces/finder_stop.md`
section 8 (branch core/nrpic).
