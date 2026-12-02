# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 68 (wave 3), 2026-12-02 ~12:20 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met and stays as written (0075 item 8),
(b) MET AS WRITTEN (strong form at both restart files after RR2's crossing), (c) NOT JUDGED (fresh reader requested),
(d) NOT met.

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`
Then: look for the fresh reader's CHECK file (orch decides its package; request in
`outbox/20261202T201343Z__to-orch__b68-fresh-reader-spherical-lateness.md`) and `nrpic-queue show q0165`.

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (conditions, run table, failed predictions);
`periodic_threshold/JOURNAL.md` from "2026-12-02 12:08 PST" to the end (P2p, RR2-F2); review section 24.

## What batch 68 established (runs closed, figures looked at)

- P2p (q0144, A-20261202-125122-f42448f, 0.8394 card-hours, release v0.10): first J <= 0 on the probe proper time in
  (51.39, 54.10] (reader A-20261202-200859-69ca8b4); P0L (71.95, 76.00]. Against the GR continuum central element
  (48.3-49.1): P2p 4.7-12.0 per cent late, P0L 46.5-57.3 (A-20261202-201217-df7324a, p2p_pair.py). (ii') HOLDS.
- Withdrawn: the 21:46 cap clause's premise. Under deposit_adaptive the cap is root + floor(log2(cbrt(N_root rho /
  rho_m / deposit_ppc))), so with 8 particles per root cell the peak is deposited one level finer than P0L's at every
  density above a few rho_m: P2p changed initial-data sampling, particle spacing AND source scale. The cause in GR is
  not separated; the fixed-mesh twin NP64 (40.6-45.6) did not predict P2p.
- RR2-F2 (A-20261202-200938-c531c8c, processors): at t = 343.9 (RR2's restart file inside the crossing bracket) nothing
  is trapped on 16/8 and 17/16; with RR2-F (t = 360) this covers every restart file after the crossing (0075 item 8).

## Card runs of A (shared queue)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0165 | a-spread-pair-pcs | registered at dispatch | ONE batch job (1.0 card-hours, core/tracks-acf athena_gpu): P0S then P0C, list `periodic_threshold/lists/spread_pair.list`; WAITING (priority 2) behind core's card check q0163 | periodic_threshold JOURNAL 2026-12-02 04:37 PS1'/PS2' | a2_invariant.py on P0S and P0C (--n 64); deposit_t0.py on their t = 0 tabs; p2p_pair.py style comparison |
If a q0165 member is cut before its first J inversion: decision 0074 item 9 approves in advance ONE continuation from its
restart file of at most 0.5 card-hours (record the cut time from the log first; read the restart time from the header).
A chain cut between segments is continued with `nrpic-queue add --label <x>-cont --cmd
'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`
(the wrapper must pass KEEP_RST and KEEP_RST_LIST on from chain/config.sh, 0070 item 3; none of A's entries sets them).
No chain of A is in Slurm. Nothing was entered in batch 68.

## Processor runs

None running. Closed this session: A-20261202-200859-69ca8b4, A-20261202-201217-df7324a, A-20261202-200938-c531c8c.

## Next, in order

1. The fresh reader's CHECK (R1-R6). Only after it: state (c) in OPEN.md; do not judge (c) before (0061 item 7).
2. q0165 when it ends: PS1'/PS2' (journal 04:37); the third spread member for (d) only after q0163 is judged.
3. (a) inner leg: build the smooth-profile bracket pair (APPROVED by 0056 item 3; about 1.0 card-hours of its 1.7
   remain): smoothed-edge data (prep_bh --edge-w was used in batch 20 for C3), deck from nest32_L32_fr (mesh B),
   processor smoke test, predictions in threshold_ball JOURNAL before the entry.
4. Cost an 8-ppc triaxial member (S1L or RR1 data at 8 per root cell) for (c)/(d) (RISKS 79); c_sph in the global J
   (RISKS 74, the fresh reader's item 5).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | P2p and RR2-F2 read (batch 68); spread pair entered (q0165) | q0165; the fresh reader's check |
| `threshold_ball/` | entry 23 (DL) read; entry 24 (FG) holds | smooth-profile bracket pair (approved, not built) |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `DISK.md` | batch-68 update (+14.30 GB P2p; keep and thinning names for P2p and RR2) | nothing deleted |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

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
