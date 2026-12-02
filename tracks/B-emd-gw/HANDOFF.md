# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 71, 2026-12-02 15:04-15:45 PST).

State in three lines: G0, G1, G2 signed. G3 open: steps 0-2 are read in full; the error budget of
Delta R has every step-2 term and lacks only the Newtonian particle-mesh term of the reference;
|Delta R| exceeds the measured e at a = 25 and 32 (no claim, A12). M8 (q0127) near its end.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short && harness/bin/nrpic-queue list | grep B-emd-gw`

Files to read first: `STATUS.md`; `stage/G3/OPEN.md` (what G3 lacks, item by item);
`g3/step2/JOURNAL.md` (entries 2026-12-02 15:05 prediction, 15:27 outcomes); `scope/SCOPE_G3.md`
A12 (R1-R4), A13; `DISK.md` (batch 71 section).

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Queued and running at the end of the session

| What | How it is read |
|---|---|
| q0127 M8 (chain, v0.9, run B-20261201-143118-79d4c7a): segment 16 (job 6108) running at t = 20.5 of 21.916; MAX_SEGMENTS 20; every restart file kept (started before v0.12); 803 GiB, about 860 GiB at its end | when chain/STATUS is DONE: `harness/bin/nrpic-run finish B-20261201-143118-79d4c7a` (start it first: hashing 0.86 TB takes long); K1-K3 (population/JOURNAL.md 2026-11-27 19:02; K2 at integer t only), G3-2 (2026-12-01 04:39), G3-5 with `g3/step2/scripts/mr_members.py` (add M8) |
| `nrpic-run finish B-20261202-173156-90320c8` (A2) | started in the background by this session; if its manifest still says submitted, run it again from the worktree (it is idempotent through the checksum cache) |

No local run of this owner is left writing into the worktree.

## Decisions pending (outbox 20261202T232823Z to orch)

- Ruling on G3-5 for M64a (Mr = 0.103 at a = 132, 64^3): the section-5 trigger's remedy (a
  27-per-cell member at 128^3) does not fit; proposal: quote it with its Mr, run nothing.
- Approval of the Newtonian 64^3 PM leg on processors (R1): `pop_newton128.athinput` with a
  64^3 Fourier mesh and the 128^3 particle file, `.work/build_cpu_v06`, one core, about 13 h; read
  by `g3/step01/scripts/newton_wave.py` (ng 64 and 128); then `budget.py` with that term. Write the
  prediction first: does it cover |Delta R| = 0.018, 0.026 at a = 25, 32 (e = 0.017, 0.011)?

## Traps

- Read `date` before labelling a journal entry.
- `cd X && (...) &` backgrounds the cd too: a second `&` line then runs in the main checkout
  (my first finish of A2 failed that way: "no manifest tracks/orch/runs/...").
- `nrpic-run finish` of a 100 GB run takes tens of minutes; start finishes first.
- `nrpic-ctx ack N` renumbers after each ack: ack by file name.
- Chain limit (decision 0064 item 6) and decision 0080 item 4: no new chain while four are in
  Slurm or waiting; F256 waits.
- Production runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#14`.
- `wave_seed.py`'s figure carries seed-1 overlays (labels wrong for seed 2); use its JSON.
