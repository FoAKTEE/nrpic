# JOURNAL of kb

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T14:05Z  session kb-lead (wave 1)  commits 29f15a1..(see end of entry)  runs (see end of entry)

Lead of owner kb after three helpers (K0-K1, papers K2-K3, code K6-K7). Their own journals,
with all their predictions and outcomes, are in `kb/JOURNAL.md` (sections "K0-K1 helper",
"K2-K3 helper", "K6-K7 helper"). This entry holds the lead's independent checks of their
artefacts and the KB-G1 package.

### Predictions of the lead's checks (written before any of them ran)

- L0 suite: `cd kb && .venv/bin/python -m pytest` passes all 107 collected tests on
  29f15a1. Refuted by any failure or error. (Run before this entry was written: 107 passed;
  recorded here as the first observation, not as a prediction.)
- L1 manifests: my own extraction (awk, not kbtool) of brief lines 2543-3226 and 3234-3296
  gives 684 arXiv rows (priority 3/2/1 = 47/160/477) and 63 repositories, with id sets equal
  to `kb/manifests/arxiv.tsv` and `github.tsv`. Refuted by any count or set difference.
- L2 store: an independent scan (my own script, reading only directory names, the meta
  records and the bytes of source.bin) finds 684 of 684 manifest ids with a store directory,
  683 with a gzip TeX source or gzip tar and a sha256 equal to the meta record, and
  gr-qc/9412071 as gzipped PostScript. Refuted by any other missing id, or a sha mismatch.
- L3 rerun of `kb verify-downloads` (registered): ok 683, problem 1 (gr-qc/9412071),
  missing 0, failed 0, extras >= 18 (other sessions may add more). Refuted by other counts.
- L4 database: `papers` has 701 rows (676 ok, 23 review, 1 pdf, 1 failed); all 47
  priority-3 ids present with parse_status ok or review; `db/current` contains the code
  tables (64 repositories, 3454 params). Refuted by other counts or a current snapshot
  without code tables.
- L5 equations of 2611.12831: my own count of numbered display lines in the flattened source
  (equation/align/eqnarray/gather/multline without star, minus \nonumber/\notag lines,
  subequations counted as their sub-lines) equals the number of equation rows with a number
  in the database for that paper, and the largest number in the database equals that count.
  Refuted by a difference of more than 1.
- L6 bibliography: for 2611.12831 and 5 papers drawn with seed 20261115 among those with a
  .bbl, the stored entry count equals my own count of `\bibitem` in the .bbl. Prediction:
  at least 5 of 6 equal. Refuted by 2 or more differences.
- L7 parameters: my own grep of `pin->` calls of Get*/GetOrAdd* in the upstream AthenaK clone
  (src/) is within 5 % of the helper's 1165 ParameterInput calls; and three parameters read
  by hand in the source (`<z4c> damp_kappa1`, `<particles>` one NRPIC option, `<time> cfl_number`)
  have the default and line that the params table holds. Refuted by a >5 % difference or
  any default/line mismatch.
- L8 upstream watch: the stored bare mirror of the watch run holds 124 branch tips with
  main at c5a0d7f9155a; `git grep -i -E "tmunu|deposit"` over src/particles of every tip finds
  nothing; `git grep ADM` over src/particles of particles_gr finds at least one line.
  Refuted by a hit for tmunu/deposit or no ADM hit on particles_gr.
- L9 links: `kb link check` reports 25 of 25 pass.

### Outcomes L0-L9 (lead checks of the helpers' artefacts)

- L0 held: 107 passed on 29f15a1 (`cd kb && .venv/bin/python -m pytest`).
- L1 held: awk extraction of brief lines 2543-3226 and 3234-3296 gives 684 rows (47/160/477),
  684 unique ids, 63 repositories; both id sets equal `kb/manifests/*.tsv`
  (script `scratch/kb/lead/`, commands in this entry's session log).
- L2 refuted as worded, substance held: 684 of 684 manifest ids are in the store, all 684
  sha256 equal the meta records; 682 are gzip (654 tar, 28 single file), gr-qc/9412071 is
  gzipped PostScript, and 2201.03458 is a PDF (arXiv served no TeX; source_kind pdf, which
  verify-downloads counts as ok). My prediction had forgotten the PDF case. 18 extras.
- L3 held: run kb-20261115-140336-29f15a1: ok 683, problem 1 (gr-qc/9412071), incomplete 0,
  failed 0, missing 0, extra 18; GitHub 63 ok. Exit code 1 is the documented "problems
  present" code.
- L4 held: kb.sqlite and db/current (kb-20261115-5ba1ab3.sqlite, schema 5) both have 701
  papers (676 ok, 23 review, 1 pdf, 1 failed), priority 3: 45 ok + 2 review; 64 repos,
  3454 params, 305733 symbols, 157184 code chunks; impl_links 25 claimed; claims 0;
  embeddings 0. Note: the code helper named kb-20261115-c8703d7 as db/current, but the
  papers helper's later snapshot kb-20261115-5ba1ab3 is current and holds both.
- L5 held: 2611.12831 has 139 numbered display lines by my count (comment-stripped
  main.tex; 80 equation, 35 align, 1 align*), the database has 139 numbered rows (1..135,
  A1, A2, B1, B2); ordinal 1, 10 and 40 carry the same labels in both
  (eq:adm-metric, eq:klimontovich-distribution, eq:lorentz-force).
- L6 held: 6 of 6 equal. 2611.12831: 137 stored = 137 distinct cited keys (139 .bib
  entries); 2002.05177 99, 1109.2314 136, 2207.03125 62, 2504.15978 77, 2607.20423 96
  (stored = \bibitem count; draw seed 20261115 among 408 papers with one .bbl).
- L7 held: grep finds 1172 call sites of Get*/GetOrAdd*/Set*/DoesParameterExist/
  DoesBlockExist outside parameter_input.{cpp,hpp} in upstream AthenaK src/ against the
  helper's 1165 ParameterInput calls (0.6 %). By hand: `<z4c> damp_kappa1` default 0.0 at
  src/z4c/z4c.cpp:131; `<time> cfl_number` (no default, GetReal) at src/mesh/build_tree.cpp:302
  and :496; `<particles> triad` default "symmetric" at athenak/src/particles/nrpic.cpp:82
  (this tree, main); all equal to the params table rows.
- L8 held: the watch mirror (kb-data/raw/watch/IAS-Astrophysics__athenak/20261115T132754Z.git,
  read with git, user and system configuration off) has 124 refs, main c5a0d7f9155a;
  `git grep -i -E "tmunu|deposit"` over src/particles of all 124 tips: 0 lines;
  `nrpic|vlasov` anywhere under src/ of all tips: 0 files; `ADM` in src/particles of
  particles_gr 8b04c1a8589d: 15 lines in boris_gr.cpp, 25 in gca_gr.cpp, 47 in hamiltonian_gr.hpp.
- L9 held: `kb link check`: 25 links, 0 with problems.
- Figures inspected (Read): fig_inventory.png (STALE: still the 11:28 state, 57 of 684;
  regenerated, see below), fig_papers_k2.png (fine; the legend of the lower-right panel has no
  swatch for "arXiv id", cosmetic), fig_citations_k3.png (fine; diagonal of the group matrix
  dominant, G20 strongest), fig_code_repos.png, fig_code_params.png (the P4 threshold label
  overlaps the first bar, cosmetic), fig_code_watch.png (fine).

### Defects found by the lead and fixed

- D-L1 `kb export` dropped the heading of a section whose text begins with a subsection
  ("3 Numerical tests" of 2611.12831). Test `kb/tests/test_export_headings.py` failed before
  the fix (heading absent) and passes after it (`kbtool/papers_cli.py`, ancestors printed).
- D-L2 the inventory figure was stale. Run kb-20261115-140838-29f15a1 passed a `.png` name and
  the script appended `.png`/`.pdf` (stray files removed by name); run
  kb-20261115-140851-29f15a1 wrote kb/reports/fig_inventory.{png,pdf}: 683 of 684, 18 extra,
  inspected.
- D-L3 (found while building the KB-G1 table) equations written with shorthands that are
  defined through an alias of \newcommand (`\newcommand{\nc}{\newcommand}` then
  `\nc{\beq}{\begin{equation}}`) are not found: 1908.05683 has 2 numbered rows in the database,
  1711.06681 has 1. Scan (scratch/kb/lead/alias_scan.py): 8 papers define such an alias
  (1410.3808, 1607.00381, 1711.06681, 1901.04498, 1908.05683, 2105.05208, 2312.12499,
  2509.05124).

### Prediction L10 (before the fix of D-L3 and the re-ingestion of the 8 papers)

My own count (scratch/kb/lead/eqcount_alias.py: shorthands substituted, then eqcount.py) of
numbered display lines in the main file: 1711.06681 19, 1908.05683 7, 1607.00381 25,
2105.05208 150, 1410.3808 72, 1901.04498 0. After the fix and `kb ingest arxiv --id` of the
8 papers, the database holds these numbers of numbered equation rows for these six; 2312.12499
at least 71 (it also \inputs files my count does not follow); 2509.05124 no prediction (its
equations are in \input files). Refuted if any of the six differs by more than 1, or if the
full test suite fails.

### Outcome L10

Held. Run kb-20261115-141159-bf9c30f (8 papers, 17.9 s): numbered equation rows 1711.06681
19 (was 1), 1908.05683 7 (was 2), 1607.00381 25 (was 20), 2105.05208 150 (was 14),
1410.3808 72, 1901.04498 0, 2312.12499 71 (was 57); 2509.05124 still 0.

### D-L4 and prediction L11

2509.05124 has 0 equations because its shorthand `\bea` stands for TWO environments,
`\begin{equation}\begin{aligned}`; `env_aliases` accepts a body of exactly one \begin or
\end. Scan (scratch/kb/lead/composite_scan.py): 20 papers use such composite shorthands in
their body (1707.00537 120 uses, 1905.06300 116, 1912.05399 103, 2101.05741 120,
2402.08642 115, 2509.05124 125, ...; stochastic-inflation groups mostly, which Track E reads).
Counts before the fix: scratch/kb/lead/l11_before.txt.
Prediction: after accepting bodies made only of \begin/\end commands and re-ingesting the 20,
every paper with at least 10 uses gains a number of equation rows within 10 % of its use
count of the shorthand (one equation environment per use), and each of the 20 gains at least
one row; nothing else changes (suite passes). Refuted otherwise.

### Outcome L11

Refuted as worded, substance held. Run kb-20261115-141358-9043e03 (20 papers, 15.6 s). 15 of
20 gained exactly or within 1 their use count (1707.00537 0 -> 120 rows, 2509.05124 0 -> 124,
2402.08642 0 -> 115, 1905.06300 +115 of 116, 2101.05741 +119 of 120, ...). Five were outside:
2311.03281 gained 27 for 19 counted uses, and 2404.15416, 2410.13683, 2605.11096, 2611.15050
gained 0 for 1 counted use. The fault was my scan: it concatenated all files of a paper and
split at the first \begin{document}, so uses in files listed before the main file were not
counted and a definition in a file listed after it counted as a use. A second count after the
fact (grep over all files, comments and definitions excluded): 2311.03281 has 27 uses
(= gain 27); the four others have 0 (= gain 0). The fix itself is not in question; my
prediction instrument was.

### Session summary (kb lead, 2026-11-15T14:30Z)

Commits 29f15a1..(package commit). Runs: kb-20261115-140336-29f15a1, -140838-29f15a1,
-140851-29f15a1, -140919-29f15a1, -141159-bf9c30f, -141358-9043e03, -141457-b2e57be,
-141500-b2e57be, -141630-b2e57be. Helpers' journals: `kb/JOURNAL.md` ("K0-K1 helper",
"K2-K3 helper", "K6-K7 helper").

- did: rechecked the three helper packages from their artefacts (L0-L9); fixed the export
  headings, the \nc alias and the composite-shorthand defects with tests written first
  (L10, L11) and re-ingested 28 papers; regenerated the stale inventory figure; wrote the
  KB-G1 package (FIRST_QUESTIONS.md with nine answers and file:line locators, EVIDENCE.md,
  OPEN.md, priority3_ingestion.tsv); ten outbox files; inbox acknowledgements; snapshot
  kb-20261115-f2fcda5; `kb status --write-state`.
- found: the helpers' numbers hold where I could recount them (manifests, store hashes,
  verify counts, 2611.12831 equation numbering, six bibliographies, parameter calls, the
  upstream watch, 25 links). The quality score does not catch silently missing equations:
  1707.00537, 2402.08642 and 2509.05124 had 0 equations with status ok. 2611.12831 states no
  numerical Z4c damping or gauge parameter and no number of filter passes, no code
  availability, no performance numbers, and does not mention cosmology or tidal effects.
- evidence: journal entries above; `kb/reports/fig_inventory.png`,
  `kb/reports/fig_lead_equations.png` (inspected).
- changed my mind about: the parse score as a gate for "ingested". It measures structure,
  not completeness; K9 needs an independent equation count on drawn papers.
- procedural: one probe of stub exit codes wrote a temporary error file under /tmp (removed
  at once); CLAUDE.md asks for scratch/kb/tmp. The REPORT.md the task named for the stage
  package was refused by this session's file-write guard, so its content went into
  EVIDENCE.md (criteria, runs, compute) and OPEN.md (gaps, stages that remain).
- open: K1 metadata, K4, K5, K7 module descriptions, K8, K9, K10, K11 scheduler; five
  kb-requests from tracks A, B, C, E (inbox_acks.txt); 12 unexamined C3 discrepancies.

## 2026-11-15T18:10Z  session kb lead, wave 2 (review of serve, claims, embed; packages)

Merged main (3b8a5c9). Helpers' journals: `tracks/kb/served/JOURNAL.md`,
`tracks/kb/claims/JOURNAL.md`, `tracks/kb/embed/JOURNAL.md`. My checks are W1, W2, ...;
predictions before each run, outcomes after.

### W1 prediction: kb test fixture without NRPIC_HOME

Defect confirmed first: `pytest -x` without NRPIC_HOME stops at `tests/conftest.py:89`,
AttributeError: `nrpic_fetch_arxiv` has no `unpack` (main's f9ab6c7). Fix: the fixture loads
the worktree's own `harness/bin/nrpic-fetch-arxiv` and a shim `fetch_unpack` mirrors
`fetch_source`'s layout (check_eprint + safe_extract; a refused blob is stored as main.tex as
in wave 1). Prediction: the whole suite passes without NRPIC_HOME, with as many tests as the
embed helper counted with it (174). Refuted if any test fails or the count differs.

### W1 outcome

Held. `pytest` in kb/ without NRPIC_HOME: 174 passed (32.9 s); `kb/serve_tests.py` 6 OK.
The fixture now reads `harness/bin/nrpic-fetch-arxiv` of the worktree (`tests/conftest.py`).

### W2 prediction: independent recheck of the serve locator check (run kb-20261115-154906-f19880f)

My own checker `tracks/kb/analysis/lead_checks/w2_serve_check.py` (no kbtool or serve code;
own number extraction, TeX variants 10^{-3}, percentages) reads the helper's 330 statements and
the raw store. Expected: all 372 locators lie inside their stored files; of the 13 statements
the helper flags with a number not found, I flag at least 10 too; at most 5 statements the
helper calls "all numbers in the cited lines" get a missing number from me. Refuted if any
locator is outside its file or more than 5 helper-exact statements fail my check (their
matcher too lenient). Reading sample (12 statements, seed 20261116, my reading of the cited
lines): at least 10 supported as worded; refuted below 9.

### W3 prediction: the lead's equation counter after the fix

`eqcount.py` no longer drops an empty last row after a trailing `\\` and counts multline as
one line. On the helper's synthetic probe (run kb-20261115-155344-596b4ce, 16 labels up to
z5 = 16) it must give 16 numbered lines; on my synthetic probe
`scratch/kb/tmp/w3probe/probe_multline.tex` pdflatex must give a0 = 1, m1 = 2, a1 = 3,
a2 = 6 and the counter 6. Refuted by any other number.

Procedural, W2: the first registered run kb-20261115-181519-d78b8d4 received the literal
string `$NRPIC_RUN_DIR` as output directory (my quoting; nrpic-run does not expand it), so
its files landed in a directory of that name in the worktree. They held paper text (reading
sample), were never committed and were deleted; the manifest stays on record. The script now
takes its output directory from the environment; rerun below.

### W2 outcome (run kb-20261115-181544-94f68f2; rows.tsv, summary.json, sample.txt in its scratch directory)

- Locators: held. 372 of 372 locators lie inside their stored files (my own line count).
- Number verdicts: refuted as worded, and the cause is my instrument. 24 statements the helper
  calls "all numbers in the cited lines" fail my check. I read 16 of them at the source: in
  all 16 the helper is right and my extraction or matcher is wrong (percent and rounding forms:
  0.9 vs "90\%", 22.5 vs "22.536", 0.226 vs "0.2260", 0.001 vs "0.1\%", 0.1 vs "10^{-1}";
  single-line locators inside the text taken for numbers: 854, 785, 631, 606, 462, 509, 506,
  808; an arXiv id fragment 0110561). For the manual entries (errata of C, D) the helper checks
  the hand-written expected values, not every number of the statement, so the tracks' own
  values (D's 2.59, 9.2, +45/+14 per cent; C's corrected 0.45, 0.52) are rightly not sought.
- Of the helper's 13 "number not found": 12 confirmed by reading (track-derived or eye-read
  values, a truncation 0.98 of the printed 0.988, a range read as numbers). One is wrong:
  BKRS collision_deep, 1804.02911 `mnras.tex:762` prints "about 5-7 \%", so 0.07 IS at the
  locator; the draft answer to F says otherwise and is corrected before posting.
- My matcher also has one false positive (an exponent alone matched: 4.0e-3 "found" via
  2.40464 x 10^{-3}); the helper rightly flags 4.0e-3 as not printed.
- Reading sample: held, 12 of 12 statements supported by the cited lines as worded
  (2508.10070 x2, 2404.16270 x2, 1604.06065, 2403.15126, 1901.04498, 1804.02911, 2609.14218 x2,
  2402.02178, 2507.18312).
- Also confirmed: the claim id ranges in the nine drafts equal db/current (A 1-170, B 171-228,
  C 229-303 and 304-331, D 332-420, F 421-452, core 453-602, E 603-609, C errata 610-618); the
  six fetched papers have status ok and their source.bin hashes equal the records; the two watch
  snapshots (13:27:54Z, 15:46:46Z) have the same 124 tips and main c5a0d7f. By my own count of
  numbered environments in 2502.06783 `main_V2PRD.tex`, line 320 lies in equation 23
  (label eq:eqInitialConditions, starting line 317) and equation 17 is eq:Bardeen (line 248),
  the definition of Psi_G, which may be what E's "(17)" refers to.

### W4 prediction: independent recount of the claims helper's QA numbers (snapshot kb-20261115-621430e)

Own SQL and counter (`w2_claims_check.py`), read-only. Expected: papers not ok 25 (review 23,
pdf 1, failed 1); bibliography entries with an arXiv id 38775 of 64712 (59.9 %); distinct
(citing, cited arXiv) edges 38406 with 5700 inside the corpus (14.8 %); claims fulltext 507,
to_verify 73, judgement 37, background 1, statuses checked 29, located 516, partial 33,
unlocated 39, unresolved 1; no arXiv id stored in two versions. C8: on the sample papers whose
source is one .tex without \input, my counter equals the database wherever the helper counted
no shorthand macro (my counter expands none). Reading audit of 10 unchecked fulltext claims
(seed 20261116): at least 9 supported. Refuted by any other count, a difference on a
shorthand-free single-file paper, or fewer than 8 supported claims.

### W4 outcome (run kb-20261115-181916-08ebad9)

- Counts: held exactly. Not ok 25 (review 23, pdf 1, failed 1); 38775 of 64712 bibliography
  entries with an arXiv id (59.9 %); 38406 distinct citation edges, 5700 inside the corpus
  (14.8 %); claims fulltext 507, to_verify 73, judgement 37, background 1; statuses checked 29,
  located 516, partial 33, unlocated 39, unresolved 1; no id stored in two versions.
- C8 third count: held. 36 of the 41 sampled papers are one .tex without \input; my counter
  equals the database on 30, and all 6 differences are papers where the helper counted shorthand
  macros (1105.5280, 2102.05690, 2208.05018, 2209.02735, 2311.17644, 2410.17987), which my
  counter does not expand. Every shorthand-free single-file paper agrees (the corrected counter
  gives 63 for 2408.09964, the trailing-row case).
- Reading audit: held, 9 of 10 supported (claims 125, 127, 205, 254, 311, 389, 396, 555, 600).
  Claim 193 is a parser fragment: its text is only `purely by shot noise" (2234-2238)`. Cause,
  checked in the parser and by a test that fails without the fix: B's bullet wraps onto a line
  starting with `|Q_ij|`, which `claims_parse.units` took for a markdown table row, flushing the
  bullet. Fixed (a continuation inside a bullet or paragraph is a table row only if it also ends
  with `|`), test `test_bullet_continuation_starting_with_pipe_is_not_a_table_row`. Claim 193
  itself stays as it is until the next seed (ids are frozen; no rebuild).
- astro-ph/0003278 (0 sections): flat.tex has `\section` at its lines 61 and 124 and an abstract
  environment, but doc.json has no section, no abstract and one equation (status review, score
  0.56). The cause lies in the K2 extractor and is not established here; listed as open.

### W3 and W5 predictions

W3 as written above (counter 16 on the helper's probe; pdflatex a0 = 1, m1 = 2, a1 = 3,
a2 = 6 and counter 6 on mine).

W5, independent recheck of the embed helper (`w2_embed_check.py`, read-only on db/current):
my own rescoring of their registered top-10 lists (chunk -> paper and flat range from the
database, -> source lines by my own bisection of sourcemap.json) gives the same hits@10 per mode
(ten: text 4, vector 4, hybrid 5; K9: text 21, vector 17, hybrid 23), at most one different per
mode (boundary rounding of the line map). Vectors: one model, dimension 384, 43398 chunk and
54259 equation vectors, 0 owners without a vector, 0 vectors without an owner, norms 1 within
1e-3; model weights sha256 equal to kb/EMBEDDING.md. Tags: of 18 sampled tagged equations (2 per
tag) at least 14 correct by my reading. Refuted by any larger difference.

