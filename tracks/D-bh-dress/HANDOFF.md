# HANDOFF of D-bh-dress

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 02:45 PST, lead of batch 61, a short session): G0, G1 and G2 SIGNED (G1 and G2 with reservations;
coord/GATES.md). G3 open (60 card-hours, 17.34 used; queued caps 8 + 12). Scope: `scope/SCOPE_G3.md` with amendments
A1-A6 and the note under A6 (confirmed by ruling 0059 item 2). Read: G-8, G-12u, G-8-4N (G3-G1 holds in every bin; G3-G5
holds) and G-8-e1, the gauge leg: G3-G1 holds there too; G3-E1 FAILED as written and stays recorded as failed, quoted as a
systematic of 1.0e-3 at M/8 (ruling 0072 item 4). What is missing, claim by claim with card-hours: `stage/G3/OPEN.md`.
Owner D-bh-dress, branch `track/D-bh-dress`, worktree `wt/D-bh-dress`.

Run next: `cd /data/haiyangw/nrpic/wt/D-bh-dress && git merge --no-edit main && harness/bin/nrpic-ctx inbox &&
  git status --short && harness/bin/nrpic-queue list --owner D-bh-dress && squeue -u $USER`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md`; `g3/amend/JOURNAL.md` entries 18-22 (entry 22: the prediction of
G-12u-e1); `DISK.md`; coord/DECISIONS/0072 item 4.

## Card entries in the shared queue (two chains: this owner's limit, decision 0064 item 6; enter no third)

- q0159 D-G3-G8-16N (chain, cap 8, production, release core-v0.10 card build, priority 5, `--keep-rst 3`; entered
  01:56 PST, waiting): deck `g3/amend/decks/g3g816n.athinput` (G-8's deck with the 16N dust of
  D-20261202-092427-3136ab0; finder grid (16,8) ON PURPOSE, as G-8 and G-8-4N). Predictions g3/amend entries 19 and 21:
  cost [4.5, 8] (about 5.5 in about 7 segments), G3-G1 per bin, G3-G4 (rms(4N - 16N) below rms(N - 4N) in every 50 M
  window after 50 M, ratio [1.4, 3]; window means of N, 4N, 16N within 0.1 %).
- q0161 D-G3-G12u-e1 (chain, cap 12, production, release core-v0.9 card build = G-12u's, priority 5, `--keep-rst 3
  --keep-rst-list 12,13,14`; entered 02:36 PST, waiting): deck `g3/amend/decks/g3g12ue1.athinput` (G-12u's deck with
  shift_eta 1.0; grid (16,8) as G-12u). Prediction g3/amend entry 22: r(w) = Delta_12/Delta_8 on the six windows
  200-450 M decides A (mesh error carried by the coordinates: r about q = 0.32-0.47; median <= 0.60 and r <= 0.75 in
  five of six) against B (slicing change: r about 1; median >= 0.75 and r >= 0.60 in five of six); mixed between;
  neither above 1.33. Cost [7.5, 10.5]; radius ratio at 399 M [0.40, 0.60]; t = 0 mass 0.99974773 within 1e-9.
- Both: read when chain/STATUS is DONE, after `nrpic-run finish <run_id>` (the run id appears in `nrpic-queue list`
  once dispatched; closes of these sizes take 10-25 min). A chain cut between segments: continue it with
  `--cmd 'tracks/D-bh-dress/g2long/tools/continue_chain.sh <run_id>'` (the wrapper carries KEEP_RST and KEEP_RST_LIST
  on from chain/config.sh), then mark the cut entry done.

## What waits, in order

1. G-8-16N when q0159 ends: close, then read with a copy of `g3/amend/tools/gauge_read.py` or legs_read.py with a member
   "G-8-16N" (base g3g816n, data D-20261202-092427-3136ab0, h 1/8) and judge G3-G4 against entry 19.
2. G-12u-e1 when q0161 ends: close, then a copy of gauge_read.py with the member "G-12u-e1" (base g3g12ue1, h 1/12;
   pairs G-12u - G-12u-e1 and G-8 - G-8-e1), r per window against entry 22, a figure (Delta_8 and Delta_12 per window
   with q Delta_8 drawn), looked at. Then R2/R3: polished probes (16,8), (32,16), (48,24) of its last restart file
   (400 M) and of the kept 200 M file (one of rst 12-14: read its time), beside g3g12u.00026/.00013, g3g8.00025/.00016,
   g3g8e1.00018/.00009 (confirm each file's time first). Then the note's gauge paragraph and OPEN.md.
3. Processor work (at most 6 cores; none needs a card): (i) A2's per-particle reader: dtau_p = tau_p - tau_LTB(R_p;
   R0_p) per particle of a snapshot, areal radius from the z4c slice at the same time (SCOPE_G3 A2, A4 S4); map test on
   t = 0 data first; then D1* = twice FN4's largest |median dtau| on G2's snapshots (FK, FN4, FNQ, FL16 to 190 M;
   prediction P-A2, g3/amend entry 4), committed before any G3 snapshot is read; then G-8, G-12u, G-8-4N, G-8-e1 (G3-L1,
   Claim D, the lead half of G3-E1). (ii) Claim N (A4 S2): polished re-searches (tools/polish_probe.py, A16) of the
   restart files of ES-1L and V-1L at M/8 and M/16 over 100-300 M; k_max(h) at both meshes; prediction first.
4. The note: a note-style script for Fig. 14 (now the reader's figure) and a gauge-leg panel; registered run_all.
   main.pdf (27 pages, 1.35 MB) is committed (0072 item 4 lifts the 1 MB limit to the hook's 5 MB).
5. Then the G3 package (CHECKLIST, EVIDENCE, nrpic-stage collect/verify/report) and its independent verifier; whether
   it may go to review without G-12u-e1 is the gate reviewer's question (0072 item 4).

## What this session did (batch 61, short)

- Recorded ruling 0072 item 4 in stage/G3/OPEN.md (G3-E1 failed as written, quoted as a systematic of 1.0e-3 at M/8).
- G-12u-e1: deck (make_g3_decks.py --only12ue1), prediction entry 22 committed first (dd33d23), dry run, queue q0161.
- note/main.pdf rebuilt from the current source and committed (8cb57b0); DISK.md: R2/R3 partner files named, the two
  chains' disk; RISKS R35 updated, R37 new; acked decision 0072.

## Traps (kept; new ones marked)

(1) every input sets `fastflow/metric_drvts = interpolant` and `particles/ah_exc_factor = 0.8`. (2) ES data:
puncture bare mass m_p = 1.0239688282062387 (ES-F: 1.0). (3) psi = 1 outside the ES ball. (4) A non-finite run
exits 3 with `<base>.guard.txt`. (5) Tracers carry m = 1e-30. (6) trajmet records have 17 doubles; proper time
is index 12; snapshots carry every particle's proper time after the species array. (7) The finder writes into
`-d`. (8) The finder summary repeats times across restarts: take the LAST record; with diagnostics read the
status file and drop searches not found. (9) Never kill by pattern; never remove files through a path built
from a shell variable. (10) `nrpic-ctx ack` renumbers the inbox: ack by file name. (12) Restart numbers are
not times (G-12u's rst 00026 is 400 M; files written on SIGTERM sit between). (13) `nrpic-run submit` refuses an
unclean package: commit first; an untracked file blocks it too. (16) Horizon excision stops once the smallest
horizon radius exceeds ah_exc_max_growth x initial_radius_0; G3 uses 4 x 1.6. (17) The unpolished finder sits up
to ~6e-5 off the converged mass. (18) Removal records of preempted segments: fluxio.drop_overlaps. (20) Judge each
mesh against its own-mesh vacuum control. (21) Closes are slow: G-12u (189 GB) took about 25 min, G-8-4N (62 GB)
about 10 min. (25) FL16 and V-1L16 end at 299-299.75 M. (26) Close local background runs with `nrpic-run finish`
before reading them. (27) note/main.pdf is 1.1 MB. (28) A serial processor run of the G-8 deck takes ~17 min for
two cycles. (30) count blocks with `athena -m`; t = 0 horizon mass of these data is 1, M/8 finder offset -8.5e-3,
M/12 -2.5e-4. (33) card memory of the uniform family is about 6.1 GiB + 1696 bytes per cell. (34) a production
`nrpic-run submit` needs `--preregistered <path>`. (35) at M/6 the finder does not settle at t = 0 (reason 6), on
processors and on the card. (36) G-8's finder minus FK's grows from 6.5e-5 to 1.6e-4: compare polished with polished.
(37) `nrpic-run submit` with the local launcher runs the command in the FOREGROUND and is killed with its shell:
start it with the Bash tool's background mode, never under `timeout`. A submit checksums every file on its command
line (restart files of 7 GB take minutes). (38) a polished probe (polish_probe.py) searches the slice of the
restart file itself (status time = file time), so compare it with the run's own search at that time only if one
exists. (39) the deck grid (16,8) lies 2.2e-4 below (48,24); core recommends (17,16) for new decks; keep (16,8)
in any deck compared with G-8 or G-12u. (40) NEW: shift_eta changes the horizon's coordinate radius (eta 1: half of eta 2); compare members at equal eta, or state the gauge systematic (up to 1e-3 at M/8). (41) NEW: a serial processor smoke test of the 16N deck holds about 33 GiB and is slow (setup 221 s, then several minutes per cycle); give it 40 min. (42) main.pdf of the note is 1.35 MB; committed in batch 61 under ruling 0072 item 4 (the hook's 5 MB limit applies); latexmk may think a restored PDF is current: build with `latexmk -g`. (44) NEW: G-12u-e1 runs on core-v0.9 (G-12u's build), G-8-e1 and G-8-16N on v0.10, G-8 on v0.8: one build on this deck by K3/K4 (processors); state it with every comparison. (45) NEW: which restart file holds 200 M depends on the chain's segmentation; read the file's time before a probe compares it. (43) decks of G3 say 'core-v0.9' in their header but G-8-e1 ran on v0.10 (manifest code.exe is the authority; K3/K4 make them one build on the G-8 deck).
