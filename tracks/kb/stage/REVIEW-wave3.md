# kb: lead review of wave 3 (batch 3, 2026-11-21)

Reviewer: kb lead, wave 3 batch 3 (session started 12:52Z). Packages that finished since the last
lead session of kb (wave 2b, 2026-11-19): `verify_g2` only. The other four packages of round 1
(tracks/kb/PLAN-wave3.md) were cut by the usage limit at 14:35 PST on 2026-11-20 and have not
been resumed; their state is in section 3. Method: each result recomputed from the registered
outputs and the frozen snapshot with my own code, not from the package's conclusions; prediction
L1 written and committed (381c9a6f) before my run kb-20261121-125746-a03875b; figures read.

## 1. verify_g2 (independent verifier of KB-G2 and KB-G0)

Artefacts: tracks/kb/stage/KB-G2/VERIFIER.md, tracks/kb/stage/KB-G0/VERIFIER.md,
tracks/kb/verify_g2/{heldout.yaml, JOURNAL.md, README.md, scripts/, figures/}; 14 registered runs.
My check: script tracks/kb/stage/review_wave3/scripts/lead_check_vg2.py, run
kb-20261121-125746-a03875b (check.json), figure
tracks/kb/stage/review_wave3/figures/fig_lead_check_vg2.png.

### Confirmed (prediction L1 held in all eight parts)

| Item | Verifier | Lead (own code) |
|---|---|---|
| Paper in top 10, held-out 24 (text/hybrid/rerank) | 21/22/21; rank 1 14/14/14 | recount from the raw hit lists: equal |
| Paper in top 10, golden 32 | 27/28/28; rank 1 20/17/19 | equal |
| Held-out written blind | heldout.yaml committed 8fb37106 at 22:24:05Z, first search 22:25:46Z | git: 8fb37106 is an ancestor of the search run's commit ea894c87; times as stated |
| parse_status | ok 684, review 23, pdf 3 | SQL on a782f1e: equal |
| TeX papers without bibliography entry | 20 (11 with status ok) | equal, same 20 ids |
| Papers with citation rows but no entry | 10 | equal |
| Papers without abstract chunk | 25 | equal |
| Repositories without code chunks | 24 of 64 | equal |
| Database columns of its parse scan (sections, equations, bibliography, citations, abstract chunk) | scan.json of kb-20261120-223309-14e4cb6 | equal to my SQL for 710 of 710 papers |
| C3 under its definition | 688 lenient; 679 after nine gaps read at the source (95.6 %); 670 with nine letters failed (94.4 %) | my evaluation of the definition from the scan's source counts and my database counts: 688, 679, 670; component totals S 709, E 701, B 696, A' 710 equal |
| Bibliography defects at the source | 0710.5073: 28 `\bibitem` in a `references` environment; 1201.4794: AAS `\reference` list; gr-qc/0304002: `\def\bi{\bibitem}` | grep of the stored sources (read as text): 28 `\bibitem`, 1 `\begin{references}`; 46 `\reference`; 1 definition, 39 uses |
| C6b | no snapshot id on a hit, in `kb show` or `kb cites` | `kb show 2611.12831 --abstract` and `kb cites 2611.12831 --out` on a782f1e print none; hit keys have no snapshot field; info.database names the file |
| C9 record defect | two wave-1 manifests "finished" with exit 1 | equal (status finished, exit_code 1) |

Figures: fig_ranks.png (four panels: rank of the right paper and of the first location hit, both
sets, three modes) shows the misses I counted (held-out text H03, H17, H20; hybrid H20, H24;
rerank H03, H20, H22; golden text q07, q11, q12, q17, q24; hybrid q11, q12, q13, q24; rerank q06,
q12, q13, q17), consistent with the legends and with defect 5. fig_parse.png: pass fractions by
status agree with the tally; in the equation panel most papers lie above the diagonal (the
database stores more equations than the verifier counts display environments, e.g. one per
align row), and the seven E failures are the points below the half line; three PDF papers sit
at verifier count 0 with database bibliographies of 20-70 entries, as expected for PDF-only
sources. My figure: both panels show the verifier's and my bars equal; the legend of panel (a)
overlaps the base of the last two bars (cosmetic; numbers in check.json).

Predictions of the verifier against its outcomes: R1 (held-out paper rate 55-85 %) inside its
refutation bars but too low; R2 (held-out 5-15 points below golden) refuted; P1 (bibliography
weakest) refuted (the abstract chunk is); P2 refuted on component verdicts (two plain-TeX papers
passed wrongly), confirmed on failures; T1 refuted in substance (its leniency check first missed
five review papers), T2 confirmed after the fix; D1 and K1 confirmed; P3 confirmed except its
locator part (C6b). Every failed
prediction is in its README and journal; the superseded first scan (kb-20261120-222948-fcdd5e7)
is kept on record.

### Not confirmed by me (not rechecked)

- The leniency check's reading of 17 papers and the judgement that nine letters with run-in
  headings have no sections to lose (I checked three sources, not these).
- The location hit rates (54-78 %; not gating): not recomputed; my recount is at paper level.
- The quality of the 24 held-out questions as questions (whether each is answerable only from
  the stated passage).
- Items the verifier lists as not checked (bibliography resolution, citation graph, equation
  content, code-index content, the working database, the 26 raw directories outside the
  snapshot) remain unchecked by anyone.

### Wrong

Nothing in the verifier's numbers. One process point: the batch text said "do not push" while
the package brief required a push; the verifier pushed kb/main (ef9d2d34, 465a1322), which carried
other helpers' commits already on the branch. No harm found (those commits were finished
batches A1 of claims_tracks and the code_kb watch).

### What the track does about each WRONG or NOT CHECKED finding of the verifier

