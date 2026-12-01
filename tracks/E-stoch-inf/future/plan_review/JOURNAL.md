# Journal of package future/plan_review (independent review of future/PLAN.md)

Helper of Track E, batch 49, 2026-12-01. I did not write `../PLAN.md`, `../plan/mf/SPEC_MULTIFIELD.md` or
`../plan/f9/SPEC_F9.md`. Labels: [VERIFIED] read at a locator or computed in a registered run of this
package; [BACKGROUND] standard result; [JUDGEMENT] my reading; [TO VERIFY] open.

## Entry 1 - 2026-12-01 09:25 PST - what I read, and predictions before the calculations

Read: CLAUDE.md, coord/CHARTER.md to "Owners", decisions 0010, 0058, 0061; `../PLAN.md` whole;
`../plan/mf/SPEC_MULTIFIELD.md`, `../plan/f9/SPEC_F9.md` whole; paper B (`PRD_v2.tex`) L518-522,
L541-545, L560-564, L570-574, L585-589, L691-695, L709-713; paper A (`Stochastic_Inflation.tex`)
L778-781, L798-801, L893-897; kb survey (`origin/kb/main:tracks/kb/future_work/SURVEY.md`) F1, F4, F5,
F8, F11-F13 and its table; STOLAS (2405.10692v2 `draft_JCAP.tex` L740-762, L370); `tensor/check/CHECK.md`
items (3a)-(3c) and T-rows; `tensor/spec/AUDIT.md` L95-120; `repro/figs/CARD_COSTS.md`;
`athenak/src/utils/finite_diff.hpp` (Dx, Dxx, Dxy for NGHOST = 4) and the Dxx/Dxy use in
`athenak/src/z4c/z4c_calcrhs.cpp` L336-360.

First observation before any calculation [VERIFIED by reading]: `tensor/check/CHECK.md` item (3b)
already separated induced and leaked TT power in scalar-only runs by an amplitude pair (ratio 16 vs 4)
and by mesh (32^3/64^3), and found the induced part resolution independent at |n|^2 <= 8 and on the
axis and "diagonal" shells; the plan's F1-a uses a mesh rule "ratio 64 = 2^6" instead.

The stencils [VERIFIED by reading finite_diff.hpp]: first derivative 6th order (coefficients 3/4,
-3/20, 1/60); pure second derivative Dxx a dedicated 6th-order stencil (3/2, -3/20, 1/90, -49/18);
mixed Dxy the product of two first-derivative stencils. So a scalar Hessian on the mesh has the
symbol H_ii = D2(k_i), H_ij = D1(k_i) D1(k_j) (i != j).

Predictions (calculation A, symbol of the discrete trace-free Hessian, TT part w.r.t. the exact k):
- P-A1: TT fraction zero to rounding on the axis shells (n,0,0) and the body diagonals (n,n,n);
  non-zero on face diagonals (n,n,0) and generic directions (the diagonal mismatch D2 - D1^2 is the
  same on the three axes only for (n,n,n)). Refuted if (n,n,0) is zero or (n,n,n) is not.
- P-A2: at fixed physical k with the mesh doubled, the leaked TT POWER falls by 2^12 = 4096 (within
  25 per cent) once kh <= 0.4, because the amplitude mismatch is O((kh)^6). The plan's "64 = 2^6"
  is then an amplitude ratio, wrong by a factor 64 for power. Refuted if the computed power ratio is
  64 within a factor 1.5 at kh <= 0.4.
- P-A3: at the top shells of a 32^3 box (kh up to pi/2) the per-shell ratio 32^3 -> 64^3 is
  pre-asymptotic, between 3 and 1000 (CHECK measured 1.4-1000 per shell and 20-30 summed; my
  static symbol does not include the time history, so only the range is predicted).

