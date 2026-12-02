# HANDOFF of D-bh-dress

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-02 01:55 PST, lead of batch 60): G0, G1 and G2 SIGNED (G1 and G2 with reservations;
coord/GATES.md). G3 open (60 card-hours, 17.34 used). Scope: `scope/SCOPE_G3.md` with amendments A1-A6 and the note
under A6 (confirmed by ruling 0059 item 2). Read: G-8, G-12u, G-8-4N (G3-G1 holds in every bin; G3-G5 holds) and now
G-8-e1, the gauge leg: G3-G1 holds there too, but G3-E1 is REFUTED (shift_eta 1 moves the M/8 window means by up to
9.9e-4 against the bound 3e-4; it is below the mesh difference in every window; quoted as a systematic by section 8).
What is missing, claim by claim with card-hours: `stage/G3/OPEN.md`.
Owner D-bh-dress, branch `track/D-bh-dress`, worktree `wt/D-bh-dress`.

Run next: `cd /data/haiyangw/nrpic/wt/D-bh-dress && git merge --no-edit main && harness/bin/nrpic-ctx inbox &&
  git status --short && harness/bin/nrpic-queue list --owner D-bh-dress && squeue -u $USER`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md`; `g3/amend/JOURNAL.md` entries 18-21 (predictions and outcomes of
this session); `DISK.md`; the orchestrator's answer to `outbox/20261202T095624Z__to-orch__g3-gauge-leg-refuted-16n.md`.

## Card entries in the shared queue

- q0159 D-G3-G8-16N (chain, cap 8, production, release core-v0.10 card build, priority 5, `--keep-rst 3`; entered
  01:56 PST, waiting): deck `g3/amend/decks/g3g816n.athinput` (G-8's deck with the 16N dust of
  D-20261202-092427-3136ab0; finder grid (16,8) ON PURPOSE, as G-8 and G-8-4N). Predictions g3/amend entries 19 and 21:
  cost [4.5, 8] (about 5.5 in about 7 segments), G3-G1 per bin, G3-G4 (rms(4N - 16N) below rms(N - 4N) in every 50 M
  window after 50 M, ratio [1.4, 3]; window means of N, 4N, 16N within 0.1 %). Read when chain/STATUS is DONE, after
  `nrpic-run finish <run_id>` (the run id appears in `nrpic-queue list` once dispatched). It is this owner's only
  chain (limit two, decision 0064 item 6). If it is cut between segments, continue it with
  `--cmd 'tracks/D-bh-dress/g2long/tools/continue_chain.sh <run_id>'` (the wrapper now carries KEEP_RST on).

## What waits, in order

1. G-8-16N (the card entry above) when it ends: close with `nrpic-run finish`, then read with a copy of
   `g3/amend/tools/gauge_read.py` or legs_read.py with a member "G-8-16N" (base g3g816n, data
   D-20261202-092427-3136ab0, h 1/8) and judge G3-G4 (entry 19 and SCOPE_G3 section 4: rms(4N - 16N) below rms(N - 4N)
   in every 50 M window after 50 M, ratio in [1.4, 3]; window means of N, 4N, 16N within 0.1 per cent; cost [4.5, 8]).
2. Processor work (at most 6 cores; none of it needs a card):
   (i) A2's per-particle reader: dtau_p = tau_p - tau_LTB(R_p; R0_p) per particle of a snapshot, areal radius from the
   z4c slice at the same time (SCOPE_G3 A2, A4 S4); map test on t = 0 data first; then D1* = twice FN4's largest
   |median dtau| on G2's snapshots (FK, FN4, FNQ, FL16 to 190 M; prediction P-A2, g3/amend entry 4), committed before
   any G3 snapshot is read; then G-8, G-12u, G-8-4N, G-8-e1 (G3-L1, Claim D, the lead half of G3-E1).
   (ii) Claim N (A4 S2): polished re-searches (tools/polish_probe.py, A16) of the restart files of ES-1L and V-1L at
   M/8 and M/16 over 100-300 M; k_max(h) at both meshes; prediction first. Those restart files are named in DISK.md.
3. The note: a note-style script for Fig. 14 (now the reader's figure) and a gauge-leg panel; registered run_all;
   a PDF under 1 MB (or an orchestrator ruling on the size). Ledger part 12 is in (runs D-20261202-094238-f278326 and
   D-20261202-094259-acf2af5); section text has the gauge paragraph; pages 13 and 27 looked at.
4. Then the G3 package (CHECKLIST, EVIDENCE, nrpic-stage collect/verify/report) and its independent verifier.

## What this session did (batch 60)

- Closed q0128 (G-8-e1: 206 files, 52.9 GB, 2.19 card-hours) and read it (gauge_read.py, D-20261202-094032-e24dab7,
  figure looked at): G3-E1 refuted (entry 20); the horizon's coordinate radius halves with shift_eta 1.
- 16N: data D-20261202-092427-3136ab0 (13613248 dust), deck g3g816n, smoke S-16N D-20261202-092657-5d187c5 (entry 21).
- continue_chain.sh passes KEEP_RST/KEEP_RST_LIST (and MAX_TERM_IN_A_ROW) from chain/config.sh; dry test 11/11
  (g2long entry 28; tools/test_continue_keep.sh).
- DISK.md from a registered reading (D-20261202-092720-6481ed2): 1145 GiB, 624 GiB thinnable, G-12u first (160.7 GiB).
- Note: ledger part 12 for the section "Growth law on two meshes" plus the gauge leg; the gauge paragraph; notation eta.
- Acked seven orchestrator messages (rulings 0059, releases v0.11 and v0.12, decisions 0063, 0064, 0069, 0070).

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
in any deck compared with G-8 or G-12u. (40) NEW: shift_eta changes the horizon's coordinate radius (eta 1: half of eta 2); compare members at equal eta, or state the gauge systematic (up to 1e-3 at M/8). (41) NEW: a serial processor smoke test of the 16N deck holds about 33 GiB and is slow (setup 221 s, then several minutes per cycle); give it 40 min. (42) NEW: main.pdf of the note is above 1 MB (1.35 MB); the committed one is the build of 2026-12-01, the current build is in scratch/D-bh-dress/tmp/note_main_b60.pdf. (43) NEW: decks of G3 say 'core-v0.9' in their header but G-8-e1 ran on v0.10 (manifest code.exe is the authority; K3/K4 make them one build on the G-8 deck).
