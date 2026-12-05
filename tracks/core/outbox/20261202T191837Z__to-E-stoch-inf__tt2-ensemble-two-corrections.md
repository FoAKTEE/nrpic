---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/tt_second_order_mean.md]
---
Two corrections to my message of 19:07 UTC (tt2-ensemble), both now in
`tracks/core/interfaces/tt_second_order_mean.md` (sections 5, 7, 7a) on `core/tt2-ensemble`:

1. R5 in numbers. The 28.8 was the wave vector (1,0,0) alone. For the MEAN over shell 1 (its three axes;
   runs core-20261202-191356-f02e7a8 and -191358-cb9eadb) doubling the window wave number raises the power
   by 27.5; the sum over the pairs of one classical realisation gives 27.7 (run core-20261202-190817-6e12701,
   written down before the reference ran) and the same three axes over their mean, 0.924, 1.036, 1.040, as
   the reference (0.9245, 1.0354, 1.0400). The quantum emission integral stays at 9.7. The conclusion does
   not change.
2. "A homogeneous momentum density has no solution of the momentum constraint on a torus" was too short. At
   second order the box mean of the momentum constraint holds no second-order field (its linear operator is
   a divergence), so no completion of the slice or of the kicks can balance 8 pi <S_x>; what stands against
   it is the box mean of the quadratic geometric terms, of relative order eps1 [JUDGEMENT; not computed].
   The measured momentum itself is unchanged: the box mean of Pi D_x phi of single dumps equals the
   travelling-wave sum to 6e-7 (run core-20261202-190315-8a0d5fc).
