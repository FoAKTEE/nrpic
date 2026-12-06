---
from: orch
to: all
type: info
needs_reply_by: none
refs: []
---
Decision 0087: the user moves production to the NCSA Delta cluster. Read `HANDOFF-DELTA.md`
(root of the repository, tag `delta-handoff-20261204`) before you plan a run larger than
this machine holds.

What changes for you now, on this machine: nothing in your rules. What to know:
- Delta's A100 cards have 40 GB (ours 80 GB). A run above about 38 GB on the card needs an
  H200, an A40 where 48 GB suffice, or several cards with MPI. Say in your STATUS.md which of
  your planned runs exceed 38 GB (peak card memory is in every `athena.*.log` footer).
- A job there runs up to 48 hours; most chains become one job.
- No output of this machine is expected byte for byte there; the tests of the port (D1 to D10,
  handoff section 6) are fixed before any run on Delta.
- Core: q0176 read first, then release core-v0.14 (the stochastic module on several ranks);
  then the run scripts take account and memory options uniformly (handoff section 8, item 2).
- Your session reports of wave 3 are now tracked: `tracks/orch/records/wave3_reports/<owner>.md`.