### W3 outcome (run kb-20261115-182232-85883d1)

Held. pdflatex on my probe: a0 = 1, m1 = 2, a1 = 3, a2 = 6 (multline one number, trailing
empty align row numbered); the corrected counter gives 6. On the helper's probe the labels are
those of run kb-20261115-155344-596b4ce and the counter gives 16.

### W5 outcome (run kb-20261115-182238-b86d2b5)

Held. My rescoring equals the helper's hits@10 in every mode with no disagreement on any
question (ten: text 4, vector 4, hybrid 5; K9: text 21, vector 17, hybrid 23). One model
(bge-small-en-v1.5@5c38ec7), dimension 384, 43398 chunk and 54259 equation vectors, 0 missing,
0 orphaned, norms 1 within 1.3e-7; weights sha256 equal to kb/EMBEDDING.md. Tag counts by tag
sum to 1147 over the 1140 tagged equations. Reading 18 sampled tagged equations: 16 correct;
wrong: 2110.11720 (3) total Hamiltonian functional tagged hamiltonian_constraint, and
2009.08715 (31) a noise correlator tagged langevin (the v2 rule meant to exclude correlators
misses this form); borderline-correct: 2110.00893 (25), the deconvolution of the deposit window.

### W6 prediction: loading the serve helper's 70 uncovered statements into K8

Inputs: checked.jsonl and k8map.tsv of run kb-20261115-154906-f19880f (the registered check;
the claims tables have not changed since: 618 claims in kb.sqlite and db/current).
`kb/serve_locate.py sync-k8` under the writer lock. Dry run first: added 70, covered by K8 258,
no locator 2, removed 0, nothing written. Real run: the same counts, new claim ids 619-688
consecutive, 688 claims after, labels of the added rows as in the helper's summary (fulltext 24,
to_verify 44, judgement 2). Refuted by other counts, gaps in the ids, or any change to claims
1-618.

### W6 outcome (dry run kb-20261115-182414-e13b30c; load kb-20261115-182425-edbae8b)

Held. Dry run: added 70, covered by K8 258, no locator 2, removed 0, claims unchanged. Load:
the same counts; 688 claims, ids 619-688 (B 619-625, F 626-678 and 686-688 by key order, D
679-685; exact ids per statement in the run's sync.tsv); digest of claims 1-618 and their
claim_meta unchanged (40d6c2cfa7e33b84 before and after); added labels fulltext 24, to_verify
44, judgement 2. `nrpic-run` refused the kind "production" for gate G2 before a G1 tag; the
load is registered as scouting under G1.

### W7 prediction: arXiv-API and INSPIRE metadata of the 708 ids (decision 0015)

Ids: the 684 manifest ids and the 24 extras (`tracks/kb/analysis/lead_checks/meta_ids_w7.txt`).
One call at a time through the main checkout's `nrpic-fetch-arxiv --meta` (arXiv batches of 50,
INSPIRE batches of 25), then two INSPIRE DOI queries (Ambrus et al. 2022 for C,
Croker-Weiner 2019 for D). Expected: an arXiv-API record with status ok for at least 700 of
708; an INSPIRE record for at least 95 % (papers of the last weeks may not be in INSPIRE yet);
2611.12831's record gives categories and a first-submission date in November 2026; each DOI
query returns exactly one record carrying an arXiv eprint. Refuted by fewer records, a failed
batch that is not retried, or a DOI query with zero or several hits.

### W8 prediction: snapshot after the K8 load

`kb snapshot` (writer lock) freezes kb.sqlite into a new read-only `kb-20261115-<sha7>.sqlite`
and moves `current` to it; the new snapshot holds 707 papers, 688 claims, 97657 vectors and
schema version 6, and the earlier snapshots are untouched. Refuted by other counts or a
writable snapshot.

### W7 outcome (run kb-20261115-182505-7e3a0b5, 18:25-18:28Z)

Held. arXiv API: 708 of 708 records ok (`kb-data/meta/arxiv-api/`). INSPIRE: 704 ok, 4 not found
(1609.03053, 1612.06734, 1709.00267, 2409.16053), 99.4 %. 2611.12831: first submitted
2026-11-09T18:30:08Z (v1), primary gr-qc, cross-lists astro-ph.GA, astro-ph.HE,
physics.plasm-ph, comment "37 pages, 23 figures", INSPIRE record 3226709
(`meta/arxiv-api/2611.12831.json`, `meta/inspire/2611.12831.json`). DOI queries, one hit each:
10.1038/s43588-022-00333-x is arXiv:2201.09277 (Ambrus, Bazzanini, Gabbana, ..., INSPIRE
2016358); 10.3847/1538-4357/ab32da is arXiv:2107.06643 (Croker, Weiner, INSPIRE 1757478)
(`meta/inspire/query/4c626d666d4cbfab.json`, `010cf07abf4df1ab.json`).

### W8 outcome (run kb-20261115-182741-7dafdf9)

Held. Snapshot `kb-data/db/kb-20261115-3826a68.sqlite` (read-only), `current` points to it:
707 papers, 688 claims, 97657 vectors, schema 6; earlier snapshots untouched.

### W9 prediction: fetch and ingest the two papers found by DOI (C item 5, D item 3)

`nrpic-fetch-arxiv 2201.09277 2107.06643`, then `kb verify-downloads`, `kb ingest arxiv --new
--extras`, `kb eq --apply-tags`, `kb embed`, `kb embed --check --work`, `kb snapshot`, one after
the other. Expected: both stored ok with a TeX source; verify-downloads 683 ok + 1 problem in the
manifest and 26 extras; the ingest takes exactly these two (gr-qc/9412071 skipped as before), each
ok or review; tags change only their equations; embed adds only their chunks and equations (a
few hundred vectors), the check exits 0 with 0 missing, stale or orphaned; the new snapshot has
709 papers. Refuted by a failed fetch, any other paper (re)ingested, or a failed check.

### W9 outcome, first part (run kb-20261115-182907-3f69615, failed at step 4)

Fetch, verify-downloads and ingest held: 2201.09277 v2 and 2107.06643 v1 stored with TeX;
verify-downloads 683 ok + 1 problem (gr-qc/9412071), 26 extras; ingest took exactly these two
(both ok: 18 and 24 sections, 60 and 183 equations, 109 and 36 bibliography entries) and skipped
gr-qc/9412071. The run then failed at `kb eq --apply-tags`: ModuleNotFoundError yaml. Cause,
checked in the log and the environment: since I created the worktree's `.venv` this session
(`nrpic-env create --no-kokkos`, for nrpic-stage verify), nrpic-run puts it first on PATH, so
`python3` in the command is that venv, which has no PyYAML; the helpers' runs used the system
python3. The remaining steps are rerun with `kb/.venv/bin/python` (W9b). Prediction for W9b as
for W9: tags change only the two papers' equations, embed adds only their vectors, the check
exits 0, the snapshot has 709 papers.

### W9b outcome (run kb-20261115-183052-0f8245e)

