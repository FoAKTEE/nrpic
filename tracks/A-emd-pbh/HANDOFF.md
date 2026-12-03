# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 72 (wave 3), 2026-12-02 ~19:10 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met and stays as written (0075 item 8),
(b) MET AS WRITTEN, (c) NOT JUDGED (fresh reader after the usage reset, 0079 item 7; spread pair read in part),
(d) NOT met (0.514).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Then: `harness/bin/nrpic-queue show q0172`; look for the fresh reader's CHECK file (orch decides its package).

Files to read first: `STATUS.md`; `stage/G2/OPEN.md`; `periodic_threshold/JOURNAL.md` from "2026-12-02 18:59 PST" to
the end (PJ1, PJ2, the continuation rule, P0C-cont); review section 25.

## What batch 72 established (runs closed, figures looked at)

- q0165 (A-20261202-220619-cbbdd1b, job 6109, 0.90 card-hours, core/tracks-acf athena_gpu, scouting): BOTH members cut
  by the 27-min wall before the crossing: P0S (shape spread) at t = 32.27, P0C (uniform) at t = 53.30 (logs). Card step:
  P0S 0.51 s, P0C 0.29 s, P0L (v0.6, cic) 0.17 s.
- PS2' HOLDS (A-20261203-030333-2d5bc06): card t = 0 tabs equal the processor S0 tabs.
- PJ1 REFUTED (A-20261203-030330-be45d4d, spread_partial.py): P0C's min J 4.0, 13.4, 22.7, 31.6, 41.0 per cent below
  P0L's at t = 10-50; lead about 5 code units by t = 45. Cloud (pcs/cic) or build (v0.12 branch/v0.6): not separated.
  So P0L is no stand-in for P0C, and P2p (v0.10) against P0L (v0.6) also crosses builds (RISKS 81).
- PJ2 HOLDS: P0S below P0C by 0.3, 2.3, 6.7 per cent at t = 10, 20, 30; lead 0.04, 0.37, 0.63, 0.94 at t = 10, 20, 25,
  30, still growing. The sawtooth (steps and peak deficit together; not separable in this pair) carries part of the
  lateness; the sawtooth reading's size (lead >= 20 by the crossing) is not seen so far.
- Readers of the members: A-20261203-030111-216d84e (P0S), A-20261203-030109-1da6b29 (P0C), a2_invariant.py --n 64.

## Card runs of A (shared queue)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0172 | a-spread-p0c-cont | registered at dispatch | ONE batch job (0.5 card-hours, core/tracks-acf athena_gpu): P0C from `scratch/A-emd-pbh/A-20261202-220619-cbbdd1b/P0C/rst/peak.00004.rst` (t = 53.30) to tlim 97.5, athena -t 25 min; list `periodic_threshold/lists/spread_p0c_cont.list`; WAITING, priority 2 | periodic_threshold JOURNAL 2026-12-02 19:04 PST (P0C-cont: first J <= 0 in code (72.5, 85], tau [64, 74]; PS1' P0C [73.4, 78.4] expected to fail early) | make a directory of symlinks joining P0C's peak.part.00000-00021.bin and nrpic.hst with q0172's P0C_cont outputs (snapshot numbers continue from 00022), run a2_invariant.py --n 64 on it (registered), then spread_partial.py |
This is the ONE continuation decision 0074 item 9 approved; nothing else is approved. P0S's crossing would need about
1.1 card-hours from rst/peak.00003.rst (t = 32.27): ask orch before any entry.
A chain cut between segments is continued with `nrpic-queue add --label <x>-cont --cmd
'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`
(the wrapper must pass KEEP_RST and KEEP_RST_LIST on from chain/config.sh, 0070 item 3; none of A's entries sets them).
No chain of A is in Slurm.

## Processor runs

None running. Closed this session: A-20261203-030111-216d84e, A-20261203-030109-1da6b29, A-20261203-030330-be45d4d,
A-20261203-030333-2d5bc06.

## Next, in order

1. q0172 when it ends: close it, join the snapshots, read P0C-cont; then P0S's crossing estimate = P0C's minus P0S's
   lead (JUDGEMENT, extrapolated from t <= 30).
2. The fresh reader's CHECK (R1-R6; scheduled after the usage reset, 0079 item 7). Only after it: state (c) in OPEN.md.
   Give the reader the q0165 reading and RISKS 81 (members compared only within one build).
3. (a) inner leg: build the smooth-profile bracket pair (APPROVED by 0056 item 3; about 1.0 card-hours of its 1.7
   remain): smoothed-edge data (prep_bh --edge-w), deck from nest32_L32_fr (mesh B), processor smoke test, predictions.
4. Ask orch (in the next lead's outbox if not answered): P0S to its crossing (~1.1 card-hours) and a cic-uniform twin of
   P0C on this build (separates cloud from build in PJ1); cost an 8-ppc triaxial member for (c)/(d) (RISKS 79).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | q0165 closed and read in part (batch 72); P0C continued (q0172) | q0172; the fresh reader's check |
| `threshold_ball/` | entry 23 (DL) read; entry 24 (FG) holds | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `DISK.md` | batch-72 line (+9.5 GB q0165; keep names) | nothing deleted |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- A batch job's member wall (-t) must fit the CARD step of the option tested: the shape spread costs 3 times P0L's
  card step (q0165 cut both members); time a card cycle before sizing a pair.
- Journal entry times: run `date` FIRST and write what it prints (this session two headings were again first written
  with planned times and corrected).
- Never edit a script while a registered run executes it; nrpic-run refuses to start when the package is not committed.
- Under deposit_adaptive the cap depends on the particles per root cell: a "more particles" member also has a finer
  source (RISKS 80). State each member's cap against density before it runs.
- The box decks have trapped_tol and start_scan OFF: an in-run "found 0" is the weak statement; finder_probe_box.py
  set RR2 gives the strong one on any restart file in a minute.
- The J measure of every reader of the track (a2_invariant.py, crossing_check.py) is the minimum over the lattice; the
  checker's p0l_check.py used the central cell. On N-P0 they differ by one snapshot; on P2p they cross in the same pair.
- A Newtonian control with the mesh finer than half the particle spacing crosses EARLY (NM): do not read it as a cure.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 68: the 03:02 P2p expectation,
the 12:08 expectation's basis, the 21:46 cap clause's premise, RR2-F2 G3's low-confidence clause).
