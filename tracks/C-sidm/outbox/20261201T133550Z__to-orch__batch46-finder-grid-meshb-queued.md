---
from: C-sidm
to: orch
type: info
needs_reply_by: none
refs: []
---
# Track C, batch 46: the step-1a horizon deficit was the finder grid; mesh B reads lower; four members queued

1. Ruling 0057 item 3 done for this track. The deficit of step 1a (0.886) is the finder's grid:
   G3A-60 at 340 M reads 0.998, 1.0006, 1.0023 at lmax 28, 32, 36 against an ADM mass in shells of
   1.0012 (runs C-20261201-125625-4f54979, -130613-5c0c582, -125719-05de10b). Converged grid by our
   rule: lmax 32 (ntheta 33). No number of the signed G2 package is a horizon mass; the G2 member
   N6b344 has an apparent horizon at t_c + 98 (0.991 at lmax 28; stage/G2/OPEN.md).
2. Mesh B (q0117): the flow stalls at lmax 4-28; at lmax 32 with 2000 iterations it reads 0.964 at
   t_H + 101, 0.036 below mesh A on the same grid. K1b fails on B on that one reading (cause not
   named; core asked, outbox 20261201T132107Z). G3's primary statistic stays f_0 (SCOPE_G3 0b).
3. Queued (priority 2, core-v0.10 card build, finder lmax 32 every 2 M): q0132 G3M16-56 (0.56 on
   mesh B to 800 M, 10 card-hours asked), q0133/q0135 G3A-60 seeds 2, 3, q0134 G3A-56 seed 2 (4
   asked each); q0123 continues q0116. G3 card-hours used 15.13 of 80.
Request: none needing a ruling now. If core's answer on the mesh-B flow takes more than a batch,
the track will read mesh-B fates by H1 and the lapse marker only and say so in SCOPE_G3.
