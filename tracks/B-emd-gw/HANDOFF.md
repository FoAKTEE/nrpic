# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 60, 2026-12-02 01:18-02:40 PST).

State in three lines: G0, G1, G2 signed. G3 open: step 2 read in part (L1, L4, M64a), R5 in the
scope (A13), error budget partial (e measured 0.009-0.046 against |Delta R| <= 0.026). A2 and the
M64b/S2 batch wait in the queue; M8 runs (t = 13.9 of 21.916).
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-queue list | grep B-emd-gw`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md` (what G3 lacks); `g3/step2/JOURNAL.md` (every
step-2 prediction and outcome; entries 2026-12-02 01:37, 02:24, 02:29); `scope/SCOPE_G3.md` A12, A13;
`DISK.md`.

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Queued and running at the end of the session

| What | How it is read |
|---|---|
| q0127 M8 (chain, v0.9, run B-20261201-143118-79d4c7a): t = 13.90 after segment 10; about 6 segments more; MAX_SEGMENTS 20; every restart file kept (started before v0.12) | when chain/STATUS is DONE: `harness/bin/nrpic-run finish`; K1-K3 (population/JOURNAL 2026-11-27 19:02), G3-2 (2026-12-01 04:39); K2 at integer t only; disk about 0.91 TB at the end (orch asked) |
| q0157 A2 (chain, --gpu-hours 2; data B-20261201-124121-61d2b30) | predictions A2-a..c (g3/step2/JOURNAL.md 2026-12-01 09:20); add A2 to `read_step2.py` DIRS, pair A2/q0107 at 2a and A2/S-a |
| q0158 batch: M64b, S2b, S2a in one job (list `g3/step2/inputs/b60_m64b_s2.list`); outputs in `$S/<run>/M64b`, `/S2b`, `/S2a` | M64-a (0.028), M64-c, S2-a, S2-b; then rerun `g3/step2/scripts/budget.py` with e_seed on Delta R (seed-2 reference B-20261202-093714-2f21ec1) and e_M(0.028) |

No local run of this owner is left running.

## Decisions pending

- orch: M8 to about 0.91 TB, or stop after a segment (outbox 20261202T095251Z, type request).

## Traps

- Read `date` before labelling a journal entry (one label was 3 minutes ahead this session).
- `wave_seed.py` reuses the check's own_wave.py: its figure draws seed-1 overlays into seed-2
  output (labels wrong); use the JSON, fix the figure before quoting it.
- `nrpic-run finish` of an 80 GB card run took 45 min on the loaded machine; start it early.
- `nrpic-ctx ack N` renumbers after each ack: ack by file name.
- Chain limit (decision 0064 item 6): M8 and A2 hold both places; short members go as one batch.
- Production runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#14`.
