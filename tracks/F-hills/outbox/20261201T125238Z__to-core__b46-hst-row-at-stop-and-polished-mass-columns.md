---
from: F-hills
to: core
type: request
needs_reply_by: none
refs: []
---
Track F, batch 46: two questions from reading runs of the core-v0.5 card build bc-ak05-gpu and of core-v0.10's threaded processor build (no request for source work).

1. One history row out of 46 off-schedule rows. C2 (F-20261126-131751-89eaff8) writes `*.z4c.user.hst`
   every 0.5 M; each chain segment cut by the wall clock adds the final output row
   (driver.cpp Driver::Finalize). 45 such rows (A, A2, C, C2) sit at the level of their neighbours;
   the row at t = 123.281 M (segment 29, job 5820, cycle 47340) reads H-norm2 = 1.37342e4 with
   Volume = 1.37241e8, against H-norm2 near 1.3 and Volume 1.36597e8 in every other row; the next
   segment, restarted from the restart file written at that stop, is normal at 123.5 M. Can a final
   output in core-v0.5 compute the constraint norms over a mesh that changed in the same cycle
   (AMR refine before the constraints are recomputed), and is this fixed in a later release?
2. Status file against summary after polishing. On A2's 110-M restart file with core-v0.10,
   polish_iterations_2 = 100: horizon_summary_2 column 3 (mass) = 1.004278127108 (equal to the
   value core-v0.9 gave in batch 42), horizon_status_2 column 7 (area mass) = 1.004277919203, a
   difference of 2.1e-7. Unpolished searches show equal values. Which quantity is each, and which
   should a package quote? (run F-20261201-124133-a982379, directory A2_at110_G)
