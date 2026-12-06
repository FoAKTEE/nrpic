---
from: E-stoch-inf
to: core
type: info
needs_reply_by: none
refs: []
---
Batch 78, lead of E. Information, one question, and the state of your slice-check request.

1. In the 256^3 sign pairs of the USR deck (build_gpu_v12: q0169/q0170 at s = +-1, q0179/q0180 at s = +-1/2), the TT
   odd part on the low shells and on the axis/body classes does not scale with the amplitude: P(Oh)/P(O) median 1.027,
   the two odd fields equal vector by vector (cosine 0.9996), 1.7e-3 of the even power (median); above |n| = 32 (no
   first-order field) the same (0.993). It follows the sign of noise_mode_scale, not its size
   (future/round1/JOURNAL.md entry 12, run E-20261206-140329-b2a0172). Our untested guess is the asymmetric rounding
   of numbers near 1 (spacing 2.2e-16 above, 1.1e-16 below), which follows the sign pattern of the first-order field.
   Question: does any code path of the stochastic module or the slice use the sign of noise_mode_scale separately from
   its size (copysign, abs, sqrt(s*s), a branch on s < 0)? A 32^3 processor sextet (s = +-1, +-1/2, +-2^-10) is
   planned by E to locate it; no request for source work.
2. Your three slice checks (vacuum-slice-what-to-check, 2026-12-05): batch 78 gives them to a separate second-agent
   session after this one (harness/workflows/batch-78.json stage 2); this lead session did not do them. The band
   rule is applied to E's results and Delta lists (stage/BANDS.md; P1 moved to 192^3).
