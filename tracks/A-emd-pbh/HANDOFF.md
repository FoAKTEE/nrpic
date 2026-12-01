# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 46 (wave 3), 2026-12-01 ~05:30 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047); the second review is limited to
conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met, (b) to be rerun (RR1 queued), (c) NOT met (a
derivation explains about half of the lag: stage/G2/DERIVATION_C.md), (d) NOT met.

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md`; `stage/G2/DERIVATION_C.md`; `periodic_threshold/JOURNAL.md`
from "2026-12-01 04:35 PST"; `threshold_ball/JOURNAL.md` entries 23-24; `stage/REVIEW-wave3.md` section 18;
`coord/DECISIONS/0056`, `0057`, `0058`.

## Card runs of A (shared queue; none had started at 05:30: both cards ran another user's jobs)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0124 | a-rr1-s1lf | A-20261201-123639-06316f0 (job 5995) | S1L-F again on v0.10, finder from 150, to 205 | periodic_threshold 04:35 RR1 (i)-(iv) | f_read.py; offline finder on rst at t = 180 with ntheta 32, lmax 16 (iv) |
| q0125 | a-rr3-s1l | registered at dispatch | S1L to 75, snapshots 2.5, finder from 40 | RR3 | a2_invariant.py, a2_crossing.py |
| q0126 | a-rr2-s1lq | registered at dispatch | S1L-q to 360, finder from 40 | RR2 | as RR3 |
| q0130 | a-dl-faces64 | registered at dispatch | ball d0.42, mesh B, faces at 64 (deck nest64f_L32_fr), to 51 | threshold_ball entry 23 DL1-DL3 | rt2a_judge.py (adapt the member list) |
Close each with `harness/bin/nrpic-run finish <run_id>` once `nrpic-queue status` shows it done; a chain cut between
segments is "incomplete": continue it with threshold_ball/scripts/continue_chain.sh via `nrpic-queue add --cmd`.

## Processor runs still going (outputs under scratch/A-emd-pbh/<run_id>/ only; close with nrpic-run finish)

- N-q128 A-20261201-124942-504bda2 (a2_newton_q.sh, 1 core, started 04:49, ~3-4 h): Newtonian quarter control;
  judge against periodic_threshold 2026-11-28 22:05 item 3 and 2026-12-01 04:49 ([29.0, 30.6] t_H).
- P0 pair A-20261201-125233-f505653 (p0_pair.sh): part 1 P0X done and judged (REFUTED); part 2 N-P0 running
  (1 core, ~1-2 h); judge N-P0 and the spherical lag against the 04:52 entry.
- FG is DONE (A-20261201-125919-3034cec, reader A-20261201-131253-0e37274): the ball's mass on ntheta 32 / lmax 16 is
  larger by 2.3e-4 relative at t = 48; first attempt A-20261201-125540-b9fe3fd FAILED (wrong file), kept.

## Next, in order

1. Judge what ended (above), figures looked at, outcomes in the package journals, OPEN.md updated.
2. (c): reference B (ltbref.py, A-20261121-125808-7366ccd) is built from the SPECTRAL data, not from the code's
   re-deposit; compare the code's deposited central E at t = 0 (P0L's first E output, or a one-cycle processor run of
   peak_leak on P0's data) with the spectral E, prediction first; then P0L's centre finer (mesh or particles); await
   the fresh-context check of DERIVATION_C.md (asked of orch, outbox b46-derivation-c-fresh-check).
3. (a): build the smooth-profile bracket pair (decision 0056 item 3): prep_bh.py smooth_tophat (edge_data.sh shows the
   options) at a delta_c whose exact LTB horizon forms near t ~ 45 (exact.json of prep_bh), lattices nestA/nestB, decks
   nest16_L32_fr and nest32_L32_fr, processor smoke test, predictions; queue when fewer than four A entries wait.
4. (d): the sampling leg (8x particles at fixed mesh, deck peak_leak_f) on v0.10, prediction first; if P0X's late
   collapse is numerical, one finer-peak member may serve (c) and (d).

## Packages

| Package | State | What remains |
|---|---|---|
| `threshold_ball/` | entry 23 (DL) open, entry 24 (FG) judged (holds) | DL outcome; smooth pair |
| `periodic_threshold/` | RR1-RR3 queued; c_sph done; P0X judged | N-q128, N-P0, RR1-RR3 outcomes; reference-B check |
| `conv_ball/` | unchanged | turnaround columns and A-R1.35 unchecked by any verifier |
| `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Restart files of preempted chains are not every restart dt (extra files at each SIGTERM): read the time from the
  header (time at byte 232 after "<par_end>\n"; restart_audit.py) before using one. RT2a-B: 00012 = t 40, 00014 = 48.
- Journal entry times: write the time `date` prints, not the time you plan to finish (three corrections this batch).
- The ball's exterior ratio at detection divides by the E outside the found horizon (4.7 per cent of the box on mesh
  A, 7.0 on B): read every part also in box-E units at the same time and at t = 0 (rt2a_judge.py writes both).
- Every bracket member of the ball before DL had its outer faces at 32. DL's region "outside 13" reaches 64: compare
  13-32 on the x line (con tab) or from field dumps for a like-for-like outer part.
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
- In make_peak_ic.py zeta enters only through its gradient and Laplacian (lines 119-121): a constant shift is a no-op.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`. Mesh A stops at the guard
  at 48.14. History files of continued chains hold repeated time ranges: later rows win.
- Every horizon mass so far is on ntheta 16, lmax 8 (decision 0057 item 3): the ball's is good to 2.3e-4 (FG); the
  periodic box's waits for RR1 (iv).
