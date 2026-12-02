# HANDOFF of F-hills

State in three lines (2026-12-02 01:50 PST, end of the batch-60 lead session):
- G0 and G1 SIGNED. G2 open. The approved first card entry (ruling 0069 item 4(a): the pair alone at
  m/24 to 80 M) does NOT fit one card (4248 MeshBlocks at t = 0); nothing was entered; options are
  with the orchestrator (outbox `b60-m24-does-not-fit`). Decks of the recommended option are ready.
- Running: q0129 (pair alone at m/12 to 140 M), at 125.12 M, job 6067 pending: finish and read it.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first

1. The orchestrator's answer to `outbox/20261202T093632Z__to-orch__b60-m24-does-not-fit.md`.
   - (a) approved (recommended): enter both members, predictions P60-1 (bound) and a P61 for the
     30-M drift written first: `bin_m16r12.athinput` (about 3 card-hours, a batch or a one-segment
     chain) and `bin_m24r12.athinput` (5.6-6.0 card-hours: chain, priority 5, `--keep-rst 3`; the
     30-M restart is the newest and is kept). Same build as R12/R16n/B/B2 (bc-ak05-gpu, wrapper
     `binary_conv/scripts/athena_keep_trackers_bc.sh`), `--gate G2`, `--package
     tracks/F-hills/binary_conv`; copy the argv shape of q0129 (`harness/bin/nrpic-queue show
     q0129`) with `--exe .../athena_keep_trackers_bc.sh --input <bc-ak05-gpu>` and the deck. At most
     two chains of this owner in Slurm and the queue together (q0129 is one).
   - (d) approved: the D = 1.23 passage ends as a G2 item; go to the clump items (PLAN 4.4).
2. q0129: `harness/bin/nrpic-queue show q0129`; `bash scripts/submit_chain.sh --status
   /data/haiyangw/nrpic/scratch/F-hills/F-20261201-132855-a0e2e04`. When chain/STATUS is DONE:
   `harness/bin/nrpic-run finish F-20261201-132855-a0e2e04` (checksums of about 0.3 TiB: in the
   background, low priority); rerun `stage/review_wave3/b56_pair_alone.py` and `b60_pair_start.py`
   registered; judge P46-1, P46-2's 130-M clause, P46-3 (cost), D56-3's 140-M clause in JOURNAL; add
   the run to `binary_conv/README.md`; DISK.md only if sizes changed (q0129 adds about 4 GB per 1.5 M).

## What batch 60 established (JOURNAL batch 60; every figure read)

- bin_m24 (bin_m12 + one level, members m/24): 4248 MeshBlocks at t = 0 (`athena -m`,
  F-20261202-092437-2f2e1f5), 3977 mean and 4318 max along the measured m/16 track, sweep 4612
  (F-20261202-092257-718e8f9). Card memory goes with max_nmb_per_rank: 58589 MiB at 2400 slots,
  78787 MiB at 3000; one card holds about 3000. No member finer than m/16 of the family fits (m/18
  3828, m/20 4304; F-20261202-092828-b92eb14). PHASE_PLAN's 13-18 card-hours was wrong (29-32).
- Smaller finest region (puncture_radius 1.2 m) fits: bin_m24r12 1966, bin_m16r12 1674 MeshBlocks at
  t = 0 (F-20261202-093606-f5a1485).
- The m/12 - m/16 split is NOT in the initial data (same closed form; horizon masses equal to 5e-6
  at t = 0); it grows from 5-10 M as a drift of the pair's osculating energy (da 0.16 M, de -0.052 at
  30 M) (F-20261202-093342-f81a9ba, F-20261202-093453-5ee7ea6). m/8 departs at once.
- Phase bound fixed (JOURNAL P60-1): 5 deg at every time to 80 M, 0.15 M, 2 M and 0.15 M at the
  first minimum. Expectation: m/16 fails it.
- `stage/G2/PHASE_PLAN.md` section 6, `stage/G2/PLAN.md` section 8 (what G2 lacks), CHECKLIST C2.

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56_pair_alone, b60_pair_start |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| R16n + B + B2 (pair alone m/16, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b56_pair_alone, b60_* |
| R12 + B12 (pair alone m/12) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 (q0129) | B12 RUNNING (125 M) | b56_pair_alone, b60_pair_start |

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN.md section 8, PHASE_PLAN.md section 6, CHECKLIST.md (C2 batch 60, C7 FAIL), VERIFY_RESULTS (quick, batch 56) | the orchestrator's choice; items of PLAN section 8; EVIDENCE/OPEN/STAGE_REPORT; verifier |
| binary_conv | decks bin_m24 (does not fit), bin_m24r12 and bin_m16r12 (proposed, start-tested) | entries after the answer |
| note | v2.1 | v3 after the mesh question is settled |
| DISK.md | written batch 56 | update when q0129 ends |

## Traps

- The finder grid: the new decks state `<fastflow> ntheta 17, lmax 16` (0059 item 1); R12, R16n, B,
  B2 ran puncture_setup's (16, 8): a horizon mass compared across them carries about 2e-4.
- Osculating Newtonian elements from coordinate trackers are not conserved even at m/16 (a falls 12
  per cent by 60 M): read only differences between meshes; before 15 M they are gauge.
- The b56 pair-phase figure's top panel shows the passage after the members merge (137.75 M).
- du's MiB vs decimal bytes: DISK.md states GiB (2^30).
- `continue_chain.sh --reopen` writes a reason text; `CONTINUE_REASON=...` overrides (batch 46). A
  wrapper continuing a chain started with `--keep-rst` must pass KEEP_RST and KEEP_RST_LIST on
  (decision 0070 item 3); no chain of this owner uses retention yet.
- Status files hold repeated rows after restarts; readers keep the last row per time.
- `fastflow/<new parameter>` on the command line of a core-v0.5 restart is FATAL; `-i <file>` works.
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