Held. Tags: 243 equations changed (exactly the two papers' 60 + 183; none matched a rule), 1140
tagged as before. Embed: 102 chunks and 243 equations embedded, 43398 and 54259 unchanged,
0 orphaned; `kb embed --check --work`: 0 missing, 0 stale. Snapshot
`kb-data/db/kb-20261115-44b7406.sqlite` = db/current: 709 papers, 688 claims, 98002 vectors
(43500 chunks, 54502 equations); claims 1-618 digest unchanged.

### W10 prediction: two claims verified by reading (A's request claim-status-s1; F's collision_deep)

I read 2609.14218 `MDPBH.tex:1101-1103` (horizon for mu >= 0.05, none for mu <= 0.045) and
`:1084`, `:1095` (e = 0.2, caption of fig:alpha_p): claim 25 is supported, with the e = 0.2
locator added. I read 1804.02911 `mnras.tex:757-763` (collision when the members come closer than
2 R_star, about a fifth of the separation; "about 5-7 %" for D < 0.1 at line 762): claim 674 is
supported. `kb claim verify` for both (writer lock), then `kb snapshot`. Expected: both become
fulltext with status checked; checked 29 -> 31, to_verify 117 -> 115, fulltext 531 -> 533; 688
claims and 709 papers in the new snapshot. Refuted by any other change.

### W10 outcome (run kb-20261115-183921-31d5b77)

Held. Claims 25 and 674 are fulltext with status checked; checked 29 -> 31, fulltext 531 -> 533,
to_verify 117 -> 115, partial 36 -> 34; 688 claims. Snapshot `kb-20261115-a848a06.sqlite` =
db/current. Answer to A posted (`outbox/20261115T183946Z__to-A-emd-pbh__claim-status-s1.md`).

### Session summary (kb lead, wave 2, 2026-11-15T18:10-19:05Z)

Commits d78b8d46..(this commit) on kb/main. Runs (all with nrpic-run submit): kb-20261115-181519-d78b8d4
(misplaced output), -181544-94f68f2 (W2), -181916-08ebad9 (W4), -182232-85883d1 (W3),
-182238-b86d2b5 (W5), -182414-e13b30c and -182425-edbae8b (W6), -182505-7e3a0b5 (W7),
-182741-7dafdf9 (W8), -182907-3f69615 (W9, failed at the tag step), -183052-0f8245e (W9b),
-183921-31d5b77 (W10). 0 card-hours.

- did: rechecked the serve, claims and embed packages from their registered outputs with my own
  code and read all their figures (stage/REVIEW-wave2.md, figure note/figures/fig_w2_review.png);
  fixed the test fixture, the claim parser's table-row defect, the wiring of kb claim and kb qa,
  and my own equation counter; loaded the 70 uncovered served statements as claims; fetched the
  arXiv-API and INSPIRE metadata of all 708 ids; found, fetched and ingested 2201.09277 (C) and
  2107.06643 (D) by DOI; verified claims 25 (A's request) and 674 by reading; four snapshots
  (3826a68, 44b7406, a848a06 final); KB-G0 package written, KB-G1 updated, both verified with
  nrpic-stage verify (PASS) and reported (FAIL only for the missing verifier report); 16 outbox
  messages (10 answers incl. A's new request, 1 to all, 5 to orch); 11 inbox messages
  acknowledged; created wt/kb/.venv for the stage verifier.
- found: the helpers' numbers hold wherever I recomputed them (QA counts exactly, retrieval
  rescoring identically, vectors complete, model hash equal); their failed predictions are on
  record as written. Wrong: one "not found" in the F answer (0.07 is printed as "5-7 %"),
  outdated snapshot and metadata statements in the drafts, claim 193 a parser fragment, two
  embedding runs above kb's 8 cores, the helpers' journal times. My own instruments failed twice
  (W2 number matcher, eqcount trailing-row rule) and were caught by reading the source.
- changed my mind about: "numbers found at the locator" as a quality signal across checkers:
  two independent matchers disagreed on 24 of 330 statements and the stricter one was wrong
  every time I read; agreement between matchers is not evidence, reading is.
- open: KB-G2 (one paper, thresholds, retrieval at the answer location), K1 metadata into the
  papers table, K9 rerun with C4, the brief's own statements as claims, K7 module descriptions;
  requests to orch listed in STATUS.md.

## 2026-11-19T15:50Z  session kb lead, wave 2b (review of pdf_meta, retrieval, verifier; KB-G1, KB-G2)

State found: kb/main 67deee04 merged with main (4767ea77); tree clean; three helper packages
committed but not pushed (72 commits ahead of origin). db/current is still kb-20261115-a848a06;
the pdf_meta helper wrote kb.sqlite (gr-qc/9412071, metadata, groups) without a snapshot.
Inbox: 4 messages (B kb-request, D kb-request, C info, E info).

### B1 prediction: pdf_meta recheck (script analysis/lead_checks/w2b_pdfmeta_check.py, kb.sqlite read-only)

From the helper's report I expect, by my own SQL: gr-qc/9412071 parse_status pdf with 6
sections, 16 chunks, 1 caption, 19 bibliography entries, 32 distinct cite keys out, 36 citation
rows in; astro-ph/9407016 12 sections, 45 chunks, 22 entries; 2201.03458 5 sections, 70 entries.
Abstract chunk of gr-qc/9412071 against the arXiv-API abstract: word-sequence ratio >= 0.95 (the
helper's 0.994 is a different measure). Papers 710; primary_class, submitted, updated 710;
inspire_recid 706; DOI 651; journal_ref 648; licence 0; grp 710; title_matches_brief 1/0/NULL =
680/4/26; version equal to the API's latest for 710; title equal to the API title (normalised)
for 25 of 25 random papers. Additions file: 26 rows = the 26 rows outside arxiv.tsv, with the
same group. Vectors: 0 chunks without a vector, 0 orphans. Reading: of 20 fresh word repairs at
least 18 right; of 20 'cmmi-greek' repairs (a kind the helper's audit excluded) I make a weaker
prediction, at least 15 right, because the first edit of gr-qc/9412071 already reads
"F\x13\x10sica" -> "Fιζsica" (a Spanish affiliation word turned Greek): seen while choosing the
check, so that one edit is not evidence. The three author errata read as the helper says.
Refuted by any count that differs, a word-repair precision below 18/20, or an erratum that does
not hold on reading.

### B2 prediction: retrieval rescoring (w2b_retrieval_check.py)

My own rescoring of the top-10 chunk lists of R4 (run kb-20261119-142613-942f713) with my own
sourcemap bisection gives the helper's hits in every mode on both sets (golden 32 with 5-line
slack: text 27/21, hybrid 28/23, w2 27/22, w3 28/22, w2+stage1 29/23, w2-noexpand 28/25; ten:
9/4, 9/5, 7/6, 7/6, 8/6, 8/6) with no question-level disagreement; the final run's rerank ranks
equal R4's w2-noexpand on all 32 questions; C4: 30 of 30 INSPIRE records, my title ratio below
0.9 for exactly 2103.01183 and gr-qc/9905058. Parse status on a848a06: ok 684 of 709 (96.5 %).
Refuted by any differing count or question.

### B3 prediction: verifier recheck (w2b_verifier_check.py, snapshot a848a06)

20 of 707 TeX papers have no bibliography entry, 11 of them with parse_status ok. My pattern
counts confirm the verifier's causes: 1201.4794 has about 46 `\reference` lines, the eight
REVTeX-3 papers have `\begin{references}` and `\bibitem`, 2507.01095 `\harvarditem`;
gr-qc/9906015 has 58 live `\eqno`. Claim 25: locator string names L1084 and L1101-1103, rows hold
only L1101-1103, in both databases. Parameter index: local/nrpic at a1c2237; in
nrpic_collide.cpp on main every literal (block, name) pair is absent (12), in scalar_field.cpp
most. Refuted by a count of zero-bibliography papers other than 20, a cause not found by my
patterns in more than 3 of the 14, or claim 25 rows that include L1084.

### B1 outcome (run kb-20261119-155134-17d6704; pdfmeta_check.json, repair_reading.tsv and errata_reading.txt read by me)

Held, with two corrections of wording. Counts as predicted: the three PDF papers have status pdf,
sections 6/12/5, chunks 16/45/13, bibliography entries 19/22/70, vectors on every chunk;
gr-qc/9412071 has 32 outgoing citation rows (19 distinct keys, not "32 citation keys" as the
helper wrote) and is the target of 36 rows. 2201.03458 has 70 entries but 0 outgoing citation
rows (author-year references; the helper names the limit). Abstract ratio of gr-qc/9412071
0.994 (my word-sequence measure), astro-ph/9407016 1.000, 2201.03458 0.940. Papers 710;
primary_class, submitted, updated, grp 710; INSPIRE 706; DOI 651; journal_ref 648; licence 0;
title_source arxiv-api 710; title_matches_brief 680/4/26; version = API latest for 710; title
= API title for 25 of 25. Additions file: the same 26 ids as the rows outside arxiv.tsv, same
groups. Vectors 43560 = chunks, 0 orphans; equations 54502 = vectors. Reading: 20 of 20 fresh
word repairs right; 'cmmi-greek' 17 of 20 right (held, >= 15): three are characters of other
fonts mapped as math italic (a cmsy equivalence sign read as eta, a cmsy approx sign as pi, a
cmex parenthesis as theta), plus the affiliation word seen before. So the Greek mapping is right
for letters in formulas and wrong for symbols of other fonts: a known limit of the PDF text, not
of the word repairs the helper audited. Errata: all four read as the helper says (2310.00776
omits Ames; 2107.06306 adds Korzynski and Matarrese, who are on neither record; 2204.13098
order; 1203.6185 "Bai (first author)" is INSPIRE's alphabetical first, fourth of five on arXiv).

### B2 outcome (run kb-20261119-155310-e600e38; retrieval_check.json)

Held for every count: my rescoring of R4's top-10 lists equals the helper's hits in all six
modes on both sets, with no question-level disagreement; the final run's ranks equal R4's on
all 96 (mode, question) pairs; misses at the answer location with rerank q06 q07 q12 q13 q16 q17
q20, paper misses q06 q12 q13 q17. C4: 30 of 30 with an INSPIRE record. One prediction failed
on my own instrument: my word-level title ratio also puts gr-qc/0312117 below 0.9 (0.80),
because INSPIRE (and arXiv) misspell one word of its title; the helper's character ratio gives
0.99. Not a defect of the knowledge base. Parse status on a848a06: ok 684 of 709.

### B3 outcome (run kb-20261119-155315-b2c7420; verifier_check.json)

Held. 20 of 707 TeX papers have no bibliography entry, 11 of them status ok (0710.5073,
1109.2484, 1201.4794, 1302.5308, 1304.7791, 2507.01095, gr-qc/0107076, gr-qc/0304002,
gr-qc/9402041, gr-qc/9703066, hep-ph/0011159). My patterns find the verifier's cause in all 14
it named: `\begin{references}` with `\bibitem` (8), 46 `\reference` lines in 1201.4794, 103
`\harvarditem` in 2507.01095, 38 and 18 lines of a `\bi`/`\bib` macro, plain `\ref` paragraphs
(16, 21). Beyond the verifier: 2602.00155 has 28 `\bibitem` in paper.tex, a file its main file
(arXiv_paper.tex) does not include, so a seventh cause is "bibliography in a file the main file
does not reach". gr-qc/9906015: 58 live `\eqno`. Claim 25: locator string L1084; L1101-1103,
one row (L1101-1103) in both databases. local/nrpic indexed at a1c2237 (1115 rows); on main
f51539c6 all 12 literal pairs of nrpic_collide.cpp, 13 of 14 of scalar_field.cpp, 5 of 5 of
nrpic_kick.cpp and 2 of 5 of nrpic_cf.cpp are absent from the index.

### Figures of the helpers, read by me

pdf_meta: fig_pdf_reader (rare tokens, repairs by kind, abstract similarity; its dashed line
sits at 0.6 while the prediction's bar was 0.8, cosmetic), fig_brief16 (its right panel starts
at 0.6, which exaggerates the dips of G03, G07, G17, G19), fig_metadata. retrieval: fig_r4_rerank
(ranks per question agree with rerank_eval.json), fig_r5_c4. verifier: fig_papers, fig_summary,
fig_zero_bib (2602.00155 drawn as no list; see B3). All agree with the numbers above.

### D1, D2, Q1 predictions (database changes, then the QA run on the new snapshot)

Code changes first (tests: 220 collected, all pass except the strict xfail of the retrieval
package): `kb claim relocate` and `kb claim verify --locator` rewrite the locator rows (the cause
of verifier defect 4 was my own W10 verify, which changed claims.locator but not the rows);
`kb ingest pdf`, `kb meta load|brief16`; `kb ingest arxiv` takes groups from the full manifest
and reads the metadata back afterwards; `kb search --rerank`; QA C1 counts the 26 additions as
manifest, C2 judges the extraction by the abstract chunk, C4 compares parse_json.tex_front.

D1 (w2b_db_updates.py): claim 25 gets 2 resolved rows; 249 and 313 2 resolved rows each; 7 B
claims and 1 C claim added and verified (fulltext, checked); 4 D claims added (2 judgement, 2
to_verify) with resolved rows. Claims 688 -> 700, checked 31 -> 39, fulltext 533 -> 541,
judgement 39 -> 41, to_verify 115 -> 117. Refuted by a failed command or other counts.

D2: `kb ingest repo --this --ref main` re-indexes local/nrpic at f51539c6: its params rows grow
by at least 101 (the pairs the verifier found missing), and the 12 nrpic_collide pairs are then
present. `kb link load` reloads the 25 curated links; `kb link check`: at least 20 of 25 without
a problem (some symbols may have moved since a1c2237; no firm expectation). Then `kb snapshot`.

Q1 (`kb qa run --hybrid` on the new snapshot): C1 manifest 710 (684 + 26), all ingested; parse
status ok 684, review 23, pdf 3: parse success 684/710 = 96.3 % if only ok counts, 687/710 =
96.8 % if a PDF paper parsed as such counts; both meet the 95 % bar of decision 0016. C7 on the
32 golden questions: paper hits text 27, hybrid 28, rerank 28 (+-1, the three PDF papers add
74 chunks that may move a rank); answer location hybrid 23 +- 1, rerank 25 +- 1. KB-G2 retrieval
threshold (80 %, 26 of 32) met by hybrid and rerank. C4: the same 30 papers, 28 agree, 2103.01183
and gr-qc/9905058 below a bar. Refuted by parse success below 95 % under both readings or a
paper hit count below 26 in hybrid.

### V1 prediction: the verifier's scripts rerun, registered, on the new snapshot kb-20261119-a782f1e

The verifier's three runs have hand-written manifests dated 2026-11-19, which decision 0016
item 3 does not waive. I rerun its committed scripts unchanged through nrpic-run (run_all.py,
check_zero_bib.py, check_locator_rows.py); db/current is now a782f1e. Expected: P 18 of 20 with
the same two WRONG (no paper was re-ingested); C 10 of 10 (claim 25 now with both rows); K: the
row sample changes with the re-index (seeded draw over other rows), all sampled rows CONFIRMED,
recall in particles/ and pgen/nrpic/ complete, and 0 pairs on main absent from the index (main
5deee18 = indexed commit); Q 9 of 9; zero bibliographies 20; locator rows: 0 claims whose string
and rows disagree. Refuted by any other verdict count, a stale pair, or a disagreeing claim.

### D1, D2, Q1, V1 outcomes

D1 (run kb-20261119-161413-31e6b85): held. Claims 688 -> 700 (B 689-695 and C 696 verified by
reading; D 697-700), checked 39, fulltext 541, judgement 41, to_verify 117; claim 25 two resolved
rows; 249 and 313 two each. Not predicted: the four D claims keep status "unlocated" although
their rows resolve (relocate does not touch statuses, by design); a status refresh is for the
claims tooling next session.

D2 (run kb-20261119-161451-e15d1b8): held. local/nrpic re-indexed at main 5deee18 (main moved
from f51539c6 during the session): 790 files, 1242 parameter rows (+127), all 12 nrpic_collide
pairs present; 25 of 25 curated links OK; snapshot kb-20261119-a782f1e = db/current.

Q1 (run kb-20261119-161633-1d05960, 9 min on 6 threads): held. C1 710 of 710 ingested (684 + 26);
C3 26 not ok (23 review, 3 pdf): parse success 684/710 = 96.3 % (96.8 % with PDF papers); C7
text 27/21, hybrid 28/23, rerank 28/25; the only change against the helper's a848a06 run is q01
hybrid location rank 7 -> 6. C4 30/30 with INSPIRE, 2103.01183 and gr-qc/9905058 below a bar, now
comparing parse_json.tex_front. C2: no paper without any abstract; 25 without an abstract chunk.
Both KB-G2 thresholds are met. Caveat I add: the 11 ok papers without bibliography (verifier)
bring the strict rate to 94.8 % (673/710); figure fig_kbg2.png (run kb-20261119-162642-25012f7),
inspected.

V1 (run kb-20261119-161909-08df7ea): held. The verifier's scripts, unchanged, on a782f1e: papers.tsv
identical to its run 142015, C the same ten claims (claim 25 now with both rows), K 10 of 10 rows
ok with 0 stale pairs (indexed commit = main 5deee18), Q 73/73 and 18/18 locators, zero
bibliographies identical, 0 of 661 claims with string and rows disagreeing.

### Session summary (kb lead, wave 2b, 2026-11-19T15:45-16:50Z)

Commits 4767ea77 (merge of main)..(this commit) on kb/main. Runs (all through nrpic-run):
kb-20261119-155134-17d6704 (B1), -155310-e600e38 (B2), -155315-b2c7420 (B3), -161413-31e6b85 (D1),
-161451-e15d1b8 (D2, snapshot kb-20261119-a782f1e), -161633-1d05960 (Q1), -161716-2705191 and
-161744-2d5ecc8 (review figure, first and second drawing), -161909-08df7ea (V1),
-162642-25012f7 (KB-G2 figure). 0 card-hours.

- did: rechecked the pdf_meta, retrieval and verifier packages from their outputs with my own
  code and read their eight figures (stage/REVIEW-wave2.md, wave 2b; fig_w2b_review.png); wired
  the helpers' modules into `kb` (ingest pdf, meta, search --rerank; ingest reads metadata back;
  QA C1/C2/C4); found and fixed the cause of the claim-25 defect (my own wave-2 verify);
  re-indexed this repository at main; loaded 12 claims for B, C and D; snapshot a782f1e; QA on it;
  reran the verifier's scripts registered; KB-G1 package complete (all PASS), KB-G2 package
  written (thresholds met, verifier missing); kb/QA_REPORT.md and kb/golden/questions.yaml written;
  9 outbox messages (B, C, D, all, 5 to orch); 4 inbox messages acknowledged.
- found: every number of the three helpers that I recomputed holds; the verifier's WRONG items
  all hold; new: the Greek mapping of the PDF reader is wrong for cmsy/cmex symbols (3 of 20), a
  seventh cause of lost bibliographies (2602.00155), 11 ok papers without bibliography put the
  strict parse rate at 94.8 % (the recorded status gives 96.3 %).
- changed my mind about: "parse status ok" as the parse-success measure of KB-G2: the verifier
  shows it can hide a lost bibliography, so the package states both readings.
- failed predictions: my C4 word-level ratio (gr-qc/0312117, misspelled in both records); none
  else this session.
- open: bibliography parser and claim chunk remap; KB-G2 verifier; held-out golden set; KB-G3
  (the brief's statements as claims; 117 to_verify); upstream watch not run this wave.

## 2026-11-21T12:56Z  session kb lead, wave 3 batch 3 (review of verify_g2; KB-G0, KB-G2 packages)

State found: kb/main 465a1322 + merge of main (8b9b27a2). Of the five packages of round 1
(PLAN-wave3.md) only `verify_g2` finished (batch 2b); `ingest3`, `claims_tracks`, `claims_brief`
and `code_kb` were cut at 14:35 PST on 2026-11-20 and not resumed. Uncommitted: claims_tracks
LEDGER.tsv (14 rows of batch B1, applied as run kb-20261120-223013-5330e45, rows equal to its
ledger_rows.tsv), claims_tracks decisions/scripts C1, D1, E1 (written, never run), code_kb
JOURNAL M1 prediction, ingest3 figures/ids/scripts. No PAUSE flag; no kb card job.

### Prediction L1 (before run lead-check of verify_g2; written 12:56Z)

My own script (`tracks/kb/stage/review_wave3/scripts/lead_check_vg2.py`) reads the frozen
snapshot a782f1e with SQL, the verifier's raw search outputs and three sources, and expects:
1. Paper in top 10, recounted from the raw hit lists: held-out text/hybrid/rerank 21/22/21 of
   24, golden 27/28/28 of 32; rank 1 held-out 14/14/14, golden 20/17/19. Refuted by any
   difference.
2. Snapshot by SQL: parse_status ok 684, review 23, pdf 3; TeX papers with no bibliography
   entry 20 (11 of them ok); papers with citation rows but no entry 10; papers without an
   abstract chunk 25; repositories without code chunks 24 of 64. Refuted by any difference.
3. The verifier's database columns of scan.json (sections, equations, bibliography entries,
   citation rows, abstract chunk) equal my SQL counts for all 710 papers; refuted if any
   paper differs in a way that changes a component verdict.
4. My re-evaluation of the definition (S, E, B, A') from the scan's source counts and my
   database counts gives 688 lenient successes, 679 after the nine gaps read at the source,
   670 with the nine letters failed, 658 strict; refuted if any differs by more than one.
5. Sources (grep, read-only): 0710.5073 has 28 `\bibitem` in a `references` environment;
   1201.4794 has an AAS `\reference` list of at least 20 items; gr-qc/0304002 defines
   `\def\bi{\bibitem}`. Refuted if any is absent.
6. Held-out commit 8fb37106 precedes the start of run kb-20261120-222546-ea894c8.
7. C6b: `kb show 2611.12831 --abstract` and `kb cites 2611.12831 --out` on the snapshot print
   no snapshot id; search hits have no snapshot field. Refuted if an id is printed.
8. The manifests of kb-20261115-154858-b0d8c8f and kb-20261115-164121-5aca10c carry a status
   other than failed while their log or exit code says 1.

### Outcome L1 (run kb-20261121-125746-a03875b, 12:57Z; check.json, figure fig_lead_check_vg2.png)

All eight parts held [VERIFIED, scratch/kb/kb-20261121-125746-a03875b/check.json]:
1. paper hits and rank-1 counts from the raw lists equal the verifier's in all six set-mode
   pairs (held-out 21/22/21, rank 1 14/14/14; golden 27/28/28, rank 1 20/17/19);
2. ok 684, review 23, pdf 3; 20 TeX papers without bibliography (11 ok); 10 with citation rows
   but no entry; 25 without abstract chunk; 24 of 64 repositories without code chunks;
3. the scan's database columns equal my SQL for 710 of 710 papers (no difference at all);
4. definition re-evaluated: S 709, E 701, B 696, A' 710; 688 lenient, 679 after gaps, 670 with
   the letters failed (strict 658 taken from its tally, not recomputed by me);
5. 0710.5073: 28 `\bibitem`, one `references` environment; 1201.4794: 46 `\reference`;
   gr-qc/0304002: the `\def\bi{\bibitem}` and 39 uses;
6. 8fb37106 at 22:24:05Z is an ancestor of the search run's commit, run started 22:25:46Z;
7. `kb show --abstract` and `kb cites --out` print no snapshot id; hits have no snapshot field;
8. both wave-1 manifests: status "finished", exit_code 1.
Figures read: mine (bars equal; legend of panel (a) overlaps the last bars, cosmetic), the
verifier's fig_ranks.png (misses as counted) and fig_parse.png (database equation counts mostly
above the verifier's display counts; seven E failures below the half line).

- did: reviewed verify_g2 from its artefacts (stage/REVIEW-wave3.md); committed stranded B1
  ledger rows; corrected two manifests to failed; named the tool-choice reasons in kb/README.md;
  KB-G0 C5 and KB-G2 C8 PASS with VERIFIER.md, C3 and C6 evidence rewritten with the verifier's
  readings; OPEN.md of both rewritten with the defects and who removes them; nrpic-stage
  collect, verify, report for both; outbox: kb-g0-g2-gate-review, kb-cut-packages-schedule (orch),
  replies "queued" to A, B, C; 7 inbox messages acknowledged.
- found: nothing wrong in the verifier's numbers; it was right that C6b is unmet on the strict
  reading; C1b reasons exist (kb/JOURNAL.md L24-36, 205, 231); the parameter index is stale
  (main has core-v0.4 and core-v0.5; index at 5deee18).
- changed my mind about: C6 of KB-G2: PASS on the brief's wording (the note records the id), but
  the tool must carry the id; written down both ways for the reviewer.
- failed predictions: none this session (L1 held).
- open: the four cut packages (HANDOFF table); C6b code fix after ingest3; parameter index at
  main; raw source.bin modes.

## 2026-11-21 23:50 UTC, lead batch 9 (kb), session of about forty minutes, no helpers

Predictions written before the runs of this session.
- D1 (drop of gr-qc/0608095, decision 0024 item 2): the dry run counts papers 1, chunks 43,
  equations 7, figures 5, bib_entries 4, downloads 1, claims 0, claim_locators 0 (my read-only
  query at 23:41 UTC); after the drop all of them are 0 and the papers table holds 744. Refuted
  if any count differs or a claim names the paper (the script then refuses).
- K1 (claim check on the 21 claims of ingest3's two papers, 171-186 and 658-662): check reaches
  only the 16 wave-1 seeds 171-186 and reports them 'same' (ingest3 saw 'same 16' after its
  remap); 658-662 are served rows and are not reached. A 'pinned' count is possible for any of
  the 16 that a person relocated. Refuted if any of the 16 reports 'changed'.
- D1 outcome (run kb-20261121-234427-d6031d4): held. Before: papers 1, chunks 43, equations 7,
  figures 5, bib_entries 4, downloads 1, claims 0; also 7 citation rows and 22 vectors I had not
  counted. After: all 0, papers 744.
- K1 outcome (run kb-20261121-234437-8747d17): held, "checked: same 16"; 658-662 not reached
  (served rows); 0 dangling chunk references in the 21 claims and in all claims; 0 orphan vectors.
- S1 (snapshot): `kb snapshot` writes kb-20261121-<sha7>.sqlite and moves db/current to it;
  `kb status` then names it; a reader on db/current sees 744 papers, 860 claims, and the code
  index of local/nrpic at 47ab19ab. Refuted if current still points at kb-20261119-a782f1e or a
  count differs from the working database.
- Q1 (kb qa run on the new snapshot): parse rate 720/744 = 96.8 % with status ok (gr-qc/0608095
  was ok, so 719/744 = 96.6 % if it was among the ok papers), strict rate the same (ingest3 found
  no ok paper that cites without entries), bar met. Refuted if below 95 % or strict differs.
- B1 (B's claim on 2312.12499v2, read by me at main.tex L322-326 and L579-583): `kb claim add`
  writes one judgement claim (number 861) with two locator rows that both resolve. Refuted if a
  locator does not resolve or the add is refused.
- B1 outcome (runs kb-20261121-234903-f8e0b41, kb-20261121-234914-e160024): partly failed.
  `kb claim add` wrote claim 861 but no locator rows (add stores the locator string only); a
  `kb claim relocate` wrote the two rows, both resolved (chunk ids empty: equation lines).
- Q1 outcome (run kb-20261121-234721-b3aecfe, snapshot kb-20261121-bbaafe5): held on its second
  branch: 719/744 = 96.6 % with status ok, strict 719 (96.6 %), bar met; golden questions as
  ingest3 (hybrid 28/32 papers, 23/32 locations; rerank 28/32, 25/32). Not predicted: C1 says
  the counts do not agree, because the 35 additions of wave 3 have no downloads row (verify-
  downloads last ran 2026-11-15; ingest3's QA had the same verdict).
- V1 (kb verify-downloads, then a second snapshot): downloads rows for all 744 manifest ids plus
  the repositories, ok 743 and problem 1 (the existing one), no record 0; C1 then agrees by the
  report's own rule (recomputed by my SQL). Refuted if any of the 35 is missing or failed.
- V1 outcome (run kb-20261121-235128-dcd72a4): held for the 60 additions (all download rows ok;
  C1 agrees by its rule, my SQL); verify-downloads exits 1 on the known gr-qc/9412071 and lists
  the additions as "extra" of brief section 17 (it does not read arxiv_additions.tsv). Second
  snapshot kb-20261121-aa0a2ae = db/current (744 papers, 861 claims).
- Figures: none made this session; the steps were data management (drop, check, snapshot, QA
  text) and their outcomes are counts. I read ingest3's fig_parse_status.png and claims_brief's
  fig_seeds_by_section.png before relying on their numbers [JUDGEMENT on the exemption].
- did: additions test (60/744), guard of claim check, C6b, parse rate in kb qa run, drop of
  gr-qc/0608095, claim check of ingest3's seeds, two snapshots, claim 861, stale header of the
  link file, review of the four packages from own SQL (REVIEW-wave3.md), messages to F, A, C, B,
  orch; ack of orch's release message.
- found: decision 0027's 745 included the dropped paper; `kb claim add` writes no locator rows;
  QA C1 disagreed only through missing download rows of the 35 additions.
- failed predictions: B1 (no locator rows from add). D1, K1, S1, Q1, V1 held (V1 with the exit
  code of the known PDF paper).
- open: KB-G3 package and its verifier; ingest of the sources A and C asked for; fragment claims.

## 2026-11-24 kb lead batch 13 (from 23:27 UTC): ingest4 review, claims of the KB-G3 verifier, snapshot, KB-G3 package

Predictions, written before the runs:
- R1 (review of ingest4 from my own SQL on kb.sqlite): 762 papers (ok 737, review 22, pdf 3);
  the 18 ids of ids/additions18.txt all present with status ok; the six old-style papers have
  bib source `heading` and 11, 16, 16, 10, 27, 21 entries (the package's independent count).
  Refuted if any count differs.
- C1 (claims batch, tracks/kb/lead_b13/scripts/apply_g3.sh): every command exits 0; three
  claims are added (862 for 682, 863 for 714, 864 for 452; 861 -> 864 claims); afterwards 682
  is refuted; 781, 804, 409, 447, 449, 450 are fulltext/checked with every locator row
  resolved; 714, 809, 452 stay to_verify with an annotate event that states the answer. Refuted
  if a command fails, a locator row does not resolve, or the counts differ.
- S1 (verify-downloads, QA, snapshot): verify-downloads exits 1 only for gr-qc/9412071;
  QA C1 "counts agree"; parse rate 737/762 = 96.7 % (bar 95 %); golden hybrid 28/32 papers as in
  ingest4; the snapshot moves db/current to a new file and `kb status` on it shows 762 papers and
  864 claims. Refuted if C1 disagrees, the rate or the golden count changes, or the counts differ.
- C1 outcome (run kb-20261124-233445-89478ae): FAILED in part. Claims 862 (supersedes 682), 863
  (answer to 714), 864 (precise text for 452) were added; 682 refuted; 781, 804, 409, 447, 449,
  450 fulltext/checked with every locator row resolved (2, 8, 6, 1, 7, 5); 714, 809, 452
  annotated. The three `kb claim relocate` calls failed: the command requires `--by` (my
  script omitted it), so 862-864 had no locator rows. Fixed in apply_g3.sh; the three relocates
  are rerun by relocate_new.sh. Prediction C1b: three relocates exit 0 and every row resolves.
- C1b outcome (run kb-20261124-233504-c6530a6): held: 862, 863, 864 have 1, 3, 3 locator rows,
  all resolved; the table of the 13 claims is in after.tsv of the run.
- R1 outcome (own SQL on kb.sqlite, read-only): held: 762 papers (ok 737, review 22, pdf 3); the
  18 additions all ok with a downloads row ok; the six old-style papers carry 11, 16, 16, 10,
  27, 21 entries from source `heading`. Figures read: ingest4 fig_oldstyle.png (entries on the
  independent count; citation rows 0 for the two author-year papers), verifier fig_sample.png.
- C2 (before apply_g3b.sh): of the 32 to_verify claims, 11 brief seeds carry no processing
  event (716, 798, 799, 803, 805-808, 810-812). Four are answered by the store (716, 798, 799 by
  the KB-G1 first answers; 808 in part by ingest4). Prediction: four annotate events, exit 0;
  seven seeds remain without one. Refuted if the script fails or a count differs.
- C2 outcome (run kb-20261124-233637-3d710a8): held: four annotate events (716, 798, 799, 808);
  seven brief seeds remain without a processing event (803, 805, 806, 807, 810, 811, 812).
- C3 (apply_g3c.sh): annotations of 85 (fragment) and 737 (a correction, not a refutation), the
  verifier's items 1b and 2. Prediction: two events, exit 0.
- C3 outcome (run kb-20261124-233726-3b6e5b9): held (two annotate events, exit 0).
- S1 outcome (run kb-20261124-233515-0ed31c7): held. verify-downloads exit 1 only for
  gr-qc/9412071 (arXiv 684: ok 683, problem 1; extra 81); QA C1 "counts agree"; parse rate
  737/762 = 96.7 %, strict 96.7 %, bar met; golden hybrid 28/32 papers, 23/32 locations, rerank
  28/32, 25/32 (as ingest4); snapshot kb-20261124-9872d21 = db/current, 762 papers, 864 claims,
  28 events of this session inside it. kb/QA_REPORT.md replaced by this run's report.
- Q2 (figures of this QA, kb/kbtool/qa_figures.py on qa.json): three PNGs; retrieval panel shows
  28/32 for hybrid and rerank. Refuted if the script fails or the panel differs from the report.
- Q2 outcome (run kb-20261124-234330-7f49a10): held: three PNGs (copied to lead_b13/figures);
  I read fig_qa_retrieval.png (legend 27/32, 28/32, 28/32 papers; 21/32, 23/32, 25/32
  locations, as the report) and fig_qa_claims.png (D shows the one refuted claim 682).
- did: review of ingest4 (own SQL; R1); the verifier's KB-G3 findings acted on (682 -> 862, 781,
  804 verified, 714 -> 863, 809, 85, 737, 716, 798, 799, 808 annotated); 409, 447, 449, 450
  verified at abstract lines, 452 -> 864; snapshot kb-20261124-9872d21 with verify-downloads and
  QA; KB-G3 stage package (collect, SCOPE, EVIDENCE, OPEN, REVIEW, checklist, verify, report);
  messages to A, C, D, F, orch; acks of core and orch.
- found: the six wrong claims share one cause (processed by pipeline step, not by text); the tool
  has no supersede action; seven brief seeds had no event, two of them (803, 805) bear on G1.
- failed predictions: C1 in part (relocate without --by). R1, C1b, C2, C3, S1, Q2 held.
- gate: KB-G3 not complete (C1 FAIL on 803, 805; fresh verifier owed). 0 card-hours.

## 2026-11-25 03:40 UTC, kb lead batch 15 (review of claims3; snapshot and QA; KB-G3 package)

Predictions, written before the runs of this session.
- V1 (review run, read-only on kb-data/db/kb.sqlite and snapshot kb-20261124-9872d21): every
  row of claims3/LEDGER.tsv has label_after and status_after equal to the database; every
  successor has a claim_links row from the old claim to it; claims 865-881 exist with resolved
  locator rows; the claims whose row or status differs between the snapshot and kb.sqlite are
  exactly the ledger's claim ids (no other claim touched); recomputed from SAMPLE_VERDICTS.tsv:
  26/30, Clopper-Pearson 95 % 0.693-0.962, stratum-weighted rate 0.865 within 0.005; the weak
  class counted today by claims3/scripts/weak_class.py is between 520 and 543. Refuted by any
  mismatch, a claim outside the ledger changed, or a count outside the range.
- V2 (my own reading, not a run): of five claims drawn by me (seed 20261125+1 over the 30
  sampled and 869, 865-868, 870-881), each verdict of the package holds when I read the source
  lines. Refuted by one verdict I judge wrong.
- S2 (snapshot run): verify-downloads exit 1 only for gr-qc/9412071; QA C1 counts agree; parse
  rate 737/762 unchanged; golden hybrid 28/32 papers; claims 881; QA lists the statuses
  superseded and withdrawn; db/current points to the new snapshot. Refuted by any other
  problem row, a changed parse or retrieval count, or a claims count other than 881.
- V1 outcome (runs kb-20261125-033503-dfc398e, kb-20261125-033530-5a1ac43): held in part.
  Ledger: 72 rows, no label or status mismatch, 22 superseded_by links, every new claim
  865-881 has resolved locator rows; 881 claims (864 in the snapshot). Sample recomputed with
  my own Clopper-Pearson code: 26/30, 0.693-0.962, weighted 0.8648, s.e. 0.0609 (as the
  package). FAILED in two places: (a) the weak class today is 548, outside 520-543; the
  population diff shows no claim joined, 25 left; five sampled claims (308, 467, 662, 673 of
  WQ, 720 of WB) stay in the class because claims3 only annotated them and its query does not
  exclude claims3's own readings: the unread class is 548 - 5 = 543, as the package says.
  (b) five claims outside the ledger changed: 289, 313, 430, 624, 862, the existing
  successors of `supersede --to`; the step overwrote their claim_meta checked_by/checked_at
  (862: kb-lead-b13 -> kb-claims3; 289: 'kb claims helper (seed)' -> kb-claims3). For the four
  machine-located siblings this records a reading that did not happen (claims3 README: not read
  against their sources). Defect of kb/kbtool/claims_db.py supersede(): fixed (line removed;
  test test_supersede_to_existing_keeps_successor_checked_by passes). Four ledger claims
  without a row change (308, 467, 662, 673) were annotated only: expected.
- R2 (restore_checked.py, writes claim_meta.checked_by/checked_at of 289, 313, 430, 624, 862
  to the snapshot's values, one annotate event each, inside the writer lock). Prediction: dry
  run and real run each report five restores with 'before' = kb-claims3; after the real run
  the review script finds the same 72 changed claims minus none, and these five differ from
  the snapshot only by... nothing in claims/claim_meta/locators (so changed_not_in_ledger is
  empty). Refuted by any other count or an exception.
- R2 outcome (dry run kb-20261125-033655-43ee7ce, run kb-20261125-033703-3bd4386, review
  repeated kb-20261125-033703-a1be27a): held: five restores, 'before' kb-claims3 each; after it
  67 claims differ from the snapshot, all in the ledger; changed_not_in_ledger empty. (My R2 text
  had a garbled clause; the test was: no claim outside the ledger differs.)
- V2 outcome (my reading; ids drawn with seed 20261126 in the review run): held: 40, 669, 869,
  874, 877 right as worded at their locators. Reservation on 877: its second clause is F's run
  result under a fulltext label whose locator is the paper only.
- S2 outcome (run kb-20261125-033718-3405697): held: verify-downloads exit 1 only for
  gr-qc/9412071; QA C1 762/762, ok 761, problem 1; parse 737/762 = 96.7 %; golden hybrid 28/32
  papers, 23/32 locations (rerank 28/32, 25/32); 881 claims, statuses superseded 22 and withdrawn
  3 in C9; db/current -> kb-20261125-2f97258. kb/QA_REPORT.md replaced by this report.
- E1 (evidence run kb-20261125-034227-58fc4e0, no prediction beyond C1): no unprocessed to_verify
  claim bears on G1 (806, 807, 810, 811, 812 left by decision 0035); figure fig_g3_queue.png read.
- Test written after the fix, not before: test_supersede_to_existing_keeps_successor_checked_by
  (passes with the fix; by reading, the removed line set checked_by to the caller, so the old
  code fails it). Not run against the old code.
- did: review of claims3 from the artefacts (REVIEW-wave3.md batch 15); tool defect fixed and
  five rows repaired; snapshot kb-20261125-2f97258 with verify-downloads and QA; OPEN.md O1, O2,
  O3, O5 closed, O4 in part, O7 weak class as a known limit; KB-G3 evidence, checklist (C1 PASS),
  verify PASS, report; messages to all (superseded claims) and orch (second verifier,
  gr-qc/0608095); acks of core and orch (release v0.7, SIGTERM).
- failed predictions: V1 in two places (weak class 548 outside 520-543; five claims outside the
  ledger changed). V2, R2, S2 held.
- gate: KB-G3 package complete for the second fresh verifier (decision 0036 item 3); not passed.
  0 card-hours.

## 2026-11-25 12:35 UTC, kb lead batch 17 (KB-G3 signed with reservations; the verifier's corrections)

KB-G3 is SIGNED, pass with reservations (coord/GATES.md row of 2026-11-24, commit 8fdb954efa,
tag stage/kb/KB-G3-pass-20261124; decision 0037 item 1). This session closes the reservations
the ruling names. Sources read by me at the lines of plan
tracks/kb/lead_b17/plans/P1_verifier2.json (2611.12831 L75, L381-386, L676, L967, L1140,
L1358, L1360-1362, L1384-1391, L28-45; 2501.13046 L60-104; 2605.04487 L2396-2404; 2507.18312
L236-242; 2609.14218 L168-178, L1200-1206; meta records of 2611.12831 and 2604.03628;
athenak/LICENSE).

Predictions, written before the runs:
- A1 (dry run, then the real run of apply.py with P1, 19 actions): 15 supersedes make 15 new
  claims 882-896, 3 withdrawals (710, 711, 715), 2 annotations (709, 844); every locator row of
  the 11 new fulltext/judgement claims resolves (the transaction refuses otherwise); the hash
  of all other claim rows is the same before and after. The database then holds 896 claims.
  Refuted by an exception, an unresolved row, other ids, or a changed hash of the others.
- A2 (after the real run): no live claim with label abstract and status unlocated keeps only
  its seed event (the twelve of VERIFIER2 C1 (b) are gone from that list or carry a new event);
  the live to_verify count rises by exactly 4 (706, 794, 795, 796 successors). Refuted by any
  other count.
- S3 (verify-downloads, QA, snapshot): verify-downloads exit 1 only for gr-qc/9412071; QA C1
  762/762, parse 737/762, golden hybrid 28/32 papers (no chunk changed); snapshot id changes and
  db/current moves to it; 896 claims in `kb status`. Refuted by any other value.
- Correction to A1 and S3, written before any run (commit 8c405545d holds the wrong count): the
  plan has 14 supersedes, not 15 (7 + 773, 774, 712 + 706, 794, 795, 796), so A1 expects new
  claims 882-895, 10 of them with locator rows (the 4 to_verify successors have none), and 895
  claims in the database; S3 expects 895 in `kb status`. An arithmetic slip of mine, on record.
- A1 outcome (dry run kb-20261125-124157-537e458, run kb-20261125-124220-191593e): held as
  corrected: 19 actions, new claims 882-895, the 10 located successors resolve all their rows
  (2, 4, 1, 1, 1, 2, 1, 2, 4, 2), others' hash unchanged, 895 claims. The first-written count
  (15 supersedes, 896 claims) was my slip and is a failed prediction on record.
- A2 outcome (run kb-20261125-124251-3855127, a2.json, figure fig_a2_labels.png read: fulltext
  +2, abstract -10, judgement +1, to_verify +4): held. The snapshot list of seed-only abstract
  unlocated claims is exactly VERIFIER2's twelve; after P1 it is empty; live to_verify +4.
- S3 outcome (run kb-20261125-124304-2790a38): held: verify-downloads exit 1 only for
  gr-qc/9412071; QA C1 762/762, parse 737/762 = 96.7 %, golden hybrid 28/32 papers, 23/32
  locations (rerank 28/32, 25/32); 895 claims; snapshot kb-20261125-56c4b53 (sha256 56c4b530...),
  db/current moved to it. kb/QA_REPORT.md replaced by this report.
- Review of verifier2 from the artefacts: REVIEW-wave3.md, batch 17 (seven WRONG confirmed at
  their sources; the twelve confirmed by my own query; 28/35 and its interval recomputed).
- did: KB-G3 signed recorded (OPEN, EVIDENCE, CHECKLIST C5, STATUS, HANDOFF); 14 supersedes, 3
  withdrawals, 2 annotations; O7 with the machine-located rate; O8 closed, O9 new; snapshot; info
  note to all. Inbox: nothing unacknowledged.
- failed predictions: A1 as first written (count slip, corrected before the run). A2, S3 held.
- gate: KB-G3 signed (pass with reservations), the claim reservations closed; 0 card-hours.

## 2026-11-27 ~19:00 PST, kb lead batch 37 (short session): review of package claims5

Read: CLAUDE.md, CHARTER to "Owners", decision 0049 item 6, claims5 README/JOURNAL/verdicts,
KB-G3 OPEN.md. State: worktree clean after `git merge main`; claims5 committed and pushed by its
helper (264ff1b8b, 2017c631e); no kb run going, no kb queue entry.

Predictions, written before the check run (script tracks/kb/lead_b37/scripts/check5.py, seed
3720261127, stratified draw: 3 of the 114 rows claims5 counted right, 2 of the 17 it counted not
right, so both directions of a verdict are tested):
- L1: all five verdicts hold when I read each claim at its stored locator rows (show.py, ctx 2):
  each "right" text is supported as worded by its lines; each "not right" text is a fragment,
  wrong, wrongly labelled or partly unsupported as the verdict says. My prior is about 80 % that
  all five hold (helpers' verdicts were confirmed 7 of 7 and 60 of 61 in earlier reviews; the
  borderline rule leaves room for a disagreement on a noun phrase). Refuted by one verdict I judge
  otherwise at the source lines, or by a locator row that does not resolve.
- L2: the census recount from the two verdict files gives 124 of 144 right as worded, Clopper-
  Pearson 95 % 0.794-0.913, and claims5's part 114/131 (0.800-0.923), as in rates.json of run
  kb-20261128-024452-cfc4954. Refuted by any other count or interval.

Outcome of the check run kb-20261128-025758-95806ac (drawn: 71, 195, 5 counted right; 329, 352
not right; show.txt read, fig_census.png read):
- L1 held: all five verdicts hold at their lines. 71 (Spin_PBH.tex L894, t_m = t_H
  delta^(-3/2)): right, though the text opens with heading debris ("Spin and threshold statements
  [VERIFIED]:") that I would have flagged borderline; the helper did not. 195 (main_v3.tex
  L2395-2405): right; the paper says "of order 0.4-0.5" and for one representative configuration,
  which the text leaves out (not a change of sense). 5 (MDPBH.tex L549): right verbatim.
  329: wrong_label holds: the text is C's statement about the brief, not the paper's; successor 926
  is labelled judgement and its two locators (results.tex L18, methods.tex L196) say what it
  quotes. 352: a fragment ("53 percent in appendix A"); successor 931 is right as worded about the
  integral but leaves out the hedge on the same line L468 (truncated at equality, the correction is
  in reality smaller). Not a wrong verdict; a reservation on a successor text: D is told in its
  note, 931 gets an annotation in the next pass.
- L2 held exactly: 124/144 (CP 0.794-0.913), claims5 part 114/131 (0.800-0.923); by verdict
  right 118, right_locator 6, wrong_label 8, fragment 7, wrong 3, part_unsupported 2.

Prediction for the provenance diff (run of tracks/kb/lead_b37/scripts/provdiff.py, snapshots
kb-20261128-fcd969d -> kb-20261128-bd57a33; RISKS row "a tool step rewrites provenance"):
- L3: 921 -> 936 claims... correction before the run: claims4 ended at 922 claims (936 - 14 new),
  so: 14 new ids 923-936; nothing gone; every changed existing claim is one of the 131 read ids
  (all 131 changed: status or label or locator); the supersede-to targets 910 and 638 unchanged in
  claims, claim_meta and locator rows (the batch-15 defect fixed); claim_links up by 17 (13 + 4
  supersedes). Refuted by a changed id outside the ledger, a read id unchanged, 910 or 638 changed,
  or other counts.
- L3 outcome (run kb-20261128-025951-075cea6, provdiff.json, fig_provdiff.png read): held. 922 ->
  936 claims, new 923-936, none gone, 131 existing changed and all in the ledger, none outside,
  910 and 638 unchanged, claim_links 68 -> 85 (+17). (My first line of L3 wrote "921 -> 936"
  and corrected itself to 922 before the run; on record.)
- did: REVIEW-wave3 section batch 37 (claims5 accepted); six owner notes posted (D's with the 931
  hedge); kb/QA_REPORT.md from run kb-20261128-024540-477cbc9; KB-G3 OPEN O7 census and what
  remains; tracks/kb/note/scripts/figstyle.py refreshed from harness/style (orch note of core-v0.8,
  item 4); inbox 1-7 acknowledged (all info).
- failed predictions: none this session (L1, L2, L3 held). claims5's own Q1 (75 %) was refuted
  by its census (87 %), on its record.
- gate: no kb gate open (KB-G0..KB-G3 signed); service mode. 0 card-hours.

## 2026-12-02T05:45Z session kb lead batch 56 (tensor_sota, future_work; ingest; claims check; open questions)

State at start: worktree clean at 83d430a4b (main merged); db/current -> kb-20261128-bd57a33 (936
claims); working kb.sqlite holds claims 937-987 written by tensor_sota (run
kb-20261201-125258-29e241f) and future_work (run kb-20261201-134435-ae382d4), not in a snapshot.
Six sources fetched by the helpers and not ingested: 2201.10333, 2309.08497, astro-ph/9707278,
gr-qc/9302019, astro-ph/0210603, 1811.11158 (download records only, no arXiv/INSPIRE metadata).
Pause flag absent. Package of this session: tracks/kb/lead_b56/.

Predictions, written before any run of this session:
- M1 (metadata fetch of the six, arXiv API and INSPIRE): a record from both services for all six;
  titles fit the requests (Tasinato stochastic gravitons; Tanaka et al. separate universe;
  Matarrese et al. second-order perturbations of Einstein-de Sitter; Stewart-Lyth; Maldacena
  non-Gaussian features; Byrnes-Cole-Patil steepest growth). Refuted by a missing record or a title
  that does not fit.
- I1 (ingest of the six with --remap-claims): all six parse "ok"; 768 papers; parse rate
  (737 + 6)/768 = 96.7 % (bar 95 %); no claim row outside 937-987 changes (text, status, label,
  locator); kb suite exit 0 with the new counts (84 additions). Refuted by a parse failure of a
  TeX source, a rate below 96.5 %, or a changed claim outside 937-987.
- Q1 (QA report on the working db after embed): golden hybrid paper hits 27-29 of 32 (was 28),
  locations 22-24 (was 23); C1 counts agree after verify-downloads (download rows recorded for
  the six); equations 40/41. Refuted outside these ranges.
- R1 (rerun of tensor_sota's linear_tensor_ref.py from its commit's script): every number of
  results.json equal to the committed copy to 1e-12 relative (deterministic ODE solves).
- R2 (rerun of future_work's future_refs.py): Part A numbers equal to 1e-12; Part B strong orders
  equal to the committed ones to 1e-12 if its random paths are seeded (to be read in the script
  before the run), else within 0.05.
- S1 (claims check, a seeded sample of at least 15 of 937-987 read at their locators by me, who
  did not write them; the strata the tracks rely on first): 13 or more of 15 right as worded
  (claims5 measured 86 % on cited machine-located claims; these were written and verified at the
  lines by their authors, so higher); at most 2 need a correction, most likely in a factor or
  locator line. Refuted below 12 of 15.
- E1 (factor 4-5 between 2109.01398 tails and Kohri-Terada, future_work R-A4): the review states
  its kernel or tail formulas with a convention (P_Phi in place of P_zeta, or a per-polarisation
  or per-ln k definition) that accounts for the factor in at least one tail; refuted if the
  review's conventions are those of KT at the lines and the factor remains unexplained.

Entry b56-2 (2026-12-02T05:50Z), before the registered run B1 (a dry run of the script went to
scratch/kb/tmp/mdc_dry and is not used; it fixed the figure-style call):
- B1 (Track B's request R5; kernel of 1804.08577 L406/L411 in a matter era, x = k eta = 2k/(aH)):
  the relative correction of the induced tensor amplitude to its quasi-static value is
  3(x cos x - sin x)/x^3, envelope 3/x^2; on B's box (L = 8 initial Hubble radii, a = 16-66) about
  8 per cent for the fundamental mode at a = 16, 2 per cent at a = 66, and below 0.2 per cent for
  n = 8. Refuted if the registered run gives an envelope outside 0.05-0.10 (n = 1, a = 16).
- R1 outcome (run kb-20261202-054634-929d124): HOLDS. 29 numbers of results.json equal to the
  committed copy (max relative difference 0), modes.csv byte-identical; both figures read (they
  show what tensor_sota's journal entry 2 says: P_T/(2H^2/pi^2) - 1 at -0.62 to -0.68 per cent
  against the Stewart-Lyth line, r/(16 eps) - 1 about -1.7 per cent, variance ratio 482-529 below
  6/eps1).
- I1 outcome (ingest part, run kb-20261202-054129-cde73e1, still writing vectors): REFUTED in part.
  Four of six parse "ok"; 2201.10333 "review" (score 0.70) and astro-ph/0210603 "review" (score
  0.27: plain-TeX harvmac, no sections, equations or bibliography found). Recorded rate 741/768 =
  96.5 % (bar 95 %), at my lower bound. Claim remaps: 937-987 rows on four papers changed only
  through the new source maps (the tool's lines).

Entry b56-3 (2026-12-02T06:00Z), before the correction plan runs:
- C1 (plan tracks/kb/lead_b56/plans/plan_corrections.json: supersede 940 and 604, relocate 958):
  the dry run and the registered run resolve every locator row (2512.14649 L559, L562, L570-572,
  L440; 1804.08577 six ranges; 2502.06783 L876-884), create two successors (988, 989 if the ingest
  adds no claim), leave every other claim row unchanged (others.json agree). Refuted by an
  unresolved row, other ids, or a changed other row.
- B1 outcome (run kb-20261202-055029-7484dd1): HOLDS; envelope 3/x^2 = 0.076 for n = 1 at a = 16
  (inside 0.05-0.10), 0.018 at a = 66, 1.2e-3 for n = 8 at a = 16; figure read (delta oscillates
  through zero under the envelope).
- R2 outcome (run kb-20261202-054940-09a4e3e): HOLDS; 139 numbers equal to the committed
  results.json (relative difference 0), sigw_curves.csv and sigw_starobinsky.csv byte-identical;
  figure read (four panels as future_work's entry 3).
- S1 outcome (run kb-20261202-054331-38b1109 read by me): HOLDS; 14/16 right as worded (ledger
  tracks/kb/lead_b56/work/verdicts.tsv).
- E1 outcome: HOLDS. The review's kernel is in P_Phi (L722) with P_Phi = (4/9) P_R in radiation
  (L737-739) while its tails print A_R (L1012, L1018); read with A_Phi the run-R ratios become
  1.04-1.07 (IR) and 1.30 (UV, the fit L1026 that L1028 calls an order-of-magnitude estimate).

Entry b56-4 (2026-12-02T06:10Z): writes and records.
- I2 (run kb-20261202-060405-7a007ee): equation tags (1248 tagged) and vectors for the six papers;
  vector check missing 0. The first chain (kb-20261202-054129-cde73e1) was stopped by me (SIGTERM to
  its nrpic-run; recorded failed, exit -15) during equation tagging, after its ingest had finished
  (1031 s): /data gave about 150 KB/s of random page reads. A sequential read of kb.sqlite into the
  page cache (dd to /dev/null, 1 GB in 27 s) made the tagging finish in under a minute: a cure worth
  keeping (HANDOFF traps).
- C1 HOLDS (dry run in scratch/kb/tmp/b56/dry_corr, then run kb-20261202-060745-dea329a): three
  actions, successors 988 (for 940) and 989 (for 604), 958 relocated with L202-203 (6 rows resolve),
  others.json agree. My first dry run hung on the writer lock held by the ingest and was stopped by
  its timeout (no write).
- Q1 started (run kb-20261202-060803-c3d535f: verify-downloads, QA report, QA figures, snapshot).
- Posts: B-emd-gw (g3-r5-matter-era-tensor-correction), E-stoch-inf (future-work-answers-b56);
  inbox 1-11 acknowledged.
- Card-hours: 0. No queue entry.

Entry b56-5 (2026-12-02T06:20Z): QA, snapshot, close.
- Q1 (run kb-20261202-060803-c3d535f; report copied to kb/QA_REPORT.md, figures in
  tracks/kb/lead_b56/figures/, all three read): golden hybrid 28/32 papers, 23/32 locations (inside
  27-29 and 22-24: HOLDS); text 27/32 and 21, rerank 28/32 and 25 (as before); C1 counts agree after
  verify-downloads (exit 1 for the known gr-qc/9412071; download rows of the six recorded): HOLDS;
  parse 741/768 = 96.5 % (24 review + 3 pdf): HOLDS against the bar, at my I1 bound. C8 equations
  39/41 exact: REFUTED as written (40/41 predicted). Cause read, not guessed: the C8 sample is
  random.Random(20261116) drawn from the paper list, which grew by six, so the sample changed; the
  new non-exact paper is 2505.03934 (+1), 1502.02011 (-2) is the old one; 2201.10333 entered the sample
  and agrees (104/104). My prediction ignored the redraw.
- Snapshot kb-20261202-20e36ad (sha256 20e36ad5...); db/current points to it; 989 claims (labels:
  fulltext 717, refuted 129, judgement 89, to_verify 36, abstract 10, background 8), locators 1345,
  all resolved.
- I1 final: ingest part held for 4 of 6 ("ok") and refuted for 2201.10333 and astro-ph/0210603
  ("review"); no claim outside 937-987 changed by the remap (the remap touched only the four claims
  on the new papers: 950, 951, 976, 961 and their locator rows, through the new source maps).
- Failed predictions this session: M1 (arXiv API 403), I1 in part (two "review"), Q1's C8 line.
- did / found: see entries b56-1 to b56-4 and stage/REVIEW-wave3.md batch 56. 0 card-hours.

## kb lead batch 62 (2026-12-02, about sixty minutes): package gauge_tt2, its claims 990-1006, three sources

Entry b62-1 (2026-12-02T10:55Z): predictions, written before any rerun, ingest, sample or QA.
- G1 (rerun of run G, gauge_check.py --n 16, same command as kb-20261202-092018-22535c4): every number
  of gauge_check.json equal to the helper's to the bit (sympy and numpy on the same machine and
  inputs); the TT residual of (9.1) after the exact coordinate change <= 1e-12 relative at both
  times and the halved-term control >= 1e-2. Refuted by any number that differs, or by a residual
  above 1e-12.
- G2 (my reading of the script, before trusting G1): the check performs the coordinate change on the
  metric itself (substitution x -> x + xi, Taylor to second order) rather than applying the Lie
  derivative rule it is meant to test. Refuted if the "exact" side is built from the same rule as (9.1).
- I1 (ingest of 2512.15704, 2006.03450, 1909.12708 with claim remap): all three parse "ok" (plain
  LaTeX, one .tex each); the locator rows of claims 994 and 995 (the only ones on these papers)
  still resolve after the remap; no other claim row changes. Refuted by a "review" or "failed"
  parse, an unresolved row, or a changed row outside 994/995.
- S1 (seeded sample of the 13 fulltext claims, strata fixed by id before reading: 996 general
  second-order rule; 997 gauge of the radiation-era kernel; 992, 995 growth of the E terms in the
  synchronous gauge; 998 STOLAS set-up; 1000, 1001 well-posed formulations beyond GR; plus a seeded
  draw of three from 990, 991, 993, 994, 999, 1002): at least 9 of 10 right as worded, at most one with
  a locator or wording defect. Refuted by two or more defects.
- S2 (judgement claims 1003-1006): their numbers equal the run outputs of G (my rerun) and S
  (results/stolas_kt.json and the run directory) to the printed digits. Refuted by any number not there.
- Q1 (QA and snapshot after the ingest): parse rate stays >= 95 per cent (743/771 or better);
  golden hybrid 28/32 papers (27-29) and 23/32 locations (22-24); C8 equation sample is redrawn because
  the paper list grows (it did last time), so its exact count may move: 38-41 of 41; snapshot holds
  1006 claims, every locator row resolved. Refuted by any figure outside these ranges.

Entry b62-2 (2026-12-02T10:58:12Z): outcomes G1, G2, I1, S1, S2; prediction C1.
- G1 HOLDS: run kb-20261202-105456-6a5b413 (gauge_check.py --n 16, 9 s) gives gauge_check.json equal
  to the helper's kb-20261202-092018-22535c4 in every number (only wall_s differs) and a byte-identical
  figure; A2 residual 1.9e-15 (t = 0.4) and 1.5e-15 (t = 1.3), halved-term control 0.18 and 0.13.
  Figure read (three panels: scatter on the equality line, I-T L191 against the E'E' term, growth of
  the E terms with D1 = 0); the left panel shows agreement only at plotting scale, the residual is in
  the JSON; the legend of the right panel overlaps a curve (cosmetic).
- G2 HOLDS: part A builds g~_mn(y) = J^a_m J^b_n g_ab(x(y)) with x = y + eps xi + eps^2 w and Taylor-
  expands g0(t + eps xi0 + ...) and h1(y + eps xi) itself (gauge_check.py L171-195); the right-hand side
  of (9.1) is coded separately (L121-132); the Lie-derivative rule is not used on the "exact" side.
- I1 HOLDS: run kb-20261202-105443-7468e23 (ingest 7.0 s, {"ok": 3}; equation tags 1250; vectors 89
  chunks and 265 equations, check clean); remap touched only 994 (3 rows) and 995 (2 rows).
- S1 REFUTED (two defects where I allowed one): sample run kb-20261202-105622-d021c8d (seed 6220261202;
  strata G 996, K 997, S 992 995, L 998, W 1000 1001; drawn 994, 991, 990). 8/10 right as worded; 996
  right but its locator begins at L1737 while X_ij is defined from L1735; 1000 wrong in one clause
  (beyond-Horndeski "not treated": L1219 says it is in the formalism, L1217 only not in the examples)
  and it quotes an arXiv id found only in the bibliography. Ledger tracks/kb/lead_b62/work/verdicts.tsv.
- S2 HOLDS for 1003, 1005, 1006 (numbers in the run outputs to the printed digits) and in part for 1004:
  the agreement range is printed "4e-11 ... 1e-7" while run G gives 7.0e-12 ... 1.4e-7.
- C1 (prediction for the corrections, plan tracks/kb/lead_b62/plans/plan_corrections.json; dry run in
  scratch/kb/tmp/b62/dry_corr gave 1000 -> 1007, 996 with 4/4 rows resolved, others unchanged): the
  registered apply gives the same, others.json agree, 1007 with 2/2 rows resolved, 1004 annotated.

Entry b62-3 (2026-12-02T11:06Z): outcomes C1, Q1; other work; close.
- C1 HOLDS: run kb-20261202-105813-b3dcf57 gave what the dry run gave: 1000 -> 1007 (2/2 rows
  resolved), 996 relocated (4/4), 1004 annotated; others.json agree.
- Q1 (run kb-20261202-105820-1298d16; report copied to kb/QA_REPORT.md, three figures in
  tracks/kb/lead_b62/figures/, all read): parse 741/768 = 96.5 % over the manifest (the three new
  papers were counted as extras: they were not yet in the additions manifest; all three "ok"):
  HOLDS against the bar, the denominator I wrote (771) was wrong. Golden hybrid 28/32 papers, 23/32
  locations; text 27/21; rerank 28/25: HOLDS. C8 39/41 exact (same as batch 56): HOLDS. Snapshot
  kb-20261202-4b450e2 (sha256 4b450e27...), db/current -> it; 1007 claims, not 1006 as predicted:
  the successor 1007 was written after the prediction (REFUTED as written, by my own correction);
  locators 1384, all resolved. verify-downloads exit 1 for the known gr-qc/9412071 only.
  Figures: the claims figure's legend overlaps the core bar (cosmetic); retrieval and equation
  figures show what the report states.
- Manifest: the three sources entered kb/manifests/arxiv_additions.tsv (87 rows, 771 papers);
  kb/tests/test_meta_papers.py updated, passes. The next QA counts them in the manifest.
- SURVEY.md F1 sentence withdrawn (dated, earlier wording kept).
- arXiv: the fetch tool and the service's three public pages read (api/tou, robots, bulk_data); no
  request to arXiv was sent; note to orch (outbox 20261202T110028Z): the tool fetches e-prints from
  arxiv.org, the bulk-data page reserves export.arxiv.org for programmatic access; three e-print
  requests followed the API 403; proposals a-e. kb sends no API retry (HANDOFF item withdrawn).
- Posts: orch (request arxiv-403-fetch-tool-and-terms), core (info gauge-91-lead-check), E-stoch-inf
  (info claims-990-1006-lead-check). Inbox 1-4 (orch infos of decisions 0069, 0070, 0072 and release
  core-v0.12) acknowledged.
- DISK.md updated (run kb-20261202-110117-49f05d3: kb-data 24.2 GB, scratch/kb 5.0 GB; /data 5.4 T free);
  nothing deleted.
- Failed predictions this session: S1 (two defects, one allowed), S2 in part (1004's range), Q1's
  denominator and claim count. 0 card-hours; no queue entry; no local run left going.

## Lead session of batch 63 (2026-12-02, kb answers Track E's items 2-5; package tracks/kb/lead_b63/)

Entry b63-1 (2026-12-02T12:28Z): what was read, and the predictions of the four checks (one script,
tracks/kb/lead_b63/scripts/answers_check.py, run once under nrpic-run; nothing fetched, decision 0073
item 5). Sources read in the raw store (read as text, nothing executed): 2412.19731v1 cosmo-theory.tex,
numerical-methods.tex, appendices.tex, results.tex L1-160 and L240-410; 1609.00381v2 UserGuide2.tex
L398-620 and the screenshots shot1c2.png, shot2b.png, Pz.png (viewed as images); 2006.16182v2
main_journal.tex L805-846; 2504.05937v2 main.tex L183-400, L600-703.
- F (Florio-Shellard units, first because q0151 waits). m_pl in 2412.19731 is the full Planck mass:
  Friedmann with 8 pi/(3 m_pl^2) (cosmo-theory.tex L77). Predictions: (F1) H0 and phidot0 from their
  slow-roll equations (numerical-methods.tex L39-44, phi0 = 4, m = 1e-4) with G = 1/m_pl^2 reproduce
  8.1934e-4 and -1.6273e-5 to 5 digits, while the reduced reading gives H0 = m phi0/sqrt6 = 1.63e-4
  (refutes nothing but the reduced reading); (F2) eps = -Hdot/H^2 = 4 pi phidot^2/H^2 = 4.96e-3, not
  their "eps_0 ~ 2e-3" (L47) - I predict no definition in their text gives 2e-3 (refuted if eps_V or
  delta does); (F3) Delta_k = L/30 is a length in 1/m_pl (results.tex L43, L154; window
  numerical-methods.tex L148-151): in mode-index units the tanh argument is (2 pi/30)(n - n*), a
  width of 30/(2 pi) = 4.77 index units at every L; (F4) their k_DC is sqrt3 2 pi/L (3.63e-3 at
  L = 3000) and k_Nyq = pi N/L; (F5) the amplitude: under FS's stated conventions (P_h without 16 pi,
  appendices.tex L115-120 normalisation (2 pi/L)^3 on the c2r of Rayleigh amplitudes with <M^2> = 2P,
  window on the amplitude) the lattice standard deviation of h_s at N = 128, L = 3000, H0, k* = 0.1005,
  Delta_k = 100 lies between 0.5e-5 and 5e-5 (their "sigma_h ~ 1e-5", results.tex L314, L391); the
  physical Bunch-Davies value (16 pi/m_pl^2 per polarisation, 1/L^3 measure) is 0.07-0.09 (Track E's
  0.0768, run E-20261201-223300-a81991d); the ratio is (2 pi)^3/(L^{3/2} sqrt(8 pi)) = 3.0e-4 in
  amplitude, independent of the window. Refuted if the stated conventions give sigma off 1e-5 by more
  than a factor 10 (then they do not explain FS's A = 1).
- T (two-field spectrum, 1609.00381 double quadratic: V = p0^2 f0^2/2 + p1^2 f1^2/2, p0 = 1e-5,
  p1 = 9e-5, fields (12, 12), slow-roll velocities, reduced Planck units; screenshots). (T1) slow-roll
  delta N (N = sum phi_i^2/4 exactly along slow roll, P = H^2/(4 pi^2) sum N_i^2) gives the heavy
  field f1 gone near N = 36 after the start (paper L500: "at around 40 e-folds"; refuted if outside
  30-45); (T2) the spectrum normalised at the mode exiting at the start falls by about two decades
  across that point (Pz.png: about 1e-2 near ln k/k_pivot = 28, 4e-3 at 37); my slow-roll curve
  within a factor 2 of those two read-off values if the pivot of Pz.png is the start of the run
  [JUDGEMENT: the pivot is not stated in the text]; refuted beyond a factor 3; (T3) P_zeta at the
  15-e-fold mode of the text (L491) is 1.6e-7 within 30 per cent (an amplitude, not in the paper).
- C (curvaton f_NL, 2006.16182 L818-823, quadratic curvaton, sudden decay): (C1) sympy expansion of
  the nonlinear sudden-decay relation (1 - Omega) e^{4(zeta_r - zeta)} + Omega e^{3(zeta_s - zeta)} = 1
  with zeta_r = 0 and e^{3 zeta_s} = (1 + ds/s)^2 gives zeta = r zeta_s,1 + ... with
  r = 3 Omega/(4 - Omega) and f_NL = 5/(4r) - 5/3 - 5r/6 exactly (refuted by any residual); (C2) a
  numerical delta N (root solve, finite differences) agrees with the formula to 1e-5 at r = 0.1, 0.5,
  0.9 (refuted above 1e-3).
- A (Artigas et al. 2504.05937 anisotropic momentum-constraint variable): (A1) with Artigas's own
  sign fixed by their flat-gauge relation (L604-606, L694-700), the linear identity
  delta D~ = a^3 M_p^2 khat^i khat^j delta At_ij (code sign, K_ij = -(1/2 alpha) d_t gamma_ij, At = the
  conformal traceless curvature, gamma~ = delta at background) holds for arbitrary scalar
  perturbations (A, B, psi, E) and in particular in geodesic slicing (A = B = 0), where delta gamma_2 is
  not zero; i.e. delta D~_i = a^3 M_p^2 (d_j At_ji)^longitudinal; (A2) the isotropic part
  delta D-bar = a^3 (phidot delta phi + 2 M_p^2 delta H) with delta H = -delta K/3 (their L362-381).
  Refuted by any nonzero symbolic residual.

Entry b63-2 (2026-12-02T12:44Z): a development run of the script (scratch/kb/tmp/b63dev, not cited)
showed P-T2's pivot assumption wrong; the source states the pivot. Recorded before the registered run:
- shot6b.png lines 59-63 and 70 (1609.00381): the spectrum of Pz.png is sampled at modes leaving at
  N_exit = 10 + 0.08 i (i < 500), x = ln(kOut/kOut[0]), y = Pz/Pz[0] kOut^3/kOut[0]^3: the pivot is the mode
  leaving at N = 10, not at the start. P-T2 as written (pivot at N = 0) is therefore REFUTED by the
  source itself (dev run: 0.14 at x = 28 against 0.008 read off).
- New prediction T2' (written before the registered run computes it): with the pivot at N_exit = 10,
  the slow-roll delta N curve is within a factor 2 of the three read-off values 0.17 (x = 20), 0.008
  (x = 28), 0.0042 (x = 37); refuted beyond a factor 3. [My estimate: P(10)/P(0) about 0.63 and
  ln k shift about 9.8, which moves the dev curve onto the read-off points.]
- The other parts of the dev run are not judged here; they are judged on the registered run.

Entry b63-3 (2026-12-02T12:36Z): run kb-20261202-123217-e1aeeeb, figure read: panels (a)-(c) show what
results.json says; panel (d) shows the two sides of A1 disagreeing in sign and shape. Cause found in the
script, not in the physics: the numerical panel used s = +1 for the momentum while the symbolic part
(same run) shows that s = -1 is the convention that satisfies the source's flat-gauge relation
(residual 0 for s = -1, -2 k1 k2 B/a for s = +1). A figure bug; the symbolic verdicts stand. Fixed
(sgn = -1 in the figure part) and rerun as the next registered run; prediction for it: panel (d) shows
the two curves on top of each other, max |difference| below 1e-9 of their size.

Entry b63-4 (2026-12-02T12:33Z): outcomes on run kb-20261202-123256-f58e3a9 (the rerun; parts F, T, C
byte-identical in results.json to kb-20261202-123217-e1aeeeb); figure tracks/kb/lead_b63/figures/
fig_answers.png read: four panels show what results.json says.
- F1 HOLDS: H0 = 8.19339e-4, phidot0 = -1.62733e-5 with G = 1/m_pl^2 (paper 8.1934e-4, -1.6273e-5);
  the reduced reading would give H0 = 1.633e-4. m_pl in 2412.19731 is the full Planck mass.
- F2 REFUTED IN PART: eps_H = 4.957e-3 and eps_V = 4.974e-3, neither near their "eps_0 ~ 2e-3"; but one
  quantity of their set-up is: the kinetic fraction phidot^2/(2 rho) = eps_H/3 = 1.652e-3. I predicted no
  quantity would give it; which one they meant is [TO VERIFY] (not stated).
- F3 HOLDS: Delta_k = L/30 is a length in 1/m_pl; the tanh argument is (2 pi/30)(n - n*): width 4.775 index
  units at any L. F4 HOLDS: k_DC = sqrt3 2 pi/L = 3.628e-3 (their 3.63e-3, the (1,1,1) mode), k_Nyq =
  pi N/L = 0.1340, k* = 0.1005, n* = 48; also their k_aH = 2.57e-3 = pi H0 (2.574e-3).
- F5 HOLDS: FS's stated conventions give sigma_h = 2.30e-5 (window on amplitude; 2.43e-5 on power;
  1.18e-5 if the indices 0..N-1 of appendices.tex L22 are taken literally as |k|; one realisation 2.29e-5),
  inside [0.5e-5, 5e-5]; the physical value 0.0765 (Track E 0.0768); the ratio 3.011e-4 = (2 pi)^3/
  (L^1.5 sqrt(8 pi)) to all digits. So FS's A = 1 is their convention, 3.0e-4 of the physical vacuum
  amplitude at this box, dimensionally L-dependent; the scale that reproduces their conventions is
  noise_tensor_scale = 3.0e-4 A (isotropic reading) or 1.53e-4 A (literal-index reading), against
  Track E's 1.303e-4 A (sigma_h = 1e-5 A exactly). All three are "sigma_h ~ 1e-5" at A = 1.
- T1 HOLDS: the heavy field's share of V falls below 1/2 at N = 37.5, |chi| < 0.1 at N = 40.0 (paper
  "around 40", L500). T3 HOLDS: P_zeta(N = 15) = 1.689e-7 (predicted 1.6e-7 +- 30 %), n_s = 0.936 there.
  sum phi_i^2 = 288 - 4N to 2e-10 along the slow-roll path (the identity behind N_i = phi_i/2).
- T2 REFUTED (as written, pivot at N = 0: 0.138 at x = 28 against 0.008); T2' HOLDS with the source's
  pivot (N_exit = 10): 0.163, 0.0077, 0.0039 against 0.17, 0.008, 0.0042 read off Pz.png (within 10 %).
- C1 HOLDS: linear and f_NL residuals 0 (f_NL = 5(Om^2 + 24 Om - 16)/(12 Om (Om - 4)) = 5/(4r) - 5/3 -
  5r/6 with r = 3 Om/(4 - Om)). C2 HOLDS: numerical root solve within 1.2e-6 absolute, 1.4e-5 relative
  over 40 values of Omega in [0.05, 0.999].
- A1 HOLDS for the convention pi^ij = -(M_p^2/2) sqrt(gamma)(K^ij - gamma^ij K) with the code's sign of
  K (the one that satisfies the source's flat-gauge relation; the other sign leaves -2 k1 k2 B/a):
  delta D~ - a^3 M_p^2 khat khat dAt = 0 for arbitrary A, B, psi, E, hence in geodesic slicing, where
  khat khat dAt = (2/3) k^2 E'/a; i k_j dA^j_i = i k_i khat khat dA (residual 0). A2 HOLDS: the source's
  delta H (L362) equals -delta K/3 for arbitrary scalar perturbations. psi and E of app. A (L665-666)
  reproduced from delta gamma_1,2 (residual 0). Numerical panel: max |difference| 2.0e-12 at values up
  to 1e3.

Entry b63-5 (2026-12-02T12:40Z): claims and snapshot, predictions.
- P-K1 (apply of tracks/kb/lead_b63/plans/plan_claims.json, 12 actions; the dry run in
  scratch/kb/tmp/b63/dry gave this): six new claims 1008-1013 (FS units, FS window, FS amplitude,
  PyTransport double quadratic, curvaton f_NL, Artigas split), each verified with the run
  kb-20261202-123256-f58e3a9 as evidence, 21 locator rows all resolved, every other claim unchanged
  (others.json agree). Refuted by any other id, an unresolved row or a changed other claim.
- P-Q1 (QA and snapshot, same command as kb-20261202-105820-1298d16): 1013 claims; locators 1405, all
  resolved; parse, golden retrieval and C8 as in batch 62 (no paper ingested: 771 papers, golden hybrid
  28/32 papers); verify-downloads exit 1 for gr-qc/9412071 only; db/current moves to the new snapshot.
  Refuted by other counts or a new download defect.

Entry b63-6 (2026-12-02T12:41Z): outcomes K1, Q1; answers written.
- K1 HOLDS: run kb-20261202-123455-d83296e wrote claims 1008-1013 (each checked, 21 of 21 locator rows
  resolved), others unchanged (others.json agree), as the dry run gave.
- Q1 HOLDS: run kb-20261202-123503-f6d37da: 1013 claims, 1405 locators all resolved; 771 of 771 manifest
  ids, parse 744/771 = 96.5 %; golden hybrid 28/32 papers, 23/32 locations (text 27/21, rerank 28/25);
  C8 39/41 exact; verify-downloads exit 1 for gr-qc/9412071 only; snapshot kb-20261202-cc21442 (sha256
  cc214426...), db/current -> it. Report copied to kb/QA_REPORT.md; figures copied to
  tracks/kb/lead_b63/figures/qa/ and read (claims, retrieval): they show the report's numbers.
- tracks/kb/lead_b63/TRACK_E_ANSWERS.md: items 2-5 with locators, what Track E may use, what stays open.

Entry b63-7 (2026-12-02T12:42Z): close.
- Post to E-stoch-inf (outbox 20261202T124107Z, info answers-items-2-5-fs-units); orch's decision-0073
  info acknowledged (inbox empty after it).
- DISK.md reread (run kb-20261202-124116-9583dc9): kb-data 26190 MB (db 18242: 20 snapshot files and
  the working db), scratch/kb 5005 MB, /data 5.2 T free; nothing deleted; about 1 GB of the db growth
  since batch 62 not attributed [TO VERIFY].
- REVIEW-wave3.md: section batch 63 (no helper package; own defects listed for a second reader).
- STATUS, HANDOFF, RISKS rewritten. Failed predictions this session: T2 (pivot), F2 in part (eps/3);
  one figure bug fixed before the cited run. 0 card-hours; no queue entry; no local run left going.

## Session 2026-12-02, kb lead of batch 65 (first fetch with the changed tool; answers to Track E)

Entry b65-1 (2026-12-02T16:23Z): start; prediction of the first fetch.
- Merged main (c7a0e96bf). No pause flag. --refusal-status: arxiv and inspire not stopped (no markers).
  Raw store: 2405.10692 present; 2005.12306, 2105.01659, 2111.15280, 2012.02031 absent.
- P-F1 (one call, one id: python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv 2005.12306):
  I expect the export host to serve /e-print/2005.12306 as a gzipped tar of TeX: exit 0, a record
  meta/arxiv/2005.12306.json with status ok, raw/arxiv/2005.12306/v<N>/src/ holding .tex files, no
  marker. Rough odds [JUDGEMENT]: stored 0.7, redirect to another host refused (exit 1, no marker) 0.2,
  404 or other failure 0.05, 403 (marker written, exit 77) 0.05. Refuted by anything but a stored
  source. On any outcome other than stored: no further request to that service in this session.

Entry b65-2 (2026-12-02T16:25Z): outcome of the first fetch; three more, one call each.
- P-F1 HOLDS: python3 -I .../nrpic-fetch-arxiv 2005.12306 exit 0 at 16:23:58Z; record
  kb-data/meta/arxiv/2005.12306.json status ok, url https://export.arxiv.org/e-print/2005.12306, v2, tar,
  609296 bytes, sha256 fab5d390...; src/ holds IGW_JCAP_v2ms.tex and figure PDFs; no marker
  (--refusal-status exit 0). The export host serves /e-print/<id> (no redirect, no refusal).
- Then, one call each, 3 s apart by the tool: 2105.01659 (v3, 4596735 bytes, NGSIGW.tex), 2111.15280
  (v4, 1158612 bytes, FlatWell_arXiv_v4.tex), 2012.02031 (v3, 1576422 bytes, StocPzetak.tex): each exit 0,
  status ok, tex_source true; no marker after the last (16:24:21Z). Titles at their \title lines:
  2005.12306 L51 lognormal peak; 2105.01659 L27 non-Gaussianity and induced GW background; 2111.15280
  L149 statistics of coarse-grained fields in stochastic inflation; 2012.02031 L62 power spectrum in
  stochastic inflation. Nothing in the store is run or compiled (.sty/.bst files are data).

Entry b65-3 (2026-12-02T16:25Z): manifest; prediction of the ingest.
- Four rows added to kb/manifests/arxiv_additions.tsv (group G20, priority 2, decision 0075);
  kb/tests/test_meta_papers.py counts 91 rows, 775 papers; the test passes.
- P-I1 (ingest of the four ids with --remap-claims, equation tags, vectors, vector check; the command of
  kb-20261202-105443-7468e23 with tracks/kb/lead_b65/ids/new4.txt): all four parse "ok" (each has one
  main .tex; 2111.15280 and 2012.02031 \input newcommands.tex, which the parser must follow or ignore
  without failing); no claim row changes (no claim is on these papers yet); vector check clean.
  Refuted by a "review" or "failed" parse, a changed claim row, or a vector check defect.

Entry b65-4 (2026-12-02T16:33Z): outcome I1; reading at locators; predictions of the check run.
- I1 HOLDS: run kb-20261202-162531-32128e1: {"ok": 4} in 8.9 s; remap.json: 0 claim rows on the four
  papers (none changed); vectors 218 chunks and 297 equations embedded, 0 orphaned.
- Read (locators of the stored sources; details in tracks/kb/lead_b65/TRACK_E_ANSWERS.md when written):
  2005.12306 L364-445 (narrow peak: L369-372 takes t -> 0 in the kernel, L411-413 the erf form, L427-438
  the far-IR k^3 and near-IR k^2 branches), L494-541 (broad peak: L513-517 the t-integral at large s with
  the factor 8/(15 sqrt2), L537-541 IR coefficient 8/(5 sqrt pi)), L735-790 (Omega10, Omega11: the IR
  branch L759 prints 3/sqrt(pi); near peak 0.125 A^2/Delta^2, L763, L776-778, L786-790; flat limit 0.783
  A^2, L800). Review 2109.01398 L953-961 and L986 transcribe L411-413 and L776-778.
  2105.01659 L546-553 (F_NL on R itself), L560-568 (one-loop spectrum), L569-689 (seven terms: Gaussian,
  hybrid, reducible; connected C, Z, planar, nonplanar), L786-791 (C and planar larger in the infrared).
  2111.15280 L363-425 (zeta_R = N[Phi0 -> Phi*] + <N(Phi*)> - <N(Phi0)>, backward probability), L1002-1010
  (<N(x)> in the flat well). 2405.10692 L535-547 (lattice stop, zeta_cg = <N(phi,varpi)> minus its grid
  mean, classical N when every cell is on the attractor), L448-451 (noise shell), L605 (bins),
  L745 (parameters; phi0 not printed), Fig_JCAP/power_Starobinsky.pdf looked at (points at n = 1, 1.41,
  1.73, 2, ... are plotted, off the formula below n ~ 4).
- Predictions of the check (tracks/kb/lead_b65/scripts/answers_check.py, one registered run, 1-4 cores):
  P-A1 the mean of (1-d^2)^2 over d in [-1,1] is 8/15 exactly (sympy); refuted otherwise.
  P-A2 with the source's own T(s,t) (L331-336), int_{-xi}^{xi} T dt over 2 xi T(s,0) tends to 8/15
  (within 1e-2 at s >= 6) and over (8/(15 sqrt2)) s^2 e^{-s/sqrt2} tends to 1 (within 5e-2 at s >= 6,
  the leading-order kernel L510-511 drops O(1/s) terms). Refuted by a limit other than 8/15 or 1.
  P-A3 full 2D quadrature of (Omega1) L307-310 for Delta = 0.05 and 0.1: ratio to the narrow-peak erf form
  (Omega4, L376-382) in [0.50, 0.57] for kappa <= Delta/5 and in [0.9, 1.1] for 4 Delta <= kappa <= 0.6.
  Refuted outside those bands.
  P-A4 broad peak, Delta = 1.5, kappa = 1e-4 and 1e-3: full quadrature over (IR) L537-541 in [0.85, 1.15];
  over the Omega11 IR branch L759 in [0.45, 0.62] (8/15 of the former). Refuted outside.
  P-A5 the one-loop correction of ALW L560-568 in dimensionless form equals F^2 int dv int du
  Delta(vk)Delta(uk)/(u^2 v^2) (the package's formula with a = F_NL): two independent quadratures agree to
  1e-6 for a lognormal Delta_g. Refuted by a factor (2, pi, (2pi)^3) between them.
  P-F1 the printed STOLAS parameters (L745) with phi0 = 0 give the kink at N0 = 0.354 +- 0.002 and
  n_* = n_kink x (peak of L748-756) = 4.47 +- 0.01; the printed n_* = 4.47 (L758) bounds |phi0| below
  1e-4 Mpl. Refuted if phi0 = 0 gives n_* outside [4.46, 4.48].
  P-F2 linear lattice variance with L748-756 at phi0 = 0: sigma_zeta over 1 <= |n| <= 32 = 0.0954 +- 0.001
  and over all 64^3 modes = 0.098 +- 0.001 (f4 numbers); refuted by values outside.
- Amendment of P-A2, written before the script exists (16:35Z): expanding the source's log term at
  large s gives T(s,t) = (s^2/2)(1-y^2)^2 [1 + c(y)/(sqrt2 s)]^2 with c(y) = ln4 - ln(3-y^2) - 2 ~ -0.5
  (y = t/xi), so both limits are approached only as 1/s. Restated: the ratio to 2 xi T(s,0) within
  3e-2 of 8/15 at s = 10 and 1e-2 at s = 40; the ratio to L517 between 0.6 and 0.8 at s = 6, rising
  towards 1 as 1/s (within 0.1 of 1 only for s >= 40). The original wording of P-A2 stays on record.

Entry b65-5 (2026-12-02T16:39Z): outcomes of the check (run kb-20261202-163351-f69ab0a; the first attempt
kb-20261202-163336-2c2bc19 failed at the figure on a mathtext label, kept on record).
- Figure tracks/kb/lead_b65/figures/fig_answers.png read: (a) t-average ratio on 8/15, L517 ratio rising
  0.79 -> 0.95; (b) narrow-peak quadrature over the erf form on 8/15 below kappa ~ Delta/2, rising to ~1
  near kappa = 0.6; (c) broad-peak quadrature below both IR formulas, nearer L539; (d) n_* against phi0
  crossing the printed band at phi0 ~ 0. Panel (a) legend touches the curves (cosmetic).
- P-A1 HOLDS: 8/15 exactly.
- P-A2 as first written: the 8/15 part HOLDS (0.5400 at s = 6), the L517 part is REFUTED (0.783 at s = 6,
  not within 5e-2). P-A2 as amended before the script HOLDS: 0.5374 at s = 10, 0.5343 at s = 40; L517
  ratio 0.787, 0.783, 0.828, 0.898, 0.945 at s = 4, 6, 10, 20, 40.
- P-A3: far IR HOLDS (num/(Omega4) 0.5377-0.5403 for Delta = 0.05, kappa <= 0.01; 0.5381-0.5407 for
  Delta = 0.1, kappa <= 0.014); near IR REFUTED in part: 0.811 at kappa = 0.2 = 4 Delta (Delta = 0.05) and
  0.817 at kappa = 0.39 (Delta = 0.1), inside [0.9, 1.1] only from kappa ~ 0.3 (Delta = 0.05; 0.948 at
  0.39, 0.994 at 0.6) and at kappa = 0.6 for Delta = 0.1 (0.969). The approach to 1 is slower than I
  predicted: the erf form needs kappa >~ 6 Delta, not 4 Delta.
- P-A4 REFUTED: num/(IR L539) = 0.814, 0.799, 0.789, 0.797 at kappa = 1e-4, 3e-4, 1e-3, 3e-3 (band was
  [0.85, 1.15]); num/(Omega11 L759) = 0.434, 0.426, 0.421, 0.425 (band [0.45, 0.62]); the two printed IR
  coefficients differ by exactly 8/15. [JUDGEMENT] the 0.8 is the leading-order kernel L510-511 at the
  relevant s ~ 5-8, the same deficit A2 measured independently (0.78-0.83 at s = 6-10); the left-out
  region v < 2 is bounded by 1e-14 ... 9e-6 of the result.
- P-A5 HOLDS: the two quadratures agree to 1.2e-14 (1.0305923787 for sigma = 0.5).
- P-F1 HOLDS: phi0 = 0 gives N0 = 0.35417, n_kink = 1.42424, k_peak/k0 = 3.138829, n_* = 4.47045; n_*
  rounds to 4.47 for phi0 in [-5.6e-5, 6.7e-5] Mpl.
- P-F2 HOLDS: sigma_zeta = 0.095422 over 1 <= |n| <= 32 and 0.097907 over all 64^3 modes (f4: 0.09542,
  0.0979).
- Failed predictions this entry: P-A2 (first wording, L517 part), P-A3 (near IR), P-A4.

Entry b65-6 (2026-12-02T16:44Z): answers written; claims plan; predictions K1, Q1.
- tracks/kb/lead_b65/TRACK_E_ANSWERS.md: (a) a1-a4, (b), (c), what stays open.
- P-K1 (apply of tracks/kb/lead_b65/plans/plan_claims.json, 18 actions, with tracks/kb/lead_b63/scripts/
  apply.py; dry run first): nine new claims 1014-1022 on 2005.12306 (3), 2105.01659 (2), 2111.15280,
  2012.02031, 2405.10692 (2), each verified, every locator row resolved, every other claim unchanged
  (others.json agree). Refuted by other ids, an unresolved row or a changed other claim.
- P-Q1 (QA and snapshot, the command of kb-20261202-123503-f6d37da): 775 papers in the manifest, 1022
  claims, every locator resolved; parse >= 95 per cent (748/775 if the four parse ok); golden hybrid
  27-29 of 32 papers and 22-24 of 32 locations; C8 38-41 of 41 (redrawn as the paper list grows);
  verify-downloads exit 1 for gr-qc/9412071 only; db/current moves. Refuted by numbers outside.

Entry b65-7 (2026-12-02T16:41Z): outcome K1; prediction A6 (written before flat_check.py runs).
- K1 HOLDS: run kb-20261202-163713-3f07d7f wrote claims 1014-1022, each checked, 25 of 25 locator
  rows resolved, others unchanged (others.json agree), as the dry run gave.
- P-A6 (tracks/kb/lead_b65/scripts/flat_check.py, the kernel of L268-269 integrated over the whole
  triangle with P_R = 1): Q = 3 int dv int du T/(u^2 v^2) = 0.82224 +- 2e-5 at all three resolutions
  (Kohri-Terada's 0.8222435684, 1804.08577 L349 comment; Track E f1_kernel 0.8222435635), i.e. 1.050 x
  Pi-Sasaki's printed 0.783 (L800). Refuted by a value within 1 per cent of 0.783, or by resolutions
  differing by more than 1e-5.

Entry b65-8 (2026-12-02T16:44Z): outcome Q1; posts and acks.
- Q1 HOLDS: run kb-20261202-163724-0b822c1: 775 of 775 manifest ids ingested; parse 748/775 = 96.5 %;
  1022 claims, 1430 locators all resolved; golden hybrid 28/32 papers, 23/32 locations (text 27/21,
  rerank 28/25); C8 40/41 exact (redrawn); verify-downloads exit 1 for gr-qc/9412071 only; snapshot
  kb-20261202-0d96057 (sha256 0d96057c...), db/current -> it. Report copied to kb/QA_REPORT.md; figures
  copied to tracks/kb/lead_b65/figures/qa/ and read (claims by owner and label; retrieval ranks per
  question): they show the report's numbers; the claims legend overlaps two bars (cosmetic, tool figure).
- Posts (not yet committed at writing): to orch first-fetch-stored-four-sources; to E-stoch-inf
  answers-f1-f8-f4-after-fetch. Inbox: four messages acknowledged (orch 12:47Z fetch tool, E batch-59
  request, orch decisions 0074 and 0075); E's item 2 (f12 locators in three papers not in the store)
  not done this session: in HANDOFF.

Entry b65-9 (2026-12-02T16:45Z): outcome A6; prediction of the disk reading.
- P-A6 HOLDS: run kb-20261202-164257-d35a315: Q = 0.8222435633, 0.8222435639, 0.8222435639 at
  (ny, xmax) = (64, 1e4), (128, 1e5), (256, 1e6); KT 0.8222435684 (difference 4.5e-9), Track E
  f1_kernel 0.8222435635; 1.0501 x Pi-Sasaki's 0.783 (L800). Figure fig_flat.png read: the integrand in
  x = u + v with the log spike at sqrt3, the zero near x = 2.4 and the power-law tail; title clipped at
  the right edge (cosmetic).
- P-D1 (disk reading, the command of kb-20261202-124116-9583dc9): kb-data grows by about 1.0 GB against
  batch 63 (one snapshot, 0d96057, ~1.0 GB; the four sources ~8 MB raw and a few MB build); scratch/kb
  grows by under 10 MB; /data free about 5 T. Refuted by a kb-data change above 1.5 GB or below 0.8 GB.

Entry b65-10 (2026-12-02T16:50Z): outcome D1; close.
- D1 HOLDS: run kb-20261202-164346-cace008: kb-data 27232 MB (+1042: db +1021, raw +17, build +3),
  scratch/kb 5006 MB (+1); /data 4.9 T free (96 per cent). DISK.md updated; nothing deleted.
- TRACK_E_ANSWERS.md a2 carries the A6 run. STATUS, HANDOFF, RISKS rewritten; review section batch 65
  written; posts to orch and E-stoch-inf; inbox empty.
- Failed predictions this session: P-A2 (first wording), P-A3 (near infrared), P-A4; one failed run
  (figure label). 0 card-hours; no queue entry; no local run left going.

## Batch 67 (kb lead, 2026-12-02, decision 0077 item 1(i))

Entry b67-1 (2026-12-02T18:16Z): fetch outcome; what the fetched paper is; prediction P-B1/P-B2.
- Fetch: `nrpic-fetch-arxiv 2506.11797`, one call 18:09Z, exit 0, stored v2 at
  kb-data/raw/arxiv/2506.11797/v2/src (main.tex 835 lines); --refusal-status before and after: no
  marker. The paper is NOT "USR on the lattice II": it is Caravano's InflationEasy code paper
  (main.tex L40-41; 2604.03628 main.bib L465-473 key Caravano:2025klk = eprint 2506.11797).
  "USR on the lattice II" is Caravano:2025diq = 2506.11795 (2506.11797 main.bib L603-614) and
  paper I is Caravano:2024moy = 2410.23942 (L588-599); both ARE in the store and the manifest
  (kb/manifests/arxiv.tsv L629-630, group G20). Track E's SPEC section 1 ("neither is in the
  corpus") is therefore wrong; no second fetch is needed.
- Read: paper I 2410.23942v3 L147-178 (tanh joins, delta N = 0.5), L245-264 (reconstruction),
  L455-480 (initial slice, 512^3, 0.22 <= k/k_ref <= 45, N = -2 to 5); paper II 2506.11795v2
  L218-233 (separate-universe delta N, constant-field end surface), L352-357 (same box, start of
  delta N at N = 5); InflationEasy L205-266 (vacuum, Rayleigh amplitudes, end surface rule),
  L475-496 (k_IR = 2 pi/L, k_UV = 2 sqrt3 N/L, a_f = 2 N_pts).
- P-B1 (band_check.py, registered): taking L k_ref = 2 pi/0.22 (the 0.22 is the first shell) on
  N_pts = 512, the binned mean of k_eff (InflationEasy eq. eff) over the shell |m| = N/2 = 256 is
  44-46 k_ref (so "45" is the spherical Nyquist shell, not the cube corner 2 sqrt3 N/L = 62.1 and
  not the axis Nyquist 2N/L = 35.8); first shell k_eff = 0.220 k_ref. Refuted if the |m| = 256
  shell mean is outside [43.5, 46.5] (then the 45 comes from another binning and the box is
  TO VERIFY).
- P-B2 (same run): with H constant to the 4 per cent that epsilon <= 0.006 allows over 7 e-folds,
  k_IR/(aH) at N = -2 is 1.5-1.8 (all modes sub-Hubble, as L480 says, but the box mode only by
  a factor ~1.6), k(|m|=256)/(aH) at N = 5 is 0.25-0.35, and ln(2 N_pts) = 6.93 matches the 7
  e-folds of N = -2..5 (InflationEasy default a_f = 2 N_pts, L384, L494). Refuted by a sub-Hubble
  box mode below 1 or a top shell above 0.5 at N = 5.

Entry b67-2 (2026-12-02T18:16Z): outcome B1/B2 (run kb-20261202-181259-56bceba, figure fig_band.png read).
- P-B1 HOLDS by its refutation bound, but below the expected 44-46: with L k_ref = 2 pi/0.22 = 28.56 on
  512^3 the first shell is k_eff = 0.2200 k_ref; the shell |m| = N/2 = 256 has mean k_eff 43.81 k_ref
  (range 35.85-48.96, 825011 modes); the quoted 45 is reached at |m| = 263 (44.98). Not the cube
  corner (62.10) nor the axis Nyquist (35.85). So "0.22-45" = first shell to about the spherical
  Nyquist shell, within 3 per cent [JUDGEMENT: the 0.22 and 45 are rounded; L k_ref ~ 28.6].
- P-B2 HOLDS: box mode k/(aH) = 1.63 at N = -2; shell N/2 0.295 and corner 0.418 at N = 5;
  Delta x = 1/(aH) at N = 2.89; ln(2 N_pts) = 6.93 against the 7 e-folds of N = -2..5.
- Figure read: left panel the shell mean of k_eff bends below the continuum line and crosses the
  45 line next to |m| = N/2; right panel the box mode crosses aH near N = -1.5, the top shell near
  N = 3.8-4.1. Nothing in it contradicts the numbers.

Entry b67-3 (2026-12-02T18:20Z): three F12 fetches; prediction I1 (ingest of four).
- Fetches, one call each with --refusal-status after each: astro-ph/0504045 (18:15:3xZ, v4, main.tex
  892 lines), astro-ph/0603799 (v3, vw06b.tex 2151 lines), astro-ph/0511041 (v4, RSvTimpr-final.tex
  1046 lines); all exit 0, no marker. With 2506.11797: four new sources this session.
- Manifest: four rows added to kb/manifests/arxiv_additions.tsv (95 rows, 779 papers); the counts in
  kb/tests/test_meta_papers.py changed; the test passes.
- P-I1 (ingest of tracks/kb/lead_b67/ids/new4.txt, the command of kb-20261202-162531-32128e1): ok 4 of
  4 (all LaTeX, parse ok), papers 775 -> 779 in kb.sqlite, chunks and equations added, embeddings
  checked; claims unchanged (1022). Refuted by a parse failure or any count other than 779.

Entry b67-4 (2026-12-02T18:22Z): outcome I1; prediction K1 (claims for Track E's f12 request 6).
- I1 HOLDS: run kb-20261202-181708-9e6173d: ok 4 of 4 (2506.11797 score 0.9925, 40 sections, 44 eq;
  astro-ph/0504045 0.8482, 0 sections (letter without sections), 17 eq; astro-ph/0603799 0.9989;
  astro-ph/0511041 0.9993); 779 papers, 1022 claims; embeddings 0 missing, 0 stale.
- P-K1 (tracks/kb/lead_b67/plans/plan_claims.json, 8 actions, apply.py of lead_b63; dry run first):
  four new claims 1023-1026 (Lyth-Rodriguez formula and sign; Vernizzi-Wands double-quadratic f_NL;
  RSvT mass ratio 12 and transient f_NL; the mass-ratio discrepancy between the two texts), each
  verified, every locator row resolved (13 rows), all other claims unchanged. Refuted by other ids,
  an unresolved row or a changed other claim.

Entry b67-5 (2026-12-02T18:20Z): outcome K1; prediction Q1 (QA and snapshot).
- K1 HOLDS in substance: run kb-20261202-181934-7ff60d8 wrote claims 1023-1026, each checked, every
  locator row resolved, others unchanged (others.json agree). The predicted row count was wrong: 15
  rows (3 + 4 + 4 + 4), not 13 (miscounted when writing; no effect on the criterion).
- P-Q1 (QA and snapshot, the command of kb-20261202-163724-0b822c1): 779 papers in the manifest and
  ingested, 1026 claims, every locator resolved (1430 + 15 = 1445); parse >= 95 per cent (752/779 if
  the four parse ok); golden hybrid 27-29 of 32 papers and 22-24 of 32 locations; C8 38-41 of 41;
  verify-downloads exit 1 for gr-qc/9412071 only; db/current moves to a new snapshot. Refuted by
  numbers outside these.

Entry b67-6 (2026-12-02T18:26Z): outcome Q1; prediction D1 (disk reading).
- Q1 HOLDS: run kb-20261202-181952-a5ff9f7: 779 of 779 manifest ids ingested; parse 752/779 = 96.5 %;
  1026 claims on 158 papers, 1445 locators all resolved; golden hybrid 28/32 papers, 23/32 locations
  (text 27/21, rerank 28/25); C8 40/41 exact (41 within 2 %); verify-downloads exit 1 for
  gr-qc/9412071 only; snapshot kb-20261202-3a107e1 (sha256 3a107e17...), db/current -> it. Report
  copied to kb/QA_REPORT.md; figures copied to tracks/kb/lead_b67/figures/qa/ and read (claims by
  owner and label: kb's bar grew by the four checked claims; retrieval ranks per question): they show
  the report's numbers. astro-ph/0504045 entered the C4 INSPIRE sample by the random draw and passed.
- P-D1 (disk reading, the command of kb-20261202-164346-cace008): kb-data grows by about 1.0 GB
  against batch 65 (one snapshot, 3a107e1, ~1.0 GB; the four sources ~10 MB raw; build a few MB);
  scratch/kb grows by under 10 MB; /data free about 5 T. Refuted by a kb-data change above 1.5 GB or
  below 0.8 GB.

Entry b67-7 (2026-12-02T18:27Z): outcome D1; posts, acks, close.
- D1 HOLDS: run kb-20261202-182459-05831ec: kb-data 28268 MB (+1036: db +1022, raw +14, build +1),
  scratch/kb 5007 MB (+1); /data 4.8 T free (96 per cent). DISK.md updated; nothing deleted.
- Posts: E-stoch-inf lattice set-up (18:15Z, d67d008e5, before the rest of the session as asked);
  E-stoch-inf f12 locators; orch fetch record. Inbox: three messages acknowledged (orch 0076, E's
  fetch request, orch 0077).
- Failed predictions this session: P-B1 (held only by its bound, 43.81 below the expected 44-46),
  P-K1 row count (15, not 13). No failed run. 0 card-hours; no queue entry; no local run left going.

## Session: kb lead, batch 68 (2026-12-02, from 20:05Z)

Entry b68-1 (2026-12-02T20:12Z): the draws question read at the sources (decision 0078 item 2).
- No helper packages finished since batch 67 (kb in service mode); this session is the extra.
- Read paper B (2512.14649 v2), paper A (2401.08530 v2), the recipe (2502.06783 v3), STOLAS
  (2405.10692), InflationEasy (2506.11797), 2102.06378, LATTICEEASY (hep-ph/0011159) at the lines of
  tracks/kb/lead_b68/DRAWS.md. Result: paper B and its recipe prescribe ONE complex draw per pair
  +-k with the complex mode function, for the slice and the kicks (B L121, L297, L308-312; recipe
  L852-856, L465); paper A's general formula L452-463 reads as two independent draws; STOLAS says the
  right cross-correlation is the real part (L340); InflationEasy is the one-draw complex reading. No
  text mentions a net momentum. Posted to orch, core, E-stoch-inf at 20:11Z (c6f910aba, 30c1615d9,
  99f98410f), before the numeric check, as the task asked.

Entry b68-2 (2026-12-02T20:13Z): prediction for the numeric check M (before it runs).
Set-up (numpy only, own code, tracks/kb/lead_b68/scripts/momentum_mc.py): massless field in de
Sitter, H = 1, exact mode function u = (H/sqrt(2k^3))(1 + i k tau) e^{-i k tau}, udot = du/dt;
16^3 lattice, k in units of k_min; core's hemisphere (n_x > 0; n_x = 0, n_y > 0; n_x = n_y = 0,
n_z > 0). Statistic per realisation: box mean J_a = -<Pi d_a phi>_V (paper B L356) with spectral
derivatives, normalised m_a = J_a / sqrt(<Pi^2>_V <|grad phi|^2>_V / 3). Readings: R1 one complex
draw per pair (phi_k = u a_k, Pi_k = udot a_k on the hemisphere, conjugate opposite); R2 two
independent draws (phi_k = (u a_k + u* conj(a_{-k}))/sqrt 2 over all k); R3 one draw with the
moduli (phi_k = |u| a_k, Pi_k = sgn(Re u udot*) |udot| a_k). Cases: S = one shell |n| in
[2.5, 3.5) kicked at its crossing sigma = 1 (paper B L519); C = all shells |n| <= 4 (paper B's
k_max = N k_sigma*/4, L512) each kicked at sigma = 1, read when the last crosses; a sigma scan of S.
Predictions:
- M1 (R1, case S): E[m] from the formula Sum_H k_a Im(u udot*) / sqrt(...) is about
  (sqrt 3/2)(1/sqrt 2) = 0.61 in size, mostly along +x (Sum_H k_x > Sum_H k_y > Sum_H k_z on core's
  hemisphere); the Monte Carlo mean over 4000 realisations agrees with the formula within 3
  standard errors per axis and is more than 10 standard errors from zero along x.
- M2 (R2): E[m_a] = 0 within 3 standard errors per axis; the realisation scatter of m_x is about
  1/sqrt(N_modes of the shell) ~ 0.1 to 0.2.
- M3 (R3): J = 0 to rounding (|m| < 1e-12) in every realisation.
- M4: the one-point moments <phi^2>, <Pi^2>, <phi Pi> of R1 and R2 agree within 3 standard
  errors; R3's <phi Pi> is larger in size by sqrt(1 + sigma^2) = 1.414 (case S).
- M5 (R1, case C): E[m_x] smaller than in S (older modes have sigma_now < 1), between 0.1 and 0.6.
- M6 (sigma scan, R1): E[m] follows G sigma/sqrt(1+sigma^2) with a geometric factor G of the shell
  that does not depend on sigma: E[m](0.1)/E[m](1) = 0.141 and E[m](2 pi)/E[m](1) = 1.40, each
  within 5 per cent (Monte Carlo at sigma = 0.1, 1, 4, 2 pi).
Refutation: any number outside these bounds, or R1's mean not along the hemisphere's normal.

Entry b68-3 (2026-12-02T20:18Z): outcome of M1-M6, run kb-20261202-201348-3b45c32 (closed, exit 0,
4 files checksummed; figure fig_momentum.png read: R1 histograms centred at 0.60 (S) and 0.49 (C),
R2 centred at 0, R3 a spike at 0, sigma curve with the Monte Carlo points on it).
- M1 HOLDS: case S formula m = (0.5947, 0.1312, 0.0269), Monte Carlo R1 (0.5955, 0.1317, 0.0266),
  s.e. 0.0016 (within 0.5 s.e. per axis); 370 s.e. from zero along x; along +x (J = -Pi d phi).
- M2 HOLDS for the mean (R2: 0.0009, 0.0003, -0.0008, s.e. 0.0011) and FAILS for the scatter bound:
  sd of m_x = 0.073 (S), below the predicted 0.1-0.2 (1/sqrt(98) = 0.10 was the wrong estimate;
  the k_x-weighted sum has fewer effective terms of one sign... not analysed further).
- M3 HOLDS: R3 |m| <= 2.9e-16 in all 8000 realisations.
- M4 HOLDS: S, <phi Pi> R1 -1.6247 +- 0.0037, R2 -1.6263 +- 0.0045 (formula -1.6253); R3 -2.2979,
  ratio 1.4143 (predicted 1.414); <phi^2>, <Pi^2> agree likewise.
- M5 HOLDS: case C R1 m_x = 0.4897 (formula 0.4901), inside 0.1-0.6 and below case S.
- M6 HOLDS: formula m_x(0.1)/m_x(1) = 0.0837/0.5947 = 0.1407 (pred 0.141), m_x(2 pi)/m_x(1) = 1.397
  (pred 1.40); Monte Carlo at sigma = 0.1, 1, 4, 2 pi within 2.3 s.e. of the formula.
- Recorded in DRAWS.md sections 6 and 7.

Entry b68-4 (2026-12-02T20:22Z): prediction Z for the record of the data package (decision 0078 item 3).
2604.03628 main.tex L614 cites Caravano:2026data = doi 10.5281/zenodo.19387301 (main.bib L912-920);
L615 says the package holds "the raw simulation outputs, the analytical benchmark files used in the
comparisons, and a minimal Jupyter notebook". One GET of https://zenodo.org/api/records/19387301 with
a generic client string, no redirect followed, no file downloaded (script
tracks/kb/lead_b68/scripts/zenodo_record.py, registered run). Prediction:
- Z1: HTTP 200, a JSON record whose title matches the bib title, 2 to 20 files, at least one .ipynb.
- Z2: the files are grouped by model or by kind (raw outputs / benchmarks / notebook), total size
  between 10 MB and 100 GB.
- Z3: no top-level file is named as a parameter file of the large-NG model; the box and the joins
  of that model would sit inside the raw-output file of that model (an archive with InflationEasy's
  params.txt) or nowhere in the package. Refuted if a top-level file names the parameters or the
  potential of that model explicitly.
Refutation of the plan: a non-200 status or a redirect (then stop and report; no second request).

Entry b68-5 (2026-12-02T20:20Z): outcome Z; predictions K (claims) and Q (QA, snapshot).
- Run kb-20261202-201609-dfa5875 (closed; HTTP 200, 4450 bytes, no redirect, generic client string;
  record kept in scratch only, nothing of it committed). Title matches the bib entry; doi
  10.5281/zenodo.19387301, published 2026-04-02, CC-BY-4.0, open access.
- Z1 FAILS in part: one file only, `paper_figures_dataset.zip`, 140,104,139 bytes; no top-level
  .ipynb (the notebook is inside the archive per the description). Z2 FAILS in its grouping clause
  (one archive, not files by model or kind); its size clause holds (140 MB). Z3 HOLDS trivially: no
  top-level parameter file. The record's description says the archive holds the raw simulation
  outputs, analytical benchmark spectra and a notebook for the mild- and the large-non-Gaussianity
  scenarios; whether it holds the input parameters (box, joins) is not said. The inner listing is
  not in the record; a second request (the archive's container listing) was not made (one fetch
  allowed).
- P-K: plan tracks/kb/lead_b68/plans/plan_claims.json (10 actions, apply.py of lead_b63; dry run
  gave new claims 1027-1031, others unchanged): applied, it writes five claims on 2512.14649,
  2502.06783, 2401.08530, 2405.10692, 2506.11797, each verified, 15 locator rows all resolved, other
  claims unchanged. Refuted by an unresolved row or a changed other claim.
- P-Q: QA and snapshot as in run kb-20261202-181952-a5ff9f7: 779 papers, 1031 claims, every locator
  resolved (1445 + 15 = 1460); parse 752/779; golden hybrid 27-29 of 32 papers, 22-24 of 32
  locations; C8 38-41 of 41; verify-downloads exit 1 for gr-qc/9412071 only; new snapshot, db/current
  moves to it. Refuted by numbers outside these.

Entry b68-6 (2026-12-02T20:24Z): outcomes K and Q; prediction D (disk).
- K HOLDS in substance: run kb-20261202-201713-846abfc wrote claims 1027-1031 (2512.14649,
  2502.06783, 2401.08530, 2405.10692, 2506.11797), each verified, every locator row resolved, the
  other 1026 claims unchanged (others.json agree). Row count 16 (5+4+2+4+1), not the predicted 15
  (miscounted the locators of 2512.14649).
- Q HOLDS: run kb-20261202-201725-089c87d: 779/779 ingested; parse 752/779 = 96.5 %; 1031 claims
  on 159 papers; locators 1461 of 1461 resolved (predicted 1460, off by the same row); golden hybrid
  28/32 papers, 23/32 locations (text 27/21, rerank 28/25); C8 40/41 exact (41 within 2 %);
  verify-downloads exit 1 for gr-qc/9412071 only; snapshot kb-20261202-89ac8f9 (sha256 89ac8f93...),
  db/current -> it. Report in kb/QA_REPORT.md; figures in tracks/kb/lead_b68/figures/qa/; the claims
  figure read: E-stoch-inf's checked bar grew by the five claims; nothing else moved.
- P-D (disk reading, the command of kb-20261202-182459-05831ec): kb-data grows by about 1.0 GB
  against batch 67 (one snapshot ~1.0 GB); scratch/kb grows by under 5 MB; /data free about 4.8 T.
  Refuted by a kb-data change above 1.5 GB or below 0.8 GB.

Entry b68-7 (2026-12-02T20:26Z): outcome D; posts; close.
- D HOLDS: run kb-20261202-202237-d00cfea: kb-data 29289 MB (+1021: db +1020), scratch/kb 5008 MB
  (+1); /data 4.6 T free (96 per cent). DISK.md updated; nothing deleted.
- Data package record written to tracks/kb/lead_b68/DATA_PACKAGE.md (our words; nothing of the
  download committed) and posted to orch and E-stoch-inf.
- Failed predictions this session: M2 scatter bound (0.073, predicted 0.1-0.2); Z1 (one file, no
  top-level notebook) and Z2's grouping clause; K and Q row counts (16 rows, 1461 locators; predicted
  15 and 1460). No failed run. 0 card-hours; no queue entry; no local run left going.

## Session kb lead batch 69 (2026-12-02, from 20:26Z)

Entry b69-1 (2026-12-02T20:45Z): prediction A for the data archive of 2604.03628 (decision 0079 item 5),
before any request. Record (run kb-20261202-201609-dfa5875): one file `paper_figures_dataset.zip`,
140,104,139 bytes, md5 bd5f1512792f69222df290116392ac3a, CC-BY-4.0; the description names raw simulation
outputs, analytical prediction files and a notebook for the mild- and large-NG scenarios. Plan: ONE GET of
the record's file link (https://zenodo.org/api/records/19387301/files/paper_figures_dataset.zip/content),
client string `generic-client/1.0`, a redirect to another host refused, into the new empty directory
kb-data/raw/zenodo_19387301/ (script tracks/kb/lead_b69/scripts/zenodo_archive.py, outside it, python3 -I;
nothing executed, the notebook read as JSON text at most; no pickle loaded; .npy only with
allow_pickle=False). Prediction:
- A1 (integrity): HTTP 200, exactly 140,104,139 bytes, md5 as the record says, a valid zip; every member
  path relative, without '..', no symbolic link; total uncompressed between 0.14 and 2 GB. Refuted: any of
  these fails (then stop and report; no second request).
- A2 (layout): one notebook (.ipynb); members grouped by scenario (mild / large NG, the mild part by case
  I/II/III and amplitude); data as text tables (.txt/.dat/.csv) or numpy (.npy/.npz), 20 to 500 members;
  no 3D field cubes of 512^3 (140 MB cannot hold them for 20 runs). Refuted: a 3D field per run, or fewer
  than 10 data members.
- A3 (what Track E asks): the spectra are there as numbers: lattice P_zeta(k), linear (tree-level)
  P_zeta(k) for each amplitude, post-reheating Omega_GW (or P_h) lattice and semi-analytical, and the
  inflation-era tensor power of the large-NG runs (appendix figure). k in units of k_ref (paper L385).
  Refuted: no tensor power of the inflation era, or no linear P_zeta.
- A4 (inputs): the box (L or k_IR), the number of points, the join widths and the anchor of the large-NG
  model are NOT stated in any member as parameters [JUDGEMENT: outputs, not inputs]; at most the k grid
  of the spectra fixes k_IR (= 2 pi/L) and N (k_max), as for the mild cases 0.22-45 k_ref, 512^3 (U:L475-480).
  Refuted: a member states a join width, a smoothing parameter or the anchor (phi, phi_N, V) of the large-NG
  model.
- A5 (Track E's fitted width, checked only if A3 holds): E's tree-level large-NG spectrum at P_max = 1e-3
  (run E-20261202-185017-0407700, w = 0.2069, peak 4.187 k_ref) and the package's linear spectrum of the
  same amplitude agree in peak position within 10 per cent and in shape within a factor 1.5 over
  [0.3, 3] k_peak; Case I (w = 0.5 printed) agrees within 5 per cent in position and 20 per cent in shape.
  Refuted: a position off by more than 20 per cent or a shape off by more than a factor 2 for large NG
  (then the width, the anchor or the normalisation of E differ from the paper's).

Entry b69-2 (2026-12-02T20:37Z): outcome A; prediction B for the reading (before the reader runs).
- Run kb-20261202-202907-264e506 (closed): HTTP 200 from zenodo.org, no redirect, 140,104,139 bytes, md5
  bd5f1512...ac3a = the record, sha256 674bf392...a42f; a valid zip of 1119 members (1031 files: 668 .dat,
  359 .txt, 3 .pdf, 1 .ipynb), 420,236,898 bytes uncompressed, no member with an absolute path, '..',
  symbolic link or ratio above 1000. A1 HOLDS (0.42 GB, inside 0.14-2). A2 HOLDS in part: one notebook,
  grouped by scenario (data/caseI, caseII, caseIII, caseI_etaIII=-5 = the large-NG model, its _noGWs twin;
  Pot_Scan_* = the analytical side), no 3D cubes; text tables only (no numpy files). A3 HOLDS on its face
  (Pot_Scan_*/<log10 Pmax>_spectrum.txt, _Omega_GW.txt, data/*/results/spectraN.dat, spectraGW.dat).
  A4 FAILS: the package holds the BACKGROUND of every row as numbers (Pot_Scan_*/<..>_Phi.txt,
  _PhiP.txt, _H(N).txt, _potential.txt), from which the joins and the anchor can be read, and the box
  (info.dat: Grid size=512^3, L=10, f0=2.918124, fd0=-0.067277, rescale_B=5.477226e-05) of each run.
  Members read are extracted one by one (runs kb-20261202-203242-e1816f2, kb-20261202-203428-736a35b)
  into kb-data/raw/zenodo_19387301/members/; the notebook read as JSON text only (it aligns the lattice k
  axis to k/k_ref by the ratio of the peaks of the P = 1e-4 run, lattice over tree level; Omega_GW today =
  2.4e-5 x the file's value). Seen while choosing members, before any computation: Phi.txt starts at
  N = -7 with phi = 3.5, PhiP = -0.113137 (eps = 0.0064); potential.txt is log10(phi), log10(V).
- Prediction B (script tracks/kb/lead_b69/scripts/read_package.py, registered, figure):
  B1 tree-level peaks (spectrum.txt, log-parabola): P_max = 1.00e-3 within 2 per cent for both -3 rows;
     Case I at 4.25 k_ref within 5 per cent of Track E's 4.252, large NG within 10 per cent of E's 4.187.
     Refuted outside these.
  B2 joins of the large-NG row (eta_H = eps - phi_NN/phi_N from PhiP.txt, fitted with E's four-stage tanh
     template, levels 0, 8, -5, 0 and one width per join): widths between 0.1 and 0.3 and eta_H peaking
     below 8 (as E's 6.9 with w = 0.2069). Refuted: a width below 0.1 or above 0.3, or eta_H reaching 7.9.
  B3 anchor: N_in (the eta_H = 4 crossing of the first join) lies 5 to 9 e-folds after the anchor point
     (phi = 3.5); V(3.5) within 2 per cent of 3.2e-9. Refuted outside these.
  B4 Track E's tree-level spectra (run E-20261202-185017-0407700) against the package's spectrum.txt
     (prediction A5 of entry b69-1, restated): Case I within 20 per cent over [0.3, 3] k_peak; large NG
     within a factor 1.5. Refuted: large NG off by more than a factor 2 somewhere in that range.
  B5 appendix figure: the notebook's post-reheating formula Omega = [(k/a)^2 P_h + P_h'] / (12 H^2) applied
     to the inflation-era files (last time, a and H of sf.dat), k aligned as the notebook does, gives the
     -3 curve of the paper's appendix figure (rendered in scratch: peak about 1e-22 near 5 k_ref) within a
     factor 3. Refuted: a factor above 3, or a peak outside 3-7 k_ref.

Entry b69-3 (2026-12-02T20:45Z): outcome B (run kb-20261202-203720-367fd47, closed; figure fig_package.png
looked at: E's tree-level curves lie on the package's from 0.1 to 100 k_ref except at the infrared dip; the
package's eta_H(N) and E's w = 0.2069 template are indistinguishable by eye; the inflation-era panel sits
seven decades above the paper's appendix figure).
- B1 HOLDS: tree-level peaks 0.99746e-3 at 4.2528 k_ref (Case I, Pot_Scan_Case_I/-3._spectrum.txt) and
  0.99484e-3 at 4.2181 k_ref (large NG, Pot_Scan_Case_I_etaIII=-5/-3_spectrum.txt); E 4.2516 and 4.1870
  (ratios 0.9997, 0.9926).
- B2 HOLDS: the package's large-NG eta_H(N) (from -3_PhiP.txt) is the four-stage tanh template with ALL
  THREE widths 0.200 (fixed levels 0, 8, -5, 0: 0.2001, 0.1997, 0.2001, rms 6.4e-4; free levels 8.009,
  -5.002: 0.2004, 0.2000, 0.2003), joins at N_in, N_in + 0.5978, N_in + 1.5976; eta_H peaks at 7.03. Case I:
  widths 0.4999, 0.4998, joins at N_in and N_in + 1.7558 (the table's formula gives 1.73).
- B3 HOLDS: the anchor is phi = 3.5, phi_N = -0.113137 (eps = 0.0064) exactly 7.000 e-folds before N_in in
  both rows (Phi.txt, PhiP.txt start at N - N_in = -7); V(3.5) = 3.17675e-9 in both rows (potential.txt;
  0.73 per cent below the printed 3.2e-9), so the rows differ only in Delta N. H(N).txt is the same
  background on a clock that starts at the anchor (H(0) = sqrt(V/(3 - eps)) to 6e-16 relative).
- B4 HOLDS: E over package, tree level, over [0.3, 3] k_peak: Case I 1.0013-1.0028, large NG 0.978-1.083;
  outside that band the ratio departs near the infrared dip (0.06-0.1 k_ref, below the box) and around the
  zero at 15 k_ref (large NG 0.56-2.39 over E's whole range, Case I 0.40-3.91).
- B5 FAILS: the code paper's formula (2506.11797v2 L791-794, the notebook's post-reheating recipe) applied to
  the inflation-era spectraGW.dat/spectraGWdot.dat at the last time (a = 1024.05, H = 2.993e-5) gives a peak
  of 1.25e-15 at 7.6 k_ref, about 1e7 above the appendix figure's -3 curve (about 1e-22 near 5 k_ref). The
  normalisation of that figure is not in the package (no notebook cell makes it): [TO VERIFY]; only the raw
  arrays are given to Track E.
- Units read: modes.dat is the mean effective |k| per bin in reduced Planck units, comoving with a = 1 at the
  lattice start (first bin = 1.4164 k_IR, k_IR = 2 pi rescale_B / L = 3.4414e-5); the lattice starts at
  phi = f0 = 2.918124, 1.94 e-folds before N_in; physical k_ref = e^{1.94} H(N_in) = 2.170e-4 (Case I),
  2.168e-4 (large NG); the notebook's alignment uses 2.261e-4 and 2.210e-4 (4.2 and 1.9 per cent larger).
  k_IR = 0.159 k_ref, first bin 0.22 k_ref, per-axis Nyquist 40.6 k_ref, last bin 44.8 k_ref (physical k_ref).
- Failed predictions so far this session: A4 (inputs absent: they are present as background tables), B5.

Entry b69-4 (2026-12-02T20:42Z): prediction D (disk), the command of run kb-20261202-202237-d00cfea.
kb-data grows by about 145 MB against batch 68 (the archive 140 MB in kb-data/raw/zenodo_19387301 and 1 MB of
extracted members; db unchanged: no snapshot this session); scratch/kb grows by under 5 MB (five small run
directories, the scratch renderings and the debug pass). Refuted by a kb-data change above 0.3 GB or below
0.1 GB, or a db change.

Entry b69-5 (2026-12-02T20:50Z): outcome D; close.
- D HOLDS: run kb-20261202-203954-c43d407: kb-data 29429 MB (+140, all raw: the archive and its members),
  db 21305 MB unchanged, scratch/kb 5009 MB (+1); /data 4.5 T free (96 per cent). DISK.md updated; nothing
  deleted.
- Posted to E-stoch-inf (20:39Z) and orch (20:40Z); decision 0079 acknowledged; REVIEW-wave3 section batch 69;
  STATUS, HANDOFF, RISKS (two rows: the package's numbers beyond what was checked; the untrusted archive).
- Failed predictions this session: A4 (inputs present as background tables) and B5 (inflation-era
  normalisation, off by about 1e7). No failed run. 0 card-hours; no queue entry; no local run left going.

## Session kb lead batch 74 (2026-12-03, from 22:14Z; decision 0085 item 3(c): novelty search for F1 and F2)

Entry b74-1 (2026-12-03T22:20Z): state and predictions, written before any outside query, fetch or reading.
- State: worktree clean after `git merge main`; no kb helper ran in batch 74, so no package to review; no kb
  card job, queue entry or local run. Corpus (db/current kb-20261202-89ac8f9): 779 papers. Already in it, by
  paper_id (checked 22:15Z): 2006.15122 (art of simulating, part I), 2102.01031 (CosmoLattice), 1905.06300,
  1506.04732, 2111.15280, 2311.03281, 2203.13852, 2012.06551, 2111.07437, 2101.05741, 2210.17441, 2206.11234,
  2408.09964, 1308.4754, 0808.1786, 2012.02031, 2405.10692, 2502.06783, 2401.08530, 2512.14649, hep-ph/0011159,
  2506.11797, 2102.06378. Not in it (candidates, ids from memory: each checked against INSPIRE metadata or a
  citing bibliography before a fetch): 2008.07497, 0809.4904, 1703.00447, 1807.09057, 2109.12898, 1806.10126,
  1408.5002, 1811.02175, 1708.01734, 2007.03693.
- P-F1a (net momentum): NO text, inside or outside the corpus, states that a realisation of one complex draw
  per +k/-k pair with a complex mode function carries a net (box-mean) field momentum or a homogeneous
  momentum-constraint residual. Refuted by one such sentence.
- P-F1b (the two-draw form): the TWO-draw (left- and right-moving waves with independent phases) form is
  standard in the preheating lattice codes and will be found stated there as the construction of a Gaussian
  field with the right spectrum, most likely in the art-of-simulating review (2006.15122) and in DEFROST
  (0809.4904), and Frolov's "bug" of LATTICEEASY (named by 2102.06378) will turn out to be about the
  initial field-velocity correlation or the travelling-wave content. I expect the reason given there NOT to be
  the net momentum (rather: the right two-point functions, or a non-zero Wronskian/standing waves). Refuted
  if the review or DEFROST name a net momentum or a preferred direction as the reason.
- P-F1c (the cross-spectrum): the statement that the classical noise correlation is the REAL part of the
  field-momentum cross spectrum (the imaginary part being the commutator, dropped in classicalisation) is
  ALREADY STATED: in Pinol, Renaux-Petel, Tada (2008.07497, cited by STOLAS L340) and in Grain-Vennin
  (1703.00447); Burgess et al. (1408.5002) on the commutator. Refuted if none of the three says it.
- P-F1d (momentum constraint and the noise): the ultra-slow-roll debate (Cruces-Germani-Prokopec 1807.09057;
  Pattison et al. 1905.06300; Cruces-Germani 2109.12898; Jackson et al. 2311.03281; Artigas et al.
  2408.09964) discusses the momentum constraint as the condition for the separate-universe/delta-N picture
  (the shift and the decaying mode), not as a constraint violated by the noise terms themselves. Refuted if
  one of them states that the noise as implemented violates the momentum constraint at first order or gives a
  homogeneous residual.
- P-F2 (second order not fixed): the ambiguities of the stochastic formalism beyond leading order are ALREADY
  STATED in general form: Ito against Stratonovich and the time variable (Vennin-Starobinsky 1506.04732;
  Pinol et al. 1806.10126 "anomalies"; Tokuda-Tanaka 1708.01734), the slicing for the noise (Pattison et al.
  1905.06300: uniform-N gauge; Tada-Vennin 2111.15280), and the higher-order corrections to the noise (EFT
  side: Cohen-Green 2007.03693, Gorbenko-Senatore 1911.00022). So F2 will be PARTLY: the general claim
  "first-order stochastic dynamics leaves second-order quantities choice-dependent" is in the literature; the
  specific statements (constraint-satisfying kicks in full GR leave one free scalar function; three named
  choices fix it; the TT field does not depend on it; measured skewness changes) are NOT FOUND. Refuted (toward
  ALREADY STATED) if a paper states the free function left by the constraints after momentum-only kicks, or
  (toward NOT FOUND) if none of the named papers states a choice-dependence of a second-order quantity.
- P-Q (INSPIRE queries): hit counts between 0 and a few hundred per query; the most specific queries for F1
  ("net momentum" with "stochastic inflation" or "lattice initial conditions") give 0 to 5 hits and none
  relevant. Refuted by a relevant hit in a specific query.

Entry b74-2 (2026-12-03T22:42Z): what was queried and fetched; predictions of run A (ingest and query table).
- 35 INSPIRE queries (tracks/kb/novelty_f1f2/queries.tsv; answers in kb-data/meta/inspire/query/, 22:16-22:21Z).
  e6-e8 (refersto:arxiv:<id>) were NOT honoured by the service as sent (25376 hits each, the newest records
  of the whole database): recorded as a failed query form, not as a result. Fetched, one id per call, nine
  sources (the cap was ten): 2008.07497, 1703.00447, 1807.09057, 2605.00476, 1806.10126, 2303.17375, 2609.19478,
  2006.14597 (e-prints, all ok); 0809.4904 e-print FAILED ("truncated gzip stream", no marker), then its PDF ok.
  Ids taken from INSPIRE records of the hits (titles match), not from memory; my remembered id 2109.12898 for
  Cruces-Germani "Foundations" was WRONG (it is 2107.12735, already in the corpus): not fetched.
- Already read at the source (22:22-22:40Z, raw store, untrusted, nothing executed): 2006.15122v3 main.tex
  L2753-2757, 2102.01031v2 mainV2.tex L1166-1171, 2008.07497v3 main8_1strevision.tex L815, L1900-1905,
  1703.00447v4 StochaAttractor.tex L371, L414-422, L454, L531-537, 2303.17375v2 L765, L878-879, 0809.4904v2 PDF
  pp. 6-7 (Sec. IV, Eqs. 34-35, 41 and the LATTICEEASY paragraph), 2610.32592v1 (thesis) appendix.tex L452-467,
  chap_SINR.tex L248, chap_SIGR.tex L185, L634, conclusion.tex L28; 2605.00476v1 main.tex L215, L534;
  1806.10126v2 L86-101; 1506.04732 stochacorr.tex L66-116; 2411.12465 main.tex L38, L241.
- I (run A, ingest of the nine with --remap-claims, equation tags, vectors, vector check): the eight TeX sources
  parse "ok"; 0809.4904 (PDF only) parses "review" or "failed" (the ingest is built for TeX) and is then listed
  as such, not forced; no claim row changes (none points into these papers). Refuted by a TeX source not "ok"
  or by a changed claim row.
- Q (run A, query_table.py): 35 queries, none missing, zero-hit queries a1, a6, b5, c5, d4, d5, e1, the same
  table as the scratch test of the script (22:40Z). Refuted by any difference.

Entry b74-3 (2026-12-03T22:47Z): outcomes I and Q; NOVELTY.md written; predictions C (claims), S (QA, snapshot), D (disk).
- I HOLDS in substance: run kb-20261203-222737-1a856f2 (ingest 19.3 s, {"ok": 8, "download-problem": 1}): the eight
  TeX sources "ok" (scores 0.90-0.9997); 0809.4904 not ingested ("download-problem": its e-print record is failed;
  the ingest reads TeX only), which is the "failed" branch I allowed; remap.json touched no claim. Corpus 779 -> 787
  papers; vectors check clean (missing 0, stale 0).
- Q HOLDS: 35 queries, none missing, zero hits for a1, a6, b5, c5, d4, d5, e1; the hits and corpus columns equal the
  scratch test of 22:40Z (diff empty). Figure fig_queries.png looked at: left panel hit counts by family (log), right
  panel of the first 25 hits those in the corpus before (blue) and fetched (red); e6-e8 grey at 25376 (citation form
  not honoured). 17 returned hits were fetched now.
- NOVELTY.md (tracks/kb/novelty_f1f2/): F1 PARTLY, F2 PARTLY; tables with locators, the 35 query strings and counts,
  citations, objections, prediction outcomes.
- C (run B, apply of plans/plan_claims.json, 30 actions; dry run in scratch/kb/tmp/b74/dry2 at 22:45Z): claims 1032-1046
  added and verified, each with 1/1 locator row resolved; others.json agree (no other row changes). Refuted by any
  difference from the dry run.
- S (run C, verify-downloads, QA, snapshot): parse rate over the manifest >= 95 per cent (787 ingested papers, 788
  manifest rows: 0809.4904 counts as not parsed); golden hybrid 27-29 of 32 papers (28 last time); snapshot holds 1046
  claims with every locator row resolved (1384 + 15 + rows of earlier claims unchanged); verify-downloads exit 1 for
  the known gr-qc/9412071 and now also 0809.4904 (e-print failed, PDF present). Refuted by a figure outside these.
- D (same run C, ionice du): kb-data grows by about 0.05 GB raw (nine sources, PDF 1.1 MB) and about 1 GB in db (one new
  snapshot of the grown database); scratch/kb by under 10 MB. Refuted by kb-data growth above 2 GB or below 0.5 GB.

Entry b74-4 (2026-12-03T22:43Z): outcomes C, S, D; close of the search.
- C HOLDS: run kb-20261203-223537-fdab0df: claims 1032-1046 added and verified (15 x 1/1 locator rows resolved);
  after.tsv equal to the dry run in every column compared; others_unchanged true.
- S HOLDS in substance: run kb-20261203-223547-3f82ab3: parse 760 of 788 = 96.4 per cent (bar 95 met); golden
  hybrid 28/32 papers, 23/32 locations; text 26/21; rerank 28/25; C8 equation sample 37/41 exact (39 within 2 %;
  last time 39/41 exact: the sample is redrawn when the paper list grows, as noted at b62); claims 1046 on 168 papers,
  locator rows 1476, all resolved (my "1384 + 15" baseline was b62's count, wrong; the bar "every row resolved"
  holds); verify-downloads exit 1 for gr-qc/9412071 and 0809.4904 (problem, extra), as predicted. Snapshot
  kb-20261203-84422b5 (sha256 84422b5f...), db/current -> it. Figures looked at: fig_qa_claims (E-stoch-inf bar
  grew by the 15 checked claims; the legend still overlaps the core bar, cosmetic), fig_qa_retrieval (as the report).
- D HOLDS: kb-data 29429 -> 30525 MB (+1096: db +1036, the new snapshot; meta +35; raw +19; build +5); scratch/kb
  5009 -> 5010 MB; /data 3.7 T free (97 per cent). Nothing deleted.
- Failed predictions of this session: P-F1b in part, P-Q in part (NOVELTY.md section 6); the claim-count baseline
  of S. No failed run. 0 card-hours; no queue entry; no local run left going.

## Session kb lead batch 78 (2026-12-06, from 13:53Z; decision 0090 item 5: the zero-point energy in the lattice literature)

Entry b78-1 (2026-12-06T13:58Z): state, and predictions BEFORE any source line is read or any query sent.
- State: kb/main merged with main (979681b8a); no helper package has finished since the lead session of batch 74
  (kb/main log: the b74 commits are the last of kb); worktree clean; no kb run, queue entry or card job going;
  inbox 6 (decisions 0086 to 0090, release core-v0.14). Fetch tool: neither service stopped.
- Question (decision 0090 item 5): what do lattice simulations of inflation or preheating, which put every lattice
  mode in its vacuum state, do with the ZERO-POINT ENERGY of those modes in the expansion rate. Our number to place:
  core's solved slice moves K_0 (= -3) by -3.766e-7 at 32 cells and -6.0125e-6 at 64 cells (run
  core-20261205-165118-6b78e30; ratio 15.97, fourth power of the cut-off); 0.8 per cent at 512 by extrapolation.
- Package: tracks/kb/zero_point/ (ZERO_POINT.md, queries.tsv committed with this entry, scripts, plans, results,
  figures). Sources named by the task: 2412.19731, 2410.23942, 2506.11795, 2604.03628, 2506.11797; 2006.15122,
  2102.01031, 0809.4904 (PDF only, read as text in scratch), LATTICEEASY = hep-ph/0011159 (in the store); then at most
  six further ids found by the queries of queries.tsv (fetched one id per call).
- Predictions [JUDGEMENT, from background, to be tested at source lines]:
  P-ZP1 (preheating codes: LATTICEEASY, DEFROST, CosmoLattice and its review): the scale factor follows the
   volume AVERAGE of the lattice energy and pressure, so the fluctuations enter the Friedmann equations; the vacuum
   part is LEFT IN, not subtracted, and argued small at the start (energy of the fluctuations against the inflaton
   condensate); the initial Hubble rate is set from the homogeneous field alone, so the Hubble constraint is
   violated at t = 0 by the fluctuation energy; at least one of them states that violation or the size of the
   fluctuation energy. Refuted for a paper by: a(t) from the homogeneous field alone (fluctuations not in Friedmann),
   or an explicit subtraction of the vacuum energy in the expansion law.
  P-ZP2 (lattice inflation papers 2410.23942, 2506.11795, 2604.03628 and the code 2506.11797): fluctuations enter
   the expansion through the lattice average (self-consistent a); the vacuum modes are LEFT IN; their effect is
   kept small by a band of populated modes not far above the Hubble scale (k_max/aH of order tens to a few hundred)
   and by H/M_p small; no counter-term in the potential; at most a sentence that the energy of the fluctuations is
   negligible, probably without its number. Refuted by: a counter-term, a renormalised (vacuum-subtracted) energy
   density in the expansion, or a stated number for the zero-point share.
  P-ZP3 (numerical relativity with vacuum fluctuations: 2412.19731 named; from the store also 2502.06783,
   2512.14649, 2401.08530): the Hamiltonian constraint is solved with the fluctuation energy included (through K or
   the conformal factor); nothing subtracted; at most one of them names the zero-point energy as such. Refuted by
   a subtraction or a counter-term in any of them.
  P-ZP4 (overall): published practice = "left in, argued or shown small, kept small by the band"; a counter-term in
   the potential is used by NONE of the named papers; a restricted band (a cut-off on the populated modes chosen
   against the Hubble scale) is what most inflation papers use; our ruling "state the printed shift" is in line
   with the practice and stricter than it (the papers do not print the shift). Refuted by: a named paper with a
   counter-term or subtraction in the expansion, or a majority that populates every lattice mode to Nyquist without
   any statement.
  P-ZPQ (queries): z1, z3, n1 return under 25 hits each; z6 returns the lattice-inflation papers of Caravano et
   al. (2102.06378 among them, not in the store); at least one returned paper, not yet in the store, states the
   treatment of the vacuum energy in the expansion of a lattice code; I fetch at most six. Refuted by: no such paper
   among the first 25 hits of all queries.

Entry b78-2 (2026-12-06T14:05Z): what was queried and fetched; predictions of runs A, B, C (before each runs).
- Ten INSPIRE queries sent 13:55-13:58Z (queries.tsv, one call each, --size 25; answers in
  kb-data/meta/inspire/query/). Scratch test of the table script (scratch/kb/tmp/b78/pre, not a result): hits
  z1 130, z2 42, z3 12, z4 25, z5 39, z6 1, n1 11, n2 28, n3 0, n4 5. P-ZPQ: z1 is NOT under 25 (130, a full-text
  match anywhere; the first 25 are quantum-cosmology papers, none a lattice code): that clause FAILED as written;
  z3 (12) and n1 (11) held; z6 returned 2102.06378, which IS in the store (my "not in the store" was wrong).
- Six ids fetched one per call (cap six), all e-prints "ok": 2204.11867 (mass renormalisation in lattice false
  vacuum decay), 2404.17654 (Ricci reheating on the lattice), 2209.13616 (Caravano thesis, cited by 2506.11797 bib
  key Caravano:2022yyv), 2512.15627 (art of simulating II), 2406.17468 (classical lattice against 2PI Hartree),
  2112.08388 (non-minimally coupled scalars on the lattice, Jordan frame). Raw: 2.1, 8.4, 35, 8.6, 1.8, 17 MB.
  Six manifest rows (kb/manifests/arxiv_additions.tsv, G20) and the counts of kb/tests/test_meta_papers.py
  (110 rows, 794 papers; test passes).
- Run A (zp_table.py: table and figure; kb ingest of the six with claim remap, equation tags, vectors, vector
  check). Predictions: Q: the table equals the scratch test in every column (refuted by any difference); the
  figure has the same two panels. I: six TeX sources ingest "ok" (scores >= 0.85; the thesis, many files, the one
  most likely lower), corpus 787 -> 793 papers, remap touches no claim row, vector check clean (missing 0, stale
  0). Refuted by a source not "ok", a count other than 793, or a claim row changed.
- Run B (apply.py on plans/plan_claims.json, claims added and verified at their source lines; a dry run in scratch
  first). Prediction: every added claim gets 1/1 locator row resolved, others.json agree. Refuted by any
  unresolved locator or any other row changed.
- Run C (verify-downloads, QA, snapshot, status, disk). Predictions: parse >= 95 per cent over the manifest (794
  rows; 0809.4904 not parsed); golden hybrid 27 to 29 of 32 papers; every claim locator row resolved;
  verify-downloads exit 1 for the known gr-qc/9412071 and 0809.4904; kb-data grows by 0.07 GB raw and about 1.1 GB
  in db (one snapshot); /data free about 3.0 T. Refuted by a figure outside these.

Entry b78-3 (2026-12-06T14:12Z): outcomes of run A; ZERO_POINT.md written; run B next.
- Run kb-20261206-140425-180e0f3 (completed, exit 0).
  Q HELD: the query table equals the scratch test in every column; the figure is byte-identical to the scratch
  one. I looked at it: panel (a) has the hit counts with the in-corpus and fetched marks; panel (b) has the
  continuum estimate with the cut-offs the papers state or imply.
  I FAILED AS WRITTEN for one source: 2209.13616 (the thesis, 106 sections) was ingested with status "review",
  score 0.6969, below my bar of 0.85. The other five are "ok" (0.9466 to 1.0). Corpus 787 -> 793 papers, as
  predicted. The remap touched no claim row. Vector check clean (missing 0, stale 0). The thesis is in the
  corpus and its claim locator resolves (dry run below). Only its parse score is low.
- ZERO_POINT.md written (verdict table of 22 sources with locators, header paragraph, what was not found,
  predictions judged). The outcomes of P-ZP1 to P-ZP4 and P-ZPQ are in its section 6.
  P-ZP3 is PARTLY REFUTED: no NR source solves the constraints with the fluctuation energy in K; all four
  stop at linear order.
- Claims plan: 23 add+verify pairs. Dry run in scratch/kb/tmp/b78/dry: new ids 1047-1069, every locator row
  resolved, others unchanged. Run B prediction as in b78-2.

Entry b78-4 (2026-12-06T14:20Z): outcomes of runs B and C; close of the reading.
- B HELD: run kb-20261206-140836-f42fa61 added and verified claims 1047-1069, each with 1/1 locator rows
  resolved (2/2 for the LATTICEEASY one). after.tsv equals the dry run. others_unchanged true.
- C HELD: run kb-20261206-140846-4be8630. Parse 765 of 794, 96.3 per cent (bar 95 met). Golden hybrid 28/32
  papers, 23/32 locations; rerank 28/25. C8 equation sample 38/41 exact. Claims 1069 on 175 papers, locator
  rows 1500 of 1500 resolved. verify-downloads exit 1 for gr-qc/9412071 and 0809.4904, as predicted. Snapshot
  kb-20261206-3a8816e, db/current -> it. Disk: kb-data 30525 -> 31666 MB (+1141; db +1043, raw +73, meta +22,
  build +5); scratch/kb 5011 MB; /data 3.0 T free. Figure fig_qa_claims.png looked at: the E-stoch-inf bar
  grew by the 23 checked claims; the legend overlap is old and cosmetic.
- A finding of my own procedure: a wait loop that used `pgrep -f` with the run's purpose string matched its
  own shell and never ended. I stopped it by its task id. Nothing else was touched.
- Failed predictions this session: P-ZPQ (z1 hit count; 2102.06378 already in the store), P-ZP2 (band near aH,
  for the Friedmann codes), P-ZP3 in part (constraints with the fluctuation energy in K), P-ZP1 in part
  (initial H from the homogeneous field not confirmed; size stated only qualitatively), run A clause I (thesis
  parse score). No failed run. 0 card-hours. No queue entry, no card job, no local run left going.
