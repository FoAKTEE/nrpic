HELD FOR RULING: every one of the five card checks failed a clause as written (q0156 K3, K4; q0163 K1; q0167 K3, K4; q0168 K1; q0171 K2); no branch with source is in core-v0.13; only core/tt2-ensemble (Python only) is merged into core/nrpic (40d18302); nothing is tagged, nothing is published as core_nrpic_v13

# Release core-v0.13: held for ruling (batch 72, 2026-12-02 evening, session core-lead-72)

Decisions 0075 item 2, 0076 item 1, 0080 items 1 and 2; the rule of decision 0063 item 2: a clause
that fails as written is reported as failed with its numbers, the branch is left out and marked held
for ruling, and so is every branch that stands on it; the release session writes HELD FOR RULING in
the first line and the clerk's precondition refuses that line. This file replaces the draft that the
kick-order2 session wrote on its branch (first line "NOT RELEASED: CARD CHECK MISSING"); on a later
merge of `core/kick-order2` or of a branch that holds it, keep THIS file.

No source was written in this session. Journal: `tracks/core/JOURNAL.md`, batch-72 entries
(predictions before every run, outcomes, failed predictions).

## 1. The five card checks, judged as written

Each run was closed in its slot worktree (`nrpic-run finish`), judged with the script its journal
names (a registered run in that worktree), its figure looked at, the outcome appended to the branch's
journal, committed and pushed on that branch; nothing else changed there (each slot merged main first).

| branch (head after judging) | queue id | Slurm job | card run | judge run | clauses held | clauses FAILED as written (numbers) | stands on | status |
|---|---|---|---|---|---|---|---|---|
| `core/kick-order2` (e49bebacd) | q0156 | 6091 | core-20261202-160340-5b5772c | core-20261203-025714-ea49928 (`k2b_card.py`) | K1, K2, K5 | **K3**: rms(H) record, part (ii), max card 1.56e-6 (C_BP) and 5.42e-7 (C_BM) against 3 x 2.05e-9 and 3 x 1.91e-9; rms\|M\|, part (i), median card 1.52e-4 (C_64) against 3 x 3.91e-5. **K4** at cycle 21: 1.04e-5 against max(3 x 2.33e-6, 1e-6) = 6.98e-6 (11 of 12 dumps hold) | release core-v0.12 | HELD FOR RULING |
| `core/tracks-acf` (ccdeef64d) | q0163 | 6110 | core-20261202-220625-763932d | core-20261203-030013-23ef39b (`acf_card.py judge`), by column core-20261203-030149-8212848 | K2, K3, K4 (one warning line, by hand: the judge counts a log and its link), K5 reported | **K1**, second part: sum_m card against processor 1.004e-12 against 1e-12 (card 4.000000000000000, processor 4.000000000004016; sum_mW 6.4e-15, np equal; the identity part 2.2e-16 holds) | release core-v0.12 | HELD FOR RULING |
| `core/kick-family` (51b20db39) | q0167 | 6116 | core-20261202-234846-c8ef5d4 | core-20261203-030238-2167f1b (`kf_card.py`) | K1, K2, K5 for pi, flow, time; K4 for time | **K3** for all three members: rms(H) part (ii), max card 5.42e-7 against 3 x 1.91e-9 (pi), 3 x 4.97e-9 (flow), 3 x 1.84e-9 (time). **K4** for pi at cycle 11 (1.45e-6 against 1e-6) and for flow at cycles 17 (6.22e-6 against 3.64e-6) and 25 (2.64e-5 against 2.27e-5) | core/kick-order2 | HELD FOR RULING (own clauses and its base) |
| `core/defects` (1246b4e38) | q0168 | 6121 | core-20261203-014316-d193272 | core-20261203-030436-bb3a1ab (`card_judge.py`) | K1 residual parts (3.7e-25 against 1e-20, no sign change, t = 1), K2, K3, K4, K5 | **K1**, last part: <Pi> card against processor 1.026e-12 of its maximum against 1e-12 | core/tracks-acf | HELD FOR RULING (own clause and its base) |
| `core/noise-draws` (9dfa9eadd) | q0171 | 6128 | core-20261203-021930-6b7d3f8 | core-20261203-030520-16a6d6c (`nd_card.py`) | K1 in all four labels; K2 for SRa (6.39) and UTi (6.37) | **K2** for SRi (worst ratio 24.0) and USi (10.3), both in column 16 of the constraint record, values 1.5e-15 (bound 10; the baseline SRa passes, so the fallback of the journal does not apply) | all four above (through core/union-v13) | HELD FOR RULING (own clause and its bases) |

