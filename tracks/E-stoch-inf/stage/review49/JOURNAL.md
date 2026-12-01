# Lead's checks of batch 49 (E-stoch-inf, 2026-12-01): predictions before each run, outcomes after

## LR49 predictions (10:56 PST, before the run; the numbers are the plan reviewer's, `future/plan_review/REVIEW.md`, which is what is checked)

Own code (`lead_check49.py`, written this session; the reviewer's `review_calcs.py` not imported). Stencils read from
`athenak/src/utils/finite_diff.hpp` (sixth order, nghost 4: Dx 3/4, -3/20, 1/60; Dxx -49/18, 3/2, -3/20, 1/90).
- LR49-1 (B1): (D2(theta) - D1(theta)^2)/theta^8 -> 7/560 = 0.0125 as theta -> 0 (my own expansion: D1 = theta -
  theta^7/140, D2 = theta^2 - theta^8/560); the leaked TT power at fixed k falls by 3900-4096 per mesh doubling for
  kh <= 0.4. Refuted if the limit differs from 0.0125 by more than 1 per cent or a ratio lies outside [3800, 4100].
- LR49-2 (B2, sampling): at 256^3 (|n| <= 32 = k_max/2), 4 seeds, integer-|n| hemisphere shells: 19 of 32 shells
  have a relative sampling sd 1/sqrt(S M_n) above 1 per cent; 2.6 per cent at n = 8, 0.63 at n = 32. Refuted if
  the count differs by more than 1 or either sd by more than 0.1 per cent.
- LR49-3 (B2, STOLAS): linear sigma_zeta = sqrt(int P dln k) of 2405.10692v2 L748-754 (Lambda 1700, P_IR 8.5e-10):
  0.0685 over 0.0625-4 k0, 0.032 to 2 k0, 0.081 to 8 k0, 0.095 reached near k_max = 22 k0; peak 6.41e-3 near
  3.07 k0. Refuted by a difference above 2 per cent (k_max above 5 per cent).
- LR49-4 (B3): Delta phi = H/(2 sqrt2 pi) = 1.125e-6 Mpl at H = 1e-5; USR coasting sqrt(2 eps)/3 over Delta phi =
  4.2e4, 419, 13 for eps = 1e-2, 1e-6, 1e-9; equality at eps = 5.7e-12 where P_zeta = H^2/(8 pi^2 eps) = 0.22.
  Refuted by any of these off by more than 2 per cent.
- LR49-5 (B4): e-folds of modes in a box with k_max = N/4: ln 32 = 3.47 (128^3), ln 64 = 4.16 (256^3).

## LR49 outcomes (10:57 PST; run E-20261201-185650-d54361a, figure `fig_lead_check49.png` looked at)

- LR49-1 HOLDS where my evaluation is meaningful, FAILS at the smallest arguments by my own round-off: the limit is
  0.012494 at theta = 0.05 (0.0125 predicted; 0.05 per cent); the power ratio per doubling is 4084, 4047, 3904 at
  kh = 0.1, 0.2, 0.4 (in [3800, 4100]). At theta <= 0.025 my symbols cancel O(1) terms to 1e-15 in double precision
  (theta = 0.01 gave -0.75, kh = 0.05 gave 3352): a defect of my test, not of the claim; the figure shows
  |D2 - D1^2|/theta^2 on 0.0125 theta^6 down to 1e-12. B1's arithmetic (power 2^12 per doubling, not 2^6) confirmed.
- LR49-2 HOLDS: 19 of 32 shells above 1 per cent; 2.56 per cent at n = 8, 0.630 at n = 32; probability that all 32
  pass if NR were exact 8.65e-12 (reviewer 8.7e-12).
- LR49-3 HOLDS for sigma and k_max: 0.0685 (0.0625-4 k0), 0.0319 (to 2), 0.0809 (to 8), 0.095 reached at
  k_max = 21.8 k0; peak 6.413e-3. The peak position I predicted "near 3.07 k0" (the kb run's number quoted in PLAN
  F4.1) comes out at 3.14 k0 on a grid of d ln k = 4e-4 (2.2 per cent off: that part of the prediction FAILED; PLAN
  F4.1's "3.07" is amended to 3.14 with this run id).
- LR49-4 HOLDS: Delta phi = 1.1254e-6; coasting/Delta phi = 4.19e4, 419, 13.2; equality at eps = 5.70e-12, where
  P_zeta = 0.222.
- LR49-5 HOLDS: 3.466 and 4.159 e-folds.
- Not recomputed by the lead: B5's Monte Carlo numbers (M3 7.9 and 1.0 per cent; M7 0.67 and 0.31 standard
  deviations), S7's budget sum. They concern slot 8 (core) and Round C; the review's run E-20261201-172723-dd0d08d
  holds them.
