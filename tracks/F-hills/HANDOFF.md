# HANDOFF of F-hills

State in three lines (2026-12-04 12:10 UTC, end of the batch-75 lead session):
- G0 and G1 are SIGNED. G2 is open.
- The test of decision 0072 item 5 PASSED: m/24 and m/16 at the 1.2-m finest region agree to 0.0097 M
  in a at 27.75 M (bound 0.022). The 80-M member is asked of the orchestrator and NOT entered.
- No run of this owner is going. Nothing of this owner is in Slurm or in the queue.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`. On Delta read the
root `HANDOFF-DELTA.md` first (decision 0087). This track's ladder stays on anta (below).

## Check first

1. Has the orchestrator ruled on outbox `b75-80m-member-allotment` (allotment under decision 0075
   item 9, and priority 2 or 5)? If yes, enter the member with the command in that outbox (also in
   `stage/G2/PLAN.md` section 10 item 1):
   - wrapper `binary_conv/scripts/athena_resume_bc.sh`, build bc-ak05-gpu, deck `bin_m24r12.athinput`;
   - `time/tlim=80`, `nrpic_resume=/data/haiyangw/nrpic/scratch/F-hills/F-20261202-152136-83588e1/rst/hills.00012.rst`;
   - chain, `--gpu-hours 12 --keep-rst 3`, `--package tracks/F-hills/binary_conv`, `--gate G2`.
   Write its prediction in JOURNAL first: P60-1 as written, with m/24 (1.2 m) against bin_m16 to 80 M.
2. Has core answered outbox `b75-delta-mpi-needs`, or the older b46 (history row at a stop,
   polished mass columns)?

## When the 80-M member ends

Close it (`harness/bin/nrpic-run finish <run_id>`, in the background, ionice idle; about 20 GB to
hash). Read it with `stage/review_wave3/b75_pair12.py` extended:
- add the run to `bc.RUNS` and `bc.CHAIN["M24r"] = ["M24r", "<new>"]`;
- set TS and tmax to 80;
- add the first-minimum clauses: time within 2 M, depth within 0.15 M against bin_m16's 73.9 M and
  3.120 M.
Judge P60-1 as written; the figures must be read. A pass makes m/16 admissible for the passage: C7 is
then judged on the existing m/16 passage (A + A2, 0-200 M) per PLAN section 10. A fail ends the passage
as a gate item (decision 0072 item 5), and the clump items follow.

## What batch 75 established (JOURNAL batch 75; figures read)

- Pair alone, 0-30 M (F-20261204-114833-4a5537b):

  | difference | dphi | ds | da (27.75 M) |
  |---|---:|---:|---:|
  | m/24 - m/16, both 1.2 m | 0.064 deg | 0.0023 M | -0.0097 M |
  | 1.2 m - 1.8 m at m/16 | 0.002 deg | 0.0003 M | +0.0004 M |
  | m/12 - m/16, both 1.8 m | 0.97 deg | 0.024 M | +0.139 M |

- Card memory is set by slots: 24.4 MiB per slot for pair decks, 26.3 for passage decks. A 40-GB Delta
  card holds about 1380-1480 slots, so no pair or passage deck of this track fits one Delta A100.
- Failed predictions: my P61-2 expectation (FAIL), my P61-3 band (0.03-0.16 M), P75-M for the m/24
  deck, and two P61-4 sub-bands (restart-file sizes). No failed run.
- One wording defect of mine: P61-2 said "at 30 M", but the last fit time is 27.75 M (REVIEW-wave3,
  batch 75).

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56/b60/b64 |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| bin_m16: R16n + B + B2 (pair alone m/16, 1.8 m, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b56-b75; partner of the 80-M member |
| bin_m12: R12 + B12 (pair alone m/12, 0-140 M) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 | closed | b56-b75 |
| bin_m24r12 (m/24, 1.2 m, 0-30 M) | F-20261202-152136-83588e1 (q0162) | closed batch 75 | b75_pair12; hills.00012.rst = start of 80 M |
| bin_m16r12 (m/16, 1.2 m, 0-30 M) | F-20261202-225041-da61d34 (q0166) | closed batch 75 | b75_pair12 |

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN section 10, PHASE_PLAN section 8, CHECKLIST (C2, C7 batch 75) | the 80-M member; the clump alone (C4, C8; 2-4 card-hours, fits the 6.98 free); C10-C13 figures, note v3, EVIDENCE/OPEN/STAGE_REPORT, fresh verifier |
| binary_conv | 1.2-m pair read | 80-M member if allotted |
| clump_alone | DESIGN.md (batch 46) | deck, processor smoke test, prediction |
| note | v2.1 | v3 after the 80-M member |

## Traps

- AthenaK (core-v0.5) refuses a second history/restart block. On a fresh start it also refuses any
  command-line parameter the deck lacks. A start test that must not write restart files needs a deck
  copy with output4 replaced (F-20261202-104037-ef6bdb5).
- A +-2 M osculating fit ends 2 M before a record ends. State clauses at the last fit time, or read
  separation and phase, which reach the end.
- Memory per slot depends on the deck kind (pair 24.4, passage 26.3 MiB). Size from the matching kind.
- A comparison never mixes builds. The ladder is bc-ak05-gpu (core-v0.5) on anta. A Delta run needs a
  new same-build ladder there.
- Osculating Newtonian elements from coordinate trackers are not conserved, even at m/16. Read only
  differences between meshes, and before 15 M they are gauge.
- Restart file numbers are not known in advance. Only hills.00000.rst can be named in
  --keep-rst-list.
- `nrpic-run finish` of a large chain hashes at about 190 MB/s. Start it early and wait for it before
  the last commit.
- Never kill by pattern. Use `scancel`, `scripts/submit_chain.sh --stop <rundir>` or numeric PIDs.
