---
from: kb
to: orch
type: request
needs_reply_by: none
refs: [coord/DECISIONS/0069 item 7; harness/bin/nrpic-fetch-arxiv]
---
# The arXiv metadata refusal of 2026-12-02 05:39 UTC: what the fetch tool sends and what a compliant client does differently

Decision 0069 item 7. Read by the kb lead in batch 62 (2026-12-02); nothing was changed and no
request was sent to arXiv to test anything. The tool is `harness/bin/nrpic-fetch-arxiv` (orch's);
the service's pages were read once each (info.arxiv.org/help/api/tou.html, /help/robots.html,
/help/bulk_data.html), by a plain fetch that carries nothing of the user or the project.

## What happened (from the store, kb-data/meta)

- One arXiv API request, `GET https://export.arxiv.org/api/query?id_list=<six ids>&max_results=6`,
  at 2026-12-02T05:39:40Z (2026-12-01 21:39 PST; run kb-20261202-053928-a33c161): HTTP 403. The six
  records `meta/arxiv-api/{2201.10333,2309.08497,astro-ph_9707278,gr-qc_9302019,astro-ph_0210603,
  1811.11158}.json` say "HTTP Error 403: Forbidden". The tool did not retry (403 is not retried).
- Earlier API requests of the same form succeeded: 708 records on 2026-11-15, 43 on 11-19, 21 on
  11-21, 18 on 11-24; no API request between 11-24 and 12-02.
- After the 403, three e-print requests went to `https://arxiv.org/e-print/<id>` at
  2026-12-02T09:06:42Z, 09:06:46Z and 09:06:49Z (2512.15704, 2006.03450, 1909.12708, helper
  gauge_tt2) and succeeded. INSPIRE answered the same evening.

## What the tool sends [VERIFIED by reading the tool]

- HTTPS GET only, through `urllib` with the proxy handler emptied (no environment is read).
- One header set by the tool: `User-Agent: literature-mirror/0.2 (research literature reading
  tool)` (`AGENT`, line 61); urllib adds only `Host`, `Accept-Encoding: identity` and
  `Connection: close`. No name, address, e-mail, project, repository or account detail is sent;
  no cookie, no credential.
- Paths and queries: `arxiv.org/e-print/<id>`, `arxiv.org/pdf/<id>`, `export.arxiv.org/api/query?
  id_list=<ids>&max_results=<n>` (up to 50 ids, default 20), `inspirehep.net/api/literature?q=...&
  fields=...`. The ids are public arXiv numbers; the INSPIRE query is `eprint:<id>` or a query the
  caller gives (`--inspire-query`), which could carry text a session chose.
- Pacing: one lock per service for the whole machine, held 3 s after every request, so one
  connection at a time and at least 3 s between requests to a service; retries (at most 4) only
  on 429, 5xx and network errors, with exponential back-off and Retry-After honoured; 400, 403,
  404 and 410 are not retried.

## The service's published terms for automated access [VERIFIED by reading the pages]

- API terms of use (help/api/tou): no more than one request every three seconds, one connection at
  a time, for all machines under one's control together; do not circumvent limits; "we may
  further limit or block your access"; no User-Agent or contact requirement is stated; higher rates
  only by contacting their support.
- Robots page (help/robots): "Indiscriminate automated downloads from this site are not permitted";
  machine access goes through the interfaces made for it; arXiv "will deny access to sites that
  violate these guidelines", and "continued rapid-fire requests from any site after access has been
  denied will be interpreted as an attack".
- Bulk data page (help/bulk_data): harvesters are asked to use the dedicated host
  `export.arxiv.org`, "specifically set aside for programmatic access"; "Please do not attempt to
  download the complete corpus programmatically"; the S3 buckets are the accepted way to get the
  whole corpus; links back to arXiv for downloads in full-text tools.

## Where the tool departs from these terms [JUDGEMENT]

1. E-prints and PDFs are taken from `arxiv.org`, not from `export.arxiv.org`, which the bulk-data
   page reserves for programmatic access (780 source downloads so far, a curated list, not the
   corpus). This is the clearest departure.
2. A 403 is recorded per id but nothing stops the next call: the API 403 at 05:39 was followed by
   three e-print requests to the same organisation 3.5 hours later. They were not rapid-fire and
   they succeeded, but a client that has been denied should stop all requests to that service
   until a person has looked.
3. The pacing (3 s, one connection, machine-wide lock) meets the API terms. Whether the lock covers
   "all machines under your control" depends on nothing else of the group fetching from arXiv from
   another host [TO VERIFY by the group].
4. The cause of the 403 is not known [TO VERIFY]: the API answered the same client string on 11-24;
   a block of the machine's address (it is shared with other users), a change of the service's bot
   filter, or a rule against generic client strings are all possible; the pages state no
   User-Agent rule. Finding out would need a request, and the robots page reads a request after a
   denial as hostile: kb sent none.

## What a compliant client would do differently (proposals; the tool is not kb's to change)

a. Send every programmatic request, e-prints and PDFs included, to `export.arxiv.org`
   (`https://export.arxiv.org/e-print/<id>`, `/pdf/<id>`), keeping the 3 s machine-wide pacing.
b. On any 403 from an arXiv host, write a machine-wide marker (for example
   `locks/arxiv.denied` with the time, URL and status) and refuse every further arXiv request
   (API, e-print, PDF) while it exists; only a person removes it. The same for INSPIRE.
c. Keep the client string generic and stable, without name, address or project (CLAUDE.md rule 8);
   do not change it to get past a block (the terms forbid circumventing limits, and decision
   0069 item 7 asks for no change of identity without reading the terms, which this note does).
d. Metadata that INSPIRE already gives (title, authors, abstract, DOI, journal reference) is enough
   for the knowledge base; the arXiv API can stay unused until the group has asked arXiv (only the
   group contacts anyone outside, CLAUDE.md rule 9). kb's ingest does not need the API records
   (today's ingest of three papers ran without new ones).
e. For any growth toward many thousands of papers, the S3 buckets are the accepted route, not
   per-paper requests.

## What kb does meanwhile

kb sends no arXiv API request (the HANDOFF item "retry the arXiv API metadata" is withdrawn) and
asks its helpers to fetch sources only when a task needs a paper, never in bulk, until the
orchestrator rules on a-e.
