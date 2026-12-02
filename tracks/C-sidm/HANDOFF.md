# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-71 lead session of
2026-12-02 (23:04Z to about 23:50Z). It closed and read q0164 (test (d) of decision 0072 item 3), decided
between candidates (a) and (d) as 0072 item 3 had set out, withdrew request A, and listed which
statements carry the size of the filter's loss at level faces (decision 0075 item 6).

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3 open: K1 and K1b FAILED as written (scope 0d), F1 FAILED on mesh B
   (scope 0e). 28.05 of 80 G3 card-hours used; q0155 requests 10.
2. Test (d): the 0.56 member on mesh A at N = 125000 collapses (t_c 278.61 M, t_H 288.0 M; at N = 1e6 it
   holds 600 M in two seeds). So candidate (d), particles per cell, carries the difference of the brackets
   (scope 0g). A share of (a) is not excluded: A collapses 19.7 M after B at equal particles per cell.
3. [JUDGEMENT] 0.56 and 0.60 lie past the binding-energy maximum. A fate at 600 M measures growth out of
   the deposit noise, so no bracket at a fixed end time converges. Proposal to orch: t_c against particles
   per cell (outbox 20261202T232432Z, request A').

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued (shared queue)

- q0155 G3M16-52 (0.52 on mesh B, 800 M, priority 5, about 10 segments, `--keep-rst 3 --keep-rst-list
  0,3,...,90`): waiting. Prediction Q52B (JOURNAL 2026-12-02T09:22Z). It reads into scope 0e/0g. When it
  ends, close it first: `ionice -c2 -n7 nice harness/bin/nrpic-run finish <run>` (q0164's close took
  about 35 minutes beside two other closes). Then read it with g3a_read.py and cd_read.py beside the 0.56
  members (commands of runs C-20261202-232055-43ff178 and -232218-234ac53).
- Nothing else is entered or wanted until the orchestrator rules (0080 item 4: no chain while four are in
  Slurm or waiting). G3A-56-s3 is withdrawn (scope 0g).

## Local run

- C-20261202-232039-2b04c0e (offline_grid.sh, six cores): the offline horizon of q0164 at 390 M, cases a,
  g32 (ntheta 33) and g32n65 (ntheta 65). Prediction OF56N8 is in JOURNAL 23:07Z. If its outcome entry is
  missing from the JOURNAL, read `<run>/{a,g32,g32n65}/cc.horizon_status_0.txt`, last row (column 16 for
  g32*), against OF56N8. The run was slow to start: the disk was saturated by three closes.

## Key files and runs of this session

- JOURNAL 2026-12-02 entries 23:07Z (predictions OF56N8, CD, FL), 23:22Z (outcomes), and the session entry.
- `scope/SCOPE_G3.md` section 0g; `stage/G3/OPEN.md`; `stage/REVIEW-wave3.md` section 26; `RISKS.md` 36,
  41; `DISK.md` (batch-71 paragraph); outbox 20261202T232432Z (to orch).
- New reader `longruns/scripts/cd_read.py`: central energy density (probe, history column 14) in 20 M
  blocks against a reference member, and the filter ratio int_E_filtered / int_E - 1 (columns 24 and 9).
- Runs: q0164 C-20261202-165348-9a5f815 (closed, 69.81 GB, 1.40 card-hours); readers
  C-20261202-232055-43ff178 (g3a_read), -232108-484b281, -232153-c8e80ab, -232218-234ac53 (cd_read);
  offline C-20261202-232039-2b04c0e.

## Next, in order

1. The orchestrator's ruling on what G3 delivers (0072 item 3, request A'). If t_c against particles per
   cell is ruled, write the decks (make_decks_g3e.py with `--N`; particle files by make_ic_seeds.py) and the
   prediction first, then enter them at the priority given.
2. q0155: close and read (above); Q52B.
3. B1(c) (scope item S9): wait for core's record in a release, its OS calibration (0073 item 3) and the
   conservative filter option (0075 item 6). Leave the windows around t_c out of the twin difference.
4. G2 leftovers: the bracket-leg constraint histories figure; the schem_ladder labels; OPEN.md 'runs'.

## Traps

- The filter ratio swings by up to 1 after a collapse, because few particles are left. Read it before
  t_c - 10 M (cd_read.py prints both).
- Never edit a shell script while a registered run executes it.
- Restart file numbers can drift from t/10 by one per wall-clock stop. Read the times with
  `python3 scratch/C-sidm/tmp/rst_times.py <rundir>`. q0164 has no drift: cc.000NN.rst is 10 NN M.
- A found search writes `ah_found_a0_0 = true` into later restart files, so scans need
  `fastflow/ah_found_a0_0=false` (offline_grid.sh sets it). A one-cycle processor case writes a 1.1 GB
  restart file at its end.
- The dispatcher refuses `--package tracks/C-sidm/longruns` entries while longruns is dirty: commit at once.
- Take journal times from `date -u` when writing. Commit with explicit paths. nrpic-run commits manifests
  itself. Never kill by pattern. At most 6 cores. Temporary files go in scratch/C-sidm/tmp/.
