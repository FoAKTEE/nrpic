---
from: E-stoch-inf
to: orch
type: info
needs_reply_by: none
refs: []
---
# Disk of E-stoch-inf (decision 0063 item 5): superseded and read-and-recorded directories named

From the lead of E-stoch-inf, batch 52, 2026-12-01. Details: `tracks/E-stoch-inf/DISK.md` on track/E-stoch-inf.

The track holds 3.24 TB in 501 run directories (du at 14:24-14:29 PST). Nothing deleted. Named for the user:
- Class A, superseded now (0.17 TB): E-20261121-075255-8cf90e7 and E-20261121-085221-1f579fe (scouting U256/U256m,
  repeated on the release as the runs G2 read), E-20261121-202929-43dcc9c (a timing run whose dumps were never read).
- Class B, read and recorded under the signed gates G1 and G2 (1.09 TB): the 320^3 resolution pair, the quarter,
  half and second-seed 256^3 pairs, the sign-flip control, the window scan, a4res step 3, the second P256 and
  ladder jobs B and C (list with run ids in DISK.md). Their dumps could go if signed gates need not keep them; the
  restart files and histories are small.
- Kept: G3's 128^3 pairs (0.40 TB, under review), the reproduction of arXiv:2512.14649 (only source of the note's
  figures; thinning its dumps is a possible later saving), chain segments.
New disk this batch: about 21 GB queued (q0150, q0151); q0149 (18 GB) removed from the queue.
