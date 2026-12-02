# Quality report of the knowledge base (brief 12.9)

Written by `kb qa run` (kbtool/qa_report.py) at 2026-12-02T12:35:43Z from `/data/haiyangw/nrpic/kb-data/db/kb.sqlite` (db/current: `kb-20261202-4b450e2.sqlite`). Ids, counts and our own wording only; no paper text.

## C1. Counts against the manifests

- Manifest: 771 arXiv ids (brief section 17: 684; additions of decision 0016 item 6: 87); downloads by status: ok 770, problem 1.
- Ingested: 771 of 771 manifest ids; 0 extras; 771 papers in all. Not ingested: none.
- Priority 3: 47 of 47 ingested, 45 with status ok.
- Priority 2: 214 of 214 ingested, 205 with status ok.
- Priority 1: 510 of 510 ingested, 494 with status ok.
- Missing or failed downloads: none.
- Parse success rate: 744 of 771 with status ok, 96.5 %; strict (an ok paper that cites but has no bibliography entry counts as failed): 744, 96.5 %. Bar 95.0 %: met.
- Verdict: counts agree.

## C2. Abstract and at least one section for every paper

- 733 of 771 papers have both. Without an abstract (2): 2201.10333, astro-ph/0210603.
- No abstract extracted from the source (no abstract chunk; the metadata abstract may still be there) (27): 1810.03490, 1911.04505, 1911.09689, 2004.10754, 2009.08715, 2012.09255, 2109.01398, 2201.10333, 2211.13659, 2403.15126, 2406.02417, 2501.13046, 2505.00286, 2506.21423, 2509.01320, 2510.13129, 2602.00155, 2610.32592, astro-ph/0210603, astro-ph/0306304, astro-ph/9306009, astro-ph/9510056, gr-qc/0012059, gr-qc/0201056, gr-qc/0703035, gr-qc/9604001, gr-qc/9906015.
- Without any section (37): 0710.0879, 0710.5073, 1005.4054, 1207.1286, 1304.7791, 1306.1562, 1408.2741, 1505.04756, 1511.01105, 1511.05124, 1611.09781, 1810.03613, 1907.08129, 2006.01172, 2104.12293, 2105.11880, 2210.11426, 2211.15674, 2302.00655, 2309.08497, 2311.17644, 2312.03860, 2504.15978, 2610.01964, astro-ph/0210603, astro-ph/0306304, astro-ph/9306009, astro-ph/9510056, astro-ph/9709072, gr-qc/0312117, gr-qc/0511048, gr-qc/0511103, gr-qc/9402041, gr-qc/9604001, gr-qc/9703066, gr-qc/9906015, hep-ph/9809574.
  - of these, no sectioning command at all in flat.tex (letters, plain TeX): 37; a sectioning command present but no section extracted: 0 (none); no flat.tex: none.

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

- Sample (random.Random(20261115), from the ingested papers): 1004.1353, 1109.2484, 1303.1540, 1308.6524, 1602.03520, 1607.00612, 1608.04408, 1612.03753, 1704.03500, 1706.09501, 1811.00904, 2002.12778, 2010.15132, 2101.12149, 2302.07878, 2307.11701, 2311.18156, 2402.17530, 2403.11147, 2409.01937, 2510.11611, 2602.10223, 2607.21308, 2611.03637, astro-ph/0504508, astro-ph/0608159, astro-ph/0608642, astro-ph/9906391, gr-qc/0304002, gr-qc/9805063.
- 30 of 30 have metadata on disk (kb-data/meta/inspire/<key>.json, else meta/arxiv-api/<key>.json; written by nrpic-fetch-arxiv --meta); by source: inspire 30.
- Compared: the title and authors the TeX parser stored in `papers` against the metadata record (title similarity of normalised strings; fraction of metadata surnames found in the TeX author list). Below 0.9 or 80.0 %: astro-ph/9906391, gr-qc/9805063.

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
| 1704.03500 | inspire | 1.000 | 100.0 % |
| 1706.09501 | inspire | 0.988 | 100.0 % |
| 1811.00904 | inspire | 1.000 | 100.0 % |
| 2002.12778 | inspire | 1.000 | 100.0 % |
| 2010.15132 | inspire | 1.000 | 100.0 % |
| 2101.12149 | inspire | 1.000 | 100.0 % |
| 2302.07878 | inspire | 1.000 | 100.0 % |
| 2307.11701 | inspire | 0.980 | 100.0 % |
| 2311.18156 | inspire | 0.967 | 100.0 % |
| 2402.17530 | inspire | 1.000 | 100.0 % |
| 2403.11147 | inspire | 1.000 | 100.0 % |
| 2409.01937 | inspire | 1.000 | 100.0 % |
| 2510.11611 | inspire | 1.000 | 100.0 % |
| 2602.10223 | inspire | 1.000 | 100.0 % |
| 2607.21308 | inspire | 1.000 | 100.0 % |
| 2611.03637 | inspire | 1.000 | 100.0 % |
| astro-ph/0504508 | inspire | 1.000 | 100.0 % |
| astro-ph/0608159 | inspire | 1.000 | 100.0 % |
| astro-ph/0608642 | inspire | 1.000 | 100.0 % |
| astro-ph/9906391 | inspire | 0.639 | 100.0 % |
| gr-qc/0304002 | inspire | 1.000 | 100.0 % |
| gr-qc/9805063 | inspire | 0.659 | 100.0 % |

