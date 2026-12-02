# HANDOFF of kb

State (2026-12-02 ~20:30 UTC, end of the kb lead session of batch 68). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-89ac8f9 (run
kb-20261202-201725-089c87d): 779 papers, 1031 claims, every locator resolved (QA in kb/QA_REPORT.md).
No card job, no queue entry, no local run of kb going. Worktree clean and pushed.

## What this session did (details: tracks/kb/lead_b68/; JOURNAL b68-1..7; stage/REVIEW-wave3.md,
section batch 68)

- Decision 0078 item 2, the draws per pair +-k, read at the sources: tracks/kb/lead_b68/DRAWS.md.
  Paper B (2512.14649) and its recipe (2502.06783) prescribe ONE complex draw per pair with the
  complex mode function, the same draw for slice and kicks (= core's implementation); paper A's
  general formula (2401.08530 L452-463) reads as two independent draws; STOLAS (2405.10692 L340) says
  the right cross-correlation is the real part; InflationEasy (2506.11797 L235-242) is the one-draw
  complex reading; nobody mentions a net momentum. Posted 20:11Z to orch, core, E-stoch-inf.
- Check run kb-20261202-201348-3b45c32 (scripts/momentum_mc.py, numpy, 16^3, sigma = 1): one draw
  gives a box-mean momentum of 0.49-0.60 of the local one (formula = Monte Carlo); two draws 0;
  moduli 0 but <phi Pi> changed by sqrt 2 (not a fix). Second post with the numbers.
- Decision 0078 item 3: the Zenodo record of 2604.03628's data (one GET, run
  kb-20261202-201609-dfa5875): one file, paper_figures_dataset.zip, 140 MB, contents not listed.
  DATA_PACKAGE.md; posted to orch and E-stoch-inf. No file downloaded.
- Claims 1027-1031 (run kb-20261202-201713-846abfc); QA, snapshot 89ac8f9; DISK.md reread (run
  kb-20261202-202237-d00cfea); inbox acknowledged (decision 0078).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. The orchestrator's ruling on the draws (0078 item 2). If a second reader is assigned to DRAWS.md,
   hand over the artefacts (sources at the lines, momentum_mc.py, the run), not the conclusion.
2. The ruling on the data archive (0078 item 3): either one request for the zip's content listing or
   the 140 MB download into a new empty kb-data/raw directory, read only; then find the large-NG
   model's box, points, join width and anchor (if they are in it at all).
3. If a task names them: Frolov 2008 (DEFROST, the LATTICEEASY bug cited by 2102.06378 L662) and
   Pinol, Renaux-Petel, Tada (2008.07497, cited by STOLAS L340 for Re P_phipi); astro-ph/0506704;
   older list (curvaton originals, Artigas:2021zdk, claims5 second-agent sample, class R).

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0076
(item 3), 0077 (item 1), 0078 (items 2, 3); harness/RULES.md section on nrpic-fetch-arxiv; brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/lead_b67/, tracks/kb/lead_b68/.

## Traps

- The fetch tool: one id per call; on a 403 a marker is written and every request is refused (exit 77)
  until a person removes it; on a 404 or a refused redirect no marker but stop and tell orch.
  Old-style ids are passed as `astro-ph/0504045` and stored as `kb-data/raw/arxiv/astro-ph_0504045/`.
- Check an id against the citing paper's bib before fetching: a track's id can be wrong (2506.11797).
- /data random reads can be slow: read kb.sqlite sequentially into the page cache first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`). Never wrap kb writes in a
  short `timeout`; one writer at a time. No sqlite3 binary on the host: use `python3 -I` with
  `file:...?mode=ro`.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G0..G4` (G2 used for kb runs); kb runs
  are scouting. Do not start a second nrpic-run while one is going, and do not commit while one runs.
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the
  last snapshot. apply.py (tracks/kb/lead_b63/scripts/apply.py, reused) takes the writer lock itself;
  dry-run it first. Claim kinds allowed: result, method, limitation, open_question, number, definition.
- Do not rerun plans of gauge_tt2, tensor_sota, future_work, claims3-5, lead_b56, lead_b62, lead_b63,
  lead_b65, lead_b67, lead_b68 (applied; a second add duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (95 rows, 779 papers now).
- Downloads that are not arXiv (decision 0078 item 3): one plain request with a generic client string,
  into a run directory under scratch/kb (or a new empty directory under kb-data/raw if a ruling allows
  a download), parsed by a script outside it with python3 -I; nothing of it committed. The Zenodo
  record is in scratch/kb/kb-20261202-201609-dfa5875/ (it carries owner ids: never commit it).
- matplotlib mathtext needs braces: `\sqrt{\pi}`, not `\sqrt\pi`.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442, 0d96057, 3a107e1, 89ac8f9. DISK.md lists what
  could go; delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers are looked at from kb-data/raw or a scratch rendering; never copied
  into the worktree.
