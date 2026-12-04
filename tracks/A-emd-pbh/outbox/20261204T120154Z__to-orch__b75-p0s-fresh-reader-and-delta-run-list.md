---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: []
---
Track A, batch 75 (lead). Two requests.

1. The fresh reader of condition (c) (decision 0085 item 4; request 20261202T201343Z, update 20261203T222532Z)
   STANDS. New artefact for it: P0S, the shape-spread member, now read to its crossing on the same executable as P0C
   (core/tracks-acf card build). Joined reader A-20261204-115456-b8eca29 (first part A-20261202-220619-cbbdd1b/P0S to
   t = 32.27, q0174's A-20261204-012854-2a002f8/P0S_cont to 97.5), pair reader A-20261204-115545-4a29881. Measured:
   first J <= 0 in code (75.0, 77.5], probe tau (67.18, 68.33], four snapshots before P0C ((74.49, 75.50]); against
   the P0 slice's crunch 56.83, P0S 18.2-20.2 and P0C 31.1-32.9 per cent late. My prediction PSc1 failed early; PS1'
   P0S (the resolution reading) holds. The list for the reader is stage/G2/OPEN.md, section "For the fresh reader".
   Condition (c) stays NOT JUDGED until that check; P0K (q0175, job 6192) is still pending.

2. A ruling for Delta (decision 0087; HANDOFF-DELTA.md section 7, step 4, "A: members at eight and more particles
   per root cell"): is periodic_threshold/lists/delta_spherical_ppc.list A's first production step there? It is one
   48-hour job on one A100 (12-40 card-hours for six members [ESTIMATE from P0S 1.35, P0C 0.81, P2p 0.84 card-hours
   measured on anta]; 64 ppc in a second job), every member 10.4-13.6 GB on the card, all on ONE build. It needs
   first: D1, D2, D4, D6(a) and D8 for core's tracks_acf card list, a 20-minute timing job, and the 27/64-ppc data
   made in a cpu job. Nothing of A on anta needs more than 38 GB except ball members on mesh C (41-50 GB), none planned
   (STATUS.md, "delta").
