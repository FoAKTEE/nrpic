# HANDOFF of B-emd-gw

Written for a reader with no memory of the last session (lead of batch 77, 2026-12-05 08:03-09:30 PST).

State in three lines: G0, G1, G2 signed. G3 open: every population reading the scope names is read
(steps 1-3, M8, K1-K3, and the Newtonian reference with every A12 term, e_pm included). What G3 lacks:
F256 (planned for Delta), G3-8 (literature), the C6 ledger, the C17 note section, a C18 verifier.
Owner: B-emd-gw, branch `track/B-emd-gw`, worktree `/data/haiyangw/nrpic/wt/B-emd-gw`.
Run next: `cd /data/haiyangw/nrpic/wt/B-emd-gw && git merge --no-edit main && harness/bin/nrpic-ctx inbox && git status --short`

Files to read first: `STATUS.md` (with the Delta lists); `stage/G3/OPEN.md` (item table and the budget
with e_pm); `g3/step2/JOURNAL.md` entries of 2026-12-05 (08:06 predictions, 08:15, 09:06, 09:13, 09:27
outcomes); `DELTA_RUNS.md`; `scope/SCOPE_G3.md` A12 (no departure is claimed, whatever the runs show).

`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## Running when this session ended

Nothing. No local run, no card job, nothing in the queue. All runs of this batch are closed:
PM leg B-20261203-030147-148a354 (closed 08:27); readers B-20261205-162823-384dc6d (wave_seed),
B-20261205-162828-75a7098 (newton_wave); budget B-20261205-171234-35d33fc; K3 routine test
B-20261205-160651-2cb5752; K3 first try B-20261205-161002-ff96350 (stopped: a pool worker vanished);
K3 catalogues B-20261205-170615-ba105f2; K3 judgement B-20261205-172713-4efb7a1 (first try
B-20261205-172705-d50ba15 failed on a numpy bool).

## Results to carry (all [VERIFIED] by the runs named)

- e_pm (reference's force mesh 64^3 vs 128^3, ng 128) = 0.0001, 0.0013, 0.0014, 0.0065, 0.0109 at a = 16,
  25, 32, 49, 66; |Delta R|/e = 0.09, 1.02, 2.35, 0.38, 0.37 (with M8's term 0.09, 0.98, 1.66, 0.33,
  0.37). PM-b and PM-c refuted; PM-a, d, e hold. No departure claimed at a = 32 (A12); X(32) = 0.037.
- K3 holds (9/8, 11/13, 14/15, 8/15, 11/22). Caveat: M8's largest FoF group is 3x q0060's at a = 121-132;
  [JUDGEMENT] merging at 8 ppc; test with b = 0.1 or a spherical-overdensity finder (about 10 min).

## Decisions pending

- user: the 74 restart files of M8 named by no reading (529 GiB; decision 0083 item 7 put them on the
  user's list; `$S/B-20261203-030228-63008f6/m8_disk.json`, key `unnamed_paths`). Nothing deleted.
- orch: a C18 verifier session for G3 once the ledger exists (outbox this batch).

## What remains for G3 (stage/G3/OPEN.md)

G3-8 (sigma^(7/2) law at equal stage; the 0.014 band against the near-field estimate within 15 per cent
at 6 <= a <= 20, A7), on processors from existing dumps; C6 ledger of the G3 numbers; C17 note section;
C16 schematics; C18 verifier; F256 (G3-7, C7) on Delta (`DELTA_RUNS.md`, not entered here: disk rule).

## Traps

- Read `date` before labelling a journal entry (two labels corrected this batch).
- `multiprocessing.Pool.map` hangs for ever when a worker dies; run long catalogues one per process and
  write each result as it ends (`halo_sorted.py run` per time, as B-20261205-170615-ba105f2 did).
- Background tool tasks of a session die with it: use `nrpic-run submit --background` or `setsid nohup`.
- A close of ~100 GB takes ~25 min at the disk rate seen; start it detached and do other work.
- `nrpic-ctx ack N` renumbers after each ack: ack by file name.
- Production runs need `--preregistered tracks/B-emd-gw/scope/SCOPE_G3.md#14`; `nrpic-run submit`
  refuses a dirty worktree (commit first).
- `wave_seed.py` writes seed-1 judgement keys (W-a..W-f) that mean nothing for other pairs; read the
  variants only.
