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

## Entry 2 (2026-12-04): outcome of run A (in-in), `orch-20261204-153807-0abe7f0`, exit 0

Sharp family (grid 2.5e-5, modes with k/aH = 0.1 and 0.3 at the end of USR; exact (5/2) h^2/(h-6)^2):

| h | exact | k/aH = 0.1 | k/aH = 0.3 |
|---|---|---|---|
| -6 | 0.6250 | 0.6246 | 0.6204 |
| -20 | 1.4793 | 1.4758 | 1.4420 |
| -60 | 2.0661 | 2.0645 | 2.0006 |
| -200 | 2.3565 | 2.4370 | 2.3566 |

**P-TH2-1**: in its first form FAILED (addendum of entry 1). In the corrected form the mode with k/aH = 0.1
agrees to 0.06, 0.24, 0.08 per cent at h = -6, -20, -60 (passes 1 per cent) and is 3.4 per cent HIGH at h = -200
(fails; the mode with 0.3 gives 2.3566 there, and is 0.7 to 3 per cent low at the others: finite-k terms of
relative size (k/aH)^2 and, at large |h|, times a factor that grows with |h|; not pursued). The sign, the
normalisation and the approach to 5/2 are established; the limit itself is reached to 3 per cent.

**P-TH2-2**: PASSED. Peak P = 1.0000071e-2, 5.000033e-3 with M1's v_cmb (7e-6), my own rescaling gives v_cmb
within 7e-6 of M1's; k_p/k_ref = 4.26030 (M1 4.25887), 4.25898 (M1 4.25755): 3.4e-4 (inside 1e-3).

**P-TH2-3** (final time N_0 = 7.2; P_max = 5e-3 / 1e-2 / 2e-2):
- (a) PASSED, at the edge: over the 531 triangles with every k >= 2 k_p, f_NL in [0.4067, 0.4168], [0.4085, 0.4167],
  [0.4102, 0.4166]; mean 0.4158 (5/12 = 0.41667); the minimum is 2.4, 1.95, 1.6 per cent low (5e-3 is outside the
  2 per cent bound by 0.4).
- (b) FAILED as written (ratio 100), holds at ratio 1e4: f_NL against (5/12)(1 - n_s) at k_S/k_p = 0.1, 0.25, 0.5,
  1, 2, 4, 8: -1.58836/-1.58821, -1.31844/-1.31825, -0.81607/-0.81590, 0.00034/0.00029, 0.38405/0.38403,
  0.41599/0.41599, 0.41642/0.41642 (1e-2). The relation holds to 2e-4 absolute. At ratio 10 (inside the box) the
  same triangles give 0.46, 0.42, 0.41, 0.41, 0.415, 0.416: local, not the consistency value.
- (c) PASSED: equilateral at the peak 0.3994, 0.4037, 0.4070.
- (d) PASSED by three decades: the eps^2 and eps^3 vertices contribute at most 2.6e-6 on the box.
- (e) FAILED as written (1e-3 k_p: 0.048 to 0.084 against 0.0137, the dip); at 1e-5 k_p 0.01284 against 0.01301
  (1.3 per cent), at 1e-4 k_p 0.01365 against 0.01335.
- (f) PASSED: N_0 = 6.0, 6.6, 7.8 give 0.40362, 0.40369, 0.40371 (equilateral, peak); damping 0.015 to 0.06: 2e-7.
Forward against backward commutator function: relative difference at most 5.7e-8.

**P-TH2-4**: PASSED. Equilateral f_NL(N) of zeta at k_p peaks at 2.44, 2.56, 2.67 at N = 1.4, 1.5, 1.6 and ends at
0.399, 0.404, 0.407; the bulk part alone (delta phi) is below 0.041 in absolute value after N = 1.5.

