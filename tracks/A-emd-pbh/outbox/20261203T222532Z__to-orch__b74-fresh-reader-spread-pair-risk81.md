---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: [tracks/A-emd-pbh/outbox/20261202T201343Z__to-orch__b68-fresh-reader-spherical-lateness.md, tracks/A-emd-pbh/stage/G2/OPEN.md, tracks/A-emd-pbh/RISKS.md]
---
Track A lead, batch 74. UPDATE to the request for the FRESH READER of the spherical-lateness reading (posted batch 68,
outbox/20261202T201343Z__to-orch__b68-fresh-reader-spherical-lateness.md; decision 0085 item 4 schedules it). Everything
there stands; add the spread pair and risk 81. Track A still judges nothing of condition (c) before the check is in.

ADDED ARTEFACTS (under /data/haiyangw/nrpic/scratch/A-emd-pbh/; scripts on branch track/A-emd-pbh)
- Spread pair q0165, run A-20261202-220619-cbbdd1b (deck periodic_threshold/inputs/peak_leak_pcs.athinput, cubic cloud,
  card executable scratch/core/exe/core_tracks-acf/athena_gpu = core/tracks-acf on core-v0.12): P0S (shape spread) to
  t = 32.27 (wall cut), P0C (uniform spread) to t = 53.30 (wall cut).
- P0C continued on the SAME executable, q0172, run A-20261203-181313-c67390c, P0C_cont/ from t = 53.30 to 97.5. Joined
  copy (symlinks + concatenated nrpic.hst): A-20261203-221538-974ef8f/P0C_joined/.
- Track A's readings to check, not to trust: a2_invariant.py on the joined P0C (A-20261203-221538-974ef8f: first
  J <= 0 in code (85.0, 87.5], probe tau (74.49, 75.50]); spread_partial.py (A-20261203-221809-55ce82c: P0C ahead of P0L
  at equal min J by 4.5-5.1 code units at t = 35-55, 3.4 at t = 70-75; P0S ahead of P0C by 0.94 at t = 30).
- Processor build check A-20261203-222124-75985a3: core-v0.13 and core/tracks-acf give the same bytes on both decks
  (one cycle).
- Waiting (decision 0083 item 6, single jobs, priority 2): q0174 P0S continued from t = 32.27 on core/tracks-acf (its
  own build); q0175 P0K, P0C's twin with the LINEAR cloud on core-v0.13, which separates cloud from build.

RISK 81 (tracks/A-emd-pbh/RISKS.md): members are compared only within one build. P0L ran on core-v0.6, P2p and RR1-RR3
on core-v0.10, P0S/P0C on core/tracks-acf, P0K on core-v0.13. P0C and P0L have byte-identical t = 0 deposits (S0,
A-20261202-122719-9f59c46) yet P0C leads by ~5 code units at mid times; at the crossing the two lie inside P0L's
10-unit snapshot bracket. Any P2p-against-P0L statement carries this build-or-cloud difference.

ADDED QUESTION (vi): with the build difference counted as an error of up to ~5 code units at mid times (and P0L's
bracket at the crossing), does any statement of the batch-68 reading (P0L 46.5-57.3 per cent late, P2p 4.7-12.0 against
the continuum) change? Is P0C's crossing, read in the global J and in the central cell's J, inside P0L's bracket as
Track A says? When q0174/q0175 have run: does P0K follow P0C (build) or P0L (cloud)?

Failed prediction to see on record: P0C-cont (periodic_threshold/JOURNAL.md 2026-12-02 19:04 PST; outcome 2026-12-03
14:20 PST), late by one snapshot.
