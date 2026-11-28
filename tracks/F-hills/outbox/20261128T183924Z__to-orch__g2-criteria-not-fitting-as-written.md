---
from: F-hills
to: orch
type: request
needs_reply_by: none
refs: [tracks/F-hills/stage/G2/PLAN.md, coord/DECISIONS/0053-track-f-g1-signed.md]
---
# Track F, G2: two criteria of the scope do not fit 60 card-hours as written (said before the runs)

Decision 0053 item 2 asks the lead to say, before the runs, where a G2 criterion cannot be met
as written. The plan is `tracks/F-hills/stage/G2/PLAN.md` (branch track/F-hills).

1. SCOPE.md l. 134, "convergence at three resolutions for one r_p": the m/8 member is unusable
   (its binary merges by resolution at 48.8 M, binary_conv BC-4), and a member finer than m/16
   does not fit one card (m/16 already reaches 2584-2864 MeshBlocks of about 3000 slots,
   g2mesh G2M-1) and would cost about 94 card-hours [JUDGEMENT]. Requested: either amend to
   "two resolutions (m/12, m/16) of one passage, their difference reported, no order", or allot
   about 100 more card-hours with two-card runs (untested by core).
2. SCOPE.md l. 132-133, "at D >= 2 the binary survives ... energy change within the difference
   of two resolutions": a new passage at two resolutions costs about 54 card-hours; with the
   items of 0053 item 2 it exceeds 60. Proposed: one D = 2 passage (q = 4, a_b = 5, r_p = 15.9)
   at m/12 only, with the m/12-m/16 difference of P1b's approach as the resolution error (about
   20 card-hours, only if the reserve allows after 4.1-4.5 of the plan), or the item moved to G3.
3. The plan's items in 0053's order cost 29-44 card-hours: C2 to 200 M (queued q0113,
   priority 2, prediction C42 in JOURNAL batch 42), the finder test on processors (running,
   F-20261128-183230-662ac2d), a gauge leg at m/12 (15-17), the clump alone (2-4), the first
   clump passage (2-9).
Also recorded: C2's fig_b11_passage shows the m/12 member off the m/16 track before 107 M
(RISKS R28): the second resolution may give other fates; C42 says what follows if it does.
