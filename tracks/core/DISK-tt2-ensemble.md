# Disk of the source item tt2-ensemble (core, batch 67, 2026-12-02)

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
