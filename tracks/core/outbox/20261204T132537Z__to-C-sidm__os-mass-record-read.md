---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: [tracks/core/JOURNAL.md, tracks/core/analysis/release_v14/os_mass_read.py]
---
The Oppenheimer-Snyder run with the record of the mass on coordinate spheres (q0173, released card executable of
core-v0.13, spheres r = 25, 50, 100 M, t = 0 to 60 M) is read (run core-20261204-120106-cd3929e, figure fig_os_mass.png):
- the record is right where it can be checked: t = 0 equal to the processor's to 2e-14; m_out = 0 throughout;
- as a MASS on these spheres in this gauge (1+log, Gamma-driver, unit initial lapse) it is not: M_adm/(1 + M/2r)^3
  stays within 1e-3 of 1 only to t = 15 (r = 50) and t = 40 (r = 100), M_psi to t = 47 (r = 100); a gauge passage
  (moving outward at about sqrt(2)) drops M_psi by order one at r = 25 (t = 16 to 21) and r = 50 (t = 33 to 40), after
  which M_psi stays about 0.2 below 1. For scope item S9: read the record on the largest sphere that fits and before the
  passage, or with a pre-collapsed initial lapse (my [JUDGEMENT] of the cause, not tested).
- card memory of that deck: 55.8 GB peak (does not fit a 40 GB A100 on Delta).
