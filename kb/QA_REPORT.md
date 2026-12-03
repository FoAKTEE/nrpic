# Quality report of the knowledge base (brief 12.9)

Written by `kb qa run` (kbtool/qa_report.py) at 2026-12-03T22:36:25Z from `/data/haiyangw/nrpic/kb-data/db/kb.sqlite` (db/current: `kb-20261202-89ac8f9.sqlite`). Ids, counts and our own wording only; no paper text.

## C1. Counts against the manifests

- Manifest: 788 arXiv ids (brief section 17: 684; additions of decision 0016 item 6: 104); downloads by status: ok 786, problem 2.
- Ingested: 787 of 788 manifest ids; 0 extras; 787 papers in all. Not ingested: 0809.4904.
- Priority 3: 47 of 47 ingested, 45 with status ok.
- Priority 2: 230 of 231 ingested, 221 with status ok.
- Priority 1: 510 of 510 ingested, 494 with status ok.
- Missing or failed downloads: none.
- Parse success rate: 760 of 788 with status ok, 96.4 %; strict (an ok paper that cites but has no bibliography entry counts as failed): 760, 96.4 %. Bar 95.0 %: met.
- Verdict: counts do NOT agree (lists above).

## C2. Abstract and at least one section for every paper

- 748 of 787 papers have both. Without an abstract (2): 2201.10333, astro-ph/0210603.
- No abstract extracted from the source (no abstract chunk; the metadata abstract may still be there) (27): 1810.03490, 1911.04505, 1911.09689, 2004.10754, 2009.08715, 2012.09255, 2109.01398, 2201.10333, 2211.13659, 2403.15126, 2406.02417, 2501.13046, 2505.00286, 2506.21423, 2509.01320, 2510.13129, 2602.00155, 2610.32592, astro-ph/0210603, astro-ph/0306304, astro-ph/9306009, astro-ph/9510056, gr-qc/0012059, gr-qc/0201056, gr-qc/0703035, gr-qc/9604001, gr-qc/9906015.
- Without any section (38): 0710.0879, 0710.5073, 1005.4054, 1207.1286, 1304.7791, 1306.1562, 1408.2741, 1505.04756, 1511.01105, 1511.05124, 1611.09781, 1810.03613, 1907.08129, 2006.01172, 2104.12293, 2105.11880, 2210.11426, 2211.15674, 2302.00655, 2309.08497, 2311.17644, 2312.03860, 2504.15978, 2610.01964, astro-ph/0210603, astro-ph/0306304, astro-ph/0504045, astro-ph/9306009, astro-ph/9510056, astro-ph/9709072, gr-qc/0312117, gr-qc/0511048, gr-qc/0511103, gr-qc/9402041, gr-qc/9604001, gr-qc/9703066, gr-qc/9906015, hep-ph/9809574.
  - of these, no sectioning command at all in flat.tex (letters, plain TeX): 38; a sectioning command present but no section extracted: 0 (none); no flat.tex: none.

## C3. Parse failures and the review list, by cause

- 27 papers not ok: pdf 3, review 24.
- Causes (several per paper possible; from the quality components stored in papers.parse_json):
  - no \title: 22
  - no abstract environment: 22
  - no sections: 7
  - many unresolved macros: 6
  - no \documentclass (plain TeX or fragment): 5
  - thesis or long document: 4
  - PDF only (text extraction, no equations): 3
  - unresolved \input: 2

| paper | status | score | causes |
|---|---|---|---|
| 2201.03458 | pdf | 1.0 | PDF only (text extraction, no equations) |
| astro-ph/9407016 | pdf | 1.0 | PDF only (text extraction, no equations) |
| gr-qc/9412071 | pdf | 1.0 | PDF only (text extraction, no equations) |
| 0710.0879 | review | 0.7293 | no sections; many unresolved macros |
| 1810.03490 | review | 0.698 | no \title; no abstract environment |
| 1911.04505 | review | 0.6937 | no \title; no abstract environment |
| 1911.09689 | review | 0.699 | no \title; no abstract environment |
| 2004.10754 | review | 0.6997 | no \title; no abstract environment |
| 2009.08715 | review | 0.7 | no \title; no abstract environment; thesis or long document |
| 2012.09255 | review | 0.6994 | no \title; no abstract environment |
| 2201.10333 | review | 0.6967 | no \title; no abstract environment |
| 2403.15126 | review | 0.6993 | no \title; no abstract environment |
| 2406.02417 | review | 0.6973 | no \title; no abstract environment |
| 2506.21423 | review | 0.6988 | no \title; no abstract environment |
| 2509.01320 | review | 0.6955 | no \title; no abstract environment |
| 2510.13129 | review | 0.6961 | no \title; no abstract environment |
| 2602.00155 | review | 0.6 | no abstract environment; many unresolved macros |
| 2610.32592 | review | 0.695 | no \title; no abstract environment; thesis or long document |
| astro-ph/0210603 | review | 0.2742 | no \title; no abstract environment; no sections; no \documentclass (plain TeX or fragment); many unresolved macros; unresolved \input |
| astro-ph/0306304 | review | 0.5491 | no \title; no abstract environment; no sections |
| astro-ph/9306009 | review | 0.5292 | no \title; no abstract environment; no sections; no \documentclass (plain TeX or fragment); many unresolved macros |
| astro-ph/9510056 | review | 0.4 | no \title; no abstract environment; no sections; no \documentclass (plain TeX or fragment); many unresolved macros |
| astro-ph/9607124 | review | 0.7289 | no \title |
| gr-qc/0012059 | review | 0.6465 | no \title; no abstract environment; thesis or long document; unresolved \input |
| gr-qc/0703035 | review | 0.699 | no \title; no abstract environment; thesis or long document |
| gr-qc/9604001 | review | 0.5356 | no \title; no abstract environment; no sections; no \documentclass (plain TeX or fragment) |
| gr-qc/9906015 | review | 0.5139 | no \title; no abstract environment; no sections; no \documentclass (plain TeX or fragment); many unresolved macros |

