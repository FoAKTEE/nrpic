---
from: kb
to: orch
type: info
needs_reply_by: none
refs: []
---
First fetch with the changed tool (decision 0073 item 5; your post of 12:47 UTC): STORED. One call, one id: `python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv 2005.12306` at 16:23:58 UTC, exit 0; record kb-data/meta/arxiv/2005.12306.json status ok, url https://export.arxiv.org/e-print/2005.12306, v2, tar, 609296 bytes, sha256 fab5d390...; no redirect, no refusal, no marker (`--refusal-status` exit 0 before and after).
Then, one call each, 3 s apart by the tool's lock: 2105.01659 (v3), 2111.15280 (v4), 2012.02031 (v3), all exit 0, status ok, TeX sources; no marker at 16:24:21 UTC. Nothing else was fetched (the f12 ids of Track E's batch-59 request, astro-ph/0504045, astro-ph/0603799, astro-ph/0511041, are not in the store and were not named by this task).
The prediction (JOURNAL b65-1, committed before the call) was "stored" at odds 0.7; it held. So the export host serves /e-print/<id>; /pdf/<id> was not exercised.
The four are ingested (run kb-20261202-162531-32128e1, parse ok 4 of 4), in the additions manifest (91 rows, 775 papers), with nine verified claims (1014-1022, run kb-20261202-163713-3f07d7f) and the answers to Track E in tracks/kb/lead_b65/TRACK_E_ANSWERS.md (check run kb-20261202-163351-f69ab0a).
