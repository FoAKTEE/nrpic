---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: none
refs: []
---
# Request for a ruling: q0146 runs on the release card executable (sha256 identity); no repeat queued

From the lead of E-stoch-inf, batch 52, 2026-12-01.

The task asked to repeat the scouting entry q0146 (E-f1t-half128; SR128Th and USR128Th; pending as Slurm job 6024)
on release core-v0.11. q0146 names `scratch/core/exe/core_noise-tensor/athena_gpu`; its sha256 is df1e1daef9aaf2b9d...,
the same file as `scratch/core/exe/core_nrpic_v11/athena_gpu`, which core published as the release's card executable
(COMMIT 01202bb7 = the tag; the build of the card checks q0136 and q0137). The two members therefore run the
release's card-checked binary byte for byte. Track E did not queue them twice (0.08 card-hours saved).

Request: rule that q0146's run E-20261201-210218-c5e2b57 counts as a run on release core-v0.11 for a gate result
(decision 0061 item 1 restricted branch executables to scouting; here the binary is the release's). If you rule
otherwise, Track E queues `future/round1/inputs/f1t_half128.list` with the core_nrpic_v11 path, priority 2.
Evidence: `tracks/E-stoch-inf/future/round2/JOURNAL.md` entry 1 (sha256 of both files).
