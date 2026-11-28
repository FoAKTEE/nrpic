# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (coord/GATES.md,
             decision 0053; full checksum pass PASS, 3915 files, 2039.15 GB read again). Toward G2:
             plan `stage/G2/PLAN.md` (60 card-hours; items 29-44 card-hours). Two scope criteria do
             not fit as written (three resolutions of one r_p; the D >= 2 passage at two
             resolutions): said before the runs, request to orch. No gate passed by the lead.
headline:    The m/16 passage P1b (A + A2) to 200 M: binary disrupted at 120-133 M, m1 captured by
             M (common horizon from 137.5 M), m2 recedes (21.07 M at 200 M); Newton gives the
             reverse fates. The m/12 member (C2) is off the m/16 track already before 107 M
             (R28); its continuation past the capture is queued (q0113, prediction C42).
last-result: - F42 (F-20261128-183230-662ac2d, judged by F-20261128-190120-b4f091c, figure read):
               core-v0.9 reads A2's core-v0.5 card restart files as core-v0.5 does (identical
               finder mass, same iterations); polished and tight searches agree to 5e-9: heavy
               hole 1.0042858, 1.0042781, 1.0042733 at 90, 110, 128 M
             - F1 as decided in batch 35 is WRONG by 6.5e-5: the in-run upper branch (hrms 1e-8)
               is not the converged surface; the in-run searches cycle between 2-3 branches
             - F42-1, -3, -5 met; F42-2 refuted in its 3e-5 band (the offset is 6.5e-5)
             - C2 stopped by the Slurm I/O error at 106.69 M (9 of 24 segments), not its cap
decision:    G2 plan's order: C2 past the capture; offline polished finder; gauge leg at m/12;
             clump alone; first clump passage (decision 0053 item 2)
card jobs:   q0113 F-C2-to200 (priority 2, waiting at 11:03 PST): continue_chain.sh --reopen
             F-20261126-131751-89eaff8 23 --extra-input fastflow_diag.athinput; output in
             scratch/F-hills/F-20261126-131751-89eaff8/; read by b11_passage.py and a b34 copy (C42)
next:        1. when q0113 ends: finish C2, judge C42-1..5 (fates at m/12 against m/16)
             2. polished searches on A2's restart files after the merger (remnant mass with a
                converged surface) and on C2's files; core's answer on summary column 9
             3. after orch's answer on the G2 criteria: decks and predictions for the gauge leg
                and the clump alone (items 4.3, 4.4 of the plan)
readers:     stage/review_wave3/b42_finder_branches.py (restart headers, one-cycle searches,
             --replot judgement), b21_a2_state.py, b34_horizons.py, b11_passage.py
blockers:    the shared queue for q0113; orch's ruling on the two G2 criteria
needs:       orch: amend or allot for G2-a and G2-b (outbox g2-criteria-not-fitting-as-written);
             core: what summary column 9 (hrms) measures (outbox v05-restart-read-by-v09-...)
offers:      b42_finder_branches.py (restart-header reader, offline polished search on restart
             files), continue_chain.sh --reopen
budget:      G2 allotment 60 card-hours: 0 used so far; q0113 expected 10-14. This session 0
             card-hours; processors 6 threads for 27 min (finder test) and one core for seconds
