# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-45 lead session of
2026-11-29 (08:46-09:15 UTC): it queued the two members the independent review of the G3 scope
named, ran the offline horizon search on the restart files of the collapsed member, and answered
the review in `scope/SCOPE_G3.md` section 0b (dated).

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3: 80 card-hours, 10.27 used, 4.7 queued. The review
   (`g3/scope_review/SCOPE_REVIEW.md`) blocked production; section 0b of SCOPE_G3 answers B1-B3,
   S1-S10. K1 (f_BH >= 0.95 on mesh A) stays FAILED as written (0.8857); new K1b, K3b, C1b.
2. The horizon deficit of G3A-60 is mostly the finder's default angular grid (ntheta 5, lmax 4):
   0.886 -> 0.942 -> 0.966 -> 0.977 at lmax 4, 8, 12, 16 on the 340 M restart file; nothing passes
   trapped_tol 0.05 (residual floor 0.057 on M/8). Remainder 0.01-0.02 unnamed.
3. The G3 statistic is now f_0 = excised rest mass / sum m (history column 18) against the
   collisionless twin; M_irr enters only if K1b holds.

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued or running

- q0116 G3M4-60: 0.60, seed 1, mesh C (M/4), deck `longruns/inputs/G3M4_tmb01_Z0p6000_N1e6_s1_kin.athinput`,
  1.5 card-hours requested (0.7 expected). Predictions M4.1, M4.2 (JOURNAL entry headed 08:55Z).
- q0117 G3M16-60: 0.60, seed 1, mesh B (M/16), deck `..._G3M16_...`, 6 requested (4.0 expected).
  Predictions M16.1, M16.2. Both on `.work/build_gpu_v09/src/athena`, chain launcher, waiting at
  09:05Z. Their run ids appear in `nrpic-queue list`; outputs under scratch/C-sidm/<run id>/.
  Close each with `nrpic-run finish` (in the background: hashing the restart files takes minutes).

## Key files and runs of this session

- Decks: `longruns/scripts/make_decks_g3c.py` (mesh C and B variants of G3A-60; `--check`).
- Offline search: `longruns/scripts/offline_finder.sh OUT RUNDIR` (cases a-d at 340 M, b at 230,
  240, 600 M; `OFF_SET=angular` gives lmax 12 and 16). Runs C-20261129-085915-d16e623,
  C-20261129-090225-d2723cc. Reader `longruns/scripts/offline_read.py --cases DIR [DIR] --run
  RUNDIR --out OUT` (run C-20261129-090346-4c3c299, fig_offline.png, offline.json).
- Restart file times: the file index is not t/10 (SIGTERM restarts add files); read the time at
  byte offset 232 after the `<par_end>` line (see JOURNAL 09:10Z); after a found search the file
  holds `last_a0_0`, `ah_found_a0_0 = true`, and the finder skips the scan unless
  `fastflow/ah_found_a0_0=false` is given.

## Next, in order

1. When q0116/q0117 end: close; read fates (H1, marker) with `longruns/scripts/g3a_read.py`
   (adapt names); offline search on their restart files nearest t_H + 100 at lmax 4, 8, 12, 16
   (copy offline_finder.sh cases, file names and times from the header); judge M4.1-2, M16.1-2,
   K1b; choose the converged grid (coarsest within 2e-3 of the next).
2. Then, predictions first, priority 2, release build: 0.56 on mesh B with tlim 800 M (8.5
   card-hours); 1b seeds 2, 3 of 0.56 and 0.60 on mesh A (seed files: `longruns/scripts/make_ic_seeds.py
   --maker models --seeds 2 3 --N 1000000 --tag tmb01_Z0p5600` and `..._Z0p6000`); harmonic-slicing
   smoke test of 0.60 on mesh C to 350 M. Decks of later members: decide with orch whether the
   in-run finder grid goes to lmax >= 12 (it would change comparability with 1a).
3. Monoenergetic family (SCOPE_G3 2b, amended in 0b): deck generator from `python/nrpic/st_cluster.py`
   tables; mesh A, seed 1 first.
4. Answers expected: core on `finder-angular-grid-default` and the surface-integral mass; orch on
   whether the grid finding goes to Tracks A, D, F.
5. G2 leftovers (one registered note run): bracket-leg constraint histories in a package figure;
   `note/scripts/schem_ladder.py` labels "turning-point model"; close OPEN.md 'runs' item with
   C-20261129-060708-dd630c3.

## Traps

- Never edit a shell script while a registered run executes it: bash reads the file as it runs
  (this session restored the old bytes until the run ended, then checked out the new version).
- Closing a G3 chain with `nrpic-run finish` hashes tens of GB; run it in the background.
- The finder: `<fastflow> num_horizons = 1` AND `start_time_0`, `stop_time_0` are needed. Its
  default grid under-reads horizons of radius 1-1.4 on M/8 by several per cent (this session).
- History of a run continued in place: later rows replace earlier ones from their first time on.
- Commit with explicit paths, never `git add -A`; nrpic-run commits manifests itself.
- Never kill by pattern; at most 6 cores; temporary files in scratch/C-sidm/tmp/.
