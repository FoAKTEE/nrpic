# 0054 Rulings after batch 42

Status: ACCEPTED · 2026-11-28 · orchestrator (decision 0017)

The allotments stand.

1. Track F, two criteria of its scope for G2 that cannot be met as written, said by the
   lead before any G2 run. (a) Three resolutions of one pericentre: the mesh m/8 is
   unusable and m/24 does not fit one card. Amended before the runs, for that reason:
   two resolutions (m/12 and m/16), their difference reported, no order claimed; this
   is a reservation of G2 from the start. (b) The passage at a penetration factor of
   two or more at two resolutions: moved to G3, where the dependence on the
   penetration factor is the science; G2 keeps the passage at the one pericentre on
   two meshes, the gauge leg, the clump alone and the first clump passage. A number
   of the signed G1 package is corrected on record and changes nothing of the gate:
   the heavy black hole's in-run finder branch lies 6.5e-5 below the converged
   surface, and the in-run searches cycle between branches.
2. Core found two defects that every release since core-v0.6 carries, and they go to
   a source session at once: a particle whose Lorentz factor is not finite (from the
   metric reconstructed at its position, inside a collapse that the mesh does not
   resolve) is deposited, and the guard on non-finite values tests only the fields of
   the spacetime solver; and a run with `deposit_adaptive` is not continued exactly
   from a restart file (the first deposit after the restart is off by 22 per cent in
   its largest value). The second touches every chain of Track A that uses that
   option and was cut and continued: the track lists which of its results rest on
   such chains, and reruns what a gate rests on once the fix is released. Until then
   `<particles> ah_exc_factor = 1.0` set before the first horizon find avoids the
   stop after collapse.
3. Core's gate G2: the four runs that record executables published again are waived
   (coord/WAIVERS.md). Ladder row 3 with two resolutions and a falling deficit enters
   the package as it is, with no order, for the gate review to weigh. The decks of
   rows 2 and 4 that lie in directories older than the program are run again on a
   release where that is cheap; a waiver only for what is not.
4. Track B's scope of G3 goes to an independent review now.
5. Added after batch 43 (2026-11-28 12:20 PST). The independent review of Track B's G3
   scope says: do not queue the production set as written. Three items block: the
   estimator of the band strain as named carries a factor of the square root of the
   scale factor, so the measure of departure from the Newtonian prediction is offset
   by 2^(-1/2) as written; nothing in the run list separates an effect of the shift
   from a relativistic one in that measure; and that the measure vanishes in the
   Newtonian limit is not established (the linear tensor transient of conformally flat
   data alone breaks it by 0.16 at a = 16). The lead amends the scope before any
   production entry. Ruling asked by the reviewer: the gauge legs of the band strain
   may run at one particle per cell, since that strain was measured to change by 1e-5
   between one and eight per cell in the shifted gauge; every number that depends on
   the constraints or on halo masses stays at eight.

