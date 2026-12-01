# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 49 (wave 3), 2026-12-01 ~10:30 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047); the second review is limited to
conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met, (b) not yet (RR1 continuing), (c) NOT JUDGED
until the spherical members' lateness is explained (decision 0061 item 7), (d) NOT met.

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md`; `stage/G2/derivation_check/CHECK.md` (the fresh check, sections
0 and 2.6); `stage/G2/DERIVATION_C.md` (corrected); `periodic_threshold/JOURNAL.md` from "2026-12-01 09:22 PST" (the
predictions every run below is judged against); `stage/REVIEW-wave3.md` section 19; `coord/DECISIONS/0061` item 7.

## Card runs of A (shared queue)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0138 | a-rr1-s1lf-cont | A-20261201-123639-06316f0 | RR1 = S1L-F on v0.10, continued in place from peak.00006.rst (t 166.56), MAX_SEGMENTS 3, to t = 205 | periodic_threshold 04:35 RR1 (i)-(iv) | f_read.py; offline finder on the t = 180 restart file with ntheta 32, lmax 16 (iv) |
| q0125 | a-rr3-s1l | A-20261201-154523-15ee648 (job 6007) | RR3: DONE and closed (0.38 card-hours); read by A-20261201-175652-9864136: both predictions hold | RR3 | done |
| q0139 | a-rr2-s1lq-4seg | registered at dispatch | RR2 = S1L-q to 360, 4 segments (replaces q0126) | RR2 | as RR3 |
| q0140 | a-dl-faces64-3seg | registered at dispatch | DL: ball d0.42, mesh B, faces at 64, to 51, 3 segments (replaces q0130) | threshold_ball entry 23 DL1-DL3 | rt2a_judge.py (adapt the member list) |
| q0144 | a-p2p-sph2x | registered at dispatch | P2p: P0's spherical peak at 2x2x2 particles per root cell (data A-20261201-172832-0d02a5e/P2p_mu0.3), 64^3 mesh, peak_leak.athinput, v0.10, finder off, to t = 105, 3 segments, ~1-1.5 card-hours, 10-30 GB | periodic_threshold 10:06 P2p (ii') (and 09:22 (ii) on record) | a2_invariant.py --n 128 on its snapshots; shell passages from peak.traj*.bin as in derivation_check/scripts/p0l_check.py (adapt: lattice 128, tracked tags of P2p_mu0.3/track.json); compare with A-20261201-180611-3441b3f/slice/id_slice.json |
Close each with `harness/bin/nrpic-run finish <run_id>` once `nrpic-queue status` shows it done. A chain cut between
segments is "incomplete": continue it with `nrpic-queue add --label <x>-cont --cmd
'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh <run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`.
Segment caps: nrpic-run gives floor(gpu-hours / 59 min) segments of 50 min each; give 1.5-2x the estimate.

## Processor runs (outputs under scratch/A-emd-pbh/<run_id>/ only; close each with nrpic-run finish)

- A-20261201-172359-61173d5 (res_id.sh, 2 cores): ID2 (P0's data at n = 128) and P2p data again, then id_slice.py on
  P0, ID2, P2p -> slice/id_slice.json, slice/fig_id_slice.png. Judge ID2 (i)-(ii) of the 09:22 entry; check that its
  P2p_mu0.3 files equal those of A-20261201-172832-0d02a5e (sha256).
- A-20261201-172403-ac06e1b (res_newton.sh NB, 3 threads, several hours): Newton in a box of side 40, 128^3 particles,
  256^3 mesh, to eta 7.0 -> NB/a2/a2.json, fig. Judge NB ([4.80, 5.10] t_H).
- A-20261201-172832-0d02a5e (p2p_prep.sh): DONE and closed; SM1, SM2 hold, SM3 failed as written; P2p's slice read
  by A-20261201-180611-3441b3f (P2p (i) refuted: 46.57, not 56.8).
- N2 (NOT started unless the table above says so): `harness/bin/nrpic-run submit --kind scouting --gate G2 --package
  tracks/A-emd-pbh/periodic_threshold --cores 3 --background --purpose "..." -- env OMP_NUM_THREADS=3 bash
  tracks/A-emd-pbh/periodic_threshold/scripts/res_newton.sh N2 '$NRPIC_RUN_DIR'
  /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-172359-61173d5/ID2_mu0.3/particles.nrp` once ID2's data exist and
  three cores are free; judge N2 ([3.85, 4.35] t_H mine; at or after 4.65 refutes "under-resolution").

## Next, in order

1. Judge what ended (above), figures looked at, outcomes in periodic_threshold/JOURNAL.md, OPEN.md updated. Only after
   ID2, N2, NB and P2p name or refute "under-resolution of the peak" may a cause of the spherical lateness be named;
   condition (c) is judged after that (0061 item 7).
2. Core's answer to outbox b49-deposit-steps-at-root-faces (level cap with prolongation? still in v0.10?).
3. (a): the smooth-profile bracket pair (decision 0056 item 3): prep_bh.py smooth_tophat at a delta_c whose exact LTB
   horizon forms near t ~ 45, lattices nestA/nestB, decks nest16_L32_fr and nest32_L32_fr, smoke test, predictions.
4. (d): if P2p shows the lateness is resolution, a triaxial member with P2p's settings on S1L's data serves (c) and (d).

## Packages

| Package | State | What remains |
|---|---|---|
| `stage/G2/derivation_check/` | finished (CHECK.md); applied in batch 49 | its trajectory reading of shell passages not re-read by the lead |
| `periodic_threshold/` | N-q128 holds, N-P0 refuted; ID2/NB/P2p running; RR1-RR3 queued | outcomes; N2 |
| `threshold_ball/` | entry 23 (DL) queued (q0140), entry 24 (FG) holds | DL outcome; smooth pair |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Restart files of preempted chains are not every restart dt (extra files at each SIGTERM): read the time from the
  header (restart_audit.py) before using one. RR1: peak.00006.rst is t = 166.56 (wall-limit write).
- Journal entry times: write the time `date` prints (corrected once more this session: SM-P2p 09:30 -> 09:27).
- The first-crossing time of a lattice cell is a lattice-scale event: compare shells at FIXED r0 between resolutions
  (id_slice.py gives the LTB crunch per shell), not only the first crossing.
- The reference B (LTB of the slice's metric) is already 16-17 per cent later than the continuum central collapse,
  because psi was solved with the smoothed deposit (CHECK.md 2.2): say which reference a lateness is against.
- make_field.py's ppc is points per cell PER DIRECTION (ppc 2 = 8 per cell); stagger defaults to odd ppc only, so
  even ppc needs --stagger yes to put a particle on the peak (make_peak_ic.py).
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`. Every in-run horizon mass
  is on ntheta 16, lmax 8; a mass that enters a result is repeated offline on 17/16 or finer (0059 item 1).
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
