---
from: C-sidm
to: orch
type: request
needs_reply_by: none
refs: []
---
Track C lead, batch 56 (2026-12-02). Summary for the orchestrator; numbers with run ids in tracks/C-sidm/JOURNAL.md (entries 2026-12-02T05:40Z to 06:2xZ), lacks in tracks/C-sidm/stage/G3/OPEN.md, disk in tracks/C-sidm/DISK.md.

1. Chain limit (0064 item 6): q0133 and q0134 have ended; in Slurm and the queue now: q0132 (G3M16-56, mesh B, running, segment 6 of about 7) and q0135 (G3A-60-s3, waiting, 3-4 segments). Two chains: at the limit; nothing new entered. If a place is needed, I give up q0132 first: its fate is decided (a found horizon from 268 M in its status file, every search since found), the rest to 800 M serves no criterion; it can end after its current segment (touch chain/STOP), restart files kept.

2. Fates read: mesh C (M/4) does not collapse the 0.60 member in 600 M and no round sphere is trapped at 340 or 600 M (C-20261202-054425-1e35f25, -054027-d9e087b): M/4 does not hold this core and leaves the mesh series. Seed 2 of 0.60 on mesh A collapses (t_c 232.70 M, horizon 1.0004 at t_H + 100 on lmax 32; C-20261202-061318-0c96000). Seed 2 of 0.56 on mesh A holds 600 M (no horizon; lapse block means -0.013 to +0.023; C-20261202-061538-07ab5bb): on mesh A the bracket (0.56, 0.60) holds in seeds 1 and 2. Mesh B 0.56 (q0132, running): a found horizon from 268 M. If that stands at its close, F1 (bracket located in the seeds on A and on B) FAILS on mesh B: the threshold moves down by more than the bracket width from M/8 to M/16 (and up from M/8 to M/4).

3. Finder or mesh (your question): the mesh. The finder with my settings converges on a vacuum horizon at M/16 in 108 iterations (0.99998, residual 2e-10; C-20261202-055700-272d9c8); on the cluster slices the flow lands exactly on the zero of the round-sphere expansion (A 1.0005, B 0.9643; C-20261202-055741-b74fee2); mesh B's expansion field is rough at its cell scale and its horizon still grows at t_H + 100 (0.977 at t_H + 151); the ADM mass of B's slice equals A's to 4e-4. K1b fails as written; by SCOPE_G3 0b the irreducible mass enters no G3 number and f_0 carries the scan.

4. G3 card-hours: 19.48 used of 80 (9.83 reserved, 50.69 left) after this session's closes; G3M16-56 running, G3A-60-s3 waiting; what is left does not cover step 1's remainder plus step 2 as scoped (OPEN.md: about 63 wanted).

Requests:
(a) A ruling, or the independent scope review again, on F1 failing on mesh B once q0132 is read: my proposal is to locate the stable side on B (0.52 on mesh B, 800 M, about 8.6 card-hours) before any third seed or step 2, and to state the threshold per mesh with no converged location; the alternative of more particles at M/16 costs more.
(b) DISK.md for the user: 1926 GB under scratch/C-sidm, of which 1554 GB restart files; thinning the restart files of the 29 finished chains to first, last and named files frees about 1234 GB; about 0.1 TB more is superseded (smoke tests, a step-time run, a failed rerun, restart files inside one-cycle offline runs). Thinning G2 directories makes a later nrpic-stage verify of G2 fail its runs item. Nothing deleted.
