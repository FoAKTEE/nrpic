# Disk of D-bh-dress under `scratch/D-bh-dress/` (batch 60, 2026-12-02; decisions 0063 item 5, 0064 item 7, 0069 item 6)

Nothing is deleted by this owner. This file names what could go, with sizes, for the user's decision (a deletion
happens only on the user's word, by the literal paths of a list). Sizes: registered reading D-20261202-092720-6481ed2
(`stage/disk/disk_read.py`: `ionice -c3 nice -n 19 du -s --block-size=1M` of every entry, restart files
`rst/<base>.NNNNN.rst` with their companions `.prt`, `.prt.nwt` counted per run, the restart files a record of this
owner names found by a scan of every text file under `tracks/D-bh-dress/`: a full path `<run>/rst/<file>` or the short
form `<base>.NNNNN` - conservative, a short name counts as named in every run of that base); table `disk.tsv`, json
`disk.json`, figure `fig_disk.png` (looked at) in that run's directory. Units GiB = 2^30 bytes. Taken 01:28-01:36 PST,
while G-8-e1 (D-20261201-134058-85c7b81, ended) was still being closed: its row counts no thinning (status "submitted"
at the time), and its grey bar in the figure double-counts its restart files (a defect of the figure only; the
table is right).

## Totals

| | entries | size |
|---|---:|---:|
| all of `scratch/D-bh-dress/` | 371 | 1145 GiB (1.12 TiB) |
| restart files, all runs | 64 runs | 1001 GiB, 87 per cent |
| of these: intermediate restart files of ENDED runs (not first, not last, not named) | | **624 GiB** |
| the same for G-8-e1 once closed (19 files, 47.7 GiB; first and last 5.0 GiB) | 1 | about 42.7 GiB more |
| failed runs (manifest status failed), waves 1-3 | 13 | 24.7 GiB |
| `tmp/` | 1 | 4.2 GiB |

No chain of this owner is running or queued (2026-12-02 01:37 PST); no new chain above 0.3 TB is planned: G-8-16N
(entry 19 of g3/amend) would write about 0.1 TB with `--keep-rst 3`.

## The largest directory first (176 GiB: G-12u)

| run | what | size | restart files | intermediate (could go) | kept by a thinning |
|---|---|---:|---|---:|---|
| D-20261129-020450-a57f69b (G-12u) | G3 mesh leg, M/12, 0-400 M; read (entry 16), cited in the note sec:g3 | 175.6 GiB | 27 files, 173.5 GiB (about 6.4 GiB each) | **160.7 GiB** | g3g12u.00000.rst (t = 0, first) and g3g12u.00026.rst (400 M, last; the finder-grid probe of decision 0057 item 3 read it, D-20261201-124242-d313a1c): 12.9 GiB |

The G3 readers (legs_read.py, gauge_read.py) use the horizon summary and status files, the removal record and the
histories, never a restart file; A2's per-particle reader (Claim D, not yet written) reads the particle snapshots
`*.part.NNNNN.bin`, not restart files. A polished re-search of G-12u at a time other than 400 M (for example a second
grid probe at 200 M) would need a file a thinning removes; none is planned.

## The other run directories with intermediate restart files (all ended)

| run | what | size | intermediate (could go) | kept (first, last, named) |
|---|---|---:|---:|---|
| D-20261124-172745-72472ed (FL16) | G2, M/16 refined, 300 M | 79.9 GiB | 73.1 GiB | esfl16.00000, .00027 |
| D-20261128-062142-c5666c4 (G-8) | G3 base member, M/8 | 66.7 GiB | 57.7 GiB | g3g8.00000, .00001 (K3/K4 restart identity), .00025 (grid probe) |
| D-20261129-053913-b1e0fcb (G-8-4N) | G3 particle leg, 4N | 58.0 GiB | 48.3 GiB | g3g84n.00000, .00019 |
| D-20261127-233719-db5be88 (EG8) | excision guard test | 56.1 GiB | 50.2 GiB | esflg8.00000, .00021 |
| D-20261124-134157-b17938b (FN4) | G2, 4N | 55.2 GiB | 45.6 GiB | esflk4n.00000, .00018 |
| D-20261201-134058-85c7b81 (G-8-e1) | G3 gauge leg (closed this session) | 49.1 GiB | about 42.7 GiB | g3g8e1.00000, .00018 |
| D-20261124-172725-2f426b6 (FNQ) | G2, N/4 | 47.5 GiB | 41.9 GiB | esflkq.00000, .00018 |
| D-20261121-203150-15f2bad (ES-FL) | G2 R3 | 36.7 GiB | 30.1 GiB | esfl.00000, .00013 |
| D-20261123-022725-a553496 (FK) | G2, N | 36.5 GiB | 27.6 GiB | esflk.00000, .00005, .00013 |
| D-20261123-022727-1c17e73 (FF4) | G2, M/4 (outside the convergent regime) | 28.1 GiB | 22.1 GiB | esfl4.00000, .00011 |
| D-20261123-022726-1b133af (FE4) | G2 null test at M/4 | 16.4 GiB | 11.0 GiB | es1l4.00000, .00006 |
| ES-1L, V-1L, ES-1L16, V-1L16, V-1L4 (D-20261121-203131-8ee2a49, -203124-a34cf1f, -203151-59c54fb, -203151-37e7b2d, D-20261123-022715-ab5d983) | G2 null pair and vacuum controls | 138 GiB | 25.3 GiB | almost every file: FP's tight re-searches name them, and Claim N of G3 (A4 S2: polished re-searches of ES-1L and V-1L at M/8 and M/16 over 100-300 M) NEEDS them; keep all |

