# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-56 lead session of
2026-12-02 (05:34-06:2x UTC): it closed and read three G3 chains (mesh C, two seed-2 members on mesh
A), ran two processor tests that separate the horizon finder from the mesh on mesh B (FM, FV),
wrote DISK.md and stage/G3/OPEN.md, and posted to core and the orchestrator.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3: 80 card-hours, 19.48 used, 9.83 reserved, 50.69 left.
   K1 and K1b FAILED as written (scope 0b, 0d): the irreducible mass enters no G3 number.
2. Bracket (0.56, 0.60) holds on mesh A (M/8) in seeds 1 and 2. M/4 (mesh C) does not collapse 0.60
   in 600 M and leaves the series. On M/16 (mesh B) 0.60 collapses and 0.56 (q0132, running) shows a
   found horizon from 268 M: if confirmed at close, F1 fails on mesh B (threshold moves with mesh).
3. Finder or mesh on B: the mesh. The finder converges on a vacuum M/16 horizon (FV); on the cluster
   slices the flow lands on the round-sphere zero (FM); B's expansion field is rough at its cell scale.

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued or running (shared queue; release card build core-v0.10)

- q0132 G3M16-56 (0.56, mesh B, tlim 800 M, finder lmax 32 every 2 M): run C-20261201-175551-8a611f0;
  six segments done (731.9 M of 800 M, events.log), segment 7 pending as Slurm job 6053 (one
  more segment, about 0.4 card-hours).
  When chain/STATUS is DONE: `nrpic-run finish C-20261201-175551-8a611f0` in the background (hashes
  about 86 GB, 10-15 min), then `g3a_read.py --out ... G3M16-60:0.60:C-20261129-140759-a5946b3
  G3M16-56:0.56:C-20261201-175551-8a611f0`; judge Q56B (JOURNAL 2026-12-01T13:17Z) and F1 on B.
  If a Slurm place is needed, this chain is the one to give up first (its fate is decided): touch
  its chain/STOP so it ends after the running segment.
- q0135 G3A-60-s3 (0.60, mesh A, seed 3, 600 M): waiting; prediction Q60S3 (JOURNAL 2026-12-01T13:17Z).
- Not queued (chain limit, 0064 item 6: two chains in Slurm and queue together): G3A-56-s3 (deck
  `longruns/inputs/G3A_tmb01_Z0p5600_N1e6_s3_kin.athinput`, smoke-tested), and the proposed 0.52 on
  mesh B (no deck yet; make_decks_g3d.py with the 0.52 table).

## Key files and runs of this session

- `stage/G3/OPEN.md` (lacks item by item, card-hours), `scope/SCOPE_G3.md` section 0d, `DISK.md`,
  `stage/REVIEW-wave3.md` section 23, outbox 20261202T061631Z (to core, to orch).
- Scripts: `longruns/scripts/fm_test.sh`, `fm_scan.sh`, `fm_read.py`, `fv_test.sh`, `fv_read.py`;
  `offline_grid.sh` gained OFF_SCAN (scan parameters) and OFF_PAR (cases at a time);
  `disk/disk_list.sh`, `disk_join.py`, `disk_thin.py`.
- Runs: readers C-20261202-054425-1e35f25 (mesh C), -061318-0c96000 (0.60 s2), -061538-07ab5bb (0.56
  s2); FM C-20261202-054027-d9e087b (mesh C scans, ADM on B; its scan cases failed), -055316-dc12714
  (scans), -055741-b74fee2 (reader); FV -055700-272d9c8, -061412-8e5f5ae; disk -054413-f023ac3,
  -054541-6b417a8.

## Next, in order

1. q0132 ends: close, read, Q56B, F1 on mesh B; record in SCOPE_G3 0d and OPEN.md.
2. The orchestrator's ruling on F1 per mesh (request in outbox to orch): 0.52 on mesh B (about 8.6
   card-hours) or another route; then G3A-56-s3. Step 2 (Kn scan) only after the review and F1.
3. Processor work while cards wait: F4 deck generator (monoenergetic family, SCOPE_G3 2b); the
   remnant's rough expansion field on B (remnant particles, excision or Z4c noise at M/16; e.g. the
   scan at 340 M on A and B with the remnant particles removed is not possible offline: think first).
4. G2 leftovers: bracket-leg constraint histories figure; schem_ladder labels; OPEN.md 'runs'.

## Traps

- Never edit a shell script while a registered run executes it (bash reads it as it runs).
- Restart file times: index != t/10; read the time at byte 232 after the `<par_end>` line
  (`scratch/C-sidm/tmp/rst_times.py`).
- An offline case with `flow_iterations_0` below the deck's `polish_iterations_0` (100) is refused at
  start-up: set polish_iterations_0 = 0 with a short flow.
- A found search writes `ah_found_a0_0 = true` into later restart files: scans need
  `fastflow/ah_found_a0_0=false`.
- Closing a G3 chain hashes 65-90 GB (6-15 min, more under I/O load): run `nrpic-run finish` in the
  background, one at a time (each commits a manifest).
- Commit with explicit paths; nrpic-run commits manifests itself and refuses a dirty tree; never kill
  by pattern; at most 6 cores; temporary files in scratch/C-sidm/tmp/; write journal times from
  `date -u`, not ahead.
