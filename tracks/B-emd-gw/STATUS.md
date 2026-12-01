# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28, tag stage/B-emd-gw/G2-pass-20261128; decision 0051).
             G3 open: scope reviewed and amended (scope/SCOPE_G3.md section 13, A1-A11); step 0
             done on processors; step 1 on cards: S-a read, S-c and S-b done (closing), L1' running;
             stage/G3/CHECKLIST.md collected, all items open. Not ready for review.
headline:    The GR excess of the band strain over the Newtonian similarity at a = 49 (+0.179) is
             matched by the Newtonian source sequence propagated by the linear tensor equation
             (+0.164): a propagation effect, not a relativistic correction. Delta R against that
             wave reference, in the driver pair S-a/gd1 (eta 1, both from t = 0), is +0.009,
             +0.008, +0.004, -0.024, -0.034, +0.015, -0.045 at a = 4-66 (B-20261201-133735-2a562a1).
             Nothing is called relativistic after a = 50; the eta and lapse legs are not yet read.
last-result: batch 46 (2026-12-01 04:33-05:45 PST), processors, figures looked at:
             - RE-R (A1 reader test) passes: 2e-15 (B-20261201-124722-8226f3c); first run 7e-12 was
               float64 cancellation in my synthetic 1 + h (B-20261201-124332-b13d2bc).
             - N6: early band power zero at t = 0, ratio 0.028/0.014 = 16.4-19.5 (second order)
               (B-20261201-124340-b919c7c).
             - R^{N,wave} per mode: -0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050 at
               a = 4-66 (B-20261201-124716-b4fcace); R^{N,qs} reproduces K5b within 0.002.
             - G-early: GR zero-shift pair -0.199, +0.023, +0.004, -0.074 at a = 4, 8, 16, 25,
               following R^{N,wave} within 0.011 at a <= 16 (B-20261201-130237-fcf6527, figure in
               B-20261201-131027-e015f8f).
             - 256^3/8 ppc initial data: I1-I4 hold (B-20261128-030420-33ccdca, 42.9 h).
             - S-a (q0118, 0.21 card-h): survives to a = 143; driver pair follows R^{N,wave} within
               0.045 at a = 4-66 (prediction 05:21 holds).
             Failed predictions: RE-R1/RE-R2 as written (7e-12 vs 1e-12; cause tested), W0 of the
             first R^{N,wave} run (output-time bug, fixed), W2 (transient at a = 16: -0.002, not
             +0.06..0.20), W3 (|wave - qs| = 0.154 at a = 49, bound 0.05).
running:     cards: q0119 S-c and q0120 S-b ended DONE 05:41 (closing with nrpic-run finish);
             q0121 L1' (job 5994) running; q0127 M8 (256^3, 8 ppc, chain, 8-16 card-h) waiting.
             processors: B-20261201-124121-61d2b30, 0.028 initial data 128^3/8 ppc (one core,
             since 04:41 PST, 4-8 h; J1-J4 in g3/step01/JOURNAL.md).
next:        1. close q0118-q0121 (nrpic-run finish); read_step1.py step1 and n6 on them: A2 (eta
                difference at a <= 32 and 49-66), L2/L3 (R_l), the eta-1 driver pair against
                R^{N,wave} (prediction 2026-12-01 05:21)
             2. when the 0.028 128^3/8 ppc data end: J1-J4, then queue A2 (step 2) and L1 (8 ppc)
             3. M8 when it ends: K1-K3, G3-2; the reader of section 13 (0057 item 2) before step 2
needs:       orch: a reader who did not write section 13 checks A1-A11 before step 2 (0057 item 2);
             note of q0127's disk (about 0.64 TB) and card time (8-16 card-h, refuted above 20).
offers:      g3/step01/scripts/read_step1.py (step-1 reader; RE-R; N6), newton_wave.py (per-mode
             Newtonian wave reference from any analyze.py snapshot sequence); earlier: exact_rrel.py,
             newton_band.py, check_b123.py, gw_diag, weyl_gauge.py; findings R25-R38
budget:      card-hours toward G3: 0.21 used (S-a) of 60 (decision 0051); S-b, S-c, L1' about
             0.6 more; M8 8-16 queued. Toward G2: 12.42 used.
