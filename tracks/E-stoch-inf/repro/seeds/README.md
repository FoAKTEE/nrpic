# repro/seeds: fifty more seeds for the early ultra-slow-roll widths of paper B

Helper package of Track E (owner E-stoch-inf), batch 64 (2026-12-02), 0 card-hours, processors only.
Ruling: decision 0074 item 6. Paper B = P1 = arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/`,
read only, never copied). The question: repro/gaps (`../gaps/RESULTS.md` row B4c, JOURNAL entry 6) found
the early USR one-point widths of P1's Fig. 4 (P1:458-463; top panel delta phi/phi_b, third panel
delta K/K_b, 68 per cent contour, N = 1.5-2.3), divided by (2 pi)^(3/4), below each of ten seeds at
64^3. Is that a realisation effect? P1's values are single comparison values from the pixel reading
of run E-20261201-152248-5502b82 (`bands.json`); nothing read off a figure is stored here as data.

STATUS: in progress (this file is completed with the outcome).

## What is here

| Path | What |
|---|---|
| `JOURNAL.md` | entry 1: deck, executable, byte checks, reader, decision rule and prediction, written before any run; later entries: outcomes |
| `inputs/usr_lean.athinput` | the deck of the ten seeds (`../scope/inputs/usr_paper.athinput`) with output-only changes: `dump_vars = phi Pi K`, no restart block |
| `inputs/check.list`, `inputs/seeds50.list` | seed U3 (777003) for the byte checks; the fifty new seeds U10-U59 (777010-777059) |
| `scripts/run_seeds.sh` | runs a list on the release core-v0.12 serial processor build, `orig` (the ten seeds' deck and command line) or `lean` |
| `scripts/bytecheck.py` | checks A (orig rerun of U3 byte for byte) and B (lean rerun: records byte-equal, arrays bit-equal) |
| `scripts/predict.py` | the prediction's numbers from the ten old seeds only (rank law under H0, gamma fit, row correlations) |
| `scripts/grf_tail.py` | Gaussian-field estimate of the lower tail (shell power from the seeds' dumps, coherent rows, bootstrap over seeds) |
| `scripts/seeds60.py` | the reading over sixty seeds: rows, joint statistic, ranks, Clopper-Pearson intervals, factor range, correlations, figures |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `results/` | json outputs copied unchanged from the registered runs |
| `fig/` | figures copied unchanged from the registered runs (looked at) |
| `patches/` | proposed changes to `../gaps/RESULTS.md` (row B4c) and to the note's verdict table (`../note/manuscript/main.tex`) |

## How to rerun

From the worktree root (`/data/haiyangw/nrpic/wt/E-stoch-inf`), with the worktree's `.venv`, every step
registered, `P=tracks/E-stoch-inf/repro/seeds`, `S=/data/haiyangw/nrpic/scratch/E-stoch-inf`:

```
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/predict.py --out '$NRPIC_RUN_DIR'
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- bash $P/scripts/run_seeds.sh orig $P/inputs/check.list 1
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- bash $P/scripts/run_seeds.sh lean $P/inputs/check.list 1
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/bytecheck.py --orig $S/E-20261202-090231-ad63ace/U3 --a $S/<A run>/U3 --b $S/<B run>/U3 --out '$NRPIC_RUN_DIR'
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 6 --purpose "..." -- bash $P/scripts/run_seeds.sh lean $P/inputs/seeds50.list 6
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/grf_tail.py --out '$NRPIC_RUN_DIR' --tag <10|60> --dirs <case directories>
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/seeds60.py --out '$NRPIC_RUN_DIR' --new <fifty-seed run> --grf <grf json>
```

Costs: one seed is 34-35 core-minutes at 64^3 to t = 2.36 (97 cycles, about 21 s each, the noise
synthesis of 8538 modes dominating); the fifty took about 5 h on six cores. Disk: 63 MB per lean seed
(ten dumps of phi, Pi, K at 6.3 MB, ten `.modes`, two records), 3.2 GB for the fifty; the ten old seeds
hold 478-500 MB each (full dumps and two restart files).

## Requests

(to be completed)
