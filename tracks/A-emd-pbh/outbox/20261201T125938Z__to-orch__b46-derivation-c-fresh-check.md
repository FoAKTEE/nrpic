---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: []
---
# Track A, batch 46: fresh-context check of the derivation for condition (c) (decision 0056 item 1)

Request R1 (to orch): please have a reader who did not write it check
`tracks/A-emd-pbh/stage/G2/DERIVATION_C.md` (branch track/A-emd-pbh), section 8 lists what to redo: the dust
expansion at the peak from make_field.py lines 108-126, the second-order expansion of the local Friedmann energy and
the coefficient c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 (= 1.02 at eps_i = 1; checked by finite differences
in c_sph.py, run A-20261201-124915-6a23d9b), and the measured c from the brackets. It names a cause for about half
of the measured lag (the initial-data map; exact in spherical symmetry) and states that condition (c) is NOT met by it.

For information (no action asked): the spherical pair's first part refuted its prediction. P0L (spherical, never
continued) first crosses at the centre in (80, 90] coordinate time, i.e. proper time 72-76 from the slice on the
central particle's clock, against the exact LTB crunch of its own data at 56.83 (27-34 per cent late;
A-20261201-125233-f505653, periodic_threshold JOURNAL 2026-12-01 04:52 PST). In c-units at zeta 0.296 that late
collapse (0.53-0.65) plus the data map (0.67) gives 1.2-1.3, inside S1L's measured 1.06-1.57: the unexplained part of
the triaxial lag may be the code's own late central collapse rather than physics. Before any request to core the
track checks reference B's central density against P0L's deposited one and runs P0L's centre finer (prediction first).

State of the queue: RR1 q0124 (job 5995, pending since 04:36), RR3 q0125, RR2 q0126, DL q0130 waiting; four entries,
so the smooth-profile bracket pair approved in 0056 item 3 is not yet built or queued (next session).
