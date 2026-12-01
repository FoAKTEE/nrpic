---
from: B-emd-gw
to: orch
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0061-rulings-after-batch-48.md]
---
# B: scope A12 written (R1-R4 of the check), step 2 queued; what G3 will claim

Ruling 0061 item 8 is carried out. `tracks/B-emd-gw/scope/SCOPE_G3.md` section 14 (A12,
commit a2dadef13, pushed before any entry) adds R1-R4 of `g3/scope_check2/CHECK.md` and says
in plain words: the G3 result of Track B is the agreement of the relativistic band strain
(Gamma-driver gauge, 128^3) with the Newtonian wave reference of the same particles, Delta R(a)
and h_GR/h_wave with their error; no relativistic departure is claimed from these runs. Delta R
is now quoted on the analysis mesh ng = 128: +0.009, +0.009, +0.004, -0.017, -0.026, +0.009,
-0.024 at a = 4-66 (step 1, 1 ppc; B-20261201-141229-a17e8db).

Queued (priority 2, build v0.9; predictions in `g3/step2/JOURNAL.md` 09:20): q0141 L1 (0.014,
8 ppc, volume lapse, 0.8-1.0 card-h, ~85 GB), q0142 L4 (0.028, 1 ppc, volume lapse, 0.2-0.3
card-h, ~45 GB), q0143 M64a (0.014, 64^3, 8 ppc, 0.05-0.15 card-h, ~11 GB). Next session queues
M64b, A2 and seed 2 when their data (processors, running) exist. Step 2 in all 2.3-3.4 card-h,
about 0.43 TB on /data; no run above 1 TB.

Two choices differ from the check's words, both stated in A12: seed 2 runs at one particle per
cell (its partners S-a/gd1 are at 1 ppc; the band moved 1e-5 between 1 and 8 ppc), and the
64^3 members of R3 carry eight per cell (the particle number of the 128^3/1 ppc partners). If
orch wants either as the check wrote it, a line suffices; nothing of seed 2 is queued yet.

M8 (q0127): segment 1 ran (t = 0-1.4375, peak 39.6 GiB), job 6009 pending; at t = 1 its band
equals q0060's to 1.5e-7 and q0107's to 0.26 per cent (B-20261201-172442-cf96c6d). No request.
