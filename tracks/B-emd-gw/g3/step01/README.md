# g3/step01: steps 0 and 1 of the amended G3 order

Lead of batch 46 (2026-12-01). Scope: `../../scope/SCOPE_G3.md` section 13 (A1-A10). Predictions
and outcomes: `JOURNAL.md`. Scripts: `scripts/read_step1.py` (RE-R reader test, N6, step-1 legs in
the exact per-mode band), `scripts/newton_wave.py` (R_rel^{N,wave}, A3). Outputs under
`/data/haiyangw/nrpic/scratch/B-emd-gw/<run id>/`.

| Run | What | Outcome |
|---|---|---|
| B-20261201-124121-61d2b30 | initial data 0.028, 128^3, 8 ppc (J1-J4), one core | running (4-8 h) |
| B-20261201-124332-b13d2bc | RE-R, synthetic pair, amplitude 1 | RE-R1/RE-R2 failed as written (7e-12, 8e-12); RE-R3 holds (1e-4) |
| B-20261201-124722-8226f3c | RE-R1', amplitude x 1e4 | holds (2e-15, 3e-15): the residual was float64 cancellation in 1 + h of the synthetic fields |
| B-20261201-124531-a3abc1e | R^{N,wave}, first version | failed W0 (1.2e-2, output-time bug in rk4); stopped |
| B-20261201-124716-b4fcace | R^{N,wave}, fixed integrator | see JOURNAL |
| B-20261201-124340-b919c7c | N6, zero-shift pair at t <= 2 | see JOURNAL |
| q0118-q0121 (runs B-20261201-123634-1957b7e, -123636-e64750e, -123637-2834ac3, -123638-e75338d) | step 1 on cards | queued (jobs 5991-5994) |

Figures (looked at): `re_r.png`; the others as named in JOURNAL.md.