The rest (about 45 runs with restart files, wave 1-2 scouting and G1 runs) holds the remainder of the 624 GiB in
small amounts; `disk.tsv` lists each with its thinnable bytes.

## Superseded or failed (could go after a look)

13 failed runs, 24.7 GiB (`disk.tsv`, status failed), among them D-20261128-055309-41ea07a (13.1 GiB, the first
timing reader run that found no segment through a parse defect, superseded by D-20261128-074128-24b2565) and
D-20261121-125900-ea4c442 (11.6 GiB, ES-1GB, failed). Every failed run stays on record in its manifest and the journals.

## Named restart files to keep under any thinning (the plan needs them)

- G-12u g3g12u.00026.rst, G-8 g3g8.00025.rst (finder-grid probes at 400 M; a re-read on a finer grid starts there).
- G-8 g3g8.00000.rst and g3g8.00001.rst (K3/K4 build-identity tests).
- ES-1L, V-1L, ES-1L16, V-1L16, V-1L4: every file from 100 M to 300 M (Claim N, A4 S2) - in effect, keep these five runs whole.
- Restart files of chains that may be continued: none (every chain of this owner has ended DONE).
- Added 2026-12-02 02:40 PST (batch 61, g3/amend entry 22; no new reading: nothing of this owner ended since
  D-20261202-092720-6481ed2): the partners of the later finder probes R2 and R3 of G-12u-e1 at 400 M and 200 M -
  g3g8e1.00018 (400 M, last) and g3g8e1.00009 (200 M); g3g12u.00013 (200 M); g3g8.00016 (200 M). The 200 M numbers
  are read from each chain's sequence of restart starts in chain/events.log (regular outputs every 25 M between
  the segment-end files) [JUDGEMENT: to be confirmed from the file's own time before R3 reads it].

## Chains running or queued (batch 61)

- q0159 G-8-16N (cap 8, KEEP_RST 3): about 36 GB with the retention (entry 21).
- q0161 G-12u-e1 (cap 12, KEEP_RST 3, KEEP_RST_LIST 12,13,14): restart pair 6.90 GB; at rest at most six pairs
  (41 GB), up to three more within a segment before the trim (62 GB), plus about 2.2 GB of other outputs: at most
  about 65 GB, below the 0.3 TB bound for a new chain (without retention about 190 GB, as G-12u).

## Batch 77 (2026-12-05): the two chains ended and closed; no new reading of the whole directory

Sizes from `nrpic-run finish` (bytes hashed, every output file; GB = 1e9 bytes): G-8-16N D-20261203-023747-73b83c7
196 files, 27.32 GB (KEEP_RST 3: rst 00020-00022 at 350, 375, 400 M kept, 2.63 GB + 1.09 GB particle restart each);
G-12u-e1 D-20261203-222421-27e4f97 226 files, 43.79 GB (KEEP_RST 3 + list 12,13,14: rst 00012-00014 at 178.25,
200.0, 218.06 M and 00024-00026 at 375.0, 376.77, 400.0 M kept, 6.84 GB each). Together 71.1 GB, below the 101 GB the
two entries announced (36 + 65). Processor runs of this batch: under 0.1 GB. Named restart files to keep (R2/R3 of
g3/amend entries 22-23): g3g12ue1.00026 (400 M) and g3g12ue1.00013 (200 M, time read from the header), beside the
ones named above. Nothing deleted.
