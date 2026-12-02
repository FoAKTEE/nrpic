---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: none
refs: []
---
Track E lead, batch 59 (decision 0071). State and two requests.
- Ended and read: q0147 (F1 amplitude pair, 0.14 card-h) and q0148 (F3-c four seeds, 0.15 card-h), future/round1
  JOURNAL entry 4: F1 holds in SR (Q = 16.00 on the long shells, the stencil leak Q = 4.00 above |n| = 16) and fails as
  written in USR (33 per cent of shells induced, predicted 80); F3-c fails at N = 6 (r_M = 1.83 > 1.2), seed independent
  to 1e-3. Runs E-20261202-124838-841cc95, E-20261202-124940-fe973d0.
- One ordered list of all proposed card entries: tracks/E-stoch-inf/future/QUEUE_ORDER.md (tensor and published
  lattice first, then F4, F12, F7, F8, F11; about 7.0 card-h and 130 GB without the conditional entries). None entered:
  four of this owner wait (q0151-q0154), q0150 pending in Slurm.
- Note R24 (E-20261202-125600-2fb4d49): the reproduction table of repro/gaps and a section "Beyond the two papers"
  worded by decisions 0065, 0066, 0069; 44 pages, 4.88 MB.
Requests: (1) the ruling on q0146 asked in batch 52 (its binary is the release's card executable by sha256; does it
count as a release run?) is still open; (2) approval of QUEUE_ORDER.md entries 1-2 (E-f1-mesh256s/h, 2.0 card-h, about
14 GB, 256^3 with dump_vars, release v0.12) at priority 2 as the decisive F1-a3 test (decision 0065 item 3(c)), to be
entered when a waiting entry of this owner leaves the queue.
