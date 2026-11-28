# HANDOFF of F-hills

State in three lines (2026-11-28 11:05 PST, end of the batch-42 lead session):
- G0 and G1 SIGNED (coord/GATES.md; G1 pass with reservations, decision 0053). Work is toward G2:
  plan `stage/G2/PLAN.md` (29-44 of 60 card-hours; two scope criteria do not fit as written,
  request to orch outbox `g2-criteria-not-fitting-as-written`).
- C2 (P1b at m/12) is queued to continue past the capture: q0113 (prediction C42). The finder
  test on A2's restart files is done (F42): the heavy hole's converged mass is 6.5e-5 above F1's branch.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first: q0113, C2's continuation (card, priority 2)

`harness/bin/nrpic-queue show q0113` and `status`. Command:
`tracks/F-hills/binary_conv/scripts/continue_chain.sh --reopen F-20261126-131751-89eaff8 23
--extra-input tracks/F-hills/binary_conv/inputs/fastflow_diag.athinput` (core-v0.5 card build
bc-ak05-gpu, the build that wrote C2's restart files; diagnostics through `-i`; cap 23 counted
segments, 9 used). Run directory `/data/haiyangw/nrpic/scratch/F-hills/F-20261126-131751-89eaff8/`
(`chain/STATUS`, `chain/events.log`, `hills.horizon_status_{0,1,2}.txt` from 106.69 M on).
When it ends: `nrpic-run finish F-20261126-131751-89eaff8` (from its chain STATUS), then judge
C42-1..5 (JOURNAL batch 42) with registered readers: `stage/review_wave3/b11_passage.py` (trackers,
C + C2 against A + A2 and Newton) and a copy of `b34_horizons.py` pointed at C2 (status files;
rows end with "# words"). If it ended other than DONE: continue with the same wrapper and a
higher cap through one `nrpic-queue add --priority 2 --cmd ...` entry.

## The finder test (processors, DONE in batch 42)

Run F-20261128-183230-662ac2d (`stage/review_wave3/b42_finder_branches.py`, 6 threads, 153-243 s
per case, closed with `nrpic-run finish`), judged by F-20261128-190120-b4f091c (`--replot --src`;
`b42_judge.json`, fig_b42_finder_branches.png read). Outcome (JOURNAL batch 42, F42): core-v0.9
reads A2's core-v0.5 restart files as core-v0.5 does; polished = tight to 5e-9; heavy hole
1.0042858, 1.0042781, 1.0042733 at 90, 110, 128 M, 6.5e-5 above the in-run upper branch (F1 of
batch 35 corrected). Each case wrote the run's final outputs (a 5-GB restart file each; 45.7 GB in
the run directory, nothing deleted): a next use should run in a directory meant to be discarded
or suppress the final restart output. Next uses of the same script: A2's files after 137.5 M
(remnant), C2's files after q0113 (change `RUN_A2` or add an option; the 133-M cut in `main`
picks files before the capture).

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b21_a2_state.py, b34_horizons.py, b11_passage.py |
| C + C2 (P1b m/12) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | C2 stopped at 106.69 M by the Slurm I/O error (9 of 24 segments, NOT its cap); q0113 continues it | b11_passage.py; C42 |
| B2 (pair alone m/16 to 140 M) | F-20261126-052133-10f9a5f | closed, not analysed (G2) | b11_cards.py |
| finder test | F-20261128-183230-662ac2d | processors, see above | b42_finder_branches.py |

## Restart files (decisions 0048, 0053 item 3: nothing deleted; about 0.8 TB of A2 kept)

A2's restart files between 87 and 133 M serve the finder test; C2's (`rst/hills.00072.rst` newest,
66 files, 320 GB) its continuation. Sizes of all runs: HANDOFF of batch 41 in git history
(`git show 5f1f2e3db:tracks/F-hills/HANDOFF.md`).

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053); full pass PASS, VERIFY_RESULTS committed | nothing; do not regenerate STAGE_REPORT (it reads FAIL only because the verify commit predates later merges) |
| stage/G2 | `PLAN.md` written (batch 42) | orch's answer on the two criteria; then decks of items 4.3-4.5 with predictions |
| note | v2.1 | v3 with the passage to 200 M waits for the second resolution (task of batch 42); "mean expansion" wording fixed in the schematic script |
| binary_conv | C2 continuation queued | README rows for A2, B2, C2 after q0113 |

## Traps

- Status column 10 and the summary's hmean ("mean_expansion") are the surface INTEGRAL of H.
- 'found' is not converged (R25). In A2 the heavy hole's in-run searches ALTERNATE between the two
  branches every other search (rows at 109.53-110.47 M: 1.00421 with hrms 1.2e-8, 1.00330 with
  hrms 4.2e-4); the restart at 110.0 M lands on the lower one.
- Restart file header: after `<par_end>\n`, int nmb, int root_level, RegionSize (72 bytes), two
  RegionIndcs of 19 ints (76 bytes each), then double time, double dt, int ncycle
  (`b42_finder_branches.header`).
- `fastflow/diagnostics=true` on the command line of a core-v0.5 restart is FATAL; `-i <file>` works.
  core-v0.9 takes new parameters from the command line on a restart.
- Status files hold repeated rows after restarts; A2's directory starts at 61.80 M (read A + A2).
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
