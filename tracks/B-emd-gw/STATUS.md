# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28; decision 0051). G3 open: steps 0-2 read in full (batch 71);
             stage/G3/OPEN.md lists what lacks. Not ready for review.
headline:    In the Gamma-driver gauge at 128^3 the band of the pair follows the Newtonian-propagated
             band to |Delta R| = 0.004, 0.018, 0.026, 0.009, 0.023 at a = 16-66 (seed 1; seed 2:
             0.008, 0.023, 0.030, 0.006, 0.023). With every step-2 term measured, e = 0.045, 0.017,
             0.011, 0.021, 0.062 (B-20261202-232541-75df202): |Delta R| > e at a = 25 (1.03 e) and
             32 (2.4 e), below 3 e and below the conservative e. No relativistic departure is claimed
             (A12); the reference's particle-mesh term is the one term not yet measured.
last-result: batch 71 (2026-12-02 15:04-15:45 PST, lead), figures looked at:
             - A2 (q0157): A2-a..c hold; G3-1 at 0.028 holds (0.99941-1.000001); e_N 1e-5.
             - M64b (q0158): M64-a holds; M64-c failed as written at a = 66 (0.057 > 0.04).
             - S2a/S2b (q0158): S2-a holds; S2-b failed as written (no factor two at a = 25, 49);
               e_seed 0.0001-0.010. Reader B-20261202-230725-1760ffc.
             - Budget: BU-a failed, BU-b REFUTED at a = 25 and 32, BU-c failed at 25 and 32.
             - G3-5: M64a Mr(132) = 0.103 > 0.10 (64^3); 128^3/8 ppc members 0.057-0.058
               (B-20261202-232544-8eea4ec). Ruling asked.
             - Filter at level faces (0075 item 6): no statement affected (one uniform level,
               nfilter = 0 in every deck).
             - DISK.md: 2.54 TiB; M8 803 GiB at t = 20.5 (B-20261202-231739-4a85015).
             Failed: BU-a, BU-b (refuted), BU-c, M64-c (as written), S2-b (as written).
running:     cards: q0127 M8 chain B-20261201-143118-79d4c7a (v0.9), segment 16 (job 6108) at
             t = 20.5 of 21.916; about one segment more. Nothing else of this owner queued.
             processors: none.
next:        1. Newtonian 64^3 PM leg on processors (R1, one core, about 13 h; deck change) once orch
                approves: the last term of e, decides whether X(a) at a = 25-32 is |Delta R| + e.
             2. When M8 ends: `nrpic-run finish` (start early: 45 min), G3-2, K1-K3, G3-5 for it.
             3. F256 (G3-7/C7) when a chain place and decision 0080 item 4 allow: prio 5,
                --keep-rst 3; then note, ledger, verifier (C17, C6, C18).
needs:       orch: ruling on M64a and G3-5; approval of the PM leg (outbox 20261202T232823Z).
offers:      g3/step2/scripts/{read_step2b,budget,mr_members}.py; DISK.md.
budget:      card-hours toward G3 about 16.4 of 60 (step 1 0.80; L1, L4, M64a 1.02; A2 0.84;
             q0158 0.43; M8 about 13 in 16 segments); M8 about 1 more.