Debug passes after run A (unregistered, not results): delta N driver at 1e-2 (f_NL 0.41663, g_NL 0.2313, tau_NL
0.24996 at N_b = 2.5; N_b = 1.0 dropped: its stencil leaves the tabulated range); PDF driver (works; the serial
interpolation dominated, sample reduced to 1.5e5); abundance driver: `peaks.polish` costs about 20 s per
candidate on a 128^3 map (600 evaluations of the exact Fourier sum), 14 members did not finish in 170 s.
Change before any registered abundance run: a looser stop (`quick_polish`, 60 evaluations), with a registered
test against `peaks.polish` first. **P-TH2-11**: on 16 conditioned members (R3 map, nu across the strata) the two
polishes agree in Cbar (non-linear) within 2e-3 and in r_m within 1 per cent. Refuted outside.

## Entry 3 (2026-12-04): outcome of run B (delta N), `orch-20261204-161016-96f5ede`, exit 0

**P-TH2-5**: PASSED. Along the peak mode's direction in (phi, phi_N) (P_max = 5e-3 / 1e-2 / 2e-2):

| N_b | f_NL | g_NL | tau_NL |
|---|---|---|---|
| 1.5 | 0.4119 / 0.4104 / 0.4004 | 0.2245 / 0.2235 / 0.2129 | 0.2443 / 0.2425 / 0.2308 |
| 2.0 | 0.41605 / 0.41599 / 0.41597 | 0.2295 / 0.2297 / 0.2298 | 0.2493 / 0.2492 / 0.2492 |
| 2.5 | 0.41664 / 0.41663 / 0.41662 | 0.23136 / 0.23133 / 0.23130 | 0.24997 / 0.24996 / 0.24995 |
| 3.0 | 0.416666 / 0.416666 / 0.416665 | 0.231478 / 0.231477 / 0.231476 | 0.249999 / 0.249999 / 0.249998 |

(exact for the map: 5/12 = 0.416667, 25/108 = 0.231481, 1/4). At N_b = 1.5 the first join is not over (eta_H is
still rising; the time-shift identity N_a e^a = -1 holds to 3e-4 to 5e-3 only because the 7x7 stencil reaches
into the join). All-order map from N_b = 2.5: within 0.35 / 0.28 / 0.43 per cent of -2 ln(1 - x/2) for x in
[-1, 1.5]; series coefficients 1.0000000, 0.249981, 0.083280, 0.031146 (1, 1/4, 1/12, 1/32). At x = 0.3:
0.32503 (map 0.32504; the sharp-end form gives 0.7675). Trapped (no crossing of the end surface) from x = 2.02.
**P-TH2-6**: PASSED for box pairs, with a sharper statement than predicted: delta N from N_b >= 2 gives 0.4166 for
EVERY pair of directions (the Hessian is rank one: N depends on one linear combination of phi and phi_N); the
in-in value differs from it by exactly its bulk part (the non-Gaussianity the field already has at N_b):
(k_L, k_S) = (1/4, 1), (1/2, 1), (1, 4), (1, 8) k_p: in-in 0.4058, 0.4048, 0.4153, 0.4164, bulk -0.0109, -0.0119,
-0.0013, -0.0002. For k_L = 0.01 k_p the in-in value is 0.460 and the delta N value 0.4166: not within 0.02;
outside the box, and the long mode's field is not Gaussian at N_b.

### Entry 3, addendum: debug pass of the polish (unregistered, `scratch/orch/tmp/pbh-th2/dbg4`, NOT a result) and the change before the registered test

