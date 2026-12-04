# Journal: TH-2, the non-Gaussian rungs R1 to R3 (PBH program on Delta)

Worktree `wt/pbh-th2`, branch `delta/pbh-th2` (from `delta/port` 09c3315f4, which holds the M1 agent's merge).
Predictions are written BEFORE the run that tests them; outcomes after; failures kept. Debug passes in
`scratch/orch/tmp/pbh-th2/` are not results. Labels as in the M1 journal.

## Entry 0 (2026-12-04): what was read, and the plan

Read: AGENT_RULES.md; techpaper 01, 03, 05, 07; DESIGN 0, 2, 4, 14, 15; analysis modules; `sf_inflation.py`;
`m1/JOURNAL.md` (entries 0 to 7), `m1/trackE/sigw_model.py`, `m1/results/{m1_build,onepatch_m1}.json`.
TH-1 (`delta/pbh-th1`) has no committed file yet; `delta/pbh-ng` does not exist yet.
Orchestrator's message (during entry 0): M1 merged; map zeta = -2 ln(1 - zeta_G/2) measured by the one-patch
reference; amplitude grid extended to 1.5e-2 and 2e-2; collective variable Cbar_l at r0 k_p = 2.89; averaged
criterion.

Model: M1's own eta_H(N) (`sigw_model.Model("caseI", Delta N, 0.5)`, anchor at N_CMB = -2, V rescaled so that the
tree-level peak is P_max). The M1 tables exist, so no idealised background is needed; I integrate the same
eta_H(N) on my own grid (th2_lib.BG) and check the peak against M1's build.

Derivations made before any run (in the section file, summarised):
- D1. Convention check of the in-in formula, by hand: for USR (eta_H = 3) followed by a linear potential
  (transition parameter h = 6 sqrt(2 eps_V)/pi_e < 0), delta N gives f_NL = (5/2) h^2/(h - 6)^2: 5/8 at h = -6 (eta_H
  jumps 3 -> 0, the field is on the attractor at once) and 5/2 only for h -> -infinity. The eta' vertex with a jump
  reproduces 5/8 analytically (linear zeta doubles after the jump). So "the sharp-transition limit 5/2" is the
  limit h -> -infinity, NOT a tanh join of eta_H from 3 to 0 of vanishing width.
- D2. Case I: eta_II (3 - eta_II) = eta_III (3 - eta_III), and a tanh join of width 1/2 between 3.5 and -0.5 is the
  EXACT solution phi_N = A e^{-3.5 N} + B e^{0.5 N} of a quadratic potential with V''/H^2 = -7/4. So after the first
  join the flat-gauge field is linear (decoupling limit), and N = -2 ln B + const: zeta = -2 ln(1 - zeta_G/2). The
  coefficient: 1/|eta_III| = 1/lambda_+ with lambda_+ = 1/2 the growth exponent of phi_N on the final attractor
  (final eps_2 = 1). f_NL = 5 eps_2/12 = 5/12 (it IS the boundary term (eps_2/4) zeta_n^2 of the redefinition),
  g_NL = 25/108, tau_NL = (6 f_NL/5)^2 = 1/4.
- D3. dzeta_S/dN = eps (u - u_N/(3 - eps)) at first order (u = -delta phi/phi_N): zeta_S is O(eps) of zeta.

## Entry 1 (2026-12-04): predictions before the runs

- **P-TH2-1 (in-in against the analytic sharp family).** Background SR -> USR(eta_H = 3) -> linear potential with
  h = -6, -20, -60, -600; modes with k/(aH) = 0.02 at the end of USR: f_NL(equilateral) = (5/2) h^2/(h-6)^2 =
  0.625, 1.479, 2.066, 2.451 within 1 per cent. Refuted outside 2 per cent.
