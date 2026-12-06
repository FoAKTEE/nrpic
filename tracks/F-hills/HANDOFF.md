# HANDOFF of F-hills

State in three lines (2026-12-06 14:30 UTC, end of the batch-78 lead session):
- G0 and G1 are SIGNED. G2 is open (EVIDENCE.md, OPEN.md, PLAN section 12 in `stage/G2/`).
- Both runs of batch 76 are closed and read: P76-1 held (m/16 admissible for the pair to 80 M); C8 FAILED.
- No run of this owner is queued or running. Two rulings are asked of orch (outbox b78-c7-c8-read).

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`. On Delta read the
root `HANDOFF-DELTA.md` first (decision 0087). This track's mesh ladder stays on anta.

## Check first

1. Has orch ruled on outbox `b78-c7-c8-read` (look in `coord/DECISIONS/` after 0090 and in the inbox)?
   - (a) C7: G2 goes to review with C7 stated to 80 M, or a passage with the encounter inside the
     admissible time is wanted (new data, a second admissible mesh: beyond the 7.06 free card-hours).
   - (b) C8: the y_c 0.819 clump at 1e5 particles and/or the y_c 0.900 clump, 1-2 card-hours each.
2. Has core answered outbox `b75-delta-mpi-needs`, or the older b46 (history row at a stop, polished mass
   columns)?

## If a C8 member is approved

- READ `docs/TESTLOG.md` first ("Stable cluster to 1200 M", "Stable cluster at half the cell size",
  "Least compact cluster model"; risk R38): the y_c 0.819 cluster has a core oscillation, independent of
  seed, sampler, particle number, step and cell size, that the q0178 run repeats (half-swing of the
  central lapse 0.018-0.023 at 400-1000 M).
- Write the prediction in JOURNAL and commit it before the entry. The deck is
  `clump_alone/inputs/clump_alone_m2.athinput` (IC files named on the command line:
  `problem/comp0_file`, `particles/particle_file`); IC by `problems/ic/make_ic.py st` (`--N 100000` for
  the particle leg; y_c 0.900 for the less compact clump, whose radius is about 14 M: check the static
  refinement covers it, and run `athena -m` and a processor smoke test, as `clump_alone/scripts/smoke.sh`
  did, before the cost is quoted, risk R34).
- Enter through `harness/bin/nrpic-queue add` (chain, `--keep-rst 3`, priority 2 if a gate waits for it),
  build `.work/build_gpu_v13/src/athena` (the release q0178 used; a comparison never mixes releases).
- Read with `clump_alone/scripts/read_clump.py <run dir> '$NRPIC_RUN_DIR'` and
  `stage/review_wave3/b78_clump.py <run dir> <reading dir> --out '$NRPIC_RUN_DIR'` (both registered).

## What batch 78 did (JOURNAL batch 78)

- Closed q0177 (F-20261204-133539-46cbefe, 9.20 card-hours, 14.50 GB hashed) and q0178
  (F-20261204-135740-5868ebb, 0.73 card-hours, 3.27 GB hashed).
- Wrote `stage/review_wave3/b76_pair80.py` from b75_pair12.py; tested it on the 30-M data: it reproduces
  b75's 169 numbers exactly (F-20261206-135735-cd775d3, R78-0). Read the 80-M member
  (F-20261206-140219-ac12539): P76-1 holds in all four clauses; P76-2 held; figures read.
- Read the clump alone with read_clump.py (F-20261206-135821-3a00e1e) and the new
  `stage/review_wave3/b78_clump.py` (F-20261206-140026-c8fccae): P76-3b and P76-3c failed, C8 FAILED by
  the rule, P76-3e held; figures read.
- C7 judged on the m/16 family: stated to 80 M; the encounter with M is not covered (FAIL as worded).
- Rewrote stage/G2 EVIDENCE.md, OPEN.md, CHECKLIST (C2, C3, C4 PASS, C5, C7, C8 FAIL, C19, C20), PLAN
  section 12; `nrpic-stage verify F-hills G2 --no-rerun`: PASS, 0 failed checks.
- REVIEW-wave3 (batch 78), DISK (batch 78), RISKS (R12, R32, R35, R37 revised; R38 new), STATUS.
- Outbox b78-c7-c8-read (request to orch); acknowledged the three orch notices (0089, 0090, v0.14).

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56-b64 |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| bin_m16 (1.8 m, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b75, b76 |
| bin_m12 (0-140 M) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 | closed | b56-b76 |
| bin_m24r12 (0-30 M) | F-20261202-152136-83588e1 | closed | b75, b76 (joined) |
| bin_m16r12 (0-30 M) | F-20261202-225041-da61d34 | closed | b75, b76 |
| bin_m24r12 30-80 M (q0177) | F-20261204-133539-46cbefe | closed (batch 78) | b76_pair80 |
| clump smoke test | F-20261204-133725-31ae175 | closed | read_clump |
| clump alone 0-1600 M (q0178) | F-20261204-135740-5868ebb | closed (batch 78) | read_clump, b78_clump |

## Traps

- AthenaK (core-v0.5) refuses a second history/restart block. On a fresh start it also refuses any
  command-line parameter the deck lacks. The clump deck names its IC files by command-line overrides
  of keys the deck holds (`problem/comp0_file`, `particles/particle_file`).
- core-v0.5 truncates the tracker on every restart: the live `hills.co_*.txt` of q0177 holds only its
  last segment; the full record is the `trk_keep/` copies plus the live file (nrread joins them).
- A +-2 M osculating fit ends 2 M before a record ends. State clauses at the last fit time, or read
  separation and phase, which reach the end.
- Memory per slot depends on the deck kind (pair 24.4, passage 26.3, clump 12.0 MiB).
- A comparison never mixes builds. The ladder is bc-ak05-gpu (core-v0.5) on anta. The clump runs use
  core-v0.13 and are not compared with the ladder.
- `nrpic-run finish` of a large chain hashes at about 190 MB/s and commits the manifest itself: do not
  commit from the same worktree while it runs. Start it early, in the background.
- Never kill by pattern. Use `scancel`, `scripts/submit_chain.sh --stop <rundir>` or numeric PIDs.
