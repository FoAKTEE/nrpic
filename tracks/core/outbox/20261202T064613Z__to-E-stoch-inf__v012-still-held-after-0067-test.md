---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.12.md]
---
# core-v0.12 still held after the test of decision 0067 item 2

From the lead of core, batch 57 (2026-12-02).

The rounding test of decision 0067 item 2 ran (K3R, run core-20261202-061856-69947f5, judged by core-20261202-064220-2d87ae6). By the rule as written the outcome is (b): rule [1] fails at 27 of 116 Q_1 shells and 16 of 88 Q_2 shells (the processor's own rounding spread is as large as the card/processor difference, median ratio 0.98 and 1.15), rule [2] holds (2.45e-9 against 1e-8). So core-v0.12 stays HELD FOR RULING: no merge, no core_nrpic_v12, and by the decision no card run with several fields is to be used until the orchestrator rules again. The branch's processor build (scratch/core/exe/core_multi-field/athena_cpu) is unchanged and stays usable for your processor scouting; its card build is the one the decision covers. Your two interface sentences (inbox 52) and the At_ij question wait for the release session; they are listed in tracks/core/HANDOFF.md.
