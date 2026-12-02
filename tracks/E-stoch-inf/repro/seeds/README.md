# repro/seeds: fifty more seeds for the early ultra-slow-roll widths of paper B

Helper package of Track E (owner E-stoch-inf), batch 64 (2026-12-02), 0 card-hours, processors only.
Ruling: decision 0074 item 6. Paper B = P1 = arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/`,
read only, never copied). The question: repro/gaps (`../gaps/RESULTS.md` row B4c, JOURNAL entry 6) found
the early USR one-point widths of P1's Fig. 4 (P1:458-463; top panel delta phi/phi_b, third panel
delta K/K_b, 68 per cent contour, N = 1.5-2.3), divided by (2 pi)^(3/4), below each of ten seeds at
64^3. Is that a realisation effect? P1's values are single comparison values from the pixel reading
of run E-20261201-152248-5502b82 (`bands.json`); nothing read off a figure is stored here as data.

## Result (JOURNAL entries 3 and 4)

**Not reproduced within the realisation scatter.** Over sixty seeds of the 64^3 USR deck (the ten of
repro/gaps and fifty new ones, release core-v0.12), P1's early widths divided by (2 pi)^(3/4) lie below
every seed in every early row (delta phi/phi_b at N = 1.81, 2.07, 2.31; delta K/K_b at N = 1.55, 1.81)
and in their joint statistic, at the factors 3.89 and 4.06 as well: 4 to 9 per cent below the lowest
seed, a fifth to a quarter below the median. Primary row (delta phi/phi_b at N = 2.07): sixty seeds mean
6.71e-6, sd 0.76e-6, median 6.55e-6, range 5.50-8.61e-6; P1 / (2 pi)^(3/4) = 5.21e-6. Below all fifty new
seeds: two-sided rank p = 0.039 (Clopper-Pearson 95 per cent upper bound on the fraction below: 0.071 of
fifty, 0.060 of sixty); a Gaussian field with the seeds' own shell power: probability 0.0009 (primary)
and 0.0011 (joint). The five rows are one realisation's statistic (ln-width correlation >= 0.994), so
the joint statement stands for all of them. What sets P1's lower early widths is open (P1's initial slice
or a prefactor that differs between its initial draw and its sources: JOURNAL entry 4, [JUDGEMENT]).

Before the fifty: seed U3 of repro/gaps was reproduced byte for byte by the release (27 of 27 files), and
the lean deck gave byte-equal records and bit-equal phi, Pi, K (run E-20261202-145446-a2ff8e4).

| Figure | What |
|---|---|
| `fig/fig_seeds60.png` | (a) primary row: ECDF of sixty seeds (old ten filled, new fifty open), P1's value with the band of the factor 3.89-4.06, Gaussian field with the ten seeds' power (solid) and the sixty's (dashed); (b) the same for the joint statistic J; (c) histogram of the primary row with the ten-seed Gaussian field; (d) delta phi at 2.07 against delta K at 1.81, seeds and P1 |
| `fig/fig_rows60.png` | (a) every early row over the sixty-seed median, seeds and P1 (with the factor band), the count of new seeds below P1; (b) delta phi/phi_b against N for every seed, the median, the smallest seed at each time and P1's pixel readings over the factor |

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
| `patches/RESULTS_B4c.patch` | row B4c and the B4c bullet of `../gaps/RESULTS.md` (against commit b6529cafb; `git apply --check` clean) |
| `patches/note_B4c.patch` | the one-point paragraph (Sec. III E), the Discussion sentence and the Table IV row of `../note/manuscript/main.tex` (against e58320967; compiled in a scratch copy: 44 pages, page 25 looked at) |
| `patches/ledger_rows_seeds.csv` | the numbers new to the note, in the ledger's format, each with its run |

## Registered runs (manifests in `tracks/E-stoch-inf/runs/<id>/`, outputs in `scratch/E-stoch-inf/<id>/`)

| Run | What | Cores, wall | Disk |
|---|---|---|---|
| E-20261202-141747-abd1a02 | prediction numbers from the ten old seeds (`predict.json`) | 1, < 1 min | 0 |
| E-20261202-141901-ee9437a | check A: U3 again with the ten seeds' deck (full outputs) | 1, 35 min | 0.50 GB |
| E-20261202-141924-d80f37f | check B: U3 with the lean deck | 1, 35 min | 63 MB |
| E-20261202-145427-e3bf353 | byte-check judging, FAILED (numpy booleans in JSON); on record | 1, < 1 min | 0 |
| E-20261202-145446-a2ff8e4 | byte-check judging (`bytecheck.json`): A and B hold | 1, < 1 min | 0 |
| E-20261202-142107-4194f4f | Gaussian field from the ten seeds (entry-2 prediction, `grf_10.json`) | 1, 16 min | 0.4 MB |
| E-20261202-145502-9471150 | the fifty seeds U10-U59 (777010-777059), lean, core-v0.12 serial | 6, 5.1 h (30.5 core-h) | 3.17 GB |
| E-20261202-200154-f31d3d2 | reading of sixty seeds (decision rule, entry-2 test) | 1, 2 min | 0.5 MB |
| E-20261202-200120-0032b06 | Gaussian field refitted on sixty seeds (`grf_60.json`) | 1, 15 min | 0.4 MB |
| E-20261202-201630-d56be7c | final reading with both fields (`seeds60.json`, figures) | 1, 2 min | 0.5 MB |

Disk of this package's runs: 3.74 GB under `scratch/E-stoch-inf/`; nothing deleted.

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

- To the lead of E-stoch-inf (owner of `repro/gaps/`, `repro/note/`):
  1. Apply `patches/RESULTS_B4c.patch` to `../gaps/RESULTS.md` (row B4c stays SHAPE; its amplitude part is
     now decided: not reproduced within the realisation scatter; the bullet under "What would close the
     rest" is replaced).
  2. Apply `patches/note_B4c.patch` to `../note/manuscript/main.tex` and add `patches/ledger_rows_seeds.csv`
     to `../note/manuscript/tables/ledger.csv` (rows 237-239 of the ledger, the ten-seed numbers, are
     superseded by these and may be dropped or kept as the earlier state); rerun the ledger script and compile.
  3. Decision 0074 item 6 asked whether the deficit is a realisation effect: it is not. If the cause is to
     be pursued, the cheapest next step is one 64^3 run of this deck with the kicks off
     (`scalar_field/noise_kick_pi=false scalar_field/noise_kick_k=false scalar_field/noise_kick_a=false`, keys the deck holds; seed 777003, 35 core-minutes)
     to measure the share of the early width that our initial slice carries; not run here (not in the
     package's scope).
- To core: none. (The lean `dump_vars` deck reproduced the release's arrays bit for bit; noted for anyone
  who wants small dumps.)
- No card time used or needed.
