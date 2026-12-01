# STATUS of A-emd-pbh

gate:        G0 PASSED 2026-11-19; G1 PASSED with reservations 2026-11-21. G2 NOT PASSED on the independent review
             (coord/GATES.md; decision 0047). Second review limited to (a)-(d); state in stage/G2/OPEN.md: (a) NOT met,
             (b) not yet (RR1 continuing), (c) NOT JUDGED (decision 0061 item 7: the spherical members are a third
             late), (d) NOT met. Second review NOT yet to be asked for.
headline:    The fresh check of DERIVATION_C.md holds its derivation (c1 = 1.02 exact) and corrected it. Measured c now
             1.14-1.32 (S1L on v0.10, RR3) / 1.38-1.54 / 1.37-1.68 (S1L-q against the MEASURED N-q128, (29.28, 29.87]
             t_H); the code's own spherical pair gives 0.99-1.07, so the triaxial excess is 0.07-0.33. New this batch:
             at 8 particles per root cell on the SAME mesh the ID solve's deposit reaches the continuum at the peak
             (1.4803 vs 1.4512) and the r0 = 0.30 shell's exact crunch from the slice drops from 56.83 to 46.57
             (A-20261201-180611-3441b3f): reference B's lateness is a one-particle-per-cell effect of the initial data.
             The card member P2p (q0144) tests whether the evolution's lateness falls too.
last-result: batch 49 (09:15-~10:40 PST):
             - N-q128 HOLDS; N-P0 REFUTED my prediction; RR3 HOLDS both predictions (crossing (6.19, 6.45] t_H; no
               horizon to 75; A-20261201-154523-15ee648, reader A-20261201-175652-9864136).
             - DERIVATION_C.md corrected; OPEN.md rewritten ((c) not judged; what (a)-(d) wait for).
             - SM-P2p (A-20261201-172832-0d02a5e): SM1, SM2 hold (v0.10 = v0.6 at t = 0, root-face steps still there);
               SM3 failed as written (steps persist at 8 ppc). P2p (i) REFUTED (slice crunch 46.57, not 56.8).
             - core asked about the root-face steps (b49-deposit-steps-at-root-faces + follow-up).
cards:       q0144 P2p (new, 3 segments, ~1-1.5 card-hours, 10-30 GB); q0138 RR1 continuation; q0139 RR2 (4 segments);
             q0140 DL (3 segments). RR3 done (job 6007). Readers in HANDOFF.
processors:  NB (A-20261201-172403-ac06e1b) and N2 (A-20261201-182112-b4bcbab) running, 3 threads each, hours. ID2
             done: both predictions hold (deposit 1.4644, r0 = 0.30 crunch 53.28; A-20261201-182037-14dd0ae). Outputs
             under scratch/A-emd-pbh/<run_id>/ only; close each with nrpic-run finish.
next:        1. Judge ID2, NB, N2 and P2p (ii') against the 09:22/10:06 predictions; then name (or not) the cause of the
                spherical lateness, split into the initial-data part and the evolution part; only then judge (c).
             2. RR1, RR2, DL as they end (RR1 (iv): offline finder 32/16 on the t = 180 restart file).
             3. (a): the smooth-profile bracket pair (prep_bh smooth_tophat, meshes A and B), prediction first.
blockers:    G2 not passed; (c) not judged until the lateness is explained; (a) inner part does not converge on the top
             hat; (d) box violation in the matter.
needs:       core: answer to b49-deposit-steps-at-root-faces (questions 1 and 3; 2 answered by SM2).
offers:      periodic_threshold/scripts/id_slice.py (LTB crunch per tracked shell from any slice), deposit_t0.py,
             continue_chain.sh with check-dispatch; make_peak_ic.py --stagger and track_select.py with ppc.
budget:      card-hours run during this session: 0.38 (RR3, job 6007); since the last session also 0.83 (q0124's first
             segment, job 5995, 05:39-06:29 PST). Queued: P2p <= 3 segments, RR1 <= 2 more, RR2 <= 4, DL <= 3.
