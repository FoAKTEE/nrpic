# Disk of B-emd-gw under `scratch/B-emd-gw/` (batch 60, 2026-12-02; decisions 0063 item 5, 0064 item 7, 0067 item 3, 0069 item 6)

Nothing is deleted by this owner. This file names what could go, with sizes, for the user's decision
(a deletion happens only on the user's word, by the literal paths of a list). Sizes: registered
reading B-20261202-093852-1e158f9 (`stage/review_wave3/b60/b60_disk.py`: `ionice -c3 nice -n 19 du -s
--block-size=1M` of every entry, restart files per run and file number with their companions, named
restart files found on a line with the run id in any text file of `tracks/B-emd-gw/` or as `-r` of a
manifest); table `b60_disk.tsv`, `b60_disk.json` and figure `fig_b60_disk.png` (looked at) in that
run's directory. Units GiB = 2^30 bytes. Taken 01:38-01:41 PST, while M8 (q0127) writes.

## Totals

| | entries | size |
|---|---:|---:|
| all of `scratch/B-emd-gw/` | 478 | 2153 GiB (2.10 TiB) |
| restart files (`rst/pop.NNNNN.rst` and companions), all runs | 26 runs | 812 GiB |
| of these: intermediate restart files of chains that have ENDED (not first, not last, not named) | 17 runs | **414 GiB** |
| restart files of M8 (q0127, B-20261201-143118-79d4c7a), still running | 24 files to t = 13.9 | 343 GiB |
| runs whose manifest says failed | 37 | 365 GiB (two directories hold 334 of it) |

## The three largest directories (the 381, 272 and 261 GB the orchestrator named)

| run | what | size now | restart files | could go | kept by a thinning |
|---|---|---:|---|---:|---|
| B-20261201-143118-79d4c7a (M8, q0127) | G3 step 3: 0.014, 256^3, 8 ppc, the mesh leg G3-2 and the halo catalogue; RUNNING (segment 10 ended 01:28 at t = 13.90, a = 63) | 535 GiB (381 GB when named) | 24 x 14.3 GiB, every 1.0 in t | nothing while it runs (no retention: started before core-v0.12) | at its end: 00000, the last, and any the G3 reading names |
| B-20261125-093500-242d3a3 | population, 256^3 zero shift (q0007): guard stop at a = 102 after K_max > 0 (R26; closed failed, a record of G2) | 272 GiB | 23 files, 137.5 GiB | **125.7 GiB** (21 intermediate files) | 00000, 00022 (the files before the stop) |
| B-20261126-105021-6343c13 (gd256) | population, 256^3, 1 ppc, Gamma driver: the mesh partner of gd1 (P4, G2 C2) | 261 GiB | 27 files, 161.6 GiB | **149.6 GiB** (25 intermediate files) | 00000, 00026 |

The rest of the three directories (Z4c dumps, particle snapshots, histories) is what G2 and G3 read
and stays.

**M8 against its statement.** The batch-49 entry stated about 0.64 TB for M8. At 535 GiB at
t = 13.9 the member writes about 38.5 GiB per unit of t (restart 14.3 GiB, Z4c dump and particle
snapshot the rest, every 1.0); to t = 21.916 that is about 310 GiB more, about **845 GiB (0.91 TB)
at its end, 0.27 TB above the stated 0.64 TB** [arithmetic, on this reading]. The restart files make
up 0.37 TB of that; a thinning after the chain ends would free all but the first, the last and the
named ones (about 0.33 TB). Reported to the orchestrator (outbox, this session). Nothing of M8 is
touched while it runs.

## Other ended chains with intermediate restart files

| run | what | size | could go |
|---|---|---:|---:|
| B-20261128-034731-640f4f4 (q0107) | 0.014, 128^3, 8 ppc, driver (G2 C2, partner of L1 and M8) | 82 GiB | 22.8 GiB |
| B-20261201-194222-e0cf0ae (L1, q0141) | step 2, read this session | 78 GiB | 19.0 GiB |
| B-20261124-223926-33194d9 | 128^3, 8 ppc zero shift (q0006), failed; continued from pop.00008.rst (named: population/JOURNAL.md, inputs/batch_p8cont.list, run B-20261125-221742-5100a22) | 62 GiB | 13.3 GiB (keep 00000, 00008) |
| seven 128^3/1 ppc members (S-a, S-c, S-b, L1', L4, zs1, gd1) | step 1, step 2, G2 | 44 GiB each | 8.6 GiB each, 60 GiB in all |
| B-20261123-035002-bcc82bd and smaller chains | G2 records | 20 GiB | 2.6 GiB |

Sum over the 17 ended chains: 414 GiB. Restart files of ended chains are not read by any G3
statement except as named above [JUDGEMENT: every G3 reading uses Z4c dumps and particle snapshots,
never restart files; the continuation of q0006 is the one named use].

## Superseded

- Failed runs: 37 directories, 365 GiB; 334 GiB of it are the two failed chains above (records of
  G2 and R26, their dumps read to the stop) and 31 GiB the rest (smaller G1/G2 failures, each on
  record in its journal). None is superseded by a later run of the same purpose except
  B-20261124-223926-33194d9 (continued in B-20261125-221742-5100a22).
- Nothing else is named superseded this session.

## New chains

No new chain above 0.3 TB is planned: A2 (q0157) writes about 85 GB, the batch q0158 about 101 GB.
F256 (6-9 card-h, step 6 of the scope; 256^3, 1 ppc) would write about 0.26 TiB with every restart
file kept, like gd256 (B-20261126-105021-6343c13: 261 GiB, 27 restart files of 6 GiB); it is entered
only with `--keep-rst 3`, which leaves about 0.12 TiB [arithmetic on that run].

## Update of batch 71 (2026-12-02 15:18-15:24 PST; registered reading B-20261202-231739-4a85015, same reader)

| | batch 60 (01:40) | batch 71 (15:20) |
|---|---:|---:|
| all of `scratch/B-emd-gw/` | 2153 GiB | 2600 GiB (2.54 TiB), 484 entries |
| restart files, all runs | 812 GiB | 1008 GiB |
| intermediate restart files of ENDED chains (not first, last or named) | 414 GiB | 435 GiB (A2 added 20.9 GiB: keep 00000, 00012) |
| failed runs | 365 GiB | 365 GiB |
| M8 (q0127, running) | 535 GiB, t = 13.9 | **803 GiB, t = 20.5**, 36 restart files of 514.7 GiB |

New since batch 60: A2 (q0157, B-20261202-173156-90320c8) 80.5 GiB, 13 restart files (24.7 GiB;
20.9 GiB intermediate, keep 00000 and 00012); q0158 (B-20261202-174402-1199833) 98.3 GiB, no
restart files kept by the batch members. M8 writes about 40.6 GiB per unit of t since t = 13.9;
to t = 21.916 that is about 57 GiB more, about **860 GiB (0.92 TB) at its end**, as decision 0072
item 2 allowed (0.91 TB). At its end a thinning to 00000, the last file and the files a G3
reading names would free about 0.48 TiB of its 0.50 TiB of restart files [arithmetic]; nothing of
M8 is touched while it runs, and nothing is deleted by this owner.

## Update of batch 72 (2026-12-02 19:02 PST): M8 ended; its directory by kind (registered reading B-20261203-030228-63008f6)

Reader `stage/review_wave3/b72/m8_disk.py` (file sizes by `os.lstat` under `ionice -c3 nice -n 19`;
`m8_disk.json`, `m8_disk.tsv`, `m8_disk.png` in that run's directory, the figure looked at). M8 (q0127,
B-20261201-143118-79d4c7a) ended at t = 21.916 (a = 143) at 17:41 PST; nothing is written to it any more.

| kind | files | GiB |
|---|---:|---:|
| restart files `rst/pop.NNNNN.rst` + `.rst.prt` (39 numbers, 14.3 GiB each, every 1.0 in t and at each segment end) | 78 | 557.6 |
| particle snapshots `pop.part.NNNNN.bin` (t = 0..21, 2^27 particles) | 22 | 198.0 |
| Z4c dumps `bin/pop.z4cd.NNNNN.bin` (t = 0..21 and the 17 segment ends) | 39 | 107.3 |
| chain records and logs `chain/` | 64 | 0.2 |
| `pop.field.00000.bin`, histories `pop.*.hst`, run records | 5 | 0.1 |
| **total** | 208 | **863.2 GiB (0.93 TB)** |

That is 3 GiB above the 860 GiB of batch 71's projection and within what decision 0072 item 2 allowed.
Every G3 reading of M8 (K1-K3, G3-2, G3-5; read_m8.py, analyze_gr.py) uses the Z4c dumps, the
particle snapshots and the histories, never a restart file [VERIFIED: grep of tracks/B-emd-gw/ for
lines with the run id and a restart name finds none; the reader names 00000 as first and 00038 as
last]. The chain itself continued from 00002, 00004, 00007, 00009, 00011, 00014, 00016, 00019, 00021,
00023, 00026, 00028, 00030, 00033, 00035, 00037 (chain/events.log); those were uses of the chain, now
ended, not readings.

**Restart files of M8 that no reading names (for the user's decision; nothing is deleted by this
owner):** `pop.00001` to `pop.00037`, each as `.rst` and `.rst.prt`, 74 files, **529.0 GiB**, under
`/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261201-143118-79d4c7a/rst/`; the literal list of 74 paths is
`unnamed_paths` in `/data/haiyangw/nrpic/scratch/B-emd-gw/B-20261203-030228-63008f6/m8_disk.json`.
Kept by a thinning: `pop.00000` (the start) and `pop.00038` (t = 21.916, the end, from which the
member could be continued). With these, the intermediate restart files of ended chains of this owner
come to about 964 GiB (435 GiB of batch 71 plus M8's 529 GiB).

New this batch: the Newtonian PM leg B-20261203-030147-148a354 (processors, running; two members,
snapshots every 1/16 and restart files every 0.25 in t at 64^3: about 85 GB of snapshots and about
24 GB of restart files at its end [estimate: the seed-1 pair wrote 50 GB per member to t = 21.9; one
restart file of this run is 0.16 GB, 88 + 59 of them]).
Its first start B-20261203-030017-e031838 (stopped after one minute, 0.63 GB) is superseded by it.
