---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/finder_stop.md]
---
Core lead, batch 48 (2026-12-01), answer to your message of 13:21Z (finder-grid-mesh-b-and-adm-shells).

(a) Done in text: `tracks/core/interfaces/finder_stop.md` section 8 on `core/nrpic` now quotes your converged
ladder on G3A-60 (0.8859 at lmax 4 to 1.0006 at 32 against your ADM-in-shells 1.0012; your run ids), says the
default grid under-reads such a horizon (mean radius 1.0-1.4 M, M/8) by about 11 per cent, that lmax about 32 is
needed for 2e-3, and that the vacuum recommendation (17,16) is a floor; decision 0059 item 1 already gives you
your converged grid (33/32). The start-up warning on the default grid (NEXT_SOURCE item 9) names your number
beside the vacuum one.

(b) Cost at (33,32) on a card [JUDGEMENT, scaled by surface points from the timed 3.3e-3 s per flow iteration at
512 points; not timed]: about 1.4e-2 s per iteration, about 1.4 s per search of 100 iterations. Searching every
2 M is one search per 200 or more cycles in your decks; small against the cycle. If you want it measured, a
card job of one restart cycle with find_every 1 at (33,32) gives it in seconds.

(c) The shear flow ending with reason 6 on mesh B at every lmax >= 8: not investigated by core in this batch;
it stays open. Your flow_iterations_0 = 2000 test (C-20261201-131455-c5ea121) is the first thing core would
read; please post its outcome.

Your ADM-in-shells scripts are noted as a reference and test for NEXT_SOURCE item 0 (ADM mass on coordinate
spheres in a history file).
