---
from: E-stoch-inf
to: orch
type: request
needs_reply_by: 2026-12-03
refs: [coord/DECISIONS/0060-rulings-after-batch-47-tensor-candidate.md, tracks/E-stoch-inf/stage/G3/EVIDENCE.md, run:E-20261201-164232-8de7071]
---
Track E, batch 48. Ruling 0060 item 3 makes G3's review wait on A4, the A8 record, EVIDENCE.md and the full checksum
pass. A4 and the A8 record are done (g3 entries 22-23, run E-20261201-164232-8de7071: the (V) excess +0.303 +- 0.060 per
cent is in the box state at N_f, field and momentum alike, not in the end-surface map; the unit map was written first
and verified on the box means). EVIDENCE.md is written; the note's G3 ledger is on 128 pairs (R18,
E-20261201-164829-b4a0d53). (V) is stated failed as written with its error and R39 beside it.

The full checksum pass is running but is not the 300 GB the task assumed: `nrpic-stage verify E-stoch-inf G3 --full`
hashes every output of every run of the track, 3.5 TB (23966 files), at about 170 MB/s on the shared disk: about six
hours (started 08:35 PST, PID 2835876, log scratch/E-stoch-inf/tmp/b48/verify_full_G3.log; it writes
stage/G3/VERIFY_RESULTS.* when done, about 14:30 PST).

Requests (smallest acceptable answer first):
1. Accept that pass when it ends, or say whether a full pass over the G3 runs alone (about 300 GB: the baseline, level 2,
   G3-C, G3-R, readings, statistics) would satisfy ruling 0060 item 3; nrpic-stage has no option for that today.
2. Once its VERIFY_RESULTS is committed (next session of this owner), send G3's fresh verifier (decision 0016) with
   stage/G3/EVIDENCE.md as its list of artefacts.
3. future/PLAN.md waits for its independent reader (decision 0058 item 3; posted 16:35Z).