## C4. Thirty papers at random against INSPIRE

- Sample (random.Random(20261115), from the ingested papers): 1004.1353, 1109.2484, 1303.1540, 1308.6524, 1602.03520, 1607.00612, 1608.04408, 1612.03753, 1703.10543, 1706.09309, 1810.03613, 2002.10547, 2010.06534, 2012.07802, 2212.00425, 2305.16084, 2310.00042, 2401.06329, 2402.08544, 2406.05838, 2508.03463, 2512.15704, 2606.09690, 2610.01964, 2611.13170, astro-ph/0101406, astro-ph/0110561, astro-ph/0504508, astro-ph/0608642, gr-qc/0511048.
- 30 of 30 have metadata on disk (kb-data/meta/inspire/<key>.json, else meta/arxiv-api/<key>.json; written by nrpic-fetch-arxiv --meta); by source: arxiv-api 1, inspire 29.
- Compared: the title and authors the TeX parser stored in `papers` against the metadata record (title similarity of normalised strings; fraction of metadata surnames found in the TeX author list). Below 0.9 or 80.0 %: none.

| paper | source | title ratio | authors found |
|---|---|---|---|
| 1004.1353 | inspire | 1.000 | 100.0 % |
| 1109.2484 | inspire | 1.000 | 100.0 % |
| 1303.1540 | inspire | 1.000 | 100.0 % |
| 1308.6524 | inspire | 1.000 | 100.0 % |
| 1602.03520 | inspire | 1.000 | 100.0 % |
| 1607.00612 | inspire | 1.000 | 100.0 % |
| 1608.04408 | inspire | 1.000 | 100.0 % |
| 1612.03753 | inspire | 1.000 | 100.0 % |
| 1703.10543 | inspire | 1.000 | 100.0 % |
| 1706.09309 | inspire | 1.000 | 100.0 % |
| 1810.03613 | inspire | 1.000 | 100.0 % |
| 2002.10547 | inspire | 1.000 | 100.0 % |
| 2010.06534 | inspire | 1.000 | 100.0 % |
| 2012.07802 | inspire | 1.000 | 100.0 % |
| 2212.00425 | inspire | 0.993 | 100.0 % |
| 2305.16084 | inspire | 1.000 | 100.0 % |
| 2310.00042 | inspire | 0.951 | 100.0 % |
| 2401.06329 | inspire | 1.000 | 100.0 % |
| 2402.08544 | inspire | 1.000 | 100.0 % |
| 2406.05838 | inspire | 1.000 | 100.0 % |
| 2508.03463 | inspire | 1.000 | 100.0 % |
| 2512.15704 | arxiv-api | 1.000 | 100.0 % |
| 2606.09690 | inspire | 1.000 | 100.0 % |
| 2610.01964 | inspire | 1.000 | 100.0 % |
| 2611.13170 | inspire | 1.000 | 100.0 % |
| astro-ph/0101406 | inspire | 1.000 | 100.0 % |
| astro-ph/0110561 | inspire | 0.992 | 100.0 % |
| astro-ph/0504508 | inspire | 1.000 | 100.0 % |
| astro-ph/0608642 | inspire | 1.000 | 100.0 % |
| gr-qc/0511048 | inspire | 1.000 | 100.0 % |

## C5. Bibliography resolution and the citation graph

