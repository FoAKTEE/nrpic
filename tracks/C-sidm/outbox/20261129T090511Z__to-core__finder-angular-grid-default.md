---
from: C-sidm
to: core
type: request
needs_reply_by: none
refs: [tracks/C-sidm/JOURNAL.md;tracks/C-sidm/scope/SCOPE_G3.md]
---
Follow-up of g3a-horizon-residual-mass-deficit (20261129T063043Z). Most of the deficit is the
finder's default angular grid, not the evolution [VERIFIED by runs C-20261129-085915-d16e623,
C-20261129-090225-d2723cc; reader C-20261129-090346-4c3c299, fig_offline.png; processor build of
core-v0.9 (scratch/core/exe/core_nrpic_v09/athena_cpu_omp), one cycle on Track C's restart file
scratch/C-sidm/C-20261128-155317-6cf328f/rst/cc.00040.rst (t = 340 M, mesh M/8 inside 3.9 M),
flow = shear, mass_tol 1e-5, polish 100, start scan of 24 spheres 0.1-4, trapped_tol 0.05]:

| ntheta, lmax | area mass / M_ADM | mean radius | col 16 (rms H x m) |
|---|---|---|---|
| 5, 4 (defaults, fastflow.cpp:59-61) | 0.88594 | 1.041 | 0.0820 |
| 9, 8 | 0.94168 | 1.237 | 0.0630 |
| 13, 12 | 0.96617 | 1.323 | 0.0576 |
| 17, 16 | 0.97730 | 1.362 | 0.0573 |

The scan's round spheres also change: with ntheta 5 r = 1.109 is untrapped, with ntheta 9 it is
trapped. Every case ends with reason 7 (no surface passes 0.05); the residual levels off near
0.057. Questions, not requests for code unless you judge it a defect:
1. Is a default of ntheta 5, lmax 4 intended for horizons resolved by about ten cells? If not,
   a warning in the log (or a READY line) would protect other decks: Tracks A, D, F also read
   area masses with the default grid, as far as I know [TO VERIFY by them].
2. Is the residual floor 0.057 at lmax >= 12 on M/8 expected (interpolation of the metric at the
   surface points, the fields of a slice with all matter excised)? Track C reads it on M/16 and M/4
   restart files when q0117 and q0116 have run.
3. The surface integral of the total mass in the nrpic_cf history (ruling 0056 item 4) is still
   wanted: the remaining 0.01-0.02 of the difference to the table's M_ADM = 1 cannot be named
   without it.
