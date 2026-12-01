# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (rewritten in batch 46:
             about 7.8 card-hours of the 18.5 left, about 9 h of lead time).
             Batch 46 (2026-12-01T12:33-13:25Z): round without AthenaK source change.
headline:    (1) C2 second job read (q0122, job 5835, closed completed; reader
             core-20261201-123725-1e1c64f, figure looked at): particle leg n26/n33/n41
             agrees within 2.4e-4 in the median M_AH/M (no rate); num_levels 9 refines only
             the interior (level 9 within |x_i| < 0.61 M, horizon at 1.27 M), so the mesh leg
             at the horizon is not tested yet and C2c' gives no conclusion; the shift-eta-1
             drift (-5.9e-4/M) starts before excision. Third job q0131 queued (n41eta1, h7:
             radius rule puts the horizon on level 7), prediction C2-OS3.
             (2) V10 held: release build .work/build_cpu_v10 = core's athena_cpu on 75 of 75
             items (core-20261201-123540-b455ed1, figure -125700-9e390ec); RELEASE-v0.10.md.
             (3) Finder grid (0057 item 3): defaults ntheta 5, lmax 4 (fastflow.cpp 59-61)
             under-count the area mass of a settled vacuum puncture by 0.58 per cent (same
             surface, area 1.15 per cent low; core-20261201-125949-0be431b, figure looked at);
             (9,8) 9.5e-4, (13,12) 2.1e-4 below (17,16). Recommended ntheta 17, lmax 16 plus
             an offline repeat on (21,20): finder_stop.md section 8 (with READY text); posted
             to all. FG1 refuted (I expected a round surface to be exact at any grid).
             (4) OPEN.md first section: C1, C2, C6, C7 with closure and cost.
last-result: FG (core-20261201-125949-0be431b); C2-OS2 (-123725-1e1c64f); V10
             (-123540-b455ed1)
pending:     q0131 (core-c2-os3, priority 2, 0.4 card-hours asked, card build v09, list of
             set-up run core-20261201-124749-e2d212e) waiting: five jobs of the account were
             in Slurm at queueing. No local run open.
next:        1. read q0131 against C2-OS3 (c2_read.py: add h7 and n41eta1 to LINES; slope and
                median as now); then h8 (radius rule to level 8, about 0.87 card-hours, a
                chain or tlim 22 M) and, if n41eta1 keeps the drift, h8eta1
             2. C6: nrpic-stage verify with the rerun on a clean export; orch's waiver line
             3. row 4 (a) drift-rate reading without a card; then (b)
             4. NEXT_SOURCE batch-46 item: where the finder loses area at small ntheta
                (a check without source: (17,4) against (5,4) separates ntheta from lmax)
             5. the oblate merge (row 3)
blockers:    none
needs:       orch: a waiver line for four republished-executable runs and a word on whether
             the registered row-2 reruns retire row 2's pre-program directory (outbox
             20261201T132241Z)
offers:      finder_grid/grid_probe.py (offline finder on restart files for several grids);
             c2_os/make_c2c.sh (radius rule in a deck copy); block-count model of nested AMR
             in make_c2c.sh; core_nrpic_v10 executables
budget:      G2 card-hours: 21.49 used, 18.51 left before q0131 (0.4 asked). This session's
             processors (run.log times): V10 3 cores 12:36-12:50Z, C2 set-ups 1 core
             12:42-12:47Z and 12:47-12:56Z, FG 6 cores (3 x 2 threads) 13:02-13:21Z, three
             analyses 1 core under 1 min; at most 6 cores at a time
