# STATUS of D-bh-dress

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (signed 2026-11-26, coord/GATES.md). G3 (growth law, infalling matter, null-test bound) open:
             scope/SCOPE_G3.md A1-A6 and the note under A6 (confirmed, ruling 0059 item 2); what is missing in
             stage/G3/OPEN.md. 60 card-hours toward G3; 17.34 used (EG8 1.47, timing 0.05, G-8 2.20, T-6u 0.01,
             G-12u 8.55, G-8-4N 2.87, G-8-e1 2.19); queued caps 8 (q0159) + 12 (q0161). No G3 package is offered.
headline:    The code reproduces the exact LTB growth law at M/12 to +0.04 to +0.13 per cent in every 10 M bin
             from 50 to 494 M (G-12u), at M/8 to +0.17 to +0.25 (G-8), +0.22 to +0.24 with 4N, and +0.19 to
             +0.34 with the shift damping halved (G-8-e1, gauge read D-20261202-094032-e24dab7).
             Gauge leg G3-E1 (bound 3e-4): FAILED as written and stays recorded as failed; quoted as a
             systematic of 1.0e-3 at M/8 (decision 0072 item 4). shift_eta 1 moves the M/8 window means by up
             to 9.9e-4 after 150 M (a smooth drift of M_AH, -2.0e-3 at 300-400 M), below the mesh difference in
             every window; the horizon's coordinate radius halves. Cause: the M/12 member G-12u-e1 (q0161) decides
             between mesh error carried by the coordinates (r = Delta_12/Delta_8 about 0.32-0.47) and a slicing
             change (r about 1), g3/amend entry 22.
             Mesh error (no order): |e8 - e12| <= 1.7e-3 raw, 9.9e-4 with vacuum offsets, an offset set in the
             first 20 M. Finder grid: (16,8) lies 2.2e-4 below (48,24) at both meshes.
last-result: g3/amend/JOURNAL.md entries 18-22; stage/G3/OPEN.md; DISK.md; note/main.pdf (27 pages) committed.
failed:      this session: none measured (no run read). Batch 60: G3-E1 (expected <= 1.5e-4, measured 9.9e-4),
             P-E1b/c/d, G-8-e1's bin band at its top (0.342 against 0.30), the stated reason "slicing unchanged".
next:        1. G-8-16N (q0159) read when it ends: G3-G4 (S-16N held, entry 21)
             2. G-12u-e1 (q0161) read when it ends: r per window (entry 22), then probes R2/R3 on processors
             3. A2's per-particle reader (t = 0 map test, D1* from G2's snapshots), then Claim D and G3-L1;
                Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M)
blockers:    G3-G4 needs G-8-16N; Claim D and G3-L1 need A2's reader; the cause of the gauge difference needs
             G-12u-e1 (entered, waiting); whether G3 may go to review without it is the gate reviewer's question.
needs:       none open (0072 item 4 answered g3-gauge-leg-refuted-16n).
offers:      g3/amend/tools/gauge_read.py, legs_read.py, polish_probe.py, make_g3_decks.py (--only16n,
             --only12ue1), stage/disk/disk_read.py, g2long/tools/continue_chain.sh (passes KEEP_RST on)
budget:      G3: 60 card-hours; used 17.34, queued caps 20 (expected about 14). Processors this session: one
             LaTeX build of the note; no simulation or analysis run.
card jobs:   q0159 D-G3-G8-16N (chain, cap 8, priority 5, keep-rst 3) waiting since 01:56 PST;
             q0161 D-G3-G12u-e1 (chain, cap 12, priority 5, keep-rst 3, keep-rst-list 12,13,14) waiting since
             02:36 PST. Two chains: the limit (decision 0064 item 6).
relaxed lapse: no run uses it; G3 states why no other slicing is possible (SCOPE_G3 section 8).
disk:        1145 GiB under scratch/D-bh-dress (D-20261202-092720-6481ed2); 624 GiB of intermediate restart
             files of ended runs could be thinned on the user's word (DISK.md, named files listed); nothing
             deleted. New chains: about 36 GB (q0159) and at most about 65 GB (q0161).
