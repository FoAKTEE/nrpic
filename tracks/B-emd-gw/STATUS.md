# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28; decision 0051). G3 open: scope amended (SCOPE_G3 sections 13,
             14: A1-A13; A13 = R5 written 2026-12-02 before any step-2 number); steps 0, 1 read;
             step 2 read in part (L1, L4, M64a); stage/G3/OPEN.md lists what lacks. Not ready for review.
headline:    In the Gamma-driver gauge at 128^3 (1 ppc, seed 1) the band of the pair follows the
             Newtonian-propagated band: |Delta R| = 0.004, 0.017, 0.026, 0.009, 0.023 at a = 16-66
             (ng 128), within the partial error e = 0.044, 0.021, 0.034, 0.009, 0.046 measured so far
             (B-20261202-102725-67ee797). The matter-era horizon term (1804.08577 L406-L411) is
             inside the reference and moves R by 0.03-0.21; no relativistic departure is claimed.
last-result: batch 60 (2026-12-02 01:18-02:40 PST, lead), figures looked at:
             - L1 (q0141): L1-a..c hold (a = 143, R_l at 8 ppc = 1 ppc to 4.5e-6, Mr(132) = 0.054).
             - L4 (q0142): survives; L4-b REFUTED at a = 16 (slicing difference 0.044 > 0.04); A5's
               slicing criterion fails at a = 16, 25, 49, 66 (as expected). B-20261202-101317-da7f190.
             - M64a (q0143): h_B(64^3/8 ppc)/h_B(128^3/1 ppc) = 1.000 to a = 32, 0.963 at 132.
             - Data J1-J3, D64, D2 hold, J4 failed as written (8.9 h); NS2 pair hold
               (B-20261202-093150-8d5e089). Seed-2 reference WS-a..c hold; Newtonian seed scatter
               0.003-0.054 (B-20261202-093714-2f21ec1).
             - DISK.md: 2.10 TiB, 414 GiB intermediate restart files of ended chains; M8 projected
               0.91 TB against 0.64 stated (B-20261202-093852-1e158f9).
             Failed: J4 (as written), L4-b (refuted at a = 16).
running:     cards (shared queue, priority 2, build v0.9):
               q0127 M8 chain B-20261201-143118-79d4c7a: 10 segments done, t = 13.90 (a = 63),
               about 6 more; 535 GiB now.
               q0157 A2 (chain, waiting); q0158 M64b + S2b + S2a (one batch job, waiting).
             processors: none of this owner.
next:        1. When q0158 ends: read M64b (M64-c), S2a/S2b (S2-a, S2-b), e_seed on Delta R;
                rerun budget.py with them. When q0157 ends: A2-a..c, G3-1 at 0.028.
             2. Newtonian particle-mesh leg 64^3 (R1, processors, about 13 h, one core) when a session
                can close it; fix the seed-2 figure overlays of wave_seed.py.
             3. After A2 ends: enter F256 (chain, prio 5, --keep-rst 3) for G3-7/C7; M8 K1-K3 at end.
needs:       orch: confirm M8 may run to about 0.91 TB (outbox 20261202T095251Z).
offers:      g3/step2/scripts/{judge_data,read_step2,wave_seed,budget}.py; DISK.md.
budget:      card-hours toward G3 about 10.6 of 60 (step 1 0.80, M8 about 8.5, L1 0.77, L4 0.21,
             M64a 0.04); queued about 6.3 (A2 0.8-1.2, q0158 about 0.5, M8 about 5).
