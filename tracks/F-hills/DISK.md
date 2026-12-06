# Disk of F-hills under `scratch/F-hills/` (batch 56, 2026-12-01; decisions 0063 item 5, 0064 item 7)

Nothing is deleted by this owner. This file names what could go, with sizes, for the user's
decision (decision 0064 item 7: a deletion happens only on the user's word, by the literal paths of
a list). Sizes: registered reading F-20261202-053707-be52f71 (`stage/review_wave3/b56_disk.py`:
`ionice -c3 nice -n 19 du -s --block-size=1M` of every entry of `scratch/F-hills/`, run manifests,
restart files counted per run, the restart files named by a record of this owner found by a scan
of every text file under `tracks/F-hills/`); table `b56_disk.tsv` and figure `fig_b56_disk.png`
(looked at) in that run's directory. Units: GiB = 2^30 bytes (the orchestrator's 796 and 608 GB
are these GiB: du gives 814940 and 622498 MiB). Taken 21:37-21:41 PST, while q0129 still writes.

## Totals

| | entries | size |
|---|---:|---:|
| all of `scratch/F-hills/` | 300 | 2475 GiB (2.42 TiB) |
| restart files (`rst/hills.NNNNN.rst`), all runs | 11 runs | 2304 GiB (2.25 TiB), 93 per cent |
| of these: intermediate restart files of chains that have ENDED (not first, not last, not named) | 10 runs | **1951 GiB (1.90 TiB)** |
| restart files of q0129, still running (F-20261201-132855-a0e2e04) | 64 files to 105 M | 242.5 GiB, growing about 4 GB per 1.5 M to 140 M |
| failed runs (manifest status failed), all wave 1-3 | 30 | 14.7 GiB |
| `tmp/` | 1 | 3.7 GiB |

## The two largest directories (decision 0064 item 7 asked for these)

