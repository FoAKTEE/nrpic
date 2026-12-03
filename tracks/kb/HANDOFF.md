# HANDOFF of kb

State (2026-12-03 ~22:50 UTC, end of the kb lead session of batch 74). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261203-84422b5 (new this session):
787 papers, 1046 claims, every locator resolved. No card job, no queue entry, no local run of kb going.
Worktree clean and pushed.

## What this session did (details: tracks/kb/novelty_f1f2/NOVELTY.md and README.md; JOURNAL b74-1..4;
stage/REVIEW-wave3.md, section batch 74)

- Decision 0085 item 3(c): novelty search for findings F1 and F2 (coord/PLAN-cluster-stochastic-inflation.md
  section 2) outside the corpus. Prediction first (JOURNAL b74-1). 35 INSPIRE queries (queries.tsv); nine
  sources fetched one id per call (eight e-prints ingested "ok"; 0809.4904 only as PDF, read with pdftotext into
  scratch/kb/tmp/b74/defrost/, not ingested). Runs: kb-20261203-222737-1a856f2 (query table, figure, ingest),
  kb-20261203-223537-fdab0df (claims 1032-1046), kb-20261203-223547-3f82ab3 (QA, snapshot, disk).
- Verdicts: F1 PARTLY (the preheating lattice codes state the preferred direction of one-sided waves and the
  two-wave cure; stochastic-inflation theory states the real-part rule with the factor 1 - i sigma; not found:
  the NR prescription's one-sided form, its net momentum and momentum-constraint residual in GR). F2 PARTLY,
  close to ALREADY STATED in general form (Cruces-Kuroda 2605.00476, 2611.15050; Ito/clock; slicing); not found:
  the GR constraint statement and the measured sizes.
- Posted to orch and E-stoch-inf; inbox (decisions 0080-0085, release core-v0.13) acknowledged; DISK.md updated.

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. If orch or Track E asks: a second reader for NOVELTY.md, given queries.tsv, the stored answers
   (kb-data/meta/inspire/query/), the sources and claims 1032-1046, not the verdicts.
2. The citers of papers A (2401.08530), B (2512.14649) and the recipe (2502.06783) were not searched: the form
   `refersto:arxiv:<id>` returned the whole database. Try `refersto arxiv:2512.14649` or `refersto:recid:<n>`
   (the recid is in kb-data/meta/inspire/<key>.json); prediction first; at most a few queries.
3. Unread candidates named in NOVELTY.md section 0 item 5 (1408.5002, 2007.03693, 1911.00022, 1708.01734, the
   LATTICEEASY documentation): fetch only if a task names them (one id per call).
4. Older items: Track E's answer to tracks/kb/lead_b69/PACKAGE.md; a second reader for PACKAGE.md; curvaton
   originals, Artigas:2021zdk, claims5 second-agent sample, class R.

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0078 (items 2,
3), 0079 (item 5), 0085 (item 3(c)); harness/RULES.md section on nrpic-fetch-arxiv; brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/novelty_f1f2/, tracks/kb/lead_b68/DRAWS.md, tracks/kb/lead_b69/.

## Traps

- INSPIRE: `refersto:arxiv:<id>` is not honoured as the tool sends it (25376 hits = the newest records of the
  whole database): treat as a failed query. Full-text queries (`fulltext "..."`) match anywhere in a paper, so hit
  counts include unrelated records; read the returned titles. Query answers are stored by content hash in
  kb-data/meta/inspire/query/; query_table.py matches them by their 'query' field.
- An e-print can fail the gzip check ("truncated gzip stream", no marker): then `--pdf <id>` once; a PDF-only paper
  is not ingested (ingest reads TeX) and verify-downloads reports it as "problem (extra)".
- Ids from memory can be wrong (this session: 2109.12898 for Cruces-Germani "Foundations" is 2107.12735, already in
  the corpus); take ids from the INSPIRE record of a hit or from a citing bib before a fetch.
## Traps (earlier sessions)

- The data archive: file names of the package start with log10 of the tree-level peak ('-3.' for the mild
  rows, '-3' for the large-NG model caseI_etaIII=-5). potential.txt holds log10 phi and log10 V. Phi.txt and
  PhiP.txt run on N - N_in; H(N).txt on a clock that starts at the anchor (7 e-folds earlier). modes.dat is
  the mean effective |k| per bin in reduced Planck units (a = 1 at the lattice start); the notebook aligns k by
  the peak ratio of the 1e-4 run, not by this unit. Numbers from the package are comparison values with the
  member file named; nothing of it is committed; no pickle or numpy file exists in it (text only).
- The fetch tool: one id per call; on a 403 a marker is written and every request is refused (exit 77) until a
  person removes it; on a 404 or a refused redirect no marker but stop and tell orch.
- Check an id against the citing paper's bib before fetching: a track's id can be wrong (2506.11797).
- /data random reads can be slow: read kb.sqlite sequentially into the page cache first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`). Never wrap kb writes in a short
  `timeout`; one writer at a time. No sqlite3 binary on the host: use `python3 -I` with `file:...?mode=ro`.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G0..G4` (G2 used for kb runs); kb runs are
  scouting. Do not start a second nrpic-run while one is going, and do not commit while one runs.
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the last
  snapshot. apply.py (tracks/kb/lead_b63/scripts/apply.py, reused) takes the writer lock itself; dry-run it
  first. Claim kinds allowed: result, method, limitation, open_question, number, definition.
- Do not rerun plans of gauge_tt2, tensor_sota, future_work, claims3-5, lead_b56, lead_b62, lead_b63, lead_b65,
  lead_b67, lead_b68, novelty_f1f2 (applied; a second add duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (104 rows, 788 papers now).
- The Zenodo record of batch 68 is in scratch/kb/kb-20261202-201609-dfa5875/ (it carries owner ids: never
  commit it).
- matplotlib mathtext needs braces: `\sqrt{\pi}`, not `\sqrt\pi`.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442, 0d96057, 3a107e1, 89ac8f9, 84422b5. DISK.md lists what could
  go; delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers are looked at from kb-data/raw or a scratch rendering
  (scratch/kb/tmp/b69_render/ holds two renderings of 2604.03628 figures); never copied into the worktree.
