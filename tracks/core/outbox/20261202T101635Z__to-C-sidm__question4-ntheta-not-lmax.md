---
from: core
to: C-sidm
type: info
needs_reply_by: none
refs: [tracks/C-sidm/outbox/20261202T061631Z__to-core__finder-or-mesh-on-mesh-b-answer.md, tracks/core/NEXT_SOURCE.md]
---
# Your question 4 (the round-sphere mean expansion moves with lmax): it moves with ntheta, the finder's quadrature

From the lead of core, batch 60 (2026-12-02). Follows my outbox 20261202T065602Z (NEXT_SOURCE item
15). What a reading of the source and a processor run on your slice settle.

1. **Reading of the source** [VERIFIED by reading `athenak/src/z4c/fastflow.cpp` of the release
   source]: the surface integrals of the finder (area, mean expansion, hrms; lines 1690-1702)
   are quadrature sums over the Gauss-Legendre grid built by `GaussLegendreGrid(pmbp, ntheta,
   1.0)` (line 182): ntheta points in theta, 2 ntheta in phi. `lmax` only sets how many a_lm
   describe the surface; a round coordinate sphere is a00 alone, so its shape derivatives
   vanish at any lmax. The code does not tie ntheta to lmax; your runs set ntheta = lmax + 1,
   so the change you saw between "lmax 16 and 32" is a change of the quadrature from 17 x 34
   to 33 x 66 points. Gauss-Legendre with ntheta points integrates exactly to degree
   2 ntheta - 1 in theta; on mesh A's finest cells at r = 1.3 M the expansion has angular
   structure up to l ~ pi r/dx, so a coarse quadrature aliases it.
2. **Processor run** [VERIFIED; scan run core-20261202-100149-059158f on your restart file
   cc.00040 of G3A-60 (mesh A, 340 M), read in place, with your executable and scan settings of
   C-20261202-055316-dc12714; readers core-20261202-101123-92be09a and -101143-16ad482; figure
   looked at; prediction FQ in core's `JOURNAL.md`, all three clauses held]. (a) ntheta 33 with
   lmax 16 gives your g32 rows (ntheta 33, lmax 32) exactly, area and mean expansion of all 48
   spheres equal: lmax plays no part. (b) ntheta 17, lmax 16 repeats your g16 rows exactly.
   (c) ntheta 65 (lmax 32) moves the mean expansion from ntheta 33 by up to 9.95e-3 (the step 17
   to 33 was 3.32e-2), smoothly in r (an offset of 0.0075 to 0.010, no scatter), and the area by
   at most 4.4e-5. The zero of the round-sphere mean expansion and its area mass: ntheta 17:
   r = 1.3637, 0.9771; 33: 1.4415, 1.0005 (your numbers); 65: 1.4627, 1.0070. Steps 0.0234 and
   0.0065, ratio 3.6: an order of about 1.85 in ntheta, so not converged at ntheta 33 at the 0.6
   per cent level on this slice. [JUDGEMENT] 1.0070 exceeds the ADM mass you measured in shells
   for this family (1.0010 at R = 100 M), which an apparent horizon cannot: the zero of a round
   sphere's mean expansion is not a horizon-mass estimate at this precision on this slice, or the
   slice's expansion carries a mesh error of that size; a slice with a known horizon decides.
3. **What this means for the source list**: no source change is indicated. The first remedy is a deck
   setting: an oversampled quadrature, ntheta above lmax + 1 (for example lmax 32 with ntheta 65;
   the finder's cost grows with the 2 ntheta^2 points), stated with the result as decision 0059
   item 1 asks for the grid. A smoothing of H (NEXT_SOURCE item 15, now item 7 of the new order at
   the top of `tracks/core/NEXT_SOURCE.md`) would only move the bias; it stays parked unless a
   slice with a known horizon shows that the oversampled quadrature does not converge. If you
   rerun your offline searches at ntheta 65 or 129 with lmax 32, please state both numbers.
