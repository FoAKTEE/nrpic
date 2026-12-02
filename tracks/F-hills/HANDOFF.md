# HANDOFF of F-hills

State in three lines (2026-12-02 02:55 PST, end of the batch-61 lead session):
- G0 and G1 SIGNED. G2 open. Decision 0072 item 5: the D = 1.23 passage is not resolved on its
  family and the passage item is not met there; the 1.2-m pair to 30 M is the one test of whether a
  resolvable family exists. bin_m24r12 entered as q0162 (waiting); bin_m16r12 NOT yet entered.
- Running: q0129 (pair alone at m/12 to 140 M), job 6067 running at 02:45 from 125.12 M.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first

1. Has q0129 ended? `harness/bin/nrpic-queue show q0129`; `bash scripts/submit_chain.sh --status
   /data/haiyangw/nrpic/scratch/F-hills/F-20261201-132855-a0e2e04`. As soon as it is no longer in
   Slurm or the queue (DONE, or ended without completing), ENTER bin_m16r12 at once (chain limit: two
   of this owner; q0162 is the other), from the worktree root after `git merge main`:
   ```
   harness/bin/nrpic-queue add --label F-m16r12-to30 --priority 2 -- --kind scouting --gate G2 \
     --launcher chain --gpu-hours 4 --keep-rst 3 --keep-rst-list hills.00000.rst \
     --package tracks/F-hills/binary_conv --exe tracks/F-hills/binary_conv/scripts/athena_keep_trackers_bc.sh \
     --input /data/haiyangw/nrpic/scratch/F-hills/tmp/binary_conv/exe/bc-ak05-gpu \
     --purpose "F-m16r12-to30: the pair alone at m/16 with the 1.2-m finest region (bin_m16r12), 0 to 30 M, approved by decision 0072 item 5 (partner of q0162); build bc-ak05-gpu (core-v0.5); finder 17/16; chain of 4 segments, 2.6-3.3 card-hours, cap 4; disk below 0.02 TB with keep-rst 3 and hills.00000.rst kept; predictions P61-1..P61-4 (JOURNAL batch 61), start test F-20261202-104037-ef6bdb5" \
     -- tracks/F-hills/binary_conv/inputs/bin_m16r12.athinput
   ```
   (Dry-run first with `harness/bin/nrpic-run submit --dry-run <same arguments after the first --
   >`; the G2 budget must show at least 4 left.) If q0129 ended without completing, continue it only
   if its 140 M matters after the drift test; its P46 clauses can be read to where it stopped.
2. Then close q0129: `harness/bin/nrpic-run finish F-20261201-132855-a0e2e04` (checksums of about
   0.33 TiB: background, low priority); rerun `stage/review_wave3/b56_pair_alone.py` and
   `b60_pair_start.py` registered; judge P46-1, P46-2's 130-M clause, P46-3 (cost), D56-3's 140-M
   clause (JOURNAL); add the run to `binary_conv/README.md`; DISK.md (its thinning: section batch 61).
3. q0162 (bin_m24r12): `harness/bin/nrpic-queue show q0162`; its run id appears at dispatch. A failure
   of fit shows in the first segment (gpumem csv in its `chain/`; 3000 slots, 78787 MiB expected).

## When both 1.2-m members reach 30 M

Close both; extend `b60_pair_start.py` (or a b6x reader) to the two runs plus bin_m16 (R16n + B) and
bin_m12 (R12 + B12); judge in this order, figures read: P61-1 (5 deg, 0.15 M at every sample to 30
M), P61-3 (m/16 1.2 m vs bin_m16: da at 30 M; at most 0.08 M lets the 1.2-m family stand in),
P61-2 (|da(m/24r12 - m/16r12)| at 30 M < 0.022 M), P61-4 (cost, tree, disk). Pass of P61-2 with
P61-3: write the 80-M member (bin_m24r12 continued from its newest file, about 10 card-hours) to
the orchestrator for entry. Fail: per 0072 item 5 the passage ends as an item of this track's gates;
propose what the allotment delivers (clump items, PLAN 4.4-4.5; PHASE_PLAN section 7 item 4).

## What batch 61 established (JOURNAL batch 61; figure read)

- Both decks start and step on the core-v0.5 build with the finder grid 17/16 (P61-0 MET,
  F-20261202-104037-ef6bdb5, F-20261202-104927-54ca2d3): t = 0 masses within 5.1e-6 of bin_m16's.
- Order: bin_m24r12 first (longer, sets the end of the pair; never run on a card).
- Records: PHASE_PLAN section 7, CHECKLIST C2/C7 (0072 item 5), DISK.md batch 61 (2538 GiB, 1950
  thinnable; F-20261202-104553-6ac4f68), decks marked approved.

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56_pair_alone, b60_pair_start |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| R16n + B + B2 (pair alone m/16, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b56_pair_alone, b60_*; P61-3 partner |
| R12 + B12 (pair alone m/12) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 (q0129) | B12 RUNNING (125 M) | b56_pair_alone, b60_pair_start |
| bin_m24r12 (1.2 m, 0-30 M) | q0162 (run id at dispatch) | WAITING | P61-1..4 |
| bin_m16r12 (1.2 m, 0-30 M) | not entered | after q0129 | P61-1..4 |

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN section 8, PHASE_PLAN sections 6-7, CHECKLIST (C2, C7 batch 61) | the 1.2-m test; items of PLAN section 8; EVIDENCE/OPEN/STAGE_REPORT; verifier |
| binary_conv | decks bin_m24r12 (q0162), bin_m16r12 (to enter), bin_m24 (does not fit) | entries, reading |
| note | v2.1 | v3 after the mesh question is settled |
| DISK.md | batch 61 | update when q0129 ends and when the 1.2-m chains end |

## Traps

- AthenaK (core-v0.5) refuses a second history/restart block and, on a fresh start, any command-line
  parameter the deck lacks: a start test that must not write restart files needs a deck copy with the
  output4 block replaced (as in F-20261202-104037-ef6bdb5), not overrides.
- The finder grid: the new decks state 17/16; R12, R16n, B, B2 ran puncture_setup's (16, 8): at t = 0
  the masses differ by about 4e-6 for these horizons (batch 61), not 2e-4.
- Osculating Newtonian elements from coordinate trackers are not conserved even at m/16: read only
  differences between meshes; before 15 M they are gauge.
- Restart file numbers are not known in advance (each wall-clock stop writes one): only
  hills.00000.rst (t = 0) can be named in --keep-rst-list; the newest is kept by the n = 3 rule.
- A wrapper continuing a chain started with `--keep-rst` must pass KEEP_RST and KEEP_RST_LIST on
  (decision 0070 item 3; `binary_conv/scripts/continue_chain.sh` does).
- Status files hold repeated rows after restarts; readers keep the last row per time.
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
