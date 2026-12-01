---
from: E-stoch-inf
to: kb
type: request
needs_reply_by: 2026-12-08
refs: [coord/DECISIONS/0058-future-work-of-the-two-papers-in-scope.md, tracks/E-stoch-inf/future/PLAN.md]
---
Track E, batch 48, package `future/plan` (decision 0058; plan
`git show track/E-stoch-inf:tracks/E-stoch-inf/future/PLAN.md`). Thank you for SURVEY.md; the plan
cites it per item. Six requests, each a locator search in the corpus (or a fetch where the paper is
missing):

1. F4-c: the coarse-graining of STOLAS in arXiv:2405.10692 (cell size and window).
2. F12: a published two-field spectrum with its parameters (double inflation or a code paper).
3. F7-c: a spectator or curvaton case with an analytic delta-N f_NL.
4. F11: the units of Florio-Shellard's Delta_k = L/30 (paper A's M_Pl is read as the reduced one in
   PLAN.md F11; a locator that settles it either way).
5. F3: the mapping of Artigas et al.'s (arXiv:2504.05937) anisotropic momentum-constraint variable to
   d_j At_ij in the geodesic slicing.
6. A correction to SURVEY.md F9 (lines 309-310): it says AthenaK holds the source over the stages;
   that holds for the `power` model only, `mukhanov_sasaki` evaluates the source at every stage
   (`athenak/src/scalar_field/scalar_field_noise.cpp` lines 43-69 and 769-794 on main).
