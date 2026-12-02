# STATUS of D-bh-dress

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (signed 2026-11-26, coord/GATES.md). G3 (growth law, infalling matter, null-test bound) open:
             scope/SCOPE_G3.md A1-A6 and the note under A6 (confirmed, ruling 0059 item 2); what is missing in
             stage/G3/OPEN.md. 60 card-hours toward G3; 17.34 used (EG8 1.47, timing 0.05, G-8 2.20, T-6u 0.01,
             G-12u 8.55, G-8-4N 2.87, G-8-e1 2.19). No G3 package is offered.
headline:    The code reproduces the exact LTB growth law at M/12 to +0.04 to +0.13 per cent in every 10 M bin
             from 50 to 494 M (G-12u), at M/8 to +0.17 to +0.25 (G-8), +0.22 to +0.24 with 4N, and +0.19 to
             +0.34 with the shift damping halved (G-8-e1, gauge read D-20261202-094032-e24dab7).
             Gauge leg (G3-E1, bound 3e-4): REFUTED - shift_eta 1 moves the M/8 window means by up to 9.9e-4
             after 150 M, a smooth drift of M_AH that levels off near -2.0e-3; below the mesh difference
             (1.1-1.9e-3) in every window; quoted as a systematic (scope section 8). With shift_eta 1 the
             horizon's coordinate radius is half (2.18 against 4.53 M at 400 M): cause not named.
             Mesh error (no order): |e8 - e12| <= 1.7e-3 raw, 9.9e-4 with vacuum offsets, an offset set in the
             first 20 M. Finder grid: (16,8) lies 2.2e-4 below (48,24) at both meshes.
last-result: g3/amend/JOURNAL.md entries 18-20; stage/REVIEW-wave3.md section 30; stage/G3/OPEN.md; DISK.md.
failed:      this session: G3-E1 (gauge leg; expected <= 1.5e-4, measured 9.9e-4) and P-E1b/c/d; entry 18's
             G-8-e1 band at its top (0.342 against 0.30); my stated reason "slicing unchanged" (the deck
             advects the lapse); two journal headers written ahead of the clock (corrected); the first ledger
             run had a doubled backslash (rerun). Earlier: STATUS of batch 46.
next:        1. G-8-16N: S-16N smoke outcome (entry 21), then the card chain (cap 8, priority 5, --keep-rst 3)
             2. A2's per-particle reader (t = 0 map test, D1* from G2's snapshots), then Claim D and G3-L1;
                Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M)
             3. Note: figures in the note's style (Fig. 14, a gauge panel), run_all, a PDF under 1 MB
blockers:    G3-G4 needs G-8-16N; Claim D and G3-L1 need A2's reader; the cause of the gauge difference
             needs G-12u-e1 (proposed to orch, not entered)
needs:       orch: g3-gauge-leg-refuted-16n (whether the gauge systematic as quoted suffices or G-12u-e1 runs)
offers:      g3/amend/tools/gauge_read.py (a member against G-8 beside the mesh and particle legs),
             legs_read.py, polish_probe.py, stage/disk/disk_read.py (registered disk reading with named
             restart files), g2long/tools/continue_chain.sh (passes KEEP_RST/KEEP_RST_LIST on; test 11/11)
budget:      G3: 60 card-hours; used 17.34. Processors this session: 1 core each for the 16N data (110 s),
             the smoke test (S-16N, ~35 GiB resident), the disk reading, two readers, two ledger runs.
card jobs:   none of this owner in Slurm or the queue at 01:50 PST except what HANDOFF names.
relaxed lapse: no run uses it; G3 states why no other slicing is possible (SCOPE_G3 section 8).
disk:        1145 GiB under scratch/D-bh-dress; 624 GiB of intermediate restart files of ended runs could be
             thinned on the user's word (DISK.md); nothing deleted.
