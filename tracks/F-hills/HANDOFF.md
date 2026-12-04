# HANDOFF of F-hills

State in three lines (2026-12-04 13:50 UTC, end of the batch-76 lead session):
- G0 and G1 are SIGNED. G2 is open (EVIDENCE.md, OPEN.md and PLAN section 11 in `stage/G2/`).
- Two chains of this owner are entered: q0177 (the 80-M member) and q0178 (the clump alone).
- Nothing else may be entered until one of them ends (at most two chains per owner).

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`. On Delta read the
root `HANDOFF-DELTA.md` first (decision 0087). This track's mesh ladder stays on anta.

## Check first

1. `harness/bin/nrpic-queue list | grep F-hills` and `scripts/submit_chain.sh --status <run dir>`:
   - q0177 `F-m24r12-to80`: run F-20261204-133539-46cbefe, job 6202 at entry. Chain of 12 segments on
     bc-ak05-gpu via `binary_conv/scripts/athena_resume_bc.sh`. Its first segment resumes from
     `scratch/F-hills/F-20261202-152136-83588e1/rst/hills.00012.rst` (t = 30 M) to tlim 80.
     Output: `/data/haiyangw/nrpic/scratch/F-hills/F-20261204-133539-46cbefe/`.
   - q0178 `F-clump-alone-m2`: chain of 2 segments on `.work/build_gpu_v13/src/athena`. Deck
     `clump_alone/inputs/clump_alone_m2.athinput`, IC from F-20261204-133725-31ae175/ic.
     Run id assigned at dispatch (see `nrpic-queue show q0178`).
   An entry that ended without completing (preempted, cut between segments) is continued with
   `binary_conv/scripts/continue_chain.sh` or retried (`nrpic-queue show <id>` says how). If q0177
   stops at MAX_SEGMENTS before 80 M (P76-2 allows it), continue it by one `--cmd` entry inside its
   12-card-hour cap.
2. Has core answered outbox `b75-delta-mpi-needs`, or the older b46 (history row at a stop,
   polished mass columns)?

## When q0177 ends (the passage item, C7)

Close it in the background (`harness/bin/nrpic-run finish <run_id>`, ionice idle; about 20 GB to hash).
Write `stage/review_wave3/b76_pair80.py` from `b75_pair12.py`:
- `bc.RUNS["M24r80"]` = the new run; `bc.CHAIN["M24r"] = ["M24r", "M24r80"]` (tracker copies in
  `trk_keep/` are joined as for B12);
- TS = 0, 5, ..., 80 and tmax 80;
- the first minimum by the b56 rule (lowest tracker sample of s after 21 M; "edge" if it is the last).
Judge P76-1 (JOURNAL batch 76) as written against bin_m16: |dphi| <= 5 deg and |ds| <= 0.15 M at every
sample to 80 M; first minimum within 2 M of 73.9 M and 0.15 M of 3.120 M. Judge P76-2 (cost, disk).
Read the figures. Then:
- if P76-1 holds, judge C7 on the m/16 passage (A + A2, 0-200 M) by what the meshes agree on;
- if it fails, the passage ends as a gate item (0072 item 5), and G2 goes on the clump items.

## When q0178 ends (C4, C8)

Close it. Run `clump_alone/scripts/read_clump.py <run dir> '$NRPIC_RUN_DIR'` as a registered local
run (default t_fit0 200). Judge P76-3b..e and read fig_clump.png.
- C8 is MET only if the 2-sigma lower bound of t_relax is at least 16000.
- C8 FAILS only if the 2-sigma upper bound is below 16000.
- Otherwise C8 is UNDECIDED. Then run the 1e5-particle member: same deck, `make_ic.py st --N 100000`,
  smoke test first. It needs 1-2 card-hours, which fit only if q0177 ends below its cap.

## What batch 76 did (JOURNAL batch 76)

- Wrote P76-1 and P76-2 and committed them (46cbefe1e) before entering q0177.
- Built the clump-alone deck, smoke-tested it on processors (F-20261204-133725-31ae175), and wrote the
  reader (F-20261204-134113-c816cb0, figure read). Wrote P76-3 before entering q0178.
- Wrote stage/G2 EVIDENCE.md, OPEN.md and PLAN section 11, and updated CHECKLIST C2, C4, C5, C7 and C8.
- Updated REVIEW-wave3 (batch 76), DISK (batch 76) and RISKS (R32 and R35 revised; R37 new).
- Posted outbox b76-80m-and-clump-entered (information) and acknowledged the decision-0088 notice.
- Ran `nrpic-stage verify F-hills G2 --no-rerun`. Its one real failure is the running q0177, which has
  no sha256sums.txt until it is closed.

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56-b64 |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| bin_m16 (1.8 m, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | partner of q0177 |
| bin_m12 (0-140 M) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 | closed | b56-b75 |
| bin_m24r12 (0-30 M) | F-20261202-152136-83588e1 | closed | b75; hills.00012.rst starts q0177 |
| bin_m16r12 (0-30 M) | F-20261202-225041-da61d34 | closed | b75 |
| bin_m24r12 30-80 M | F-20261204-133539-46cbefe (q0177) | RUNNING/PENDING | b76_pair80 (to write) |
| clump smoke test | F-20261204-133725-31ae175 | closed | read_clump (F-20261204-134113-c816cb0) |
| clump alone 0-1600 M | q0178 (id at dispatch) | WAITING | read_clump.py |

## Traps

- AthenaK (core-v0.5) refuses a second history/restart block. On a fresh start it also refuses any
  command-line parameter the deck lacks. The clump deck names its IC files by command-line overrides
  of keys the deck holds (`problem/comp0_file`, `particles/particle_file`).
- A +-2 M osculating fit ends 2 M before a record ends. State clauses at the last fit time, or read
  separation and phase, which reach the end.
- Memory per slot depends on the deck kind (pair 24.4, passage 26.3 MiB).
- A comparison never mixes builds. The ladder is bc-ak05-gpu (core-v0.5) on anta. The clump runs use
  core-v0.13 and are not compared with the ladder.
- Restart file numbers are not known in advance: every wall-clock stop writes one more file.
- `nrpic-run finish` of a large chain hashes at about 190 MB/s. Start it early.
- `nrpic-stage verify` fails `runs` while a chain is open (no sha256sums.txt yet): close first.
- Never kill by pattern. Use `scancel`, `scripts/submit_chain.sh --stop <rundir>` or numeric PIDs.
