# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 49, wave 3, 2026-12-01
09:15 to 09:31 PST). Rewritten every session.

State in three lines: G0, G1, G2 signed. G3 open: scope amended twice after review
(scope/SCOPE_G3.md sections 13 and 14, A1-A12); steps 0 and 1 done and read; step 2 queued in part
(q0141-q0143) with its data and the Newtonian seed-2 pair running on processors; M8 (q0127) running.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-queue list | grep B-emd-gw && harness/bin/nrpic-run status | grep -E "running|submitted"`

Files to read first: `STATUS.md`; `scope/SCOPE_G3.md` section 14 (A12: what G3 will claim, R1-R4,
the step-2 table); `g3/step2/JOURNAL.md` (every step-2 prediction, written before the runs);
`g3/scope_check2/CHECK.md` (the independent check); `stage/REVIEW-wave3.md` section "Batch 49".

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Queued and running at the end of the session

| What | How it is read |
|---|---|
| q0127 M8 (0.014, 256^3, 8 ppc, chain, v0.9, --gpu-hours 20), run B-20261201-143118-79d4c7a: segment 1 done (t = 1.4375), job 6009 pending | when chain/STATUS is DONE: `harness/bin/nrpic-run finish`; K1-K3 (population/JOURNAL 2026-11-27 19:02), G3-2/E2' (2026-12-01 04:39); K2 at integer t only (R40); `g3/step2/scripts/read_m8.py` for early dumps |
| q0141 L1 (0.014, 8 ppc, volume lapse), q0142 L4 (0.028, 1 ppc, volume lapse), q0143 M64a (0.014, 64^3, 8 ppc) waiting | `g3/step01/scripts/read_step1.py` (add the members to DIRS); predictions L1-a..c, L4-a..b, M64-a..b in g3/step2/JOURNAL.md 09:20 |
| B-20261201-124121-61d2b30: 0.028 data 128^3/8 ppc (A2), one core since 04:41 | `tail $S/B-20261201-124121-61d2b30/gr_L8_n128/make_ic.log`; at the end meta.json: J1-J4 (g3/step01/JOURNAL.md 04:40); then queue A2 (deck as q0118 with these files, chain, --gpu-hours 2) |
| B-20261201-172212-a2dadef D64 (0.028, 64^3/8 ppc) | D64-a..c; then queue M64b (deck as q0143 with these files) |
| B-20261201-172248-c8a7ae6 D2a, -172303-098ca8d D2b (seed 2, 128^3/1 ppc) | D2-a..c; then queue S2a, S2b (decks as gd1/q0118 with these files, 1 ppc) |
| B-20261201-172732-6b235fe NS2a, -172744-bcc6297 NS2b (Newtonian seed 2, v06 processor build, 9-16 h) | NS2-a, NS2-b; then `g3/step01/scripts/newton_wave.py` on both (ng 64 and 128) for R^{N,wave}(seed 2), e_seed by A12 R2 |

The local wrappers commit their own finish manifests (R34 addendum); none writes result files
into the worktree. At most four step-2 entries waiting at a time; at most 6 cores (six in use
at the end of the session, so the next session starts nothing on processors before one ends).

## What is established this session (registered; numbers with their runs)

- A12: Delta R on ng 128 = +0.009, +0.009, +0.004, -0.017, -0.026, +0.009, -0.024 at a = 4-66; the
  reference's analysis-mesh error 0.022 at a = 66 (B-20261201-141229-a17e8db, read by me).
- M8 early: equal to q0060 at t = 1 to 1.5e-7, to q0107 to 0.26 per cent (B-20261201-172442-cf96c6d);
  the 1.084 at t = 1.4375 is the interpolation over 1.0 in t (B-20261201-172707-e07b702).

## Decisions pending

- orch: two choices against the check's wording (seed 2 at 1 ppc; 64^3 pair at 8 ppc), outbox
  20261201T172830Z; nothing of seed 2 is queued yet, so either can still change.
- kb: R5 locator (outbox 20261201T172840Z). R5 must be in section 14 before any step-2 number is read.

Traps:
- Clock: read `date` before labelling a journal entry (three labels were 1-2 minutes ahead again).
- Dump header times: q0107 and the 128^3 members dump at 0.25 n + 0.008; M8 and q0060 at integer t.
- Production runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#14`.
- Card runs only via `harness/bin/nrpic-queue add`; at most 6 cores; `$NRPIC_RUN_DIR` in single quotes.
- A git commit can fail on `index.lock` while a wrapper commits; retry.
