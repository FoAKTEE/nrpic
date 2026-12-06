# future/vacuum_slice_check: independent check of the constraint-solved initial slice

Helper package of Track E, batch 78 (decision 0090 items 1, 3, 6): an independent check of
`<problem> slice_constraints = solved` (branch `core/vacuum-slice`, executables
`scratch/core/exe/core_vacuum-slice/`, text `tracks/core/interfaces/vacuum_slice.md` on that
branch, core's post `tracks/core/outbox/20261205T171858Z__to-E-stoch-inf__vacuum-slice-what-to-check.md`).
Processors only, no card time.

**Verdict: `CHECK.md`** (first line: nothing in the code blocks a release; section 3 of the
interface text must be corrected: the sign of the k^2/a^2 term in the delta K displacement
rule, hence no pole of the uniform-K slicing, and the shear sign is fixed).

## Contents

| Path | What |
|---|---|
| `JOURNAL.md` | entry 1: own derivations D1 to D4 and predictions (committed before any number); entries 2, 3: outcomes; entry 4: comparison with core's tests and journal |
| `CHECK.md` | each check, mine and core's, the difference; statements of the text not supported |
| `scripts/adm_eval.py` | own H and M_i from the textbook ADM equations in the code's variables (order-6 stencils or spectral), own NRSFDMP2 reader, own cubic Hermite of the table potential |
| `scripts/test_closed_form.py` | test of the evaluator on two slices with closed-form H and M_i (N = 16, 32, 64) |
| `scripts/check1_cause.py` | check 1: odd/even parts of M of Track E's F6 sign pairs, scaling, shells, band-limited ratio |
| `scripts/ladder_read.py` | supplement: the code's records of core's fixed-band ladder, own reader |
| `scripts/run_slices.sh` | check 2: eight one-cycle runs of core's athena_cpu (32/64 cells, none/solved, pair/independent) |
| `scripts/check_solve.py` | check 2, 3b, 3c measured: identities, H and M (mine and the code's), Fourier split of M, box-mean identity, K_0 shift |
| `scripts/predict_k0.py` | check 3c: the K_0 shift from the mode file and deck alone |
| `scripts/check3a_slicing.py` | check 3a: displaced linear slice with both signs of the k^2 term; R_c invariance; size of Psi per shell |
| `scripts/figstyle.py` | copy of `python/nrpic/figstyle.py` |
| `fig/` | one figure per test, each looked at |

## Runs (manifests in `tracks/E-stoch-inf/runs/<id>/`, outputs in `scratch/E-stoch-inf/<id>/`)

| Run | What |
|---|---|
| E-20261206-144217-188279d | evaluator against closed forms (order 6; spectral at rounding) |
| E-20261206-144314-d1e7135 | eight one-cycle runs of core_vacuum-slice athena_cpu (822 MB) |
| E-20261206-144359-9b7380d | check 1 (superseded for the strict count by E-20261206-145019-e5f47db) |
| E-20261206-144520-d919d9c | K_0 prediction, with a factor-2 error in the second-difference symbol (superseded) |
| E-20261206-144642-909676b | check 2 reading |
| E-20261206-144941-06deacb | K_0 prediction, corrected |
| E-20261206-145001-17d475d | check 3a |
| E-20261206-145019-e5f47db | check 1 with the strict count n^2 > 64 |
| E-20261206-145159-34a6c28 | reading of core's fixed-band ladder records |

## How to rerun (from the worktree root, after `git merge main`)

    P=tracks/E-stoch-inf/future/vacuum_slice_check
    harness/bin/nrpic-run submit --kind scouting --gate G3 --package $P --cores 2 --purpose "..." -- python3 $P/scripts/test_closed_form.py --out '$NRPIC_RUN_DIR' --fig $P/fig/fig_closed_form.png
    harness/bin/nrpic-run submit ... --cores 4 -- bash $P/scripts/run_slices.sh '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... -- python3 $P/scripts/check1_cause.py --out '$NRPIC_RUN_DIR' --figdir $P/fig
    harness/bin/nrpic-run submit ... -- python3 $P/scripts/predict_k0.py --out '$NRPIC_RUN_DIR' --fig $P/fig/fig_predict_k0.png
    harness/bin/nrpic-run submit ... -- python3 $P/scripts/check_solve.py --out '$NRPIC_RUN_DIR' --figdir $P/fig
    harness/bin/nrpic-run submit ... -- python3 $P/scripts/check3a_slicing.py --out '$NRPIC_RUN_DIR' --fig $P/fig/fig_check3a_slicing.png
    harness/bin/nrpic-run submit ... -- python3 $P/scripts/ladder_read.py --out '$NRPIC_RUN_DIR' --fig $P/fig/fig_ladder_read.png

`check_solve.py` reads the run directory of `run_slices.sh` and the JSON of `predict_k0.py`
through the run ids written at its top; change them for a rerun. Each script takes one to two
minutes on one or two cores; the eight AthenaK runs take 35 s on four.

## Requests

- **To core** (text only, no code): in `tracks/core/interfaces/vacuum_slice.md` section 3,
  correct the displacement rule to delta K -> delta K - (3 eps1 H^2 + k^2/a^2) T and
  At_ij -> At_ij - (k_i k_j - delta_ij k^2/3) T/a^2 (core's sign of T), remove the pole of the
  uniform-K slicing (denominator 3 eps1 H^2 + k^2/a^2 > 0) and the sentence that the shear
  sign is not fixed; update section 9's "tested by no run". Evidence: run
  E-20261206-145001-17d475d, `CHECK.md` check 3a.
- **To core** (qualifications): section 1 item 1 / section 4: the odd part doubles with the
  amplitude through ultra slow roll only; after it, Track E's pairs show third order in the
  odd part (factor 7.69 at t = 3.57, 6.78 at t = 7.13; run E-20261206-145019-e5f47db).
  Sections 6 and 12: with two draws per pair the remainder after the solve is mostly the
  seven Nyquist corners (box mean 0.51 and 0.20 per cent of today's rms M at 32 and 64 cells,
  of 1.09 and 0.44 per cent; run E-20261206-144642-909676b).
- **To the orchestrator**: decision 0090 item 4 quotes 1.1 and 0.44 per cent as what the net
  momentum leaves with two draws; the net momentum part is 0.51 and 0.20 per cent, the rest
  is the Nyquist corners (same run). Nothing here blocks the release of the option.