## C5. Bibliography resolution and the citation graph

- 69453 bibliography entries; with an arXiv id 41628 (59.9 %), with a DOI 22197, with any identifier 49776 (71.7 %).
- By source: bbl 48873 entries, 37486 with an id; bib 6084 entries, 5600 with an id; heading 101 entries, 1 with an id; pdf-text 111 entries, 5 with an id; thebibliography 14284 entries, 6684 with an id.
- By resolution step: arxiv-id 40490, doi 8148, doi-corpus 980, none 19677, title-fuzzy-corpus 158.
- Distinct citation edges (citing paper, cited arXiv id): 41366, inside the corpus 6939 (16.8 %); the definition of the K3 report.
- Citation rows (one per `\cite` occurrence): 112037; in the corpus 15302 (13.7 %); of the 81096 rows with an identifier, 18.9 % in the corpus.

## C6. Duplicates

- Papers stored in more than one version: 0 (the database holds one version per id).
- Different ids with identical flattened text: none; identical source bytes: none.
- Different ids with the same normalised title: none; same abstract start: none.

## C7. Retrieval regression (golden questions)

- 32 questions (kbtool/qa_golden.py; own wording, answers from KB-G1 and checked claims); hit within the top 10 chunks. Vectors stored for 47084 of 47084 chunks.
- Mode rerank: `kbtool/search_rerank.py`, variant w2-noexpand: the first 100 chunks of the hybrid list, cut into windows of 2 sentences (stride 1), ordered by reciprocal-rank fusion of window BM25 and window vectors.
- KB-G2 (decision 0016, item 6): at least 80 % of the golden questions with the right paper in the top ten (gating); the hit at the answer location is reported, not gating.
- **text**: paper hit rate 27/32 (84.4 %), locator hit rate 21/32 (65.6 %), mean reciprocal rank of the paper 0.691.
- **hybrid**: paper hit rate 28/32 (87.5 %), locator hit rate 23/32 (71.9 %), mean reciprocal rank of the paper 0.637.
- **rerank**: paper hit rate 28/32 (87.5 %), locator hit rate 25/32 (78.1 %), mean reciprocal rank of the paper 0.721.

| question | paper | text paper rank | text locator rank | hybrid paper rank | hybrid locator rank | rerank paper rank | rerank locator rank |
|---|---|---|---|---|---|---|---|
| q01 | 2111.05282 | 1 | - | 1 | 6 | 2 | 9 |
| q02 | 2611.12831 | 1 | 1 | 2 | 2 | 1 | 1 |
| q03 | 2611.12831 | 1 | 1 | 1 | 1 | 1 | 1 |
| q04 | 2611.12831 | 1 | 6 | 1 | 2 | 1 | 1 |
| q05 | 2611.12831 | 2 | 2 | 4 | 4 | 1 | 1 |
| q06 | 2611.12831 | 2 | - | 5 | - | - | - |
| q07 | 2611.12831 | - | - | 5 | - | 2 | - |
| q08 | 2611.12831 | 1 | 2 | 1 | 1 | 2 | 4 |
| q09 | 2611.12831 | 1 | 2 | 1 | 1 | 1 | 2 |
| q10 | 2611.12831 | 1 | 1 | 6 | 6 | 3 | 3 |
| q11 | 2609.14218 | - | - | - | - | 2 | 2 |
| q12 | 2609.14218 | - | - | - | - | - | - |
| q13 | 2512.14649 | 7 | - | - | - | - | - |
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
- Agree exactly: 39 of 41; within 2 % or 2 lines: 40. Totals: independent 2673, database 2805.

