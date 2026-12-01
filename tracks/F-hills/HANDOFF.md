# HANDOFF of F-hills

State in three lines (2026-12-01, end of the batch-46 lead session):
- G0 and G1 SIGNED. G2 is open and cannot pass with a verified passage at D = 1.23: the m/12
  member (C + C2) ends in a different fate from the m/16 member (A + A2). Orch is asked what G2's
  passage item is judged on (outbox `b46-g2-passage-fates-differ-between-meshes`).
- Queued: q0129 F-B12-to140 (pair alone at m/12 to 140 M, prediction P46): is m/12 admissible?

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first: q0129 (card, priority 2)

`harness/bin/nrpic-queue show q0129`. A chain (`--launcher chain --gpu-hours 12`) of R12's deck
`binary_conv/inputs/bin_m12.athinput time/tlim=140 output4/dt=1.5
nrpic_resume=scratch/F-hills/F-20261121-153707-1eaa5d4/rst/hills.00006.rst` with the wrapper
`binary_conv/scripts/athena_resume_bc.sh` (real executable bc-ak05-gpu, the core-v0.5 card build of
R12, C, C2, B, B2: one build within the comparison). The run id is made at dispatch (see `show`).
When it ends: `harness/bin/nrpic-run finish <run id>`; add it to `b11_cards.py` RUNS and CHAIN
(`"B12": ["R12", "<key>"]`) and read it with a copy of `b46_two_res.py`'s `pair_alone`; judge
P46-1..3 (JOURNAL batch 46). If P46-1 is refuted (the m/12 pair merges by itself), m/12 is not an
admissible mesh, as m/8 was not, and G2's two-mesh item has one member.

## What batch 46 established (JOURNAL batch 46; figures read)

- C2 to 200 M (F-20261126-131751-89eaff8, closed; 8.10 card-hours): at m/12 the members merge with
  each other at 137.75 M (area mass 0.2445, grid 16/8), M captures nothing, the merged pair is
  bound to M at 5.9-10.3 M. Reader `stage/review_wave3/b46_two_res.py` (F-20261201-124822-9949682).
- Newtonian phase map (F-20261201-124414-d5e5447, `b46_newton_phase.py`): fate constant within
  +-15 deg of the deck's phase; the meshes' pair phases differ by 47-94 deg at 80-120 M.
- Finder grid (0057 item 3; F-20261201-124133-a982379, figure F-20261201-132708-494b444,
  `b46_finder_grid.py`): every mass of this track is on puncture_setup's grid ntheta 16, lmax 8;
  the grid (32, 16) gives +1.7e-4 to +1.9e-4 relative at 110 M (M, m1, m2). NOT DONE: the 200-M
  cases (A2 remnant, C2 merged pair; prediction G46-2). Rerun F-20261201-130045-178e763 failed:
  one case got an outside SIGTERM (about 85 GB resident per case on a loaded machine), the next
  was stopped by the lead at the session's end. Command for the next session (6 threads, about
  8-12 min per case when the disk is quiet): `harness/bin/nrpic-run submit --kind scouting --gate
  G2 --launcher local --cores 6 --purpose ... -- python3 tracks/F-hills/stage/review_wave3/
  b46_finder_grid.py --out '$NRPIC_RUN_DIR' --threads 6 --cases A2@200:G,A2@200:F,C2@200:G,C2@200:F
  --prior /data/haiyangw/nrpic/scratch/F-hills/F-20261201-124133-a982379/b46_finder_grid.json`
  (check `free -g` first: at least 100 GB available).
- Pair phase (F-20261201-130203-a828483, `b46_pair_phase.py`, PP46 met): the meshes agree on
  the pair to about 1 deg until 40 M; the difference grows through the pair's pericentre near 75 M.
- Clump alone: design draft `clump_alone/DESIGN.md` (core's y_c = 0.819 cluster, 1600 cluster
  masses = 200 M_BH, about 0.7 card-hours at M/2) [JUDGEMENT]; no deck yet.

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b34_horizons, b11_passage |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | `nrpic-run finish` was still hashing 608 GB at the session's end (pid 1858541; log scratch/F-hills/tmp/finish-C2-b46.log): if the manifest status is not `completed`, run `harness/bin/nrpic-run finish F-20261126-131751-89eaff8` again (the cache keeps what was hashed) and commit | b46_two_res |
| B2 (pair alone m/16 to 140 M) | F-20261126-052133-10f9a5f | closed; read first in batch 46 | b46_two_res |
| pair alone m/12 to 140 M | q0129 | waiting | P46 |

## Restart files (decisions 0048 item 8, 0053 item 3: nothing deleted)

A2 (0.8 TB), C2 (608 GB, 138 files, newest hills.00144.rst at 200 M). The one-cycle finder tests
now write 6 MB per case (outputs 2-6 turned into 2D slices on the command line).

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN.md (section 6 = batch 46), CHECKLIST.md collected and partly filled | orch's ruling; q0129; gauge leg; clump alone and first clump passage (no deck yet); note v3; verifier; EVIDENCE/OPEN/STAGE_REPORT |
| note | v2.1 | v3 with the two meshes of the passage |
| binary_conv | README state of batch 46 | add q0129's run when it ends |

## Traps

- `continue_chain.sh --reopen` wrote A2's reason text into C2's record ("ended at 186.0 M"); fixed
  in batch 46 (reason names the restart file; `CONTINUE_REASON=...` overrides). C2's record stays.
- A 20-M running mean of the pair's separation is not an orbit average: the pair's period is 140 M.
- The finder's status column 7 (area mass) and the summary's column 3 (mass) differ by 2.1e-7
  after polishing; F42 quoted the summary column. Asked of core.
- History rows off the 0.5-M schedule are final outputs of segments cut by the wall clock.
- `fastflow/<new parameter>` on the command line of a core-v0.5 restart is FATAL; `-i <file>` works.
- Status files hold repeated rows after restarts; readers keep the last row per time.
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
