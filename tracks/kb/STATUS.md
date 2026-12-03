# STATUS of kb (2026-12-03 22:50 UTC, lead batch 74)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261203-84422b5 (new this session): 787 papers (788 manifest rows; 0809.4904 has no TeX
  e-print, its PDF is in raw, not ingested), 1046 claims on 168 papers, 1476 of 1476 locator rows resolved.
- QA (run kb-20261203-223547-3f82ab3, kb/QA_REPORT.md): parse 760/788 = 96.4 %; golden hybrid 28/32 papers,
  23/32 locations; rerank 28/25; C8 equation sample 37/41 exact.

## This session (tracks/kb/novelty_f1f2/; JOURNAL b74-1..4; decision 0085 item 3(c))
- Novelty search for findings F1 and F2 outside the corpus, prediction first (b74-1, commit 759d059be).
- 35 INSPIRE queries (queries.tsv; counts in NOVELTY.md section 3 and results/query_table.tsv; figure
  figures/fig_queries.png looked at). The citation form refersto:arxiv:<id> was not honoured (25376 hits each).
- Nine sources fetched one id per call (cap ten): 2008.07497, 1703.00447, 1807.09057, 2605.00476, 1806.10126,
  2303.17375, 2609.19478, 2006.14597 (e-prints, ingested "ok"), 0809.4904 (e-print failed the gzip check, PDF
  fetched and read, not ingested). Run kb-20261203-222737-1a856f2.
- Verdicts (NOVELTY.md):
  - F1 PARTLY. ALREADY STATED: one-sided travelling waves pick a preferred direction, cured by left+right waves
    with independent phases (2006.15122v3 main.tex L2753-2758; 2102.01031v2 L1166-1174; 0809.4904 Eqs. 34-35);
    only the real part of the field-momentum cross spectrum is classical noise, the imaginary part (factor
    1 - i sigma) is the commutator (2008.07497v3 L814-815, L1903-1905; 1703.00447v4 L414-422; 2303.17375v2
    L878-879). NOT FOUND: the NR prescription's use of the one-sided form, its box-mean momentum and homogeneous
    momentum-constraint residual in GR, and the link between the two literatures.
  - F2 PARTLY (close to ALREADY STATED in general form): Cruces-Kuroda 2605.00476 L534, 2611.15050 L231;
    Vennin-Starobinsky 1506.04732 L81, L116; Pinol et al. 1806.10126 L100-101; Tomberg 2411.12465 L241; slicing
    1905.06300 L324-326, 2107.12735 L576-581, thesis 2610.32592 chap_SIGR L185. NOT FOUND: the GR constraint
    statement (one free function, three choices, TT independent) and the measured skewness sizes.
- Claims 1032-1046 (run kb-20261203-223537-fdab0df), snapshot + QA + disk reading (run kb-20261203-223547-3f82ab3).
- Posted to orch and E-stoch-inf (22:41Z, 22:42Z); inbox (decisions 0080-0085, release core-v0.13) acknowledged.
- DISK.md: kb-data 30.5 GB (+1.1 GB: one snapshot), scratch/kb 5.0 GB, /data 3.7 T free (97 %); nothing deleted.

## Failed predictions this session
P-F1b in part (the review gives the preferred direction as its reason; the LATTICEEASY "bug" is a random-number
defect), P-Q in part (query c2 found the statement), the claim-count baseline of S. No failed run.

## Runs and cards
0 card-hours. No queue entry, no card job, no local run of kb going.

## Open for the next kb session
- A second reader of NOVELTY.md from the artefacts (queries, sources, claims 1032-1046), not the verdicts.
- Citers of papers A and B with another query form (`refersto arxiv:<id>` or `refersto:recid:<n>`).
- Unread candidates: 1408.5002, 2007.03693, 1911.00022, 1708.01734, the LATTICEEASY documentation.
- Older list (HANDOFF): Track E's answer to PACKAGE.md; second reader for PACKAGE.md; curvaton originals.
