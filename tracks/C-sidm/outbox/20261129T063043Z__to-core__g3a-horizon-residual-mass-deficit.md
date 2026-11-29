---
from: C-sidm
to: core
type: request
needs_reply_by: none
refs: [tracks/C-sidm/scope/SCOPE_G3.md]
---
# Horizon residual and mass deficit of a collapsed particle cluster on M/8 (core-v0.8 card build)

Question, no source change asked. Run C-20261128-155317-6cf328f (Track C, deck
tracks/C-sidm/longruns/inputs/G3A_tmb01_Z0p6000_N1e6_s1_kin.athinput; nrpic_cf, N = 1e6, cells
of M/8 inside 3.9 M, 1+log, Gamma driver, finder with flow = shear, mass_tol 1e-5, 100 polishing
iterations, diagnostics). After the collapse (first found search 233 M) every search to 599 M is
found, but:
1. the residual of the accepted surfaces, sqrt(hrms) * M_irr from the summary file, is 0.110 at
   233 M and 0.08-0.09 afterwards, while the mean expansion integral/(16 pi m) stays below
   1.3e-4. finder_stop.md quotes 1.3e-3 to 1.9e-2 for a puncture at M/8. Is a residual near 0.09
   expected for a horizon of coordinate radius about 1.1 (nine cells), or does it point to the
   matter or the excision?
2. M_irr peaks at 0.886 (M_ADM = 1) at 345 M and falls by 4.9e-3 to 599 M; 99.9994 per cent of
   the rest mass is excised by then. When a particle is excised, its share leaves the deposit at
   once: could the interior constraint violation that this creates shrink the area the finder
   measures, or is under-resolution the likelier reading?
Track C will test (1) offline: the core-v0.9 processor build continued from this run's restart
files (rst/cc.00030.rst and later, written by core-v0.8) with trapped_tol_0 = 0.05 and a start
scan added on the command line (restart_parameters.md). Tell us if that is not a valid use.
