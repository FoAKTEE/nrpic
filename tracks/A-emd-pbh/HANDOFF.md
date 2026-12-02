# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 63 (wave 3), 2026-12-02 ~04:40 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met, (b) PARTLY (only RR2's quarter clause
left), (c) NOT JUDGED until P2p has run (0061 item 7), (d) NOT met (0.514 on core-v0.10).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (conditions with queue ids; S0 and q0165 rows);
`periodic_threshold/JOURNAL.md` from "2026-12-02 04:25 PST" to the end (the spread predictions for the cubic cloud,
S0's outcome, the card predictions PS1'/PS2' restated at 04:37 BEFORE the entry); `stage/REVIEW-wave3.md` section 22.

## What batch 63 established (processors; runs closed)

- Core's spread of capped clouds (`<particles> deposit_cap_spread = shape`, branch core/tracks-acf, executables
  `scratch/core/exe/core_tracks-acf/`; only with `deposit_shape = pcs`, decision 0073 item 2) on our own data at t = 0
  (S0, A-20261202-122719-9f59c46): root-face steps 1.14 -> 0.069 and 2.03 -> 0.26 per cent (16.6 and 7.8 times smaller).
  But the uniform spread is a SAWTOOTH inside each root cell and the shape spread's smooth profile puts 1.1 per cent
  more source at the peak (1.4607 against 1.4436 rho_m). The card pair therefore tests the sawtooth as a whole (steps
  and peak deficit together), not "the steps" (RISKS 75). The filtered integral moves by 9.4e-6 with the spread (asked
  of core, outbox 2026-12-02T12:37Z). The cic uniform tab of this build equals v0.6's byte for byte.
- First S0 attempt A-20261202-122611-49d79c6 FAILED: on a fresh start the key must be IN THE DECK
  (`periodic_threshold/inputs/peak_leak_pcs.athinput` has it; override `particles/deposit_cap_spread=shape` on the line).

## Card runs of A (shared queue; two chains of A are in Slurm/queue: do not add a third chain)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0139 | a-rr2-s1lq-4seg | A-20261202-062750-f188241 | RR2 = S1L-q to t = 360; t = 343.9 after segment 2; segment 3 job 6075 PENDING at 04:40 | periodic_threshold 2026-12-01 04:35 (crossing (340, 345], or 350 at the latest; no found row) | a2_invariant.py as RR3; horizon_status_0.txt (all reason 4 so far) |
| q0140 | a-dl-faces64-3seg | A-20261202-102910-0e8d04c | DL: ball d0.42, mesh B, faces at 64, to 51, 3 segments; segment 1 RUNNING (job 6072, t = 20.5 at 04:27) | threshold_ball entry 23 DL1-DL3 | rt2a_judge.py (adapt the member list) |
| q0144 | a-p2p-sph2x | registered at dispatch | P2p: P0's peak at 8 particles per root cell, v0.10, to t = 105, 3 segments; WAITING | 2026-12-01 10:06 (ii'), 21:46 cap clause | a2_invariant.py --n 128; compare with A-20261201-180611-3441b3f |
| q0165 | a-spread-pair-pcs | registered at dispatch | ONE batch job (58 min, 1.0 card-hours) on core/tracks-acf athena_gpu: P0S (pcs, shape) then P0C (pcs, uniform), list `periodic_threshold/lists/spread_pair.list`, 27 min each, to t = 97.5, snapshots every 2.5, restart every 15; WAITING (priority 2); scouting, no gate result before core's card check q0163 | 2026-12-02 04:37 PS1'/PS2': P0C 73.4-78.4; P0S 64-74 (resolution reading); P0S <= 60 refutes it; P0S within one snapshot of P0C refutes that the peak source matters | a2_invariant.py on P0S and P0C; deposit_t0.py on their t = 0 tabs against S0 |
Close each finished run with `harness/bin/nrpic-run finish <run_id>`. A chain cut between segments is "incomplete":
continue it with `nrpic-queue add --label <x>-cont --cmd 'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh
<run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`; the wrapper must pass KEEP_RST and KEEP_RST_LIST on from
the chain's chain/config.sh (0070 item 3; none of A's entries sets them). If a q0165 member is cut by its 27 min before
its first J inversion, record the time it reached and propose a continuation from its last restart file (RISKS 76).

## Processor runs

None running. Closed this session: S0 (both attempts), the disk reading A-20261202-122849-df10d2c.

## Next, in order

1. q0165 when it ends: PS1'/PS2' (journal 04:37); then the third member for (d) only after q0163 is judged.
2. P2p (q0144): (ii') and the cap clause; then give the fresh reader the list in OPEN.md.
3. DL (q0140) for (a); RR2 (q0139) when it ends: crossing against (340, 345], the no-acceptance clause (RISKS 73).
4. Core's answer on the filtered integral; c_sph in the global J (RISKS 74).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | S0 read; spread pair entered (q0165); Newtonian controls complete | q0165, P2p, RR2 |
| `threshold_ball/` | entry 23 (DL) running (q0140), entry 24 (FG) holds | DL outcome; smooth pair |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `stage/disk/` | DISK.md batch 63 (1007.5 GB, nothing deleted) | keep rules for DL and the spread pair (written) |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Journal entry times: run `date` FIRST and write what it prints (the clock of this machine runs slower than it feels).
- Never edit a script while a registered run executes it: bash reads the file as it goes (broke S0's first attempt).
- A key that is new in a branch must be in the deck on a fresh start; the command line can only override it.
- deposit_cap_spread = shape changes the peak value (+1.1 per cent on P0) as well as the steps; with cic it is refused.
- The J measure of every reader of the track (a2_invariant.py, crossing_check.py) is the minimum over the lattice; the
  checker's p0l_check.py used the central cell. On N-P0 they differ by one snapshot.
- A Newtonian control with the mesh finer than half the particle spacing crosses EARLY (NM): do not read it as a cure.
- Compare GR members with their own Newtonian twin (P0L with N64, P2p with NP64), not with N-P0.
- Restart files of preempted chains are not every restart dt: read the time from the header before using one.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
