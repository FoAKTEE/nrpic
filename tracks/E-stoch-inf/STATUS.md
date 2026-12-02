# STATUS of E-stoch-inf

gate:        G0, G1, G2, G2T (first order), G3 (narrowed claim) signed (coord/GATES.md; decisions 0065, 0066). G4 (paper)
             not started: stage/G4/PLAN.md lists the eight items of decision 0066 item 4 with costs (batch 66).
headline:    Signed G3 claim unchanged (GATE_REVIEW section 3). New this batch: the second-order TT field of sign pairs is
             verified (tt2/check + core, decision 0075 item 3; record of 0065 item 3 in review part U: (a), (b), (d),
             (f) met, (c) met by sign pairs on 32/64 cells, (e) q0150 judged); the bracket of the second-order kick is
             1.3e-4 / 5.0e-4 (3.7e-4 apart), 2.9 per cent family, 4.4e-3 level 2 (32^3, |n| <= 8; decision 0076 item 2).
last-result: Lead batch 66 (2026-12-02, alone; decision 0076 item 5):
             - Cards closed and read: q0150 (A10 holds to t = 5.2, fails at the last two dumps at ~1e-14 absolute;
               E-20261202-173212-4c7b890), q0151 (equal width: F6A1000 = FS A 435-847; Q3b holds, Q3a, Q4 1e6-clause,
               Q5 at A = 1000 fail; F6A1000 slice violates H at 19-36 per cent; E-20261202-173412-f536a79), q0152+q0153
               (P24-1, P24-2 hold, p = 5.54 on two seeds; 128->160 excess change -5.45e-4 seed-independent;
               E-20261202-173732-bd01ef2). 1.77 card-hours.
             - Entered q0169/q0170: 256^3 SIGN PAIR, lean dump with Axx..Azz (round1 entry 6; smoke E-20261202-172426-d99d4e8).
             - Review part U: f7, dn_pairs, tt2/check, f1_kernel, family_check, kb b63/b65 confirmed, one number each
               (E-20261202-173722-bc6682d; own Kohri-Terada quadrature Q(1) = 0.8222435622).
             - future/plan/sigw/SPEC.md (scope of 2604.03628; ruling asked). F4 box-R retest on core_defects: 3.484e-2
               against 3.485e-2 (f4 entry 15, E-20261202-180456-7623e31): table rounding NOT the cause (prediction held).
             - Note R25 (Beyond the two papers per 0074-0076, six ledger rows). Outbox core, orch, kb; inbox 1-8 acked.
cards:       q0154 E-g3-mesh192b (job 6087, running at 17:21 UTC); q0169 E-f1-pair256p, q0170 E-f1-pair256m waiting (prio 2).
open:        q0154 read (P24-3/4 complete); 256^3 pair read (entry 6); A6 of q0150 (P7) not read; SIGW scope ruling;
             128-cell on/off set after q0156; E-fs128-r2 after core's slice fix; G4 minimum set (stage/G4/PLAN.md).
card-hours:  this session 1.77 (q0150 0.19, q0151 0.37, q0152 0.51, q0153 0.70). Processor: eleven registered runs, <= 4 cores.
