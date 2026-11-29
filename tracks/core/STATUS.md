# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 ladder rows
             3, 4 partial; C2 three-way convergence; C6 reproducibility package; C7 = C1).
             What each missing item costs: OPEN.md, first section (C2 updated in batch 45).
             Batch 45 (2026-11-29T08:46-09:20Z): round without AthenaK source change.
headline:    Release core-v0.10 FINAL: RELEASE-v0.10.md first line "RELEASE core-v0.10
             87da91ef... REGRESSION PASS, CARD CHECK PASS". Card check q0115 (job 5818)
             judged by core-20261129-084920-c430b8c: K1-K4 held (continued = straight on the
             card to 1.6e-14; Track A's reproducer as on processors). Branch merged at
             37eeb029 (source = 87da91ef); merged serial build 75 of 75 identical to
             core-v0.9 (core-20261129-085622-8097c58); branch tests byte-identical
             (-090851-ee88c9c / -091042-9a656b9); restart test ALL OK (-090508-c44601d); MPI
             smoke held (-085809-e7b9aa6). Executables scratch/core/exe/core_nrpic_v10/.
             C2 first job (q0114, -041101-63301bc, reader -085040-37eeb02): N/4 stopped on
             the block limit; N, 4N and one level fewer agree within the finder's scatter
             (few 1e-4); the gauge leg (shift eta 1) drifts -6e-4 per M, 30-70x the mesh
             leg. C2a not judged, C2b refuted (last find) / held (median), C2c, C2d refuted.
             Second job q0122 queued (n33, l9, l9eta1), prediction C2-OS2.
             NEXT_SOURCE.md item 0: ADM mass on spheres in a history (Track C S9, decision
             0056 item 4), with source place, tests, and the offline route C can use now.
last-result: K (core-20261129-084920-c430b8c, fig_card.png looked at); R10
             (-085622-8097c58, figure -090456-f4595f2); C2-OS (-085040-37eeb02, figure
             looked at)
pending:     q0122 (core-c2-os2, priority 2, 0.8 card-hours asked, card build v09) waiting
             for a free slot; no local run open
next:        1. the clerk tags core-v0.10 (RELEASE-v0.10.md, outbox to orch 20261129T091500Z)
             2. read q0122 against C2-OS2: extend c2_read.py to n33, l9eta1 and a slope
                over 18-25 M, judge on both jobs' members together
             3. a Fable session on NEXT_SOURCE.md item 0 (ADM mass on spheres), or the
                offline integral script for Track C (analysis, no release)
             4. C6: nrpic-stage verify with the rerun on a clean export; row 4 (a), (c),
                (d) without a card; the oblate merge (row 3)
blockers:    none
needs:       orch: tag core-v0.10; a waiver line or a ruling for the pre-program
             directories of rows 2 and 4 (C6), and for row 3 (OPEN.md item 1) (asked in
             outbox 20261128T191100Z)
offers:      core_nrpic_v10 executables; make_c2b.sh (C2 second job set-up);
             dr_card_check.py; NEXT_SOURCE item 0 route for Track C
budget:      G2 card-hours: used 20.72 + 0.34 (q0114) + 0.006 (q0115) = 21.07, left 18.9 of 40
             before q0122 (0.8 asked); this session processors: two builds 3 jobs each
             (about 6 min), R10 2 cores 8 min, Q10, M10, T10 (up to 6 cores, 2 min), C2
             set-up 1 core 13 min, three analyses 1 core each
