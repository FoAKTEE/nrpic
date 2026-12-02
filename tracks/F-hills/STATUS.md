# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (plan `stage/G2/PLAN.md` section 9; `stage/G2/PHASE_PLAN.md` sections 6-7).
             G2 is NOT complete: by decision 0072 item 5 the passage at D = 1.23 is not resolved on
             the family it was run on (finest region 1.8 m) and the passage item is NOT MET there;
             C7 FAIL. No gate passed by the lead.
headline:    The pair alone at m/12 (q0129, 0-140 M) ended and is read: it departs from m/16 by
             95.6 deg in phase and 3.4 M in separation at 140 M, and its orbit does not close
             (e_x 0.109 before its pericentre, at least 0.359 after), while m/16 closes its own
             (e_x 0.219 on both halves). m/12 is not a second mesh for the pair. Both 1.2-m members
             of the decision-0072 test are now entered (q0162, q0166).
last-result: - b64_pair_close (F-20261202-141448-22e24f6; first pass F-20261202-141355-94d7541),
               fig_b64_pair_close.png read: P61-1's bound applied to m/12 - m/16 is crossed at 42.1 M
               (0.15 M in separation) and 58.7 M (5 deg); da(m/12 - m/16) 0.16 M at 30 M, 3.0 M at
               130 M; no common surface (member masses 0.1260-0.1277); 9.53 card-hours, 12 segments
             - P46-1 MET, P46-2 second clause REFUTED (7.66 M at 130 M against 4.5-5.0), P46-3 MET,
               P64-1 MET, P64-2 REFUTED (e_x differ by 0.11 and >= 0.14), D56-3 140-M clause MET
predictions: P61-1 (5 deg, 0.15 M to 30 M), P61-2 (|da(m/24r12 - m/16r12)| at 30 M < 0.022 M;
             expected to FAIL), P61-3 (region at fixed m/16: |da| <= 0.08 M lets the 1.2-m family
             stand in), P61-4 (cost and disk). JOURNAL batch 61.
card jobs:   q0162 F-m24r12-to30: WAITING (priority 2, cap 8, keep-rst 3 + hills.00000.rst)
             q0166 F-m16r12-to30: WAITING since 14:12 UTC (priority 2, cap 4, same retention)
             run ids at dispatch; read by b60_pair_start.py / b64_pair_close.py extended (P61-1..4)
next:        1. when both 1.2-m members reach 30 M: close, read P61-1..P61-4 with figures; the 80-M
                member to orch only if P61-2 and P61-3 pass (and an allotment for it: outbox b64)
             2. if P61-2 fails: the passage ends as a gate item (0072 item 5); clump alone (PLAN 4.4):
                deck, processor smoke test, prediction, 2-4 card-hours
             3. package items without cards: C10-C13 figures, note v3, EVIDENCE/OPEN, fresh verifier
readers:     stage/review_wave3/b64_pair_close.py, b61_start_test.py, b60_pair_start.py,
             b56_pair_alone.py, b60_mesh_variants.py, b60_m24_fit.py, b56_disk.py, b46_two_res.py
blockers:    none; the 80-M member (if called for) does not fit the free allotment (outbox b64)
needs:       orch: rule on the allotment if P61-2 passes (outbox b64-allotment-if-p61-2-passes);
             core: the history row at a stop and the polished mass columns (outbox b46, unanswered)
budget:      G2 60 card-hours: about 44 used once q0129 (9.53) is counted, caps of q0162 (8) and
             q0166 (4) held: about 4 free. This session: 0 card-hours used; processors: 1 core for
             two readings and the checksum pass of q0129
disk:        scratch/F-hills about 2580 GiB (estimate: batch 61's 2538 + q0129's growth); q0129 347.3
             GiB, 339.7 GiB of it thinnable (DISK.md batch 64); nothing deleted
