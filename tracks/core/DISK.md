# Disk of core under `scratch/core/` (batch 73, 2026-12-02 evening; earlier readings below)

Nothing is deleted by core; every deletion waits for the user's word (decision 0071 item 2).

## Batch 75 (release session of core-v0.14, 2026-12-04; sizes by `du -sh` at 05:25 PST)

`/data`: 3.6 TB free (97 per cent used). This session wrote about 20 GB under `scratch/core/` (more than 10 GB, so
listed) and 6.2 GB of builds in `wt/core/.work/` (untracked). Nothing deleted.

| What | Size |
|---|---:|
| R1 byte regression core-20261204-115541-61a0cc9 (75 items, v13 and v14 sides) | 7.5 GB |
| Delta reference set `delta_ref/core-20261204-130354-7ffe92b` (default 3.8, nofma 3.8, inputs 0.004) | 7.5 GB |
| release tests core-20261204-120457-48946e9 (R2, R3; stopped R4) and core-20261204-121624-19135a5 (R4) | 2.6 GB, 1.7 GB |
| published `exe/core_nrpic_v14/` | 1.1 GB |
| builds `wt/core/.work/build_{cpu,cpu_nofma,cpu_mpi,cpu_omp,gpu_mpi}_v14rc` | 6.2 GB |