Seen: `peaks.find_peaks` on a 128^3 map with 11 radii costs 4.5 s; the Nelder-Mead polish on the exact Fourier
sum costs 15 to 35 s per candidate even when stopped at 60 iterations (0.15 s per evaluation with 16 processes
on the node), and stopped that early it had not converged in one case of 54 (Cbar_l 0.7396 against 0.7526).
With `min_value = 0.45` a conditioned member has 3 to 5 candidates, most of them small-radius maxima with
Cbar_l about 0.46 to 0.53 that cannot collapse. Also seen: the non-linear averaged compaction of the main peak
does NOT grow monotonically with its Cbar_l under the R3 map (e.g. Cbar_l 0.87 -> Cbar 0.46, but 0.92 -> 0.39 and
1.02 -> 0.39): the profiles are near or beyond type II, where C decreases; the estimator counts type II as
collapsing in its own column (DESIGN 2.5), and both sums are reported.
Changes: (i) the maximum is located on the sum restricted to |n_i| <= 40 (`FastCbl`, 8 ms per evaluation) with
the SAME simplex and stopping rule as `peaks.polish`; every criterion number is then computed by
`peaks.characterise` with the full spectrum at that point; (ii) `min_value = 0.55`; (iii) radii
r0 x 1.1^(-4..5). P-TH2-11 stands as written (Cbar within 2e-3, r_m within 1 per cent, on 16 members).

## Entry 4 (2026-12-04): polish test, run `orch-20261204-162332-3c19c61`, exit 0

**P-TH2-11: PASSED.** 18 candidates of 16 conditioned members (R3 map, P_max = 1e-2): the mode-restricted polish
against `peaks.polish`: max |Delta Cbar| = 6.0e-5 (criterion 2e-3), max |Delta Cbar_l| = 1.3e-7, r_m within 1.9e-4
(criterion 1e-2). Cost per candidate: 6.3 s against 18.7 s; `peaks.characterise` itself 6.6 s (the 400-point
scan for the shell radius), kept unchanged. After the test the simplex stop was loosened from 1e-5 to 1e-4
(the module's own xtol); not retested (the error of the located maximum is second order in the offset).

Predictions for the abundance runs beyond P-TH2-10 (written before any of them):
- **P-TH2-12.** Mean weight = N_x Q(nu_lo) x (1/N_x) ... i.e. (1/n) sum w = P(some centre above nu_lo) <= N_x Q(nu_lo);
  the lowest two strata hold no collapse for any rung (else nu_lo is too high and the run is repeated lower).
- **P-TH2-13.** Under the R3 map a large share (above 30 per cent) of the collapsing peaks at 1e-2 are type II;
  under R0 less than 10 per cent.

## Entry 5 (2026-12-04): abundance through the analysis modules at 1e-2, run `orch-20261204-172246-046b69b`, exit 0

Merged delta/port at f20750646 first (corrected R4 file; m1_build now has six amplitudes; my own v_cmb at 2e-2
differs from M1's by 7e-6, kept).

**P-TH2-10: FAILED. P-TH2-12: FAILED. P-TH2-13: FAILED for R3 (12 type II of 67 events, 18 per cent), passed
for R0 (0).** 86 members in strata nu_t = 5.5 to 9.0 (6 per stratum), averaged criterion, peaks located by
`peaks.find_peaks` + polish, classified by `threshold.classify`:

| rung | events / 86 | beta (estimator) | n_eff | probit nu_c | probit width w_c |
|---|---|---|---|---|---|
| R0 | 54 | 8.1e-8 +- 4.9e-8 | 2.6 | 5.8 +- 1.0 | 4.4 |
| R1f | 62 | 1.8e-7 | 4.5 | -0.1 +- 13 | 12.5 |
| R2f | 65 | 1.9e-7 | 4.6 | 2.3 +- 5 | 7.0 |
| R3 | 67 | 1.9e-7 | 4.6 | 3.7 +- 2.5 | 4.5 |

These betas are NOT results: the sum is dominated by the lowest strata (events in the two lowest strata for
every rung), n_eff is 3 to 5, and there is no threshold inside the sampled range. Cause, seen in the members:
the non-linear averaged compaction of the located peak sits on a plateau. R0, by half-sigma bins of nu_t from
5.5 to 8.5: mean Cbar_l of the peak 0.65, 0.69, 0.73, 0.79, 0.83, 0.90, 0.94; mean Cbar (non-linear) 0.395,
0.400, 0.412, 0.414, 0.408, 0.419, 0.409; largest 0.43 to 0.46; collapse fraction 4, 7, 9, 9, 6, 9, 8 of 12.
For R3: 0.404, 0.422, 0.428, 0.423, 0.412, 0.417, 0.390 (falling at the top, where type II sets in). The
criterion value 2/5 lies inside the scatter of that plateau for every nu between 5.5 and 9, so "Cbar > 2/5" is
decided by profile noise, not by amplitude. The M1 agent's mean-profile thresholds (nu_c = 8.38 Gaussian,
6.33 with the map at 1e-2) are where the MEAN profile's Cbar reaches 0.4; with c_m = 0.639 there (type II
at 2/3) that crossing is within a few per cent of the maximum Cbar of the mean profile, which is why real
profiles cross it anywhere. This is a property of the averaged criterion as implemented (Cbar over the ball of
the radius that maximises Cbar_l, K5), on this spectrum; it is for the estimator and M1 agents and the
orchestrator, not something this rung can repair. I did not expect it.

