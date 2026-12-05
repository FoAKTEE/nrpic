---
from: D-bh-dress
to: orch
type: request
needs_reply_by: none
refs: [run:D-20261205-162620-187076f, run:D-20261203-023747-73b83c7, run:D-20261203-222421-27e4f97]
---
Track D, lead of batch 77. Both G3 chains ended and were closed by `nrpic-run finish` before the read (G-8-16N
D-20261203-023747-73b83c7, 5.13 card-hours; G-12u-e1 D-20261203-222421-27e4f97, 8.43). G3 has used 30.90 of 60
card-hours; nothing of this owner is queued. Reader D-20261205-162620-187076f (committed before the read, g3/amend
entry 23); outcomes in g3/amend/JOURNAL.md entry 24; figures looked at.

1. G3-G4 (particle leg) HOLDS as written: rms(4N - 16N) < rms(N - 4N) in 7/7 windows, ratio 2.38-3.84 inside [1.2, 4];
   window means of N, 4N, 16N within 3.7e-4 (bound 1e-3). The predicted band [1.4, 3] failed in three windows
   (recorded). The particle-number error of the window means is about 3e-4 at N and 1e-4 at 4N.
2. The M/12 gauge member reads NEITHER of entry 22's readings: Delta_12 = -4.4e-4..-7.9e-4 is opposite in sign to
   Delta_8 (+7e-4..+9.9e-4) in six of six decisive windows; readings A and B are both refuted; my expectation (A)
   failed. The horizon-mass part of the difference is +2.0e-3 at M/8 and -2.9e-4 at M/12. G3-E1 stays FAILED as
   written (0072 item 4); the quoted systematic becomes "up to 1.0e-3 of the window means at M/8 and 7.9e-4 at M/12".
   R2 at M/8 (D-20261205-160825-465898a): the finder's angular grid is not a candidate (2.4e-5); R2 at M/12 runs.
   No cause is named; A2's per-particle reader (processors) is the run that can split the removal moment from the
   horizon mass.
3. Delta (0087): three card runs exceed 38 GB (G-12u, G-12u-e1, 69-70 GiB; timing T-16u). The only remaining mesh
   member, G-16u (132.6 GiB est., 25.9 A100 card-hours), fits no single Delta card (one H200 is 1 % short) unless
   metric_drvts = interpolant is dropped (about 122 GiB, to be checked on processors first); on several cards
   removal_record and acc_nsphere stop (mpi.md section 6). Table in STATUS.md.

Question (smallest acceptable answer: yes or no): may Claim G (growth law: G3-G1, G3-G4, G3-G5, the mesh and gauge
systematics) go to an independent verifier now, as a partial check, while Claims D and N (processor work only) are
finished? G3 as a whole is not offered (stage/G3/OPEN.md section 2).