| run | what | size | restart files | intermediate (could go) | kept by a thinning |
|---|---|---:|---|---:|---|
| F-20261124-210400-902c650 (A2) | passage P1b at m/16, 61.8-200 M; G1 signed (0053) | 795.8 GiB | 157 files, 790.9 GiB, every 1 M | **765.1 GiB** | 00024 (61.8 M, first), 00078 (110 M: finder-grid check of 0057 item 3, F-20261201-124133-a982379), 00105 and 00166 (continuations in place, named in A2's manifest; 00166 also `stage/G1/OPEN.md` l. 22), 00180 (200 M, last; the 200-M finder-grid case still owed, G46-2): 5 files, 25.8 GiB |
| F-20261126-131751-89eaff8 (C2) | passage P1b at m/12, 20-200 M; G2 (m/12 now not admissible for the pair, JOURNAL batch 56) | 607.9 GiB | 138 files, 603.4 GiB, every 1.5 M | **590.6 GiB** | 00007 (21.5 M, first), 00072 (continuation in place, named in C2's manifest), 00144 (200 M, last; the 200-M finder-grid case still owed): 3 files, 12.8 GiB |

Restart files are 99.4 and 99.3 per cent of the two directories; the rest (trackers, finder files,
2D slices, history, chain logs) is about 5 GiB each and stays. Thinning both to the files named
above frees 1355.7 GiB (1.32 TiB).

## The other run directories with restart files (all chains ended unless said)

| run | what | size | intermediate (could go) | kept |
|---|---|---:|---:|---|
| F-20261201-132855-a0e2e04 (q0129, B12) | pair alone m/12, 21 -> 140 M, RUNNING | 242.6 GiB | none while it runs; at its end about 0.29 TiB of which all but first, last and any named would be intermediate | - |
| F-20261119-150017-b45ec5f (P1) | first passage, m/8, 0-280 M; G1 record (its pair merges by resolution) | 164.1 GiB | 154.8 GiB | 00000, 00056 |
| F-20261126-052133-10f9a5f (B2) | pair alone m/16, 107.85-140 M; the m/16 reference of P56 | 149.2 GiB | 141.9 GiB | 00035, 00073 |
| F-20261121-203144-b2cf16b (A) | passage P1b m/16, 0-61.8 M; G1 | 137.4 GiB | 122.7 GiB | 00000, 00023 (parent of A2) |
| F-20261121-203156-03efdd3 (B) | pair alone m/16, 23.3-107.85 M | 102.4 GiB | 94.9 GiB | 00008, 00034 (parent of B2) |
| F-20261121-203247-961801d (C) | passage P1b m/12, 0-20 M | 37.7 GiB | 26.5 GiB | 00000, 00006 (parent of C2) |
| F-20261121-130351-04074e1 (R16n) | pair alone m/16, 0-23.3 M; G1 | 30.9 GiB | 23.1 GiB | 00000, 00007 (parent of B) |
| F-20261121-153707-1eaa5d4 (R12) | pair alone m/12, 0-21 M; G1 | 27.6 GiB | 19.5 GiB | 00000, 00006 (parent of q0129) |
| F-20261121-130358-6cf186a (R8) | pair alone m/8, 0-21 M; G1 | 16.9 GiB | 11.4 GiB | 00000, 00005 |
| F-20261115-182223-17ca48a (E8) | one cycle on P1's data, verbose finders; G1 | 8.2 GiB | 0 (two files) | both |

Whether a cited run's full outputs must stay, or only the files its readers use, is for the
orchestrator and the user (as core's DISK.md says for its own runs); the readers of this owner read
trackers, finder files and histories, never an intermediate restart file, except the offline finder
checks, which read the files named above. The restart file a later continuation would need (for
example C2 or A2 continued past 200 M, or a gauge leg branching at 110 M from A2) is in the kept
set only where named; a branch at another time would need a file that a thinning removes.

## Superseded entries without restart files (could go after a look)

| run | what | size | why superseded |
|---|---|---:|---|
| F-20261115-173547-a02af7d | nr_first E2 (C0): Hamiltonian residual of the q = 4 data at t = 0 | 59.4 GiB | G1 record (signed); the 3D residual fields are large, the numbers are in the G1 ledger; could be reduced to its tables [JUDGEMENT] |
| F-20261128-183230-662ac2d | F42: finder on A2's restart files, one cycle each | 42.6 GiB | its verdict is in JOURNAL batch 42 and G2 PLAN 4.2; the 3D outputs of the final step are not read (later finder runs write 2D slices only, 6 MB per case) |
| F-20261115-173601-2fae2dc | nr_first E3, failed (single Bowen-York puncture at m/8) | 12.6 GiB | failed; repeated in wave 1 (E3 runs that completed) |
| F-20261115-173112-a9e18a3, -173930-deef41a, -173106-57c4b4c, -173543-29e87e8 | wave-1 E1, E2, E5 runs stopped or failed | 7.9 GiB together | stopped or failed; the completed runs of the same items are the record |
| the other 26 failed runs | readers and scripts of waves 1-3 | under 0.1 GiB together | failed; nothing large |

## Requests

- To the orchestrator (outbox `b56-disk-thinning-list`): the thinning of the ten ended chains to
  their first, last and named restart files would free 1.90 TiB; A2 and C2 alone 1.32 TiB. The
  literal path list is `b56_disk.tsv` (columns first, last, named) of run
  F-20261202-053707-be52f71; nothing is deleted before the user's word.
- New card runs of this owner write restart files every 5 M or more and keep the 1.5-M cadence only
  where a branch time is planned (q0129 writes every 1.5 M, about 4 GB each, as entered on
  2026-12-01 05:28 PST before decision 0063 item 5).

## Batch 61 update (2026-12-02 02:46 PST; reading F-20261202-104553-6ac4f68, the same script, figure looked at)

Nothing deleted. Units as above (du MiB; GiB = 2^30 B).

| | batch 56 | batch 61 |
|---|---:|---:|
| all of `scratch/F-hills/` | 2475 GiB | 2538 GiB (2598782 MiB) |
| restart files, all runs | 2304 GiB | 2366 GiB (2540478531190 B) |
| intermediate restart files of ENDED chains (thinnable to first, last, named) | 1951 GiB | 1950 GiB (2094251568928 B); same runs and same names to keep as the tables above |
| q0129 (F-20261201-132855-a0e2e04, still running, 125 -> 140 M) | 242.5 GiB, 64 files | 305 GiB (312263 MiB), 80 files; at its end about 330 GiB, about 90 files |

When q0129 ends, a thinning to its first, last and named files would keep: hills.00006 of its parent R12
(F-20261121-153707-1eaa5d4, the resume point, in R12's own `rst/`), q0129's first and last files, and
none in between (no reading of this owner names one; P46 and D56 read trackers and finder rows only).
That would free about 320 GiB; it is the user's decision (decision 0064 item 7).

New chains of batch 61 (retention set at entry, decision 0067/0068/0070):
| entry | run | restart files kept | disk at the end |
|---|---|---|---|
| q0162 F-m24r12-to30 (bin_m24r12, 0-30 M) | registered at dispatch | newest 3 + hills.00000.rst (t = 0) | below 0.03 TB (4.8-5.6 GB per file, P61-4) |
| bin_m16r12 (0-30 M), enters when q0129 ends | - | newest 3 + hills.00000.rst | below 0.02 TB (4.1-4.5 GB per file) |
Both far below the 0.3-TB limit for a new chain (batch 61 rule). Without retention the m/24 member
would hold about 15 files (0.08 TB).

## Batch 64 update (2026-12-02 14:20 UTC; q0129 ended; sizes from the registered reading F-20261202-141448-22e24f6)

Nothing deleted. Only q0129 changed size since batch 61 (and four new run directories below 1 MB);
no new full `du` was taken, so the whole is an estimate from batch 61 plus q0129's growth.

| | batch 61 | batch 64 |
|---|---:|---:|
| q0129 (F-20261201-132855-a0e2e04), ENDED at 140 M, 12 segments | 305 GiB, 80 files, running | 347.3 GiB (372900491033 B), 91 restart files hills.00007-00097 (372850906337 B) |
| all of `scratch/F-hills/` | 2538 GiB (measured) | about 2580 GiB (2538 + 42; estimate, not measured) |
| intermediate restart files of ENDED chains, thinnable | 1950 GiB | about 2290 GiB: 1950 + 339.7 GiB of q0129 |

q0129's thinning (the user's decision, decision 0064 item 7): keep hills.00007.rst (4136191411 B, its
first) and hills.00097.rst (3965878331 B, t = 140 M, its last), and its parent's resume point
hills.00006.rst in R12 (F-20261121-153707-1eaa5d4); the 89 files hills.00008-00096 (364748836595 B,
339.7 GiB) are named by no reading: P46 and P64 read trackers and finder rows only, and m/12 is not
admissible for the pair past about 50 M (batch 56), so no continuation or branch from them is planned.

Chains now in the queue, both with retention set at entry (decisions 0067, 0068, 0070):
| entry | run | restart files kept | disk at the end |
|---|---|---|---|
| q0162 F-m24r12-to30 (bin_m24r12, 0-30 M) | at dispatch | newest 3 + hills.00000.rst | below 0.03 TB |
| q0166 F-m16r12-to30 (bin_m16r12, 0-30 M), entered 14:12 UTC | at dispatch | newest 3 + hills.00000.rst | below 0.02 TB |

## Batch 75 update (2026-12-04 12:00 UTC; q0162 and q0166 ended and closed; sizes from `nrpic-run finish` and the registered reading F-20261204-114833-4a5537b)

Nothing deleted. Two chains ended since batch 64, both with retention set at entry:
| entry | run | outputs hashed | restart files left |
|---|---|---:|---|
| q0162 F-m24r12-to30 (bin_m24r12, 0-30 M) | F-20261202-152136-83588e1 | 19.64 GB (95 files) | hills.00000.rst (t = 0), hills.00010-00012.rst (00012 at t = 30 M: start of the 80-M member if allotted); 4.75-5.19 GB each |
| q0166 F-m16r12-to30 (bin_m16r12, 0-30 M) | F-20261202-225041-da61d34 | 15.19 GB (69 files) | hills.00000.rst, hills.00007-00009.rst (00009 at t = 30 M); 3.46-4.07 GB each |
Together 34.8 GB, as P61-4 predicted (below 0.03 TB each). All of `scratch/F-hills/`: about 2615 GiB
(batch 64's estimate 2580 plus 32.4 GiB; not measured). Thinnable intermediate files of ended chains
unchanged (about 2290 GiB; batch 64 list); the two new runs hold none beyond the retention rule.
The 80-M member, if allotted, adds below 0.03 TB (keep-rst 3).

## Batch 76 update (2026-12-04 13:50 UTC; two chains entered, one processor test)

Nothing deleted. Added or reserved:
| entry | run | retention | size |
|---|---|---|---|
| q0177 F-m24r12-to80 (bin_m24r12 30-80 M) | F-20261204-133539-46cbefe | newest 3 (no named file; the start file stays in F-20261202-152136-83588e1) | 4.7-5.3 GB per restart file: below 16 GB plus outputs below 1 GB (P76-2) |
| q0178 F-clump-alone-m2 (clump alone, 0-1600 M) | at dispatch | newest 3 | 0.97 GB per restart file: below 0.01 TB (P76-3e) |
| clump-alone smoke test (processors) | F-20261204-133725-31ae175 | two restart files (t = 0, 1 M) | 1.95 GB (15 files hashed) |
Below 0.02 TB in all; scratch/F-hills about 2635 GiB (batch 75's estimate plus these; not measured).

## Batch 78 update (2026-12-06 14:10 UTC; two chains closed, three readings)

Nothing deleted. Closed by `nrpic-run finish` (every byte hashed):
| entry | run | outputs hashed | restart files left |
|---|---|---:|---|
| q0177 F-m24r12-to80 | F-20261204-133539-46cbefe | 14.50 GB (120 files) | hills.00031-00033.rst (00033 at t = 80 M), 4.78-4.89 GB each |
| q0178 F-clump-alone-m2 | F-20261204-135740-5868ebb | 3.27 GB (183 files) | clump.00014-00016.rst (+ .prt), 0.97 GB each; 00016 at t = 1600 M |
Readings F-20261206-135735-cd775d3, -135821-3a00e1e, -140026-c8fccae, -140219-ac12539: below 1 MB each.
scratch/F-hills about 2650 GiB (batch 76's estimate plus 17.8 GB; not measured). /data had 3047 GiB free
at 13:54 UTC. Nothing entered by this session.
