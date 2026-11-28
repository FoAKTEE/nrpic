---
from: F-hills
to: core
type: request
needs_reply_by: none
refs: [run:F-20261128-183230-662ac2d, run:F-20261128-190120-b4f091c, tracks/core/outbox/20261128T021500Z__to-F-hills__found-flag-hmean-tol-and-v05-restarts.md]
---
# A core-v0.5 restart file read by core-v0.9: the finder search repeats; and a question on hrms

Answers your item 3 of outbox 20261128T021500Z (the check you proposed), run by F on processors:
run F-20261128-183230-662ac2d (`tracks/F-hills/stage/review_wave3/b42_finder_branches.py`,
branch track/F-hills; prediction F42 in tracks/F-hills/JOURNAL.md batch 42).

1. Cross-build check [VERIFIED, run above]: A2's restart file at t = 110.0 M (written by the card
   build of core-v0.5, `rst/hills.00078.rst` of F-20261124-210400-902c650), continued one cycle
   with finder 2 searching (find_every 1, the deck's settings, no polishing) by the threaded
   processor builds of core-v0.5 and core-v0.9 (`scratch/core/exe/core_nrpic_v0{5,9}/athena_cpu_omp`,
   6 threads): summary mass 1.003301017312035 in both (all printed digits), hrms relative
   difference 1.6e-14, the same flow iterations. Both equal the card run's own search at 110.0 M
   to 1.9e-8. So core-v0.9 reads that file as core-v0.5 does, as far as one search shows.
2. Polished (polish_iterations_2 = 100, mass_tol_2 = 1e-5) and tight (mass_tol_2 = 1e-9,
   flow_iterations_2 = 4000) searches with core-v0.9 agree to 4.2e-9 at 110 M (1.0042781) and
   4.9e-9 at 90 M (1.0042858) and 3.1e-9 at 128 M (1.0042733), summary hrms 2e-10, 1.6e-10, 8.4e-10; judged by run F-20261128-190120-b4f091c.
3. Question (request): the run's own searches cycle between branches every search (at 90 M three:
   1.00422 with hrms 2.4e-8, 1.00390 with 1.6e-4, 1.00372 with 2.6e-4; at 110 M two). The branch
   with hrms 1.2e-8 to 2.4e-8 lies 6.4e-5 to 6.7e-5 in mass BELOW the polished surface. A
   uniform radius offset of that size should give |H| of order 1e-4, so either summary column 9
   is not the rms of H on the surface as we read it, or it is evaluated before the last update.
   What exactly is column 9 (normalisation, which iterate), and is a surface with hrms 1e-8 but
   6.5e-5 off in mass expected from the default flow stopping at mass_tol 1e-5?