| paper | input | independent | database | difference |
|---|---|---|---|---|
| 2611.12831 | raw main file | 139 | 139 | +0 |
| 0710.5073 | raw main file | 24 | 24 | +0 |
| 0711.1165 | raw main file | 26 | 26 | +0 |
| 0901.0989 | raw main file | 79 | 79 | +0 |
| 1105.1432 | raw main file | 9 | 9 | +0 |
| 1502.02011 | raw main file | 183 | 181 | -2 |
| 1703.08585 | raw main file | 46 | 46 | +0 |
| 1705.02358 | raw main file | 39 | 39 | +0 |
| 1710.02865 | raw main file | 91 | 91 | +0 |
| 1712.06383 | flat.tex | 46 | 46 | +0 |
| 1801.03507 | raw main file | 55 | 55 | +0 |
| 1805.09034 | raw main file | 33 | 33 | +0 |
| 1807.01711 | raw main file | 71 | 71 | +0 |
| 1901.04498 | raw main file | 0 | 0 | +0 |
| 1905.07345 | flat.tex | 73 | 73 | +0 |
| 2009.08163 | flat.tex | 37 | 37 | +0 |
| 2010.15771 | raw main file | 116 | 116 | +0 |
| 2103.00584 | raw main file | 71 | 71 | +0 |
| 2105.05208 | raw main file | 14 | 148 | +134 |
| 2201.03752 | raw main file | 12 | 12 | +0 |
| 2201.10333 | raw main file | 104 | 104 | +0 |
| 2210.17441 | raw main file | 56 | 56 | +0 |
| 2211.05767 | flat.tex | 292 | 292 | +0 |
| 2304.01673 | raw main file | 34 | 34 | +0 |
| 2305.16084 | raw main file | 34 | 34 | +0 |
| 2401.02908 | raw main file | 97 | 97 | +0 |
| 2401.08530 | raw main file | 92 | 92 | +0 |
| 2402.08544 | flat.tex | 168 | 168 | +0 |
| 2404.01137 | raw main file | 29 | 29 | +0 |
| 2412.16143 | raw main file | 92 | 92 | +0 |
| 2501.05371 | raw main file | 52 | 52 | +0 |
| 2503.04558 | raw main file | 52 | 52 | +0 |
| 2504.16802 | raw main file | 30 | 30 | +0 |
| 2505.00286 | raw main file | 103 | 103 | +0 |
| 2505.15903 | flat.tex | 17 | 17 | +0 |
| 2602.10223 | raw main file | 109 | 109 | +0 |
| 2604.14911 | raw main file | 82 | 82 | +0 |
| 2605.22525 | raw main file | 20 | 20 | +0 |
| 2606.05479 | raw main file | 5 | 5 | +0 |
| astro-ph/0101406 | raw main file | 37 | 37 | +0 |
| astro-ph/9607124 | raw main file | 4 | 4 | +0 |

## C9. The claims layer (K8)

- 1013 claims on 151 papers; labels: abstract 10, background 8, fulltext 736, judgement 93, refuted 130, to_verify 36; statuses: checked 516, located 279, partial 12, refuted 35, superseded 88, unlocated 76, withdrawn 7.
- Locators 1405, resolved 1405; claims with a chunk 698; labels set by a person 737.
- By track (status counts): A-emd-pbh: checked 96, located 71, superseded 13, unlocated 1; B-emd-gw: checked 42, located 18, partial 1, superseded 13, unlocated 9, withdrawn 2; C-sidm: checked 71, located 35, partial 4, superseded 16, unlocated 1; D-bh-dress: checked 43, located 41, partial 4, superseded 7, unlocated 9; E-stoch-inf: checked 58, located 6, partial 1, superseded 3, unlocated 8; F-hills: checked 76, located 8, partial 1, superseded 9, unlocated 3; brief: checked 49, located 12, partial 1, refuted 11, superseded 9, unlocated 38, withdrawn 3; core: checked 73, located 73, superseded 18, unlocated 6, withdrawn 2; kb: checked 8, located 15, refuted 24, unlocated 1.

## C10. References of the verification suite (CHARTER section 10)

- 27 arXiv ids in the section; ingested 27; missing: none.

Run time 235.0 s.