- **P-TH2-2 (peak of my background against M1's build).** Peak of the tree spectrum equals P_max within 1e-3 with
  M1's v_cmb, at k/k_ref = 4.2516 to 4.2589 within 1e-3.
- **P-TH2-3 (f_NL of Case I, final time).** (a) All triangles with every k >= 2 k_p: f_NL = 5/12 within 2 per cent,
  shape independent. (b) Squeezed, k_L <= k_S/100: f_NL = (5/12)(1 - n_s(k_S)) within 0.01 + 2 per cent, i.e. about
  -1.2 where the spectrum rises as k^4, 0 at the peak, 5/12 on the k^-1 tail. (c) Equilateral at the peak:
  between 0.2 and 0.45 (the mode is 4 times inside the Hubble radius at the first join, so the join's V''' acts
  on it only partly). (d) The eps^2 vertices move f_NL by less than 5e-3 for every box triangle. (e) Slow-roll
  check far below the peak (k = 1e-3 k_p): equilateral (5/12)(eps_2 + 11 eps/3) within 10 per cent.
  (f) Result independent of the evaluation time N_0 in [6, 7.5] to 1e-3 and of the damping to 1e-3.
- **P-TH2-4 (f_NL of the peak mode in time).** Equilateral at k_p, zeta on comoving slices: rises to between 2 and
  2.9 near N = 1.5 to 2 (the USR value 5 eta_H/6 at eta_H about 3.3), falls to 5/12 by N = 4.
  The bulk part alone (the variable u = -delta phi/phi_N, i.e. delta phi on flat slices) stays below 0.1 in
  absolute value at the peak for N > 1.5.
- **P-TH2-5 (delta N derivatives).** At a base point after the first join (N_b = 1.5 and 2.5), along the direction
  of the peak mode in (phi, phi_N): f_NL = 0.4167 +- 1 per cent, g_NL = 0.2315 +- 3 per cent,
  tau_NL = 0.25 +- 2 per cent. The all-order map agrees with -2 ln(1 - x/2) within 1 per cent of zeta for
  x in [-1, 1.5]; -(1/3) ln(1 - 3x) is off by more than 20 per cent at x = 0.3.
- **P-TH2-6 (delta N against in-in, squeezed).** f_NL^{delta N}(k_L, k_S) built from N_ab and the mode directions
  at N_b = 2.5 agrees with the in-in value within 0.02 for k_L, k_S >= k_p/2 (where the field is Gaussian at N_b).
- **P-TH2-7 (one loop on the box, separate universe).** Delta P/P at n = 4: sigma^2/2 + (1/8) (P*P)/P = (1.0 to
  1.4) P_max; at n = 1 between 0.5 and 3 times P_max. No large correction on the long box modes.
- **P-TH2-8 (cumulants).** zeta: S_3 = 1.5, S_4 = 5 (tree, map). Cbar_l at r0: S_3 between 1.0 and 2.0, S_4
  between 2 and 8; the in-in shape dependence changes S_3 by less than 15 per cent.
- **P-TH2-9 (where the Edgeworth rungs fail, P_max = 1e-2).** R1 departs from R3 by a factor 2 at nu between 3.5
  and 5; R2 between 4 and 6; both are wrong by many decades at nu = 8.
- **P-TH2-10 (thresholds and abundance).** nu_c (probit, conditioned members, averaged criterion) at 1e-2:
  R0 8.4 +- 0.2 (M1's Gaussian profile value 8.38), R3 between 6.2 and 6.9 (M1's estimate 6.33); the field-level
  truncations R1f and R2f lie between, R2f within 0.3 of R3. Amplitude for beta = 2.6e-15: R0 about 1.1e-2,
  R3 between 6e-3 and 8e-3.

### Entry 1, addendum: a debug pass of the in-in script (unregistered, `scratch/orch/tmp/pbh-th2/dbg1`, NOT a result), and changes before the registered run

Seen in the debug pass (quick mode, P_max = 1e-2), kept here because they bear on predictions already written:
- P-TH2-1 as written (modes with k/aH = 0.02 at the end of USR, grid 2.5e-4): 0.630, 1.492 (0.9 per cent high),
  2.137 at h = -60 (3.4 per cent: FAILS the 2 per cent bound), and nonsense at h = -600. Two causes: (i) a mode
  with k/aH = 0.02 left BEFORE the USR stage and carries the first join's non-Gaussianity, which the delta N
  formula does not contain (the mode with 0.1 gave 0.6246 and 1.4773); (ii) for |h| >> 6 the field accelerates
  within 1/(3|r|) of an e-fold and the grid did not resolve it. The registered check uses modes that leave
  during USR (k/aH = 0.1, 0.3 at its end), the grid 2.5e-5 and h = -6, -20, -60, -200. The prediction stays as
  written and is recorded as failed in its first form.
- P-TH2-3(b) will FAIL as written: at k_L = k_S/100 the squeezed f_NL is not yet the consistency value for
  k_S <= k_p (-1.155 against -1.318 at k_S = k_p/4; 0.46 against 0 at k_p); at k_S/1000 it is (-1.3195 against
  -1.3183; -0.004 against 0.000). The long mode must lie below the range that grows during USR. Ratios up to
  1e4 are added.
- P-TH2-3(e) will FAIL as written: k = 1e-3 k_p is not in slow roll; the spectrum has its dip near 1e-2 k_p
  (f_NL = B/P^2 is 70 there) and the neighbourhood is still felt at 1e-3 (0.062 against 0.0137). Modes 1e-5 and
  1e-4 k_p are added.
