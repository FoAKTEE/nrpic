# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24; coord/GATES.md). G3: every run done and read, NOT yet ready for review (A4 open;
             stage/G3/OPEN.md). G2T (tensor sources, decision 0057 item 5): opened, criteria fixed
             (stage/G2T/CRITERIA.md), waiting for core's branch executables.
reproduction: complete (decision 0028); working note repro/note/manuscript/main.pdf (37 pages, section V on
             128 pairs).
last-result: Lead batch 47 (2026-12-01 05:11-06:35 PST, processors only):
             - All G3 card runs closed (seven complete, two cut first attempts stopped); 288 boxes read
               (E-20261201-131800-0dc17a7, E-20261201-132556-0445852), all healthy, none dropped.
             - 128 of 128 pairs (E-20261201-134431-f4001b0): (T) agrees on every item (skewness 0.019713
               +- 0.000007 vs 0.01985 +- 0.00088; F_pm(3), F_pm(4), A(3), A(4) within 2.2 s.e.).
               (V) FAILED as written: +0.30 +- 0.06 per cent (5.0 s.e.) against sigma = 0.01.
             - R39, sigma-paired one-patch reference (E-20261201-131547-dad2014): variance +0.315 +- 0.018
               per cent from sigma 0.01 to 0.1 (paired, 17.6 s.e.); skewness -0.00016 +- 0.00045. By the
               rule fixed beforehand, (V)'s failure lies within the reference's coarse-graining dependence;
               A10's skewness bound met.
             - Level 2 vs level 0 on 16 pairs: F_pm(3) within 1.1 per cent per pair, skewness +1.8e-4;
               the field moves by 4.9 per cent of sigma_lin cell by cell (correlation 0.9988).
             - Tensor sector: post to core and orch (spec ready); own TT reader tensor/check/tt_power.py
               cleared on analytic fields A1-A8 (E-20261201-132521-7ac322a; A6's number failed, kind held);
               SR64 decks and one list line per processor test; stage/G2T/CRITERIA.md.
             - Faults on record: 9 cores for ~10 min (wrapper waited on the wrong run state); a duplicate
               reading closed as stopped (E-20261201-133534-f1d8cab).
open:        G3: A4 (box state at N_f vs reference state), A8 kdriver record, note run_all for the ledger
             rows, EVIDENCE.md, fresh verifier, verify --full. G2T: core's branch and READY, then T0-T7,
             T10 on processors with tensor/check/inputs, T8-T9 on cards. Reproduction gaps of
             tensor/spec/AUDIT.md section 5 (Figs. 2-6 at level 2, TT projection of scalar-only dumps,
             BSSN control of Fig. 8, Fig. 1 at level 2), processors.
queue:       no card entry of this owner queued or running.
card-hours:  G3 about 11.2 of 60 (about 3.2 ran since batch 36); nothing new submitted this batch.
risks:       RISKS.md R39 (reading of the coarse-graining dependence), R45 (variance), R46 (run-state waits),
             R47 (tensor option names), R48 (A4 units of Pi).
