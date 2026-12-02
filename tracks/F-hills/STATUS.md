# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (plan `stage/G2/PLAN.md` section 8; `stage/G2/PHASE_PLAN.md` sections 6-7).
             G2 is NOT complete: by decision 0072 item 5 the passage at D = 1.23 is not resolved on
             the family it was run on (finest region 1.8 m) and the passage item is NOT MET there;
             C7 FAIL. No gate passed by the lead.
headline:    Decision 0072 item 5 approved the one test of whether a resolvable family exists: the
             pair alone with the 1.2-m finest region at m/24 and m/16 to 30 M. bin_m24r12 is entered
             (q0162, priority 2, retention); bin_m16r12 enters when q0129 ends (two chains per owner).
             The 80-M member only if |da(m/24r12 - m/16r12)| at 30 M < 0.022 M (P61-2).
last-result: - start test of both decks on the core-v0.5 processor build, one cycle, finder 17/16:
               exit 0, 1966 and 1674 MeshBlocks, member masses at t = 0 within 5.1e-6 of bin_m16's
               (16, 8) values (F-20261202-104037-ef6bdb5, read F-20261202-104927-54ca2d3): P61-0 MET
             - for these small horizons the finder grid moves the t = 0 mass by about 4e-6, not 1.8e-4
             - two earlier attempts failed by my test design (output overrides refused by AthenaK):
               F-20261202-103731-fcc914d, F-20261202-104008-aba9df7
predictions: P61-1 (bound to 30 M: 5 deg, 0.15 M; first-minimum clauses wait for 80 M), P61-2 (drift:
             expected to FAIL, da 0.04-0.16 M), P61-3 (region at fixed m/16: da 0.03-0.16 M; at most
             0.08 M lets the 1.2-m family stand in), P61-4 (cost 5.6-6.0 and 2.6-3.3 card-hours;
             disk below 0.03 TB each). JOURNAL batch 61.
card jobs:   q0129 F-B12-to140 = F-20261201-132855-a0e2e04: chain, 10 segments done, 125.12 M, job
             6067 RUNNING at 02:45 (segment 11; about one more to 140 M); read by b56_pair_alone.py,
             b60_pair_start.py
             q0162 F-m24r12-to30: WAITING (priority 2, cap 8 card-hours, keep-rst 3 +
             hills.00000.rst); run id given at dispatch; read by b60_pair_start.py extended (P61-1..3)
next:        1. when q0129 has ended: enter bin_m16r12 (command in HANDOFF), then close q0129
                (`nrpic-run finish`), judge P46-1, P46-2's 130-M clause, P46-3, D56-3's 140-M clause
             2. when both 1.2-m members reach 30 M: close, read P61-1..P61-4 with figures; the 80-M
                member to orch only if P61-2 and P61-3 pass; else the passage ends as a gate item
             3. clump alone (PLAN 4.4): deck, smoke test, prediction (2-4 card-hours) - what the
                allotment delivers if the passage ends
readers:     stage/review_wave3/b61_start_test.py, b60_pair_start.py, b56_pair_alone.py,
             b60_mesh_variants.py, b60_m24_fit.py, b56_disk.py, b46_two_res.py
blockers:    none for this session; bin_m16r12 waits for q0129 (chain limit)
needs:       core: the history row at a stop and the polished mass columns (outbox b46-hst-row-...,
             unanswered)
budget:      G2 60 card-hours: 34.59 used, 11.8 reserved for q0129, 8 reserved for q0162 at entry
             (left 5.6; bin_m16r12 needs 4 once q0129 closes). This session: 0 card-hours used;
             processors: 6 cores for about 6 minutes (three start tests), 1 core for two readings
disk:        scratch/F-hills 2538 GiB, 1950 GiB thinnable (F-20261202-104553-6ac4f68; DISK.md)