| Finding | Verdict | Action |
|---|---|---|
| KB-G2 C6b: locators carry no snapshot id | WRONG (partly met) | Recorded in KB-G2 CHECKLIST C6 with my judgement that brief 12.10 asks the note, not each hit, to record the id (met by the package); code fix (id in `kb show`, `kb cites`, each JSON hit) deferred because ingest3's unlanded copy changes kbtool/papers_cli.py; assigned in KB-G2/OPEN.md |
| KB-G2 C3 margin 4.5 papers | CONFIRMED, fragile | Both readings stated in CHECKLIST C3; remedy is ingest3 (bibliography formats, old-style headings, abstracts), whose scope now includes defects 1, 2 and 4 |
| KB-G2 C9 / KB-G0 C6: two manifests "finished" with exit 1 | defect of the record | Fixed: status "failed" with a status_note in tracks/kb/runs/kb-20261115-154858-b0d8c8f and kb-20261115-164121-5aca10c |
| KB-G0 C1b reasons for the tools | NOT CHECKED | Checked by me: kb/JOURNAL.md lines 24-36 (K0), 205 ff. (K2-K3), 231 ff. (code index), kb/EMBEDDING.md; named in a new kb/README.md section with the two layout departures (uv.lock, seed_claims.jsonl) |
| KB-G0 defect 2: raw source.bin mode 0664 | minor | Left for after ingest3 lands (it fetches into kb-data/raw); KB-G0/OPEN.md |
| QA report states no parse rate against the bar | remark | Next `kb qa run` after ingest3 (KB-G2/OPEN.md) |
| 24 repositories without code chunks | defect of brief 12.7 | code_kb or a later package |
| Package documents and STATUS currency | NOT CHECKED (the lead's) | Brought up to date in this session (C10 of KB-G2, C7 of KB-G0) |

## 2. Stranded work committed in this session

- tracks/kb/claims_tracks/LEDGER.tsv: the 14 ledger rows of batch B1 (Track B: 4 verified, 10
  judgement annotations), applied to kb.sqlite by run kb-20261120-223013-5330e45 (completed,
  exit 0) before the cut; rows equal to its ledger_rows.tsv. Commit a03875b2. I did not re-read
  the 14 claims against their sources (the package's own audit step is pending).

## 3. Packages cut on 2026-11-20 and left in place (not reviewed: not finished)

| Package | Done (committed) | Uncommitted in the worktree | What remains |
|---|---|---|---|
| `claims_tracks` | skeleton, baseline B0 (700 claims, queue 159), batch tooling, batches A1 (Track A, run kb-20261120-222903-226b273) and B1 | decisions and generated batch scripts C1, D1, E1 (never run; no run manifest) | review and run C1, D1, E1; F and core batches; requests of B (claims 689-695) and D (682/683); audit of 40 machine-located claims; outcome of prediction Q; three new kb-requests (B: arXiv:2312.12499 factor; A: Szekeres conformal flatness; C: conductivity sources) |
| `code_kb` | skeleton, upstream watch W1/W2 (watch kb 20261120T221926Z; message to core 20261120T222130Z) | JOURNAL.md: prediction M1 for `kb code modules` (written 22:35Z, before the tool exists) | `kb code modules` (K7 descriptions, task-list order), tests, link tests for the 25 paper-code links, the `<z4c> nco` question |
| `ingest3` | nothing | tracks/kb/ingest3/{figures,ids,scripts}; private copy scratch/kb/ingest3/dev/kb (papers_cli.py changed) | baseline, bibliography parser, claim chunk remap, re-ingest of the 20 papers, the 24 sources of wave 3a, QA, figures; plus verifier defects 1, 2, 4 |
| `claims_brief` | nothing in git | scratch/kb/claims_brief only | seeder of the brief's statements, `kb claim seed-brief`, tests; join of the brief-check rows; section-5 defect claims |

No card job of kb is queued or running (squeue, 2026-11-21 12:58Z); kb's card allotment is 0.

# Lead review of batch 9 (2026-11-21 evening): ingest3, claims_tracks, claims_brief, code_kb

Rechecked from the artefacts by own SQL on snapshot kb-20261121-bbaafe5 and the working database
(no helper ran this session; numbers with run ids in ../JOURNAL.md, entry of lead batch 9).

## ingest3 (bibliography formats, claim remap, 35 additions)
- Confirmed: 720 ok of 745 before my drop of gr-qc/0608095, 719 of 744 after (run
  kb-20261121-234701-64e4f3d, `kb status`); 6 TeX papers without any bibliography entry, none ok
  (their six old-style lists); 0 ok papers that cite without entries (strict rate = recorded rate);
  bibliography entries 67865 - 4 (the dropped paper) = 67861 and citation rows 109730 - 7 = 109723,
  as their final QA; in-corpus citations 14810. 0 dangling chunk references among all claims and 0
  orphan vectors after their remap and my drop. `kb claim check` on the 16 seeds of their 20
  papers: "same 16" (run kb-20261121-234437-8747d17), as they reported. Figure
  fig_parse_status.png read: bars and rates equal the counts (the pdf bar of 3 sits low on the
  symlog axis, cosmetic).
- Not rechecked: the 14 bibliography formats one by one (their 14 tests pass in the suite).
- Wrong: nothing found. Their open test failure (61 additions) is fixed here (below).

## claims_tracks (159 queue claims)
- Confirmed: claims 1-700 now fulltext 639 (175 with status checked), to_verify 19, judgement 41,
  background 1, exactly their after-counts. Not rechecked: the 40-row audit (AUDIT.md) row by row.
- Their request "guard kb claim check after relocate" is done (below); B's claim recorded (861).

## claims_brief (112 seeds, 48 defect claims)
- Confirmed: seeds 701-812 fulltext 42, refuted 11 (718, 737, 738, 742, 749, 752, 756, 766, 767,
  782, 802), judgement 20, abstract 14 + background 6 + to_verify 19 = 39 open; defects 813-860
  refuted 24, judgement 14, fulltext 8, abstract 2 (= 20 superseding + 4 facts as they state).
  Figure fig_seeds_by_section.png read: section totals 8, 8, 54, 14, 5, 1, 2, 4, 1, 15 = 112.
- Decision on the 17 corrected but unlabelled statements (CHECK_UNJOINED.tsv): NOT made claims.
  Brief 12.8 seeds "the labelled statements of the main text" only; an unlabelled sentence is not
  a seed. They stay as errata rows (coord/BRIEF_ERRATA.md) and become a claim through `kb claim
  add` as soon as a track cites one (12.8, third item) [JUDGEMENT].
- Refutations passed on (12.8, second item): F-hills 766, 767 and A-emd-pbh 742 (outbox).

## code_kb (module descriptions, 25 link verdicts)
- Confirmed: impl_links verified 19, claimed 5, refuted 1; `kb link check` 25/25 OK; `<z4c> nco`
  has 0 parameter reads in the index and no `"nco"` string in athenak/src. Stale header of
  kb/curated/paper_code_links.tsv corrected. M23 symbol change waits for core's answer.
- Not rechecked: the task order of particles_tasks.cpp (report kb/reports/code_modules.md).

## Lead's own items of this batch
- Test of the additions: 60 rows and 744 papers, gr-qc/0608095 commented out of the manifest and
  dropped from the papers table (decision 0024 item 2; run kb-20261121-234427-d6031d4). The task
  text said 61/745; that count still included the dropped paper. Whole kb suite green.
- Guard: `kb claim check` and re-seeding return "pinned" and leave label, status and locator rows
  alone for a claim with a relocate event (relocate, verify --locator) or a person's label with a
  different locator (kbtool/claims_db.py pinned_locator; test in test_claims.py).
- C6b: `kb show` views end with "[kb snapshot <id>]", `kb cites` rows and every JSON hit of `kb
  search`/`kb eq` carry "snapshot"; checked on db/current. KB-G2 C6b (verifier: WRONG) is now met.
- `kb qa run` states the parse rate against the 95 % bar: 719/744 = 96.6 %, strict 96.6 %, met
  (run kb-20261121-234721-b3aecfe). Its C1 "counts do not agree" came from missing downloads rows
  of the 35 additions; `kb verify-downloads` (run kb-20261121-235128-dcd72a4) recorded all 60
  additions ok; exit 1 is the known gr-qc/9412071 (PDF only).
- Snapshots: kb-20261121-bbaafe5, then kb-20261121-aa0a2ae (db/current: claim 861, downloads).

## kb lead batch 13 (2026-11-24): ingest4 and the KB-G3 verifier

Reviewed from the artefacts (working database kb.sqlite read-only by my own SQL, raw sources,
INSPIRE records, figures), not from the packages' conclusions. Predictions R1, C1-C3, S1 in
JOURNAL.md (entry of batch 13) before each step.

### ingest4 (18 additions, six old-style reference lists)
- Confirmed (own SQL): 762 papers, status ok 737, review 22, pdf 3; each of the 18 ids of
  `ingest4/ids/additions18.txt` present, status ok, 16-86 bibliography entries, downloads row
  ok; the six old-style papers carry 11, 16, 16, 10, 27, 21 entries with source `heading`,
  equal to the package's independent marker count (R1 held). Figure fig_oldstyle.png read:
  entries sit on the independent count; citation rows 0 for the two author-year papers
  (astro-ph/9510056, gr-qc/9906015), as the README says.
- Confirmed by reading the sources: the 13 papers claims_tracks named for D and F are the
  papers the claims mean (titles, authors and abstracts read for all of them while processing
  409, 447, 449, 450, 452; INSPIRE records with journal references for 2307.02474,
  2307.10708, 2306.08199, 1904.03781, 2107.06643, 0707.1350, 1303.1540, 2605.22525).
- Confirmed: the D message's identifiers: Croker-Weiner 2019 (ApJ 882, 19) = 2107.06643;
  Faraoni-Jacques 2007 (PRD 76, 063510) = 0707.1350 (INSPIRE records). Not confirmed by me:
  the A and C additions (1202.5970, 1908.02697, 1611.09781, 1202.4551, 1301.1190, 1304.3941)
  fit their requests (I checked only that they are ingested ok).
- Defect (small, the package found it): nrpic-fetch-arxiv writes no download rows, so QA C1
  disagrees until `kb verify-downloads` runs; it ran in this session's snapshot run.
- Open, listed: plain-TeX front matter keeps the six at `review`; 0707.4654, 1006.1632 and
  gr-qc/0608095 on disk and in the downloads table but in no manifest (HANDOFF).

### KB-G3 verifier (tracks/kb/stage/KB-G3/VERIFIER.md): what the track does with each finding
- 682 WRONG as worded: confirmed at 1305.2619v1 SFWpaper.tex L443 and in D's run
  D-bh-dress-20261115-145636-5259f48 (reference.json constf: 2.5897, 0.0922). Done: claim 862
  carries the right text (fulltext, 1 locator row resolved); 682 refuted with the reason "the
  claim text is wrong, not the paper" (run kb-20261124-233445-89478ae; relocate
  kb-20261124-233504-c6530a6); D told.
- 85 fragment: confirmed; annotated "do not cite, re-seed" (run kb-20261124-233726-3b6e5b9);
  the re-seed of the fragment claims stays a package (HANDOFF).
- 781, 714, 809, 804 unprocessed brief seeds (NOT CONFIRMED item 1c): confirmed by my own
  reading. Done: 781 verified (2611.12831v1 main.tex L75, L676: common global time step);
  714 answered NO by new claim 863 (no "cosmolog" or "periodic" anywhere in main.tex, FLRW
  only in the OS interior L867, L877; "expanding" only at L1142) and annotated; 809 annotated
  (INSPIRE: 4 of 8 found and agreeing, 4 not found on 2026-11-19); 804 verified with the eight
  locators of the checked claims that carry its six parts (720, 741, 732, 778, 370/685, 764).
  Beyond the sample: 716, 798, 799 annotated from the KB-G1 first answers, 808 in part from
  ingest4 (run kb-20261124-233637-3d710a8). Seven brief seeds remain without a processing event:
  803 and 805 bear on G1 of A, B, D, F; 806, 807, 810, 811, 812 are bibliographic or tooling
  items.
- 737 NOT CONFIRMED as a refutation: agreed; annotated as a correction (the tool has no
  un-refute; run kb-20261124-233726-3b6e5b9).
- Bibliography identifiers (item 3, 4538 of 52725 printed ids not taken): agreed, not fixed
  here; parser formats listed in HANDOFF (\arXiv{id}{class}, "[HEP-PH 9610477]", bare ids,
  \eprint{}, DOIs in \url/\href/\doibase).
- Parse rate (item 5): 714/744 = 95.97 % by the verifier's definition, recorded 96.6 %; after
  ingest4 recorded 737/762 = 96.7 % (QA of this session, run kb-20261124-233515-0ed31c7).
  2505.00286's bare \abstract: open (HANDOFF).

### What the six wrong claims of the sample have in common
682, 85, 781, 714, 809, 804. None was ever read against its own wording after it entered the
queue: each was "processed" by its pipeline step, not by its text. 682's reader saw the error
and wrote the right reading into the verify event, but the tool can only upgrade a label, not
correct a text, so the label endorsed the old wording. 85 was cut by the automatic seeder and
only machine-located. The four brief seeds had no CHECK.md row, and the brief-check join
(claims_brief) processed only seeds that had one. [JUDGEMENT] The fix in the process: a verify
whose evidence contradicts the claim text must become a superseding claim (as done for 862);
brief seeds are processed by their text, not by their CHECK.md row; machine-located claims
shorter than a sentence are flagged before they count. These go to the next claims package.

### Claims the new papers serve (409, 447, 449, 450, 452)
409, 447, 449, 450 verified at the abstract lines of the TeX sources (6, 1, 7, 5 locator rows,
all resolved); the label says fulltext but the reading is at abstract level (the verifier's
third weak point; stated in each evidence text). 452 partly right: 2602.06961 is a PN N-body
paper of the Jena group, 2610.20594 a Peters-equation method that uses the pn-nbody code;
claim 864 carries the precise text, 452 annotated (its "likely competitors" is F's judgement).

## kb lead batch 15 (2026-11-25): package claims3

Checked from the artefacts (database, snapshot kb-20261124-9872d21, LEDGER.tsv,
SAMPLE_VERDICTS.tsv, the sources), with my own code (`tracks/kb/lead_b15/scripts/`), not from
the README. Predictions V1, V2, R2, S2 in `tracks/kb/JOURNAL.md` (batch 15 entry), written
before the runs.

Confirmed
- Ledger against the database (run kb-20261125-033503-dfc398e): 72 rows (71 claims), no label or
  status mismatch; 22 `superseded_by` links, one per successor named in the ledger; the 17 new
  claims 865-881 have resolved locator rows; 881 claims (864 in the snapshot).
- No claim outside the ledger changed, after the repair below (run kb-20261125-033703-a1be27a:
  67 claims differ from the snapshot, all in the ledger; the other four ledger claims, 308, 467,
  662, 673, were annotated only).
- Sample rate recomputed with my own Clopper-Pearson code: 26/30 = 86.7 %, 69.3-96.2 %;
  stratum-weighted 86.48 %, s.e. 6.09 % with finite-population correction: equal to the
  package to the printed digits. Figure `lead_b15/figures/fig_review_claims3.png` (looked at):
  statuses before and after, and the rate per stratum.
- Package figures looked at: `claims3/figures/fig_weak_sample.png` agrees with
  SAMPLE_VERDICTS.tsv (WA 15 right, 3 locator extended, 2 fragments, 1 part unsupported, 1 cut
  text; WQ 4+1; WB 1+1; WM 1).
- My own reading (V2) of five claims drawn with my seed (20261126) from the sample and the new
  claims: 40 (2610.23218 L89, L104-111), 669 (1804.02911 L462-463), 874 (2010.12584 abstract
  L143), 877 (1804.02911 L359-362) and 869 (1709.00267 L363, L373-393; 2607.09326 L96, L141):
  every package verdict holds. Reservation on 877: its second clause (F's D/r_t = 4.1 and 5.8)
  is F's run result, attributed in the text to run F-hills-20261115-045435-f62d553, under a
  fulltext label whose only locator is the paper. Right as worded; the label covers the first
  clause only. For the second verifier to judge.
- Suite: `pytest tests/test_claims_supersede.py` 7 passed (6 of the package, 1 of mine).

Wrong, and fixed in this session
- `supersede --to` overwrote the successor's `claim_meta.checked_by/checked_at` (289, 313, 430,
  624 from the seeder or claims_tracks, 862 from the lead of batch 13, all to kb-claims3). For
  the four machine-located siblings this recorded a reading that did not happen (the package's
  README says they were not read against their sources). Fix: kb/kbtool/claims_db.py no longer
  writes them (the supersedes event records the step); regression test
  `test_supersede_to_existing_keeps_successor_checked_by`; the five rows restored to the
  snapshot's values with one annotate event each (dry run kb-20261125-033655-43ee7ce, run
  kb-20261125-033703-3bd4386).

Not confirmed / differs
- The package's query counts 548 claims in the weak class today (run
  kb-20261125-033530-5a1ac43), not 543: five sampled claims (308, 467, 662, 673 of WQ; 720 of
  WB) were only annotated by claims3 and the query does not exclude claims3's own readings. The
  unread class is 548 - 5 = 543, as the package says; the query should exclude events by
  kb-claims3 before it is used again (HANDOFF).
