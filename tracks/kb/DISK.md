# DISK of kb (decisions 0063 item 5, 0064 item 7, 0069 item 6)

Reading: run kb-20261202-164346-cace008 (2026-12-02 16:43 UTC, kb lead batch 65; `ionice -c3 nice du -s`,
outputs `du_mb.tsv`, `du_totals.tsv`, `df.txt` in scratch/kb/kb-20261202-164346-cace008/). /data: 107 T,
98 T used, 4.9 T free (96 per cent). Nothing was deleted. kb runs no chains and holds no restart files.
Change since the reading of batch 63 (run kb-20261202-124116-9583dc9): kb-data +1042 MB (db 18242 ->
19263 MB: one snapshot this session, kb-20261202-0d96057, about 1.0 GB; raw +17 MB, the four sources
fetched this session; build +3 MB), scratch/kb +1 MB. The prediction (JOURNAL b65-9: +0.8 to 1.5 GB)
held. Snapshots now 21 files of 0.8-1.0 GB each beside the working kb.sqlite.

## Totals

| Path | MB | What |
|---|---:|---|
| kb-data/ | 27232 | the knowledge base (not in git) |
| kb-data/db | 19263 | working kb.sqlite and 21 frozen snapshots of 0.8-1.0 GB each (one empty) |
| kb-data/raw | 7263 | downloaded arXiv sources and repository clones (read-only inputs; keep) |
| kb-data/build | 547 | flattened TeX and parse JSON (rebuildable) |
| kb-data/meta | 158 | download, arXiv and INSPIRE records (keep) |
| scratch/kb/ | 5006 | run outputs and temporary files of kb (tmp 3427, ingest3 1472) |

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
2f97258, 56c4b53, fcd969d, bd57a33, 20e36ad (batch 56), 4b450e2 (batch 62), cc21442 (batch 63), 0d96057 (batch 65, current). Not cited by any note the HANDOFF lists: 3826a68 (961 MB),
5ba1ab3 (772 MB), c8703d7 (772 MB), b715da3 (empty, 1 MB): about 2.5 GB that could go after a grep of
the tracks for their ids. Each new snapshot adds about 1 GB; batches 62, 63 and 65 added one each.

No intermediate restart files: kb has none.
