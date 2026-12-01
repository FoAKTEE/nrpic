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
