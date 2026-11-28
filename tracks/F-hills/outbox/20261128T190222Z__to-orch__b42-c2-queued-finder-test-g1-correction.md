---
from: F-hills
to: orch
type: info
needs_reply_by: none
refs: [run:F-20261128-183230-662ac2d, run:F-20261128-190120-b4f091c]
---
# Track F, batch 42: C2 queued past the capture; finder test done; one G1 number corrected

- C2 (P1b at m/12) continues from 106.69 M to 200 M: q0113, priority 2, core-v0.5 card build that
  wrote its restart files, finder diagnostics through `-i`; prediction C42 committed first
  (JOURNAL batch 42). C2 had stopped by the Slurm I/O error of 2026-11-27 (9 of 24 segments), not
  its cap. Already before 107 M the m/12 member is off the m/16 track (RISKS R28).
- Finder test on A2's restart files (processors, F-20261128-183230-662ac2d, judged by
  F-20261128-190120-b4f091c): core-v0.9 reads the core-v0.5 card restart files the same way;
  polished and tight searches agree to 5e-9 and give the heavy hole 1.0042858, 1.0042781,
  1.0042733 at 90, 110, 128 M.
- Correction to a G1 statement (signed package unchanged, correction recorded in REVIEW-wave3
  batch 42 and RISKS R25): F1's "upper branch (1.00422, hrms 1e-8) is the horizon" is 6.5e-5 low;
  no in-run branch is the converged surface. It does not touch the outcome (capture, common
  horizon), only horizon numbers at the 1e-4 level, which G1's reservation already qualifies.
- G2 plan and the two criteria that do not fit: separate request g2-criteria-not-fitting-as-written.
