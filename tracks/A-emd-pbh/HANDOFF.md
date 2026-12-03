# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 74 (wave 3), 2026-12-03 ~14:35 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met and stays as written (0075 item 8),
(b) MET AS WRITTEN, (c) NOT JUDGED (fresh reader first, 0085 item 4; spread pair being completed), (d) NOT met (0.514).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Then: `harness/bin/nrpic-queue show q0174`, `show q0175`; look for the fresh reader's CHECK file (orch decides its package).

Files to read first: `STATUS.md`; `stage/G2/OPEN.md`; `periodic_threshold/JOURNAL.md` from "2026-12-03 14:15 PST" to the
end (P0C-cont outcome; PSc1, PSc2, PK1, SK1, SU1); review section 26.

## What batch 74 established (runs closed, figures looked at)

- q0172 (A-20261203-181313-c67390c, job 6156, 0.36 card-hours): P0C continued from t = 53.30 to 97.5 on the SAME
  executable as its first part (scratch/core/exe/core_tracks-acf/athena_gpu, sha256 606aa112...).
- P0C joined (A-20261203-221538-974ef8f, a2_invariant.py --n 64 on `P0C_joined/`: symlinks to snapshots 00000-00021 of
  A-20261202-220619-cbbdd1b/P0C and 00022-00039 of P0C_cont, history = the two nrpic.hst concatenated): first J <= 0 in
  code (85.0, 87.5], probe tau (74.49, 75.50]; inside P0L's (80, 90] / (71.95, 76.00].
- Lead of P0C over P0L at equal min J (A-20261203-221809-55ce82c): 4.5-5.1 at t = 35-55, 3.4 at t = 70-75.
  P0C-cont FAILED late by one snapshot; PS1' P0C HOLDS.
- core-v0.13 gives core/tracks-acf's bytes on processors on P0C's deck and on P0K's deck (A-20261203-222124-75985a3).

## Card runs of A (shared queue)

| queue | label | what | predictions | reader when it ends |
|---|---|---|---|---|
| q0174 | a-spread-p0s-cont | P0S from `scratch/A-emd-pbh/A-20261202-220619-cbbdd1b/P0S/rst/peak.00003.rst` (t = 32.27) on core/tracks-acf athena_gpu (its own build; never continue across builds, RISKS 81); list `periodic_threshold/lists/spread_p0s_cont.list`; -t 56 min, output7/dt = 10, file's tlim 97.5; WAITING, priority 2 | PSc1: first J <= 0 in code (80.0, 87.5], tau [72.0, 75.5]; PSc2: min J at t = 32.5, 35 6.7-15 per cent below P0C's | join as for P0C (P0S snapshots 00000-00012 of the first part + the continuation's; check the first snapshot number of the continuation, it should be 00013), a2_invariant.py --n 64 --reference 4.638 --band 4.865 5.783, then spread_partial.py with the joined P0S |
| q0175 | a-spread-p0k | P0K: P0C's deck `inputs/peak_leak_pcs.athinput` with particles/deposit_shape=cic, uniform spread, P0's data, tlim 92.5, on core-v0.13 `.work/build_gpu_v13/src/athena`; list `lists/spread_p0k.list`; -t 50 min in 55; WAITING, priority 2 | PK1: P0K within 5 per cent of P0C's min J at t = 10-50 (build carries the lead) and first J <= 0 in (82.5, 90.0]; refuted for the cloud if within 5 per cent of P0L's | a2_invariant.py --n 64 on its run dir; spread_partial.py has three fixed member slots (P0S, P0C, P0L): pass P0K as --p0l to read P0C against P0K, or extend the script (commit before the run) |

If q0174 is cut by -t before its crossing (likely near t = 78-84: its card step grows, RISKS 82): close it, read what it
has, and enter ONE more single job from its last restart file on the SAME executable (inside 0083 item 6's 1.1
card-hours), with a prediction first. Nothing else is approved. Card-hours: 0083 item 6 approved about 1.7 in all.
A chain cut between segments is continued with `nrpic-queue add --label <x>-cont --cmd
'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`
(the wrapper must pass KEEP_RST and KEEP_RST_LIST on from chain/config.sh, 0070 item 3). No chain of A is in Slurm.

## Processor runs

None running. Closed this session: A-20261203-221538-974ef8f, A-20261203-221746-24f56f6 (superseded),
A-20261203-221809-55ce82c, A-20261203-222124-75985a3.

## Next, in order

1. q0174 and q0175 when they end (above).
2. The fresh reader's CHECK (0085 item 4, scheduled in the next days). Request: outbox 20261202T201343Z (R1-R6) and its
   update 20261203T222532Z (spread pair, RISKS 81, question (vi)). Only after it: state (c) in OPEN.md.
3. (a) inner leg: build the smooth-profile bracket pair (APPROVED by 0056 item 3; about 1.0 card-hours of its 1.7
   remain): smoothed-edge data (prep_bh --edge-w), deck from nest32_L32_fr (mesh B), processor smoke test, predictions.
4. Cost an 8-ppc triaxial member for (c)/(d) (RISKS 79) and ask orch before any entry.

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | P0C read to its crossing (batch 74); q0174, q0175 waiting | read them; the fresh reader's check |
| `threshold_ball/` | entry 23 (DL) read; entry 24 (FG) holds | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `DISK.md` | batch-74 line (+8.4 GB; keep names listed) | nothing deleted |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- A member is never continued across builds; a NEW member uses the newest release (core-v0.13). State each member's
  executable and its sha256 in the list header.
- A batch job's member wall (-t) must fit the CARD step of the option tested, and the shape spread's step GROWS during
  the collapse (0.42 -> 0.51 s from t = 5 to 32). Time from the logs of the member itself.
- A mid-time lead is not the crossing lead (RISKS 83): extrapolate with the lead's trend and label it JUDGEMENT.
- spread_partial.py keeps each member's rows before its first inversion (batch-74 fix); P0L's J returns above zero at
  t = 130.
- Waiting on a background log with grep: the nrpic-run note line contains the word "failed"; wait on "^finished A-".
- Journal entry times: run `date` FIRST and write what it prints.
- Never edit a script while a registered run executes it; nrpic-run refuses to start when the package is not committed.
- Under deposit_adaptive the cap depends on the particles per root cell (RISKS 80).
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 74: P0C-cont).
