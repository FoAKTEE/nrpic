# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 48 (2026-12-01T16:33-16:46Z): round without AthenaK source change.
headline:    (1) core-v0.11 NOT RELEASED: the card check q0136 (core-nt-card) has not been
             dispatched (five jobs of the account in Slurm, all pending; q0136 first in the
             dispatch order at 16:43Z). Track E's independent check names nothing blocking
             for processors (CHECK.md at e857d228). RELEASE-v0.11.md says what is missing and
             what the release session does; the merge would be clean (no path changed on both
             sides; athenak/src of core/nrpic unchanged since the branch point).
             (2) Battery analysis rerun with the corrected criteria (decision 0060 1(c)):
             the corrected T2 criterion of 30590b48 raised KeyError (run
             core-20261201-163809-2415c21); with a one-line row fix
             (analysis/b48/t_runs_t2_rows.patch) run core-20261201-164046-e13653b gives the
             flags of record: all held except G (3.84e-5 against 1e-5). Every number equals
             the first pass except the T3/T4 aggregates (B2a, B3 held; comparisons
             -164025-14300f5, -164108-98fedf5; figures looked at). First wordings stay failed.
             (3) C2-OS3 (q0131, job 6000): run closed failed (h7 refused at 1632 blocks at
             the first regrid, model 624); C2e held: the eta1 drift does not fall with N
             (r_N 1.12); C2f not judged; C2g refuted. Reader core-20261201-163615-9ff96e4.
             (4) NEXT_SOURCE items 9-13: finder default-grid warning (0059 item 1), several
             scalar fields (E's SPEC_MULTIFIELD), F9 not a source item (E's scan: fourth order
             kept at lambda 0.031-0.061), lean dump, W precision. E's "slice only" request is
             served by noise_kick_tensor = false. Answer posted to E; messages 47, 48 acked.
last-result: B3 (core-20261201-164046-e13653b); C2-OS3 (core-20261201-163615-9ff96e4)
pending:     q0136 (core-nt-card, priority 2, 0.6 card-hours asked, from wt/core-s7, clean)
             waiting; no local run open.
next:        1. when q0136 has run: judge K1-K4 (t_card.py, JOURNAL-noise-tensor handoff);
                if PASS, the release steps listed in RELEASE-v0.11.md
             2. C2: reproduce h7's block count on processors (one cycle past the first regrid,
                .work/build_cpu_v10) and fix the block model of make_c2c.sh before queueing h7
                again with max_nmb_per_rank 2000
             3. Track C's item (c): the shear flow ends with reason 6 on mesh B at lmax >= 8
                (message 43 answered otherwise; finder_stop.md section 8)
             4. C6 waiver line from orch; row 4 drift reading; the oblate merge (row 3)
blockers:    none (the release waits for the shared card queue)
needs:       orch: q0136 is the release's only missing piece; a waiver line for four
             republished-executable runs (outbox 20261201T132241Z)
offers:      analysis/b48/compare_summaries.py (exact comparison of two summary.json);
             c2_os/c2_read.py with three jobs; core_nrpic_v10 executables
budget:      G2 card-hours: 21.49 + 0.09 (job 6000, n41eta1; h7 under a minute) used. This
             session's processors: four analyses on one core each, under 2 minutes in all;
             at most 1 core at a time. Disk: scratch writes under 2 MB (/data 94 per cent).
