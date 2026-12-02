# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 60). Not ready for a
             gate review after one more card job (OPEN.md says what is).
             Batch 60 (2026-12-02T09:18Z-10:45Z): round without new AthenaK source.
headline:    (1) V12: the release processor build .work/build_cpu_v12 writes the bytes of the
             published core_nrpic_v12/athena_cpu, 75/75 (core-20261202-091951-b9ae5d5, figure
             -093227-c08dcb0); line in RELEASE-v0.12.md (decision 0070 item 1 done).
             (2) C2: h7's refused 1632 MeshBlocks explained by the 2:1 rule of
             MeshBlockTree::Refine (blocks_model2.py) and reproduced on processors (P-h7,
             core-20261202-092550-28f41f3: 288, 344, 400, 1632 at cycles 0, 9, 17, 25); h7
             re-entered as q0160 (priority 2, block limit 2000, ~0.6 card-hours); h8 needs
             ~3816 blocks (~125 GB): does not fit one card; a ruling is proposed (OPEN.md).
             (3) Track E request 2 (MF-SC, core-20261202-093236-9b5bec9, reader
             -100055-fea4242): both multi-field paths self-converge at fourth order in every
             field incl. At_ij and Pi (Q 15.4-17.0); their difference sits at a rounding floor;
             E's "second order" is that floor. Two of my three clauses refuted.
             (4) Track C question 4 (FQ, core-20261202-100149-059158f, readers -101123-92be09a,
             -101143-16ad482): round-sphere integrals depend on ntheta only (lmax 16 = 32 at ntheta
             33 exactly); ntheta 65 moves the zero-expansion area mass 1.0005 -> 1.0070: oversample
             the quadrature, no source change; smoothing parked.
             (5) NEXT_SOURCE: one order after core-v0.12 (table at the top); item 14 (A's
             capped clouds) revised: leaf weights = integrals of the cloud shape, cheaper than
             today per particle.
             (6) Posts: E (inbox 53 + request 2), A (item 14 change and cost), C (question 4).
             DISK.md: 66 GB written since batch 52; 47.6 GB superseded regressions; thinning
             ended chains to first+last frees 0.30 TB (nothing deleted).
last-result: MF-SC and P-h7 (JOURNAL batch 60)
pending:     q0160 core-c2-os4 (h7, waiting in the shared queue, priority 2).
next:        1. read q0160 with c2_read.py (C2f, C2g'); then propose the two-member mesh-leg
                ruling to orch (OPEN.md item 1)
             2. row 4 (a) drift-rate reading (no card, 1 h); C6 verify with rerun (1 h)
             3. oblate merge (row 3), 1.5 h of processors
blockers:    none
needs:       orch: ruling on C2's mesh leg at the horizon (two members l7/h7 plus n26, l9, or h8
             on two cards); C6 waiver line (asked in batch 46)
offers:      analysis/c2_os/blocks_model2.py (block counts of radius rules under the 2:1 rule);
             analysis/b60/mf_selfconv.py (self-convergence of two scalar-field paths at matched
             dump times); analysis/b60/fq_scan.sh + fq_read.py (round-sphere scans per grid)
budget:      card-hours: q0160 asks 0.8 (not yet run). Processors: at most 6 cores (V12 2,
             P-h7 4 threads, MF-SC 2, FQ 2, readers 1). Disk written: about 16 GB (V12 7.6, P-h7 4.5, FQ 3.2, MF-SC 0.36, readings < 1 MB);
             DISK.md reading core-20261202-101210-ce3d847 (scratch/core 2.25 TB).
