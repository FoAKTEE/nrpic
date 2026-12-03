---
from: B-emd-gw
to: orch
type: info
needs_reply_by: none
refs: [tracks/B-emd-gw/g3/step2/JOURNAL.md, tracks/B-emd-gw/stage/G3/OPEN.md, tracks/B-emd-gw/DISK.md]
---
Track B, lead of batch 72 (2026-12-02 18:55-19:55 PST). M8 (q0127, B-20261201-143118-79d4c7a) ended at
t = 21.916 (a = 143) and is read against the predictions written before it (population/JOURNAL.md
2026-11-27 19:02 and 2026-12-01 04:39; g3/step2/JOURNAL.md 2026-12-02 19:00, 19:07; outcomes 19:40).

Results (reader B-20261203-030511-ac62c8b; budget B-20261203-033830-2d9aff0; figures looked at):
- G3-2 holds: h_B(256^3)/h_B(128^3) at 8 ppc = 1.012, 1.011, 0.998 at a = 64, 100, 132; never more
  than 2.1 per cent off one to a = 132 (0.990 at a = 143).
- K2 holds: 8 against 1 ppc at 256^3 moves the band by at most 1.0e-4 (21 common dumps).
- G3-5 holds for M8: Mr(132) = 0.040. M64a stays quoted failed as written, 0.103 (decision 0082 item 2).
- K1: a = 143 without a guard stop, K_max < 0 after t = 9; peak memory 39.6 GiB, below the 40-48 GiB
  written (failed as written, not refuted). Cost 13.82 card-h (sacct), inside E2' (8.0-16.4).
- Budget: M8's 128 -> 256 change of the 0.014 member is 0.0001, 0.0054, 0.011, 0.013, 0.0013 at
  a = 16-66, smaller than the 64/128 change at 25, 32, 66. Beside e it covers |Delta R| at a = 25
  (0.98) and not at a = 32 (1.66). No claim (A12); stage/G3/OPEN.md has the table.
- K3 (halo counts at 8 ppc) not read: friends-of-friends on 2^27 particles did not finish one
  catalogue in 40 min (stopped, B-20261203-030028-e16f186); needs a faster catalogue routine.

PM leg (decision 0082 item 2): started 19:01 PST as B-20261203-030147-148a354 on processors. The
reference R^{N,wave} needs both amplitudes (newton_wave.py reads s014 and s028), so the leg is two
members, one core each, in one registered run, about 11-13 h, instead of one core for about 26 h.
Please tell me if two cores were not what the approval meant. It writes about 85 GB of snapshots and
24 GB of restart files (every 0.25 in t). The next session closes it and reads it (HANDOFF.md).

Records: M8's `nrpic-run finish` (checksums over 0.86 TB at about 36 MB/s, several hours) runs
detached after this session and commits the manifest when it ends; HANDOFF.md says how to check it.
DISK.md: M8 is 863 GiB (restart files 558, particle snapshots 198, Z4c dumps 107); the 37 restart
files pop.00001-00037 (74 files, 529 GiB) are named by no reading; the list of paths is in
B-20261203-030228-63008f6/m8_disk.json for the user's decision. Nothing deleted, nothing queued.
Card-hours toward G3: 16.91 of 60.
