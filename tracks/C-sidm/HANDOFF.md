# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-44 lead session of
2026-11-29 (05:51-06:40 UTC): it closed and read the six card runs of batch 35 (step 1a of G3
and the heat reruns), updated the G3 scope for its independent review and queued nothing.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). Working toward G3 with 80 card-hours, 10.27 used. The G3
   scope `scope/SCOPE_G3.md` has a dated section 0 (2026-11-29) with what step 1a shows and the
   amendments proposed; an independent reviewer reads it next. Queue no G3 run before that review.
2. Step 1a: the b = 0.1 bracket at N = 1e6, seed 1, M/8 is (0.56, 0.60); the binding-energy
   maximum 0.5404 lies on the stable side (F2 held). The 0.60 member's horizon (found 233 M)
   peaks at M_irr = 0.886 M_ADM with all matter excised, and its accepted surfaces have a residual
   rms(H) M_irr of 0.08-0.11: K1 (f_BH >= 0.95) is at risk on mesh A (RISKS 30).
3. The heat reruns are byte-identical to the core-v0.6 runs: kappa/kappa_1 = 1.0200 +- 0.0036
   reproduced with raw snapshots kept (C-20261129-060708-dd630c3, -060856-4248a2c).

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued or running

Nothing. q0092, q0093, q0096-q0099 are done and closed (JOURNAL 2026-11-29T06:32Z).

## Key files and runs of step 1a

- Reader: `longruns/scripts/g3a_read.py` (registered C-20261129-062957-904ff3d; figure
  `scratch/C-sidm/C-20261129-062957-904ff3d/fig_g3a.png`). Members: G3A-52
  C-20261128-150913-51d43ec, G3A-C -074030-b15f0fe, G3A-56 -140309-671b7ff, G3A-60
  -155317-6cf328f. Their restart files every 10 M are in `<run>/rst/` (about 78 GB each).
- Heat: `longruns/scripts/hr_compare.py`; reductions C-20261129-060432-4fc281c, -060617-8d34351.

## Next, in order

1. Read the independent review of SCOPE_G3.md (orch outbox) and apply it (dated amendments).
   Then, predictions first in JOURNAL, queue (priority 2, release card build in force, no
   deposit_adaptive): 1b seeds 2 and 3 of 0.56 and 0.60 on M/8 (4 x 2.7 card-hours; seed files:
   `longruns/scripts/make_ic_seeds.py --maker models --seeds 2 3 --N 1000000 --tag tmb01_Z0p5600`
   and `..._Z0p6000`, about 4 minutes each on one core); 1c both on M/16 (6.4 + 4.0); 1c' 0.60 on
   M/4 (0.7); optional 0.58 on M/8 (2.7). Decks: a variant of `make_decks_g3a.py` with seed and
   mesh arguments; fix its header comment (it still names the King template; keys are right);
   from core-v0.9 add `trapped_tol_0 = 0.05`. Smoke-test every new deck
   (`longruns/scripts/smoke_g3a.sh`): the finder must write `cc.horizon_status_0.txt`.
2. Processor check of the horizon residual (prediction first): continue G3A-60 from
   `rst/cc.00030.rst` (and a later one) with the core-v0.9 processor build
   (`.work/build_cpu_v09/src/athena` or `scratch/core/exe/core_nrpic_v09/athena_cpu_omp`) for a
   cycle or two with `fastflow/trapped_tol_0=0.05 fastflow/start_scan_0=16` on the command line
   (restart_parameters.md); read status columns 16-18. Answer from core expected on the outbox
   question `g3a-horizon-residual-mass-deficit`.
3. Monoenergetic bracket (SCOPE_G3 2b): deck generator from `python/nrpic/st_cluster.py` tables.
4. G2 leftovers (need one registered note run): bracket legs' constraint histories in a package
   figure; `note/scripts/schem_ladder.py` labels "turning-point model" -> "model at the
   binding-energy maximum"; close OPEN.md's 'runs' item with C-20261129-060708-dd630c3.

## Traps

- Closing a G3A chain with `nrpic-run finish` hashes about 90 GB and takes about 10 minutes; run
  it in the background and do something else.
- The finder: `<fastflow> num_horizons = 1` AND `start_time_0`, `stop_time_0` are needed (the
  defaults never search). A v0.8 "found" means the mass rule only; read the residual
  sqrt(hrms) * M_irr of the summary file (column 9 is the mean of H^2).
- History of a run continued in place: later rows replace earlier ones from their first time on
  (nseries.py and g3a_read.py do this).
- Commit with explicit paths (`git commit -- <paths>`), never `git add -A`; nrpic-run commits
  manifests itself (wait while `/data/haiyangw/nrpic/.git/worktrees/C-sidm/index.lock` exists).
- `nrpic-ctx post --type` takes info, request, proposal, interface-change, blocker, kb-request.
- Never kill by pattern; at most 6 cores; temporary files in scratch/C-sidm/tmp/.
