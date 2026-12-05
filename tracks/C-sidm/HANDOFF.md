# HANDOFF of C-sidm

For a reader with no memory of the last session. That session was the batch-77 lead session of
2026-12-05 (16:03Z to about 16:30Z). It closed and read q0155 (the 0.52 member on mesh B to 800 M), wrote
G3 as decision 0082 redefined it (scope/SCOPE_G3.md section 0h: t_c against particles per cell on mesh A,
law L1 with numbers before the runs), entered the members at N/4 and N/2, and wrote the Delta run list.

State in three lines:
1. G0, G1, G2 signed (coord/GATES.md). G3 open and redefined (0082): t_c(N) of the 0.56 member on mesh A.
   36.03 of 80 G3 card-hours used; q0181 and q0182 request 3 each.
2. q0155: 0.52 holds 800 M on mesh B (Q52B held; nothing trapped offline at 800 M). Members below the
   binding-energy maximum are stable on A and B; those past it collapse at times set by particles per cell.
3. Known on mesh A for 0.56: N/8 t_c 278.61 M (q0164); N stable to 600 M (seeds 1, 2). L1 then needs
   t_c(N/4) >= 385.8 M and t_c(N/2) >= 492.9 M (scope 0h); prediction PPC (JOURNAL 16:13Z) expects L1 refuted.

Owner: C-sidm. Branch: `track/C-sidm`. Worktree: `/data/haiyangw/nrpic/wt/C-sidm`.
Start with:
`cd /data/haiyangw/nrpic/wt/C-sidm && git merge --no-edit main && git status --short && harness/bin/nrpic-ctx inbox && harness/bin/nrpic-queue list --owner C-sidm && test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

## Card runs of this owner (shared queue)

- q0181 G3A-56-N4: run C-20261205-162439-c71aa28, job 6254 (submitted by the dispatcher 16:24Z), deck
  `longruns/inputs/G3A_tmb01_Z0p5600_N250k_s1_kin.athinput`, mesh A, 800 M, about 3 segments, 3 card-hours
  requested, about 36 GB. Output: scratch/C-sidm/C-20261205-162439-c71aa28/ (chain/events.log, cc.*).
- q0182 G3A-56-N2: run C-20261205-162440-7a2af1e, job 6255, deck `..._N500k_s1_kin.athinput`, about 4
  segments, 3 requested, about 39 GB. Output: scratch/C-sidm/C-20261205-162440-7a2af1e/.
- Both: release card build core-v0.10 (the series' build; never mix releases), `--keep-rst 3` with the list
  0,3,...,90. They are the two chains this owner may have; enter nothing else while they run.
- What reads them: close each first (`ionice -c2 -n7 nice harness/bin/nrpic-run finish <run>`; q0155's took
  about 20 minutes), then `g3a_read.py` (labels G3A-56-N4:0.56:<run>, G3A-56-N2:0.56:<run>, beside
  G3A-56-N8:0.56:C-20261202-165348-9a5f815 and G3A-56:0.56:C-20261128-140309-671b7ff) and `cd_read.py --ref
  A-56-s1`; judge PPC.1, PPC.2, PPC.L1, PPC.H and the clauses of scope 0h; offline horizon of a collapsed
  member at t_H + 100 with `offline_grid.sh ... 32 "32 32n65"` (32 cycles per M on mesh A).

## Local runs

- None running. This session's: offline horizon C-20261205-160519-1237419 and its figure -160957-aef541e;
  readers -161012-6da7ff3, -161024-3e2472f; particle files -160656-8c51476; smoke test -161216-39336cb.

## Key files of this session

- JOURNAL 2026-12-05 entries 16:05Z (predictions), 16:11Z (outcomes), 16:13Z (prediction PPC), session entry.
- `scope/SCOPE_G3.md` 0h; `stage/G3/OPEN.md` (item C-PPC); `stage/REVIEW-wave3.md` section 27; RISKS 36, 42,
  43; DISK.md (batch-77 paragraph); outbox 20261205T162454Z (to orch: requests A, B).
- `longruns/scripts/make_decks_g3e.py` (now --N, --icdir, --tlim; still writes the N/8 deck byte for byte).
- `longruns/lists/delta_ppc.list`: the series N/8 to 4N on mesh A to 1200 M as one 48-hour A100 job on Delta
  (plan; estimates; STATUS.md "delta").

## Next, in order

1. q0181, q0182: close, read, judge (above). Then scope 0h's verdict on L1 and the table t_c(N).
2. The orchestrator's answers: request A (does G3 go to review after q0181/q0182 or after the Delta series)
   and B (the Delta list in HANDOFF-DELTA section 7 step 4).
3. B1(c) (S9): core's mass record is a mass only on large spheres before the gauge passage (core outbox
   20261204T132537Z); waits for the conservative filter; windows around t_c left out.
4. Small: g3a_read.py panel (d) legend says "no horizon to 600 M" for every stable member (fix the string
   from t_end); G2 leftovers (bracket-leg constraint figure, schem_ladder labels, OPEN.md 'runs').

## Traps

- The filter ratio swings by up to 1 after a collapse. Read it before t_c - 10 M (cd_read.py prints both).
- Never edit a shell script while a registered run executes it; never edit the package while a local run of
  it is registered (commit first: the dispatcher refuses `--package tracks/C-sidm/longruns` while it is dirty).
- Restart file numbers drift from t/10 by one per wall-clock stop. Read the times with
  `python3 scratch/C-sidm/tmp/rst_times.py <rundir>` (q0155: cc.00090.rst is 800 M).
- A found search writes `ah_found_a0_0 = true` into later restart files; offline_grid.sh clears it.
- Take journal times from `date -u` when writing (two headers of this session were first estimated and then
  corrected). Commit with explicit paths. nrpic-run commits manifests itself. Never kill by pattern. At most
  6 cores. Temporary files in scratch/C-sidm/tmp/.
