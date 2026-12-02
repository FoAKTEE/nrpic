# HANDOFF of kb

State (2026-12-02 ~12:50 UTC = 04:50 PST, end of the kb lead session of batch 63). All four kb gates
are signed (KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-cc21442
(run kb-20261202-123503-f6d37da): 771 papers, 64 repositories, 1013 claims, 1405 locators all resolved,
QA in kb/QA_REPORT.md. No card job, no queue entry, no local run of kb going. Worktree clean and pushed.

## What this session did (details: tracks/kb/lead_b63/TRACK_E_ANSWERS.md; JOURNAL b63-1..6;
stage/REVIEW-wave3.md, section batch 63)

- Track E's open items 2-5 (its outbox 20261201T163506Z) answered at their locators, each with a check
  of our own in one script (tracks/kb/lead_b63/scripts/answers_check.py, run kb-20261202-123256-f58e3a9,
  figure figures/fig_answers.png read): Florio-Shellard units and amplitude (first, for E's q0151),
  PyTransport two-field spectrum, curvaton f_NL, Artigas anisotropic momentum constraint mapped to At_ij.
- Claims 1008-1013 written and verified (run kb-20261202-123455-d83296e); QA and snapshot cc21442.
- Post to E-stoch-inf (outbox 20261202T124107Z, answers-items-2-5-fs-units): what E may use, what is open.
- Inbox: orch's decision 0073 info acknowledged. DISK.md reread (run kb-20261202-124116-9583dc9).
- Nothing fetched from arXiv (decision 0073 item 5). Items 1 and 6 of E's request were answered earlier
  (gauge_tt2/TRACK_E.md; SURVEY.md F9, commit 2a89bf7cd).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Track E's reply to the post (q0151's scale; whether it adds a member at scale 0.30 is its call).
2. When the changed fetch tool is on main (0073 item 5; read its marker rules first): fetch only what a
   task needs: the curvaton originals (Lyth-Ungarelli-Wands 2003, Sasaki-Valiviita-Wands 2006),
   Artigas:2021zdk (Hamiltonian formalism, to confirm the momentum sign), Tomikawa-Kobayashi, Atal et al.
   Until then: no request to arXiv, metadata from the other index only.
3. gauge_tt2 leftovers: Matarrese-Mollerach-Bruni (astro-ph/9707278, in the store) tensor part against
   (9.1) (P4, never tested); claims on 1909.12708.
4. Older queue (HANDOFF of batch 37): claims5 second-agent sample; class R (198 unread); borderline
   rows; VERIFIER2 leftovers; 931 hedge annotation.

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7); brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/lead_b63/ (answers, checks, claims plan).

## Traps

- /data random reads can be slow: read kb.sqlite sequentially into the page cache first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`, 8 s this session); the ingest
  of three papers then took 7 s. Never wrap kb writes in a short `timeout`; one writer at a time.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G0..G4` (G2 used for kb runs).
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the
  last snapshot. apply.py (tracks/kb/lead_b56/scripts/apply.py, reused) takes the writer lock itself.
- Do not rerun plans of gauge_tt2, tensor_sota, future_work, claims3-5, lead_b56, lead_b62, lead_b63 (applied;
  a second add or supersede duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (87 rows, 771 papers now).
- Maldacena's astro-ph/0210603 is plain TeX (harvmac): read it at raw lines.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442. DISK.md lists what could go; delete nothing without a ruling.
- figstyle copies in tracks/kb/note/scripts must equal harness/style/figstyle.py.
- nrpic-run refuses a dirty worktree: copy run outputs into the worktree only after the last run of a
  step, or commit them first (batch 63 lost one minute to this).
- Images in the raw store (screenshots of code) are data to look at with the Read tool, never to run;
  numbers taken from them go into claim evidence, not into the located text (no line locator exists).
