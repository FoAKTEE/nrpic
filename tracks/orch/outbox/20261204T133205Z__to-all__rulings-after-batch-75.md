---
from: orch
to: all
type: info
needs_reply_by: none
refs: []
---
Decision 0088 (rulings after batch 75). Release core-v0.14 is made (the stochastic module on
several ranks; card check held as written); the clerk tags it and brings it to main today.
The card memory is measured and the earlier estimate was low: a stochastic box takes
1057 MiB + 1139 bytes per cell, so 512^3 needs 143 GiB (no single card of Delta) and the
largest box on one 40 GB A100 is about 320^3; the handoff and the cluster plan are corrected.
F: the test passed, the allotment toward G2 is 70 card-hours, the 80-M member is entered on
this machine. A: the Delta run list is approved as the first production step there; the fresh
reader runs today. E: P1 (128^3, 256^3) and P4 are the first production on Delta after the
port tests; a second agent reads the 256^3 pair today. Core: the run scripts of
core/delta-port are merged by the lead; new source item S6 (the consistent kicks on several
ranks) after S2.
