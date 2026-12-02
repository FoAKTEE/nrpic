# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-63 lead session of
2026-12-02 (12:22-13:0x UTC): it closed and read q0135 (0.60 on mesh A, seed 3: collapses), entered test
(d) of decision 0072 item 3 (q0164), read the horizon at t_H + 100 offline at ntheta 33 and 65, and read
core's record of the mass on coordinate spheres (branch core/tracks-acf) through a collapse on
processors.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3 open: K1, K1b FAILED as written (scope 0d), F1 FAILED on mesh
   B (scope 0e). 26.65 of 80 G3 card-hours used; 13 requested by the two waiting entries.
2. Brackets per mesh (b = 0.1): C above 0.60; A (0.56, 0.60): 0.56 stable in seeds 1, 2, 0.60 collapses
   in seeds 1, 2, 3; B below 0.56. No overlap, so no location-dependent G3 statistic; step 2 (Kn scan)
   waits for the orchestrator's ruling after test (d) and q0155 (0072 item 3).
3. Horizon masses are quoted with their quadrature: 1.0003 (ntheta 33, trapped) and 1.0066 (ntheta 65,
   not trapped, above the ADM mass) at t_H + 100 on A; M_irr enters no G3 number (scope 0b, 0d, 0f).

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued (shared queue), nothing running

- q0164 G3A-56-N8 (test (d): 0.56 on mesh A at N = 125000, seed 1, tlim 600 M, release card build
  core-v0.10, priority 2, 3 card-hours requested, no retention, about 67 GB): waiting. Deck
  `longruns/inputs/G3A_tmb01_Z0p5600_N125k_s1_kin.athinput` (make_decks_g3e.py, particle file
  C-20261202-122420-072e792). Prediction QD (JOURNAL 2026-12-02T12:25Z): stable to 600 M, about 55 per
  cent; QD.2 if it collapses, t_c later than B's 258.89 M. Reads into decision 0072 item 3.
- q0155 G3M16-52 (0.52 on mesh B, 800 M, priority 5, about 10 segments, `--keep-rst 3 --keep-rst-list
  0,3,...,90`): waiting. Prediction Q52B (JOURNAL 2026-12-02T09:22Z). Reads into scope 0e.
- When a chain ends: `ionice -c2 -n7 nice harness/bin/nrpic-run finish <run>` (q0135's 74 GB closed in
  about 6 minutes this time), then `g3a_read.py --out ... <label>:<Z0>:<run> ...` beside the members of
  the bracket table (command of run C-20261202-123031-9ed870f).
- Not entered (chain limit 0064 item 6: two held): G3A-56-s3 (deck ready); request A in outbox
  20261202T124935Z asks whether it is still wanted.

## Key files and runs of this session

- JOURNAL 2026-12-02 entries 12:25Z (QD, SM3), 12:32Z (q0135 read; OF60S3 and MR predictions), 12:48Z
  (outcomes), and the session entry.
- `scope/SCOPE_G3.md` section 0f, `stage/G3/OPEN.md`, `stage/REVIEW-wave3.md` section 25, `RISKS.md`
  36, 39, 40, `DISK.md` (q0135 74 GB, test (d) about 67 GB), outbox 20261202T124919Z (to core: the
  record through a collapse, needs a-c) and 20261202T124935Z (to orch: report, requests A and B).
- Scripts: `longruns/scripts/make_decks_g3e.py`, `mr63.sh` (finder + shells + core's record, six
  cores), `mr_read.py`; `offline_grid.sh` takes "<lmax>n<ntheta>" grid tokens (e.g. 32n65).
- Runs: CT2 C-20261202-125201-313d543 with reader -125622-7ab9313; IC C-20261202-122420-072e792; smoke C-20261202-122559-06acfd0; close of q0135
  (C-20261202-062548-73b597c, 1.8192 card-hours); reader C-20261202-123031-9ed870f; processor readings
  C-20261202-123238-6ec5877 (12 cases; each wrote a 1.1 GB restart file at its end, superseded);
  reader C-20261202-124746-a7801f4.

## Next, in order

1. q0164 and q0155: close and read (above); record in scope 0e/0f and OPEN.md; post to orch (0072 item 3
   rules after both).
2. Cause test CT2 is DONE (JOURNAL 13:00Z; ct2_test.sh, ct2_read.sh; runs C-20261202-125201-313d543,
   -125622-7ab9313): B's centre is denser than A's from 50 M on (3, 5, 12 per cent at 50, 100, 150 M),
   no level-face step. (a) and (d) remain; q0164 separates them. If q0164 stays stable, design a test of
   (a) (prediction first) and propose it to the orchestrator.
3. The orchestrator's rulings on requests A and B; core's OS entry with the record (0073 item 3) and the
   record's release (card check q0163).
4. G2 leftovers: bracket-leg constraint histories figure; schem_ladder labels; OPEN.md 'runs'.

## Traps

- Never edit a shell script while a registered run executes it (bash reads it as it runs).
- Restart file numbers drift from t/10 by one per wall-clock stop; read the time at byte 232 after
  `<par_end>` (`python3 scratch/C-sidm/tmp/rst_times.py <rundir>`).
- An offline case with `flow_iterations_0` below the deck's `polish_iterations_0` (100) is refused.
- A found search writes `ah_found_a0_0 = true` into later restart files: scans need
  `fastflow/ah_found_a0_0=false` (offline_grid.sh sets it).
- A one-cycle processor case from a restart file writes a 1.1 GB restart file at its end (output2 at
  the last cycle); budget the disk for it.
- `--package tracks/C-sidm/longruns` entries are refused by the dispatcher if longruns is dirty when
  they are dispatched: commit longruns edits at once while q0155 and q0164 wait.
- Journal times: take them from `date -u` when writing (written ahead three times this session and
  corrected in the following commits).
- Commit with explicit paths; nrpic-run commits manifests itself; never kill by pattern; at most 6
  cores; temporary files in scratch/C-sidm/tmp/.
