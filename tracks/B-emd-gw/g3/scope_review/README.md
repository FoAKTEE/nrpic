# g3/scope_review: independent review of the G3 scope of Track B, before production

Helper package of B-emd-gw, batch 43 (2026-11-28). It reviews `../../scope/SCOPE_G3.md` (decision
0051 item 1, decision 0054 item 4). The reviewer did not write the scope. No card time was used.

## Contents

| File | What |
|---|---|
| `SCOPE_REVIEW.md` | the review: findings ranked blocking / should change / note, proposed wordings, verdict line, the order of runs, requests |
| `JOURNAL.md` | predictions P1-P8, written and committed before the calculation; the failed first run and the amendment of P4; outcomes |
| `scripts/review_calc.py` | the one calculation (P1-P8, detectability, figure). It reads closed registered outputs only |

## Runs

| Run | What | State |
|---|---|---|
| B-20261128-195349-a08d583 | review_calc.py, first attempt | failed, exit 1: no GW rows for newton_s028 |
| B-20261128-195432-abda58d | review_calc.py: `review_calc.json`, `review_calc.png/.pdf` | completed; figure looked at |

Outputs are under `/data/haiyangw/nrpic/scratch/B-emd-gw/<run id>/`.

## How to rerun

From the worktree root, with the worktree's `.venv`:

    harness/bin/nrpic-run submit --kind scouting --gate G3 --purpose "..." --launcher local \
      --package tracks/B-emd-gw/g3/scope_review --cores 1 \
      -- python3 tracks/B-emd-gw/g3/scope_review/scripts/review_calc.py '$NRPIC_RUN_DIR'

It runs in seconds on one core. Its inputs are fixed paths named in the script's docstring: the
second G2 review's band rows, the GR analyses of the 0.014 and 0.028 members, the constraint
reading, and the Newtonian analyses in `../../population/results/`.

## Results in one line each (run B-20261128-195432-abda58d)

- The estimator named for h_B carries sqrt(a). R_rel as written is offset by about -0.29; without
  the factor a, the existing 1 ppc data give R_rel = -0.034, +0.019, -0.010, +0.171, -0.025 at
  a = 16, 25, 32, 49, 66.
- Bracket for the shift (if the shift's effect followed coordinate time): +0.215 at a = 49 and
  +0.46 at a = 66. The data rule it out at a = 66 and lie inside it at a = 49.
- The linear tensor transient from conformally flat data breaks the factor 4 by +0.16 at a = 16
  and -0.07 at a = 32. The GR data do not show it (cause not tested).
- The Newtonian mode's near field (64^3, L = 4) departs from the similarity by -21 to +36 per
  cent after collapse.
- The 0.028 member's momentum constraint (1 ppc) peaks at 0.279 at a = 43.7 and falls to 0.066
  at a = 132, so the trigger at a = 132 is misplaced.
- Budget sums: 24.2-37.5 card-h without step 8 and 32.2-53.9 with it (printed 24-36 and 32-52).
- The band carries 0.8-1.4 per cent of the k^4-weighted TT power at a = 100-132.

## Requests

- To the lead of B-emd-gw: change scope items as in SCOPE_REVIEW.md B1-B3 and S1-S5 (the scope
  text is the lead's), before any production entry is queued. Run
  `population/scripts/analyze.py --gw newton_s028` on the 128^3 L = 8 Newtonian member
  (processors) for the reference of B3.
- To orch: rule whether gauge legs of the band strain may run at one particle per cell (G8a:
  h_B changes by 1e-5 between 1 and 8 ppc). Decision 0051 asks eight per cell for population runs.
- None to core.
