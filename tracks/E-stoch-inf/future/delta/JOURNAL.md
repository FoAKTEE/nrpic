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
- Outcome (run E-20261204-120007-b8af249, 7 members, processors): HOLDS. rc 0 for all seven, "Terminating on cycle
  limit"; every t = 0 dump has the 17 names in order; each log names the member asked for (`time`: "the cell's own
  number of e-folds and Khat", `pi`: "goes into Pi", k: the J_H/cK report line) and, for two draws, "two independent
  draws per pair ... second draw on degree of freedom + 256 of stream 3"; t = 0 dumps: k = time = pi to the byte
  within each ensemble (sha256 1bc5fe9d... one draw, d1c7d147... two draws), one draw differs from two. So the
  combination parses and starts on release core-v0.13; nothing beyond two cycles at 32^3 is tested by this.
  Seen, not judged: the t = 0 report line's rms J_H is 3.33e-10 with one draw and 2.60e-10 with two (one seed; J_H
  is a second-order source with odd-derivative products in it, the class DRAWS.md says can depend on the ensemble);
  the s = -1 member repeats the s = +1 numbers to 1e-8 (second order is even in s).

## entry-2 (2026-12-04 12:10 UTC, lead of E, batch 75): predictions for the Delta sets of programs P1 and P4 (nothing run)

Written before any of these members exists; each set is read by the scripts PLAN.md names. Numbers quoted from
earlier runs carry their run ids or locators; the rest is [JUDGEMENT].
- P1-128 (192 members, 128^3, 16 seeds x 2 signs x one/two draws x k/time/pi):
  (a) F1 in GR at 128^3: with one draw the box mean of the momentum constraint <M_x> (con.hst column 22, con_signed)
      is nonzero at t = 2.65 in every seed and equals 8 pi <Pi d_x phi> within 1 per cent (32^3: 0.3 per cent,
      stage/DRAWS.md row 6; the second agent 0.02-0.4 per cent); with two draws its seed mean is within 3 s.e. of
      zero. Refuted if the one-draw seed mean is within 3 s.e. of zero or the ratio to 8 pi <Pi d_x phi> is off by
      more than 5 per cent.
  (b) F2 at 128^3: the change of the local coefficient a_zeta between kick members keeps the ordering and sign seen
      at 32^3 (time against k: 3.7e-4 of itself apart, cluster plan section 2 row F2 and decisions 0075, 0076) and
      each paired difference lies within a factor 3 of its 32^3 value. Refuted by a change of sign or a factor above
      10 [JUDGEMENT: the band grows from |n| <= 8 to |n| <= 32, which can move second-order coefficients].
  (c) Parity-even one-point moments (var zeta, skewness, the tail fractions of zeta) agree between one and two draws
      within 2.5 paired standard errors over 16 seeds (the 32^3 deviation of 2.2 derived s.e., DRAWS.md row 2, read
      as a fluctuation). Refuted above 3.5 s.e. in the variance.
  (d) The even TT part of a sign pair (pair256.py) is the same for k, time and pi to 1e-4 relative per shell with
      |n|^2 <= 64 (the kick members differ in a second-order scalar f, which enters the even TT part only at fourth
      order) [JUDGEMENT]. Refuted above 1e-2.
- P1-256 (32 members): (e) the k-time difference of a_zeta at 256^3 equals that at 128^3 within a factor 2 in each
  ensemble; refuted outside a factor 4. (f) peak card memory per member 19.2-21 GB (19243 MiB measured for the
  16-variable lean deck, E-20261203-230847-1d537e6, plus the consistent kick's Fourier arrays) and below 38 GB;
  refuted above 30 GB.
- P4 (10080 boxes): (g) the eight (T) items of G3 hold against one-patch delta N of the same band with the error bars
  shrunk by about sqrt(10080/288) = 5.9; the null bound on what the full evolution adds falls from 13 per cent of the
  delta-N skewness (note abstract; G3) to about 2-3 per cent. Refuted if any (T) item deviates by more than 3
  combined standard errors (a detection; then the statement changes from a null bound to a measured difference).
  (h) cost: 0.033-0.038 card-hours a member on an A100 (G3: 125.7 s a run, job 5340, g3/JOURNAL.md C6-1/G3P-1);
  refuted above 0.08 on Delta's A100 (it would then be its card, not the deck).
- Outcome of the list check (run E-20261204-120301-f804cc1): 10304 lines written (192 + 32 + 10080), every deck and
  mode-file path exists for this clone's root; the P4 deck starts (rc 0) and its t = 0 dump holds phi Pi chi K alpha.

## entry-3 (2026-12-04 12:12 UTC, lead of E, batch 75): prediction of the memory fit (before mem_fit.py runs)

Peak card memory from the athena.log footers of four meshes of the USR deck on anta's A100 80 GB (128^3 G3 baseline
E-20261126-002413-65295f3 b000; 160^3 E-20261202-132526-884d9fe x160_m1; 192^3 E-20261202-133728-43736bf x192_m0;
256^3 E-20261203-230847-1d537e6 USR256P), fitted as a + b N^3. Prediction: residuals below 3 per cent; b between 1000
and 1300 bytes a cell (about 125-160 doubles: Z4c, the scalar field, RK4 registers and ghost zones); the 512^3 member
then needs 135-170 GiB, more than the H200's 141 GB less a margin and far more than the cluster plan's 64 GB
estimate (60 variables), and the largest box on one Delta A100 of 40 GB is about 320^3. Refuted if the residuals
exceed 10 per cent or b lies outside 600-2000 bytes a cell.
- Outcome (run E-20261204-120352-9b9e4da, `fig_mem_fit.png` looked at: four points on the curve, the 512^3 cross above
  the H200 line): HOLDS. M = 1057 MiB + 1139 bytes a cell (142 doubles), residuals -2.4, +0.2, +1.2, -0.2 per cent;
  predicted 320^3 35.8 GiB, 384^3 61.1 GiB, 512^3 143.4 GiB, 1024^3 1140 GiB; largest mesh with a 5 per cent margin:
  325^3 (A100 40 GB), 346^3 (A40), 500^3 (H200), 421^3 (anta's A100 80 GB). The cluster plan's 64 GB at 512^3 is low
  by a factor of about 2.3.
