# Disk of C-sidm under `scratch/C-sidm/` (batch 60, 2026-12-02, with the batch-63 additions; decisions 0063 item 5, 0064 item 7, 0069 item 6)

Nothing is deleted by this track. This file names what is superseded and could go, and what could
be thinned, with sizes, for the user's decision through the orchestrator. Sizes: registered reading
C-20261202-094102-2339b69 (`disk/disk_list.sh`: `ionice -c3 nice du -s --block-size=1M` of every
entry and of its `rst/`, joined with the manifests by `disk/disk_join.py`; table `disk_table.tsv`,
figure `fig_disk.png` looked at: the largest directory is G3M16-56 at 105 GB, then the 600 M chains
at 65-87 GB each). Thinning estimate: run C-20261202-094114-cdcc86a (`disk/disk_thin.py`, `thin.tsv`).
`/data` had 5510 GB free (95 per cent used) at 09:41Z. The batch-56 reading (C-20261202-054413-f023ac3,
-054541-6b417a8) is superseded by these two.

## Totals

| What | Directories | Size |
|---|---:|---:|
| all of `scratch/C-sidm/` | 334 | 2020 GB |
| of it in restart files (`rst/`) | about 40 with restart files | 1625 GB |
| gate G2 (signed 2026-11-27) | 155 | 1060 GB (883 GB restart files) |
| gate G3 (open) | 60 | 915 GB (741 GB restart files) |
| G1 (signed), G0, none, `tmp/` | 119 | 46 GB |

Growth since batch 56 (05:44Z): +94 GB, all G3: q0132 (G3M16-56) grew to 105 GB and q0135 (G3A-60-s3,
running) holds 52 GB. The 20 largest directories (each a 600-800 M chain at N = 1e6 with a restart
file every 10 M, about 1.1-1.25 GB each) hold about 1.5 TB; about 95 per cent of each is restart files.

Batch 63 (12:40Z), sizes from the close of each run (`nrpic-run finish`, bytes hashed; no new du
reading): q0135 G3A-60-s3 (C-20261202-062548-73b597c) ended at 74.0 GB (216 outputs; 63 restart
files of about 1.1 GB), not the 49 GB estimated while it ran; test (d) G3A-56-N8 (q0164, waiting) will
write about 67 GB (63 restart files of 1.11 GB mesh plus 9.5 MB particles; no retention: under four
card-hours, and the cause tests may read its 50-150 M files); this session's processor readings
(C-20261202-123238-6ec5877) leave one restart file of about 1.1 GB at the end of each of its 12 cases
(about 13 GB, superseded as soon as the run is read, like the offline runs in B).

Batch 71 (23:25Z), sizes from the close (no new du reading; the disk was saturated by three closes at
once): q0164 G3A-56-N8 (C-20261202-165348-9a5f815) ended at 69.81 GB (211 outputs; 62 restart files
of 1.11 GB with their particle files), as estimated. Read once (q0164's in-run finder and history,
JOURNAL 23:22Z); a thinning by the rule of A keeps its first and last restart file and cc.00040.rst
(390 M, the offline horizon search C-20261202-232039-2b04c0e) and cc.00005.rst, cc.00010.rst,
cc.00015.rst (50, 100, 150 M, for a cause test like CT2 if one is ruled), and would free about 63 GB.
The offline run leaves three restart files of about 1.1 GB at its cases' ends (superseded once read).
The reader runs of this session (C-20261202-232055-43ff178, -232108-484b281, -232153-c8e80ab,
-232218-234ac53) hold under 1 MB each. Total of scratch/C-sidm now about 2.18 TB (2020 GB at 09:41Z plus
q0135 74, q0164 70, the batch-63 processor readings about 25, this session about 3).

Batch 77 (2026-12-05 16:25Z; `du -sh scratch/C-sidm` 2.2 T): q0155 G3M16-52 (C-20261203-024021-8922c3a)
closed at 50.3 GB (34 restart files kept by `--keep-rst 3` with every third number named, as planned;
without retention it would have been about 100 GB). Local runs of this session: offline horizon at 800 M
(C-20261205-160519-1237419) 3.7 GB (one-cycle cases), smoke test SM77 (C-20261205-161216-39336cb) 4.4 GB,
particle files (C-20261205-160656-8c51476) 0.13 GB, readers under 1 MB. Entered (waiting): q0181
G3A-56-N4 (about 36 GB) and q0182 G3A-56-N2 (about 39 GB), both with `--keep-rst 3` and the list 0 to
90 by three; each under the 0.15 TB rule of this batch. Nothing deleted.

## A. Thinning: intermediate restart files of finished chains (the large item)

