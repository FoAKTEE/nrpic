# g3/scope_review: independent review of the G3 scope of Track C

Helper package of owner C-sidm, batch 44 (2026-11-29). Reviews `scope/SCOPE_G3.md` (state of
2026-11-29, section 0 dated) before any production run of G3, under decision 0048 item 1. No card
time used; two registered processor runs. The scope text is changed by the lead, not here.

**Verdict:** do not queue step 2 as written; change B1-B3 of `SCOPE_REVIEW.md` first, and run 1c'
(0.60 on mesh C) and the 0.60 member of 1c (mesh B) before anything else of step 1.

## Contents

| File | What |
|---|---|
| `SCOPE_REVIEW.md` | the review: findings ranked (blocking, should change, notes) with evidence, run ids and proposed wording; criteria table; budget and order; verdict |
| `JOURNAL.md` | predictions before the calculations (entry 1, commit 88e66f8ca) and outcomes, failed ones included (entry 2) |
| `scripts/sr_read.py` | own reader of the four step-1a members: fates from the finder's status file, marker crossing, 20 M block means and their difference to the control, excised rest mass, M_irr, residual sqrt(<H^2>) M_irr, jitter; self-test of the restart rule; figure `fig_sr_read` |
| `scripts/sr_equil.py` | own static Einstein-Vlasov solver for f = (exp((1 - eps/xi)/b) - 1)_+ (test b = 1, family b = 0.1): E_b(Z(0)), its maximum, R/M, K; static collision estimates (rates, products above E0 and 1, counts and z of a one per cent shortfall at N = 1e6); figure `fig_sr_equil` |

## Runs

| Run id | What | Result |
|---|---|---|
| C-20261129-064128-7adb325 | reader, first attempt | failed: wrong self-test expectation |
| C-20261129-064147-ea7fd87 | reader, second attempt | failed at the figure import (numbers written; its mean-expansion column wrongly normalised) |
| C-20261129-064237-835af04 | reader (R1) | completed; `sr_read.json`, `sr_read_summary.json`, `fig_sr_read.{pdf,png}` |
| C-20261129-064444-2cc77e7 | solver and collision estimates (R2, R3) | completed; `sr_equil.json`, `fig_sr_equil.{pdf,png}` |

Outputs under `/data/haiyangw/nrpic/scratch/C-sidm/<run id>/`.

## How to rerun

From the worktree root, with the worktree's `.venv`:

```
S=/data/haiyangw/nrpic/scratch/C-sidm
harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --cores 1 \
  --package tracks/C-sidm/g3/scope_review --purpose "scope review R1" -- \
  python3 tracks/C-sidm/g3/scope_review/scripts/sr_read.py --out '$NRPIC_RUN_DIR' \
  G3A-C:ctrl:$S/C-20261128-074030-b15f0fe G3A-52:0.52:$S/C-20261128-150913-51d43ec \
  G3A-56:0.56:$S/C-20261128-140309-671b7ff G3A-60:0.60:$S/C-20261128-155317-6cf328f
harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --cores 1 \
  --package tracks/C-sidm/g3/scope_review --purpose "scope review R2-R3" -- \
  python3 tracks/C-sidm/g3/scope_review/scripts/sr_equil.py --out '$NRPIC_RUN_DIR'
```

The reader needs about a minute; the solver about two.

## Requests

- To the lead of C-sidm: apply or answer B1-B3 and S1-S10 of `SCOPE_REVIEW.md` with dated
  amendments before step 2 is queued; run 1c' and the 0.60 member of 1c first; do not set
  `trapped_tol_0 = 0.05` in G3 decks before the residual floor is measured on mesh B (every
  accepted surface of G3A-60 lies at 0.050-0.110).
- To core (through the lead's outbox): ADM-mass surface integrals at a few extraction radii in the
  z4c history of `nrpic_cf` runs (none exists in `athenak/src` during evolution), which section 7
  of the scope needs; and the cause of the 11 per cent horizon-mass deficit of G3A-60 if mesh B does
  not reduce it (the lead's outbox question `g3a-horizon-residual-mass-deficit`).
- To the orchestrator: a ruling whether the monoenergetic bracket (step 2b) needs two meshes under
  decision 0048 item 1, or one.
