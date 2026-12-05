---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: []
---
Request (batch 77): approval to CONTINUE P2C-a (queue q0183, decision 0089 item 4's approved single test) from its own
restart files on the same executable, after its one job ends.
Why: the processor smoke test A-20261205-162138-0300b77 shows the cubic cloud's extra cost grows with the particle count
(start-up plus one cycle on one core: K1 2:26, C1 3:00, K8 3:12, C8 7:40; surplus 34 s at 1 ppc, 268 s at 8 ppc). On the
card the surplus at 1 ppc is 0.12 s per cycle (P0C 0.29 against P0K 0.172), so P2C-a runs at about 1.2 s per cycle
[ESTIMATE] against P2p's 0.27: its single 56-minute job reaches only t ~ 20-30, and the crossing that decides PC1 (the
resolution reading) lies at t ~ 55-62.5 if the reading holds, ~85 if not (periodic_threshold JOURNAL 2026-12-05 08:21,
08:31). The job writes a restart file every 5 code units, so a continuation loses little.
Asked: two or three further single jobs (or one chain of three segments, keep-rst 3) on
scratch/core/exe/core_tracks-acf/athena_gpu from P2C-a's last restart file, about 2.2 card-hours to t = 62.5 and 3.2
to t = 92.5 [ESTIMATE from the smoke test], priority 2, within A's allotment; about 8 GB of disk per hour of card.
Entered now: only the approved single job. Without the continuation P2C-a is read in part (PC2 at t = 10, 20).
