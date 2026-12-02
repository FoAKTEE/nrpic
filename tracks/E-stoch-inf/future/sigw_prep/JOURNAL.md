# future/sigw_prep: journal (predictions before runs, outcomes after; failures kept)

Helper of E-stoch-inf, batch 67 (2026-12-02). Decision 0077 item 1(ii) and the first half of (iv); scope text
`../plan/sigw/SPEC.md`. Labels: [VERIFIED] read at the locator or computed in a named run; [BACKGROUND];
[JUDGEMENT]; [TO VERIFY]. Sources read as text through `python3 -I` readers in `kb-data/raw/arxiv/`:
2604.03628v2 `main.tex` (cited P:L<n>), 2410.23942v3 `main.tex` (USR lattice I = Caravano:2024moy, the paper whose
models P reuses, P:L359; cited U:L<n>), 1811.11158 `USR_draft_181211.tex` (cited B:L<n>).

## Entry 1 (2026-12-02 10:20 PST): derivation of the reconstruction, before any code

### 1.1 What the sources fix [VERIFIED at the lines]

- P:L351, U:L136-143: eps = -Hdot/H^2 = -dlnH/dN; eta_H = -Hddot/(2 H Hdot) = eps - (1/2) dln eps/dN (Planck units,
  reduced Planck mass 1, as both papers).
- Template, U:L148-156 (P:L351 "piecewise-constant profile with smooth interpolations", the procedure of U, P:L354):
  eta(N) = (1/2)[-eta_II + eta_II tanh((N - N_in)/dN_j)] + (1/2)[eta_II + eta_III + (eta_III - eta_II) tanh((N - N_end)/dN_j)],
  eta_I = 0 (U:L158), N_in = 0 (U:L159). JOIN WIDTH dN_j = 0.5 (U:L178: "We arbitrarily fix delta N = 0.5"). The
  SPEC said the width is not printed: it is not printed in P, but it is in U, which is in the corpus (raw store since
  2026-11-15; the SPEC's "neither is in the corpus" is wrong for U = 2410.23942; 2506.11797 is InflationEasy
  = Caravano:2025klk by P's own bibliography, not Caravano:2025diq).
- Table rows (P:L398-429 = U:L196-217 for the mild cases): Case I eta_II = 3.5, eta_III = -0.5, Delta N = 2.6 + 0.29
  log10 P_max; large NG ("USR-CR-SR") 8, -5, Delta N = 0.86 + 0.088 log10 P_max, CR phase one e-fold (P:L391), then
  a fourth stage eta_IV ~ 0 (P:L445). Delta N = N_end - N_in (P:L353).
- Reconstruction, U:L246-257: V(N) = V(N_CMB) exp{-2 int eps(3 - eta)/(3 - eps) dN}, phi(N) = phi(N_CMB) -+ int sqrt(2
  eps) dN with the minus sign (field decreasing, U:L257). Anchor U:L260-264: phi(N_CMB) = 3.5, dphi/dN(N_CMB) = -0.11,
  V(N_CMB) = 3.2e-9, from P_zeta = 2.1e-9 at large scales. N_in - N_CMB is NOT printed.
- Spectrum, U:L312-337: Mukhanov-Sasaki with Bunch-Davies data deep inside, P = k^3 |u/z|^2/(2 pi^2) late; k_ref =
  a(N_in) H(N_in) (U:L358, P:L385).
- Box (U:L475-480): 512^3, 0.22 k_ref <= k <= 45 k_ref, start N = -2, end about N = 5. (2506.11797 is being read
  by kb; its post supersedes nothing here unless it prints other numbers for P's runs.)
- Slopes stated: U:L183, modes leaving during USR follow k^{2(3 - eta_II)}, after it k^{2 eta_III}: both k^-1 for
  Case I (Wands dual, a single smooth peak, a broken power law, U:L182). For the large-NG row eta_II = 8 = 3 -
  eta_III, so both slopes are k^-10, and stage IV gives "the beginning of a plateau in the UV" (P:L526). Infrared:
  neither P nor U states a slope; B:L111 bounds the steepest growth at n_s - 1 = 4 (k^4).

### 1.2 Derivation (exact Hamilton-Jacobi relations)

With eta(N) given, the definitions give two exact first-order equations,

    dln eps/dN = 2 (eps - eta),        dln H/dN = -eps.                                  (1)

The field speed is eps = phi_N^2/2, phi_N = -sqrt(2 eps) (U:L257). The Friedmann constraint H^2 = V/(3 - eps)
(U:L291) gives V = H^2 (3 - eps), so

    dln V/dN = -2 eps - eps_N/(3 - eps) = -2 eps (3 - eta)/(3 - eps)                       (2)

(U:L248 reproduced), and V_phi = V_N/phi_N = sqrt(2 eps) (3 - eta) H^2. Check that the trajectory solves the
Klein-Gordon equation in e-folds, phi_NN + (3 - eps)(phi_N + V_phi/V) = 0 (U:L283): phi_NN = -eps_N/sqrt(2 eps) =
-sqrt(2 eps)(eps - eta), and (3 - eps)(phi_N + V_phi/V) = sqrt(2 eps)(-(3 - eps) + 3 - eta) = sqrt(2 eps)(eps - eta):
the sum vanishes identically. So V(phi), read along the trajectory, reproduces eta(N) exactly with the initial data
(phi, phi_N) of the trajectory; the only approximations of a code are the table and its interpolant. Also, from the
state, eta = 3 + V_phi/(H phi_N) (U:L295-296 rearranged), which a homogeneous run gives without differencing:
in code units eta = 3 + V'_code/(H Pi) (sign: Pi > 0 after the flip below, V'_code < 0 while eta < 3).

Generalised template (n phases, eta_1 = 0, joins at N_j, one width):

    eta(N) = sum_j (eta_{j+1} - eta_j)/2 [1 + tanh((N - N_j)/dN_j)].                     (3)

For two joins it equals U's form identically (expanding both gives eta_III/2 + (eta_II/2) tanh_in + ((eta_III -
eta_II)/2) tanh_end). Large NG: joins at 0 (0 -> 8), Delta N (8 -> -5), Delta N + 1 (-5 -> 0).

