# STATUS of core

gate:        G2 NOT MET (tracks/core/stage/G2/: CHECKLIST 14 PASS, 4 FAIL: C1 and C7 ladder
             rows 3, 4 partial; C2 three-way convergence; C6 reproducibility package).
             What closes each and its cost: OPEN.md, first section (batch 46).
             Batch 50 (2026-12-01T19:51-20:45Z): round without new AthenaK source.
headline:    (1) core-v0.11 MADE FINAL by core: RELEASE-v0.11.md first line "RELEASE
             core-v0.11 01202bb7... REGRESSION PASS, CARD CHECK PASS (three clauses of the
             prediction failed as written)". Card check q0136 (job 6012, run
             core-20261201-173333-701937c) read by t_card.py (core-20261201-195530-2e8ab13):
             K2, K3 held; K1 coefficients 1.03e-10 held; failed as written: K1 e <= 1e-5
             (card = processor, 2.3254e-5), K1 constraint records within 1e-6 (H 5.5e-6,
             M 2.5e-3), K4 factor 1.5 (28.9, 9.2; as processors and E's q0137). The K1
             constraint clause tested: KM refuted as framed; KP (processor rerun with the
             step changed by 1e-12) moves the records by 0.39 and 2.4e-4, 160 and 40 times
             the card's (core-20261201-201357-0d36ff3): not a card defect. Release rule fixed
             before the numbers (precedent core-v0.8). Track E's q0137 (T8(a), T8(c), T9(b)
             held) named as second card witness.
             (2) Merge 794cf797 (source = 01202bb7); R11 75/75 identical with core-v0.10
             (core-20261201-202347-756f17e); T11 180 files identical; B4 = batch-48 record;
             Q11 ALL OK; M11 held. Executables scratch/core/exe/core_nrpic_v11/.
             (3) CHANGELOG core-v0.11; noise_tensor.md (7.1 card build; E's rounding-floor
             wording; noise_kick_tensor = false = tensor slice without kicks); rng.md 6.2.
last-result: KP (core-20261201-201357-0d36ff3); R11 (core-20261201-202347-756f17e)
pending:     no queue entry of this owner from this session; no local run open at close
             except the threaded build if noted in HANDOFF.
next:        1. clerk: tag core-v0.11 on 01202bb7, builds .work/build_{cpu,gpu}_v11, copy
                noise_tensor.md and rng.md to coord/INTERFACES/, CLAUDE.md row
             2. if orch rules a failed clause blocks: NOT RELEASED back in the first line
             3. C2: reproduce h7's block count on processors before re-queueing it
             4. Track C's item (c) (shear flow, reason 6 at lmax >= 8, mesh B)
blockers:    none
needs:       orch: a ruling on the three clauses failed as written (posted); a waiver line
             for four republished-executable runs (outbox 20261201T132241Z)
offers:      core_nrpic_v11 executables; analysis/b50/k1_con.py (constraint records card vs
             processor vs a 1e-12-perturbed processor run)
budget:      G2 card-hours: 21.58 + 0.11 (q0136, queued in batch 47) used; none started by
             this session. Processors: builds 3+3 jobs (7 min), then the threaded build with
             4 jobs; tests R11 2, T11 2, Q11 1, M11 2, analyses 1-2 cores; at most 6 cores at
             a time. Disk: about 10.6 GB of new scratch (R11 8.0, T11 1.8, Q11 0.7 GB);
             /data 94 per cent used (6.6 TB free) at 20:36Z.
