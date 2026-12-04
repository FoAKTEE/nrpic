# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2: plan in `stage/G2/PLAN.md` section 10, `stage/G2/PHASE_PLAN.md` section 8.
             G2 is NOT complete. C7 (the passage item) is still FAIL; it is now waiting on the 80-M
             member. No gate has been passed by the lead.
headline:    The test of decision 0072 item 5 PASSES. At the 1.2-m finest region, m/24 and m/16 agree to
             0.0097 M in osculating a at 27.75 M (bound 0.022 M), and to 0.064 deg and 0.0023 M to 30 M.
             That is 7-10 per cent of the m/12 - m/16 split. The region size does not matter at m/16
             (0.0004 M), so the result carries over to the passage's mesh family. A resolvable family
             exists to 30 M. The first separation minimum (73.9 M) needs the 80-M member.
last-result: - b75_pair12 (F-20261204-114833-4a5537b), fig_b75_pair12.png and fig_b75_memory.png read.
             - Runs: q0162 F-20261202-152136-83588e1 (5.91 card-hours), q0166 F-20261202-225041-da61d34
               (2.98 card-hours); both closed.
             - Verdicts: P61-1 MET; P61-2 PASS (my expectation of a fail REFUTED); P61-3 below its band
               (the region does not matter); P61-4 MET. P75-M REFUTED for the m/24 deck: 73125 MiB at
               3000 slots, while passage decks take 78787 MiB at 3000 slots.
card jobs:   none in Slurm or in the queue.
             The 80-M member (bin_m24r12 from hills.00012.rst to 80 M) is NOT entered. It needs
             9.6-10.5 card-hours (cap 12), keep-rst 3, below 0.03 TB. Asked of the orchestrator in
             outbox b75-80m-member-allotment (decision 0075 item 9 raises the allotment on a pass).
Delta (0087): on one card, peak memory is set by max_nmb_per_rank: 24.4 MiB per slot for pair decks,
             26.3 MiB for passage decks (F-20261204-114833-4a5537b). A 38-GB card therefore holds about
             1480 or 1380 slots. Runs above 38 GB on the card:
             - Every pair-alone deck: bin_m12, bin_m16, bin_m16r12 and bin_m24r12 at 1422-2218 blocks,
               2400-3000 slots, 57-71 GiB.
             - The 80-M member: 58-71 GiB.
             - The passage at m/12 and m/16 (P1b): 2374-2584 blocks, 77 GiB.
             - The finest pair mesh, bin_m24 (m/24, 1.8 m): 4248-4612 blocks, about 119 GiB. It did not
               fit 80 GB here.
             None of these fits one Delta A100. The finest mesh fits one H200 (141 GB), or four A100 of
             one node at about 1250 slots (30 GiB) per rank. Fits a 40-GB card: the clump alone (about
             400 blocks).
             What four cards need from core: the decks have no `<particles>` block, so none of the eleven
             options that stop on several ranks is used (nor `deposit_cap_spread`). The open points are
             tracker-driven refinement with load balancing, the finder and the tracker, restart on N
             ranks, memory per slot under MPI, and an srun launch for chains. The clump decks later need
             the level-face correction across ranks and the accretion records (outbox
             b75-delta-mpi-needs, to core).
             The mesh ladder and the 80-M member stay on this machine (same build bc-ak05-gpu for every
             member).
next:        1. Orch rules on the 80-M member. If allotted: enter it with the command in outbox b75 and
                PLAN 10; read it against P60-1 as written (m/24 1.2 m against bin_m16 to 80 M).
             2. Clump alone (C4, C8): deck, processor smoke test, prediction, 2-4 card-hours. This fits
                the 6.98 free card-hours.
             3. Package items without cards: C10-C13 figures, note v3, EVIDENCE/OPEN, a fresh verifier.
readers:     stage/review_wave3/b75_pair12.py (new), b64_pair_close.py, b60_pair_start.py,
             b56_pair_alone.py, b61_start_test.py, b60_mesh_variants.py, b60_m24_fit.py, b46_two_res.py
blockers:    the 80-M member waits for the orchestrator's allotment (decision 0075 item 9)
needs:       orch: the allotment and the priority of the 80-M member (outbox b75).
             core: the Delta MPI points (outbox b75); from outbox b46, the history row at a stop and the
             polished mass columns.
budget:      G2 60 card-hours: 53.02 used, 6.98 free (`nrpic-run budget`). This session: 0 card-hours
             entered, 8.89 counted for the two closed chains; processors: 1 core for one reading
             (about 1 min) and the checksum passes (34.8 GB, ionice idle).
disk:        scratch/F-hills about 2615 GiB (estimate); the two new runs 34.8 GB; nothing deleted
             (DISK.md batch 75).
