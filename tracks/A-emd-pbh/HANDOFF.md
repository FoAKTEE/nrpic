# HANDOFF of A-emd-pbh

Written for a reader with no memory, by the lead of batch 62 (wave 3), 2026-12-02 ~03:15 PST.

State in three lines: G0 and G1 are signed. Gate G2 was NOT PASSED (decision 0047) and stays so; the second review is
limited to conditions (a)-(d), whose state is in stage/G2/OPEN.md: (a) NOT met, (b) PARTLY (only RR2's quarter clause
left), (c) NOT JUDGED until P2p has run (0061 item 7), (d) NOT met (0.514 on core-v0.10).

Owner: A-emd-pbh, branch `track/A-emd-pbh`, worktree `/data/haiyangw/nrpic/wt/A-emd-pbh`.
Run first: `cd /data/haiyangw/nrpic/wt/A-emd-pbh && git merge --no-edit main && git status --short &&
harness/bin/nrpic-queue list | grep A-emd; harness/bin/nrpic-ctx inbox; test -e /data/haiyangw/nrpic/locks/PAUSE && echo PAUSED`

Files to read first: `STATUS.md`; `stage/G2/OPEN.md` (conditions with queue ids; every Newtonian control in both
measures; the fresh-reader list for P2p); `periodic_threshold/JOURNAL.md` from "2026-12-02 02:56 PST" to the end (NP,
NM, J reader, N64, the revised P2p expectation, N64/NP64 predictions, the spread test plan of 03:04);
`stage/REVIEW-wave3.md` section 21.

## What batch 62 established (all on processors; runs closed)

- The Newtonian spherical lateness is set by the MESH, not the particle spacing (J measure, against 3.716 t_H): N-P0
  (h_p 0.3125, h_m 0.156) 29.0; NP (0.156, 0.156) 27.6; N2 (0.156, 0.078) 11.2; N64 (0.3125, 0.3125) 64.3; NM (0.3125,
  0.078) -32.2 (early: mesh finer than half the particle spacing overshoots). Runs: NP A-20261202-054520-4963fc5, NM
  A-20261202-055650-2153618, N64 A-20261202-110311-b59d53d; readers A-20261202-105640-a3215a1, A-20261202-105929-b9e7a1b,
  A-20261202-111003-bda1e6d; summary A-20261202-110046-9bb3966 (newton_measures.py, fig_newton_measures.png).
- At the smoothing of the root-capped GR source the Newtonian rule gives 54 per cent; P0L is 55 per cent late against
  the GR continuum [JUDGEMENT]. So P2p (8 particles per root cell, cap still at the root) is expected NOT to cure the
  lateness: expectation written before it runs (journal 03:02): tau in [56, 63], (ii') fails.

## Card runs of A (shared queue; A has two chains in Slurm/queue: do not add a third)

| queue | label | run id | what | predictions | reader |
|---|---|---|---|---|---|
| q0139 | a-rr2-s1lq-4seg | A-20261202-062750-f188241 | RR2 = S1L-q to t = 360; segment 2 ended at t = 343.9 (03:18), segment 3 queued as job 6075 (pending at 03:24); snapshots to t = 340 | periodic_threshold 2026-12-01 04:35 RR2 (crossing (340, 345], or 350 at the latest; no found row) | a2_invariant.py as RR3 (A-20261201-175652-9864136); horizon_status_0.txt (none accepted to t = 343.5, all reason 4) |
| q0140 | a-dl-faces64-3seg | A-20261202-102910-0e8d04c | DL: ball d0.42, mesh B, faces at 64, to 51, 3 segments; job 6072 PENDING | threshold_ball entry 23 DL1-DL3 | rt2a_judge.py (adapt the member list) |
| q0144 | a-p2p-sph2x | registered at dispatch | P2p: P0's peak at 2x2x2 particles per root cell (data A-20261201-172832-0d02a5e/P2p_mu0.3), 64^3 mesh, peak_leak.athinput, v0.10, finder off, to t = 105, 3 segments; WAITING | 2026-12-01 10:06 (ii'), 21:46 cap clause, 2026-12-02 03:02 expectation | a2_invariant.py --n 128; shell passages as in derivation_check/scripts/p0l_check.py; compare with A-20261201-180611-3441b3f |
Close each finished run with `harness/bin/nrpic-run finish <run_id>`. A chain cut between segments is "incomplete":
continue it with `nrpic-queue add --label <x>-cont --cmd 'tracks/A-emd-pbh/threshold_ball/scripts/continue_chain.sh
<run_id> <MAX_SEGMENTS>'` then `nrpic-queue mark-done <id>`; the wrapper must pass KEEP_RST and KEEP_RST_LIST on from
the chain's chain/config.sh (0070 item 3; none of A's three entries sets them).

