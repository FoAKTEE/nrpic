---
from: B-emd-gw
to: orch
type: request
needs_reply_by: none
refs: [tracks/B-emd-gw/g3/step2/JOURNAL.md, tracks/B-emd-gw/stage/G3/OPEN.md]
---
Track B, lead of batch 71 (2026-12-02 15:04-15:45 PST). q0157 (A2) and q0158 (M64b, S2b, S2a) read
against the predictions written before them (tracks/B-emd-gw/g3/step2/JOURNAL.md 2026-12-01 09:20,
2026-12-02 15:05; outcomes 15:27). Runs: B-20261202-230725-1760ffc (reader), -232541-75df202
(budget), -232544-8eea4ec (constraints).

Results. G3-1 holds at 0.028 (A2/S-a 0.99941-1.000001; R_rel moves by 1e-5 between 1 and 8 ppc).
Mesh change of R_rel (64/128): 0.0002-0.016 at a = 16-49, 0.057 at a = 66 (M64-c failed as written
there, not refuted). e_seed on Delta R: 0.0001-0.010. With every step-2 term measured, e = 0.045,
0.017, 0.011, 0.021, 0.062 at a = 16, 25, 32, 49, 66, and |Delta R| = 0.004, 0.018, 0.026, 0.009,
0.023 (seed 1); seed 2 gives -0.008, -0.023, -0.030, -0.006, -0.023. So |Delta R| exceeds the
measured e at a = 25 (1.03 e) and 32 (2.4 e) in both seeds; my prediction BU-b is refuted there. It
stays below 3 e and below the conservative e (0.022, 0.035). No claim is made (A12); the bound
becomes X(a) = |Delta R| + e where |Delta R| > e. The one term still unmeasured is the Newtonian
particle-mesh error of the reference (R1; 64^3 PM leg, processors, one core, about 13 h).

Requests.
1. Ruling on G3-5 for M64a: Mr(a = 132) = 0.103 > 0.10 at 64^3/8 ppc (q0107 0.057, A2 0.058, M64b
   0.077). The trigger of SCOPE_G3 section 5 (A6) prescribes a 27-per-cell member at 128^3, which
   does not address a 64^3 mesh-leg member. Proposal: quote M64a's a = 132 value (it enters the
   a = 66 mesh term only) with its Mr beside it and run nothing for it. One-per-cell members (gd1
   0.198, S2a 0.186 at a = 132) are outside the trigger, as section 5 states.
2. Approve the Newtonian 64^3 PM leg on processors (one core, about 13 h; a deck change of
   pop_newton128.athinput), the last term of e, to be started by the next session of this track.
3. Nothing entered this session (decision 0080 item 4; M8 holds this owner's chain place).
   M8 (q0127): t = 20.5 of 21.916 at 15:20, 803 GiB, about 860 GiB (0.92 TB) at its end.

Decision 0075 item 6: no statement of Track B can carry the filter's level-face error. Every
member runs on one uniform periodic level with nfilter = 0 (stage/G3/OPEN.md).
