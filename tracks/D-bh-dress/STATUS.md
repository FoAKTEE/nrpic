# STATUS of D-bh-dress

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (signed 2026-11-26, coord/GATES.md). G3 (growth law, infalling matter, null-test bound) open:
             scope/SCOPE_G3.md A1-A6 and the note under A6 of 2026-12-01; what is missing in stage/G3/OPEN.md.
             60 card-hours toward G3; 15.15 used (EG8 1.47, timing 0.05, G-8 2.20, T-6u 0.01, G-12u 8.55,
             G-8-4N 2.87). No G3 package is offered.
headline:    The code reproduces the exact LTB growth law at M/12 to +0.04 to +0.13 per cent in every 10 M bin
             from 50 to 494 M of the swallowed dust's proper time (G-12u, reader D-20261201-133352-d1a0523),
             at M/8 to +0.17 to +0.25 (G-8) and at M/8 with 4N to +0.22 to +0.24 (G-8-4N); from M/8 to M/12 the
             deviation falls 2.1-3.5 times in every 50 M window; the slope d ln M / d ln a agrees to 4.4e-3.
             Mesh error (no order, ruling 0051 item 3): |e8 - e12| <= 1.7e-3 raw, 9.9e-4 with A3's vacuum
             offsets - an offset of M_AH set in the first 20 M (growth after 20 M differs by -2.7e-4 +- 2.7e-4).
             Finder grid (decision 0057 item 3): the deck grid (16,8) lies 2.2e-4 below (48,24) at both meshes,
             equal to 3e-6 (D-20261201-124242-d313a1c): cancels between members, raises each deviation by 2.2e-4.
             T-6u: M/6 cannot find the horizon at t = 0 on the card either; G-6u is not run (A6).
             K4: core-v0.10 = core-v0.8 bytes on the G-8 deck (D-20261201-124227-ba1334a).
last-result: g3/amend/JOURNAL.md entries 14-17; stage/REVIEW-wave3.md section 29; stage/G3/OPEN.md.
failed:      this session: the mesh-difference band (entry 14 [1e-4, 8e-4]; measured 1.7e-3 raw); the
             particle-leg direction (4N lies 2-3e-4 ABOVE N after 200 M) and its rms band; G-12u's bin band
             [+0.05, +0.25] at its low end (0.040 %); PR1 on G-8 not testable as written (no own search at 400 M);
             first K4 submission D-20261201-124101-171bc5d cut by my own 60 s timeout (failed, on record).
             Earlier: STATUS of batch 41 (lead-bias band, K2 at M/6, S-4N count, S-e1 digits).
next:        1. Read G-8-e1 (q0128) when it ends: G3-E1's window means (legs_read.py with a G-8-e1 member)
             2. Processor work: A2's per-particle reader (t = 0 map test, D1* from FN4 on G2's snapshots, then
                G3 members); Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M; polish_probe.py)
             3. G-8-16N: data (esf_data.py at h/2.52), smoke test with memory, prediction, queue (cap 8)
blockers:    none for G-8-e1; G3-G4 needs G-8-16N; Claim D and G3-L1 need A2's reader
needs:       orch: g3-mesh-leg-read-and-a6-reading (confirm the item-by-item reading of A6's rule)
offers:      g3/amend/tools/legs_read.py (members against the exact LTB law, window means, vacuum offsets,
             member differences), polish_probe.py (polished re-search of restart files on several grids),
             probe_fig.py, k4_v10.py (byte identity of a build on the G-8 deck)
budget:      G3: 60 card-hours; used 15.15; queued cap 3.5 (q0128). Processors this session: K4 1 core
             (~18 min), grid probes 4 cores (~45 min), vacuum probes 1 core (~25 min), two readers 1 core.
card jobs:   q0128 D-G3-G8-e1 (chain, core-v0.10, priority 2): waiting (Slurm at the cap of five at 05:00).
relaxed lapse: no run uses it; G3 states why no other slicing is possible (SCOPE_G3 section 8).