Keep: the reference set (the user takes `default/` and `inputs/` to Delta; `SHA256SUMS.reference` in
`analysis/delta_ref/`). Could go after the tag (the user's word first): R1's base side (3.8 GB, the bytes of core-v0.13
regenerable from `.work/build_cpu_v13`), the stopped run's `r4_ranks/` part (0.2 GB).

## Batch 73 (second release session; registered reading core-20261203-035705-35ad863)

Reading: `analysis/release_v13/disk_b72.py` again (one `ionice -c3 nice -n 19 du -x --max-depth=1` over
`scratch/core/`, restart files of the chain directories); `fig_disk_b72.png` of the run looked at: the same
largest entries as in batch 72 (`tmp/` 61.5 GB first, the runs of 11-15 to 11-19 and the chain restart series).
`/data`: 4.0 TB free (97 per cent used) at 20:25 PST (`df -h`).

| What | Size |
|---|---:|
| all of `scratch/core/` (2066 entries; read at 19:57 PST) | 2.342 TB (2.339 TB at batch 72) |
| restart files of the 35 chain directories; thinning to first and last would free | 0.343 TB; 0.303 TB (unchanged) |
| written by this session: contraction-off build `tmp/trial_v013/.work/build_cpu_nofma_v13rc` | 1.2 GB |
| yardstick members core-20261203-035226-e541001 (13 runs) and Y0 members -035235-bc6f28b | 1.4 GB, 0.35 GB |
| OS smoke test core-20261203-035647-007c136 (one restart file at t = 0) | 1.4 GB |
| published `exe/core_nrpic_v13/` (four executables, examples) | 1.0 GB |
| the card run q0173 (OS with the mass record) will write restart files at t = 0, 20, 40, 60 | about 6 GB |

Nothing deleted. Superseded by the release (could go, the user's word first): the scouting executable
directories `exe/core_kick-order2b/`, `core_kick-family/`, `core_tracks-acf/`, `core_defects/`, `core_noise-draws/`
(their executables are in `core_nrpic_v13/` or are builds of a sub-tree of it; 0.4 to 0.5 GB each; the examples
were copied). The batch-72 thinning list below stands as written.

## Batch 72 (release session; registered reading core-20261203-032606-727b415)

Reading: `analysis/release_v13/disk_b72.py` (one `ionice -c3 nice -n 19 du -x --max-depth=1` over
`scratch/core/`, the restart files of every directory with a `chain/` subdirectory, the runs since batch
60's reading with their purposes); `fig_disk_b72.png` looked at: the thirty largest entries are `tmp/`,
runs of 2026-11-15 to 11-19 and the restart series of the chains of 11-21 to 11-26; no run of the last day
among them. `/data`: 4.0 TB free (97 per cent used) at 19:30 PST (`df -h`), 1.4 TB less than batch 60's 5.4.

| What | Size |
|---|---:|
| all of `scratch/core/` (2061 entries) | 2.339 TB (2.25 TB at batch 60) |
| written since batch 60's reading (160 run directories) | 81.7 GB |
| of which six byte regressions of the branches, the union and noise-draws (7.6 to 7.9 GB each) | 46.1 GB |
| restart files of the 35 directories with a chain | 0.343 TB |
| freed by thinning every chain to its first and last restart file | 0.303 TB (the 17 ended DONE chains alone: 0.276 TB) |
| `tmp/` (largest single entry; holds the trial clones `trial_v013` 2.7 GB and `trial_v012` 3.7 GB) | 60.4 GB |

Thinning of ended chains (unchanged since batch 60; none of core's chains ran since): keep the first and
the last restart file of each, `rst/st.00000.rst` and the last `rst/st.000NN.rst`; the names per chain are
in `disk_b72.json` of the reading (`chains[].keep`). Largest: core-20261125-180320-3dad12c (DONE, 31 files;
a thinning frees 32.2 GB), the FAILED core-20261124-130310-597d9ca (21 files, frees
21.1 GB), and the twelve DONE chains of 2026-11-21 and 11-23 (16 files each, frees 15.5 GB each). No chain
of core is running; no new chain was entered.

Superseded NOW (could go, the user's word first): `core-20261202-112132-473b42e` (7.6 GB, tracks-acf RG,
replaced by RG2 121135 on the published build, as its session wrote); the unregistered smoke runs
`tmp/kf_smoke` (0.18 GB); slot 6's build trees of core/deposit-restart (`wt/core-s6/.work/build_{cpu,omp,gpu}_dr*`,
3.6 GB, not under scratch).
Superseded when release core-v0.13 (or its ruling) has its own regression: the regressions of the branches
`core-20261202-164054-2a7f21b` (defects), `-121135-156e029` (tracks-acf RG2), `-143746-4c5ce3a`
(kick-family R1), `-092303-b6d2e0d` (kick-order2 R1), `-203127-5ed136f` (union U1) and
`-213914-6f3f4cc` (noise-draws: the candidate's 75/75; keep it while the release is held).
KEEP until the ruling (they are what a restated clause would be judged against): the processor bases and
rounding realisations of the five card checks, q0156 `core-20261202-092323-2023478`,
`-090410-9302835`, `-093249-a65b0c2`; q0163 `-115215-6906bf3`, `-113643-d613eaa`; q0167
`-143755-7f102e0`, `-145912-f78b2e5`; q0168 `-164505-459c4c1`; q0171 `-214547-30ca8ce`; the five card runs
(0.72, 1.76, 0.82, 0.13, 0.23 GB) and their judge runs; this session's yardstick run
`core-20261203-031118-69b2ad0` (1.2 GB) and candidate tests `core-20261203-032038-4260563` (2.0 GB); the
candidate clone `tmp/trial_v013` with its threaded and MPI builds (until a release publishes them).

The sections of the slot sessions since batch 60 follow, folded in as their sessions wrote them (the files
`DISK-tt2-ensemble.md`, and on the slot branches `DISK-kick-family.md` and `disk/DISK-tracks-acf.md`, stay as
written).

## Slot sections folded in (batch 72)

### Disk of the source item kick-family (core, batch 64, 2026-12-02)

Reading: `ionice -c3 nice du -sk`, registered run core-20261202-154819-aa4a83f (its
`du.txt`; directories of other sessions that the pattern caught are left out here).
Nothing was deleted. This file covers this session only; core's `tracks/core/DISK.md` is
the lead's.

| GB | directory under `scratch/core/` | what | state |
|---|---|---|---|
| 7.83 | `core-20261202-143746-4c5ce3a` | byte regression, 75 items, both executables | reproducible in 8 min on 2 cores; superseded by the next regression of the candidate |
| 3.73 | `core-20261202-143755-7f102e0` | member tests: 35 cases at 32^3 (pairs, scalar pairs with a dump at every cycle, tensor pairs, restart, eight MeshBlocks) | read by -145435-eda3476 and -145549-d16bdbc; the processor side of the card check q0167 needs B_<m>_P, B_<m>_M, N_P, N_M of it: KEEP until q0167 is judged |
| 1.37 | `core-20261202-145912-f78b2e5` | rounding realisations of the card check (12 cases) | KEEP until q0167 is judged |
| 0.65 | `core-20261202-145049-17903c3` | delta-N members, list A (14 members, 5 dumps each, no restart files) | read by -154003-54cead8; keep while Track E checks the bracket |
| 0.39 | `exe/core_kick-family` | executables, READY, examples | keep |
| 0.18 | `core-20261202-145428-82d4173` | delta-N members, list B (4 members) | as list A |
| 0.18 | `tmp/kf_smoke` | unregistered smoke runs of the four members (no number used) | superseded |
| 0.08 | `core-20261202-145707-d49ebac` | U1b (a quarter of the step) | superseded once read (done) |
| 0.02 | the other ten run directories of this item | readings, prediction, example deck, card reader test, this reading | small |
| 0.003 | `tmp/E_snapshot_0069a815a` | `git archive` of Track E's reader modules at 0069a815a | needed to rerun `kf_dn_read.py` |

In the worktree (not in git): `.work/build_cpu_kf` 1.16 GB, `.work/build_gpu_kf` 0.31 GB.
Total written by this item: about 14.4 GB under `scratch/core/`, 1.5 GB of build trees.
No chain, no restart-file series (the only restart files are two per restart test, 0.06 GB).
The card entry q0167 will write about 0.55 GB (six labels, 13 dumps of 7.1 MB each).

### Disk of the package tracks-acf (core, batch 62, 2026-12-02)

Reading: run core-20261202-121725-c06b38c (`du -sk` at low priority through `analysis/tracks_acf/acf_disk.sh`); sizes in GB, largest first.
Nothing was deleted. No chain belongs to this package, so there are no restart files to thin.

| GB | directory | what it is, and whether it is superseded |
|---|---|---|
| 7.47 | `/data/haiyangw/nrpic/scratch/core/core-20261202-121135-156e029` | byte regression RG2 on the published build: keep until the branch is merged or dropped |
| 7.47 | `/data/haiyangw/nrpic/scratch/core/core-20261202-112132-473b42e` | byte regression RG (two runs of 75 items): superseded by RG2 once the lead has judged the branch |
| 2.25 | `/data/haiyangw/nrpic/scratch/core/core-20261202-112116-314c2c7` | second test run (S, R, K, A, W, B, C): evidence of the interface texts; keep |
| 2.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-113643-d613eaa` | third test run (R, W, C, B and the rounding realisations the card check is judged against); keep; its R_A restart file is copied into the examples |
| 1.61 | `/data/haiyangw/nrpic/scratch/core/core-20261202-115215-6906bf3` | processor twins of the card list; keep until q0163 is judged |
| 1.26 | `.work/build_omp_acf` | threaded build (one test); can go |
| 1.22 | `.work/build_omp_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 1.09 | `.work/build_cpu_acf` | build directory of the published processor executable |
| 1.06 | `.work/build_cpu_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 1.05 | `.work/build_cpu_dr2` | previous occupant of the slot (branch core/deposit-restart, merged in core-v0.10): superseded |
| 0.56 | `/data/haiyangw/nrpic/scratch/core/exe/core_tracks-acf` | published executables and examples; keep |
| 0.33 | `/data/haiyangw/nrpic/scratch/core/core-20261202-111428-44b5130` | first test run (B, W, U); keep (group U is only here) |
| 0.29 | `.work/build_gpu_acf` | build directory of the published card executable |
| 0.27 | `.work/build_gpu_dr` | previous occupant of the slot (core/deposit-restart, merged): superseded |
| 0.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-110235-bc21433` | model run M; keep |
| 0.00 | `/data/haiyangw/nrpic/scratch/core/core-20261202-110214-b596d2a` | failed first attempt of the model (my script); superseded |

Total 27.9 GB; named as superseded or dispensable 12.3 GB (nothing removed by this session).

### Disk of the source item tt2-ensemble (core, batch 67, 2026-12-02)

A file of its own, so that the lead's `tracks/core/DISK.md` on `core/nrpic` merges without
a conflict; to be folded into it by the lead. Reading: registered run
core-20261202-190547-07a62b0 (`ionice -c3 nice du -sb` of the 22 run directories of this
item under `scratch/core/`, `analysis/tt2_ensemble/disk.py`). Nothing was deleted.

| Run directory | Size | What | Superseded? |
|---|---|---|---|
| core-20261202-181603-e396f23 | 1.421 GB | 26 members of R2 (32 cells, 13 lean dumps each, sign pairs of seven seeds) | no: the members of R2; the readings 733d3a0, 9cbd5ff and the momentum test 8a0d5fc read them |
| core-20261202-182933-cf58ab3 | 0.130 GB | pair responses of the slow-roll deck (97698 pairs, 10 variants, 4 cycles) | no: read by R2, the cost run, the anisotropy run, the gauge figure |
| core-20261202-182936-79358bb | 0.130 GB | the same, inflection deck | no |
| core-20261202-184025-dd3007a | 0.100 GB | F6 sign pair at scale 1 (6 dumps a member, 2 restart files a member) | no |
| core-20261202-185330-0c06855 | 0.100 GB | F6 sign pair at scale 0.1 | no |
| the 17 others | below 1 MB each | JSON files, figures, logs | core-20261202-185801-635c3d3 failed on an import path and holds a log only; core-20261202-183430-99120bb is repeated by -190456-a3aea35 |

Total 1.883 GB (three later runs, core-20261202-190817-6e12701, -191356-f02e7a8,
-191358-cb9eadb, hold JSON files and logs only, below 1 MB). No chain, no card run. Restart files: four in each F6 pair (the deck's
`<output1>`, start and end of each member; 8 files, 0.03 GB together): none is needed
again, a thinning would free 0.03 GB. Temporary files: `scratch/core/tmp/tt2ens/` (0.5
MB: copies of Track E's specification, deck and mode file read through git, trial
output of the unit tests).
What a later session needs to keep to redo the analysis without rerunning AthenaK: the
dumps of e396f23 and of the predecessor's core-20261202-125400-767e4c2 and
core-20261202-133553-c6c7361 (the members of seeds 20261115 and 20261202), and the two
`.npz` files of cf58ab3 and 79358bb.

### Batch 65, session "defects" (slot `wt/core-s8`, branch `core/defects`; reading core-20261202-170817-6e62827)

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

### Batch 69, session "union v13 and noise draws" (slot `wt/core-s3`; reading core-20261202-214957-efc1765)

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

## Batch 60 reading (kept)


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

## Batch 74, source session sf-mpi (branch core/sf-mpi; registered reading core-20261203-231238-513ee34)

Reading: `analysis/release_v13/disk_b72.py` once more at 15:12 PST (one `ionice -c3 nice -n 19 du`),
`fig_disk_b72.png` looked at: the same largest entries as in batch 73 (`tmp/` 61.6 GB first, the runs of 11-15
to 11-19, the chain series). All of `scratch/core/`: 2.360 TB in 2074 entries. `/data`: 3.7 TB free (97 per cent
used, `df -h` at 15:23 PST).

| Written by this session | Size |
|---|---:|
| byte regression core-20261203-223317-3f320f0 (twelve set-ups, both builds) | 7.5 GB |
| scalar-field regression core-20261203-223927-ed7488c | 1.7 GB |
| tests on several ranks: -225806-d937d0b, -231011-a506b19, core-20261204-003028-84f2121, -010707-12b191e, -004225-b52fb4d | 1.0, 3.0, 0.47, 0.08, 0.0003 GB |
| published `exe/core_sf-mpi/` (four executables, examples) | 0.8 GB |
| builds in the worktree `wt/core-s1/.work/` (five of this session beside the older ones of the slot) | 7.8 GB in all |
| card entry q0176 will write six runs of 32 cells with three dumps each | below 0.1 GB |

Nothing deleted. Superseded once the branch is merged or dropped (the user's word first): the two regression
directories (their verdicts are in the journal), the contraction-off build `wt/core-s1/.work/build_cpu_nofma_sfmpi`.
No chain was run; no restart series exists.

## Batch 77, source session vacuum-slice (branch core/vacuum-slice, worktree wt/core-s2)

Read with one `du -s` at 09:18 PST on 2026-12-05 (not a registered run: sizes of this session's own
directories only). `/data`: 3.3 TB free (97 per cent used, `df -h` at the same time).

| Written by this session | Size |
|---|---:|
| byte regression core-20261205-165614-2085a7a (twelve set-ups, both builds) | 7.6 GB |
| the same on the build before the last source change, stopped: core-20261205-165236-d16c325 | 4.3 GB |
| members of T2 to T4, core-20261205-163835-a3403ea (32 members; the two 128-cell dumps are 0.7 GB of it) | 5.1 GB |
| scalar-field regression core-20261205-170937-d0221ec, and its failed first start -170628-c64c4eb | 1.7, 0.19 GB |
| cause test core-20261205-161446-db7e198; card twins -171214-23fd27e; restart tests -170738-3312c1e, -170633-633539b | 0.55, 0.49, 0.15, 0.05 GB |
| five readings (-163438, -165058, -165118, -171616, -171656) | below 0.01 GB |
| published `exe/core_vacuum-slice/` (two executables, examples) and debug passes `tmp/vs_*` | 0.4, 0.4 GB |
| builds in the worktree `wt/core-s2/.work/build_{cpu,gpu}_vs`, `build_cpu_vs_off` | 2.6 GB |
| card entry q0184 will write five runs of 32 cells with two dumps each | below 0.2 GB |

20.2 GB of runs in all: twice what I had said in the purposes of the entries (I had not counted the two
regressions at their 7.6 and 4.3 GB). Nothing deleted. Superseded once the branch is merged or dropped (the
user's word first): the stopped regression -165236-d16c325 (a build that is not the published one), the failed
starts -170628-c64c4eb and -170633-633539b, the debug passes `tmp/vs_*`, the contraction-off build after the
card check is judged. No chain was run; no restart series exists.
