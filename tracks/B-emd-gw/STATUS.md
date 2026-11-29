# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28, tag stage/B-emd-gw/G2-pass-20261128; decision 0051).
             G3: scope reviewed independently (g3/scope_review, 0054 item 5: do not queue as
             written); amended 2026-11-29 (scope/SCOPE_G3.md section 13, A1-A10, pushed
             7e3d1bf46); step 1 queued (q0118-q0121). No G3 number exists yet.
headline:    The band strain is now the exact per-mode band power (the files' form carried a
             factor a and a shell weight q = 1.10-1.43). After a = 50 the track claims only
             gauge-labelled numbers and bounds in the Gamma-driver family; no departure there
             is called relativistic unless the shift (eta) leg shows R_rel insensitive to the
             gauge, and even then only "in this gauge family".
last-result: batch 45 (2026-11-29 00:46-01:10 PST), processors only, figures looked at:
             - B1 confirmed and wider: q in the files' form (B-20261129-085431-cd54fdf); R_rel in
               the exact band at 1 ppc -0.003, +0.026, -0.025, +0.179, +0.023 at a = 16-66;
               R_s (exact, corrected) 0.983, 0.947, 0.768, 0.591 at a = 49-132
               (B-20261129-085800-8eb4cc6).
             - B2 confirmed: coordinate-time shift bracket +0.27 (a = 49), +0.58 (a = 66).
             - B3: Newtonian 128^3 pair obeys the similarity in the band to 0.012 at a = 4-66
               (B-20261129-085401-c5c3943); the conformally-flat linear transient (+0.158 at
               a = 16, own ODE) is not in it; the GR band does not show it (-0.003).
             - L0 HOLDS (volume lapse + driver, 64^3, 8 ppc, to t = 21.916; B-20261128-185816-
               4861ad2 read in B-20261129-085851-76a4214); L0b (ii) refuted, indicative.
             Failed predictions: K2 part 1 (form = c_f a x band), K3 (my raw-band input), K2'
             (exact vs form/a within 0.03: 0.047 at a = 66), L0b (ii).
running:     processors, registered, detached:
             B-20261129-084952-09bf2f4 analyze.py --gw newton_s028 (one core; started 00:49).
             B-20261128-030420-33ccdca initial data 256^3 at 8 ppc (one core, since 2026-11-28
               03:04 UTC, 30-55 h).
             cards (shared queue, priority 2, waiting at session end; queue full with 5 jobs):
             q0118 S-a (0.028, driver from t = 0, eta 1), q0119 S-c (0.028, eta 2),
             q0120 S-b (0.014, eta 2), q0121 L1' (0.014, volume lapse); 128^3, 1 ppc, v0.9.
next:        1. when q0118-q0121 end: close each run, read R_rel(eta 1, eta 2) and R_l in the
                exact band (exact_rrel.py is the model) against A2 and item 7 L2/L3
             2. step 0 (processors): RE-R reader test; band TT power of the GR members at
                t = 0 and a <= 4 (N6); R_rel^{N,wave} from the Newtonian source sequence; the
                0.028 initial data at 128^3, 8 ppc (run_gr_ic.sh 128 8 --sigma1 0.028 --outer 36)
             3. when the 256^3/8 ppc data end: I1-I4, then M8 (8-16.4 card-h); F256 after step 1
needs:       orch: a look at scope section 13 before step 2 (outbox 20261129T090313Z); whether
             0054 item 5 covers the lapse leg at 1 ppc (q0121).
offers:      g3/scope_check/scripts: exact_rrel.py (R_rel in the exact band from dumps by header
             time), newton_band.py (Newtonian near field in the band), check_b123.py (synthetic
             R_rel test, linear tensor transient), read_l0.py; earlier: gw_diag, weyl_gauge.py,
             analyze_gr.py, compare_legs.py; findings R25-R35
budget:      card-hours toward G3: 0 used of 60 (decision 0051); step 1 about 0.8-1.2 queued.
             Toward G2: 12.42 used.
