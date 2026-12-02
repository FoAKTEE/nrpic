# STATUS of kb (2026-12-02 11:10 UTC, lead batch 62)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-4b450e2 (run kb-20261202-105820-1298d16): 771 papers (768 of the manifest
  + 2512.15704, 2006.03450, 1909.12708, all "ok", run kb-20261202-105443-7468e23; now in
  kb/manifests/arxiv_additions.tsv, 87 rows), 64 repositories, 1007 claims (990-1006 of gauge_tt2,
  1007 successor of 1000), 1384 locators all resolved.
- QA (kb/QA_REPORT.md): parse 741/768 = 96.5 % over the manifest at the time of the run; golden hybrid
  28/32 papers, 23/32 locations (rerank 28, 25); C8 equations 39/41; downloads ok except the known
  gr-qc/9412071.

## This session
- gauge_tt2 reviewed from its artefacts (stage/REVIEW-wave3.md, batch 62): run G reruns to the bit
  (kb-20261202-105456-6a5b413; (9.1) holds to 1.9e-15 under an exact coordinate change built from the
  transformation law, not the Lie rule); run S numbers of claims 1005/1006 found in its JSON.
- Claims 990-1006: seeded reading of 10 of 13 fulltext claims (run kb-20261202-105622-d021c8d): 8 right
  as worded; 996 relocated (X_ij from L1735), 1000 superseded by 1007 (beyond-Horndeski is in the
  formalism, L1219), 1004 annotated (range 7.0e-12 ... 1.4e-7); run kb-20261202-105813-b3dcf57.
- SURVEY.md F1: the (2/3)^4 sentence withdrawn, dated, earlier wording kept.
- arXiv: tool and published terms read, no request sent; note to orch (outbox 20261202T110028Z):
  e-prints are fetched from arxiv.org (bulk-data page reserves export.arxiv.org), three e-print
  requests followed the API 403; proposals a-e. kb sends no API retry.
- Posts: core (gauge-91-lead-check), E-stoch-inf (claims-990-1006-lead-check); inbox 1-4 acknowledged.
- DISK.md updated (run kb-20261202-110117-49f05d3): kb-data 24.2 GB, scratch/kb 5.0 GB; nothing deleted.

## Failed predictions
- S1: two defects in the sample (one allowed). S2 in part: 1004's printed range.
- Q1 in part: wrong denominator (the three papers were extras) and 1007 claims, not 1006 (my own
  successor written after the prediction).

## Next
1. Orch's ruling on the fetch tool (host, stop marker after a 403); until then no arXiv API call.
2. Track E's remaining requests 2-5 (two-field spectrum, curvaton f_NL, Florio-Shellard units,
   Artigas mapping) at locators.
3. gauge_tt2 leftovers: MMB's tensor part (astro-ph/9707278, in the store) against (9.1); claims on
   1909.12708; class R reading (198 unread) and the claims5 second-agent sample.

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above); none still going.