Predictions (calculation B, sampling floors of the criteria; Gaussian field, Hermitian pairs):
- P-B1: the relative standard deviation of a per-shell power (unit-width shells in |n|) is
  1/sqrt(M_n) with M_n the independent complex modes, about 1/sqrt(2 pi n^2); at 256^3 averaged over
  4 seeds it exceeds 1 per cent for n below about 20. So F4-a's leg "within 1 per cent of the exact
  formula for k <= k_max/2" fails from sampling alone on most low shells. Refuted if the 4-seed
  standard deviation is below 0.5 per cent at n = 8.
- P-B2: the relative standard deviation of the box variance of a field with a flat Delta^2 at
  128^3 (shells to n = 32) is 10-15 per cent per box (dominated by the 26 lowest modes), 2.5-4 per cent
  over 16 boxes: F11-a's "variance within 2 per cent" against an unpaired reference fails from sampling
  alone more often than not. For a spectrum rising as k^4 to a peak the per-box value is smaller
  (2-6 per cent).
- P-B3: SPEC_MULTIFIELD M3 as written ("|r| < 3/sqrt(count) at 99 per cent of the shells") fails by
  chance with probability about 10 per cent at 32^3 (about 40-50 shells, none may exceed 3 sd); M7's
  "3/sqrt(number of independent modes)" understates the sampling error of a flat spectator variance
  by a factor 3 or more.

Predictions (calculation C, Starobinsky linear spectrum of F4.1, exact formula of 2405.10692 L748-754):
- P-C1: the linear sigma_zeta summed over the modes of the plan's 256^3 box (0.0625 k0 to 4 k0) is
  0.06-0.09, and moving the top of the range by ln 2 changes it by more than 10 per cent: F4-c's
  test "within 2 standard errors of 0.095" is decided by the k range, not by non-linear physics.

Predictions (calculation D, F8 and F11 design arithmetic):
- P-D1: a flat well with mu = 1 (Delta phi = H/(2 sqrt2 pi) = 1.13e-6 Mpl for H = 1e-5 Mpl) entered
  from a slow-roll segment with eps = 0.01 is crossed classically: the USR coasting distance
  pi_in/3 exceeds Delta phi by more than 1e4. Diffusion dominates only for eps_in below about 1e-11,
  where the entering modes already have P_zeta of order 0.1-1. Refuted if the ratio is below 10.
- P-D2: a 128^3 box (modes over ln 32 = 3.47 e-folds) cannot hold paper A's noise interval of
  4 e-folds (2 to 6); a 256^3 box (4.16) can.
- P-D3: the plan's card-hour sums (section 0, 37.2 + 15) and disk figures add up as printed within
  0.2 card-hours and 10 GB.

## Entry 2 - 2026-12-01 09:30 PST - outcomes of the calculations

Runs: E-20261201-172622-d5abb35 (first; figure labels overlapped) and E-20261201-172723-dd0d08d
(same script with the figure layout fixed; the printed numbers are identical to the last digit).
Output `review_calcs.json`, `fig_review.png` in `scratch/E-stoch-inf/<run_id>/` (looked at both
figures; the second is the one cited).

- P-A1 HELD. TT fraction of the discrete trace-free Hessian: exactly 0 on the axis shells, at most
  2.2e-33 on the body diagonals (rounding), at least 1.1e-24 (N = 256, n = 1) and up to the shell
  value on the face diagonals (n,n,0). Small-angle coefficient of the diagonal mismatch
  (d2 - d1^2)/theta^8 = 0.0125.
- P-A2 HELD. Leaked power, coarse/fine at fixed k: 4049 (kh = 0.20), 3911 (0.39) for 32 -> 64;
  4080 (0.10), 3993 (0.29) for 64 -> 128; 4014 (0.29) for 128 -> 256: the power ratio is 2^12, a
  factor 64 above the plan's "64 (2^6)".
- P-A3 FAILED. At the top shell of a 32^3 box (kh = pi/2) the static symbol still gives 1892, not
  3-1000. So the symbol is close to asymptotic everywhere in these boxes, and the measured
  32^3 -> 64^3 ratios of tensor/check (3b) (box 20-30, per shell 1.4-1000) are NOT explained by the
  static Hessian mismatch alone. Consequence for the review: the mesh ratio of the leak in an evolved
  run is not known from first principles; neither 64 nor 4096 can be used as a decision rule. I do
  not name a cause (no run of mine could have tested one).