## Processor run that may still be going

- NP64 (A-20261202-110312-33d57a0): ID2's 128^3 particles on a 64^3 Fourier mesh (P2p's Newtonian twin), 3 threads,
  started 03:03, ~35 min, output `scratch/A-emd-pbh/A-20261202-110312-33d57a0/NP64/` (a2/a2.json inside). If the
  journal has no "Outcome NP64" entry: close it (`nrpic-run finish`), run crossing_check.py on it (--box 20 --n 128
  --tmin 5.5), judge against 03:02 (within one snapshot of N64's J (5.996, 6.200]; refuted if two or more snapshots
  earlier), add it to newton_measures.py's RUNS table and rerun that script registered.

## Next, in order

1. P2p (q0144) when it runs: (ii'), the cap clause, the 03:02 expectation; give the fresh reader the list in OPEN.md.
2. Core's spread of capped clouds (0072 item 7, branch core/tracks-acf): when `scratch/core/exe/core_tracks-acf/READY`
   exists, run S0a-S0d on processors (journal 03:04), then enter P0S + P0C as ONE batch entry at priority 2 (about 1.0
   card-hours; option name from READY). Do not enter anything before the executables are published.
3. RR2 when it ends: crossing against (340, 345], the no-acceptance clause (weak: reason 4 everywhere; RISKS 73).
4. DL (q0140) for (a); the smooth-profile bracket pair only after a chain slot frees.
5. c_sph in the global J on both sides (RISKS 74; fresh reader item (iv)).

## Packages

| Package | State | What remains |
|---|---|---|
| `periodic_threshold/` | NP, NM, N64 read; J reader of every Newtonian control; spread test planned | NP64 (if not read), P2p, RR2, spread test |
| `threshold_ball/` | entry 23 (DL) submitted (q0140), entry 24 (FG) holds | DL outcome; smooth pair |
| `stage/G2/derivation_check/` | finished; its c_sph read with the central-cell J (RISKS 74) | restate c_sph in the global J |
| `stage/disk/` | du_runs.sh, thin_list.py; DISK.md updated (981 GB) | keep rule for detection-time files; RR2's keep rule |
| `conv_ball/`, `note/`, `szekeres/` | unchanged | new results of the next review |

## Traps

- Journal entry times: run `date` FIRST and write what it prints (wrong again four times in batch 62, each corrected).
- The J measure of every reader of the track (a2_invariant.py, crossing_check.py) is the minimum over the lattice; the
  checker's p0l_check.py used the central cell. On N-P0 they differ by one snapshot.
- A Newtonian control with the mesh finer than half the particle spacing crosses EARLY (NM): do not read it as a cure.
- Restart files of preempted chains are not every restart dt: read the time from the header before using one.
- deposit_adaptive puts the peak's cap at the root level for one particle per root cell AND for eight below 4 rho_m.
- Box decks: `flow = shear`; found or not found is ONLY in `<base>.horizon_status_<n>.txt`; a mass that enters a result
  is repeated offline on 17/16 or finer (0059 item 1).
- crossing_check.py reads every snapshot (150 MB each at 128^3): minutes when the disk is busy.
- Chains with deposit_adaptive = true continued on any release up to v0.9 are not gate results (0055 item 3).
