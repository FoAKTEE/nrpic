# HANDOFF of kb

State (2026-12-06 ~14:25 UTC, end of the kb lead session of batch 78). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md), and kb is in service mode. db/current -> kb-20261206-3a8816e (new this
session): 793 papers, 1069 claims, every locator resolved. No card job, no queue entry and no local run of kb
is going. The worktree is clean and pushed.

## What this session did
Details: tracks/kb/zero_point/ZERO_POINT.md and README.md; JOURNAL b78-1..4; stage/REVIEW-wave3.md, section
batch 78.

- Decision 0090 item 5: a literature reading on the zero-point energy of lattice vacuum modes in the
  expansion. Predictions came first (JOURNAL b78-1, commit d76e5d839).
- Ten INSPIRE queries (zero_point/queries.tsv). Six e-prints fetched, one per call, cap six. 22 sources were
  read at source lines.
- Runs:
  - kb-20261206-140425-180e0f3: table, figure, ingest of the six.
  - kb-20261206-140836-f42fa61: claims 1047-1069.
  - kb-20261206-140846-4be8630: QA, snapshot, disk.
- Verdict, in ZERO_POINT.md:
  - Practice is to leave the vacuum energy in the box average. The Friedmann codes put it into the initial H
    on purpose. The NR codes leave a second-order constraint violation.
  - One paper (2502.06783) names it and restricts the band to k <= 4-4.5 aH.
  - No counter-term and no printed size were found.
- The top paragraph of ZERO_POINT.md is written for deck headers to cite (with snapshot kb-20261206-3a8816e).
- Posted to orch, core and E-stoch-inf. Inbox acknowledged (decisions 0086-0090, Delta, core-v0.14).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. If orch or a track asks: a second reader for ZERO_POINT.md. Give them queries.tsv, the sources, the
   locators and claims 1047-1069, not the verdicts. The second reader of NOVELTY.md (batch 74) is also still
   owed.
2. Unread on the zero-point question, if a task names them: CTTK (elliptic constraint solver used for
   inflation), Khlebnikov-Tkachev and Prokopec-Roos (classical-lattice originals), the adiabatic-regularisation
   papers cited by 2502.06783 (bib keys Durrer09, pla23), Agocs20. Take ids from the citing paper's bib first.
3. Older items: citers of papers A, B and the recipe with another INSPIRE form (`refersto arxiv:<id>` or
   `refersto:recid:<n>`); unread candidates 1408.5002, 2007.03693, 1911.00022, 1708.01734; Track E's answer
   to lead_b69/PACKAGE.md; claims5 second-agent sample; class R.

## Read first

- `CLAUDE.md`.
- Decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0085 (item 3(c)),
  0088 (item 6), 0090 (items 2, 5).
- harness/RULES.md, section on nrpic-fetch-arxiv; brief lines 1218-1461.
- stage/REVIEW-wave3.md (last section); tracks/kb/zero_point/, tracks/kb/novelty_f1f2/.

## Traps

- Never wait on a run with `pgrep -f "<text>"`. The pattern matches the waiting shell itself, so the loop never
  ends (batch 78). Wait on the numeric pid of nrpic-run (`ps -p <pid>`) or on the "finished kb-" line of the log.
- nrpic-run commits the run manifest itself at start and at finish. Do not commit while a run is going.
- A TeX comment is not a result. 2102.06378 InflationSim.tex L642 ("sub-percent levels") is a commented-out
  line, quoted only as such.
- The thesis 2209.13616 is in the corpus with parse status "review" (score 0.697; 106 sections). Its locators
  resolve, but retrieval over it is weaker.
- 0809.4904 (DEFROST) is PDF only and not ingested. Cite it by equation number from
  scratch/kb/tmp/b74/defrost/defrost.txt. It has no claim.
- INSPIRE full-text queries match anywhere in a paper. z1 returned 130 hits, mostly quantum cosmology: read
  the titles. `refersto:arxiv:<id>` is not honoured (it returns the whole database).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (now 110 rows, 794 papers).
- Do not rerun the claims plans of zero_point, novelty_f1f2, gauge_tt2, tensor_sota, future_work, claims3-5,
  lead_b56..b68: a second add duplicates them.

## Traps (earlier sessions)

- The fetch tool takes one id per call. A 403 writes a marker and every request is then refused (exit 77) until
  a person removes it. On a 404 or a refused redirect there is no marker, but stop and tell orch.
- Check an id against the citing paper's bib before fetching. A track's id can be wrong (2506.11797), and ids
  from memory can be wrong (2109.12898).
- /data random reads can be slow. Read kb.sqlite sequentially first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`). One writer at a time. There is no
  sqlite3 binary: use `python3 -I` with `file:...?mode=ro`.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G2`. kb runs are scouting.
- `kb show` reads db/current. Pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work done after the
  last snapshot.
- apply.py (tracks/kb/lead_b63/scripts/apply.py) takes the writer lock itself. Dry-run it first.
- Snapshots to keep: those listed in DISK.md, plus 84422b5 and 3a8816e. Delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers are looked at from kb-data/raw and never copied into the worktree.
- The Zenodo record of batch 68 is in scratch/kb/kb-20261202-201609-dfa5875. Never commit it (it carries owner
  ids).
