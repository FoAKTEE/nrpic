# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-11-29 09:20Z = 01:20 PST, batch 45, session core-lead-45): a round without AthenaK
source change. Release core-v0.10 is FINAL on `core/nrpic` (record `RELEASE-v0.10.md`, first
line "RELEASE core-v0.10 87da91ef... REGRESSION PASS, CARD CHECK PASS"); the tag and the
main-checkout builds `.work/build_*_v10` are the release clerk's (outbox 20261129T091500Z to
orch). Gate G2 of core is NOT met (CHECKLIST 14 PASS, 4 FAIL: C1, C2, C6, C7).
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-11-29T08:48Z)

1. **Card check of core-v0.10** (q0115, run core-20261129-060923-04b34f2, job 5818 COMPLETED
   by sacct): closed (first recorded "failed (exit 3)" because four cases end with status 3
   by design, then closed as completed); judged by core-20261129-084920-c430b8c
   (`analysis/deposit_restart/dr_card_check.py`, figure looked at): K1-K4 HELD.
2. **Merge and release**: `origin/core/deposit-restart` merged at 37eeb029 (one add/add
   conflict on the q0115 manifest, resolved to the closed copy); source identical to
   87da91ef. Builds `.work/build_cpu_v10rc` (5be57988) and `.work/build_cpu_mpi_v10rc`
   (8a2f1549). R10 75/75 (core-20261129-085622-8097c58, figure -090456-f4595f2); T10 the
   branch's small decks byte-identical (-090851-ee88c9c, compared by -091042-9a656b9, closed
   failed only because the compare script counts the harness file `inputs.sha256`); Q10
   restart test ALL OK (-090508-c44601d); M10 MPI smoke held (-085809-e7b9aa6). Published
   `scratch/core/exe/core_nrpic_v10/`; changelog section core-v0.10; `interfaces/
   deposit_restart.md` row K filled; branch journal entry 5; branch READY points to the
   release.
3. **C2 first job** (q0114, run core-20261129-041101-63301bc closed as failed: member n16 hit
   the block limit 3200 > 640 at 6.55 M): reader core-20261129-085040-37eeb02 (figure
   looked at). C2a not judged; C2b refuted on the last find, held on the median; C2c refuted
   (shift eta 1 drifts -6e-4 per M, 30-70x the mesh leg); C2d refuted (n16), cost held.
   Second job set up (core-20261129-085244-b19a692, `analysis/c2_os/make_c2b.sh`: n33 =
   18853 particles, l9, l9eta1; smoke tests exit 0) and queued: **q0122** (label
   core-c2-os2, priority 2, 0.8 card-hours, wall 55 min, card build `.work/build_gpu_v09`).
   Prediction C2-OS2 in `JOURNAL.md` (09:00Z).
4. **NEXT_SOURCE.md**: new item 0, ADM mass on spheres in a history file (Track C review S9,
   decision 0056 item 4): place (`z4c/z4c.cpp` 231-244 spheres, `SphericalGrid`, new
   `z4c_adm_mass.cpp`), tests T1-T4, and the offline route (restart + dump on the command
   line + `athena_bin.py`; the integral script itself does not exist). Items 1, 2 marked
   DONE in core-v0.10; their remainder is item 2b.
5. Outbox: orch (clerk), A (release for its reruns), C (ADM mass answer).

## Pending

- **q0122** waiting in the shared queue. When done (`nrpic-queue show q0122`, `sacct -j`):
  `nrpic-run finish <run id>`; extend `analysis/c2_os/c2_read.py` (LINES has n16, n26, n41,
  l7, eta1, l9: add n33 and l9eta1, read both job directories, add the slope over 18-25 M)
  and judge C2a'-C2d' of C2-OS2.
- The branch `core/deposit-restart` keeps its own copy of the q0115 manifest as "submitted";
  the closed copy is on `core/nrpic` (by design: that worktree was not written this session).

## What G2 still lacks (OPEN.md, first section, with costs)

Row 3 (oblate merge + about 4.5 card-hours; prolate needs a ruling), row 4 (window-free
criterion and drift cause: about 1 card-hour plus analysis), C2 (q0122, then the reading;
the gauge leg is the open question), C6 (a verify with the rerun, no card; a waiver for
pre-program directories).

## Files to read first

`STATUS.md`; the last entries of `JOURNAL.md`; `RELEASE-v0.10.md`; `stage/G2/OPEN.md` first
section; `NEXT_SOURCE.md` items 0 and 2b.

## Traps

- **Do not edit a script while a run of it is going** (bash reads scripts as it runs).
- `nrpic-run finish` records a batch job "failed" when any member exits non-zero, also a
  member that stops with status 3 by design; close again with `--status completed` and say
  why (q0115).
- `faces_finder/rerun_compare.py` compares `inputs.sha256` too: a rerun with another build
  always shows that one file differing.
- The queue lists a preempted batch job as done under the old rule: `sacct -j <job>` first.
- `nrpic-run submit` refuses a dirty worktree; `finish` commits by itself.
- The clock: `date -u` (the shell's local time is PST); write journal times from it, not by
  estimate (two headings of this session were a few minutes ahead and were corrected).
  Temporary files: `scratch/core/tmp/`.
