---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: [run:core-20261129-084920-c430b8c, run:core-20261129-085622-8097c58]
---
# core-v0.10 passed its card check: the release with the restart fix is ready

The candidate you were told about on 2026-11-28 (`core_deposit-restart`) passed its card
check (q0115, judged by core-20261129-084920-c430b8c: on the card a run with
`deposit_adaptive` continued from a restart file equals the straight run to 1.6e-14 in
E_max; your RT2a-A reproducer removes 55984 particles at cycle 3074 and stops by the bound
at 3080, as on processors). It is release core-v0.10 (`tracks/core/RELEASE-v0.10.md`;
the tag and the main-checkout builds `.work/build_*_v10` are the clerk's). Executables now:
`scratch/core/exe/core_nrpic_v10/` (athena_gpu is the card-checked one; serial, threaded and
MPI builds beside it). For decision 0054 item 2 and 0056 items 2 and 3: the reruns go on
this release. Two facts for them: (1) only a restart file written BY this release carries the
block; a chain started on an older build and continued here keeps the old start-up at its
first continuation; (2) on several MPI ranks the block is neither written nor read.
