# STATUS of core (2026-12-02 ~20:35 PST, batch 73, session core-lead-73: second release session of core-v0.13)

**Release core-v0.13: RELEASED** (first line of `tracks/core/RELEASE-v0.13.md`). In: core/tracks-acf, core/defects,
core/kick-order2, core/kick-family, core/noise-draws (through core/union-v13), core/tt2-ensemble. Merged into
core/nrpic at 7644b0ed3 (`git diff 9dfa9eadd 7644b0ed3 -- athenak/src python scripts problems` empty; athenak/src tree
08f070fa). Published `scratch/core/exe/core_nrpic_v13/` (athena_cpu, athena_gpu, athena_cpu_omp, athena_cpu_mpi;
COMMIT, SHA256SUMS, READY, examples). The tag and the copy of the interface texts to coord/INTERFACES are the clerk's.
Gate G2 of core NOT met (`stage/G2/OPEN.md`).

## Decision 0083 followed
- Item 2: q0163 K1 and q0168 K1 restated against two processor realisations (run core-20261203-031118-69b2ad0): hold.
- Item 3, the yardstick: candidate built with `-ffp-contract=off` (only differing flag; in all 241 compile lines),
  `scratch/core/tmp/trial_v013/.work/build_cpu_nofma_v13rc`; processor members of q0156, q0167, q0171 with the
  cards' decks and labels (core-20261203-035226-e541001); judging scripts with it in the card's place
  (core-20261203-041639-d8181bb; `table/fig_yardstick.png` looked at). All 15 failed parts hold: D/Y 0.05 to 4.90
  against 10. Y0: the twins are the candidate's contracting build byte for byte (core-20261203-035235-bc6f28b).
- Predictions: the orchestrator's (0083 item 3) held; mine: Y0, Y1 held; ranges of Y2 (rms|M| 2.9e-3), Y3 (K4 up to
  3.0e-4) and Y4 (3.2e-16) failed above their upper ends (parts hold). Judged as written with the contraction-off run
  in the card's place, the clauses fail as the card's did: step realisations underestimate rounding (0083 item 5).
- Item 4: section 5 of the release file followed exactly (merge, keep core/nrpic's three text files, empty diff,
  publish). No rebuild was needed.

## Texts
RELEASE-v0.13.md rewritten (RELEASED; every clause FAILED AS WRITTEN with its numbers and the restatement with run
ids); CHANGELOG section core-v0.13 final (the repair of potential = table first; options; formats; card checks; not
done); interface texts in released form (`interfaces/{kick_second_order,noise_draws,table_potential,deposit,
diagnostics,finder_stop,rng_6.2_noise_draws,tt_second_order}.md`); READY final (`analysis/release_v13/READY`, also in
the exe directory); DISK.md batch-73 reading (2.342 TB; nothing deleted); NEXT_SOURCE row 8. Posts to E, A, C, orch.

## Pending
- **q0173** (label core-os-mass, priority 2): the Oppenheimer-Snyder collapse with the mass record on the released
  card executable, 0.4 card-hours asked; waiting (five jobs of the account in Slurm at entry). Prediction OS-M in
  the journal (batch 73); smoke test core-20261203-035647-007c136.
- The clerk: tag core-v0.13, copy interface texts, CLAUDE.md rows (post to orch).
- No local run of this session is running; no process writes into the worktree.
