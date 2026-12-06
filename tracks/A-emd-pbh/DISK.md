# Disk use of Track A (decisions 0063 item 5, 0064 item 7) - lead of batch 56, 2026-12-01 21:50 PST; updated batch 62

NOTHING has been deleted. This is a list for the orchestrator and the user; a deletion happens only on the user's
word, by the literal paths of a list (0064 item 7).

Readings (registered, read-only, at low priority):
- A-20261202-054122-c85e779 (`stage/disk/du_runs.sh`: `ionice -c3 nice -n 19 du -s` per run directory, restart files
  per run): `scratch/A-emd-pbh/A-20261202-054122-c85e779/du_runs.tsv`.
- A-20261202-054345-d4496b2 (`stage/disk/thin_list.py`): `thin_list.tsv` (one row per candidate file),
  `thin_summary.tsv` (per run), `fig_thin.png` (looked at).

## Update of batch 62 (2026-12-02 ~03:06 PST; reading A-20261202-110558-2e4e2e2, `du_new.tsv`, `du_total.tsv`)

NOTHING deleted. `scratch/A-emd-pbh` holds **981.0 GB** (1004552 MiB, the unit of the batch-56 total; +34.3 GB since
21:41 PST). Added or grown: NP A-20261202-054520-4963fc5 10.4 GB (ended; superseded by nothing); NM
A-20261202-055650-2153618 1.6 GB (ended); RR2 A-20261202-062750-f188241 12.9 GB at t = 297 (running chain, q0139; S1L-q took
33.6 GB to t = 360); DL A-20261202-102910-0e8d04c 0.1 GB (job pending); N64 and NP64 (running, processors) 0.6 and 1.3 GB
so far (a few GB at the end). No new chain of A is above 0.3 TB. The thinning list of batch 56 (600.6 GB) is unchanged:
none of the runs above is an ended chain with intermediate restart files. Keep rule added for when RR2 ends: its
restart files at the first found row or, with none, at the first crossing (t = 340-350) and the last.

## Totals

- `/data/haiyangw/nrpic/scratch/A-emd-pbh`: **946.7 GB in 399 run directories** (21:41 PST), of which 537.5 GB are
  `*.rst` files (their `*.rst.prt` particle files come on top; with them the restart files of the 56 finished runs with three
  or more restart files hold 738.4 GB: 137.8 kept by the rule, 600.6 could go). 323 directories are below 1 GB (10.6 GB together).
- Restart files of finished runs that could be thinned to the first, the last and those a committed record names
  (rule of thin_list.py): **600.6 GB in 528 files over 56 runs**.
- New runs of this session: NP (A-20261202-054520-4963fc5, ~11 GB expected, like N2 at 10.7 GB); NM (not started,
  ~11 GB). Queued card chains: RR2 (q0139; S1L-q took 33.6 GB to t = 360), DL (q0140; like RT2a-B, ~20 GB), P2p
  (q0144; 10-30 GB). None is above 0.3 TB.

## The largest run directories

