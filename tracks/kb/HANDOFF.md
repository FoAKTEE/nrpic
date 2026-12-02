# HANDOFF of kb

State (2026-12-02 ~20:50 UTC, end of the kb lead session of batch 69). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-89ac8f9 (unchanged this
session): 779 papers, 1031 claims, every locator resolved. No card job, no queue entry, no local run of kb
going. Worktree clean and pushed.

## What this session did (details: tracks/kb/lead_b69/PACKAGE.md; JOURNAL b69-1..5; stage/REVIEW-wave3.md,
section batch 69)

- Decision 0079 item 5: the data archive of arXiv:2604.03628 (zenodo 19387301, CC-BY-4.0) downloaded ONCE
  (run kb-20261202-202907-264e506) into the new directory kb-data/raw/zenodo_19387301/archive/ (read-only);
  1119 members checked; 49 extracted to kb-data/raw/zenodo_19387301/members/ (runs kb-20261202-203242-e1816f2,
  kb-20261202-203428-736a35b). Nothing executed; the notebook read as JSON text.
- Reading for Track E (run kb-20261202-203720-367fd47, scripts/read_package.py, figure looked at): the large-NG
  joins are all 0.200 wide (E fitted 0.2069), anchor phi = 3.5, dphi/dN = -0.113137, 7 e-folds before N_in,
  V(3.5) = 3.17675e-9; 512^3, L = 10/m; comparison values with member files in PACKAGE.md. The inflation-era
  tensor normalisation is NOT reproduced (failed prediction B5, off by about 1e7).
- Posted to E-stoch-inf and orch; inbox (decision 0079) acknowledged; DISK.md updated (run
  kb-20261202-203954-c43d407).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Track E's answer to PACKAGE.md. If asked: the factor between data/caseI_etaIII=-5/*/results/spectraGW.dat
   and the appendix figure (2604.03628 Fig. large_NG_inflationary); read 2506.11797v2 L544-800 first; prediction
   in the journal before any run. Extract further members only with scripts/zenodo_archive.py extract (it refuses
   unknown names and re-checks every path); never download the archive again (one download allowed).
2. A second reader for PACKAGE.md, given the artefacts (archive, members, read_package.py, run 203720), not
   the conclusion.
3. If a task names them: Frolov 2008, Pinol et al. 2008.07497, astro-ph/0506704; older list (curvaton
   originals, Artigas:2021zdk, claims5 second-agent sample, class R).

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0078 (items 2,
3), 0079 (item 5); harness/RULES.md section on nrpic-fetch-arxiv; brief lines 1218-1461; stage/REVIEW-wave3.md
(last section); tracks/kb/lead_b68/, tracks/kb/lead_b69/.

## Traps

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
  lead_b67, lead_b68 (applied; a second add duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (95 rows, 779 papers now).
- The Zenodo record of batch 68 is in scratch/kb/kb-20261202-201609-dfa5875/ (it carries owner ids: never
  commit it).
- matplotlib mathtext needs braces: `\sqrt{\pi}`, not `\sqrt\pi`.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442, 0d96057, 3a107e1, 89ac8f9. DISK.md lists what could
  go; delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers are looked at from kb-data/raw or a scratch rendering
  (scratch/kb/tmp/b69_render/ holds two renderings of 2604.03628 figures); never copied into the worktree.