Branch without a card check: `core/tt2-ensemble` (108e62bec, Python only: `python/nrpic/sf_tt2_mean.py`
new, a docstring of `sf_tt2.py`), standing on none of the five: **merged** (section 3).

## 2. For the ruling: what the failed quantities are (none of this re-judges a clause)

- q0163 K1 and q0168 K1 bounded a card-against-one-processor difference at 1e-12 without a rounding
  yardstick. Measured now (run core-20261203-031118-69b2ad0, `analysis/release_v13/yardsticks.py`,
  `fig_yardsticks.png` looked at; predictions D1, D2 in the journal):
  D1: the serial build of release core-v0.12 writes the same sum_m as the branch's processor build,
  4 (1 + 1.004e-12) in every row, and the threaded v0.12 build 4 (1 - 8.9e-14): the column is the
  rounding of a sum of 40000 particle masses that the branch does not touch (my range for the
  threaded value, 1e-13 to 4e-12, failed: 8.9e-14).
  D2: two step realisations of k1_flat (cfl 0.01 (1 +- 1e-12)) give the clause's quantity 1.31e-12
  and 8.9e-13; the card's 1.026e-12 lies between them, the card curve inside their band at every row.
- q0156 K3, q0167 K3: the largest card difference of rms(H), 5.421488836926431e-7, is the same number
  in label C_BM of q0156 and in all three members of q0167; the card's M differs from the processor's
  by 1.4e-4 (32^3) and 4.0e-4 (64^3) of its rms already at t = 0, where two step realisations are
  identical by construction (figures of the judge runs). [JUDGEMENT, not tested: the K3 maxima sit
  at the first records, where the yardstick of a step change is zero by construction.]
- q0156 K4, q0167 K4: the failing dumps lie 1.5 to 4.5 times above three times the realisations'
  deviation at isolated cycles; K2 (the M field itself) holds everywhere.
- q0171 K2: the failing column holds values of 1.5e-15 (card 1.5334e-15, processor 1.6211e-15,
  realisations 1.6175e-15 and 1.6226e-15 for SRi); K1 (the slice against the twin) and J_x (equal to
  1e-9) hold.
Precedents: decision 0063 item 1 (v0.11, clauses failed by the processor's own spread; release
stood), decisions 0067, 0068 (v0.12, a clause restated against two processor realisations).

## 3. What is merged into core/nrpic in this session

`git merge --no-edit origin/core/tt2-ensemble` (108e62be) at 40d18302, no conflict.
`git diff core-v0.12 HEAD -- athenak/src` is empty [VERIFIED]: the executables of release core-v0.12
stand for this tree; no build of it was made (it would be a rebuild of the v0.12 source).
Tests of the merged tree: U1 `analysis/tt_second_order/t_unit.py` 30 of 30 (core-20261203-030814-ab5ad9f);
U2 `analysis/tt2_ensemble/t_mean_unit.py` 56 checks, 0 failed (core-20261203-030824-e30b069); both
figures looked at. Not a release: no tag, no `core_nrpic_v13`; the reference `sf_tt2_mean` still
waits for the second agent's check before a note quotes it (decision 0078 item 1).

## 4. The candidate, tested while held (so that a ruling can be followed at once)

Candidate = tip of `core/noise-draws`, 9dfa9eadd (holds `core/union-v13`); its `athenak/src` tree
08f070fa equals that of b5c14a8cc, the source of the published scouting executables
`scratch/core/exe/core_noise-draws/athena_cpu` (sha256 ce4ca72f...) and `athena_gpu` (4fb54199...)
[VERIFIED by `git rev-parse`]. Clone: `scratch/core/tmp/trial_v013` (detached at 9dfa9eadd).
Builds made in this session from that clone: threaded `.work/build_cpu_omp_v13rc` (330 s, 4 jobs,
rc 0), MPI `.work/build_cpu_mpi_v13rc` (`CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON`, rc 0).

