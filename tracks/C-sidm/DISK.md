# Disk of C-sidm under `scratch/C-sidm/` (batch 56, 2026-12-02; decisions 0063 item 5, 0064 item 7)

Nothing is deleted by this track. This file names what is superseded and could go, and what could
be thinned, with sizes, for the user's decision through the orchestrator. Sizes: registered reading
C-20261202-054413-f023ac3 (`disk/disk_list.sh`: `ionice -c3 nice du -s --block-size=1M` of every
entry and of its `rst/`, joined with the manifests by `disk/disk_join.py`; table `disk_table.tsv`,
figure `fig_disk.png` looked at). Thinning estimate: run C-20261202-054541-6b417a8
(`disk/disk_thin.py`, `thin.tsv`). `/data` had 6012 GB free (95 per cent used) at 05:44Z.

## Totals

| What | Directories | Size |
|---|---:|---:|
| all of `scratch/C-sidm/` | 321 | 1926 GB |
| of it in restart files (`rst/`) | 38 with restart files | 1554 GB |
| gate G2 (signed 2026-11-27) | 155 | 1060 GB (883 GB restart files) |
| gate G3 (open) | 47 | 821 GB (670 GB restart files) |
| G1 (signed), G0, none, `tmp/` | 120 | 46 GB |

The 20 largest directories (each a 600-800 M chain at N = 1e6 with a restart file every 10 M, about
1.2 GB each) hold 1.45 TB; about 95 per cent of each is restart files.

## A. Thinning: intermediate restart files of finished chains (the large item)

Keep, per run, the first and the last restart file and those a gate record or a journal entry names;
remove the rest. `disk_thin.py` over the 29 completed runs with restart files (kept: first, last,
plus G3A-60's 230, 240 and 340 M files of the offline searches, G3M16-60's 270, 290, 340 M and one
more, N6b344's 350 M file): **about 1234 GB** freed. Runs not yet closed at the reading (G3A-56-s2,
G3A-60-s2 closed in this session; G3M16-56 still running) hold another 225 GB, not counted.

Caveat for the user [VERIFIED by `stage/G2/GATE_REVIEW.md` and `coord/GATES.md`]: gate G2 was signed
on "all 9199 outputs (1185 GB) pass their checksums"; after thinning, `nrpic-stage verify` of G2
fails its runs item on the thinned directories (as it did once for two conductivity runs whose
snapshots were deleted after reduction). The G2 restart files are not read by any open item. If the
user thins G2 directories, the orchestrator records that the G2 checksum pass predates the thinning.

Largest thinning candidates (GB freed, all completed):

| Run | Label | Gate | Freed |
|---|---|---|---:|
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

The whole list with the files kept per run: `thin.tsv` of run C-20261202-054541-6b417a8.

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

- The running chain G3M16-56 (C-20261201-175551-8a611f0) and the queued G3A-60-s3 (q0135).
- Every G3 run's last restart file and those named in A (offline searches, ADM mass in shells).
- The G1 box tests and heat runs (reduced snapshots are their evidence; 41 GB).

## Growth

No new chain above 0.3 TB is entered (0063 item 5). Each G3 member at N = 1e6 writes 65-85 GB (600-800
M, restart every 10 M); new decks could write restart files every 30 M (about 8 minutes of card
wall time on mesh A, inside the ten minutes CLAUDE.md asks; a cut costs at most 30 M), about a third
of the size, and the thinning of A after each chain is read. Proposed for the next decks, not yet
applied.
