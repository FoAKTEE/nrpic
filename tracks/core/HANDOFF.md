# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-11-28 ~19:00Z = 11:00 PST, batch 42, session core-lead-42): a round without
AthenaK source change. Release core-v0.9 is on main (tag on ad54460e, merge 226e8ab4); its
release processor build `.work/build_cpu_v09` writes the bytes of the published candidate on
75 of 75 items. Gate G2 of core is NOT met (CHECKLIST 14 PASS, 4 FAIL: C1, C2, C6, C7).
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-11-28T18:28Z)

1. **Track A's guard stop (inbox 36)**: diagnosed with dumps every cycle (`analysis/guard_a/
   ga_diag.sh`, `ga_read.py`; runs core-20261128-183043-e270622, reader -184203-896492d,
   setting test D5 -185419-02805a3). The centre of the coarse member blows up inside the
   horizon (D2: the step does not matter; D5: excising the particles only moves the stop two
   cycles; D3: alpha_exc 0.3 to 48.5). First symptom = a defect: non-finite W of one particle
   at the origin writes NaN into E and S_ij at cycle 3080; the guard tests no sources and
   stops at 3081 naming block 31 outside the horizon. Also: the lapse excision removed 55984
   particles at cycle 3074 while the mesh lapse was >= 0.34 (reconstruction undershoot,
   [JUDGEMENT]). Correction of my first reading on record (journal 20:00Z).
2. **S1L's restart step (inbox 34)**: test RS (run core-20261128-184151-393d854, reader
   -185441-e0bfaae): with `deposit_adaptive` a continued run departs at once (E_max 22 %,
   alpha_min 1.2e-8 next row) on v0.6 and v0.9 alike; without it round-off. Cause: the
   previous deposit that sets the level caps is not in the restart file (defect).
3. **Release builds of v0.9**: V9 held (core-20261128-182735-9bbd102, figure -183820-8137428),
   recorded in `RELEASE-v0.9.md` (new last section). Card build not compared (as v0.7, v0.8).
4. **G2**: `stage/G2/OPEN.md` first section = what G2 lacks item by item with costs; C2 chosen
   on the Oppenheimer-Snyder collapse, first job queued (q0114); `REVIEW.md` and `SCOPE.md`
   written, C12 PASS; `STAGE_REPORT.md` regenerated (FAIL on C1, C2, C6, C7).
5. **NEXT_SOURCE.md** rewritten after core-v0.9: 1 NaN W in the deposit and the guard on the
   sources, 2 previous deposit in the restart file, 3 level faces between ranks, 4 cons
   record on ranks, 5 guard relative to the last radius; then the lapse cure, the oblate
   merge, the cost of the compensated deposit.
6. Outbox to A (20261128T185800Z); inbox 34, 36 acknowledged.

## Pending

- Shared queue: **q0114** (label core-c2-os1, priority 2): C2 first job, list
  `scratch/core/core-20261128-184444-353f6cf/c2_os.list` (n16, n26, n41, l7, eta1 to 25 M,
  card build `.work/build_gpu_v09`), 0.6 card-hours asked. Prediction C2-OS in `JOURNAL.md`
  (entry of 2026-11-28T18:47Z). When done (`nrpic-queue status`, `sacct`): close with `nrpic-run
  finish`, write a reader of M_AH/M - 1 and of the first-find time per line
  (`os.horizon_summary_0.txt`), judge C2a-C2d, then queue num_levels 9.
- Local run **D4** core-20261128-184550-5ced205 (`ga_exc.sh`: A's RT2a-A from t = 44 with
  `ah_exc_factor` 1.0 to 49, 2 threads, about 9 s per cycle): see the last journal entry for
  whether it ended in this session; if it is still open, `nrpic-run status` it; prediction
  GA5 in the journal. D5 has already answered the question at t = 48.
- The C2 set-up run core-20261128-184444-353f6cf ran processor smoke tests of every line
  (n16 and n26 exit 0 at the time of writing); check its `run.log` for n41, l7, eta1 before
  reading q0114.

## What G2 still lacks (OPEN.md, first section, with costs)

Row 3 (oblate merge + about 4.5 card-hours; prolate needs a ruling), row 4 (window-free
criterion and drift cause: about 1 card-hour plus analysis), C2 (q0114, then num_levels 9),
C6 (a verify with the rerun, no card; a waiver for pre-program directories).

## Files to read first

`STATUS.md`; the last entries of `JOURNAL.md`; `stage/G2/OPEN.md` first section;
`NEXT_SOURCE.md`; `RELEASE-v0.9.md` last section.

## Traps

- **Do not edit a script while a run of it is going** (bash reads scripts as it runs):
  `ga_exc.sh` serves D4; D5 has its own `ga_exc48.sh`.
- Parameters can be added on a restart only with core-v0.9 and later; for core-v0.6 builds
  change a parameter the file holds (`output7/dt`, as in `rs_run.sh`).
- The queue lists a preempted batch job as done under the old rule: `sacct -j <job>` first.
- `nrpic-run submit` refuses a dirty worktree; `finish` commits by itself.
- The clock: `date -u` (the shell's local time is PST). Temporary files: `scratch/core/tmp/`.