| test | run | outcome |
|---|---|---|
| byte regression, 75 items, union build against `.work/build_cpu_v12` | core-20261202-203127-5ed136f (union session) | 75 of 75 identical (decision 0080 item 1) |
| byte regression, 75 items, `core_noise-draws/athena_cpu` against `.work/build_cpu_v12` | core-20261202-213914-6f3f4cc (noise-draws session) | 75 of 75 identical |
| each branch's example deck against that branch's published executable | core-20261202-203149-fe00c42, -203759-1ed70e6 (union session); core-20261202-214904-ee33bb5, -214907-78ca5e3 (noise-draws on the union) | bytes of each branch (decision 0080 item 1) |
| CT1 to CT5 (scalar-field regression, restart, MPI smoke, chain tests, Python twins) | core-20261203-032038-4260563 | see section 4a |

### 4a. CT1 to CT5 (predictions in the journal, batch 72)

All held; no failed prediction. Figures looked at.

| test | outcome |
|---|---|
| CT1 scalar-field regression (`noise_tensor/t_regress.py`, base `.work/build_cpu_v12`) | 180 of 180 files identical |
| CT2 restart test (`restart_finder/restart_test.py`, reference core-v0.12) | ALL OK: no file differs, no conservation record missing, header lines written once |
| CT3 MPI smoke test (`release/mpi_smoke_v08.py`, MPI build `build_cpu_mpi_v13rc`) | M1: one rank writes the 17 files of the serial candidate byte for byte; M2: two ranks equal one rank, relative 0.0 |
| CT4 chain tests (`test_keep_rst.py --base 7a8da8c8a`, `test_submit_chain.py`) | 29 and 70 checks held, TEST PASS both |
| CT5 Python twins: `sf_kick2` units, table twin, second draw | U1 to U5 ok; checks 1 to 7 held (flat table slope 0 exactly; old form 3.1e-8, new 1.1e-19); second draw over 128 statistics at 200000 seeds: chi^2 per number 0.87, largest \|z\| 2.52 (run core-20261203-033324-13ae0f8) |

The threaded build `build_cpu_omp_v13rc` was built and run in no test (as for v0.11 and v0.12).

## 5. If the ruling lets the branches in

Merge `origin/core/noise-draws` into `core/nrpic` (it holds the union and tt2-ensemble; the union's
session found no conflict in source; expect add/add conflicts in text files only, among them
`RELEASE-v0.13.md`, `interfaces/kick_second_order.md`, `interfaces/noise_draws.md`, `DISK.md`: keep
core/nrpic's versions of the first three, both sections of the fourth). Then `git diff 9dfa9eadd
<merge> -- athenak/src` must be empty, so that `core_noise-draws/athena_{cpu,gpu}` and the two builds
of section 4 are builds of the merged tree; publish them as `scratch/core/exe/core_nrpic_v13/` with
COMMIT, SHA256SUMS and the READY drafted in `tracks/core/analysis/release_v13/READY.draft` (an example per
option, what is NOT tested, read from each branch's READY). The changelog section core-v0.13 of
`CHANGELOG.md` is written (marked held); the clerk then copies the interface texts to
`coord/INTERFACES/`: new `kick_second_order.md`, `noise_draws.md`, `table_potential.md`; changed
`deposit.md` (section 8), `diagnostics.md` (section 12), `finder_stop.md` (section 9), `rng.md`
(section 6.2: `rng_6.2_noise_draws.md`), `tt_second_order.md`.
If the ruling lets in only some branches: merge those that hold, one by one, in the order
tracks-acf, defects, kick-order2, kick-family (tt2-ensemble is in), and rebuild then, since the
source tree differs from 08f070fa.

## 6. Not done in this session

Card runs: none entered (no source changed; the five checks were the card work). The
Oppenheimer-Snyder run with the mass record (decision 0073 item 3) waits: it was to be entered once
q0163 holds, and q0163 is held. The card build of a merged tree: none (no merge of source).
