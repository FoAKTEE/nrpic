# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (allotment 70, decision 0088 item 4): `stage/G2/PLAN.md` section 11,
             `stage/G2/EVIDENCE.md` and `OPEN.md` (written batch 76). G2 is NOT complete. C7 (the
             passage item) stays FAIL until the 80-M member is read. No gate passed by the lead.
headline:    The two runs G2 waits for are entered (batch 76, 2026-12-04 13:36-13:42 UTC):
             - q0177 `F-m24r12-to80` (F-20261204-133539-46cbefe, job 6202): bin_m24r12 from t = 30 M to
               80 M on bc-ak05-gpu; judged by P76-1 = P60-1 as written (5 deg and 0.15 M at every sample;
               first separation minimum within 2 M and 0.15 M of bin_m16's 73.9 M and 3.120 M).
             - q0178 `F-clump-alone-m2`: the clump alone (y_c 0.819 cluster, 1e4 particles, M/2,
               0-1600 M, core-v0.13); C8 rule fixed first (P76-3d): met only if the 2-sigma lower bound
               of the relaxation time is at least 16000 cluster masses.
last-result: - Clump-alone smoke test F-20261204-133725-31ae175 (processors, core-v0.13 threaded build):
               P76-3a MET: 400 MeshBlocks, dt 0.125, central lapse 0.8094, 10000 particles kept, exit 0.
             - Reading F-20261204-134113-c816cb0 (read_clump.py), fig_clump.png read: r10 3.135 M,
               r50 5.886 M, r90 8.027 M at t = 0; H-norm2 falls 0.035 -> 0.0088 in the first 1 M.
             - Batch 75 (unchanged): m/24 and m/16 at 1.2 m agree to 0.0097 M in a at 27.75 M
               (F-20261204-114833-4a5537b); the region does not matter at m/16.
card jobs:   q0177 chain, 12 segments (reserve 11.8 card-hours), keep-rst 3, priority 5: job 6202
             pending at 13:42 UTC. Output: /data/haiyangw/nrpic/scratch/F-hills/F-20261204-133539-46cbefe/.
             q0178 chain, 2 segments (reserve 2.0), keep-rst 3, priority 5: waiting in the queue at
             13:42 UTC. Two chains of this owner: the rule's limit; enter nothing more until one ends.
Delta (0087): pair and passage decks need 57-119 GiB on one card (24.4 MiB per slot for pair decks,
             26.3 for passage decks; F-20261204-114833-4a5537b): none fits one 40-GB A100. The clump
             alone (400 blocks, 1024 slots, about 25 GB) fits one. The mesh ladder and the 80-M member
             stay on this machine (one build, bc-ak05-gpu). Core points for several cards: outbox
             b75-delta-mpi-needs.
next:        1. When q0177 ends: close it (`nrpic-run finish`, about 20 GB to hash), write
                stage/review_wave3/b76_pair80.py from b75_pair12.py, judge P76-1 and P76-2, read the
                figure. A pass: C7 is judged on the m/16 passage (A + A2) by what the meshes agree on.
                A fail: the passage ends as a gate item (0072 item 5).
             2. When q0178 ends: close it, run read_clump.py on its directory (t_fit0 200), judge
                P76-3b..e, read fig_clump.png. If C8 is UNDECIDED: the 1e5-particle member (1-2
                card-hours; fits the 3.18 free only if q0177 ends below its cap).
             3. No-card items: C10-C13 figures in the note, note v3, STAGE_REPORT, the full checksum
                pass, then a fresh verifier (OPEN.md section 3 item 8 says what it is given).
readers:     clump_alone/scripts/read_clump.py (new), stage/review_wave3/b75_pair12.py, b64_pair_close.py,
             b60_pair_start.py, b56_pair_alone.py, b46_two_res.py
blockers:    none; the runs wait for cards (two shared A100, other users).
needs:       core: the Delta MPI points (outbox b75); from outbox b46, the history row at a stop and the
             polished mass columns. orch: nothing (outbox b76-80m-and-clump-entered is information).
budget:      G2 70 card-hours: 53.02 used, 13.8 reserved (q0177 11.8, q0178 2.0), 3.18 free. This
             session: no card-hour used; processors 6 cores for 3 minutes (smoke test), 1 core for one
             reading (seconds).
disk:        scratch/F-hills about 2635 GiB (estimate); this session 1.95 GB (smoke test); the two
             chains below 0.02 TB together with retention (DISK.md batch 76). Nothing deleted.
