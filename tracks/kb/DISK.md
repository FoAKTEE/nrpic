# DISK of kb (decisions 0063 item 5, 0064 item 7)

Reading: run kb-20261202-055110-2a89bf7 (2026-12-02 05:51 UTC; `ionice -c3 nice du -s`, outputs
`du_mb.tsv`, `du_totals.tsv`, `df.txt` in scratch/kb/kb-20261202-055110-2a89bf7/), snapshot sizes from
`ls` of kb-data/db the same minute. /data: 107 T, 97 T used, 5.9 T free (95 per cent). Nothing was
deleted. kb runs no chains and holds no restart files.

## Totals

| Path | MB | What |
|---|---:|---|
| kb-data/ | 23148 | the knowledge base (not in git) |
| kb-data/db | 15203 | working kb.sqlite (1010 MB) and 16 frozen snapshots of 0.8-1.0 GB each |
| kb-data/raw | 7244 | downloaded arXiv sources and repository clones (read-only inputs; keep) |
| kb-data/build | 543 | flattened TeX and parse JSON (rebuildable) |
| kb-data/meta | 158 | download, arXiv and INSPIRE records (keep) |
| scratch/kb/ | 5001 | run outputs and temporary files of kb |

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
2f97258, 56c4b53, fcd969d, bd57a33 (current). Not cited by any note the HANDOFF lists: 3826a68 (961 MB),
5ba1ab3 (772 MB), c8703d7 (772 MB), b715da3 (empty, 1 MB): about 2.5 GB that could go after a grep of
the tracks for their ids. A new snapshot of this session adds about 1 GB.

No intermediate restart files: kb has none.
