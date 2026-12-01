# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-46 lead session of
2026-12-01 (12:33-13:4x UTC): it continued the cut chain of q0116, closed and read q0117, ran
the offline horizon search over the finder's angular grid on meshes A and B, tried the offline ADM
mass in shells, checked the G2 package against ruling 0057 item 3, and queued four G3 members.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3: 80 card-hours, 15.13 used, about 18-22 queued. K1
   stays FAILED as written; K1b holds on mesh A only (deficit -0.0006 at lmax 32), open on B and C.
2. The 11 per cent horizon deficit of step 1a is the finder's grid: G3A-60 at 340 M reads 0.886
   (lmax 4) ... 0.998 (28), 1.0006 (32), 1.0023 (36); ADM mass in shells 1.0012. Converged grid by
   SCOPE_G3 0b: ntheta 33, lmax 32 (set in every new deck, search every 2 M).
3. On mesh B (M/16) the shear flow stalls (reason 6) at lmax 4-28 offline and, in-run at lmax 4,
   after 272 M; with 2000 iterations lmax 32 converges at 0.9642 (290 M), 0.036 below mesh A on
   the same grid: K1b fails on B on that reading (OB.7). Asked core (outbox 20261201T132107Z).

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Queued or running (shared queue; release card build core-v0.10 unless said)

- q0123 G3M4-60-cont: `longruns/scripts/continue_chain.sh C-20261129-104548-586c485 2` continues
  q0116 (0.60, mesh C, core-v0.9 card build) from rst/cc.00054 (532.75 M) to 600 M; prediction
  CQ.1; then read M4.1, M4.2 (JOURNAL 2026-11-29T08:55Z) with g3a_read.py and offline_grid.sh
  (mesh C: 16 cycles per M) at t_H + 100; close with `nrpic-run finish` in the background.
- q0132 G3M16-56 (0.56, mesh B, 800 M, 10 card-hours asked), q0133 G3A-60-s2, q0134 G3A-56-s2,
  q0135 G3A-60-s3 (mesh A, 600 M, 4 asked each). Predictions Q56B, Q56S2, Q60S2, Q60S3 (JOURNAL
  2026-12-01T13:17Z), judged against F1 (SCOPE_G3 section 5). Run ids appear in `nrpic-queue list`.
- The fifth member G3A-56-s3 (deck `longruns/inputs/G3A_tmb01_Z0p5600_N1e6_s3_kin.athinput`,
  smoke-tested by type) is NOT queued: queue it when one of the four ends (at most four at a time).

## Key files and runs of this session

- `longruns/scripts/continue_chain.sh` (cut chain in place, one job, manifest record);
  `offline_grid.sh OUT RUNDIR RST T CYCLES_PER_M "lmax list"` (OFF_EXTRA, OFF_NOA);
  `grid_fig.py` (figure C-20261201-132541-b74dda5); `adm_shell.py`, `adm_dump.sh` (ADM mass in
  shells, C-20261201-125719-05de10b); `make_decks_g3d.py --lmax 32 --seedrun56 ... --seedrun60 ...`;
  `smoke_g3d.sh` (SM2.1, C-20261201-132059-18a35fa).
- Offline grid runs: mesh A C-20261201-125625-4f54979, -130613-5c0c582; mesh B
  C-20261201-123803-2294019 (290 M), -125618-d3f9ef5 (270 M), -131455-c5ea121 (OB.7, 2000 it.);
  G2 N6b344 C-20261201-130659-3e811b4. q0117 reader C-20261201-125629-810b6d6.
- Seed files: C-20261201-124023-f20a6b3 (0.56), -124029-930d91f (0.60), s2/ and s3/.
- SCOPE_G3 section 0c; stage/G2/OPEN.md last section; REVIEW-wave3 section 22.

## Next, in order

1. q0123 ends: close, M4.1/M4.2, offline grid at t_H + 100 (lmax 4-32) and at the latest restart
   file whose in-run search was found (the flow may stall as on B); K1b over C, A.
2. Mesh B: core's answer on the stalled flow; until then mesh-B fates by H1 and the lapse marker,
   no mesh-B horizon mass. Then trapped_tol (SCOPE_G3 0b: three times the median residual on B).
3. As 1b/1c members end: close, g3a_read.py, F1; queue G3A-56-s3; then the monoenergetic family
   (SCOPE_G3 2b) deck generator.
4. ADM-shell route: give core adm_shell.py as test material; fix the x-tick labels of
   fig_adm_shell.png; a G3 claim may use M_ADM(100-200 M) as the divisor.
5. G2 leftovers: bracket-leg constraint histories figure; schem_ladder labels; OPEN.md 'runs'.

## Traps

- Never edit a shell script while a registered run executes it (bash reads it as it runs).
- Restart file times: index != t/10; read the time at byte 232 after the `<par_end>` line.
- `nlim` for a one-cycle offline case is t x cycles-per-M + 1 (A 32, B 64, C 16 per M).
- A found search writes `ah_found_a0_0 = true` into later restart files: scans need
  `fastflow/ah_found_a0_0=false`.
- Closing a G3 chain hashes tens of GB: run `nrpic-run finish` in the background.
- Commit with explicit paths; nrpic-run commits manifests itself; never kill by pattern; at most
  6 cores; temporary files in scratch/C-sidm/tmp/.
