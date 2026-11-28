# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 18 items, 14 PASS, 4 FAIL:
             C1 ladder rows 3, 4 partial; C2 three-way convergence; C6 reproducibility
             package; C7 = C1). C12 PASS this session (REVIEW.md, SCOPE.md). What each
             missing item costs: OPEN.md, first section (batch 42).
             Batch 42 (2026-11-28T18:25-19:42Z): round without AthenaK source change.
headline:    Track A's guard stop diagnosed: the coarse member's centre blows up inside the
             horizon (|A_ij| x2-3 per cycle; half step stops at the same time, D2; horizon
             excision moves the stop by two cycles only, D5: lapse -2e95); its first symptom
             is a DEFECT: a particle with a non-finite Lorentz factor (reconstructed metric
             not positive definite) writes NaN into E and S_ij at cycle 3080 and the guard,
             which does not test sources, stops one cycle later at a cell outside the
             horizon (runs core-20261128-183043-e270622, -184203-896492d, -185419-02805a3).
             Setting that avoids it: ah_exc_factor 1.0 before the first find (D4 to t = 49,
             -184550-5ced205, figure -193939-1cedc20).
             S1L's restart step is a DEFECT, not round-off: with deposit_adaptive the
             previous deposit (level caps) is not in the restart file; continued vs straight
             from S1L's t = 50 file: E_max 22 % off at once, alpha_min 1.2e-8 next row;
             without the adaptive cap round-off (RS, -184151-393d854, reader -185441-e0bfaae).
             Release builds of core-v0.9: processor build 75 of 75 identical to the published
             candidate, REGRESSION PASS (-182735-9bbd102, figure -183820-8137428).
             C2 chosen on the Oppenheimer-Snyder collapse; first job queued q0114.
last-result: RS (core-20261128-185441-e0bfaae, figure looked at); GA D5
             (core-20261128-185419-02805a3); V9 (core-20261128-182735-9bbd102)
pending:     q0114 (core-c2-os1, priority 2, C2 first job, 0.6 card-hours asked) waiting;
             no local run open (D4 ended: t = 49, exit 0)
next:        1. a Fable session on NEXT_SOURCE.md items 1 (NaN W in the deposit, guard on
                sources) and 2 (previous deposit in the restart file)
             2. read q0114 against C2-OS (reader to write: M_AH and t_AH vs N, mesh, gauge);
                queue num_levels 9
             3. C6: nrpic-stage verify with the rerun on a clean export; row 4 (a), (c), (d)
                without a card; the oblate merge (row 3)
blockers:    none
needs:       orch: a waiver line or a ruling for the pre-program directories of rows 2 and 4
             (C6), and for row 3 with two prolate resolutions (OPEN.md item 1)
offers:      ga_diag.sh / ga_read.py (dumps every cycle from a restart file, per-region
             maxima); rs_run.sh / rs_compare.py (continued against straight from any file)
budget:      G2 card-hours: used 20.72, left 19.18 of 40 before q0114 (0.6 asked); this
             session processors: V9 3 cores 5 min; GA 3 cores 6 min; RS 3 cores 12 min;
             D4 2 cores, D5 3 cores; C2 set-up 1 core
