# HANDOFF of kb

State (2026-12-02 ~16:50 UTC, end of the kb lead session of batch 65). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-0d96057 (run
kb-20261202-163724-0b822c1): 775 papers, 1022 claims, 1430 locators all resolved (QA in kb/QA_REPORT.md).
No card job, no queue entry, no local run of kb going. Worktree clean and pushed.

## What this session did (details: tracks/kb/lead_b65/TRACK_E_ANSWERS.md; JOURNAL b65-1..10;
stage/REVIEW-wave3.md, section batch 65)

- FIRST FETCH WITH THE CHANGED TOOL (decision 0073 item 5): one id, 2005.12306, STORED (exit 0,
  https://export.arxiv.org/e-print/2005.12306, v2, no redirect, no marker). Then one call each:
  2105.01659, 2111.15280, 2012.02031, all stored, no marker. Reported to orch (outbox, this session).
- Ingested the four (run kb-20261202-162531-32128e1, ok 4 of 4); additions manifest 91 rows, 775 papers
  (kb/tests/test_meta_papers.py counts changed; test passes).
- Answers to Track E (f1_kernel, f8, f4) at locators, with checks in run kb-20261202-163351-f69ab0a
  (figure figures/fig_answers.png, read) and the flat-spectrum check (run kb-20261202-164257-d35a315,
  Q = 0.8222435639 against Pi-Sasaki's printed 0.783):
  the 8/15 factor belongs to Pi-Sasaki's own narrow-peak formula (t -> 0 at L369-372); their summary
  (Omega11) L759 has a slip (3/sqrt pi vs 8/(5 sqrt pi) at L539); ALW's seven terms located, hybrid
  identity checked (1.2e-14), C and planar larger in the IR so the hybrid-only estimate is no bound;
  F8: Tada-Vennin L388 (conditional mean of remaining e-folds), flat-well <N> L1002-1010, STOLAS
  L541-547; F4: STOLAS stop time not printed (|n| <= 32 favoured, [TO VERIFY]), phi0 not printed but
  pinned to [-5.6e-5, 6.7e-5] Mpl by the printed n_*, lowest shells plotted as their own bins.
- Claims 1014-1022 (run kb-20261202-163713-3f07d7f; 25/25 locator rows resolved); QA and snapshot
  (run kb-20261202-163724-0b822c1). DISK.md reread (run kb-20261202-164346-cace008).
- Posts: to E-stoch-inf (answers), to orch (fetch outcome). Inbox acknowledged (4 messages).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Track E's reply to this session's post. If it asks for the C and Z terms of ALW for the runs'
   spectrum: that is a computation (ALW app. from L1490), a package of its own, not a reading.
2. Track E's batch-59 item 2 (f12): line locators in astro-ph/0504045 (Lyth-Rodriguez), astro-ph/0603799
   (Vernizzi-Wands), astro-ph/0511041 (Rigopoulos-Shellard-van Tent). Not in the store; fetch only
   when a task names them (one call each, --refusal-status before and after).
3. Older list (HANDOFF of batch 63): curvaton originals, Artigas:2021zdk, Tomikawa-Kobayashi, Atal et
   al.; gauge_tt2 leftovers (MMB tensor part vs (9.1)); claims5 second-agent sample; class R (198 unread).

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0074
(items 3, 8), 0075; harness/RULES.md section on nrpic-fetch-arxiv (stop on refusal); brief lines
1218-1461; stage/REVIEW-wave3.md (last section); tracks/kb/lead_b65/.

## Traps

- The fetch tool: one id first after any change of the tool; on a 403 a marker is written and every
  request is refused (exit 77) until a person removes it; on a 404 or a refused redirect no marker but
  stop and tell orch. /pdf/<id> has not been exercised with the new host.
- /data random reads can be slow: read kb.sqlite sequentially into the page cache first
  (`dd if=/data/haiyangw/nrpic/kb-data/db/kb.sqlite of=/dev/null bs=8M`, 8 s). Never wrap kb writes in a
  short `timeout`; one writer at a time.
- `nrpic-run submit` refuses a dirty worktree and needs `--gate G0..G4` (G2 used for kb runs); a
  `--kind production` run needs `--preregistered`: kb runs are scouting. Do not start a second
  nrpic-run while one is going.
- `kb show` reads db/current: pass `--db /data/haiyangw/nrpic/kb-data/db/kb.sqlite` for work after the
  last snapshot. apply.py (tracks/kb/lead_b63/scripts/apply.py, reused) takes the writer lock itself;
  dry-run it first (`--dry-run --out scratch/...`).
- Do not rerun plans of gauge_tt2, tensor_sota, future_work, claims3-5, lead_b56, lead_b62, lead_b63,
  lead_b65 (applied; a second add duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (91 rows, 775 papers now).
- matplotlib mathtext needs braces: `\sqrt{\pi}`, not `\sqrt\pi` (failed run kb-20261202-163336-2c2bc19).
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442, 0d96057. DISK.md lists what could go;
  delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers (e.g. STOLAS's power_Starobinsky.pdf) are looked at from kb-data/raw or a
  scratch rendering; never copied into the worktree.
