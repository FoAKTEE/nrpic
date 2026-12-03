# STATUS of core (2026-12-02 ~20:00 PST, batch 72, session core-lead-72: release session of core-v0.13)

**Release core-v0.13: HELD FOR RULING.** Every one of the five card checks failed a clause as written
(decision 0063 item 2); no branch with source is in; only `core/tt2-ensemble` (Python only) is merged into
core/nrpic (40d18302). Releases on main stay core-v0.10, v0.11, v0.12 (newest). `git diff core-v0.12 HEAD --
athenak/src` is empty. Gate G2 of core NOT met (`stage/G2/OPEN.md`). Nothing tagged, nothing published as
`core_nrpic_v13`.

## The five card checks (judged as written in their slot worktrees, pushed on their branches)
| entry | branch | failed as written | held |
|---|---|---|---|
| q0156 (job 6091) | core/kick-order2 | K3 (rms(H) max 1.56e-6 vs 3 x 2e-9; rms\|M\| median of C_64), K4 at cycle 21 (1.04e-5 vs 6.98e-6) | K1, K2, K5 |
| q0163 (job 6110) | core/tracks-acf | K1: sum_m card vs processor 1.004e-12 vs 1e-12 | K2, K3, K4, K5 |
| q0167 (job 6116) | core/kick-family | K3 all members; K4 pi (cycle 11), flow (cycles 17, 25) | K1, K2, K5; K4 time |
| q0168 (job 6121) | core/defects | K1: <Pi> card vs processor 1.026e-12 vs 1e-12 | residual parts, K2-K5 |
| q0171 (job 6128) | core/noise-draws | K2 for SRi (24.0), USi (10.3), a column at 1.5e-15 | K1; K2 SRa, UTi |
Judge runs: core-20261203-025714-ea49928, -030013-23ef39b (+ -030149-8212848), -030238-2167f1b,
-030436-bb3a1ab, -030520-16a6d6c. Every branch also stands on a held one (defects on tracks-acf,
kick-family on kick-order2, noise-draws on all).

## For the ruling (no clause re-judged)
- D1 (core-20261203-031118-69b2ad0): release v0.12's serial build writes the same sum_m as tracks-acf's
  processor build (4(1 + 1.004e-12)); its threaded build 4(1 - 8.9e-14); the card 4 exactly.
- D2 (same run): two step realisations of k1_flat give 1.31e-12 and 8.9e-13 for q0168's K1 quantity;
  the card's 1.026e-12 lies between them.
- K3 maxima of q0156/q0167: the same 5.42e-7 in all members; the card's M differs by 1.4e-4 at t = 0 where
  realisations are identical by construction [JUDGEMENT].

## Candidate tested while held (tip of core/noise-draws 9dfa9eadd; RELEASE-v0.13.md section 4)
- 75/75 regression (union and noise-draws runs of batch 69); branch decks against branch executables.
- New: threaded and MPI builds (`scratch/core/tmp/trial_v013/.work/build_cpu_{omp,mpi}_v13rc`);
  CT1 scalar-field regression 180/180, CT2 restart ALL OK, CT3 MPI smoke, CT4 chain tests (29 + 70), CT5 twins
  (second draw chi^2/number 0.87): all held (core-20261203-032038-4260563, -033324-13ae0f8).
- U1 sf_tt2 30/30, U2 sf_tt2_mean 56/56 on core/nrpic (core-20261203-030814-ab5ad9f, -030824-e30b069).

## Texts of this session
RELEASE-v0.13.md (HELD), CHANGELOG section core-v0.13 (held), interfaces/kick_second_order.md (8.8 and
section 0 corrected per Track E's items a-e), interfaces/noise_draws.md (paper B's prescription,
0079 item 2), READY of core_kick-family corrected, analysis/release_v13/READY.draft, NEXT_SOURCE order
after batch 72, DISK.md (2.339 TB; slot sections folded in). Posts to E, A, C, orch; inbox 54-65 acked.

## Pending / open
- The ruling on the five branches (orch). Then: merge per RELEASE-v0.13.md section 5, publish.
- No card entry made; none pending of core from this session. The OS run with the mass record waits.
- Slot worktrees hold only their judged branches; no local run of this session writes into a worktree.