- Not re-read by me: the 25 other sampled verdicts, the 12 other new claims, seed 805's
  pointers to A, D, F files. These go to the second fresh verifier (OPEN.md O6).

Verdict: claims3 is accepted with the repair above; O1, O2, O3, O5 closed; O4 in part; the
weak class stated as a known limit (OPEN.md O7).

## kb lead batch 17 (2026-11-25): the second KB-G3 verifier (verifier2) and its corrections

Package: tracks/kb/stage/KB-G3/verifier2/ and VERIFIER2.md (fresh helper of batch 15). KB-G3 was
signed on it, pass with reservations (coord/GATES.md; decision 0037 item 1). Checked by me from
the artefacts:
- The seven claims it finds not right as worded (781 item 1; 223, 574 stratum P; 145, 462, 553
  stratum M; 169 stratum Q): I read each at its source (lines in plan
  tracks/kb/lead_b17/plans/P1_verifier2.json). CONFIRMED all seven: 781 carries the brief's
  inference and [TO VERIFY]; 223 a pointer; 574 a cut predicate (L1140); 145 makes a mean and
  median a maximum (2605.04487 L2400-2402); 462 lacks its subject (L381); 553 is a [JUDGEMENT]
  under fulltext (I redid the algebra: right); 169 lacks its question (2507.18312 L240) and is
  filed under the wrong paper. Action: superseded by 882-888 (run kb-20261125-124220-191593e).
