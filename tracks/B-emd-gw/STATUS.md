# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28; decision 0051). G3 open: steps 0-2 and M8 (step 3) read;
             stage/G3/OPEN.md lists what lacks. Not ready for review.
headline:    In the Gamma-driver gauge the 0.014 band strain at 8 ppc is mesh-converged to 2.1 per
             cent between 128^3 and 256^3 to a = 132 (M8, G3-2) and moves by 1e-4 between 1 and 8 ppc
             at 256^3 (K2). Delta R = R_rel^GR - R^{N,wave} = +0.004, -0.018, -0.026, +0.009, -0.023 at
             a = 16-66 against e = 0.045, 0.017, 0.011, 0.021, 0.062; with M8's 128/256 term beside e,
             a = 25 is covered (0.98) and a = 32 is not (1.66). No departure is claimed (A12); the
             reference's particle-mesh term (PM leg, running) is the one term not yet measured.
last-result: batch 72 (2026-12-02 18:55-19:55 PST, lead), figures looked at:
             - M8 (q0127) ended at a = 143, 13.82 card-h (E2' holds). Reader B-20261203-030511-ac62c8b:
               G3-2 holds (1.012, 1.011, 0.998 at a = 64, 100, 132); K2 holds (1.0e-4); G3-5 holds
               (Mr 0.040); K1 guard and K_max parts hold, memory part failed as written (39.6 GiB).
             - Budget with M8 B-20261203-033830-2d9aff0: mesh term of the 0.014 member 128/256 =
               0.0001-0.013, smaller than 64/128 at a = 25, 32, 66.
             - K3 not read: FoF on 2^27 particles too slow (B-20261203-030028-e16f186 stopped).
             - DISK: M8 863 GiB; 74 restart files (529 GiB) named by no reading (B-20261203-030228-63008f6).
             Failed: K1 memory (as written); budget part "<= 0.01 at a = 32" (0.011, as written);
             my K3 cost estimate; first reader try (mapped reads 1.3 MB/s, stopped).
running:     processors: PM leg B-20261203-030147-148a354 (2 cores, about 11-13 h from 19:01 PST);
             nrpic-run finish of M8 (detached, hashing 0.86 TB, hours; commits the manifest itself).
             cards: nothing of this owner queued or running.
next:        1. Close the PM leg; newton_wave.py on its two 64^3 members; budget with e_pm
                (predictions PM-a..c, g3/step2/JOURNAL 19:00).
             2. K3: a halo catalogue routine that sorts labels once; rerun on M8 (2 cores).
             3. F256 (G3-7/C7) when decision 0080 item 4 allows: prio 5, --keep-rst 3; then note,
                ledger, verifier (C17, C6, C18), G3-8.
needs:       orch: confirm two cores for the PM leg (outbox 20261203T034016Z); user: the 529 GiB
             restart list of M8 (DISK.md).
offers:      g3/step2/scripts/{read_m8,budget_m8,budget,mr_members}.py; stage/review_wave3/b72/m8_disk.py.
budget:      card-hours toward G3 16.91 of 60 (step 1 0.80; L1, L4, M64a 1.02; A2 0.84; q0158 0.43;
             M8 13.82).