- 70675 bibliography entries; with an arXiv id 42585 (60.3 %), with a DOI 22499, with any identifier 50787 (71.9 %).
- By source: bbl 49423 entries, 37922 with an id; bib 6287 entries, 5797 with an id; heading 101 entries, 1 with an id; pdf-text 111 entries, 5 with an id; thebibliography 14753 entries, 7062 with an id.
- By resolution step: arxiv-id 41435, doi 8202, doi-corpus 982, none 19888, title-fuzzy-corpus 168.
- Distinct citation edges (citing paper, cited arXiv id): 42322, inside the corpus 7346 (17.4 %); the definition of the K3 report.
- Citation rows (one per `\cite` occurrence): 114142; in the corpus 16220 (14.2 %); of the 82889 rows with an identifier, 19.6 % in the corpus.

## C6. Duplicates

- Papers stored in more than one version: 0 (the database holds one version per id).
- Different ids with identical flattened text: none; identical source bytes: none.
- Different ids with the same normalised title: none; same abstract start: none.

## C7. Retrieval regression (golden questions)

- 32 questions (kbtool/qa_golden.py; own wording, answers from KB-G1 and checked claims); hit within the top 10 chunks. Vectors stored for 48016 of 48016 chunks.
- Mode rerank: `kbtool/search_rerank.py`, variant w2-noexpand: the first 100 chunks of the hybrid list, cut into windows of 2 sentences (stride 1), ordered by reciprocal-rank fusion of window BM25 and window vectors.
- KB-G2 (decision 0016, item 6): at least 80 % of the golden questions with the right paper in the top ten (gating); the hit at the answer location is reported, not gating.
- **text**: paper hit rate 26/32 (81.2 %), locator hit rate 21/32 (65.6 %), mean reciprocal rank of the paper 0.702.
- **hybrid**: paper hit rate 28/32 (87.5 %), locator hit rate 23/32 (71.9 %), mean reciprocal rank of the paper 0.639.
- **rerank**: paper hit rate 28/32 (87.5 %), locator hit rate 25/32 (78.1 %), mean reciprocal rank of the paper 0.721.

| question | paper | text paper rank | text locator rank | hybrid paper rank | hybrid locator rank | rerank paper rank | rerank locator rank |
|---|---|---|---|---|---|---|---|
| q01 | 2111.05282 | 1 | - | 1 | 6 | 2 | 9 |
| q02 | 2611.12831 | 1 | 1 | 2 | 2 | 1 | 1 |
| q03 | 2611.12831 | 1 | 1 | 1 | 1 | 1 | 1 |
| q04 | 2611.12831 | 1 | 6 | 1 | 2 | 1 | 1 |
| q05 | 2611.12831 | 2 | 2 | 4 | 4 | 1 | 1 |
| q06 | 2611.12831 | 1 | - | 4 | - | - | - |
| q07 | 2611.12831 | - | - | 5 | - | 2 | - |
| q08 | 2611.12831 | 1 | 2 | 1 | 1 | 2 | 4 |
| q09 | 2611.12831 | 1 | 2 | 1 | 1 | 1 | 2 |
| q10 | 2611.12831 | 1 | 1 | 6 | 6 | 3 | 3 |
| q11 | 2609.14218 | - | - | - | - | 2 | 2 |
| q12 | 2609.14218 | - | - | - | - | - | - |
| q13 | 2512.14649 | - | - | - | - | - | - |
| q14 | 2404.16270 | 1 | 4 | 1 | 1 | 1 | 1 |
| q15 | 2610.23218 | 1 | 1 | 1 | 1 | 1 | 1 |
| q16 | 1609.01588 | 1 | - | 1 | - | 1 | - |
| q17 | 2507.18312 | - | - | 4 | - | - | - |
| q18 | 1901.04498 | 2 | 2 | 1 | 1 | 1 | 1 |
| q19 | 2403.15126 | 1 | 1 | 2 | 2 | 4 | 4 |
| q20 | 2605.04487 | 2 | - | 1 | - | 2 | - |
| q21 | 2605.04487 | 1 | 1 | 1 | 1 | 1 | 1 |
| q22 | 1604.06065 | 7 | 7 | 2 | 2 | 1 | 1 |
| q23 | 2501.13046 | 1 | 1 | 1 | 1 | 2 | 3 |
| q24 | astro-ph/0110561 | - | - | - | - | 1 | 2 |
| q25 | 1305.2619 | 1 | - | 2 | 5 | 1 | 1 |
| q26 | 1707.06302 | 1 | 1 | 1 | 1 | 1 | 1 |
| q27 | 2109.04896 | 1 | 1 | 2 | 2 | 1 | 1 |
| q28 | 2302.07878 | 3 | 3 | 3 | 3 | 2 | 2 |
| q29 | 2305.01307 | 1 | 1 | 1 | 1 | 1 | 1 |
| q30 | 2505.03934 | 1 | 1 | 1 | 1 | 1 | 1 |
| q31 | 2108.01392 | 2 | 3 | 2 | 7 | 1 | 1 |
| q32 | 2610.09336 | 1 | 1 | 1 | 3 | 1 | 1 |

