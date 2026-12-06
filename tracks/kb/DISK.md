# DISK of kb (decisions 0063 item 5, 0064 item 7, 0069 item 6)

Reading: run kb-20261206-140846-4be8630 (2026-12-06, kb lead batch 78; `ionice -c3 nice du -s`,
outputs `du_mb.tsv`, `du_totals.tsv`, `df.txt` in scratch/kb/kb-20261206-140846-4be8630/). /data: 107 T,
99 T used, 3.0 T free (98 per cent). Nothing was deleted. kb runs no chains and holds no restart files.
Change since the reading of batch 74 (run kb-20261203-223547-3f82ab3): kb-data +1141 MB (db +1043: one new
snapshot, kb-20261206-3a8816e, of the database grown by six sources and 23 claims; raw +73: six e-prints, the
thesis 2209.13616 35 MB of them; meta +22; build +5); scratch/kb +1 MB. The prediction (JOURNAL b78-2: about
0.07 GB raw and 1.1 GB db) held. Snapshots: 25 files of 0.8-1.0 GB; the newest is the only one any session reads.

## Totals

| Path | MB | What |
|---|---:|---|
| kb-data/ | 31666 | the knowledge base (not in git) |
| kb-data/db | 23384 | working kb.sqlite and 25 frozen snapshots of 0.8-1.0 GB each (one empty) |
| kb-data/raw | 7509 | downloaded arXiv sources, repository clones and the 2604.03628 data archive (read-only inputs; keep) |
| kb-data/build | 558 | flattened TeX and parse JSON (rebuildable) |
| kb-data/meta | 215 | download, arXiv and INSPIRE records (keep) |
| scratch/kb/ | 5011 | run outputs and temporary files of kb (tmp 3429, ingest3 1472) |

## scratch/kb, largest first

| Path | MB | Status |
|---|---:|---|
| tmp/stage-verify | about 2100 | copies made by `nrpic-stage verify` reruns of earlier gates (KB-G2/G3 signed); superseded, could go |
| tmp/uvcache | about 1200 | uv package cache of the kb tool environment; a cache, could go (rebuilt on demand) |
| ingest3 | 1472 | outputs of package ingest3 (batch 9; parse dumps before and after the re-ingest); superseded by later ingests; its QA numbers are quoted from run manifests, could go after a lead checks no note cites a file in it |
| tmp/ (rest) | about 126 | smoke and dry runs of the packages (not used for numbers) |
| code_kb, claims_brief, ingest4, verify_g2, kb-2026* run dirs | under 25 each | registered run outputs cited by notes and reviews; keep |

## Snapshots in kb-data/db (each about 1 GB)

Cited in notes or reviews (keep): f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21,
2f97258, 56c4b53, fcd969d, bd57a33, 20e36ad (batch 56), 4b450e2 (batch 62), cc21442 (batch 63), 0d96057 (batch 65), 3a107e1 (batch 67), 89ac8f9 (batch 68), 84422b5 (batch 74), 3a8816e (batch 78, current). Not cited by any note the HANDOFF lists: 3826a68 (961 MB),
5ba1ab3 (772 MB), c8703d7 (772 MB), b715da3 (empty, 1 MB): about 2.5 GB that could go after a grep of
the tracks for their ids. Each new snapshot adds about 1 GB; batches 62, 63, 65 and 67 added one each.

No intermediate restart files: kb has none.
