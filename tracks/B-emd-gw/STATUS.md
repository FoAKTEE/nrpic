# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28, tag stage/B-emd-gw/G2-pass-20261128; decision 0051).
             G3 open: scope amended twice after review (scope/SCOPE_G3.md sections 13 and 14,
             A1-A12; A12 carries R1-R4 of the independent check g3/scope_check2/CHECK.md, ruling
             0061 item 8); steps 0 and 1 done and read; step 2 queued in part (below).
             stage/G3/CHECKLIST.md collected, all items open. Not ready for review.
headline:    What G3 will claim (A12, plain words): the agreement of the relativistic band strain
             (Gamma-driver gauge, 128^3) with the Newtonian wave reference of the same particles,
             Delta R(a) and h_GR/h_wave with their error; no relativistic departure is claimed
             from these runs. Step 1 (1 ppc, eta 1), Delta R on the analysis mesh ng = 128:
             +0.009, +0.009, +0.004, -0.017, -0.026, +0.009, -0.024 at a = 4, 8, 16, 25, 32, 49, 66
             (ng 64: ..., -0.045 at 66; B-20261201-141229-a17e8db). The reference's own analysis-mesh
             error is 0.022 at a = 66 and now enters e (R1).
last-result: batch 49 (2026-12-01 09:15-, lead), processors, figures looked at:
             - The check of section 13 reviewed from its JSON outputs and three figures: numbers
               confirmed, nothing wrong found (stage/REVIEW-wave3.md, "Batch 49").
             - M8 early band (B-20261201-172442-cf96c6d): at t = 1 equal to q0060 to 1.5e-7 and to
               q0107 to 0.26 per cent. M8-e1 refuted as written at t = 1.4375 (1.084): cause tested,
               the interpolation of q0060 over 1.0 in t (q0107 the same way: 7.7 per cent,
               B-20261201-172707-e07b702). K2 read at integer t only.
             - M8 segment 1: t = 0-1.4375 in 50 min, peak 39.6 GiB (K1's 40-48 GiB failed as written
               by 0.4 GiB, not refuted); about 15 segments, ~12.7 card-h at that rate.
             Failed: M8-e1 as written; first attempt of the cause test (B-20261201-172638-cce6ad4,
             my dump selection); K1 memory window (so far).
running:     cards (shared queue, priority 2, build v0.9):
               q0127 M8 chain B-20261201-143118-79d4c7a, segment 2 job 6009 pending;
               q0141 L1, q0142 L4, q0143 M64a waiting (five jobs of the account in Slurm).
             processors (one core each, detached, outputs under scratch/B-emd-gw/):
               B-20261201-124121-61d2b30 0.028 data 128^3/8 ppc (A2), since 04:41, outer 14 at 09:25;
               B-20261201-172212-a2dadef D64 (0.028, 64^3/8 ppc, for M64b);
               B-20261201-172248-c8a7ae6 D2a, B-20261201-172303-098ca8d D2b (seed 2, 128^3/1 ppc);
               B-20261201-172732-6b235fe NS2a, B-20261201-172744-bcc6297 NS2b (Newtonian seed 2,
               9-16 h each).
next:        1. When data end: judge J1-J4 / D64 / D2 (meta.json), then queue M64b, A2, S2a, S2b
                (at most four step-2 entries waiting; predictions already in g3/step2/JOURNAL.md 09:20).
             2. R5 before any step-2 number is read (kb asked for a locator, outbox 172840Z);
                R1's Newtonian 64^3 leg (deck change, processors).
             3. Read L1, L4, M64a when done (read_step1.py; Delta R on ng 128 with newton_wave.py).
needs:       orch: nothing blocking (outbox 20261201T172830Z: two stated changes against the
             check's wording, seed 2 at 1 ppc and the 64^3 pair at 8 ppc). kb: R5 locator.
offers:      g3/step2/scripts/read_m8.py (early band of M8 against q0060/q0107; --coarse test);
             g3/step01/scripts/read_step1.py, newton_wave.py; findings R25-R39.
budget:      card-hours toward G3: 0.80 (step 1) + about 0.85 (M8 segment 1) used of 60; queued:
             M8 up to 20 (12.7 projected), step 2 2.3-3.4. Disk: M8 ~0.64 TB, step 2 ~0.43 TB.
