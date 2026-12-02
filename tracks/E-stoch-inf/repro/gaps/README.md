# repro/gaps: the remaining gaps of the reproduction of paper B, closed figure by figure

Helper package of Track E (owner E-stoch-inf), batch 59 (2026-12-02), 0 card-hours. Paper B = P1 =
arXiv:2512.14649, paper A = P0 = arXiv:2401.08530 (sources in `kb-data/raw/arxiv/`, read only, never
copied). Gap list: `../../tensor/spec/AUDIT.md` sections 1, 2, 5; second check
`../../tensor/audit_check/CHECK.md`; ruling decision 0061 item 2. Values read off P1's figures are
approximate and are stored as data nowhere.

## What is here

| Path | What |
|---|---|
| `RESULTS.md` | the table: one row per figure and table of paper B and per check of paper A, verdict (REPRODUCED / SHAPE / FACTOR / NOT / tensor rows to the tensor section), numbers, run ids, what is left. It replaces the verdict table of `../figs/RESULTS.md` section 1 |
| `JOURNAL.md` | predictions (entries 1, 3, written before the runs) and outcomes (entries 2-7), failed ones included (C2 and C4 of entry 1 refuted, entry 6) |
| `fig/` | the figures and their json, copied unchanged from the registered runs named below (looked at) |
| `note/verdicts.tex` | proposed replacement of the verdict table of the working note (`../note/manuscript/main.tex`, Appendix "Verdicts", `tab:verdicts`) |
| `note/discussion.tex` | proposed replacement of the verdict paragraph of the note's Discussion |
| `note/ledger_rows_gaps.csv` | the numbers new to the note, in the format of `../note/manuscript/tables/ledger.csv`, each with its run id |
| `note/note.patch` | the two replacements as a patch against `../note/manuscript/main.tex` (state of commit d5acdbc71); it also adds two sentences (level 2 in Sec. III E, the per-cell band in Sec. III G) and replaces the three-seed sentence of Sec. III E. Compiled in a scratch copy: 41 pages, JOURNAL entry 7 |
| `scripts/pass_l2.sh` | G-A: repro/figs' `dumppass.py` (unchanged) over the 39 dumps of the level-2 256^3 runs AL2S, AL2U |
| `scripts/make_l2_figs.sh` | G-A: repro/figs' figure scripts (unchanged) on that pass, then `compare_l2.py` |
| `scripts/compare_l2.py` | G-A: level 2 against level 0 (widths, timing, spectra, Fig. 6 medians, records) and the audit's amplitude rows with level-2 widths |
| `scripts/fig1_l2.py` | G-A: Fig. 1 at level 2 from the box means of the records |
| `scripts/run_hband.sh`, `scripts/hband.py` | G-B: the audit check's S4/B4 rerun with dumps (64^3, P1's apparent amplitude, Z4c and BSSN), per-cell |H|/[H] and |M|/[M] bands |
| `scripts/run_seeds.sh`, `scripts/seeds.py` | G-C: the USR deck at 64^3 (|n| <= 16) with more seeds, and the early one-point widths against P1 / (2 pi)^(3/4) |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |

## Registered runs (manifests in `tracks/E-stoch-inf/runs/<id>/`, outputs in `scratch/E-stoch-inf/<id>/`)

