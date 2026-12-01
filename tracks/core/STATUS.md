# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 52 (2026-12-01T21:06-21:45Z): round without new AthenaK source.
headline:    (1) V11 HELD: the clerk's .work/build_cpu_v11 writes the bytes of core's
             published core_nrpic_v11/athena_cpu, 75/75 (core-20261201-210758-b673c5a);
             line added to RELEASE-v0.11.md.
             (2) Candidate core-v0.12 (core/multi-field 2bbc068b): q0145 NOT RUN (waiting).
             Prepared without the card: K1-K5 rewritten as card-against-processor clauses
             (JOURNAL 21:16Z, 0063 item 2); trial merge fdbcaf36 in a scratch clone (source =
             branch source, athenak/src 6b877f9c), serial build; R12 75/75 identical with
             core-v0.11 (core-20261201-211748-585fb5d); T12 180 scalar files identical
             (core-20261201-212314-caf3ac2); M12 two-field decks byte-identical with the
             branch build (core-20261201-214152-3e77461); K3P (k3_dq64 on processors to t = 1.5,
             core-20261201-211817-9a99a7d; held, |n|<=6 at most 8.7e-6) for clause K3c. RELEASE-v0.12.md first line:
             NOT RELEASED: CARD CHECK MISSING.
             (3) Track A's root-face steps answered (outbox 20261201T212817Z): the level cap
             of deposit_adaptive at the root level (first set-up deposit at deposit_min_level,
             second from its root-averaged density), spread order zero over the leaf cells,
             no prolongation; rho_c constant per root cell to 6e-16 (DS2); deposit_fine_shape
             reduces but does not remove the step (CIC 0.92/0.39, TSC 0.64/0.17); with A's
             8-particle data deposit_ppc = 1 halves it (DS6). NEXT_SOURCE item 14.
             (4) DISK.md: scratch/core 2.08 TB; could go: 269 GB byte regressions, 291 GB
             tests of merged branches, 52 GB tmp; 131 GB failed runs after a look; nothing
             deleted (core-20261201-212027-1e81905).
last-result: DS6 (core-20261201-212509-8033304); T12 (core-20261201-212314-caf3ac2)
pending:     q0145 (core-mf-card, branch session's entry, waiting); no local run open at close
next:        1. q0145 when it has run: mf_card.py + k3p_read.py --card, judge K1c, K1r, K2,
                K3c, K4c (RELEASE-v0.12.md "To judge it"); then merge, publish v12, texts
             2. C2: reproduce h7's block count on processors before re-queueing it
             3. Track C's item (c) (shear flow, reason 6 at lmax >= 8, mesh B)
             4. NEXT_SOURCE item 14 for a Fable session (continuous spread of capped clouds)
blockers:    none
needs:       orch/user: decide on the superseded directories of DISK.md
offers:      analysis/b52/deposit_step.py (t = 0 deposit along a line, any deck and data);
             analysis/b52/disk_list.py (superseded classes from manifests);
             analysis/b52/k3p_read.py
budget:      card-hours: none used or queued by this session (q0145, 0.4 card-hours, was
             entered by the branch session). Processors: at most 6 cores at a time (V11 2,
             build 3, then R12 2, T12 2, K3P 1, DS 1). Disk written: V11 7.5 GB, R12 7.5 GB,
             T12 1.7 GB, trial clone and build 1.3 GB, DS runs and readings under 0.1 GB,
             K3P about 0.05 GB; /data 6.5 TB free at 21:22Z.
