# future/round1/check256: independent reading of the 256^3 sign pair (helper of E-stoch-inf, batch 76)

Decision 0088 item 6: a second agent reads the 256^3 sign pair (q0169 run E-20261203-230847-1d537e6, q0170 run
E-20261203-075439-80616ef) from the dumps before the note cites it, against the predictions (a) to (d) of
`future/round1/JOURNAL.md` entry 6. The reader here is written from the dump format alone
(`coord/INTERFACES/scalar_field_2.md` section 4, `multi_field.md` section 6); nothing of the track's readers is used.

## Contents

- `JOURNAL.md`: predictions before each run, outcomes after.
- `scripts/check256.py`: own NRSFDMP2 reader, even/odd parts, TT projection, power per shell and direction class,
  128^3 amplitude-pair decomposition, per-vector cosines; subcommands `selftest` and `read`.
- `results/`: copies of the figures and the compact numbers of the registered runs, named by run id
  (`check256_summary_<run>.json` holds the verdicts and every class-shell row with |n|^2 <= 1024; the full JSON,
  8.9 MB, stays in `scratch/E-stoch-inf/<run>/`).
- `CHECK.md`: the comparison with the lead's reading (written last).

## Runs (all processors, registered under tracks/E-stoch-inf/runs/)

| Run | What | Outcome |
|---|---|---|
| E-20261204-134235-a84c822 | selftest, first try | failed (NameError in the synthetic vector list) |
| E-20261204-134256-ab208dc | selftest, second try | failed T5 (cosine statistic took round-off vectors) |
| E-20261204-134344-90d37df | selftest, third try | PASS, but the phase control could not fail |
| E-20261204-134422-0b9af65 | selftest with signed cosine | PASS (journal entry 2) |
| E-20261204-134445-f6f5a18 | read of the pair, (a)-(h) | journal entry 3 |
| E-20261204-134902-94ecb55 | same read plus the U1 test | journal entry 3; numbers identical to the run above |

## How to rerun

From the worktree root (the venv of the worktree; 4 threads; about 30 s and 7 GB of memory):

    S=/data/haiyangw/nrpic/scratch/E-stoch-inf
    harness/bin/nrpic-run submit --kind production --gate G3 --purpose "..." \
      --package tracks/E-stoch-inf/future/round1/check256 --cores 4 -- \
      python tracks/E-stoch-inf/future/round1/check256/scripts/check256.py read \
      --p $S/E-20261203-230847-1d537e6/USR256P/usr.sf.00004.dump \
      --m $S/E-20261203-075439-80616ef/USR256M/usr.sf.00004.dump \
      --one $S/E-20261202-052337-ff9c6f1/USR128S/usr.sf.00004.dump \
      --half $S/E-20261202-052337-ff9c6f1/USR128Sh/usr.sf.00004.dump --out '$NRPIC_RUN_DIR'

and `check256.py selftest --out '$NRPIC_RUN_DIR' --real <a real NRSFDMP2 dump>` for the synthetic test.

## Requests

(none yet)