- C1 reservation (b), twelve abstract claims without a locator and with only their seed event:
  CONFIRMED, my query on snapshot 2f97258 returns exactly 706, 709-712, 715, 773, 774, 794-796,
  844 (run kb-20261125-124251-3855127, a2.json); after plan P1 none (OPEN.md O8).
- The pooled machine-located rate: CONFIRMED from the files, claims3/SAMPLE_VERDICTS.tsv WA 18/22
  and verifier2 tally.json (run kb-20261125-042240-6c19d72) M 10/13, 28/35 = 80.0 %, Clopper-
  Pearson 63.1-91.6 %; rest of W 20/21, 76.2-99.9 % (arithmetic check in this session with
  scipy, not a registered run). Written beside the mixed rate in OPEN O7 and EVIDENCE.md.
- C5 "marked PASS before the report existed": CONFIRMED; CHECKLIST C5 now cites VERIFIER2.md.
- Not acted on in this batch (HANDOFF): 741's locator (Spin_PBH.tex L1206), 428's author order,
  804 vs 805 treated alike, 313/430 wording debris, 864's "Jena", 877's mixed label, the O4
  claims (409, 447, 449, 450). Not re-read by me: the 33 other sample verdicts, the 60 item-1
  verdicts other than 781.

Verdict: verifier2 accepted; its WRONG items are corrected, its NOT CONFIRMED items are listed
above with what the track does about each.