| Run | What | Cores, wall |
|---|---|---|
| E-20261202-090222-cd19618 | G-A dump pass, AL2S (+ continuation) and AL2U, 39 dumps | 2, 15 min |
| E-20261202-091758-00c1ad4 | G-A figure run 1 (P1's 100 per cent bands read as 68 per cent: superseded) | 1, 1 min |
| E-20261202-091945-cb0f654 | G-A figure run 2: every PNG and `compare_l2.json` in `fig/` | 1, 1 min |
| E-20261202-092210-b19359b | G-A Fig. 1 at level 2 (`fig1_l2`) | 1, 1 min |
| E-20261202-090228-7f3456d | G-B S4d, B4d with dumps (core-v0.12 serial), 1.3 GB | 2, 33 min |
| E-20261202-094043-618bf10 | G-B reading (`fig_hband`, `hband.json`) | 1, 1 min |
| E-20261202-090231-ad63ace | G-C seeds U3-U6 (64^3, core-v0.12 serial), 2.0 GB | 2, 84 min |
| E-20261202-092220-3f13620 | G-C seed U7, 0.5 GB | 1, 40 min |
| E-20261202-094245-f5cf6c9 | G-C seeds U8, U9, 1.0 GB | 2, 41 min |
| E-20261202-100501-2fbc6a1 | G-C interim reading over six seeds (superseded) | 1, 1 min |
| E-20261202-102406-c8cbd5b | G-C reading over ten seeds (`fig_seeds`, `seeds.json`) | 1, 1 min |

## How to rerun

From the worktree root (`/data/haiyangw/nrpic/wt/E-stoch-inf`), with the worktree's `.venv`, each step
registered, `P=tracks/E-stoch-inf/repro/gaps`, `S=/data/haiyangw/nrpic/scratch/E-stoch-inf`:

```
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 2 --purpose "..." -- bash $P/scripts/pass_l2.sh
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- bash $P/scripts/make_l2_figs.sh $S/<pass run>
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/fig1_l2.py --out '$NRPIC_RUN_DIR'
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 2 --purpose "..." -- bash $P/scripts/run_hband.sh
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/hband.py --run $S/<hband run> --out '$NRPIC_RUN_DIR' --p1-band 4e-12,3e-11
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 2 --purpose "..." -- bash $P/scripts/run_seeds.sh U3:777003 U4:777004
harness/bin/nrpic-run submit --kind production --gate G2 --package $P --cores 1 --purpose "..." -- python3 $P/scripts/seeds.py --out '$NRPIC_RUN_DIR' --runs <seed runs>
```

Costs: the pass reads 3.6 GB per 256^3 dump in about 35 s per worker; the 64^3 runs take 33-34 core-minutes
each (to t = 2.2 or 2.36). The `--p1-band` value is a reading by eye of P1's figure, given on the
command line so that no file holds it.

## Requests

- To the lead of E-stoch-inf (owner of `repro/figs`, `repro/note`, `tensor/spec/AUDIT.md`; this package
  may write only `repro/gaps/`):
  1. Take `RESULTS.md` of this package as the verdict table of the reproduction: in
     `../figs/RESULTS.md` section 1 replace the table by a pointer to it, or copy it there.
  2. Apply `note/note.patch` to `../note/manuscript/main.tex` (it inlines `note/verdicts.tex` and
     `note/discussion.tex`, names both verdict tables in the appendix sentence and replaces the
     sentence on the three seeds in Sec. III E), add the rows of `note/ledger_rows_gaps.csv` to
     `../note/manuscript/tables/ledger.csv` (each names its run), rerun the note's ledger script and
     compile. A scratch copy compiled with the patch: 41 pages, both tables on their own pages
     (JOURNAL entry 7).
  3. `../../tensor/spec/AUDIT.md` section 1: the gaps of the rows Fig. 1 (level 2), Figs. 2-6 (level
     2), Fig. 2 bottom panel (per-cell band) and the early USR rows are closed here (JOURNAL entries
     2-4, 6); section 5 items (1) and (4) are done (item (4) from the 256^3 records instead of 64^3
     runs).
- To core (information, no action asked): with `noise_mode_eq = mesh` the per-mode relative rms of
  c_NR against the lockstep shell reference (`.modes`) is 0.11 at N_f in both scenarios and at both
  levels (AL0S, AL2S, AL0U, AL2U), against 7.9e-4 on shells, while shell powers agree to 2e-2: the
  `.modes` file of a mesh-mode-equation run is not a per-mode reference for it. If a per-wave-vector
  reference exists (`noise_rmodes_dump`), the dumps' `.rmodes` files would be the one to use; not
  tried here.
- The level-1 request of `../figs/RESULTS.md` section 6 (SR level 1 above P1's curve) stays open.
- No card entry is proposed (0 card-hours used or needed).
