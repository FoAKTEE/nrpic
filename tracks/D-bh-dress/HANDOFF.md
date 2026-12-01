# HANDOFF of D-bh-dress

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-01 05:45 PST, lead of batch 46): G0, G1 and G2 SIGNED (G1 and G2 with reservations;
coord/GATES.md). G3 open (60 card-hours, 15.15 used). The scope is `scope/SCOPE_G3.md` with amendments A1-A6 and
the note under A6 of 2026-12-01: the mesh leg is G-8 and G-12u with NO order (T-6u, the card test of M/6, did not
find the horizon at t = 0; ruling 0051 item 3). G-8, G-12u and G-8-4N are read (G3-G1 holds in every bin of every
member; G3-G5 holds). What is missing, claim by claim with card-hours: `stage/G3/OPEN.md`.
Owner D-bh-dress, branch `track/D-bh-dress`, worktree `wt/D-bh-dress`.

Run next: `cd /data/haiyangw/nrpic/wt/D-bh-dress && git merge --no-edit main && harness/bin/nrpic-ctx inbox &&
  git status --short && harness/bin/nrpic-queue list --owner D-bh-dress && squeue -u $USER`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md`; `g3/amend/JOURNAL.md` entries 14-17 (predictions and outcomes of
this session); `scope/SCOPE_G3.md` section 11 (A6 and the note under it); the orchestrator's answer to
`outbox/20261201T133709Z__to-orch__g3-mesh-leg-read-and-a6-reading.md` (inbox).

## Card entries in the shared queue

- q0128 D-G3-G8-e1 (chain, cap 3.5, production, release core-v0.10 card build, priority 2): deck
  `g3/amend/decks/g3g8e1.athinput` (G-8 with shift_eta 1.0; finder grid (16,8) ON PURPOSE, equal to G-8's, so the gauge
  leg compares like with like; core recommends (17,16) for new decks). Waiting at 05:00 (Slurm held five jobs of A
  and B). Read when chain/STATUS is DONE, after `nrpic-run finish <run_id>`: add a member "G-8-e1" to
  `g3/amend/tools/legs_read.py` MEMBERS (base g3g8e1, data D-20261121-203042-82deeec, h 1/8) or a copy of it, and judge
  G3-E1 (A4 S6) against g3/amend entry 14: window means of e_h within 3e-4 of G-8's in every 50 M window; cost
  [1.9, 3.0]; no reason 5. The lead half of G3-E1 waits for A2's reader.

## What waits, in order

1. G-8-e1 read (above).
2. Processor work (at most 6 cores; nothing of it needs a card):
   (i) A2's per-particle reader: dtau_p = tau_p - tau_LTB(R_p; R0_p) per particle of a snapshot, areal radius from the
   z4c slice at the same time (SCOPE_G3 A2, A4 S4); the map test on t = 0 data first; then D1* = twice FN4's largest
   |median dtau| on G2's snapshots (FK, FN4, FNQ, FL16 to 190 M; prediction P-A2, g3/amend entry 4), committed before
   any G3 snapshot is read; then G-8, G-12u, G-8-4N (G3-L1, D1, D2) - the lead correction then replaces G-8's tracer
   brackets in legs_read.py.
   (ii) Claim N (A4 S2): polished re-searches (tools/polish_probe.py, A16) of the restart files of ES-1L and V-1L at
   M/8 and M/16 over 100-300 M; k_max(h) at both meshes; prediction first. The three vacuum probes at 200 M of this
   session reproduce FP's tight values to 7e-9 (D-20261201-125406-d4a8a2d).
   (iii) G-8-16N: data by flux_tools/esf_data.py at lattice h/2.52 (about 1.36e7 particles), processor smoke test
   with host memory (4N took 31.4 GiB) and a card-memory estimate, deck by make_g3_decks.py, prediction (P-A4: cost
   [4.5, 8]), queue (chain, cap 8, priority 2).
3. The note: section "Growth law on two meshes" (sec:g3) is WRITTEN in note/main.tex with Fig. fig_g3legs (a copy of
   D-20261201-133352-d1a0523/legs_read.png); it compiles (26 pages, pages 14-15 looked at). Owed: a note script that
   remakes the figure in the note's style (titles without criterion labels), ledger rows for every number of the
   section (runs D-20261201-133352-d1a0523, D-20261201-124242-d313a1c, D-20261201-133715-bd0780f), a registered
   run_all, and main.pdf: the rebuilt PDF is 1.34 MB, above this session's 1 MB commit limit, so the committed
   main.pdf is the old build (the new one is in scratch/D-bh-dress/tmp/note_main_b46.pdf).
4. Then Claim D at G-12u, the G3 package (CHECKLIST, EVIDENCE, nrpic-stage collect/verify/report) and its verifier.

## What this session did (batch 46)

- Queued q0128 (G-8-e1) first; K4 (v0.10 = v0.8 bytes on the G-8 deck); closed T-6u, G-12u, G-8-4N.
- Note under A6 (before the read): which reading needs which part of A5's processor work.
- Polished probes: vacuum offsets at 4, 8, 16 cells per M (A3); the finder grid on one slice per mesh (0057 item 3).
- Read G-12u and G-8-4N with legs_read.py (entry 16); grid outcome (entry 17); stage/G3/OPEN.md; REVIEW section 29.
- Outbox: g3-mesh-leg-read-and-a6-reading (request). Acked: release-core-v0.10, rulings-0057, decision-0058,
  core's finder-angular-grid message.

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
(37) NEW: `nrpic-run submit` with the local launcher runs the command in the FOREGROUND and is killed with its shell:
start it with the Bash tool's background mode, never under `timeout`. A submit checksums every file on its command
line (restart files of 7 GB take minutes). (38) NEW: a polished probe (polish_probe.py) searches the slice of the
restart file itself (status time = file time), so compare it with the run's own search at that time only if one
exists. (39) NEW: the deck grid (16,8) lies 2.2e-4 below (48,24); core recommends (17,16) for new decks; keep (16,8)
in any deck compared with G-8 or G-12u.