## C8. Independent equation count on a sample

- 41 papers (2611.12831 and 40 drawn with random.Random(20261116)): numbered display lines counted by `kbtool/qa_eqcount.py` (a stack scanner written apart from the extractor) against the equation rows with a number in the database.
- Agree exactly: 37 of 41; within 2 % or 2 lines: 39. Totals: independent 3038, database 2813.

| paper | input | independent | database | difference |
|---|---|---|---|---|
| 2611.12831 | raw main file | 139 | 139 | +0 |
| 0711.1165 | raw main file | 26 | 26 | +0 |
| 0901.0989 | raw main file | 79 | 79 | +0 |
| 1105.1432 | raw main file | 9 | 9 | +0 |
| 1502.02011 | raw main file | 183 | 181 | -2 |
| 1703.05796 | raw main file | 9 | 9 | +0 |
| 1704.04307 | raw main file | 47 | 47 | +0 |
| 1709.00267 | raw main file | 169 | 20 | -149 |
| 1712.03944 | raw main file | 74 | 74 | +0 |
| 1801.02378 | flat.tex | 52 | 52 | +0 |
| 1805.07240 | raw main file | 565 | 565 | +0 |
| 1806.09367 | raw main file | 46 | 46 | +0 |
| 1812.01930 | raw main file | 54 | 54 | +0 |
| 1904.12879 | raw main file | 45 | 45 | +0 |
| 2007.04968 | raw main file | 30 | 30 | +0 |
| 2010.07274 | raw main file | 28 | 28 | +0 |
| 2101.05741 | flat.tex | 133 | 133 | +0 |
| 2103.00584 | raw main file | 71 | 71 | +0 |
| 2111.12693 | raw main file | 112 | 112 | +0 |
| 2111.15280 | flat.tex | 104 | 32 | -72 |
| 2209.02735 | raw main file | 104 | 104 | +0 |
| 2209.06196 | raw main file | 54 | 52 | -2 |
| 2301.11854 | flat.tex | 29 | 29 | +0 |
| 2303.17375 | raw main file | 183 | 183 | +0 |
| 2311.12340 | raw main file | 63 | 63 | +0 |
| 2311.18156 | raw main file | 16 | 16 | +0 |
| 2312.03860 | raw main file | 14 | 14 | +0 |
| 2402.12672 | raw main file | 44 | 44 | +0 |
| 2409.16053 | flat.tex | 30 | 30 | +0 |
| 2410.13683 | flat.tex | 54 | 54 | +0 |
| 2410.23942 | raw main file | 29 | 29 | +0 |
| 2502.06783 | raw main file | 45 | 45 | +0 |
| 2503.14738 | flat.tex | 23 | 23 | +0 |
| 2504.08939 | raw main file | 25 | 25 | +0 |
| 2512.15704 | raw main file | 43 | 43 | +0 |
| 2602.00155 | flat.tex | 0 | 0 | +0 |
| 2603.24838 | raw main file | 24 | 24 | +0 |
| 2604.15219 | raw main file | 98 | 98 | +0 |
| 2610.26669 | raw main file | 139 | 139 | +0 |
| astro-ph/0309084 | raw main file | 39 | 39 | +0 |
| hep-ph/0011159 | flat.tex | 7 | 7 | +0 |

## C9. The claims layer (K8)

- 1046 claims on 168 papers; labels: abstract 10, background 8, fulltext 769, judgement 93, refuted 130, to_verify 36; statuses: checked 549, located 279, partial 12, refuted 35, superseded 88, unlocated 76, withdrawn 7.
- Locators 1476, resolved 1476; claims with a chunk 698; labels set by a person 770.
- By track (status counts): A-emd-pbh: checked 96, located 71, superseded 13, unlocated 1; B-emd-gw: checked 42, located 18, partial 1, superseded 13, unlocated 9, withdrawn 2; C-sidm: checked 71, located 35, partial 4, superseded 16, unlocated 1; D-bh-dress: checked 43, located 41, partial 4, superseded 7, unlocated 9; E-stoch-inf: checked 91, located 6, partial 1, superseded 3, unlocated 8; F-hills: checked 76, located 8, partial 1, superseded 9, unlocated 3; brief: checked 49, located 12, partial 1, refuted 11, superseded 9, unlocated 38, withdrawn 3; core: checked 73, located 73, superseded 18, unlocated 6, withdrawn 2; kb: checked 8, located 15, refuted 24, unlocated 1.

## C10. References of the verification suite (CHARTER section 10)

- 27 arXiv ids in the section; ingested 27; missing: none.

Run time 252.3 s.
