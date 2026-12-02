# HANDOFF of F-hills

State in three lines (2026-12-02 14:20 UTC, end of the batch-64 lead session):
- G0 and G1 SIGNED. G2 open. Decision 0072 item 5: the D = 1.23 passage is not resolved on its
  family and the passage item is not met there; the 1.2-m pair to 30 M is the one test of whether a
  resolvable family exists. BOTH members entered: q0162 (bin_m24r12) and q0166 (bin_m16r12), waiting.
- q0129 (pair alone at m/12 to 140 M) ENDED, closed and read (JOURNAL "Outcome P64"); no run going.

Owner F-hills, branch `track/F-hills`, worktree `/data/haiyangw/nrpic/wt/F-hills`. Start every
session with `cd /data/haiyangw/nrpic/wt/F-hills && git merge --no-edit main`, then
`harness/bin/nrpic-ctx inbox`, then `test -e /data/haiyangw/nrpic/locks/PAUSE`.

## Check first

1. Has the orchestrator answered outbox `b64-allotment-if-p61-2-passes` (what to do with the about 4
   free card-hours if P61-2 passes and the 80-M member, about 10, does not fit)? Record the answer in
   `stage/G2/PLAN.md` section 9.
2. `harness/bin/nrpic-queue show q0162` and `show q0166`: run ids appear at dispatch. A failure of
   fit shows in the first segment of q0162 (gpumem csv in its `chain/`; 3000 slots, 78787 MiB
   expected). Status: `bash scripts/submit_chain.sh --status /data/haiyangw/nrpic/scratch/F-hills/<run_id>`.
   A chain cut between segments ("ended without completing"): continue with
   `binary_conv/scripts/continue_chain.sh` (it passes KEEP_RST and KEEP_RST_LIST on) through
   `nrpic-queue add --cmd`, never by hand.

## When both 1.2-m members reach 30 M

Close both (`harness/bin/nrpic-run finish <run_id>`, background, ionice: checksums of a few tens of
GB). Extend `stage/review_wave3/b64_pair_close.py` (it joins chains through b11_cards; add the two
runs to bc.RUNS) or b60_pair_start.py to the two runs plus bin_m16 (R16n + B) and bin_m12 (R12 +
B12); judge in this order, figures read: P61-1 (5 deg, 0.15 M at every sample to 30 M), P61-3 (m/16
1.2 m vs bin_m16: |da| at 30 M; at most 0.08 M lets the 1.2-m family stand in), P61-2 (|da(m/24r12 -
m/16r12)| at 30 M < 0.022 M; reference: the 1.8-m family's m/12 - m/16 da is 0.159 M at 30 M), P61-4
(cost, tree, disk). Pass of P61-2 with P61-3: the 80-M member (bin_m24r12 continued from its newest
file, about 10 card-hours) goes to the orchestrator under its answer to outbox b64. Fail: per 0072
item 5 the passage ends as an item of this track's gates; propose the clump items (PLAN 4.4-4.5;
PLAN section 9 items 3-4) and write the clump-alone deck with a processor smoke test and prediction.

## What batch 64 established (JOURNAL batch 64; figure read)

- Pair alone, m/12 minus m/16, 0-140 M (F-20261202-141448-22e24f6): dphi +0.97 deg at 30 M, -6.1
  at 60, -34.8 at 80, -56.0 at 100, -83.0 at 130, -95.6 at 140; ds 0.024, 0.58, 1.04, 1.08, 2.80,
  3.42 M; separation of m/12 8.29 M at 140 M and rising, m/16 4.87 M (back at its start).
  e_x (from separation extrema): m/16 0.219 on both halves; m/12 0.109 then at least 0.359.
- q0129: 12 segments, 9.53 card-hours (chain events), 347.3 GiB, 91 restart files; 89 thinnable.
- Failed predictions: P46-2 (second clause), P64-2; my expectation of D56-3's failure at 140 M
  failed (the clause was met). First-pass reader defect recorded (F-20261202-141355-94d7541).

## Runs of this owner

| | run id | state | read by |
|---|---|---|---|
| A + A2 (P1b m/16, 0-200 M) | F-20261121-203144-b2cf16b + F-20261124-210400-902c650 | closed, G1 | b46_two_res, b56/b60/b64 |
| C + C2 (P1b m/12, 0-200 M) | F-20261121-203247-961801d + F-20261126-131751-89eaff8 | closed | same |
| R16n + B + B2 (pair alone m/16, 0-140 M) | F-20261121-130351-04074e1, -203156-03efdd3, F-20261126-052133-10f9a5f | closed | b56, b60, b64; P61-3 partner |
| R12 + B12 (pair alone m/12, 0-140 M) | F-20261121-153707-1eaa5d4 + F-20261201-132855-a0e2e04 (q0129) | closed batch 64 | b56, b60, b64 |
| bin_m24r12 (1.2 m, 0-30 M) | q0162 (run id at dispatch) | WAITING | P61-1..4 |
| bin_m16r12 (1.2 m, 0-30 M) | q0166 (run id at dispatch) | WAITING | P61-1..4 |

## Packages and their state

| package | state | what remains |
|---|---|---|
| stage/G1 | SIGNED (0053) | nothing; do not regenerate STAGE_REPORT |
| stage/G2 | PLAN sections 8-9, PHASE_PLAN 6-7, CHECKLIST (C2, C7, C19 batch 64) | the 1.2-m reading; items of PLAN section 9; EVIDENCE/OPEN/STAGE_REPORT; verifier |
| binary_conv | decks bin_m24r12 (q0162), bin_m16r12 (q0166), bin_m24 (does not fit) | reading at 30 M |
| note | v2.1 | v3 after the mesh question is settled |
| DISK.md | batch 64 | update when the 1.2-m chains end |

## Traps

- AthenaK (core-v0.5) refuses a second history/restart block and, on a fresh start, any command-line
  parameter the deck lacks: a start test that must not write restart files needs a deck copy with the
  output4 block replaced (as in F-20261202-104037-ef6bdb5), not overrides.
- The finder grid: the new decks state 17/16; R12, R16n, B, B2 ran puncture_setup's (16, 8): at t = 0
  the masses differ by about 4e-6 for these horizons (batch 61), not 2e-4.
- Osculating Newtonian elements from coordinate trackers are not conserved even at m/16: read only
  differences between meshes; before 15 M they are gauge. The pair alone has ONE pericentre in
  15-136 M per mesh: an orbit reading from separation extrema needs the record's end maxima (b64).
- Restart file numbers are not known in advance: only hills.00000.rst (t = 0) can be named in
  --keep-rst-list; the newest is kept by the n = 3 rule.
- `nrpic-run finish` of a chain of hundreds of GB hashes for about half an hour (190 MB/s at ionice
  idle) and commits the manifest into the worktree: start it early, wait for it before the last commit.
- Status files hold repeated rows after restarts; readers keep the last row per time.
- Never kill by pattern; `scancel`, `scripts/submit_chain.sh --stop <rundir>`, numeric PIDs.
