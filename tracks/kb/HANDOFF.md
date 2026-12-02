# HANDOFF of kb

State (2026-12-02 ~11:10 UTC = 03:10 PST, end of the kb lead session of batch 62). All four kb gates
are signed (KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-4b450e2
(run kb-20261202-105820-1298d16): 771 papers, 64 repositories, 1007 claims, QA in kb/QA_REPORT.md.
No card job, no queue entry, no local run of kb going. Worktree clean and pushed.

## What this session did (details: stage/REVIEW-wave3.md, section batch 62; JOURNAL b62-1..3)

- Reviewed helper package gauge_tt2 (claims 990-1006; GAUGE.md, TRACK_E.md, FORMULATIONS.md) from its
  artefacts: run G rerun bit-identical (kb-20261202-105456-6a5b413); the check uses the transformation
  law itself, so it tests (9.1); run S numbers match claims 1005/1006. GAUGE.md: X_ij locator L1735.
- Ingested 2512.15704, 2006.03450, 1909.12708 (run kb-20261202-105443-7468e23, all ok; tags and
  vectors in the same run); entered in kb/manifests/arxiv_additions.tsv (87 rows; test updated).
- Seeded reading of claims (run kb-20261202-105622-d021c8d; ledger tracks/kb/lead_b62/work/verdicts.tsv):
  8/10 right; corrections (run kb-20261202-105813-b3dcf57): 1000 -> 1007, 996 relocated, 1004 annotated.
- QA and snapshot kb-20261202-4b450e2 (run kb-20261202-105820-1298d16); figures read (copies in
  tracks/kb/lead_b62/figures/).
- SURVEY.md F1: the (2/3)^4 sentence withdrawn (dated; earlier wording kept in the text).
- arXiv 403 (decision 0069 item 7): read harness/bin/nrpic-fetch-arxiv and info.arxiv.org help pages
  api/tou, robots, bulk_data; sent nothing to arXiv; note to orch (outbox
  20261202T110028Z__to-orch__arxiv-403-fetch-tool-and-terms.md, proposals a-e).
- Posts to core (gauge-91-lead-check) and E-stoch-inf (claims-990-1006-lead-check); inbox 1-4 acked.
- DISK.md re-read (run kb-20261202-110117-49f05d3); nothing deleted.

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Read orch's answer to the arXiv note. Until a ruling: NO `--meta --service arxiv` call (the item
   "retry the arXiv API" of batch 56 is withdrawn: arXiv reads requests after a denial as hostile);
   fetch e-prints only when a task needs a paper. If the tool is changed to export.arxiv.org, nothing
   in kb changes.
2. Track E's open items 2-5 (outbox 20261201T163506Z): a published two-field spectrum with parameters,
   a curvaton/spectator case with analytic delta-N f_NL, the units of Florio-Shellard's Delta_k = L/30,
   Artigas et al.'s anisotropic momentum-constraint variable mapped to d_j At_ij in geodesic slicing.
3. gauge_tt2 leftovers: Matarrese-Mollerach-Bruni (astro-ph/9707278, ingested in batch 56) tensor part
   against (9.1) (the package's P4, never tested); claims on 1909.12708; Tomikawa-Kobayashi and Atal et
   al. are not in the corpus (the factor-4 cause stays TO VERIFY).
4. Older queue (HANDOFF of batch 37): claims5 second-agent sample; class R (198 unread); borderline
   rows; VERIFIER2 leftovers; 931 hedge annotation.

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7); brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/lead_b62/ (sampler, plan, verdicts).

## Traps

- /data random reads can be slow: read kb.sqlite sequentially into the page cache first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`, 8 s this session); the ingest
  of three papers then took 7 s. Never wrap kb writes in a short `timeout`; one writer at a time.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G0..G4` (G2 used for kb runs).
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the
  last snapshot. apply.py (tracks/kb/lead_b56/scripts/apply.py, reused) takes the writer lock itself.
- Do not rerun plans of gauge_tt2, tensor_sota, future_work, claims3-5, lead_b56, lead_b62 (applied;
  a second add or supersede duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (87 rows, 771 papers now).
- Maldacena's astro-ph/0210603 is plain TeX (harvmac): read it at raw lines.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2. DISK.md lists what could go; delete nothing without a ruling.
- figstyle copies in tracks/kb/note/scripts must equal harness/style/figstyle.py.