## kb lead batch 37 (2026-11-27, short session): package claims5

Package: tracks/kb/claims5/ (helper of batch 35; decision 0049 item 6). It read at their stored
locators the 131 unread members of class T (machine-located claims that a track cites), wrote
plan P1 (114 verify, 13 supersede by new texts, 4 supersede to existing, 1 add), made snapshot
kb-20261128-bd57a33 and QA, and wrote one note per citing owner. Checked by me from the artefacts:
- Five verdicts drawn with my own seed 3720261127, stratified (3 of the 114 counted right, 2 of
  the 17 not right), read at their lines (run kb-20261128-025758-95806ac, show.txt):
  71 right (Spin_PBH.tex L894); 195 right (main_v3.tex L2395-2405); 5 right (MDPBH.tex L549);
  329 wrong_label (C's statement about the brief stored as fulltext; successor 926 labelled
  judgement, its two lines say what it quotes); 352 fragment (successor 931, L462-468).
  CONFIRMED all five. Two small reservations, not wrong verdicts: 71 opens with heading debris
  that I would have flagged borderline (the count does not change); successor 931 omits the hedge
  on its own line L468 (the integral should stop at equality, so the real correction is smaller):
  D is told in its note; 931 to be annotated in the next pass.
- Census: CONFIRMED by my own recount from claims5/work/verdicts_T.tsv and
  claims4/work/verdicts_TR.tsv (same run, census.json, fig_census.png read): 124/144 right as
  worded, Clopper-Pearson 95 % 0.794-0.913; claims5 part 114/131, 0.800-0.923; as rates.json of
  run kb-20261128-024452-cfc4954.
- Provenance (the check RISKS.md asks of every claims package): CONFIRMED with my own diff of
  snapshots fcd969d (claims4's last) and bd57a33 (run kb-20261128-025951-075cea6, provdiff.json,
  fig_provdiff.png read): 922 -> 936 claims, 14 new (923-936), none gone, exactly the 131 read
  claims changed, none outside the ledger, the supersede-to targets 910 and 638 unchanged,
  claim_links 68 -> 85.
- QA: CONFIRMED that work/QA_REPORT_after_P1.md is byte-identical to the report of run
  kb-20261128-024540-477cbc9 (verify PASS) and that db/current is bd57a33 with 936 claims;
  copied to kb/QA_REPORT.md.
- Figure fig_claims5_rates.png read: matches rates.json (panel a T census 124/144, claims4 R
  8/13; panel b by track). The label of the prediction line touches a marker, as the README says.
- Not re-read by me: the other 126 verdicts; the successor texts other than 926 and 931; claims4
  (batch 34) had no lead session of its own: its T part is inside this census, its C census (34)
  and R sample (13) were not re-checked by a lead. Decision 0049 item 6 asks for a second-agent
  sample of claims5's verdicts: next pass.

Verdict: claims5 accepted. Its notes are posted (six outbox files of 2026-11-28T02:58Z); OPEN.md
O7 carries the census and what remains.

## kb lead batch 56 (2026-12-02): packages tensor_sota and future_work; their claims 937-987

Reviewed from the artefacts (plans, results, run outputs, sources at the lines), not from the
packages' conclusions. Runs of this session: kb-20261202-054634-929d124 (R1), kb-20261202-054940-09a4e3e
(R2), kb-20261202-054331-38b1109 (claim sample), kb-20261202-055029-7484dd1 (Track B answer),
kb-20261202-054129-cde73e1 (ingest of the six sources), kb-20261202-053928-a33c161 (metadata).

**tensor_sota (claims 937-953).** Confirmed: the reference script reruns to the bit (R1: 29 numbers of
results.json with relative difference 0, modes.csv byte-identical); both figures read and they show what
journal entry 2 states (P_T/(2H^2/pi^2) - 1 between -0.62 and -0.68 per cent, on the Stewart-Lyth
correction to about 1.5e-4; r/(16 eps) - 1 about -1.7 per cent; tensor/scalar variance in K~_ij 482-529
just below 6/eps1). Predictions L1a-L1d were written before the run (journal entry 1) and judged as
written. Claims 937, 942, 945, 950, 951, 952 read at their lines: right as worded (942 with a
reservation: the thesis loses the a^4 between L566 and L568). Not confirmed: nothing I read contradicts
P1 (no published implementation of the tensor sources), but that is a negative over the papers read,
labelled so. Request of the package for E (claim 943, normalisation and sign of the tensor draw) stands;
Track E's G2T (signed 2026-12-01) fixed its own convention.

