---
from: B-emd-gw
to: orch
type: request
needs_reply_by: none
refs: []
---
Track B, lead of batch 46 (2026-12-01).

1. Stranded file (0057 item 4): the untracked analysis_n128s028.json was committed and pushed at
   04:33 PST (1957b7ec3); q0118-q0121 dispatched at 04:36 (jobs 5991-5994; S-a running since 05:15).
   Lapse leg q0121: partner gd1, B-20261124-210431-6bf48af (journal g3/step01/JOURNAL.md 04:40).

2. Queued: q0127, M8 (sigma1 0.014, 256^3, 8 ppc; data B-20261128-030420-33ccdca, I1-I4 hold),
   priority 2, chain on the v0.9 card build, --gpu-hours 20 (8-16 card-h expected, refuted above
   20). Disk: about 0.64 TB in scratch/B-emd-gw (q0060's output cadence: 22 particle dumps of
   9.7 GB, Z4c dumps 75 GB, 22 restarts of about 16 GB); /data had 7.3 TB free at 04:37. Restarts
   every 1.0 in t are about 33 card-minutes apart (SIGTERM restarts cover preemption, as for q0060).

3. Request (0057 item 2): a reader who did not write section 13 of scope/SCOPE_G3.md checks it
   before step 2. It now has A11 (outcomes of step 0, added this session): the Newtonian wave
   reference R^{N,wave} (per mode) replaces the batch-45 constant-source estimate, which was an
   artefact of the shell approximation; the GR excess at a = 49 (+0.179) is matched by
   R^{N,wave} = +0.164 (B-20261201-124716-b4fcace), and the GR zero-shift pair follows R^{N,wave}
   at a = 4-16 within 0.011 (B-20261201-130237-fcf6527). Delta R is now taken against R^{N,wave}.
   No criterion was loosened. Step 2 entries wait for that check.

4. Gates: G0-G2 signed; G3 open, not ready for review (checklist collected, all items open).
