# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-01 13:25Z, batch 46, session core-lead-46): a round without AthenaK source
change. Release core-v0.10 is on main (tag on 87da91ef). Gate G2 of core is NOT met
(CHECKLIST 14 PASS, 4 FAIL: C1, C2, C6, C7). A separate source session of core works on
branch `core/noise-tensor` (decision 0057 item 5, slot 7): do not touch
`athenak/src/scalar_field/` or that branch from the lead.
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-01 12:33Z)

1. **q0122 (C2 second job)** closed (job 5835 COMPLETED, run core-20261129-104950-05a1a89).
   `analysis/c2_os/c2_read.py` now reads several job directories (`--run A B`), lines n16,
   n26, n33, n41, l7, l9, eta1, l9eta1, slopes over 18-25 M, block counts and card time from
   the logs, judgements C2a'-C2d'. Reader run core-20261201-123725-1e1c64f (figure looked
   at). Outcome: C2a' and C2b' hold as written, C2d' holds; but level 9 of the l9 lines
   covers only |x_i| < 0.61 M (inside the horizon at 1.27 M; history column nmb, block model
   reproduces 456 and 512), so C2c' (does the eta1 drift fall with the mesh) has no
   conclusion. The eta1 drift starts before excision (19.03 M).
2. **Third C2 job queued: q0131** (label core-c2-os3, priority 2, 0.4 card-hours, wall
   45 min, card build `.work/build_gpu_v09`; list from set-up run
   core-20261201-124749-e2d212e, `analysis/c2_os/make_c2c.sh`): n41eta1 (4N, eta 1) and h7
   (radius rule `radius_1_rad 1.35, radius_1_reflevel 7` in a deck copy, because a fresh
   start refuses a command-line name its input lacks; first set-up try
   core-20261201-124244-6a3f30a failed on that). Prediction C2-OS3 in the journal.
3. **V10** (decision 0057 item 1): `.work/build_cpu_v10` = `core_nrpic_v10/athena_cpu` on 75
   of 75 items (core-20261201-123540-b455ed1, figure -125700-9e390ec); RELEASE-v0.10.md
   section added.
4. **Finder grid** (decision 0057 item 3): defaults ntheta 5, lmax 4 (`fastflow.cpp` 59-61).
   Test FG on Track D's V-1L dumps (core-20261201-125949-0be431b, `analysis/finder_grid/
   grid_probe.py`, figure looked at): area mass 0.99526, 1.00008, 1.00082, 1.00103 at (5,4),
   (9,8), (13,12), (17,16); same surface, different area. Recommended 17/16 plus an offline
   repeat on (21,20): `interfaces/finder_stop.md` section 8 (with the READY text for the next
   release). Outbox to all and to orch (20261201T132241Z). NEXT_SOURCE item added (where the
   area is lost).
5. **OPEN.md** first section rewritten: C1, C7 (rows 3, 4), C2, C6, each with what closes it
   and its cost; CHECKLIST C2 evidence updated.

## Pending

- **q0131** waiting in the shared queue. When done: `nrpic-queue show q0131`, `sacct -j
  <job>`, `nrpic-run finish <run id>`; add `h7` and `n41eta1` to `LINES` in `c2_read.py`
  (and the particle count 36137 for n41eta1 in panel c; h7 is N = 9328 on the mesh axis);
  run it with `--run` on the three job directories (core-20261129-041101-63301bc,
  core-20261129-104950-05a1a89, and q0131's); judge C2e, C2f, C2g.
- Next member after q0131: h8 (radius rule to level 8, model 1240 blocks, about 0.87
  card-hours to 25 M: needs a chain or tlim 22 M), then h8eta1 if n41eta1 keeps the drift.

## Files to read first

`STATUS.md`; the last entries of `JOURNAL.md`; `stage/G2/OPEN.md` first section;
`interfaces/finder_stop.md` section 8; `NEXT_SOURCE.md` last item.

## Traps

- **The radius rule and other parameters the deck lacks**: a fresh start refuses them on
  the command line; put them into a deck copy (as `make_c2c.sh` does).
- **num_levels does not refine the horizon** in the OS deck: the Loehner criterion refines
  the centre; to refine the horizon use a radius rule (block model in `make_c2c.sh`).
- **nrpic-run hashes every input file**, also 2.6 GB restart files: a local run with two of
  them takes about 6 minutes before its directory appears. Do not start a second copy
  (this session did by mistake and killed it by PID before it registered).
- `nrpic-run finish` records a batch job "failed" when any member exits non-zero, also a
  member that stops with status 3 by design; close again with `--status completed`.
- `faces_finder/rerun_compare.py` compares `inputs.sha256` too.
- The clock: `date -u`; write journal times from it or from commit times, not by estimate
  (two headings of this session were first written ahead and corrected).
  Temporary files: `scratch/core/tmp/`.
