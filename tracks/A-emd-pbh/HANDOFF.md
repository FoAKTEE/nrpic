# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 64 (wave 3), 2026-12-02 ~06:23 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met (outer leg shown by DL, inner leg not),
(b) MET as written (RR2; strong form at t = 360 by RR2-F), (c) NOT JUDGED until P2p has run (0061 item 7), (d) NOT met.

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Run next: `harness/bin/nrpic-queue show q0144` (P2p); when DONE: `harness/bin/nrpic-run finish A-20261202-125122-f42448f`,
then a2_invariant.py --n 128 on it (predictions periodic_threshold JOURNAL 2026-12-01 10:06 (ii') and 21:46).

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (conditions with queue ids); `periodic_threshold/JOURNAL.md` from
"2026-12-02 06:15 PST" to the end (RR2, RR2-F); `threshold_ball/JOURNAL.md` entry 23 outcomes (DL); review section 23.

## What batch 64 established (runs closed, figures looked at)

- RR2 (q0139, A-20261202-062750-f188241, 1.7525 card-hours, continued only under core-v0.10): first crossing (340, 345]
  = (34.77, 35.28] t_H, the v0.8 bracket (reader A-20261202-141539-0ec39e9). S1L-q's c = 1.37-1.68 now stands on a gate
  run; no number of (b)-(d) rests on a chain continued with the deposit-restart defect. Finder: 512 searches, found 0,
  every one reason 4 after 2 iterations (A-20261202-141735-b0c4680).
- RR2-F (A-20261202-142005-3900379, processors, finder_probe_box.py set RR2 on rst/peak.00014.rst): the offline repeat
  reproduces the run's search; start_scan + trapped_tol 0.05 ends at reason 8; every round sphere r = 0.01-0.3 has a
  positive expansion integral. Clause (iii) is strong at t = 360 only.
- DL (q0140, A-20261202-102910-0e8d04c, 0.7003 card-hours, faces at 64): DL1 HOLDS (outer part of the exterior ratio
  2.6-4.0x smaller than with faces at 32), DL2 HOLDS (detection, area mass, inner part identical), DL3 REFUTED at t = 20
  (the x-line violation at 13-32 is made inside early). (a) as written 0.973 at detection, inner part 0.9723 on both
  domains: the inner leg of 0051 item 4 fails (readers A-20261202-141538-e0e59ca, A-20261202-141656-539be16).

## Card runs of A (shared queue)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0144 | a-p2p-sph2x | A-20261202-125122-f42448f | P2p: P0's peak at 8 particles per root cell, v0.10, to t = 105, 3 segments; RUNNING (job 6080 since 06:16 PST) | 2026-12-01 10:06 (ii'), 21:46 cap clause | a2_invariant.py --n 128; compare with A-20261201-180611-3441b3f; then the fresh reader (OPEN.md list) |
| q0165 | a-spread-pair-pcs | registered at dispatch | ONE batch job (1.0 card-hours, core/tracks-acf athena_gpu): P0S then P0C, list `periodic_threshold/lists/spread_pair.list`; WAITING (priority 2) behind core's card check q0163 | 2026-12-02 04:37 PS1'/PS2' | a2_invariant.py on P0S and P0C; deposit_t0.py on their t = 0 tabs |
If a q0165 member is cut before its first J inversion: decision 0074 item 9 approves in advance ONE continuation from its
restart file of at most 0.5 card-hours (record the cut time from the log first; read the restart time from the header).
A chain cut between segments is continued with `nrpic-queue add --label <x>-cont --cmd
'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`
(the wrapper must pass KEEP_RST and KEEP_RST_LIST on from chain/config.sh, 0070 item 3; none of A's entries sets them).

## Processor runs

None running. Closed this session: readers A-20261202-141539-0ec39e9, -141538-e0e59ca, -141656-539be16, -141735-b0c4680
and RR2-F A-20261202-142005-3900379.

## Next, in order

1. P2p (q0144) when it ends: (ii') and the cap clause; then give the fresh reader the list in OPEN.md.
2. q0165 when it ends: PS1'/PS2' (journal 04:37); the third member for (d) only after q0163 is judged.
3. (a) inner leg: build the smooth-profile bracket pair (APPROVED by 0056 item 3; about 1.0 card-hours of its 1.7
   remain after DL): smoothed-edge data (prep_bh --edge-w was used in batch 20 for C3), deck from nest32_L32_fr (mesh
   B), processor smoke test, predictions in threshold_ball JOURNAL before the entry; one chain slot of A is free.
4. Core's answer on the filtered integral; c_sph in the global J (RISKS 74).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | RR2 and RR2-F read; spread pair entered (q0165) | P2p, q0165 |
| `threshold_ball/` | entry 23 (DL) read; entry 24 (FG) holds | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `stage/disk/` | DISK.md batch 63 (1007.5 GB, nothing deleted) | re-measure after RR2/DL ended (not done in batch 64) |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Journal entry times: run `date` FIRST and write what it prints (twice this session a planned time had to be fixed).
- Never edit a script while a registered run executes it: bash reads the file as it goes.
- A key that is new in a branch must be in the deck on a fresh start; the command line can only override it.
- The box decks have trapped_tol and start_scan OFF: an in-run "found 0" is the weak statement; RR2-F's set in
  finder_probe_box.py gives the strong one on any restart file in a minute.
- An x-line reading of the faces' effect before ~25 M says nothing (DL3): use region parts or t >= 30.
- The J measure of every reader of the track (a2_invariant.py, crossing_check.py) is the minimum over the lattice; the
  checker's p0l_check.py used the central cell. On N-P0 they differ by one snapshot.
- A Newtonian control with the mesh finer than half the particle spacing crosses EARLY (NM): do not read it as a cure.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).

No threshold amplitude of this track is compared with arXiv:2609.14218 before condition (c) is closed (0047 item 3).
Failed criteria and predictions on record: OPEN.md last section and the journals (batch 64: DL3 at t = 20).
