# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 56 (wave 3), 2026-12-01 ~22:05 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met, (b) PARTLY (triaxial part met on
core-v0.10 by RR1), (c) NOT JUDGED until P2p has run (0061 item 7), (d) NOT met (0.514 on core-v0.10).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (cap and particles per cell of every member; which results depend
on the deposit steps); `periodic_threshold/JOURNAL.md` from "2026-12-01 09:22 PST" to the end (every prediction the
runs below are judged against, including NP/NM at 21:45 and P2p's cap clause at 21:46); `stage/REVIEW-wave3.md`
section 20; core's answer `git show core/nrpic:tracks/core/outbox/20261201T212817Z__to-A-emd-pbh__deposit-steps-answer.md`.

## Card runs of A (shared queue; three chain entries = over decision 0064 item 6: enter NOTHING new until two end)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0144 | a-p2p-sph2x | registered at dispatch | P2p: P0's spherical peak at 2x2x2 particles per root cell (data A-20261201-172832-0d02a5e/P2p_mu0.3), 64^3 mesh, peak_leak.athinput, v0.10, finder off, to t = 105, 3 segments, ~1-1.5 card-hours, 10-30 GB | periodic_threshold 10:06 P2p (ii'); 21:46 cap clause | a2_invariant.py --n 128; shell passages from peak.traj*.bin as in derivation_check/scripts/p0l_check.py (lattice 128, tracked tags of P2p_mu0.3/track.json); compare with A-20261201-180611-3441b3f |
| q0139 | a-rr2-s1lq-4seg | registered at dispatch | RR2 = S1L-q to t = 360, 4 segments (first to give up if one must go) | periodic_threshold 04:35 RR2 | a2_invariant.py as RR3 (A-20261201-175652-9864136) |
| q0140 | a-dl-faces64-3seg | registered at dispatch | DL: ball d0.42, mesh B, faces at 64, to 51, 3 segments | threshold_ball entry 23 DL1-DL3 | rt2a_judge.py (adapt the member list) |
Done: RR1 (q0124 + q0138, A-20261201-123639-06316f0, 1.05 card-hours) read by A-20261202-054047-714cd8a; RR3 done.
Close each finished run with `harness/bin/nrpic-run finish <run_id>`. A chain cut between segments is "incomplete":
continue it with `nrpic-queue add --label <x>-cont --cmd 'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh
<run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>` (allowed: it is the same chain).

## Processor runs (outputs under scratch/A-emd-pbh/<run_id>/ only; close each with nrpic-run finish)

- A-20261202-054520-4963fc5: NP (ID2's 128^3 particles on a 128^3 Fourier mesh), 3 threads, ~3 h from 21:45 PST, to
  eta 7.0; its reader a2_crossing.py runs inside -> NP/a2/a2.json, fig. Judge against [3.95, 4.45] t_H (refuted >= 4.60).
- NM NOT started (cores were taken at the end of the session). Start it (prediction 21:45 already written):
  `harness/bin/nrpic-run submit --kind scouting --gate G2 --launcher local --cores 3 --background --purpose "NM
  (periodic_threshold JOURNAL 2026-12-01 21:45 PST): P0's 64^3 particles on a 256^3 Fourier mesh (mesh only)" -- env
  OMP_NUM_THREADS=3 bash tracks/A-emd-pbh/periodic_threshold/scripts/res_newton.sh NM '$NRPIC_RUN_DIR'
  /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3/particles_track.nrp`.
  Judge against [4.60, 5.10] t_H (refuted <= 4.45).
- A-20261202-053908-7d13e37: my own crossing check of N2 (done: same bracket) and NB (was reading at 21:51, I/O-bound):
  when it has ended, read NB_check.json and fig_NB_check.png against the 21:38 prediction (NB first separation <= 0 at
  eta 6.4) and close it.

## For the fresh reader asked for when N2 and P2p have both ended (draft; P2p has not run)

Give a verifier who did not make them: N2 `scratch/A-emd-pbh/A-20261201-182112-b4bcbab/N2/` (peak.part.*.bin, a2/),
NB `.../A-20261201-172403-ac06e1b/NB/`, N-P0 `.../A-20261201-125233-f505653/N-P0/`, ID2 data
`.../A-20261201-172359-61173d5/ID2_mu0.3/`, P2p data `.../A-20261201-172832-0d02a5e/P2p_mu0.3/` and its slice reader
`.../A-20261201-180611-3441b3f/`, P2p's run directory (after q0144), NP and NM; the readers
`periodic_threshold/scripts/{a2_crossing,crossing_check,a2_invariant,id_slice}.py`; the predictions in
periodic_threshold/JOURNAL.md 09:22, 10:06, 21:38, 21:45, 21:46. Ask: recompute the first crossings and the lateness
against 3.716 t_H (Newton) and against each slice's own exact crunch (GR); say whether "under-resolution of the peak"
is named for the GR member and which half (particles, mesh/cap) carries it.

## Next, in order

1. P2p, NP, NM as they end (predictions on record); then name or not the cause of the GR spherical lateness; only
   then judge (c) (0061 item 7). If P2p is refuted, the first candidate is the root-level cap (test: deposit_ppc = 1 on
   P2p's data, after one of A's chains has ended).
2. The orchestrator's answers (outbox b56-chains-b-disk): order of q0144/q0139; whether P0L6 needs a v0.10 rerun for (b).
3. (a): DL outcome; the smooth-profile bracket pair (decision 0056 item 3): prep_bh.py smooth_tophat at a delta_c whose
   exact LTB horizon forms near t ~ 45, lattices nestA/nestB, decks nest16_L32_fr and nest32_L32_fr, smoke test,
   predictions (only after a chain slot frees).
4. DISK.md: add each ball member's detection-time restart file to the keep list before any deletion is proposed.

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | RR1, NB, N2 (mine), N-q128, RR3, ID2 hold; checker's N2 number, N-P0, P0X, P2p (i), SM3 failed as written | NP, NM, P2p, RR2; NB own-reader check |
| `threshold_ball/` | entry 23 (DL) queued (q0140), entry 24 (FG) holds | DL outcome; smooth pair |
| `stage/G2/derivation_check/` | finished; applied in batch 49 | its trajectory reading of shell passages not re-read by a lead |
| `stage/disk/` | du_runs.sh, thin_list.py (batch 56) | keep rule for detection-time files |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Journal entry times: run `date` and write what it prints; do not write a planned time (wrong three times in batch 56,
  corrected in separate commits).
- Restart files of preempted chains are not every restart dt (extra files at each SIGTERM): read the time from the
  header (restart_audit.py; finder_probe_box.py's rst_header) before using one. RR1: peak.00006.rst is t = 166.56,
  peak.00007.rst t = 180.004.
- deposit_adaptive puts the peak's cap at the root level for one particle per root cell AND for eight below 4 rho_m:
  more particles alone do not refine the deposit (core's answer); say which cap a member had.
- The first-crossing time of a lattice cell is a lattice-scale event: compare shells at FIXED r0 between resolutions.
- The reference B (LTB of the slice's metric) is itself late at one particle per cell; say which reference a lateness
  is against.
- make_field.py's ppc is points per cell PER DIRECTION; even ppc needs --stagger yes to put a particle on the peak.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1; `finder_probe_box.py --grid 17:16`).
- crossing_check.py reads every snapshot (150 MB each at 128^3): minutes when the disk is busy.
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
