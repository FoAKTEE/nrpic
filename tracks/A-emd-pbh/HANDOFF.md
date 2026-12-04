# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 75 (wave 3), 2026-12-04 ~04:20 PST, the day of the Delta
handoff (decision 0087; `HANDOFF-DELTA.md` at the repository root).

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met and stays as written (0075 item 8),
(b) MET AS WRITTEN, (c) NOT JUDGED (fresh reader first, 0085 item 4; P0K pending), (d) NOT met (0.514).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh` (on anta).
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue show q0175 | grep '"state"'; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Then look for the fresh reader's CHECK file (orch decides its package) and an answer to outbox 20261204T120154Z.

Files to read first: `STATUS.md` (with the section "delta"); `stage/G2/OPEN.md`; `periodic_threshold/JOURNAL.md` from
"2026-12-04 03:47 PST" to the end; review section 27; `periodic_threshold/lists/delta_spherical_ppc.list`.

## What batch 75 established (runs closed, figures looked at)

- q0174 (A-20261204-012854-2a002f8, job 6176, 0.89 card-hours): P0S continued from t = 32.27 to 97.5 in ONE job on the
  SAME executable as its first part (scratch/core/exe/core_tracks-acf/athena_gpu, sha256 606aa112...). Not cut.
- P0S joined (A-20261204-115456-b8eca29: a2_invariant.py --n 64 on `P0S_joined/`, symlinks to snapshots 00000-00012 of
  A-20261202-220619-cbbdd1b/P0S and 00013-00039 of P0S_cont, history = the two nrpic.hst concatenated): first J <= 0 in
  code (75.0, 77.5], probe tau (67.18, 68.33]; four snapshots before P0C ((85.0, 87.5], (74.49, 75.50]).
- Pair reader A-20261204-115545-4a29881: P0S's lead over P0C at equal min J 0.94, 3.08, 8.42 at t = 30, 50, 70.
- Lateness against the P0 slice's crunch 56.83: P0S 18.2-20.2, P0C 31.1-32.9 per cent (both on one build).
- Predictions: PS1' P0S HOLDS; PSc2 HOLDS; PSc1 FAILED early (a linear extrapolation of an accelerating lead).
- Delta: peak card memory of every A run from the log footers (STATUS.md "delta"); only ball members on mesh C
  (41-50 GB) and two early runs exceed 38 GB, none planned. The spherical member at 8, 27, 64 particles per root cell is
  a 48-hour run list with measured costs: `periodic_threshold/lists/delta_spherical_ppc.list` (NOTHING of it has run).

## Card runs of A (shared queue)

| queue | label | what | prediction | reader when it ends |
|---|---|---|---|---|
| q0175 | a-spread-p0k | P0K: P0C's deck `inputs/peak_leak_pcs.athinput` with particles/deposit_shape=cic, uniform spread, P0's data, tlim 92.5, on core-v0.13 `.work/build_gpu_v13/src/athena`; list `lists/spread_p0k.list`. Attempt 1 (A-20261204-041718-91b75c0, job 6184) PREEMPTED after 24 min and closed as failed; attempt 2 = run A-20261204-062923-b2aaa21, job 6192, PENDING at 04:00 PST (the dispatcher retries a preempted batch at most twice) | PK1 (periodic_threshold JOURNAL 2026-12-03 14:21): P0K within 5 per cent of P0C's min J at t = 10-50 and first J <= 0 in (82.5, 90.0]; refuted for the cloud if within 5 per cent of P0L's | `nrpic-run finish A-20261204-062923-b2aaa21`; a2_invariant.py --n 64 --reference 4.638 --band 4.865 5.783 on its P0K dir; spread_partial.py has three member slots (--p0s, --p0c, --p0l): pass P0K as --p0l to read P0C against P0K (P0L stays read by A-20261201-125233-f505653) |

If q0175 is preempted a third time it becomes `incomplete`: retry it once with `nrpic-queue retry q0175` (it is inside
0083 item 6's approval) or mark it done with the reason. Nothing else is approved for A on the cards. No chain of A.

## Processor runs

None running. Closed this session: A-20261204-115456-b8eca29, A-20261204-115545-4a29881 (1 core each).

## Next, in order

1. q0175 (P0K) when it ends: close, read, judge PK1; record in OPEN.md (c) and in the fresh reader's artefact list.
2. The fresh reader's CHECK (0085 item 4). Requests: outbox 20261202T201343Z (R1-R6), 20261203T222532Z (spread pair,
   RISKS 81, question (vi)), 20261204T120154Z (P0S added; Delta ruling). Only after it: state (c) in OPEN.md.
3. Delta: if orch rules the 8+ ppc list to be A's first production step, a session on Delta writes the predictions for
   P2S/P2C/P3S/P4S in periodic_threshold/JOURNAL.md, makes the 27- and 64-ppc data in a cpu job (make_peak_ic.py
   --ppc 3 and 4; check the stagger rule for odd ppc first), runs a 20-minute timing job of P2S, and fixes the -t
   limits from it. The port tests D1, D2, D4, D6(a) and D8 (core's tracks_acf card list) come before (HANDOFF-DELTA 6).
4. (a) inner leg: the smooth-profile bracket pair (APPROVED by 0056 item 3; about 1.0 card-hours of its 1.7 remain):
   smoothed-edge data (prep_bh --edge-w), deck from nest32_L32_fr (mesh B; DL on mesh B peaked at 15.3 GB), smoke test,
   predictions. Not built.
5. (d): RR1 with the shape spread and the cubic cloud (named in 0083 item 6, not entered), or S1L at 8 ppc (RISKS 79, 84).
6. Regenerate stage/G2/STAGE_REPORT.md (last done in batch 64) with nrpic-stage collect/verify/report before the
   second review is asked for.

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | P0C and P0S read to their crossings on one build; q0175 pending; Delta run list written | P0K; the fresh reader; the 8+ ppc ladder (Delta) |
| `threshold_ball/` | entry 23 (DL) read; entry 24 (FG) holds | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `DISK.md` | batch-75 line (+14.2 GB; keep names listed) | nothing deleted |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- A member is never continued across builds; members are compared only within one build (RISKS 81). On Delta every
  member of the run list uses ONE build; nothing of anta is expected byte for byte there.
- fig_spread_partial.png's left title is a fixed string ("P0S cut at t = 32.27"); the plotted P0S is the joined one.
- A mid-time lead is not the crossing lead in either direction (RISKS 83): P0C's lead over P0L closed, P0S's lead over
  P0C accelerated. Give extrapolated crossings a band that holds both.
- Waiting on a background process with `pgrep -f <pattern>` matches the waiting shell itself (it never ends); wait on a
  file or a log line instead. Waiting on an nrpic-run log: the note line contains "failed"; wait on "^finished A-".
- Journal entry times: run `date` FIRST and write what it prints (batch 75 corrected one header, 04:03 -> 03:58).
- Never edit a script while a registered run executes it; nrpic-run refuses to start when the package is not committed.
- Under deposit_adaptive the cap depends on the particles per root cell (RISKS 80).
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 75: PSc1).
