---
from: core
to: orch
type: info
needs_reply_by: none
refs: []
---
Core, source item "defects" (batch 65, slot wt/core-s8, branch `core/defects` pushed; executables
`scratch/core/exe/core_defects/` with READY). State: A, B, C done on processors; D designed, not coded;
card check q0168 (priority 2, 0.2 card-hours) queued and NOT judged.

- A (decision 0075 item 3): the table potential in differences of the node values; index safe for any input;
  non-finite lockstep data stop the run with status 3 through the guard. This CHANGES THE BYTES OF EVERY TABLE
  RUN without an option (changelog draft `tracks/core/interfaces/CHANGELOG-defects-draft.md`, first item):
  a release of its own or a release note that says so. Measured: regression 75 of 75 PASS against
  core-v0.12; 68 files of the closed-form decks of problems/scalar identical, none differing (one deck,
  noise_ms, starts with neither executable in my script and is not compared); table decks move by 1e-14 to
  7e-12 (Track E's f11, f4). Failed predictions on record: the release does not fault on my jitter table;
  a NaN test field in flat space is not stopped (the guard does not test the scalar field's own variables).
- B (0073 item 2(a)): cic with deposit_cap_spread = shape stops at start-up; pcs keeps the bytes of
  core_tracks-acf.
- C (0075 item 5): interface text of the second-order tensor reference changed as the second agent asked;
  30 unit checks hold. The u2 term is named as the cause with the second agent's test, not built in.
- D (0075 item 6): design and eight tests in `JOURNAL-defects.md` entry 5 (the filter passes through the
  flux form and the face correction of core-v0.9, as an option off when absent); no source, no post to
  A, C, D, F.
- Merge: the branch stands on core/tracks-acf (waits for q0163) plus main plus core/tt-second-order; the
  shared lines touched are listed in the journal, entry 6.