| GB | run id | what | restart files (n / GB, rst only) | could go |
|---|---|---|---|---|
| 143.6 | A-20261122-173202-f98c79f | threshold_ball C-d0.42, mesh C, v0.6 (bracket, third mesh; G2 evidence) | 25 / 90.2 | 23 intermediate restart files, 128.3 GB with .prt, after the check below |
| 66.1 | A-20261125-231808-0784bc9 | Szekeres N = 256 to tau 40 (G2 evidence) | 10 / 33.0 | 7 files, 41.9 GB |
| 59.5 | A-20261119-144419-13d5601 | runs3 (wave 2b): SR-1L and BH-1 (G1 evidence, G1 signed) | 12 / 29.1 | 10 files, 36.0 GB |
| 33.6 | A-20261128-011607-3e2d530 | S1L-q (A2Q), continued under v0.8 | 33 / 21.5 | whole directory once RR2 (q0139) has run and been read; not before |
| 30.3 | A-20261122-141100-f00cfc2 | conv_ball C-R1.25 | 6 / 18.1 | 4 files, 19.2 GB |
| 29.5 | A-20261121-083336-6a82131 | conv_ball member C | 6 / 18.1 | 4 files, 18.7 GB |
| 27.6 | A-20261121-075916-0b98e86 | conv_ball smoke test, 2 cycles per deck (recorded in conv_ball JOURNAL entry 3) | 14 / 17.4 | **superseded: whole directory** (the card runs replaced it) |
| 24.8 | A-20261125-044641-7d5bd16 | P0L6 (six static levels), continued under v0.6; DR rests on it; no v0.10 rerun | 18 / 16.3 | 16 files, 21.4 GB; keep also rst 16 (t = 130), which FP read and the rule misses (the journal writes "rst 16", not the file name) |
| 23.4 | A-20261122-132959-dfba903 | threshold_ball B-d0.20 (bracket) | 19 / 14.8 | 17 files, 20.0 GB |
| 20.9 | A-20261122-101357-9a73701 | threshold_ball B-d0.35 | 17 / 13.3 | 15 files, 17.6 GB |
| 19.9 | A-20261123-025907-97bab8d | S1L (v0.6, continued); replaced by RR3 and RR1 on v0.10 | 20 / 13.1 | **superseded** except its history files (f_read.py's reference): restart files and snapshots, ~19 GB |
| 19.5 | A-20261128-164121-9ce7b8a | threshold_ball RT2a-B (entry 20) | 16 / 12.5 | 13 files, 15.3 GB |
| 18.4 | A-20261121-204250-0bf45c7 | threshold_ball B-d0.40 | 15 / 11.7 | 13 files, 15.3 GB |
| 18.4 | A-20261119-164634-f1fe887 | BH-1R (wave 2b, G1) | 2 / 11.9 | none (first and last only) |
| 17.2 | A-20261121-204149-c48bd33 | threshold_ball B-d0.42 | 14 / 10.9 | 12 files, 14.1 GB |
| 16.7, 15.6, 13.7, 13.7 | A-emd-pbh-20261115-153845-7172b66, -153843-7172b66, -164541-0b18e84, -164539-0b18e84 | wave-1 SR-1/SR-2 (G1 signed) | 2 each | none |
| 16.6 | A-20261121-110017-471b0ae | conv_ball B-R1.25, B-R1.35 | 15 / 10.4 | 13 files, 13.6 GB |
| 16.0 | A-20261128-012211-c9cedc1 | S1L-F (v0.8, continued); replaced by RR1 on v0.10 | 16 / 10.4 | **superseded** except its history and status files: ~15 GB |
| 16.0 | A-20261122-003952-552f805 | threshold_ball B-d0.45 | 13 / 10.1 | 11 files, 12.9 GB |
| 11.7 | A-20261128-074500-daf8285 | RX (restart exactness on processors; outcome recorded, batch 40) | 12 / 7.8 | **superseded: whole directory** after its rx_compare output is kept (small) |
| 11.0 / 10.7 | A-20261201-172403-ac06e1b / -182112-b4bcbab | NB / N2 (this batch; 71 snapshots of 150 MB each) | 0 | keep until (c) is judged; afterwards the snapshots between 0 and the crossing could be thinned |
| 9.7 | A-20261121-235851-d2200d7 | threshold_ball A-d0.42 / A-d0.40, FAILED (entry 1) | 27 / 6.2 | **failed run: whole directory** (the manifest and the journal entry stay) |
| 9.5 | A-20261201-123639-06316f0 | RR1 (v0.10; gate evidence for (b), (d)) | 9 / 5.9 | keep t = 166.56 (continuation) and t = 180 (offline grid repeat) as well as first and last |

Superseded whole directories (orchestrator's list): A-20261121-075916-0b98e86 (27.6 GB), A-20261128-074500-daf8285
(11.7 GB), A-20261121-235851-d2200d7 (9.7 GB, failed) - 49.0 GB; and, keeping their history files, the restart files
and snapshots of A-20261123-025907-97bab8d and A-20261128-012211-c9cedc1 (~34 GB). A-20261128-011607-3e2d530 (33.6 GB)
joins the list once RR2 has been read.

## Before any restart file is thinned (check owed, not done)

thin_list.py keeps the first, the last and every file whose name stands on a line of a committed record together with
the run id. It does NOT yet keep the restart file at or just after each ball member's detection time, which the offline
horizon-mass repeat on a finer grid needs (decision 0059 item 1; done so far for one ball member, FG). Before the user
is asked to delete intermediate restart files of a ball member, the lead adds that file per member to the keep list
(threshold_ball JOURNAL gives each member's detection time; restart_audit.py gives each file's time). Chains cut by
SIGTERM have extra restart files off the regular interval: their times come from the headers, not the names.

## Update of batch 63 (2026-12-02 ~04:30 PST; reading A-20261202-122849-df10d2c, `du_new.tsv`, `du_total.tsv`)

NOTHING deleted. `scratch/A-emd-pbh` holds **1007.5 GB** (1031653 MiB; the unit of the earlier totals is GiB written GB;
+26.5 GB since batch 62). Grown or new (MiB): RR2 A-20261202-062750-f188241 15394 (chain, segment 3 queued, q0139; S1L-q
took 33.6 GB to t = 360); DL A-20261202-102910-0e8d04c 8810 (chain running, q0140, segment 1 of 3); N64
A-20261202-110311-b59d53d 1520 and NP64 A-20261202-110312-33d57a0 12097 (ended, processors; superseded by nothing); the S0
spread runs A-20261202-122611-49d79c6 2019 (failed, kept on record) and A-20261202-122719-9f59c46 3055 (one cycle each).
The card pair of this batch (spread_pair.list, P0S and P0C) writes about 0.7 GB of particle snapshots per member plus
its restart files (every 15 time units): a few GB to 20 GB, far below 0.3 TB. No chain of A is above 0.3 TB.
The thinning list of batch 56 (600.6 GB in 528 files over 56 runs) is unchanged: no chain of A ended since. Keep rules
added: for DL (q0140) when it ends, its restart files at the first found row and the last; for the spread pair, every
restart file (a member cut by its wall limit is continued from its last one).

## Update of batch 68 (2026-12-02 ~12:20 PST; no new du reading: the sizes below are the bytes nrpic-run finish hashed)
Changed since batch 63: P2p A-20261202-125122-f42448f ended (14.30 GB in 450 files, hashed at its finish; 22 snapshots of
2.1e6 particles and 9 restart pairs rst/peak.00000-00008, the chain's two segments). Readers of this batch (a2x.json, p2p_pair,
RR2-F2 probe logs) are under 0.2 GB together. RR2 (17.38 GB) and DL (21.35 GB) ended in batch 64 (their finish hashes).
No chain of A is running; q0165 (spread pair, one batch job) will write a few GB. NOTHING deleted. Thinning list: P2p's
intermediate restart files peak.00001-00006 (t = 15-90) are candidates; keep peak.00000, peak.00007 (the wall-clock cut
at t = 104.47 that the second segment continued from) and peak.00008 (t = 105). RR2: keep peak.00012 (t = 330, before
the crossing), peak.00013 (t = 343.9, probed by RR2-F2) and peak.00014 (t = 360, probed by RR2-F); peak.00001-00011
are candidates.

Batch 72 (2026-12-02 ~19:08 PST; du -sh by hand, not registered): q0165 A-20261202-220619-cbbdd1b adds 9.5 GB (P0S 4.2, P0C
5.3; restart files 1.05 GB each, four and five). NOTHING deleted. Keep P0C rst/peak.00004.rst (t = 53.30, continued by
q0172) and P0S rst/peak.00003.rst (t = 32.27, the only start for a P0S continuation); peak.00001-00002 of both are thinning
candidates once q0172 is read. q0172 will write about 2-3 GB.

Batch 74 (2026-12-03 ~14:27 PST; du -sh by hand, not registered): q0172 A-20261203-181313-c67390c adds 4.4 GB (18
snapshots, restart pairs peak.00005-00008 at t = 60, 75, 90, 97.5); the v0.13 smoke test A-20261203-222124-75985a3 adds
4.0 GB (two one-cycle members, mostly their t = 0 restart pairs); readers under 0.01 GB. NOTHING deleted. Keep: P0S
rst/peak.00003.rst (t = 32.27, start of q0174), P0C rst/peak.00004.rst (t = 53.30, start of q0172) and q0172's
peak.00008 (t = 97.5, the end). Thinning candidates: q0165 peak.00001-00002 of both members, q0172 peak.00005-00007, and
the smoke test's rst/ directories (K13, U13; 2.1 GB each) once P0K has run. q0174 and q0175 will write about 7 GB each.

Batch 75 (2026-12-04 ~04:05 PST; du -sh by hand, not registered): q0174 A-20261204-012854-2a002f8 adds 7.5 GB (27
snapshots, restart pairs peak.00004-00010 about every 10 minutes and at t = 97.5); q0175's preempted first attempt
A-20261204-041718-91b75c0 6.6 GB (closed as failed; its P0K member ran 24 min from t = 0: no reading uses it); its second
attempt A-20261204-062923-b2aaa21 0.1 GB so far (pending); readers under 0.01 GB (P0S_joined is symlinks). In all
+14.2 GB. NOTHING deleted. Keep: q0174's last restart pair (t = 97.5). Thinning candidates (the user's word first):
q0174 rst/peak.00004-00009, the whole of A-20261204-041718-91b75c0 once q0175's second attempt has run.

Batch 77 (2026-12-05 ~08:26 PST; du -sh by hand, not registered): q0175's second attempt A-20261204-062923-b2aaa21 is
8.7 GB (38 snapshots, restart files; finished and checksummed: 405 files, 9.27 GB by nrpic-run's count); the readers
A-20261205-161116-f2ce0d8, A-20261205-161846-7176a08, A-20261205-161711-036e9f1 under 0.01 GB; the smoke test
A-20261205-162138-0300b77 18 GB (measured after it ended: eight members with a snapshot and restart files each;
the estimate "under 2 GB" made before it ended was wrong). P2C-a (one card job) will write about 15 GB (38
snapshots of 151 MB and restart files every 15). NOTHING deleted. Thinning candidates (the user's word first): the
whole of A-20261204-041718-91b75c0 (6.6 GB, q0175's preempted attempt, read by nothing); P0K's intermediate restart
files once P2C-a has been read.

Batch 78 (2026-12-06, lead; clock times from date): q0183 (P2C-a, A-20261205-171255-c7546e2) closed at 05:54 PST with
231 files, 16.08 GB (19 snapshots of 151 MB and 11 restart files of 1.19 GB; the entry's "about 8 GB" and batch 77's
"about 15 GB" were both short: restart files every 5 code units). Readers A-20261206-140044-af63d85 and
A-20261206-140412-4eab712: 0.1 MB each. q0186 (continuation, A-20261206-140611-8a7d4a7) will write ~10 GB (restart every
9 code units: 6 x 1.19 GB; 19 snapshots x 151 MB). /data had 3044 GiB free at 06:05 PST. NOTHING deleted.
