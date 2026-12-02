# HANDOFF of F-hills

State in three lines (2026-12-01 22:00 PST, end of the batch-56 lead session):
- G0 and G1 SIGNED. G2 open: the m/12 mesh is not admissible for the pair (its pair ALONE splits from
  m/16 by most of the passage's phase), m/16's own error is unknown, the fate at D = 1.23 is verified
  on no mesh (ruling 0059 item 3(a)). The plan for the phase error is `stage/G2/PHASE_PLAN.md`.
- Running: q0129 (pair alone at m/12 to 140 M), read to 105 M; finish and judge it when it ends.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first: q0129 (card chain, priority 2)

`harness/bin/nrpic-queue show q0129`; `bash scripts/submit_chain.sh --status
/data/haiyangw/nrpic/scratch/F-hills/F-20261201-132855-a0e2e04`. Run F-20261201-132855-a0e2e04
(label F-B12-to140): R12's deck `binary_conv/inputs/bin_m12.athinput` continued from R12's restart 6
(21.06 M) to tlim 140 with the core-v0.5 card build bc-ak05-gpu (wrapper
`binary_conv/scripts/athena_resume_bc.sh`). At 21:30 PST: 8 segments COMPLETED (jobs 5998-6043, 6.68
card-hours, 10.5-10.7 M each), stopped at 105.18 M, job 6050 pending; about 3-4 more segments.
When chain/STATUS is DONE:
1. `harness/bin/nrpic-run finish F-20261201-132855-a0e2e04` (checksums of about 0.29 TiB: run it in
   the background at low priority).
2. Rerun `stage/review_wave3/b56_pair_alone.py` registered (it joins R12 + B12 itself; one core).
3. Judge in JOURNAL: P46-1 (no common surface to 140 M), P46-2's second clause (separation at 130 M
   4.5-5.0 M; the m/12 orbit was already 5.74 M at 105 M, so it will likely fail), P46-3 (cost 8-11
   card-hours), D56-3's 140-M clause (0.35-0.40 TB; likely fails low, about 0.32 TB).
4. Add the run to `binary_conv/README.md`.

## What batch 56 established (JOURNAL batch 56; every figure read)

- P56 (F-20261202-053757-ad526bd): pair alone m/12 minus m/16: +0.34, +1.40, -6.1, -34.8, -56.0
  deg at 20, 40, 60, 80, 100 M; passage -4.9, -46.8, -71.4 deg at 60, 80, 100 M. m/12 first minimum
  3.91 M at 53 M (m/16 3.12 M at 74 M). P56-1, P56-2 refuted; m/12 not admissible past about 50 M.
- P56-4 (F-20261202-054247-1cf066a, `b56_eih_pair.py`): Newton/EIH pair alone from the deck spreads
  from a 3.79-M minimum to an unbound pair depending on the reading of the momenta: refuted; 1PN
  cannot decide between the meshes.
- D56 (F-20261202-053707-be52f71, `b56_disk.py`): `tracks/F-hills/DISK.md`: 2.42 TiB total, 1.90
  TiB of intermediate restart files of ended chains; named files listed; nothing deleted.
- `stage/G2/PHASE_PLAN.md`: options (a) later start 41-50 card-hours, (b) wider pair above 120, (c)
  measured state as the control against Newton/EIH continued from each run, 0 card-hours, (d) pair
  alone at m/24 to 80 M, 13-18 card-hours. Order: (c), then (d), no passage before (d).
- `stage/G2/PLAN.md` section 7: what G2 lacks, item by item, with card-hours.
- Outbox: `b56-m12-not-admissible-phase-plan` (request to orch: (i) m/24 pair alone before the clump
  items? (ii) a gauge leg of the pair alone in place of C2's?), `b56-disk-thinning-list` (info).

## Next, in order

1. q0129 as above.
2. PHASE_PLAN (c) on processors: write the prediction first; a new reader that takes the three
   trackers' positions and coordinate velocities of A + A2 (m/16) and C + C2 (m/12) at t_ref = 40,
   60, 80 M, continues Newton (`newton3`) and EIH (`eih/eih.py`, readings velocity and canonical)
   to 200 M and classifies (proxies of `b46_newton_phase.py`); compare with each run's fate.
3. PHASE_PLAN (d) after orch's answer: deck `binary_conv/inputs/bin_m24.athinput` (= bin_m12 with
   one more refinement level, members at m/24, restart files every 5 M), processor smoke test at
   t = 0 (MeshBlocks below 3000, memory), prediction, then `nrpic-queue add` at priority 5 (a chain
   above four card-hours, 0064 item 6; at most two chains of this owner) with the build bc-ak05-gpu.
4. Clump alone (PLAN 4.4; `clump_alone/DESIGN.md`): deck, smoke test, prediction, 2-4 card-hours.
5. Finder grid at 200 M (G46-2): `b46_finder_grid.py --cases A2@200:G,A2@200:F,C2@200:G,C2@200:F
   --prior .../F-20261201-124133-a982379/b46_finder_grid.json`, 6 threads, on a quiet machine
   (check `free -g`: at least 100 GB available; 85 GB resident per case).

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56_pair_alone |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | b46_two_res, b56_pair_alone |
| R16n + B + B2 (pair alone m/16, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b56_pair_alone, b56_eih_pair |
| R12 + B12 (pair alone m/12) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 (q0129) | B12 RUNNING | b56_pair_alone |

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN.md (section 7), PHASE_PLAN.md, CHECKLIST.md (C2 updated, C7 FAIL), VERIFY_RESULTS (quick: FAIL only for q0129 still running) | items of PLAN section 7; EVIDENCE/OPEN/STAGE_REPORT; verifier |
| note | v2.1 | v3 after the mesh question is settled |
| DISK.md | written batch 56 | update when q0129 ends |

## Traps

- The b56 pair-phase figure's top panel shows the passage after the members merge (137.75 M): a
  meaningless phase there; use the JSON numbers before 130 M.
- du's MiB vs decimal bytes: DISK.md states GiB (2^30); the orchestrator's 796 and 608 GB are GiB.
- `continue_chain.sh --reopen` writes a reason text; `CONTINUE_REASON=...` overrides (batch 46).
- A 20-M running mean of the pair's separation is not an orbit average (period about 120-140 M).
- Status files hold repeated rows after restarts; readers keep the last row per time.
- `fastflow/<new parameter>` on the command line of a core-v0.5 restart is FATAL; `-i <file>` works.
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
