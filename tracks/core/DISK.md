# Disk of core under `scratch/core/` (batch 52, 2026-12-01; decision 0063 item 5)

Nothing is deleted by core. This file names which directories are superseded and could
go, with their sizes, for the user's decision. Sizes: `du -s --block-size=1M` of every
entry of `scratch/core/` taken 21:13Z (`scratch/core/tmp/du_b52.txt`); classes by the
registered reading core-20261201-212027-1e81905 (`analysis/b52/disk_list.py`, from the run
manifests on every core branch; figure `fig_disk.png` looked at). `/data` had 6.5 TB free
at 21:22Z.

## Totals

| Class | Directories | Size | Can go? |
|---|---:|---:|---|
| regression: byte regressions (`regress_v04.py`, `t_regress.py`, `rerun_compare.py`, MPI smoke, restart test) whose verdict is in a release file | 66 | 269 GB | yes: each holds the outputs of two executables run on the same decks; the verdict, the table and the checksums are in the release files and in the manifests |
| merged-test: scouting runs registered on a branch session's branch (not core/nrpic) that is merged into core/nrpic, and not cited in `tracks/core/stage/` or `tracks/core/note/` | 341 | 291 GB | yes: test outputs of merged branches; their verdicts are in the branch journals, the release files and the interface texts |
| failed: manifest status failed or stopped | 129 | 131 GB | after a look: most are cut card runs repeated later; some are evidence of a failure named in a journal (for example the ladder row-4 member core-20261124-130310-597d9ca, 21.9 GB) |
| open: runs of core/nrpic's lead (gate G2 evidence, ladder rows 2 and 4, C2 runs), runs cited in stage/ or note/, manifests without a branch field (waves 1 and 2), unmerged branches (`core/multi-field`, `core/multi-puncture`), this batch, and `tmp/` | 1261 | 1.38 TB | not by this listing; see the two items below |
| exe: published executables | 1 (34 inside) | 18.6 GB | no (old published executables stay) |
| **all of `scratch/core/`** | 1798 | **2.08 TB** | |

The row for each candidate directory (size, class, branch, purpose): `disk/candidates_b52.tsv`
(536 rows: regression, merged-test, failed).

## Largest candidates (could go)

| Size | Directory | Class | What it was |
|---:|---|---|---|
| 37.9 GB | core-20261119-150317-a1e8ee7 | merged-test | core/scalar-3, U card: inflection case to t = 10.5 at N = 64 and 128 |
| 29.9 GB | core-20261121-125455-bf583c8 | merged-test | core/clump-table, clump2 TF: moving cluster v = 0.3, 50 M |
| 28.2 GB | core-20261119-155057-57325bc | failed | core/build-openmp, omp P2-P5, P9-P11 threaded runs |
| 16.7 GB | core-20261119-160021-b153852 | merged-test | core/clump-table, clump2 G: card inputs started on a processor |
| 15.6 GB | core-20261119-145433-8c4083d | merged-test | core/clump-table, clump2 TC |
| 11.7 GB | core-20261121-130253-260f4e3 | merged-test | core/clump-table, clump2 M1, R5 processor build of the merged source |
| 11.1 GB | core-20261120-220756-0eaaf74 | merged-test | core/build-openmp, omp P14 strong scaling |
| 9.8 GB | core-20261119-155219-32602d2 | merged-test | core/clump-table, clump2 TE |
| 7.5 GB each | 36 directories of `regress_v04.py` (R7 to R11, V8 to V11, branch regressions) | regression | e.g. core-20261201-123540-b455ed1 (V10), core-20261201-210758-b673c5a (V11, this batch), core-20261201-202347-756f17e (R11) |

By branch, the merged-test class: core/clump-table 88.3 GB (17 directories), core/scalar-3
40.6 GB (37), core/build-openmp 29.6 GB (10), core/id-solver-2 24.8 GB (26), core/newton-2
17.3 GB (53), core/z4c-faces 16.6 GB (27), core/deposit-restart 11.9 GB (13),
core/clump-curvature 11.5 GB (7), the rest 54 GB.

## `scratch/core/tmp/` (52 GB)

Temporary files of branch sessions whose branches are merged; all could go except
`tmp/trial_v012` (1.3 GB: the trial merge of `core/multi-field` and its processor build,
kept until candidate core-v0.12 is judged) and `tmp/du_b52.txt` (the listing above):
`tmp/rng` 17.2 GB, `tmp/clump2` 12.2 GB, `tmp/cosmo-amr-t10dbg` 5.3 GB, `tmp/idsolve2` 4.2 GB,
`tmp/stage-verify` 1.9 GB, `tmp/bfix` 1.8 GB, `tmp/deposit-restart` 1.3 GB, `tmp/gmerge`
1.0 GB, and smaller ones (idsolve, omp, coll2, rf_smoke, sl_exe, cosmo-amr-parse, mpi_dbg,
sf, cosmo-amr-build, mf, n2dbg, faces_bisect, mpi2, mpi, oblate_try, dfix: 7.8 GB together).

## This batch (52)

Written: V11 core-20261201-210758-b673c5a 7.5 GB (superseded once its line is in
`RELEASE-v0.11.md`: done); R12 core-20261201-211748-585fb5d about 7.5 GB (keep until
core-v0.12 is judged, then superseded); deposit-step runs core-20261201-211734-fc546cb and
its TSC companion (tab files, under 10 MB; keep: the evidence of the answer to Track A);
the two failed deposit-step attempts core-20261201-211353-129d57d and
core-20261201-211439-dd47e3b (a few kB, superseded); K3P core-20261201-211817-9a99a7d
(about 50 MB, keep until q0145 is judged); disk readings (under 1 MB). No chain was
entered; no card time was used.

## Not judged here

The open class holds 1.38 TB. Its largest members are wave-1 and wave-2 card runs cited
in core's gate package (ladder rows 2 to 4: 20 to 48 GB each) and the row-4 bisection
chains on core/nrpic (16.7 GB each). Whether a cited run's full outputs must stay, or only
the files its reading used, is a question for the orchestrator and the user (a reading
script that names the files it reads would let the rest go); core does not decide it.

## Batch 65, session "defects" (slot `wt/core-s8`, branch `core/defects`; reading core-20261202-170817-6e62827)

Largest first (MB, `ionice -c3 nice du -sm`): `core-20261202-164054-2a7f21b` 7864 (byte regression
of the branch: 75 items and the decks of `problems/scalar`, both executables; superseded as soon as
the lead's regression of the merged candidate exists: could go then); `core-20261202-163358-96eabec`
805 (items A and B, dumps of the 32-cell flat decks; the histories are what the journal reads: the
dumps could go); `exe/core_defects` 378 (keep: published); `core-20261202-164050-624d354` 320 (FD-9
on the new build and J0); `core-20261202-164505-459c4c1` 20 (processor twin of card entry q0168:
KEEP until q0168 is judged); eight readings and tests of 1 MB each. In the worktree: `.work/
build_cpu_defects` 1107 and `.work/build_gpu_defects` 281 (needed until the lead builds the merged
candidate); the older `.work/build_cpu_fin`, `build_cpu_mf`, `build_gpu_mf` of earlier sessions of
this slot were not measured. No chain, no restart file to thin. Nothing was deleted.
