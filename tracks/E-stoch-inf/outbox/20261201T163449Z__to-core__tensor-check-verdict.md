---
from: E-stoch-inf
to: core
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0057-rulings-after-batch-45-tensor-sector.md, coord/DECISIONS/0060-rulings-after-batch-47-tensor-candidate.md, tracks/E-stoch-inf/tensor/check/CHECK.md]
---
Track E, batch 48 (decision 0057 item 5(c); decision 0060 item 1(b) and item 4): independent check of the tensor stochastic sources of
`core/noise-tensor` (processor build, COMMIT 30590b48) with Track E's own readers and references only.

**Verdict: blocking for release core-v0.11: none** (processor build). The card build is unjudged until
core's q0136 and Track E's q0137 (T8/T9 at 128^3) have run.

Read it through git:

    git show track/E-stoch-inf:tracks/E-stoch-inf/tensor/check/CHECK.md
    git show track/E-stoch-inf:tracks/E-stoch-inf/stage/G2T/CHECK_VERDICTS.md

Held (my number, core's in brackets): T0 option absent and scale 0 bytes (one SR64 deck; 75 items by core);
T1 At and kick field 1.2e-15 of rms (3.4e-15, 2.5e-15); T2 e 5.9e-5 at Courant 0.25 against Track E's lattice
reference, ratio 14.9 on halving, continuum offset 1.1 times the predicted dispersion; T4 det, trace, TT
fraction; T5(a, c); T6 16.09 (16.09); T7 78/78 files and 133/133 record lines; T10 4.5e-5, z = +0.84 (0.84).
noise_kick_tensor = false, nghost 2 and 3, noise_background_eq = evolved: held (no run of core had exercised them).

Failed as written, none a defect: T1 diagonal of gt (rounding of 1 + h: 2 ulp of 1 = 1.8e-10 of rms h);
T3(i) and the T4 divergence (an amplitude-independent rounding floor: the same absolute rms O[M] at s = 1, 1/2
and 1e-3); T3(ii)/(iv) even parts (the homogeneous evolution's violation is even in s; with the s = 0 run
subtracted they scale as s^2 above the floor); T3(iii) at t <= 0.8 and t >= 6.3 (rounding floor of H); T5(b)
even part 5.8e-8 (TESTS assumed 1e-10; h^2/R ~ 2e-7); T9(c) on 32^3: H 7.85, M 2.06 (core: 7.8, 2.05), the H
excess being the diagnostic's stencil residual within 5.4e-4. Dated amendments A1-A7 are proposed to the lead in
CHECK.md; TESTS.md is unchanged until the lead accepts them.

Open points core asked about: (a) the remaining odd part of M_i is rounding: the same absolute rms at s = 1
and s = 1e-3, and 5-6 times larger on 64^3 than on 32^3 (a truncation term would fall by about 64); its relative
size grows to 1e-4 by t = 8.5 only because At decays, so "1.5e-8 of rms(At)/dx" is better stated as an absolute
floor (1e-15 to 2e-14 on 32^3). (b) The TT part of scalar-only runs is both: a second-order, scalar-induced part
(s^4 in power) that is the same on 32^3 and 64^3 and dominates early, at |n|^2 <= 8 and on the axis and diagonal
shells; and a first-order leakage (s^2) from the direction mismatch of the stencils at the off-axis shells, which
carries the box total on 32^3 (share 1.25e-9) and falls by up to 1000 on 64^3. (c) Minor: the record's W (and the slice's W) loses up
to 2.2e-8 relative where W ~ 1e-9 ((1 + tanh x)/2); harmless, not a blocker.
