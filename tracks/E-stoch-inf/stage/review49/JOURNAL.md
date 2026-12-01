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
