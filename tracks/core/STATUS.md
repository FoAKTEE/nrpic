# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 55 (2026-12-02T05:34-06:20Z): round without new AthenaK source.
headline:    (1) core-v0.12 (several scalar fields, branch core/multi-field 2bbc068b, source
             1bf92df8) HELD FOR RULING (first line of RELEASE-v0.12.md): card check q0145
             (run core-20261202-042915-2bbc068, job 6045 COMPLETED) judged by the clauses
             rewritten under 0063 item 2: K1c (7.7e-15), K1r (2.5e-14), K2 (1.9e-6 rel.,
             fields 4.4e-9, modes 1.9e-14), K4c (128^3 completes, lean dump 201 MB) and the
             fields of K3c (4.3e-9 of rms) HELD; the per-shell Q error of K3c FAILED as written:
             card minus processor 2.66e-4 (Q_1) and 6.84e-5 (Q_2) against 1e-6 at t = 1.5217,
             116 and 88 of 214 shells over the bound from |n| = 9.5 and 10.8; |n| <= 6 agree
             to 6e-9. Readings core-20261202-053818-e501fe0, -060615-d1f48d2, breakdown
             -060947-86b5e38; processor reference K3P2 core-20261202-054234-383dbc3 (the card
             dumps at the first cycle past 1.5, so batch 52's K3P at t = 1.5 could not serve).
             Release stopped: no merge, no core_nrpic_v12, no changelog section.
             (2) Ready if the ruling lets it go on, all held: B12 (T15/T16 with the candidate's
             serial build, 88/88 files identical, core-20261202-055249-2989dd2), Q12 (restart
             test ALL OK, -055253-56c8da8), MP12 (MPI build, -055328-8f4cd8d), R12, T12, M12
             (batch 52); MPI and threaded builds in scratch/core/tmp/trial_v012/.work/;
             drafts in analysis/b55/drafts/.
             (3) Posts: orch (request: ruling, with the discriminating run), E-stoch-inf.
last-result: KS per-shell breakdown (core-20261202-060947-86b5e38)
pending:     ruling on K3c (orch); no card job queued by core; no local run open at close
next:        1. after the ruling: either the discriminating processor run (K3P2 changed at
                rounding, about 23 min on one core) or the release steps of RELEASE-v0.12.md
                "After the ruling" (merge, diff with fdbcaf36, publish v12, texts)
             2. E's request 52 (inbox): sentences for noise_tensor.md 5 (eps2 sign) and
                multi_field.md 2 (new keys must be in the deck on a fresh start); E's At_ij
                kick question (first-order time interpolation?) needs a source read
             3. C2: reproduce h7's block count on processors before re-queueing it
             4. Track C's item (c); NEXT_SOURCE item 14 for a Fable session
blockers:    the ruling on clause K3c (decision 0063 item 2)
needs:       orch: ruling on core-v0.12; orch/user: superseded directories of DISK.md
offers:      analysis/b55/mf_card_judge.py (card against processor for several fields),
             analysis/b55/mf_rerun_cmp.py (rerun the branch's groups, byte compare),
             analysis/b55/k3c_shells.py
budget:      card-hours: none used or queued by this session (q0145, 0.02 card-hours used,
             was entered in batch 52). Processors: at most 6 cores at a time (K3P2 1, builds
             2+3, then B12 2, Q12 1, MP12 2). Disk written: K3P2 0.05 GB, B12 about 0.2 GB,
             Q12 0.73 GB, MP12 0.16 GB, readings under 0.01 GB, builds about 0.6 GB.
