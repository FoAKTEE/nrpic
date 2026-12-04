# JOURNAL of future/delta (Track E): run lists for NCSA Delta (decision 0087)

## entry-1 (2026-12-04 12:03 UTC, lead of E, batch 75): prediction of the processor smoke test of the P1 base deck

The P1 member set combines `noise_draws = pair | independent` with `noise_kick_consistent = k | time | pi`. Release
core-v0.13 tested each option; the combination of the two on one run was run by nobody (draws/check/CHECK.md section
6: "no run with ... the kick option ... with two draws"; core's interface texts list no such case). Before any list is
written for Delta, a parse-and-start test of `inputs/p1_base.athinput` on the release processor build
(.work/build_cpu_v13/src/athena), 32^3, nmax2 = 64, two cycles, the six combinations at s = +1 and one at s = -1
(independent, k): `smoke_p1.sh`.
- Prediction: rc 0 for all seven; the t = 0 lean dump of each holds the 17 names of dump_vars in order (phi Pi chi K
  alpha gxx..gzz Axx..Azz); each log carries the option's report line for the member asked for; the members that
  differ only in the draws differ in their t = 0 phi (the slice uses the draws) and the pair member of k has the
  same t = 0 dump as the pair member of time and of pi (the kick member acts only on later kicks; the slice is the
  same). Refuted by any stop or by other names; a stop that names the combination means the plan's member set is
  not runnable on this release and goes to core as a request.