### 1.3 Normalisation and what fixes it

- The trajectory in N depends on eta(N) and on ONE initial value of eps; V -> c V (H^2 -> c H^2) leaves phi(N), eps(N)
  unchanged and multiplies P_R by c. The anchor of U fixes eps_CMB = 0.11^2/2 = 6.05e-3, V_CMB = 3.2e-9, phi_CMB = 3.5
  (H_CMB^2/(8 pi^2 eps_CMB) = 2.24e-9 with these two-digit numbers, against the 2.1e-9 quoted). What is left free
  is D = N_in - N_CMB: eps grows in stage I as eps_CMB/(1 - 2 eps_CMB (N - N_CMB)) (eta = 0 exactly far from the
  joins), H^2 falls by the same factor, so the slow-roll power at N_in is P_CMB (1 - 2 eps_CMB D)^2.
- D is fixed by the TREE-LEVEL PEAK: P_max(D) = 1e-3 at Delta N(1e-3) of the table's row (Case I 1.73 e-folds, large
  NG 0.596 e-folds). One fitted number per model. The slope dDelta N/dlog10 P_max (0.29, 0.088) and the peak at the
  other amplitudes of the row are then predictions, not fits.
- Units of the code (as sf_inflation.code_case and f11/paperA.py): G = c = 1, time unit 1/H* with H* = H(N*), a(N*)
  = 1, start N* = -2 (U:L480); phi_code = -phi/sqrt(8 pi) (FLIPPED, so that Pi > 0 as in every tested deck),
  Pi_code = sqrt(2 eps)(H/H*)/sqrt(8 pi), V_code = V/(8 pi H*^2) = (H/H*)^2 (3 - eps)/(8 pi), dV_code/dphi_code =
  -sqrt(2 eps)(3 - eta)(H/H*)^2/sqrt(8 pi); k in units of a* H*: k_ref,code = e^{-N*} H(N_in)/H*. Box L_code =
  2 pi/(0.22 k_ref,code), the IR end of U:L478 at every mesh (so the 256^3 band |n| <= 127 reaches 28 k_ref, half of
  U's 45 [JUDGEMENT]). The dimensionless amplitude H*^2/eps enters only through the mode file (R_k H*^{3/2}).
- Table (decision 0075 item 5): V_code - V0 with V0 = V_code(N*) = (3 - eps*)/(8 pi) given as `v_offset`; the
  difference formed from expm1 of the integrated ln V, not by subtracting two rounded numbers.

### 1.4 Predictions (before any code)

- P1 (exactness): the Klein-Gordon background integrated in the EXACT reconstructed V(phi) (interpolated along the
  dense trajectory, no table) returns eta(N) to 1e-7 or better. Refuted above 1e-5.
- P2 (table): with a node spacing that puts at least 20 nodes across the field range of the sharpest join (the end
  of USR, where the field moves sqrt(2 eps) ~ 3e-4 Planck per e-fold for Case I), the background integrated in the
  cubic-Hermite table returns eta(N) within 1e-3 everywhere, the largest deviation at the end-of-USR join. Refuted
  above 1e-2.
- P3 (normalisation): D exists in (10, 70) e-folds for Case I (estimate 28 from P_max ~ P_CMB (1 - 2 eps D)^2 e^{2(2
  eta_II - 3) Delta N}); for large NG also inside (5, 80). Refuted if none in (5, 80); then V_CMB is rescaled instead
  and said so.
- P4 (slope of the row, the real check): with D fixed at 1e-3, the measured dDelta N/dlog10 P_max over 1e-4 ... 1e-1
  equals 0.29 (Case I) and 0.088 (large NG) within 5 per cent; the growth law e^{2(2 eta_II - 3) Delta N} gives
  0.288 and 0.0886. Equivalently the peak at the row's Delta N for 1e-4, 1e-2, 1e-1 is within a factor 1.6 of the
  amplitude. Refuted if any slope is off by more than 10 per cent or a peak by more than a factor 2.
- P5 (slopes): Case I ultraviolet log-slope -1.0 +- 0.15 over a decade above the peak; large NG -10 +- 1.5 just above
  the peak, then a plateau (|slope| < 0.3) for modes leaving in stage IV; infrared: a dip, then a steepest log-slope
  between 3 and 4 (at most the 4 of B:L111). Refuted: Case I UV outside [-1.3, -0.7]; an IR slope above 4.2.
- P6 (table spacing): halving the node spacing moves the peak by less than 1e-4 (relative). Refuted above 1e-3.
- P7 (join width, not in P): halving and doubling dN_j at fixed Delta N and D moves the peak by less than a factor 2
  each way. Refuted above a factor 3.

## Entry 2 (2026-12-02 10:35 PST): a change of the normalisation before the registered run; predictions for the code runs

- A debugging pass of `scripts/reconstruct.py` (Case I only, unregistered, `scratch/E-stoch-inf/tmp/sigw_smoke/`;
  NOT a result, nothing below quotes it as one) found no root of P_max(D) = 1e-3 in [0.5, 80]: the peak at the row's
  Delta N rises as D falls and turns over at D ~ 2, about one per cent below 1e-3. P3 as written is judged on the
  registered run. Reading [JUDGEMENT]: U's anchor values are the initial data of its lattice, which starts at N = -2
  (U:L480, "the background inflaton value and its velocity are initialized to the homogeneous solution before the USR
  phase", U:L455); so I put the anchor at N_CMB = N* = -2 (D = 2) and rescale V by the per-cent factor that puts the
  tree-level peak at exactly 1e-3. The deck's phi0, pi0 are then the published anchor (3.5, -0.11) in code units.
  The large-NG model (no anchor printed, kb post 20261202T181517Z item 2) takes the same anchor and rule.
- The kb post (origin/kb/main tracks/kb/outbox/20261202T181517Z) arrived at 10:15: joins dN = 0.5 for both joins of
  the mild models (U:L178, as adopted in entry 1), the large-NG widths NOT printed; box 512^3, 0.22-45 k_ref, N = -2
  to 5; delta N to a fixed phi_ref on the SR branch from (phi, phi') at N = 5; all modes up to the cube corner in
  the initial state, no window. Nothing in it changes entry 1.
- P7 is re-stated more usefully for the large-NG model, where the width is not printed: the peak at w = 0.25 and 1.0
  is reported with the factor, and P7's "factor 2" judged as written.

Predictions for the processor runs (32^3, release `.work/build_cpu_v12`, Courant 0.25, before they run):
- B1 (homogeneous runs, noise_mode_scale = 0): eta = 3 + V'(phi)/(H Pi) from the run's box means (sf.hst) follows the
  input eta(N) within 1e-3 outside the joins and within 1e-2 at the end-of-USR join (RK4 at dt ~ 0.03 e-folds across a
  join of width 0.5). Refuted above 3e-2 anywhere.
- B2 (same deck, release against `scratch/core/exe/core_defects/athena_cpu`): with V - V0 tabulated the release's
  rounding of V' is eps |V - V0|/h ~ 1e-18/7e-6 ~ 1e-13, so <Pi> agrees to 1e-8 relative or better (USR lowers Pi
  by 1e-3 to 1e-4, raising the relative size). Refuted above 1e-5.
- Q1 (sign pairs, first order against the realisation's own linear field, `read_pairs.py`): paired ratio within 3e-2
  of 1 for |n| <= 4 (kh <= 0.79) at every dump after t = 0, both models and both forms; within 0.15 for |n|^2 <=
  nmax2/4; the top shells (kh up to 2.9) not predicted (sixth-order stencil error of k^2 is per cent there and the
  spectrum is steep, k^4 to k^-10). Refuted: |n| <= 4 off by more than 5e-2.
- Q2 (constraints): <|H|/[H]> and <|M|/[M]> stay below 5e-2 in every member, no guard stop. Refuted: a ratio above 0.1
  or a stop.
- Q3 (even TT part): finite at every dump; above the TT power of the odd part (first order has no TT part but the
  stencil leak) by a factor 10 on the lower half of the shells at the last dump. Its size is not judged (no
  reference yet).

## Entry 3 (2026-12-02 10:55 PST): the first reconstruction run, a failure and two corrections; predictions for the large-NG row

- Run E-20261202-183137-1aae4b0 (registered, 4 cores) completed Case I in full (results.json, tables, mode files 32,
  64, 256; figures not written) and then FAILED on the large-NG row (closed as failed): the scan of the anchor
  distance D integrated the large-NG background to N = 14, and for large D epsilon reaches 1 in stage IV (eta_IV = 0
  lets eps grow as eps^2); the integrator stopped with "step size less than spacing". Fixed: the background stops at
  eps = 1/2 and a scan point that cannot freeze its modes counts as missing.
- A bug found on reading the code after that run: the mode files were computed in the background with the PRINTED
  V_CMB, not the rescaled one (factor 1.005931 for Case I), so the Case I mode files of that run carry P_max =
  0.9941e-3, not 1e-3 (R scales as the square root of the factor exactly; the background in code units does not
  change, V_code = V/(8 pi H*^2) is invariant). The Case I processor members already started (run
  E-20261202-184742-b4e0032) use those files; for them the normalisation is 0.9941e-3, which no test of entry 2
  depends on. Fixed (w_modes takes v_cmb); the second run rewrites every mode file.
- A debug check (unregistered, not a result): the large-NG row with joins of width 0.5 and the anchor at N* gives a
  peak near 4e-6 at the row's Delta N(1e-3) = 0.596, about 2.4 decades below 1e-3. With eta_II = 8 for 0.6 e-folds, a
  join of width 0.5 never lets eta reach 8; P:L442 says these transitions are "very sharp", and the row's slope 0.088
  is the instantaneous growth law ln 10/(2(2 eta_II - 3)) = 0.0886. So for the large-NG row the width, not D, is the
  unknown: I fit ONE width w for all three joins so that the peak at Delta N(1e-3) is 1e-3 with the anchor at N* and
  V_CMB as printed, and the other amplitudes of the row test it.
- Predictions (large-NG row, before the second run): w_fit in (0.05, 0.25); the row's slope from the peaks at
  1e-4 ... 1e-1 within 10 per cent of 0.088; halving and doubling w move the peak by more than a factor 10 (sharp
  joins dominate the growth). Refuted: no w in [0.02, 0.5], or a slope off by more than 20 per cent.
- The second run (both rows, same script, Case I recomputed with the corrected mode files) supersedes the Case I
  numbers of the first; where the two agree to the digits given, the first is not quoted.

## Entry 4 (2026-12-02 11:30 PST): outcomes of the reconstruction (run E-20261202-185017-0407700) and of the Case I members

Reconstruction, both rows at P_tree^max = 1e-3 (run E-20261202-185017-0407700, `results/reconstruct.json`, figures
`fig/fig_spectra.png`, `fig/fig_background.png`, `fig/fig_row_potential.png`, looked at). The Case I numbers equal those
of the failed first run E-20261202-183137-1aae4b0 to every digit printed; the first run is not quoted.

| Prediction | Measured | Verdict |
|---|---|---|
| P1 exact V(phi) returns eta(N) to 1e-7 | max |d eta| 1.8e-11 (Case I), 6.5e-11 (large NG) | HOLDS |
| P2 table (20 nodes per narrowest join) within 1e-3 | 7.4e-7 at N = 1.80 (Case I, end-of-USR join; h = 6.76e-6, 8496 nodes); 7.0e-5 at N = 0.61 (large NG, h = 1.25e-5, 16004 nodes); 2h gives 5.9e-6 and 5.3e-4 | HOLDS |
| P3 a D in (10, 70) gives the peak 1e-3 with U's anchor | no root in [0.5, 80] for Case I: log10(P_max/1e-3) = -0.084 at D = 0.5, -0.0026 at D = 2 (largest), -0.22 at D = 20, -2.9 at D = 80 | FAILS as written. Taken (entry 2): D = 2 and V_CMB x 1.005931 (Case I); large NG: V_CMB as printed, width fitted |
| P4 row slope within 5 % (Case I 0.29, large NG 0.088) | Case I: fitted 0.2895, intercept 2.598 (row 2.6, 0.29; growth law 0.2878); peaks at the row's Delta N for 1e-4 ... 1: within 0.0037, 0, 0.0027, 0.0083, 0.015 dex. Large NG (width fitted at 1e-3 only): 0.0877, intercept 0.859 (row 0.86, 0.088; growth law 0.0886); within 0.0018 ... 0.017 dex | HOLDS for both |
| P5 Case I UV slope -1.0 +- 0.15 | mean -0.996 over 2-20 k_peak | HOLDS |
| P5 large NG -10 +- 1.5 just above the peak, then a plateau | mean -11.1 over 1.5-4 k_peak; slope -0.03 above 60 k_ref (P(100)/P(40) = 0.987) | HOLDS |
| P5 IR: steepest log-slope after the dip between 3 and 4, at most 4.2 | 4.37 at 0.21 k_ref (Case I), 4.44 at 0.28 k_ref (large NG), both at about 3 k_dip, the low end of the window measured | FAILS as written (above 4.2; B:L111 bounds 4 "once transients have died down"; whether 3 k_dip is still a transient is not tested) |
| P6 halving h moves the peak < 1e-4 | 1.2e-7 (Case I), 2.9e-7 (large NG); table vs model at the same time 8.8e-8, 2e-7 | HOLDS |
| P7 halving/doubling the width moves the peak < x2 | Case I: w = 0.25 gives x 5.18, w = 1.0 gives / 8.3 (peak moves to 22 k_ref); large NG (w = 0.207): w/2 x 8.8, 2w / 60 | FAILS (strongly). The width is not a detail: the row's Delta N fixes the peak only together with the width |
| entry 3, large NG: w_fit in (0.05, 0.25); slope within 10 %; > x10 each way | w = 0.2069; slope 0.0877; x 8.8 and / 60 | first two HOLD; the last FAILS for halving (8.8 < 10) |

Further numbers (same run): Case I peak at 4.252 k_ref, large NG at 4.187 k_ref; code units of both decks: H* =
3.279e-5 (Case I) and 3.269e-5 (large NG) Planck, eps* = 6.05e-3, k_ref = 7.311 and 7.304 a*H*, L = 3.906 and 3.910,
tlim = t(N = 5) = 7.067 and 7.131, V0 = 0.119125 (both). An anchor 40 e-folds before N_in (V rescaled to the same
peak) changes the Case I spectrum by at most 1.4 per cent inside the 256^3 band (0.22-28 k_ref; 19 per cent near the
dip at 0.07 k_ref, outside every box) but the large-NG spectrum by up to 42 per cent inside the band: for that row
the anchor distance is a second free choice that matters (stage IV has eps of order 1e-2, not small).

Correction of entry 3: the first run's Case I mode files carried R scaled by c^(3/4) (H* of the rescaled background,
R of the printed one), so P_max = 0.9941e-3 x 1.005931^(3/2) = 1.0030e-3, not 0.9941e-3; the new files are smaller
in R by c^(-1/4) = 0.99852 (checked file against file). The Case I processor members (run E-20261202-184742-b4e0032)
used the old files; no test below depends on the 0.3 per cent.

Case I members at 32^3 (run E-20261202-184742-b4e0032, release v12 and core_defects, 9-10 min each), read by run
E-20261202-191809-5d19000 (`fig_pairs.png`, `fig_constraints.png`, `fig_bg_runs.png`, looked at):

| Prediction | Measured | Verdict |
|---|---|---|
| B1 eta from the homogeneous run within 1e-3 (1e-2 at the end-of-USR join) | max |d eta| 1.74e-5 at N = 1.81 (release and repaired build alike) | HOLDS |
| B2 release against repaired table build: <Pi> within 1e-8 relative | 3.8e-11 relative in <Pi>, 8.0e-13 in <phi> over 233 records | HOLDS |
| Q1 paired ratio within 3e-2 for |n| <= 4, 0.15 for |n|^2 <= 56 | F6: within 4.0e-3 on |n|^2 <= 56 at every dump after t = 0 (t = 0: 1.4e-12); kicked: within 1.5e-3 | HOLDS |
| Q1 top shells (not predicted) | F6: the paired ratio rises to 4.98 at k ~ 22 (code units), just above the slice window at 19.3, where W0 ~ 1e-2 and the slice momentum is W0' R; kicked: within 5.4e-2 on every shell | recorded |
| Q2 constraints below 5e-2 | <|H|/[H]> <= 5.1e-7 (F6), 4.6e-9 (kicked); <|M|/[M]> peaks at 0.351 (F6) and 0.040 (kicked) at t ~ 3.8 (N ~ 1.8, the end-of-USR join), then falls to 2e-3 and 4e-3 | FAILS as written for F6 (momentum ratio 0.35); holds for the kicked twin. Not diagnosed: [M] contains the field-momentum term, which is smallest at the end of USR |
| Q3 even TT above 10 x odd TT on the lower half of shells | judged in the final reading (entry 5); the first summary compared maxima over all shells, a different statistic | - |

## Entry 5 (2026-12-02 11:55 PST): outcomes of the large-NG members and of Q3; an unpredicted offset; prediction for a half-amplitude pair

Large-NG members at 32^3 (run E-20261202-192634-7ccfca8, release v12 and core_defects, 9:52 wall each), read together
with the Case I members by run E-20261202-194634-8c4bd46 (`fig_pairs.png`, `fig_constraints.png`, `fig_bg_runs.png`,
looked at). Dumps at N - N_in = -2, -0.207, 1.544, 3.310, 5.000.

| Prediction | Measured | Verdict |
|---|---|---|
| B1 eta within 1e-3 outside the joins, 1e-2 at the end-of-USR join | max |d eta| 1.18e-3 at N = 0.578 (the end-of-USR join; a second bump of 1.1e-3 at the stage III/IV join N = 1.6), release and repaired build alike; below 1e-4 outside N in [0, 2.2] | HOLDS |
| B2 release against repaired build within 1e-8 | 2.3e-11 relative in <Pi>, 9.4e-13 in <phi> over 235 records | HOLDS |
| Q1 paired ratio within 3e-2 for |n| <= 4, 0.15 for |n|^2 <= 56 | F6: |n| <= 4 within 1.09e-2, |n|^2 <= 56 within 1.09e-2; kicked: 2.47e-2 and 2.47e-2 (last two dumps) | HOLDS (kicked: at 0.8 of the bound) |
| Q2 constraints below 5e-2 | <|H|/[H]> <= 5.1e-7 (F6), 1.5e-7 (kicked); <|M|/[M]> peaks at 0.195 (F6, t = 2.5, N = 0.49) and 0.034 (kicked, t = 3.3), then 5e-4 and 1e-3 | FAILS as written for F6 (as for Case I, at the end-of-USR join); holds for the kicked twin |
| Q3 even TT above 10 x odd TT on the lower half of shells (n^2 <= max/4), last dump | large NG: on 1.000 of them (median even/odd 603 F6, 271 kicked). Case I: on 0.417 (F6, median 4.5) and 0.271 (kicked, median 0.34): the odd part's TT leak exceeds the even part above k ~ 8 code units (|n| >= 5) | HOLDS for large NG; FAILS for Case I. Even TT finite at every dump in all four pairs (holds) |

Sizes of the even TT part (recorded, not judged; no reference yet): max over shells of the TT power of gt at the last
dump 1.2e-16 (Case I F6), 1.9e-23 (Case I kicked), 2.2e-14 (large NG F6), 2.0e-13 (large NG kicked); of At 4.5e-26,
3.0e-27, 2.5e-18, 1.5e-17. The F6 slices put the even TT at about 1e-17 already at the second dump (N = -0.2), the
kicked twins about 1e-23: the F6 form carries the sub-horizon modes' second order from the start.

Not predicted, seen in the paired ratios (this run's numbers): for the large-NG row the ratio rises after USR by a
nearly k-independent offset on the low shells: signed mean of (ratio - 1) over |n|^2 <= 56 is 7.6e-4, 2.3e-3,
7.47e-3, 7.47e-3 (F6) and 7.5e-5, 5.9e-3, 1.80e-2, 1.80e-2 (kicked) at the four dumps after t = 0; for Case I it
stays at 2e-4 to 3e-4 in both forms. It grows across the constant-roll stage (eta = -5, N = 0.6 to 1.6) and is
frozen after it. Not diagnosed. The realised eta of the large-NG row with the fitted width 0.207 peaks at 6.9, not 8,
and falls to -4.9, not -5 (`fig_bg_runs.png`, input and run alike): the row's eta_II = 8 is never reached.

Prediction for a half-amplitude pair (before it runs; members `largeNG_{f6,kick}_h_{p,m}`, noise_mode_scale = +-0.5,
the same decks and seed, release v12; the reader scales the linear reference by 0.5):
- H1: if the offset is a nonlinear effect (third-order part of the odd field, or the second-order shift of the box
  means that enter the extraction), it scales as the amplitude squared: at +-0.5 the signed mean over |n|^2 <= 56 at
  the last dump is between 1/5 and 1/3 of the full-amplitude value (1.5e-3 to 2.5e-3 F6; 3.6e-3 to 6.0e-3 kicked).
  Refuted: a ratio full/half below 2 (an amplitude-independent part: a bias of the reader's linear reference or of
  the background coefficients) or above 6.
- H2 [JUDGEMENT, a guess]: the even-part box mean <Pi> departs from the homogeneous member's Pi at the same t by more
  than 3e-3 relative at the last dump in large NG (full amplitude) and by less than 1e-3 in Case I. This says only
  whether the box mean moves with the offset; it names no cause.

## Entry 6 (2026-12-02 12:10 PST): the half-amplitude pairs; a reader mistake found and corrected before judging H1

- Members: run E-20261202-194934-2e3d68e (4 members, +-0.5, release v12, completed, about 10 min each).
- First reading, run E-20261202-195953-8818e1a (completed; its half-amplitude ratios are WRONG and are not quoted):
  it gave paired ratio - 1 = 3.00 to 3.02 on every shell of both half pairs. Cause, checked on the files: the
  lockstep `.modes` of a member already carry `noise_mode_scale` (R and dR of the +0.5 member are 0.5 times those of
  the +1 member on every shell, and the -0.5 member's are -0.5 times; `coord/INTERFACES/multi_field.md`: "factor on all
  mode functions"), so the extra factor 0.5 that entry 5 announced for the reader counted the amplitude twice (the
  linear power came out 1/16 of the full pair's, the odd power 0.249 of it). Entry 5's line "the reader scales the
  linear reference by 0.5" was wrong; the reader now applies no factor (`scripts/read_pairs.py`, docstring of
  `read_pair`). The full-amplitude numbers of that run are the same as those of run E-20261202-194634-8c4bd46.
- The corrected reading is the next registered run; H1 and H2 are judged on it below.

Outcomes, corrected reading run E-20261202-200050-07d2dee (`results/read_pairs.json`, `fig/fig_pairs.png`,
`fig/fig_constraints.png`, `fig/fig_bg_runs.png`, looked at; six pairs, four backgrounds):

| Prediction | Measured | Verdict |
|---|---|---|
| H1 the low-shell offset (signed mean of ratio - 1 over |n|^2 <= 56, last dump) at +-0.5 is 1/5 to 1/3 of the full value | F6: 7.474e-3 full, 2.332e-3 half, full/half 3.21; kicked: 1.798e-2 and 4.708e-3, full/half 3.82 | HOLDS for both (F6 near the edge). Fitting a + b s^2 to the two amplitudes: a = 6.2e-4, b = 6.9e-3 (F6); a = 2.8e-4, b = 1.77e-2 (kicked). The amplitude-independent part a is of the size of Case I's offset (2.7e-4, 2.8e-4) and of F6's offset at the second dump (7.56e-4 at both amplitudes); the rest is nonlinear (amplitude squared) |
| H2 <Pi>_even departs from the homogeneous run by > 3e-3 at the last dump (large NG), < 1e-3 (Case I) | large NG: 3.8e-9 (F6), 1.0e-8 (kicked) at N = 5; but -1.35e-3 and -3.0e-3 at N = 1.54 (after the constant-roll stage), -3.4e-4 and -7.5e-4 at half amplitude (x 1/4); Case I: 2.8e-6, 3.1e-6 | FAILS for large NG (the box mean returns to the homogeneous trajectory by N = 3.3 while the offset stays); holds for Case I |

Measured without a prediction (same run): (a) the odd power of the half pairs is 0.249 (F6) and 0.247 (kicked) of the
full pairs' (median over shells, last dump); (b) the even TT power of gt falls by 16.2 (F6) and 16.5 (kicked) from
full to half amplitude (fourth power: second order), the odd part's TT leak by 4.06 and 4.07 (second power: a leak of
first order); (c) the F6 momentum-constraint ratio <|M|/[M]> peaks at 0.195 at both amplitudes (so the F6 violation
is first order in the amplitude, not a nonlinear effect; which first-order term makes it, the slice's window
momentum on the top shells or another, is not tested), while the kicked twin's peak halves with the amplitude
(0.0335 to 0.0167: second order). Q1-Q3 of entry 2 hold for the half pairs as for the full ones (|n| <= 4 within
3.3e-3 and 6.6e-3; even TT above 10 x odd TT on every lower-half shell).

What the offset is remains undiagnosed: it is nonlinear in the amplitude, grows across the constant-roll stage of the
large-NG row and is absent in Case I. Two readings fit and were not separated by a run that could fail: a third-order
part of the odd field (the row's non-Gaussianity), or the second-order shift of the background during the
constant-roll stage acting on the first-order modes. Core's second-order reference (step iii) or a delta-N reading of
the pair (the map of `future/dn_pairs`) could separate them; neither is run here.

## Entry 7 (2026-12-02 14:20 PST, the lead of E, batch 70): the large-NG table from the published package; prediction

Decision 0080 item 3: the large-NG row is rebuilt from the joins and anchor of the published data package as read by
the knowledge base (origin/kb/main:tracks/kb/lead_b69/PACKAGE.md section 3, run kb-20261202-203720-367fd47): three
tanh joins of width 0.200, Delta N = 0.5978 (third join one e-fold later; the row formula gives 0.596), anchor phi =
3.5, dphi/dN = -0.113137 (eps = 0.0064) 7.000 e-folds before N_in, V(3.5) = 3.17675e-9, no width fit and no rescaling
of V. Code: `scripts/reconstruct.py --package --models largeNG` (EPS_ANCHOR and PKG; nothing else changed: N* = -2,
L from k_min = 0.22, tables h, h/2, 2h, mode files), decks by `scripts/make_decks.py --suffix _pkg` into
`inputs/largeNG_pkg/` and `inputs/sigw_largeNG_pkg_*.athinput` (the decks of entry 4 stay as they are). No 64-cell or
card run (decision 0080 items 3 to 5).
Prediction, before the run: the tree-level peak equals the package's comparison value 0.99484e-3 at 4.2181 k_ref
(`Pot_Scan_Case_I_etaIII=-5/-3_spectrum.txt`) to within 2 per cent in amplitude and 0.5 per cent in k [JUDGEMENT: the
package's template fits its own eta_H to rms 6.4e-4 with levels 8.009 and -5.002 rather than 8 and -5 (about 1 per
cent through the growth over 0.6 e-folds), the widths are 0.2001/0.1997/0.2001 (d ln P/d ln w about -3: 0.6 per
cent), the third join sits at 1.5976 not 1.5978]. Refuted beyond 5 per cent in amplitude or 1 per cent in k; a
failure would say the template or the anchor is not what the package's background holds. Also expected: the table
background follows the model's eta to the accuracy of entry 4 (P2) and the peak in the table background (P6)
within 0.5 per cent of the model's.

## Entry 8 (2026-12-02 15:04 PST, the lead of E, batch 70): outcome of entry 7

Run E-20261202-223859-223a090 (`reconstruct.py OUT --models largeNG --package --workers 2 --meshes 32,64,256`, 22 min,
exit 0; `results/reconstruct_pkg.json`; `fig/pkg/fig_spectra.png` looked at: one peak at 1e-3 near 4.2 k_ref, the IR dip
near 0.09, the UV oscillation, no D = 40 curve (not computed in package mode); the legend's "anchor at N* (D = 2)" is
a stale label of the script, the title gives D = 7.000).
- Tree-level peak 9.9701e-4 at 4.2181 k_ref against the package's 9.9484e-4 at 4.2181 k_ref
  (`Pot_Scan_Case_I_etaIII=-5/-3_spectrum.txt`, comparison value of kb lead_b69): +0.22 per cent in amplitude, 0.00
  per cent in k. Prediction (within 2 per cent and 0.5 per cent) HELD; without any rescaling of V.
- P1: the exact background follows eta(N) to 9.2e-11. P2: the table background deviates in eta by 5.9e-5 (h), 7.4e-6
  (h/2), 4.4e-4 (2h). P6: the peak in the table background 9.9732e-4 at 4.2189 (h), equal to the model's at the same
  late time (9.9732e-4 at 4.2184) to 1e-6: held.
- Row check at the package's Delta N (formula, not the package's join): P_max 0.948e-4, 0.951e-3, 0.963e-2, 0.0978,
  0.992 for the target 1e-4 ... 1 (the row formula is not the package's Delta N; recorded, not judged).
- Code units: L = 3.9164, k_ref = 7.2925, tlim = 7.1474 (N* = -2 to N = 5), eps* = 6.84e-3, H* = 3.1516e-5 Planck.
Committed: `inputs/largeNG_pkg/` (table_largeNG_h.txt 1.3 MB and the mode files n225, n961, n16129, 1.4 MB: above the
1 MB note of the session rules, like the files of entry 4 they replace for the package model; below the hook's 5 MB),
`inputs/sigw_largeNG_pkg_{f6,kick}_n{32,64,256}.athinput`, `inputs/decks_pkg.json`, `results/reconstruct_pkg.json`,
`fig/pkg/`. The decks of entry 4 stay. No 64-cell or card run (decision 0080 items 3-5).
