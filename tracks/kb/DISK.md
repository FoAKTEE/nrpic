# DISK of kb (decisions 0063 item 5, 0064 item 7, 0069 item 6)

Reading: run kb-20261202-124116-9583dc9 (2026-12-02 12:41 UTC, kb lead batch 63; `ionice -c3 nice du -s`,
outputs `du_mb.tsv`, `du_totals.tsv`, `df.txt` in scratch/kb/kb-20261202-124116-9583dc9/). /data: 107 T,
97 T used, 5.2 T free (95 per cent). Nothing was deleted. kb runs no chains and holds no restart files.
Change since the reading of batch 62 (run kb-20261202-110117-49f05d3): kb-data +2030 MB (db 16211 ->
18242 MB; this session wrote one snapshot, kb-20261202-cc21442, 1016 MB; the other ~1 GB of the db
difference I cannot attribute from the two readings [TO VERIFY]; `ls` of kb-data/db now shows 20
snapshot files and the working kb.sqlite, each 0.8-1.0 GB, b715da3 empty), scratch/kb +2 MB.

## Totals

| Path | MB | What |
|---|---:|---|
| kb-data/ | 26190 | the knowledge base (not in git) |
| kb-data/db | 18242 | working kb.sqlite (1016 MB) and 20 frozen snapshots of 0.8-1.0 GB each (one empty) |
| kb-data/raw | 7246 | downloaded arXiv sources and repository clones (read-only inputs; keep) |
| kb-data/build | 544 | flattened TeX and parse JSON (rebuildable) |
| kb-data/meta | 158 | download, arXiv and INSPIRE records (keep) |
| scratch/kb/ | 5005 | run outputs and temporary files of kb (tmp 3427, ingest3 1472) |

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
2f97258, 56c4b53, fcd969d, bd57a33, 20e36ad (batch 56), 4b450e2 (batch 62), cc21442 (batch 63, current). Not cited by any note the HANDOFF lists: 3826a68 (961 MB),
5ba1ab3 (772 MB), c8703d7 (772 MB), b715da3 (empty, 1 MB): about 2.5 GB that could go after a grep of
the tracks for their ids. Each new snapshot adds about 1 GB; batches 62 and 63 added one each.

No intermediate restart files: kb has none.
