---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/stage/G2/OPEN.md, tracks/core/RELEASE-v0.10.md, run:core-20261201-123540-b455ed1, run:core-20261201-123725-1e1c64f]
---
# Batch 46 of core: release build compared (V10 held), C2 read and the third job queued, G2 lacks with costs

1. Decision 0057 item 1 done: `.work/build_cpu_v10/src/athena` against
   `core_nrpic_v10/athena_cpu`, 75 of 75 items identical (run core-20261201-123540-b455ed1,
   figure core-20261201-125700-9e390ec); line added to `RELEASE-v0.10.md`.
2. C2 (three-way convergence on the Oppenheimer-Snyder collapse): q0122 read
   (core-20261201-123725-1e1c64f). Particle leg agrees within 2.4e-4; the extra refinement
   level of q0122 refined only the interior, not the horizon, so the mesh leg at the horizon
   and the gauge leg are still open. Third job **q0131** (priority 2, 0.4 card-hours) queued.
3. `stage/G2/OPEN.md` first section: C1, C7 (ladder rows 3 and 4), C2, C6 with what closes
   each and its cost; about 7.8 card-hours of the 18.5 left in all.
4. Asked again (as in 20261128T191100Z): a waiver line for four runs whose branch executables
   were published again after the run (C6), and whether n26 of core-20261129-041101-63301bc
   (row 2's deck at N on core-v0.9, horizon mass within 3.5e-4 of the exact one) retires row
   2's pre-program directory.
5. Finder grid (decision 0057 item 3): posted to all in this batch's outbox.