**future_work (claims 954-987).** Confirmed: run R reruns to the bit (R2: 139 numbers equal, both CSV
files identical); figure read (four panels as journal entry 3 says). The kernel check holds at the
source: 1804.08577 L322 closed form, L327-328 resonance and cutoff, L349 0.8222. The SRK finding holds
at the source and by my own expansion: with c1 = (1,0,0), beta1 = (1,0,0) and the printed
beta2 = (1,-1,0) (L827) the noise part of a step for additive b(t) is b I1 + b'(h I1 + I10) + O(h^2),
the exact integral is b I1 + b'(h I1 - I10) (I10 with E(I10 I1) = h^2/2, L846), so the printed sign
loses the order for time-dependent b and (-1,1,0) restores it [JUDGEMENT by derivation, VERIFIED by
run R]; E(I1^2) = h_n^2 at L845 against the sampling rule L853 is a misprint. Wrong and fixed here:
SURVEY.md F9 said AthenaK holds the source over the stages; that holds only for `noise = power`,
`mukhanov_sasaki` evaluates it at every stage (scalar_field_noise.cpp L66-68, L769-794; Track E's
request item 6); corrected in SURVEY.md with a dated note. Open item R-A4 (factor 4-5 against the
review's tails) settled below.

**Claims check (decision 0049 item 6 practice; a reading by the lead, who wrote none of 937-987).**
Seeded sample (run kb-20261202-054331-38b1109, seed 5620261202): strata fixed by id before reading
(linear tensors 937, 942, 945, 950, 951, 952; induced-wave kernel 958, 960; printed SRK 956; STOLAS set-up
967) and a seeded draw of six from the other fulltext claims (940, 981, 976, 986, 949, 971); 16 of the
51. Ledger `tracks/kb/lead_b56/work/verdicts.tsv`. Result: 14/16 right as worded (87.5 %), 958 right
with an incomplete locator (the prefactor 4 of P_h is at L202-203), 940 not right as worded (the USR
clause misreads L570; two numbers not at its locators). Prediction S1 (13 or more of 15) holds.
The draw recipe of arXiv:2502.06783 that Track E's audit rests on is in none of the 51; its claims
604, 824, 825 were read at main_V2PRD.tex L876-884: L880 reduces to dk^(3/2) = (2 pi)^(3/2) L^(-3/2),
L881 to (dk/sqrt(2 pi))^(3/2) = (2 pi)^(3/4) L^(-3/2); the two printed lines differ by (2 pi)^(3/4)
and the audit's factor is that of L881. 604 is right for L880 only and needs a successor naming both
lines; 824 (refuted) and 825 stand. Corrections applied (run kb-20261202-060745-dea329a, plan
tracks/kb/lead_b56/plans/plan_corrections.json): 940 superseded by 988, 604 by 989 (naming both printed
lines), 958 relocated with L202-203; every other claim row unchanged.

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## kb lead batch 62 (2026-12-02): package gauge_tt2; its claims 990-1006; three sources

Reviewed from the artefacts (script, run outputs, figures, sources at the lines), not from the
package's conclusions. Runs of this session: kb-20261202-105456-6a5b413 (rerun of run G),
kb-20261202-105443-7468e23 (ingest of the three sources), kb-20261202-105622-d021c8d (claim sample),
kb-20261202-105813-b3dcf57 (corrections), kb-20261202-105820-1298d16 (QA and snapshot); predictions in
JOURNAL entry b62-1, outcomes in b62-2 and b62-3.

**The gauge formula (run G, claims 1003, 1004).** Confirmed. I read gauge_check.py before trusting
it: part A builds the new metric from the transformation law g~_mn(y) = J^a_m J^b_n g_ab(x(y)) with
x = y + eps xi + eps^2 w and expands g0(t + eps xi0 + ...) and h1(y + eps xi) itself (L171-195); the
right-hand side of (9.1) is coded apart (L121-132); the Lie-derivative rule is not used on the
"exact" side, so the 1.9e-15 agreement is a test of (9.1), not of the rule against itself. The
rerun gives every number of gauge_check.json to the bit (only the wall time differs) and a
byte-identical figure; figure read: the scatter of panel 1 shows agreement at plotting scale only
(the 1e-15 residual is in the JSON), panel 2 shows I-T L191 on the E'E' term for u = 1, v = 1 and
v = 0.01, panel 3 the growth of the E terms with D1 = 0 and their decay with the residual gauge
fixed; the legend of panel 3 overlaps a curve (cosmetic, not fixed). Claim 1004 prints the
agreement range as "4e-11 ... 1e-7"; the run gives 7.0e-12 ... 1.4e-7 (annotated in the database).
Not confirmed by me: P4 of the package (Matarrese-Mollerach-Bruni) was not read by anyone; the
general rule rests on De Luca et al. (claim 996), which I read at its lines and found right.

**STOLAS and the review's factor (run S, claims 1005, 1006).** The numbers of both claims are in
stolas_kt.json of kb-20261202-092032-3a4a920 to the printed digits (n0 1.424, n* 4.470 against the
published 4.47 at L746's set-up, range 0.702-22.47 k0, sigma_lin 0.0954 for |n| <= 32 and 0.095 at
|n| = 31.03; UV fit over exact KT 4.34, 4.18, 3.89, 3.82; IR 12 against 16/5; kernel ratio 81/64 to
6e-12). Run S was not rerun (its script imports run R's module, rerun bit-identical in batch 56).
The package's request to withdraw the SURVEY.md F1 sentence on (2/3)^4 is carried out (dated, the
earlier wording kept in the text).

**Claims 990-1006, read at their locators (decision 0049 item 6 practice; a reading by the lead,
who wrote none of them).** Seeded sample, run kb-20261202-105622-d021c8d, seed 6220261202, strata
fixed by id before reading (G 996 general second-order rule; K 997 gauge of the radiation-era
kernel; S 992, 995 growth of the E terms in the synchronous gauge; L 998 STOLAS set-up; W 1000,
1001 well-posed formulations beyond GR) and a seeded draw of three of the other fulltext claims
(994, 991, 990): 10 of the 13 fulltext claims, plus the four judgement claims against the run
outputs. Ledger tracks/kb/lead_b62/work/verdicts.tsv. Result: 8/10 right as worded. 996 is right
but its locator began at L1737 while X_ij is defined from L1735 (relocated; GAUGE.md corrected
in two places). 1000 was wrong in one clause: beyond-Horndeski theories are "included in the
formalism" (L1219) and only "not looked at in our examples" (L1217), not "not treated"; and the
arXiv id it quoted is only in the bibliography (mybiblio.bib L4331): superseded by 1007. My
prediction S1 (at most one defect) failed. Three locators read in full beyond the printed lines:
2003.04327 L226 (the degeneracy of the pure-gauge and gauge-violating eigenvalues in standard
harmonic gauge, the "because" of 1001), 1912.00785 L303-318 (dsigma/deta = -(psi + 2 H sigma) and
sigma = -int a Psi / a, which vanish linearly at small x, so the printed T_sigma ~ -3 sqrt3/x^2 of
L179 cannot be the shear: 991 holds), 2606.07467 bibliography L4327-4331.

**Sources.** 2512.15704, 2006.03450, 1909.12708 ingested (run kb-20261202-105443-7468e23: all
three "ok", 1250 equation tags in the database after it, vectors for 89 chunks and 265 equations,
check clean); the remap touched only the locator rows of 994 and 995. 1909.12708 carries no claim yet.

**Defects found and what kb does.** (1) 1000 clause and quote: superseded (1007). (2) 996 locator:
relocated; GAUGE.md fixed. (3) 1004 range printed loosely: annotated, text kept (a judgement on a
run, the run's numbers are in the annotation). (4) Not fixed: the cosmetic legend of run G's panel
3. (5) Open in the package and not done by me: MMB's tensor part (P4), Tomikawa-Kobayashi, Atal et
al. (the origin of the factor 4 stays [TO VERIFY] there; not in the corpus).

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 63 (2026-12-02, kb lead): no helper package; Track E's items 2-5 answered by the lead

No helper package ran in this batch, so there is nothing to review from someone else's artefacts.
The lead's own work (tracks/kb/lead_b63/) is listed here so that a second reader can check it from
the artefacts: the script answers_check.py (four parts, our own calculations; nothing of a paper is
run), its registered runs kb-20261202-123217-e1aeeeb and kb-20261202-123256-f58e3a9 (the second
fixes a sign in the figure part only; parts F, T, C byte-identical), the claims plan and its apply
run kb-20261202-123455-d83296e (claims 1008-1013, 21/21 locator rows resolved), the QA and snapshot
run kb-20261202-123503-f6d37da (kb-20261202-cc21442), TRACK_E_ANSWERS.md and the post to E.

**Own defects found in this session.** (1) The figure part of the Artigas check used the momentum
sign the symbolic part had rejected; panel (d) showed disagreement; fixed before the cited run.
(2) Prediction T2 (pivot of PyTransport's Pz.png at the start of the run) was wrong: the source's
script screenshot puts the pivot at N_exit = 10; the outcome is judged against T2', written before
the registered run. (3) F2: FS's "eps_0 ~ 2e-3" matches eps/3 (the kinetic fraction), not eps; I
had predicted no quantity would match.

**What a second reader should check first.** The FS amplitude (part F of results.json): whether the
reading "(2 pi/L)^3 on the c2r output of Rayleigh amplitudes with <M^2> = 2P" is the only reading of
appendices.tex L56-120; the two variants given (1.18e-5 and 2.30e-5) bracket it. Track E's q0151 uses
1.303e-4 A, inside the bracket. The Artigas identity is gauge-general by construction of the test
(arbitrary A, B, psi, E); its sign convention rests on L604-606.

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 65 (2026-12-02, kb lead): no helper package; first fetch with the changed tool; Track E's f1_kernel, f8, f4 answered

No helper package ran in this batch. The lead's own work (tracks/kb/lead_b65/) for a second reader:
the fetch record (JOURNAL b65-1 prediction committed as 3a5e748bc before the call; b65-2 outcome: one
id, stored, then three more, no marker), the ingest run kb-20261202-162531-32128e1 (ok 4 of 4), the
check script answers_check.py and its run kb-20261202-163351-f69ab0a (the first attempt
kb-20261202-163336-2c2bc19 failed at a figure label; its numbers were never used), the claims apply
run kb-20261202-163713-3f07d7f (claims 1014-1022, 25/25 locator rows resolved, others unchanged), the
QA and snapshot run of this session, TRACK_E_ANSWERS.md and the posts to E-stoch-inf and orch.

**Own defects and failed predictions.** (1) P-A2 as first written put the ratio to Pi-Sasaki's L517
within 5e-2 of 1 at s >= 6; amended before the script with the 1/s expansion (0.6-0.8 at s = 6),
which held (0.783). (2) P-A3 near infrared refuted: the erf form is reached (0.9) only for kappa >~ 6
Delta, not 4 Delta. (3) P-A4 refuted: the broad-peak quadrature is 0.79-0.81 of L539 (band 0.85-1.15)
and 0.42-0.43 of L759 (band 0.45-0.62); the cause I name (leading-order kernel at s ~ 5-8) rests on
part A2 of the same run, which measured the kernel alone. (4) Figure label (mathtext) failed the
first run.

**What a second reader should check first.** (a) That T_uv and T_st in answers_check.py are the
source's L268-269 and L331-336 (typed by hand; the narrow-peak ratio reaching 0.99 at kappa = 0.6 for
Delta = 0.05 is a consistency check of both against (Omega4)). (b) The claim that (Omega11) L759 is
a slip: it rests on the quadrature at one width (Delta = 1.5) and on L522-541 of the same paper.
(c) The F1 bound on phi0 uses the de Sitter peak location 3.138829 k0; the real-background shift of
the peak location was not computed (f4 reports the amplitude shift only).

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 67 (2026-12-02, kb lead): no helper package; decision 0077 item 1(i) and Track E's f12 request 6

No helper package ran in this batch. The lead's own work (tracks/kb/lead_b67/) for a second reader:
the fetch record (JOURNAL b67-1, b67-3: four calls, one id each, all stored, no marker), the band
check script band_check.py and its run kb-20261202-181259-56bceba (figure fig_band.png, read), the
ingest run kb-20261202-181708-9e6173d (ok 4 of 4), the claims apply run kb-20261202-181934-7ff60d8
(claims 1023-1026, 15/15 locator rows resolved, others unchanged), the QA and snapshot run of this
session, TRACK_E_ANSWERS.md, F12_ANSWERS.md and the posts to E-stoch-inf and orch.

**What the session found that changes another owner's text.** (1) The id in Track E's SPEC and
request was wrong: 2506.11797 is the InflationEasy code paper; "USR on the lattice II" is 2506.11795,
and it and paper I (2410.23942) were already in the store, so SPEC section 1's "neither is in the
corpus" is wrong. (2) Track E's f12 README writes (6/5) f_NL = +N_I N_J N_IJ/(N_K N_K)^2; Lyth-Rodriguez
and Vernizzi-Wands use the opposite sign convention. (3) astro-ph/0511041v4 shows mass ratio 12, not
9; Vernizzi-Wands attribute 1/9 to it.

**Own defects and failed predictions.** (1) P-B1 held only by its refutation bound: the |m| = N/2
shell mean is 43.81, below the expected 44-46; the reading "45 = the spherical Nyquist shell" is
therefore a JUDGEMENT within 3 per cent, not an identity. (2) P-K1 miscounted the locator rows (13
predicted, 15 written). (3) The first locators of the answers file for SG's Zenodo, divergence and
convergence lines were off by 2-6 lines and were corrected before the post.

**What a second reader should check first.** (a) The binning assumption of band_check.py (unit-width
shells in |m| with the binned mean of k_eff, from InflationEasy L313): the code itself was not read.
(b) The sign statement against README L119 (Lyth-Rodriguez L445-450, L469-475). (c) That the large-NG
model's box and joins are really printed nowhere: SG, P1, P2 and IE were searched for 512, box, tanh,
N_pts and the CR phase; the Zenodo data package was not read.

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 68 (2026-12-02, kb lead; decision 0078 items 2 and 3)

**No helper package** finished since batch 67; nothing to review from helpers. This session's own
work, for a second reader: tracks/kb/lead_b68/ (DRAWS.md, DATA_PACKAGE.md, scripts, figures).

**Established.** (1) Paper B (2512.14649) and its draw recipe (2502.06783) prescribe one complex draw
per pair +-k with the complex mode function, for the slice and the kicks (B L121, L297, L308-312,
L375, L486; recipe L463-465, L852-856, L869-873); paper A's general formula (2401.08530 L452-463)
reads as two independent draws; STOLAS (2405.10692 L340) states the real part is the right cross-
correlation; InflationEasy (2506.11797 L235-242) is the one-draw complex reading; no text mentions a
net momentum. (2) Registered check kb-20261202-201348-3b45c32: at sigma = 1 the one-draw box-mean
momentum is 0.49-0.60 of the local momentum density (formula and 16^3 Monte Carlo agree within 0.5
s.e.); two draws give 0 within 0.001; one-point moments identical; the modulus reading changes
<phi Pi> by sqrt 2. (3) The data record of 2604.03628 (run kb-20261202-201609-dfa5875): one archive,
paper_figures_dataset.zip, 140 MB; contents not listed. (4) Claims 1027-1031 (run
kb-20261202-201713-846abfc), QA and snapshot kb-20261202-89ac8f9 (run kb-20261202-201725-089c87d).

**Own defects and failed predictions.** M2's scatter bound (0.073, not 0.1-0.2); Z1 and Z2's grouping
clause (one archive); K/Q row counts off by one (16, 1461). The InflationEasy reading rests on the
hermitian completion being implicit in "inverse DFT to the real-space field" (JUDGEMENT; the code was
not read). Frolov 2008 (the LATTICEEASY bug that 2102.06378 and 2506.11797 cite) is not in the store.

**What a second reader should check first.** (a) That paper B L121's "same Fourier hemisphere" and
L297's "hermitian" really mean one draw per pair and not two draws restricted for the statistics
statement only (read L112-128 and L297-312 together). (b) The sign and size of Im(u udot*) in
momentum_mc.py against an independent mode function. (c) Paper A L452 against L432-436: whether "+
c.c." with alpha over all k was meant as the two-draw form.

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 69 (2026-12-02, kb lead; decision 0079 item 5)

**No helper package** finished since batch 68; nothing to review from helpers. This session's own work, for a
second reader: tracks/kb/lead_b69/ (PACKAGE.md, scripts/zenodo_archive.py, scripts/read_package.py), journal
b69-1..4, runs kb-20261202-202907-264e506 (download), kb-20261202-203242-e1816f2 and
kb-20261202-203428-736a35b (extractions), kb-20261202-203720-367fd47 (reading, figure looked at),
kb-20261202-203954-c43d407 (disk).

**Established.** (1) The archive is what the record says (size and md5), CC-BY-4.0, 1119 safe members, stored
read-only in kb-data/raw/zenodo_19387301/; 49 members extracted and read, nothing executed. (2) It holds the
background of every row as tables, the box of every run, the tree-level and lattice P_zeta, the semi-analytic
and lattice Omega_GW after reheating, and raw inflation-era tensor arrays. (3) The large-NG joins are all
0.200 wide; anchor phi = 3.5, dphi/dN = -0.113137, 7 e-folds before N_in, V(3.5) = 3.17675e-9 in every row;
512^3, L = 10/m, k_IR = 0.159 k_ref. (4) Track E's reconstruction agrees with the package's tree-level spectra
to 1.0013-1.0028 (Case I) and 0.978-1.083 (large NG) over [0.3, 3] k_peak; E's fitted width 0.2069 is 3.5
per cent wider than the paper's and absorbs E's other differences (anchor, eps, V, Delta N).

**Own defects and failed predictions.** A4 (I expected no inputs; the background tables give them). B5 (the
inflation-era arrays with the code paper's formula sit about 1e7 above the appendix figure: the figure's
normalisation is not in the package; the raw values passed to E are flagged as unusable for amplitude).
The eta_H used for the joins comes from finite differences of dphi/dN at 0.01 e-fold spacing (20 points per
width); the H(N) route was computed but not compared in the fit (JUDGEMENT: both agree by the figure).

**What a second reader should check first.** (a) That `-3` in the file names is log10 of the tree-level
peak (the notebook's legend loop and the -3 peak at 0.995e-3 say so). (b) The notebook's k alignment (peak
ratio of the 1e-4 run) against the physical k_ref (1.9 and 4.2 per cent apart) before E compares lattice k.
(c) The appendix normalisation: the factor between spectraGW.dat and the figure.

**Gate.** kb has no open gate (KB-G0 to KB-G3 signed, coord/GATES.md); nothing here changes them.

## Batch 74 (2026-12-03, kb lead; decision 0085 item 3(c))

No kb helper package ran in batch 74 and none was left unfinished by an earlier session (worktree clean at
22:14Z, last lead batch 69): nothing to review from artefacts. The session's own work is the novelty search
for findings F1 and F2 (`tracks/kb/novelty_f1f2/NOVELTY.md`): predictions JOURNAL b74-1 (committed 759d059be
before any query), 35 INSPIRE queries, nine sources fetched (eight e-prints, one PDF), runs
kb-20261203-222737-1a856f2 (query table and figure; ingest), kb-20261203-223537-fdab0df (claims 1032-1046),
kb-20261203-223547-3f82ab3 (QA, snapshot kb-20261203-84422b5, disk reading). Verdicts F1 PARTLY, F2 PARTLY.
A second reader for NOVELTY.md is owed (decision 0009: a result that matters is checked by a second agent):
given the query answers, the sources and claims 1032-1046, not the verdicts. Gates: KB-G0 to KB-G3 signed
(coord/GATES.md); the stage packages are unchanged this session.

## Batch 78 (2026-12-06, kb lead; decision 0090 item 5)

No kb helper package ran since batch 74. None was left unfinished (worktree clean at 13:53Z, last commit
19b157812 of batch 74), so there was nothing to review from artefacts. The session's own work is the
literature reading on the zero-point energy (`tracks/kb/zero_point/ZERO_POINT.md`):
- predictions JOURNAL b78-1, committed d76e5d839 before any query or source line;
- ten INSPIRE queries and six e-prints fetched, one per call;
- 22 sources read at source lines;
- runs kb-20261206-140425-180e0f3 (table, figure, ingest), kb-20261206-140836-f42fa61 (claims 1047-1069) and
  kb-20261206-140846-4be8630 (QA, snapshot kb-20261206-3a8816e, disk).

Verdict: the published practice is to leave the vacuum energy in the box average. The Friedmann codes put it
into H on purpose. The NR codes leave it as a second-order constraint violation, and act if at all by a
restricted band. No counter-term and no printed size were found.

A second reader of ZERO_POINT.md is owed (decision 0009). It should be given the sources, the locators and
claims 1047-1069, not the verdicts. The second reader of NOVELTY.md (batch 74) is still owed too.

Gates: KB-G0 to KB-G3 are signed (coord/GATES.md); the stage packages are unchanged this session.
