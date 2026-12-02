# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-60 lead session of
2026-12-02 (09:18-10:4x UTC): it entered the 0.52 member on mesh B (q0155), read q0132 (0.56 on mesh
B: collapses; F1 fails on B), answered decision 0069 item 3 (G2's King bracket was measured on two
meshes and stands; candidates for the mesh dependence with their cheapest tests), made both chain
wrappers pass KEEP_RST on, and rewrote DISK.md.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3 open: K1, K1b FAILED as written (scope 0d), F1 FAILED on
   mesh B (scope 0e). About 41.2 of 80 G3 card-hours left after q0155's request (24.83 used).
2. Brackets per mesh (b = 0.1): C (M/4) above 0.60; A (M/8) (0.56, 0.60), seeds 1, 2; B (M/16) below
   0.56. No two successive meshes overlap, so (decision 0069 item 3) no G3 statistic that depends on
   the threshold's location is stated, step 2 (Kn scan) waits. Table: JOURNAL 2026-12-02T09:40Z.
3. The threshold falls with each halving of the cell toward the binding-energy maximum 0.5404.
   Causes not named; candidates (a) cells across H_c, (b) level faces in the matter (the root-level
   cap of 0064 item 5 does NOT act: deposit_adaptive false), (c) gauge, (d) noise per central cell.

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued or running (shared queue)

- q0155 G3M16-52 (0.52, mesh B, seed 1, tlim 800 M, release card build core-v0.10, priority 5, about
  10 segments, 10 card-hours requested, `--keep-rst 3 --keep-rst-list 0,3,...,90`): waiting. Deck
  `longruns/inputs/G3M16_tmb01_Z0p5200_N1e6_s1_kin.athinput` (make_decks_g3d.py --only-b52).
  Prediction Q52B (JOURNAL 2026-12-02T09:22Z): stable to 800 M, about 60 per cent; Q52B.2 if it
  collapses, t_c > 300 M. It reads into scope 0e (B's lower bracket end).
- q0135 G3A-60-s3 (0.60, mesh A, seed 3, 600 M): running (job 6062 at 09:18Z), run
  C-20261202-062548-73b597c; prediction Q60S3 (JOURNAL 2026-12-01T13:17Z). Reads into F1 on A.
- When a chain ends: `ionice -c2 -n7 nice harness/bin/nrpic-run finish <run>` in the background
  (NOT idle class: under load it hashed at 25 MB/s), then
  `g3a_read.py --out ... <label>:<Z0>:<run> ...` beside the members of the bracket table.
- Not queued (chain limit 0064 item 6): G3A-56-s3 (deck ready), the card cause test (d) (request B in
  outbox 20261202T094238Z).

## Key files and runs of this session

- JOURNAL 2026-12-02 entries 09:22Z (Q52B), 09:25Z (WD outcome, OF56B/AD56B predictions), 09:39Z (G2's
  King bracket; cause candidates), 09:40Z (q0132 read, bracket table), and the session entry.
- `scope/SCOPE_G3.md` section 0e, `stage/G3/OPEN.md`, `stage/REVIEW-wave3.md` section 24, `DISK.md`,
  `RISKS.md` 36-38, outbox 20261202T094238Z (to orch: two requests).
- Scripts: `longruns/scripts/make_decks_g3d.py` (--only-b52), `continue_chain.sh` and `seq/qitem.sh`
  (retention passed on), `wrapper_drytest.sh`, `of56b.sh`, `of56b_read.py`, `ct_test.sh`, `ct_read.py`.
- Runs: dry test C-20261202-092457-ef73e7d; reader C-20261202-093943-a7d61a7; offline 370 M
  C-20261202-094001-9a8f1af with reader -094940-d68edb1 (OF56B refuted as worded: reason 6 at lmax 32;
  AD56B held: ADM 1.0009-1.0010 on B); disk C-20261202-094102-2339b69, -094114-cdcc86a; close of q0132
  (C-20261201-175551-8a611f0, closed 10:04Z: 296 outputs, 113 GB, 5.3544 card-hours); test CT C-20261202-095208-d06a14f
  (reader -100050-d832c84; the first start -095135-1ff302f was stopped: load above 110).

## Next, in order

1. q0155 and q0135: close and read (above); record B's bracket and seed 3 in scope 0e and OPEN.md.
2. Test CT at t = 0 is done (JOURNAL 10:01Z): the deposited source is the same on A and B to 1 per
   cent, no face step, |H| on B about sqrt(8) times A's (noise per cell). Next on processors: the same
   one-cycle dumps (`longruns/scripts/ct_test.sh` pattern, `ct_read.py` with bins of A's cell) from
   A's and B's restart files at 50, 100, 150 M (before B's collapse at 259 M): does the central E or
   the lapse depart between the meshes, and when? Prediction first; two cores when the load is above
   110 (check `uptime` BEFORE starting).
3. The orchestrator's ruling on requests A (what G3 delivers with disjoint brackets) and B (test (d)).
4. G2 leftovers: bracket-leg constraint histories figure; schem_ladder labels; OPEN.md 'runs'.

## Traps

- Never edit a shell script while a registered run executes it (bash reads it as it runs).
- Restart file numbers drift from t/10 by one per wall-clock stop; read the time at byte 232 after
  `<par_end>` (`scratch/C-sidm/tmp/rst_times.py`).
- An offline case with `flow_iterations_0` below the deck's `polish_iterations_0` (100) is refused.
- A found search writes `ah_found_a0_0 = true` into later restart files: scans need
  `fastflow/ah_found_a0_0=false` (offline_grid.sh sets it).
- `--package tracks/C-sidm/longruns` entries are refused by the dispatcher if longruns is dirty when
  they are dispatched: commit longruns edits at once while q0155 waits.
- Journal times: take them from `date -u` when writing (twice this session they were written ahead
  and corrected).
- Commit with explicit paths; nrpic-run commits manifests itself; never kill by pattern; at most 6
  cores; temporary files in scratch/C-sidm/tmp/.
