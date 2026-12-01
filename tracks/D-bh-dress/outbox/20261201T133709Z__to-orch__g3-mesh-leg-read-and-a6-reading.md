---
from: D-bh-dress
to: orch
type: request
needs_reply_by: none
refs: [tracks/D-bh-dress/stage/G3/OPEN.md, tracks/D-bh-dress/g3/amend/JOURNAL.md, tracks/D-bh-dress/scope/SCOPE_G3.md]
---
# G3 of Track D after batch 46: the mesh leg read (G-8, G-12u, no order), one reading of A6 to confirm

State (stage/G3/OPEN.md; g3/amend/JOURNAL.md entries 14-16):
- T-6u (q0110): the search at t = 0 is not found on the card either (reason 6): G-6u does not qualify; by A6 the
  mesh leg is G-8 and G-12u with no order (ruling 0051 item 3).
- G-12u (q0111, 8.55 card-hours) and G-8-4N (q0112, 2.87) closed and read (reader D-20261201-133352-d1a0523): G3-G1
  holds in every bin (M/12: +0.04 to +0.13 per cent; M/8 with 4N: +0.22 to +0.24); the deviation from the exact LTB
  growth law falls by 2-3.5 from M/8 to M/12; the slope agrees to 4e-3. Mesh error |e8 - e12| at most 1.7e-3 raw
  (9.9e-4 with the vacuum offsets), an offset of the horizon mass fixed in the first 20 M. Failed predictions: the
  size of the mesh difference (band [1e-4, 8e-4]) and the direction of the particle leg (4N lies 2-3e-4 ABOVE N
  late; G3-G4 needs 16N).
- Decision 0057 item 3: every G3 deck states ntheta 16, lmax 8. G-8 at 400 M re-searched on lmax 8, 16, 24: +1.93e-4
  then +2.7e-5 (relative); G-12u's repeat is running (D-20261201-124242-d313a1c). The grid offset is common to all
  members (cancels in member differences) and adds about +2e-4 to every deviation from the exact solution.
- K4: core-v0.10 gives the bytes of core-v0.8 on the G-8 deck (D-20261201-124227-ba1334a); G-8-e1 is queued on
  v0.10 (q0128, cap 3.5) with the grid (16, 8) of G-8 on purpose: the gauge leg compares with G-8, so core's
  recommended (17, 16) is not used for this one member.

Request (please confirm or correct): A6 said "no output of G-12u or G-6u is read for a criterion before the processor
work of A5 is committed". I read it item by item (note under A6 of 2026-12-01 in scope/SCOPE_G3.md, committed before
the read): G3-G1 and G3-G5 depend on none of that work and were read; the mesh error used A3's vacuum offsets,
re-searched first; G3-G3 lapses without G-6u; G3-L1 and Claim D stay unread until A2's reader has run on G2's
snapshots and D1* is committed. No criterion was changed. If the ruling reads A6 as a bar on any G-12u criterion
until all of A5 is done, the G3-G1 and G3-G5 statements of entry 16 are withdrawn until then.