Keep, per run, the first and the last restart file and those a gate record or a journal entry names;
remove the rest. `disk_thin.py` over the 31 completed runs with restart files (kept: first, last,
plus G3A-60's 230, 240 and 340 M files of the offline searches, G3M16-60's 270, 290, 340 M and one
more, N6b344's 350 M file): **about 1368 GB** freed. Runs not closed at the reading hold another
158 GB that the same rule would free: G3M16-56 (C-20261201-175551-8a611f0, closed at 10:04Z after the reading; keep
also cc.00029.rst at 260 M and cc.00040.rst at 370 M, the files of this session's offline reading):
about 101 GB; G3A-60-s3 (q0135, ended 2026-12-02 11:43Z, closed 12:29Z): about 66 GB, keeping
cc.00000, cc.00020 (200 M), cc.00023 (220 M), cc.00024 (230 M), cc.00025 (240 M), cc.00027 (260 M),
cc.00034 (330 M, the offline horizon and the mass record of batch 63) and cc.00062 (600 M).

Caveat for the user [VERIFIED by `stage/G2/GATE_REVIEW.md` and `coord/GATES.md`]: gate G2 was signed
on "all 9199 outputs (1185 GB) pass their checksums"; after thinning, `nrpic-stage verify` of G2
fails its runs item on the thinned directories (as it did once for two conductivity runs whose
snapshots were deleted after reduction). The G2 restart files are not read by any open item. If the
user thins G2 directories, the orchestrator records that the G2 checksum pass predates the thinning.

Largest thinning candidates (GB freed, all completed):

| Run | Label | Gate | Freed |
|---|---|---|---:|
| C-20261201-175551-8a611f0 | G3M16-56 (0.56, mesh B), once closed | G3 | 101 |
| C-20261201-222241-029f6b3, -214830-32ec9c4 | G3A-56-s2, G3A-60-s2 | G3 | 68, 65 |
| C-20261126-121449-1d37e77 | A16b324 (0.324, M/16) | G2 | 80 |
| C-20261128-140309-671b7ff | G3A-56 (0.56, mesh A) | G3 | 77 |
| C-20261128-150913-51d43ec | G3A-52 (0.52, mesh A) | G3 | 77 |
| C-20261128-074030-b15f0fe | G3A-C (control, mesh A) | G3 | 76 |
| C-20261126-043714-8ea1c35 | A16b344 (0.344, M/16) | G2 | 77 |
| C-20261129-140759-a5946b3 | G3M16-60 (0.60, mesh B) | G3 | 72 |
| C-20261128-155317-6cf328f | G3A-60 (0.60, mesh A) | G3 | 70 |
| C-20261126-020831-fabf2d7, -130519-1a79a66 | N6b324, N6b324e1 | G2 | 70 each |
| C-20261124-221122-928c9eb | N6c (control 0.334) | G2 | 67 |
| C-20261126-050124-00e10ae, C-20261125-224959-d1d4494 | N6b344e1, N6b344 | G2 | 66 each |
| C-20261124-082221-7f03a8e, C-20261123-032324-938ecbd, C-20261125-132112-edf3fbc | A334s3c, A324s1c, N4c | G2 | 62-64 each |
| C-20261129-104548-586c485 | G3M4-60 (0.60, mesh C) | G3 | 60 |

The whole list with the files kept per run: `thin.tsv` of run C-20261202-094114-cdcc86a.

## B. Superseded, could go whole (about 0.1 TB)

| Run(s) | Size | Why it is superseded |
|---|---:|---|
| C-20261125-155959-866b049, C-20261124-131249-b06c218, C-20261125-120516-36dc9b8, C-20261128-021146-0f3b8f2, C-20261129-085118-e6b6c5c, C-20261201-132059-18a35fa, C-20261115-172003-6422b6a | 39 GB | smoke tests (three cycles) of decks that have since run; verdicts in JOURNAL |
| C-20261121-203004-c2c14e7 | 8.8 GB | step-time run (batch 11); costs now come from the card manifests |
| C-20261128-072021-54e1d1e | 5.6 GB | heat_C2 rerun that failed; repeated as C-20261128-120100-747d6d3 (completed) |
| `rst/` inside the one-cycle offline finder runs C-20261201-125618-d3f9ef5, -123803-2294019, C-20261129-085915-d16e623, C-20261201-125625-4f54979, -131455-c5ea121, -130659-3e811b4 | about 35 GB | each case wrote a restart file at its end; only the status, summary and verbose files are read |
| `tmp/stage-verify` | 3.6 GB | temporary copy of a stage verification |

Not proposed, after a look: the failed or stopped block-A members C-20261123-025228-6ecb543
(A344s1o, 7.2 GB), C-20261123-222003-02195a0 (A324s1o, 6.1 GB), C-20261124-120250-9e6a3ba (A334s3o,
4.6 GB): their cut ends are on record in JOURNAL (2026-11-24) and their continuations read them;
they go with the thinning of A if the user wants.

## C. Must stay

- The queued chain G3M16-52 (q0155); G3A-60-s3's files named in A; G3A-56-N8's files named above (batch 71).
- Batch 77: q0155's 34 restart files (its retention already thinned it; cc.00090.rst at 800 M was read
  offline); the particle files of C-20261205-160656-8c51476 (read by q0181, q0182 and the Delta list).
- Every G3 run's last restart file and those named in A (offline searches, ADM mass in shells),
  among them G3M16-56's cc.00029.rst (260 M) and cc.00040.rst (370 M).
- The G1 box tests and heat runs (reduced snapshots are their evidence; 41 GB).

## Growth

No new chain above 0.3 TB is entered (0063 item 5). Each G3 member at N = 1e6 without retention writes
65-105 GB (600-800 M, restart every 10 M). The one chain entered this session, G3M16-52 (q0155, 800 M on
mesh B), runs with `--keep-rst 3 --keep-rst-list 0,3,...,90` (every third file number, about 30 M
apart; the newest three): about 43 GB of restart files instead of about 110 GB. The chain wrappers
(`longruns/scripts/continue_chain.sh`, `longruns/seq/qitem.sh`) now pass that retention on when they
continue a cut chain (dry test C-20261202-092457-ef73e7d). Proposed, not applied: decks writing a
restart file every 30 M.
