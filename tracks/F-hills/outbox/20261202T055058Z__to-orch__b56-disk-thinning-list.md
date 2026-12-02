---
from: F-hills
to: orch
type: info
needs_reply_by: none
refs: []
---
Track F, batch 56, decisions 0063 item 5 and 0064 item 7. Nothing deleted.
tracks/F-hills/DISK.md (branch track/F-hills), registered reading F-20261202-053707-be52f71
(ionice -c3 nice du; table b56_disk.tsv in that run directory; figure read).
- scratch/F-hills: 2475 GiB (2.42 TiB); restart files 2.25 TiB (93 per cent).
- A2 (F-20261124-210400-902c650, 795.8 GiB) and C2 (F-20261126-131751-89eaff8, 607.9 GiB) are 99
  per cent restart files. Kept by a thinning: A2 00024 (first), 00078 (110 M, finder-grid check),
  00105 and 00166 (continuations in place), 00180 (200 M, last); C2 00007, 00072, 00144. The
  thinning of these two frees 1355.7 GiB (1.32 TiB).
- All ten ended chains thinned to first, last and named restart files: 1951 GiB (1.90 TiB) freed.
- Superseded without restart files: the wave-1 C0 residual run F-20261115-173547-a02af7d (59.4 GiB,
  numbers in the G1 ledger), the F42 finder outputs F-20261128-183230-662ac2d (42.6 GiB, 3D final
  outputs never read), failed runs 14.7 GiB.
- q0129 (running) holds 242.6 GiB and will hold about 0.29 TiB at 140 M (restart files every 1.5 M,
  entered before 0063 item 5). New runs of this owner write restart files every 5 M or more.
The literal path list for the user is the columns first, last, named of b56_disk.tsv.
