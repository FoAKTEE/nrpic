# HANDOFF of kb

State (2026-12-02 ~18:30 UTC, end of the kb lead session of batch 67). All four kb gates are signed
(KB-G0..KB-G3, coord/GATES.md); kb is in service mode. db/current -> kb-20261202-3a107e1 (run
kb-20261202-181952-a5ff9f7):
779 papers, 1026 claims, every locator resolved (QA in kb/QA_REPORT.md). No card job, no queue entry,
no local run of kb going. Worktree clean and pushed.

## What this session did (details: tracks/kb/lead_b67/; JOURNAL b67-1..7; stage/REVIEW-wave3.md,
section batch 67)

- Decision 0077 item 1(i): `nrpic-fetch-arxiv 2506.11797`, one call, stored v2, no marker. It is the
  InflationEasy code paper (2604.03628's Caravano:2025klk), NOT "USR on the lattice II", which is
  2506.11795; that and paper I (2410.23942) were already in the store (manifest L629-630). Track E's
  SPEC section 1 had the id and "not in the corpus" wrong.
- Answers to Track E at locators: tracks/kb/lead_b67/TRACK_E_ANSWERS.md (box 512^3, 0.22-45 k_ref,
  N = -2..5; tanh joins dN = 0.5; reconstruction integrals; constant-phi delta N from N = 5; Rayleigh
  vacuum with k_eff, no window); check run kb-20261202-181259-56bceba (band_check.py, fig_band.png
  read). Posted to E-stoch-inf at 18:15Z (decision asked for the post first).
- F12: astro-ph/0504045, astro-ph/0603799, astro-ph/0511041, one call each, stored. Ingest of the
  four (run kb-20261202-181708-9e6173d, ok 4/4; manifest 95 additions, 779 papers; test counts in
  kb/tests/test_meta_papers.py changed). Answers F12_ANSWERS.md; claims 1023-1026 (run
  kb-20261202-181934-7ff60d8, 15/15 rows resolved).
- QA and snapshot (run kb-20261202-181952-a5ff9f7); DISK.md reread (run kb-20261202-182459-05831ec);
  posts to E-stoch-inf (two) and
  orch; inbox acknowledged (3).

## Run next (in this order)

```bash
cd /data/haiyangw/nrpic/wt/kb && git merge --no-edit main
harness/bin/nrpic-ctx inbox --show
python3 -I /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv --refusal-status   # before any fetch
ps -u $USER -o pid,etime,args | grep kb/bin/kb     # nothing of kb may be running
```

1. Track E's replies to the two posts of this session (sigw SPEC id correction; f12 sign convention,
   mass ratio 12 vs 9). If E needs the ratio-9 bispectrum: astro-ph/0506704 (one call, when a task
   names it).
2. The large-NG model of 2604.03628: box and joins are on its Zenodo data package only (SG L614); not
   reachable by our fetch tool; a group decision, not a kb action.
3. Older list: curvaton originals (LR's curvaton f_NL is at astro-ph/0504045 main.tex L609-643, not a
   claim yet), Artigas:2021zdk, Tomikawa-Kobayashi, Atal et al.; gauge_tt2 leftovers; claims5
   second-agent sample; class R (198 unread).

## Read first

`CLAUDE.md`; decisions 0016, 0019, 0049, 0057, 0058, 0063, 0064, 0069 (item 7), 0073 (item 5), 0076
(item 3), 0077 (item 1); harness/RULES.md section on nrpic-fetch-arxiv; brief lines 1218-1461;
stage/REVIEW-wave3.md (last section); tracks/kb/lead_b67/.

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
  lead_b65, lead_b67 (applied; a second add duplicates).
- A manifest addition needs kb/tests/test_meta_papers.py's counts changed (95 rows, 779 papers now).
- matplotlib mathtext needs braces: `\sqrt{\pi}`, not `\sqrt\pi`.
- Snapshots to keep: f2fcda5, 621430e, 44b7406, a848a06, a782f1e, bbaafe5, aa0a2ae, 9872d21, 2f97258,
  56c4b53, fcd969d, bd57a33, 20e36ad, 4b450e2, cc21442, 0d96057, 3a107e1. DISK.md lists what
  could go; delete nothing without a ruling.
- figstyle copies in tracks/kb/*/scripts must equal harness/style/figstyle.py.
- Figures of third-party papers are looked at from kb-data/raw or a scratch rendering; never copied
  into the worktree.