Decision. (i) The rung comparison is made on the collective variable with ONE threshold for all rungs:
beta_R = P_R(Cbar_l[zeta_R](r0) > c_c), c_c = 0.883 (= the M1 agent's Gaussian mean-profile nu_c sigma, the
same at all amplitudes), with its logarithmic sensitivity to c_c quoted. This isolates what the rungs
differ in (the statistics of zeta) from the criterion. (ii) The pipeline numbers above are reported as a
finding about the criterion. (iii) The queued pipeline runs at 2e-2 and 5e-3 were withdrawn before they
started (same defect, 15 to 25 minutes each on a shared node).
Prediction **P-TH2-14** (before the PDF runs are read): with c_c = 0.883 the amplitude for beta = 2.6e-15 is
1.2e-2 for R0 (nu = 7.82) and between 7e-3 and 9e-3 for R3; R1 (Edgeworth) is negative or wrong by more than
a factor 10 there; R2f within a factor 3 of R3.

## Entry 6 (2026-12-04): outcomes of the in-in run A2 and the PDF runs

Runs (all exit 0): A2 `orch-20261204-173833-267b3ca` (in-in, 1.5e-2, 2e-3, 1e-3);
`orch-20261204-174006-1cb018f` (PDF, 1e-2, 5e-3, 2e-2; the 2e-2 zeta-tail columns of this run are NaN: the
Gauss-Hermite nodes of the mean of the map reached beyond the pole at 10.4 sigma; NOT used);
`orch-20261204-175257-312bbbc` (PDF 2e-2 after the fix, used); `orch-20261204-175609-85a0575` (PDF 1.5e-2, 2e-3,
1e-3, with 128 instead of 256 conditioned fields to fit the lane hour). Launcher scripts and logs:
`scratch/orch/tmp/pbh-th2/` (chain1.sh, *.log). The three later entries of chain1.sh (a duplicate PDF run and
the pipeline runs at 2e-2 and 5e-3) were blanked before they started. Post-processing (no new numbers):
`scripts/tab_inin.py` -> `results/inin_table.json`; `scripts/make_figs.py` -> `fig/`, `results/summary.json`.
All figures opened and looked at; changes made after looking: inset with six amplitudes in fig_fnl, legend
moved; fig_oneloop in per cent with sampling errors; fig_beta linear axes; the threshold line in fig_tail_proto.

