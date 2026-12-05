RELEASED: core-v0.13 = core/nrpic 7644b0ed3 with the branches core/tracks-acf, core/defects, core/kick-order2, core/kick-family, core/noise-draws (through core/union-v13) and core/tt2-ensemble; every card-check clause that failed as written is restated by decision 0083 and holds (section 2); executables scratch/core/exe/core_nrpic_v13

# Release core-v0.13 (batch 73, 2026-12-02 evening, session core-lead-73; first session: batch 72, core-lead-72)

Decisions 0075 item 2, 0076 item 1, 0080 items 1 and 2, 0083 items 2 to 4. The first release session
(batch 72) judged the five card checks as written: each failed at least one clause; by the rule of decision
0063 item 2 the release was HELD FOR RULING and only core/tt2-ensemble (Python) was merged. Decision 0083
ruled how the failed clauses are judged: item 2 lets in core/tracks-acf and core/defects (their clauses
hold against two processor realisations, decision 0068); item 3 fixed, before its run, a yardstick for the
other failed parts (a processor build of the candidate with floating-point contraction switched off; part
held if the card's difference D <= 10 Y); item 4: all five branches are released if every restated part
holds. They all hold (section 2). This file replaces the draft of the kick-order2 session (first line "NOT
RELEASED: CARD CHECK MISSING") and the held file of batch 72; on a later merge of a branch that carries one
of those, keep THIS file.

No source was written in either session. Journal: `tracks/core/JOURNAL.md`, batch-72 and batch-73 entries
(predictions before every run, outcomes, failed predictions).

## 1. The five card checks, judged as written (batch 72); every failed clause stays FAILED AS WRITTEN

Each card run was closed in its slot worktree, judged with the script its journal names, its figure looked
at, the outcome appended to the branch's journal and pushed on that branch.

| branch (head after judging) | queue id | Slurm job | card run | judge run (batch 72) | clauses held | clauses FAILED as written (numbers) | restated by decision 0083 (section 2) |
|---|---|---|---|---|---|---|---|
| `core/kick-order2` (e49bebacd) | q0156 | 6091 | core-20261202-160340-5b5772c | core-20261203-025714-ea49928 (`k2b_card.py`) | K1, K2, K5 | **K3**: rms(H) record, part (ii), max card 1.56e-6 (C_BP) and 5.42e-7 (C_BM) against 3 x 2.05e-9 and 3 x 1.91e-9; rms\|M\|, part (i), median card 1.52e-4 (C_64) against 3 x 3.91e-5. **K4** at cycle 21: 1.04e-5 against max(3 x 2.33e-6, 1e-6) = 6.98e-6 (11 of 12 dumps hold) | item 3: all four parts HELD (D/Y 4.90, 0.19, 0.05, 0.07) |
| `core/tracks-acf` (ccdeef64d) | q0163 | 6110 | core-20261202-220625-763932d | core-20261203-030013-23ef39b (`acf_card.py judge`), by column core-20261203-030149-8212848 | K2, K3, K4 (one warning line, by hand), K5 reported | **K1**, second part: sum_m card against processor 1.004e-12 against 1e-12 (card 4.000000000000000, processor 4.000000000004016) | item 2: HELD (release core-v0.12's serial build writes the same sum_m; run core-20261203-031118-69b2ad0) |
| `core/kick-family` (51b20db39) | q0167 | 6116 | core-20261202-234846-c8ef5d4 | core-20261203-030238-2167f1b (`kf_card.py`) | K1, K2, K5 for pi, flow, time; K4 for time | **K3** for all three members: rms(H) part (ii), max card 1.56e-6 (P) and 5.42e-7 (M) against 3 x 1e-9 to 3 x 5e-9. **K4** for pi at cycle 11 (1.45e-6 against 1e-6) and for flow at cycles 17 (6.22e-6 against 3.64e-6) and 25 (2.64e-5 against 2.27e-5) | item 3: all nine parts HELD (D/Y 0.09 to 4.90) |
| `core/defects` (1246b4e38) | q0168 | 6121 | core-20261203-014316-d193272 | core-20261203-030436-bb3a1ab (`card_judge.py`) | K1 residual parts, K2, K3, K4, K5 | **K1**, last part: <Pi> card against processor 1.026e-12 of its maximum against 1e-12 | item 2: HELD (two step realisations give 1.31e-12 and 8.9e-13; the card lies between; run core-20261203-031118-69b2ad0) |
| `core/noise-draws` (9dfa9eadd) | q0171 | 6128 | core-20261203-021930-6b7d3f8 | core-20261203-030520-16a6d6c (`nd_card.py`) | K1 in all four labels; K2 for SRa (6.39) and UTi (6.37) | **K2** for SRi (worst ratio 24.0) and USi (10.3), column 16 of the constraint record, values 1.6e-15 | item 3 (d), absolute: both parts HELD (D/Y 0.27, 0.24) |

`core/tt2-ensemble` (108e62bec, Python only, no card check) was merged in batch 72 (40d18302).

## 2. Decision 0083: how the failed parts were judged, and the outcome

**Item 2** (q0163 K1, q0168 K1): judged against two processor realisations (decision 0068), measured in batch
72 with predictions first (run core-20261203-031118-69b2ad0, `analysis/release_v13/yardsticks.py`): the sum
of the particle masses of q0163 is 4 (1 + 1.004e-12) in the serial build of release core-v0.12 itself (a sum
the branch does not touch); the quantity of q0168 is 1.31e-12 and 8.9e-13 in two step realisations and
1.026e-12 on the card. Both HOLD; core/tracks-acf and core/defects are in.

**Item 3** (the yardstick, fixed by the orchestrator before its run): a second processor build of the
candidate source (clone `scratch/core/tmp/trial_v013` at 9dfa9eadd, athenak/src tree 08f070fa) with
floating-point contraction switched off, `.work/build_cpu_nofma_v13rc` (sha256 d8722e07...; compile line
`g++ ... -ffp-contract=off -O2 -g -march=icelake-server -mtune=icelake-server -std=c++17 ...`, the flag
present in all 241 compile lines of its build log; the only difference from `core_noise-draws/athena_cpu`,
whose CXX_FLAGS are empty and GCC's C++ default is `-ffp-contract=fast`), ran the processor members of the
three card lists with the card's decks and labels (run core-20261203-035226-e541001; 13 runs, 6 cores at most).
The judging scripts of the branches ran with that run in the card's place (run core-20261203-041639-d8181bb;
`judge_yardstick.sh`, `yardstick_table.py`, which only reads what the scripts wrote). Y = the difference of
the two processor builds in the part's quantity, evaluated as the clause evaluates card against processor;
D = the card's difference of batch 72; part HELD if D <= 10 Y; q0171's column (values below 1e-13) in
absolute difference. The other side (the existing processor twins) is the candidate's contracting build:
`core_noise-draws/athena_cpu` writes BP, BM and B_pi_P byte for byte (run core-20261203-035235-bc6f28b,
3 x 46 files). Figure `table/fig_yardstick.png` of the judge run looked at.

| entry | part | D (card - processor) | Y (contraction off - processor) | D/Y | as written | restated |
|---|---|---|---|---|---|---|
| q0156 | K3(ii) rms(H) max, C_BP (cycle 0) | 1.562e-6 | 3.189e-7 | 4.90 | FAILED | HELD |
| q0156 | K3(ii) rms(H) max, C_BM (cycle 0) | 5.421e-7 | 2.889e-6 | 0.19 | FAILED | HELD |
| q0156 | K3(i) rms\|M\| median, C_64 | 1.521e-4 | 2.906e-3 | 0.05 | FAILED | HELD |
| q0156 | K4, cycle 21 | 1.045e-5 | 1.455e-4 | 0.07 | FAILED | HELD |
| q0167 | K3(ii) rms(H) max, C_pi_P, C_flow_P, C_time_P | 1.562e-6 | 3.189e-7 | 4.90 | FAILED | HELD (each) |
| q0167 | K3(ii) rms(H) max, C_pi_M, C_flow_M, C_time_M | 5.421e-7 | 2.889e-6 | 0.19 | FAILED | HELD (each) |
| q0167 | K4 pi, cycle 11 | 1.454e-6 | 1.347e-5 | 0.11 | FAILED | HELD |
| q0167 | K4 flow, cycle 17 | 6.220e-6 | 6.537e-5 | 0.10 | FAILED | HELD |
| q0167 | K4 flow, cycle 25 | 2.643e-5 | 3.031e-4 | 0.09 | FAILED | HELD |
| q0171 | K2 column 16, SRi (absolute) | 8.773e-17 | 3.252e-16 | 0.27 | FAILED | HELD |
| q0171 | K2 column 16, USi (absolute) | 7.617e-17 | 3.147e-16 | 0.24 | FAILED | HELD |

The K3(ii) maxima of card and contraction-off run both sit at cycle 0, the slice before any option acts (run
core-20261203-041932-fe4cad2), which is why the members of q0167 repeat q0156's numbers. Judged AS WRITTEN with
the contraction-off run in the card's place, the clauses fail as the card's did and by more (q0167 K3, K4 false
for every member; q0171's worst ratios 20.7 to 94.1 in all four labels): the step realisations of decision 0068
underestimate what a change of rounding alone moves in these residuals. The orchestrator's prediction of 0083
item 3 (Y of rms(H) at the first records in [1e-7, 1e-5], of the reduction ratio above 2e-6) held; three ranges of
the lead's own prediction failed (Y of rms|M| 2.9e-3, of K4 up to 3.0e-4, of the column 3.2e-16, each above the
range; the parts hold). **Every restated part holds: by item 4 all five branches are released.**

## 3. The merge and the published executables

`git merge --no-edit --no-ff origin/core/noise-draws` (9dfa9eadd, holding core/union-v13 = core-v0.12 +
tracks-acf, defects, kick-order2, kick-family, tt2-ensemble) into core/nrpic: 7644b0ed3. Add/add conflicts in
`RELEASE-v0.13.md`, `interfaces/kick_second_order.md`, `interfaces/noise_draws.md`: core/nrpic's versions kept;
`DISK.md` merged without conflict. `git diff 9dfa9eadd 7644b0ed3 -- athenak/src python scripts problems` is
empty [VERIFIED]; `HEAD:athenak/src` = 08f070fa, the tree of the published scouting executables and of the
trial builds. Published `scratch/core/exe/core_nrpic_v13/` (COMMIT, SHA256SUMS of 38 files, READY, examples
per branch):

| executable | from | sha256 | tested |
|---|---|---|---|
| athena_cpu | `core_noise-draws/athena_cpu` (wt/core-s3/.work/build_cpu_nd) | ce4ca72f... | 75/75 regression (core-20261202-213914-6f3f4cc), CT1, CT2, CT5 (core-20261203-032038-4260563), Y0 (core-20261203-035235-bc6f28b) |
| athena_gpu | `core_noise-draws/athena_gpu` (wt/core-s3/.work/build_gpu_nd) | 4fb54199... | card check q0171 (job 6128) |
| athena_cpu_omp | `trial_v013/.work/build_cpu_omp_v13rc` | 19cf82d5... | run in no test |
| athena_cpu_mpi | `trial_v013/.work/build_cpu_mpi_v13rc` | 4761e41b... | MPI smoke test CT3 |

## 4. Tests of the released tree (all on the processors unless said)

| test | run | outcome |
|---|---|---|
| byte regression, 75 items, union build against `.work/build_cpu_v12` | core-20261202-203127-5ed136f | 75 of 75 identical (decision 0080 item 1) |
| byte regression, 75 items, `core_noise-draws/athena_cpu` against `.work/build_cpu_v12` | core-20261202-213914-6f3f4cc | 75 of 75 identical |
| each branch's example deck against that branch's published executable | core-20261202-203149-fe00c42, -203759-1ed70e6, -214904-ee33bb5, -214907-78ca5e3 | bytes of each branch |
| CT1 scalar-field regression | core-20261203-032038-4260563 | 180 of 180 files identical to core-v0.12 |
| CT2 restart test | same | ALL OK |
| CT3 MPI smoke test | same | one rank = serial byte for byte; two ranks = one rank (0.0) |
| CT4 chain tests | same | 29 and 70 checks, TEST PASS |
| CT5 Python twins (sf_kick2, table twin, second draw) | same and core-20261203-033324-13ae0f8 | all held; second draw chi^2 per number 0.87 |
| U1 sf_tt2, U2 sf_tt2_mean on core/nrpic | core-20261203-030814-ab5ad9f, -030824-e30b069 | 30/30, 56/56 |
| five card checks | section 1 | clauses failed as written, all restated parts hold (section 2) |
| Y0: the candidate's contracting build writes the processor twins of q0156, q0167 | core-20261203-035235-bc6f28b | identical (138 files) |

## 5. Entered at release (decision 0073 item 3; task item 5)

The Oppenheimer-Snyder collapse with the record of the mass: ONE card job at priority 2, queue entry **q0173**
(label core-os-mass), released card executable, deck `analysis/release_v13/os_mass.athinput` (= os_amr +
`adm_mass_*`, spheres r = 25, 50, 100: the mesh ends at 155 M, so r = 200 does not fit), list
`analysis/release_v13/os_mass.list` (C2 member n26 to t = 60 M), 0.4 card-hours asked. Prediction OS-M in the
journal (batch 73); processor smoke test core-20261203-035647-007c136 (record of cycle 0: M_psi = 1 + 9e-8 on
all three spheres). Pending when this file was written.

## 6. Not done in this release

The contraction-off build is a yardstick, not a release executable (not published). The card build of the
merged tree is the scouting card build of core/noise-draws (same athenak/src tree); no new card check of the
merged tree (decision 0083 did not ask for one). The rule of decision 0083 item 5 (two yardsticks prepared
before every card run) applies to card checks from now on. What the options leave untested: READY section 3
and CHANGELOG section core-v0.13 ("Not done").
