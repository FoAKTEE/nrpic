# HANDOFF of kb

State (2026-12-02 ~06:20 UTC = 2026-12-01 22:20 PST, end of the kb lead session of batch 56). All
four kb gates are signed (KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current ->
kb-20261202-20e36ad (run kb-20261202-060803-c3d535f): 768 papers, 64 repositories, 989 claims, QA in
kb/QA_REPORT.md (C1 agree, parse 741/768, golden hybrid 28/32 papers, 23/32 locations, C8 39/41).
No card job, no queue entry, no local run of kb going. Worktree clean and pushed.

## What this session did (details: stage/REVIEW-wave3.md, section batch 56)

- Reviewed tensor_sota and future_work from their artefacts: both reference scripts rerun
  bit-identically (R1 kb-20261202-054634-929d124, R2 kb-20261202-054940-09a4e3e); figures read; SURVEY.md
  F9 corrected (AthenaK evaluates mukhanov_sasaki sources every stage; Track E's item 6).
- Claims 937-987: seeded reading of 16 (run kb-20261202-054331-38b1109; ledger
  tracks/kb/lead_b56/work/verdicts.tsv): 14 right as worded, 958 locator incomplete, 940 wrong clause;
  draw-prefactor claims 604/824/825 read (604 names L880 only; L881 differs by (2 pi)^(3/4)).
- Ingest of 2201.10333, 2309.08497, astro-ph/9707278, gr-qc/9302019, astro-ph/0210603, 1811.11158:
  parsed and written (run kb-20261202-054129-cde73e1: 4 ok, 2 review; its chained equation tagging was
  stopped by the 30-minute cap, so the run is recorded failed after the ingest itself finished).
  Equation tags and vectors: run kb-20261202-060405-7a007ee (1248 tagged, vectors missing 0).
- Corrections applied (run kb-20261202-060745-dea329a): 940 -> 988, 604 -> 989, 958 relocated.
- QA and snapshot: run kb-20261202-060803-c3d535f (snapshot kb-20261202-20e36ad).
- Metadata: INSPIRE ok for the six; arXiv API HTTP 403 (run kb-20261202-053928-a33c161).
- Answers posted: Track B (20261202T055356Z, matter-era tensor correction, run
  kb-20261202-055029-7484dd1), Track E (20261202T055416Z: STOLAS set-up, gauge references, the
  2109.01398 factor, claims), orch (info). Inbox 1-11 acknowledged.
- DISK.md written (kb-data 23.1 GB; nothing deleted).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Track E's open items 2-5 (outbox 20261201T163506Z): a published two-field spectrum with parameters,
   a curvaton/spectator case with analytic delta-N f_NL, the units of Florio-Shellard's Delta_k = L/30,
   Artigas et al.'s anisotropic momentum-constraint variable mapped to d_j At_ij in geodesic slicing.
2. Retry arXiv API metadata for the six (`nrpic-fetch-arxiv --meta --service arxiv --ids-from
   tracks/kb/lead_b56/ids/new6.txt`), then `kb` metadata load.
3. Older queue (HANDOFF of batch 37): claims5 second-agent sample; class R (198 unread); borderline
   rows; VERIFIER2 leftovers; 931 hedge annotation.

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064; brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/lead_b56/ (scripts, plans, verdicts).

## Traps

- /data random reads were very slow on 2026-12-02 (about 150 KB/s; a six-paper ingest held the writer
  lock 17 minutes; `kb status` hung). Cure that worked: read the database sequentially into the page
  cache first, `dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M` (1 GB in under
  30 s), then run the kb step. Never wrap kb writes in a short `timeout`; one writer at a time.
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the
  last snapshot. apply.py takes the writer lock itself; never run two writers.
- Do not rerun plans of tensor_sota, future_work, claims3-5 (applied; a second add duplicates).
- Maldacena's astro-ph/0210603 is plain TeX (harvmac): no sections, equations or bibliography in the
  parse; read it at raw lines (claims 976 locators are raw-line locators and resolve).
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33 (+ this session's, if taken). DISK.md lists what could go; delete nothing
  without a ruling.
- figstyle copies in tracks/kb/note/scripts must equal harness/style/figstyle.py.