- P-B1 HELD. At 256^3 with 4 seeds, 19 of the 32 shells n <= 32 have a sampling s.d. above 1 per
  cent (2.6 per cent at n = 8, 0.63 per cent at n = 32); if the NR spectrum equalled the exact one in
  expectation, the chance that all 32 shells fall within 1 per cent is 8.7e-12.
- P-B2 FAILED in its numbers. Relative s.d. of a box variance, flat Delta^2: 13.7, 10.6, 8.7,
  7.3 per cent per box at 32^3, 64^3, 128^3, 256^3 (predicted 10-15 per cent at 128^3: 8.7 is
  below); over 16 boxes at 128^3 2.2 per cent (predicted 2.5-4). For a k^4 rise to a peak at
  n_max/4: 6.2, 2.2, 0.78, 0.28 per cent per box (predicted 2-6 at 128^3: 0.78 is below). The
  conclusion is milder than predicted: F11-a's 2 per cent is about one standard deviation for a
  flat spectrum (fails by chance about one time in three) and safe for a peaked one.
- P-B3 HELD in part. M3 as written fails by chance with probability 7.9 per cent at 32^3 (54 |n|^2
  shells, none may exceed) and 1.0 per cent at 64^3 (214 shells, two may). M7's tolerance
  3/sqrt(N_ind) is 0.67 s.d. at 32^3 and 0.31 s.d. at 64^3 of the true scatter of a flat spectator's
  box variance: it fails by chance 50 and 76 per cent of the time (my "factor 3 or more" held at
  64^3, not at 32^3, where it is 1.5).
- P-C1 HELD. Linear sigma_zeta of Starobinsky's spectrum summed over the plan's 256^3 box
  (0.0625 to 4 k0): 0.0685 (lattice and continuum agree to 2e-5); to 2 k0: 0.032; to 8 k0: 0.081;
  0.095 is reached only at k_max = 22 k0. Peak P_zeta = 6.41e-3 (the kb run's 6.40e-3 at 3.07 k0
  reproduced independently).
- P-D1 HELD. mu = 1 well: Delta phi = 1.13e-6 Mpl. Coasting distance / well width: 4.2e4
  (eps_in = 1e-2), 4.2e3 (1e-4), 419 (1e-6), 13 (1e-9), 0.42 (1e-12). Diffusion can dominate only
  below eps_in = 5.7e-12, where the entering modes have P_zeta = 0.22.
- P-D2 HELD. ln(N/4) = 3.47 e-folds at 128^3, 4.16 at 256^3, against paper A's 4.
- P-D3 FAILED narrowly (rounding, not an error). Sum of the item costs from the plan's own unit
  costs: 36.83 card-hours against the printed 37.2 (each item rounded up: F1 4.36 -> 4.4, F3 0.16 ->
  0.2, F4 2.96 -> 3.0, F5 7.84 -> 8.0, F8 5.36 -> 5.4, F11 2.04 -> 2.1); 51.8 with the reserve. FS
  step count 1458 and 0.084 card-hours per 128^3 member reproduced; (H/(2 pi Mpl))^4 = 6.4e-24.
  Disk, upper bound with 8 metric dumps per run where the plan does not say: about 1.1 TB in all.

## Entry 3 - 2026-12-01 09:45 PST - review written, close-out

REVIEW.md written from the readings of entry 1 and the outcomes of entry 2. Verdict: Round A may not
be queued as written; it waits for B1 (F1-a amplitude-pair rule instead of the mesh-ratio 64), B2
(F4-a sampling, F4-c k range) and B3 (F8 well entry). F3, F7-a and the F11 reader may start now. B4
(F11 noise interval at 128^3) blocks only the Round C entry of F11; B5 (M3, M5, M7 and a direct
noise-correlation test) blocks slot 8 of core. Done: 2 registered processor runs (0 card-hours),
figure looked at. Not done: listed in README.md. No run of mine is still writing.
