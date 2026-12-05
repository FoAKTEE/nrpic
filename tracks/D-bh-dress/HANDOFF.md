# HANDOFF of D-bh-dress

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-05 08:32 PST, lead of batch 77): G0, G1 and G2 SIGNED (G1 and G2 with reservations; coord/GATES.md).
G3 open, 30.90 of 60 card-hours used, NOTHING queued: every card member of Claim G has run and been read (G-8, G-12u,
G-8-4N, G-8-16N, G-8-e1, G-12u-e1). G3-G1, G3-G4, G3-G5 hold; G3-E1 failed as written (quoted systematic, 0072 item 4);
the M/12 gauge member read NEITHER (entry 24). What G3 lacks is processor work only: `stage/G3/OPEN.md`.
Owner D-bh-dress, branch `track/D-bh-dress`, worktree `wt/D-bh-dress`.

Run next: `cd /data/haiyangw/nrpic/wt/D-bh-dress && git merge --no-edit main && harness/bin/nrpic-ctx inbox &&
  git status --short && harness/bin/nrpic-run status D-20261205-162551-a00a5dd && squeue -u $USER`

Files to read first: `STATUS.md` (with the Delta table); `stage/G3/OPEN.md`; `g3/amend/JOURNAL.md` entries 22-24;
the answer of orch to outbox `20261205T163038Z__to-orch__g3-16n-and-gauge-m12-read.md` (partial verifier for Claim G?).

## Local run possibly still going at the end of batch 77

- R2 at M/12: D-20261205-162551-a00a5dd (polish_probe.py on g3g12ue1.00026 = 400 M of G-12u-e1, grids A16/A32/A48,
  3 jobs x 1 thread, started 08:26 PST). Output `scratch/D-bh-dress/D-20261205-162551-a00a5dd/r2e12/probes.json`.
  If its manifest says completed, read it against entry 23: (A48 - A16)/M_AH in [1.5e-4, 3e-4] and within 5e-5 of
  G-12u's 2.22e-4 (entry 17: G-12u A16 1.4906834150, A48 1.4910139520); refuted if it differs by more than 1e-4.
  Reproduction: G-12u-e1 has its own search at 400.0 M (summary): the A16 probe should agree within 5e-6. Write entry 25.
  If it is still "running" with no process left, close it with `nrpic-run finish <id> --status failed` and rerun.

## What waits, in order

1. Entry 25 (R2 at M/12). R3 (the 200 M slices g3g8e1.00009, g3g12ue1.00013, g3g8.00016, g3g12u.00013, twelve probes,
   about 1.5 hours on 6 cores) only if R2 at M/12 leaves the finder open as a candidate.
2. A2's per-particle reader (SCOPE_G3 A2, A4 S4): dtau_p = tau_p - tau_LTB(R_p; R0_p) per particle of a snapshot,
   areal radius from the z4c slice at the same time; map test on t = 0 data; then D1* = twice FN4's largest |median
   dtau| on G2's snapshots (FK, FN4, FNQ, FL16 to 190 M; prediction P-A2, g3/amend entry 4), committed before any G3
   snapshot is read; then the six G3 members (G3-L1, Claim D, and the split of the gauge Delta into a removal-moment
   part and a horizon-mass part: entry 24's open question). A natural helper package.
3. Claim N (A4 S2): polished re-searches (polish_probe.py) of ES-1L and V-1L restart files at M/8 and M/16 over
   100-300 M; k_max(h); prediction first. About 20 probes, 6-7 min each on 2 threads at M/8.
4. The note: 16N and the M/12 gauge leg in the growth-law section; note-style figures; registered run_all; PDF.
5. The G3 package (CHECKLIST, EVIDENCE, nrpic-stage collect/verify/report) and its independent verifier.
Optional card run (NOT needed for the gate; enter only with a ruling): a repeat of G-8 on the same build, 2.2
card-hours, to measure card run-to-run scatter (the third candidate of entry 22).

## What this session did (batch 77)

- Closed q0159 G-8-16N (D-20261203-023747-73b83c7) and q0161 G-12u-e1 (D-20261203-222421-27e4f97); read both with
  g4r_read.py (D-20261205-162620-187076f): G3-G4 holds as written; the M/12 gauge leg reads NEITHER.
- R2 at M/8 held (D-20261205-160825-465898a). Card-memory reading of all card runs (D-20261205-161441-3a3bfd8).
- OPEN.md, STATUS (Delta table), REVIEW-wave3 section 31, DISK.md, RISKS (R35, R37 closed, R38, R39), outbox to orch.

## Traps (kept; new ones marked)

(1) every input sets `fastflow/metric_drvts = interpolant` and `particles/ah_exc_factor = 0.8`. (2) ES data:
puncture bare mass m_p = 1.0239688282062387 (ES-F: 1.0). (3) psi = 1 outside the ES ball. (4) A non-finite run
exits 3 with `<base>.guard.txt`. (5) Tracers carry m = 1e-30. (6) trajmet records have 17 doubles; proper time
is index 12; snapshots carry every particle's proper time after the species array. (7) The finder writes into
`-d`. (8) The finder summary repeats times across restarts: take the LAST record; with diagnostics read the
status file and drop searches not found. (9) Never kill by pattern; never remove files through a path built
from a shell variable. (10) `nrpic-ctx ack` renumbers the inbox: ack by file name. (12) Restart numbers are
not times: read the header (slicemass.rst_open). (13) `nrpic-run submit` refuses an unclean package: commit first.
(16) Horizon excision stops once the smallest horizon radius exceeds ah_exc_max_growth x initial_radius_0; G3 uses
4 x 1.6. (17) The unpolished finder sits up to ~6e-5 off the converged mass. (18) Removal records of preempted
segments: fluxio.drop_overlaps (none needed for the two chains of batch 77). (20) Judge each mesh against its own-mesh
vacuum control. (21) Closes are slow: 27 GB took 7 min, 44 GB 14 min (batch 77); run them in the background, one
after the other. (26) Close local background runs with `nrpic-run finish` before reading them. (28) A serial
processor run of the G-8 deck takes ~17 min for two cycles. (30) count blocks with `athena -m`. (33) card memory of
the uniform family is about 6.1 GiB + 1696 bytes per cell. (34) a production `nrpic-run submit` needs
`--preregistered <path>` (hit again in batch 77). (36) G-8's finder minus FK's grows from 6.5e-5 to 1.6e-4: compare
polished with polished. (37) `nrpic-run submit` with the local launcher runs in the FOREGROUND: start it with the
Bash tool's background mode, never under `timeout`, never with a trailing `&` inside a backgrounded shell; a submit
checksums every file on its command line (a 6.8 GB restart file takes minutes). (38) a polished probe searches the
slice of the restart file itself. (39) the deck grid (16,8) lies 2.0-2.2e-4 below (48,24); keep (16,8) in any deck
compared with G3 members. (40) shift_eta changes the horizon's coordinate radius (eta 1: 0.48 of eta 2 at both
meshes). (44) G-12u-e1 ran on core-v0.9, G-8-e1 and G-8-16N on v0.10, G-8 on v0.8: one build on the G-8 deck by K3/K4.
(46) NEW: the window means e-bar pair M_AH at the removal time with M_LTB at the particle's proper time, so a gauge
change moves them through the removal moment as well as through M_AH (entry 24: at M/12 the e-bar difference is 2-4
times the relative mass difference). (47) NEW: G-16u needs 132.6 GiB (est.); no single Delta card holds it; the G3
decks use removal_record and acc_nsphere, which stop on more than one MPI rank.