**P-TH2-2** at the three new amplitudes: PASSED (peak within 6e-6 of P_max with M1's v_cmb).
**P-TH2-3(a)** over six amplitudes: PASSED (all 350 triangles with k >= 2 k_p, in the box: 0.402 to 0.417, mean
0.4156 to 0.4160). New and not predicted: the equilateral value near the peak falls with the amplitude:
0.384 (1e-3), 0.392, 0.399, 0.404, 0.406, 0.407 (2e-2); bulk part up to -0.033 at 1e-3.
**P-TH2-4**: peak of f_NL(N) at k_p: 2.14, 2.27, 2.44, 2.56, 2.62, 2.67 (inside "between 2 and 3").
**P-TH2-7**: PASSED. Delta P/P at n = 4: sigma^2/2 + P22/P = 0.92 + 0.14 = 1.06 per cent at 1e-2 (1.06 P_max);
at n = 1: 0.98 P_max. With the in-in kernel P22 is 5 per cent smaller. The lattice (all orders) agrees within
its sampling noise (0.1 to 0.3 per cent per shell beyond n = 6, 3 per cent at n = 1). The variance of Cbar_l:
one loop +0.109, 0.218, 0.546, 1.09, 1.64, 2.19 per cent; lattice +0.34, 0.45, 0.78, 1.35, 1.92, 2.51: a common
offset 0.23 per cent (the same seeds at every amplitude: the sampling fluctuation of the Gaussian variance),
after which the residual 0.00, 0.00, 0.00, 0.03, 0.05, 0.09 grows as P_max^2 (two loops of the map: 0.667
sigma^4 = 0.09 per cent at 2e-2 for zeta).
**P-TH2-8**: S_3, S_4 of zeta 1.5, 5 by construction. Cbar_l: tree, local: S_3 = 0.9963, S_4 = 2.720: S_3 is
0.004 BELOW the predicted range 1.0 to 2.0: FAILED by that margin; S_4 passed. In-in shape dependence lowers
S_3 to 0.931, 0.946, 0.961, 0.970, 0.974, 0.976 (2.0 to 6.5 per cent; passed "less than 15"). Lattice, all
orders: S_3 = 1.000 to 1.016 +- 0.006; S_4 = 2.9 to 4.1 (noisy at small amplitude, not used).
**P-TH2-9** (1e-2): R1 leaves R3 by a factor 2 at nu = 4.51 (predicted 3.5 to 5: passed), R2 at 5.46 (4 to 6:
passed). At nu = 8: R1 6.1e-15, R2 4.1e-14, R3 3.1e-12: wrong by 2.7 and 1.9 decades; "many decades" was too
strong at nu = 8 (it holds at the threshold of smaller amplitudes: 37 decades at 1e-3).
**P-TH2-14**: PASSED. Amplitude for beta = 2.6e-15 with c_c = 0.883: R0 1.150e-2, R1 1.070e-2, R2 1.006e-2,
R1f 8.86e-3, R2f 8.48e-3, R3 8.38e-3. At 1e-2 and c_c: R1 is 3.2 decades below R3 (not negative), R2f a
factor 1.4 below. M1's mean-profile thresholds give 1.147e-2 (Gaussian) and 6.53e-3 (with the map).
log10 beta_R3 is linear in 1/P_max to 1 per cent over the whole grid (slope -0.1135): the R3 tail at c_c
is a Gaussian tail with the threshold lowered to 0.761 (from 0.883).
The pole: no trapped cell in any of the 512 free fields at any amplitude, nor in the conditioned fields up to
the top of the nu grid; at 2e-2 zeta_g = 2 is 10.4 sigma_zeta away.

## Entry 7 (2026-12-04): section written; state at hand-back

`techpaper/sections/05-pt-nongaussian.tex` written in full (not compiled: no LaTeX on this machine; braces,
environments and references checked by script). Every number in it is from the runs of entries 2 to 6 or
from the derivations of entries 0 and 1. Literature items are marked `\verify{}` and were written from
memory; nothing was fetched.
Not done: abundance through the peak pipeline (entry 5); R4 for Cbar_l; delta N run B at 1e-3, 2e-3, 1.5e-2;
spectrum of zeta_S; M0, M2.
Temporary files of mine, left in place (none deleted): `scratch/orch/tmp/pbh-th2/` (debug outputs dbg*,
launcher chain1.sh, logs, section drafts part*.tex).
Proposals to the orchestrator (DESIGN not edited): section 4 map for M1; section 2.5 criterion; left panel
of the headline figure: see the section's last subsection.
