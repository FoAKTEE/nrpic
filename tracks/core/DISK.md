# Disk of core under `scratch/core/` (batch 60, 2026-12-02; batch spec 60, decisions 0064 item 7, 0069 item 6)

Nothing is deleted by core; every deletion waits for the user's word (decision 0071 item 2).
Registered reading core-20261202-101210-ce3d847 (`analysis/b60/disk_b60.py`: one `ionice -c3 nice
-n 19 du -x --max-depth=1` over `scratch/core/`, the restart files of every directory with a
`chain/` subdirectory, the runs since batch 52's listing with their branch from the manifests on
`core/nrpic` and the slot branch `core/kick-order2`; figure `fig_disk_b60.png` looked at: the
thirty largest entries, no run of the last day among them). `/data` had 5.4 TB free (95 per cent
used) at 10:15Z.

## Totals (batch 60)

| What | Size |
|---|---:|
| all of `scratch/core/` (1901 entries) | 2.25 TB (2.08 TB at batch 52) |
| written since batch 52's listing (2026-12-01 21:13Z): 105 run directories | 66.2 GB |
| of which by this lead's runs (`core/nrpic` only) | 15.7 GB |
| of which by slot 7 (`core/kick-order2`, `core/kick-order2b`: runs registered on that branch only) | 29.3 GB |
| of which runs on both branches (merged release work of batches 52 to 58) | 21.3 GB |
| restart files in the 35 directories with a chain | 0.343 TB |
| freed by thinning every chain to its first and last restart file | 0.303 TB (ended DONE chains alone: 0.276 TB) |
| `tmp/` (largest single entry) | 57.5 GB |

Slot 8 (`core/tt-second-order`) has registered no run yet (no manifests on its branch).

## Superseded since batch 52 (could go, the user's word first)

The byte regressions whose verdict is now in a release file or a branch journal, 7.6 GB each
(both executables' outputs of the 75 items): V12 core-20261202-091951-b9ae5d5 (this batch; line in
`RELEASE-v0.12.md`), R12 core-20261201-211748-585fb5d and R12m core-20261202-071342-dd86d31
(release core-v0.12 final), and slot 7's Q0 core-20261202-063803-6da0635, Q0 final
-065741-454610c and R1 -092303-b6d2e0d (verdicts in `JOURNAL-kick-order2.md` on its branch; slot 7
decides when its release is made): 45.9 GB together. Also superseded: T12
core-20261201-212314-caf3ac2 (1.7 GB, scalar-field regression of the trial merge, R12m and B12m
repeated it on the merged tree). Keep: P-h7 core-20261202-092550-28f41f3 (4.5 GB; the restart
file `rst/` is not needed, the history is the evidence), FQ core-20261202-100149-059158f (3.2 GB;
the evidence of the answer to Track C, its `rst/` subdirectories not needed), MF-SC
core-20261202-093236-9b5bec9 (0.36 GB), the card check of release core-v0.12
core-20261202-042915-2bbc068 (1.45 GB).

## Thinning of ended chains (first, last and named restart files kept)

No plan of core names an intermediate restart file: the row-4 fates and the C2 readings read the
histories, horizon summaries and logs, not restart files [VERIFIED by reading
`verify/row4/row4_fate.py` (opens `st.nrpic.hst`) and `analysis/c2_os/c2_read.py` (the horizon
summary and `athena.log`)]. So the files to keep are the first
and the last of each run. Directories with at least 1 GB to free:

| Directory | chain/STATUS | restart files | size GB | thinning frees GB | keep |
|---|---|---:|---:|---:|---|
| core-20261125-180320-3dad12c | DONE | 31 | 34.4 | 32.2 | st.00000.rst, st.00030.rst |
| core-20261124-130310-597d9ca | FAILED | 21 | 23.3 | 21.1 | st.00000.rst, st.00020.rst |
| core-20261123-020458-dfc38d7 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261123-020454-8fec6b2 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261123-020450-7e42037 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204232-f74c942 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204230-3bcb118 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204234-d010783 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261123-020500-9b192cd | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261123-020456-884f550 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261123-020452-e635a8e | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204235-0b25077 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204237-ae00ca2 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261121-204239-2be5ac2 | DONE | 16 | 17.8 | 15.5 | st.00000.rst, st.00015.rst |
| core-20261125-225600-d2db1ed | DONE | 15 | 16.6 | 14.4 | st.00016.rst, st.00030.rst |
| core-20261126-110234-a72e07c | DONE | 15 | 16.6 | 14.4 | st.00016.rst, st.00030.rst |
| core-20261125-080049-dcc9ea1 | DONE | 15 | 16.6 | 14.4 | st.00016.rst, st.00030.rst |
| core-20261126-021633-50968b9 | DONE | 15 | 16.6 | 14.4 | st.00016.rst, st.00030.rst |
| core-20261125-131225-9591922 | - | 84 | 1.3 | 1.3 | rso.00000.rst, rso.00006.rst |

Below 1 GB each (16 directories, mostly the fake-Slurm chain tests of
`scripts/tests/`, 82 tiny restart files each): 3.9 GB
together. The FAILED row-4 member core-20261124-130310-597d9ca stays whole until orch says whether
its failure needs the files (it is named in the journal as the evidence of a failure).

## Not changed since batch 52

The classes and the largest candidates of batch 52 below stand; the open class (1.38 TB) is
still not judged here.

---

# Earlier reading: batch 52 (2026-12-01; decision 0063 item 5)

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

## Batch 64 (2026-12-02 ~14:50Z, session core-lead-64)

Registered low-priority reading (ionice -c3 nice du; run core-20261202-144801-c9bf07f, `du_b64.txt` in its output):
this session's run directories are each below 0.3 GB (largest: the two FD-9 runs, 0.29 GB each); the
no-contraction build `scratch/core/build_b64_nofma` is 1.1 GB and is superseded once NEXT_SOURCE item 16 is
released (keep it until then: it is the reference build of FD-5). Two directories of other core sessions
started at 14:37Z (core-20261202-143746-4c5ce3a, 7.8 GB; -143755-7f102e0, 3.3 GB) are not this session's.
No chain of this session; nothing to thin; nothing deleted.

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

## Batch 69, session "union v13 and noise draws" (slot `wt/core-s3`; reading core-20261202-214957-efc1765)

Largest first (MB, `ionice -c3 nice du -sm`; 23.7 GB in all, `du_b69.txt` in the run):
`core-20261202-203127-5ed136f` 7649 (byte regression of the union) and
`core-20261202-213914-6f3f4cc` 7649 (the same of core/noise-draws): both superseded as soon as
the release's own regression exists, could go then; `core-20261202-203759-1ed70e6` 1878 (the
tracks-acf example deck with two executables: could go with them); `core-20261202-205648-1e10d29`
1158 (eight seeds, SR32 and US32: its members `absent` are the one-draw half of the momentum
test, KEEP until Track E has its own pairs; its members `independent` are the failed set of
journal entry 5, about half the size, superseded: could go) and `core-20261202-211139-b5c14a8`
579 (the two-draw half: KEEP likewise); `exe/core_noise-draws` 384 (KEEP: published);
`core-20261202-214547-30ca8ce` 332 (processor twins of card entry q0171: KEEP until it is
judged); `core-20261202-212415-3b6b9fd` 322 and `core-20261202-212411-b517f05` 265 (sixteen
seeds; kick option and two fields: the readings hold the numbers, the dumps could go); the
rest below 160 each. In the worktree: `.work/build_cpu_union` 1123 (the union's only build:
keep until the release session builds its own), `.work/build_cpu_nd` 1143 and
`.work/build_gpu_nd` 285 (published copies exist: could go). `core-20261202-203011-ff947da`
(107, in the listing by its name) is another core session's run. No chain, no restart file to
thin. Nothing was deleted.
