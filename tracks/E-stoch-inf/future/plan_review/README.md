# future/plan_review: independent review of `../PLAN.md` before its first round

Track E helper package, batch 49, 2026-12-01 (decisions 0058 item 3, 0061 item 5). Card time used: 0.

## What is here

| File | What |
|---|---|
| `REVIEW.md` | The review: blocking items B1-B5, should-change S1-S9, notes N1-N5, and the one-line verdict on Round A |
| `JOURNAL.md` | Entry 1: what I read and the predictions, committed before the calculations (commit ef8889520). Entry 2: outcomes, including three failed predictions (P-A3, P-B2, P-D3) |
| `scripts/review_calcs.py` | The reviewer's own calculations: (A) symbol of the discrete trace-free Hessian of AthenaK's sixth-order stencils and its TT leak; (B) sampling floors of criteria F4-a, F11-a, M3, M7; (C) linear sigma_zeta of Starobinsky's linear potential over the plan's box; (D) F8 well entry, F11 noise interval and budget arithmetic |
| `scripts/figstyle.py` | Copy of `python/nrpic/figstyle.py` |

Registered runs (manifests in `../../runs/`, outputs in `scratch/E-stoch-inf/<run_id>/`, about 0.3 MB
each, on /data):
- E-20261201-172622-d5abb35: first run (the numbers; figure labels overlapped).
- E-20261201-172723-dd0d08d: same script with the figure layout fixed. The numbers are identical; this
  is the figure `fig_review.png` that the review cites.

Verdict (REVIEW.md): **Round A may not be queued as written. It waits for amendments B1 (F1-a),
B2 (F4-a, F4-c) and B3 (F8) in PLAN.md; F3, F7-a and the F11 reader may start now.**

## How to rerun

From the worktree root (1 core, about 40 s):

    harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --cores 1 \
      --package tracks/E-stoch-inf/future/plan_review \
      --input tracks/E-stoch-inf/future/plan_review/scripts/review_calcs.py \
      --purpose "plan_review rerun" -- bash -c \
      'OMP_NUM_THREADS=1 python3 tracks/E-stoch-inf/future/plan_review/scripts/review_calcs.py --out "$NRPIC_RUN_DIR"'

The script takes no input files. The M3 Monte Carlo uses the fixed seed 20261201, so its numbers
repeat exactly.

## Not done

- No rerun of the plan package's own runs (F3 r_M values, MF1-MF5): I quote them as the plan does.
- STOLAS's coarse-graining range was not read beyond L370 and L740-762.
- The off-diagonal test of `twofield_ref.py` (B5) was not run.
- Not checked: whether FL128h/FL256h dump At_ij and the conformal metric (B1).
- Not identified: the cause of the measured leak's weak mesh dependence (P-A3 failed).

## Requests

- **Lead of Track E (owner of `../PLAN.md`):** date amendments B1-B3 into PLAN.md before Round A; B4
  and S1-S9 before the Round C entries of the items concerned; B5 in `../plan/mf/SPEC_MULTIFIELD.md`
  before core starts slot 8.
- **Track E, multi-field reference:** run `twofield_ref.py` with the off-diagonal mode-matrix elements
  zeroed on the M4 deck and report the change of P_R per shell and of the growth factor through the
  turn (decides whether M4 alone could catch a wrong noise correlation).
- **kb:** STOLAS's k range and cell size for the Starobinsky run (2405.10692; already the plan's
  request 4(a)); and 1912.00785 / 2111.09163 read at the lines for the gauge dependence of the
  second-order TT part during inflation (kb survey F1 L63-64 marks them TO VERIFY).
- **core:** none from this review.
