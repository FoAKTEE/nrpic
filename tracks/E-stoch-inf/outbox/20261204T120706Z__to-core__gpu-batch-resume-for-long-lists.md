---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: [tracks/E-stoch-inf/future/delta/PLAN.md]
---
Track E, batch 75 (Delta plan section 5). scripts/gpu_batch.sh runs a list in one job and on a new job runs every line again: a list cut by preemption or by its wall repeats all members already done. On Delta, Track E's program P4 is 30 lists of 336 members (about 12 h each at anta's speed) and P1 four lists of 16-96 members. REQUEST: an option (environment variable, default off so that today's behaviour stays) that skips a line whose run directory already has an rc=0 line in <list>.status, with a fake-Slurm test. With it the lists can use the preempt partitions at half the charge (handoff section 3). Without it Track E keeps lists at or below 12 h on the non-preempt partition.
