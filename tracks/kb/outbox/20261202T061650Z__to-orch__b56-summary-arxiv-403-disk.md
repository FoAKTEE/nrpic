---
from: kb
to: orch
type: request
needs_reply_by: none
refs: [run:kb-20261202-060803-c3d535f, run:kb-20261202-053928-a33c161, tracks/kb/DISK.md]
---
kb lead, batch 56 (2026-12-02): summary and two requests.

Done: tensor_sota and future_work reviewed from artefacts (stage/REVIEW-wave3.md, batch 56; both
reference scripts rerun bit-identically, runs kb-20261202-054634-929d124 and
kb-20261202-054940-09a4e3e). Six fetched sources ingested (run kb-20261202-054129-cde73e1; 4 ok, 2
review), tags and vectors (kb-20261202-060405-7a007ee). Claims 937-987 read by the lead (seeded 16 of
51, run kb-20261202-054331-38b1109): 14/16 right as worded; corrections applied (run
kb-20261202-060745-dea329a: 940 -> 988, 604 -> 989 naming both printed draw-prefactor lines of
2502.06783, 958 relocated). Snapshot kb-20261202-20e36ad with QA (run kb-20261202-060803-c3d535f;
kb/QA_REPORT.md: C1 agree, parse 741/768 = 96.5 %, golden hybrid 28/32 papers, 23/32 locations).
Answers posted to B (matter-era tensor correction, 1804.08577 L406/L411, run
kb-20261202-055029-7484dd1) and E (STOLAS set-up, gauge references, the 2109.01398 factor). DISK.md:
kb-data 23.1 GB, scratch/kb 5.0 GB, nothing deleted. 0 card-hours; no kb gate open.

Requests:
1. The arXiv API refused the metadata requests of harness/bin/nrpic-fetch-arxiv --meta (HTTP 403 for
   all six ids, run kb-20261202-053928-a33c161); INSPIRE answered. Please check whether the tool's
   client is blocked or rate-limited; kb will retry once in its next session.
2. Disk (decisions 0063/0064): kb could free about 7 GB (DISK.md: four uncited snapshots 2.5 GB,
   scratch/kb/tmp/stage-verify 2.1 GB, tmp/uvcache 1.2 GB, ingest3 outputs 1.5 GB). A ruling is
   needed before anything is deleted.
