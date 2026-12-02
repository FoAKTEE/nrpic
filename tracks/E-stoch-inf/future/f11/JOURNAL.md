# Journal of future/f11 (F11: statistics on uniform-field slices against paper A's Langevin equations)

Helper of Track E, batch 59 (2026-12-02). Predictions before each run; outcomes after, failed ones kept.
Paper A = arXiv:2401.08530v2 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`, cited
`A L<line>`); paper B = arXiv:2512.14649v2 (`PRD_v2.tex`, `B L<line>`). Nothing of either is committed.

## Entry 1 (2026-12-02 01:50 PST): the reader tests TA-TE on analytic fields

Disclosure first: `scripts/test_reader.py` was executed twice as a debugging pass before this entry was
written (unregistered, output `scratch/E-stoch-inf/tmp/f11_dbg/`, not cited anywhere): the first crashed (the
check of the exact solver against DOP853 looked for a crossing after the end of the integration; cells of
paper A's tuned background that lose a few per cent of their speed at N_b = 2 reach the slope late), the
second ran. I saw its TA, TB, TC and TD numbers. The predictions for TA and TB(i) below come from the
derivation of COMPARE.md section 3 but are NOT blind; those for the lapse (alpha) with exact and with
finite-difference tangents, for TE and for the exact-solver floor at 160000 steps are blind (code added after
the debugging pass).

Set-up: 16^3 separate-universe (SU) cells on paper A's tuned background in code units from N_b = 2 (t = 0,
H = 1), delta phi = 0.002 Pi_0 g1(x), delta Pi = 0.008 Pi_0 g2(x), zeta_0 = 0.02 g3(x) (g smooth, |n| <= 2,
unit rms); dumps every dt in {0.4, 0.2, 0.1, 0.05} to t = 4.5; slices phi* = phi_b(t*), t* = 1, 2, 3.

Predictions:
- TA (dump cadence): max |dN_reader - dN_exact| <= 1.1 (27/384) dt^4 for dt >= 0.1 (pure USR: phi - phi_inf ~
  e^{-3 H t}, cubic Hermite error phi''''h^4/384 divided by the speed), order between 3.8 and 4.2 from 0.4 to
  0.1; at 0.05 a floor set by the exact solver (expected below 1e-7 with 160000 steps). The 'none' flag equals
  the set of cells whose exact crossing time is after the last dump, exactly. Refuted: error above 1.1x the
  bound, order below 3.5, or a flag mismatch.
- Lapse alpha = phidot_b(T*)/Pi(t_x): with tangents from the field equation (dpi) max relative error <= 1e-3 at
  dt = 0.4 and <= 5e-6 at 0.1; with finite-difference tangents (Catmull-Rom) <= 5e-2 at 0.4 and <= 2e-3 at
  0.1 (central difference of e^{-3t}: relative tangent error (3 dt)^2/6). Refuted: either bound exceeded.
- TB(i) (time-shifted copies, adiabatic): R_zeta from any geodesic dump equals the exact uniform-field dN
  (both mean-subtracted) to rel <= 1e-5, curl fraction <= 1e-5. TB(ii) (independent delta phi, delta Pi, USR):
  the gradient form at a dump is NOT the later uniform-field dN: rel > 0.1 whenever the slice is more than half
  an e-fold after the dump; this is why F11 reads the slice, not the gradient form.
- TC: flags of the four hand-made series equal the expected ones (a none/backward/recross false; b backward;
  c none; d recross), t_x(a) = 2 to 1e-10.
- TD: the SU map from a dump to phi* equals the exact dN to <= 1e-5.
- TE: the scalar part (1/4) Lap^-1 d_i d_j (gt_ij - delta_ij) of an analytic E equals Lap E/3 to <= 1e-12.

## Entry 2 (2026-12-02 01:25 PST): decks, and predictions for the first-order lattice - Langevin difference

Inputs written by `scripts/make_deck.py inputs` (deterministic, no run): table `inputs/paperA_table.txt`
(4001 rows, phi_c a node, so the code's cubic Hermite reproduces the piecewise cubic exactly), mode files
`inputs/modes_pa_{s1,s01}_n{64,256,1024}.txt` (exact USR mode function at N_b = 2 with the background's H
and eps1 = 3.7786e-5 there; a [JUDGEMENT], paper A gives no state before N_b = 0), decks `inputs/pa_s1.athinput`
(sigma = 1, box 2 pi) and `inputs/pa_s01.athinput` (sigma = 0.1, box 20 pi, cfl 0.025 for the same step
0.049 at 32 cells). Background check: crossing of phi_c at N_b = 3.04496 (repro/langevin: 3.045, rk4 with
step 0.001), eps1 = 3.7786e-5, 9.3666e-8, 4.169e-10 at N_b = 2, 3, 4 as the 'tuned' summary of run
E-20261123-021043-d00a314 (3.7786e-5, 9.3664e-8, 4.169e-10); H(t = 0) = 1.

Predictions for `scripts/linear_lw.py` (first order, same modes, window and initial slice on both sides):
- sigma = 1: the long-wavelength part D_k raises the Langevin variance: var_LW/var_lattice - 1 between +0.05
  and +1.0 at every N_b in 3..6 and every box (k^2/a^2 W R acts at injection, k = sigma a H, and USR (eps2 = 6)
  carries it into the growing mode). Refuted: below +0.05, above +1, or negative.
- sigma = 0.1: |var_LW/var_lattice - 1| < 0.01 everywhere (suppression sigma^2 = 0.01 times an O(1) factor).
  Refuted: 0.01 or more.
- Sampling: relative standard deviation of the one-point variance of one box (Gaussian field, these modes) at
  N_b = 6: 32^3 in [2, 6] per cent, 64^3 in [1, 2], 128^3 in [0.3, 1], 256^3 in [0.1, 0.4] (the spectrum rises
  towards the box's highest modes, so the top e-fold of modes dominates). Refuted: outside by more than a
  factor 2.

Outcome of entry 2 (run E-20261202-092017-987f334, `linear_lw.json`, figure `fig_linear_lw.png` looked at;
its left label is clipped, margin widened in the script for the next run):
- sigma = 1: var_LW/var_lattice - 1 = +0.18, +0.28, +0.34 to +0.41, +0.37 to +0.45 at N_b = 3, 4, 5, 6 (32 to
  256 cells). HELD (inside [+0.05, +1.0], positive). Per shell at N_b = 6 the excess is about +0.45 for the
  modes injected first and falls to +0.04 for the last ones (still in the window at the end).
- sigma = 0.1: +0.0015, +0.0023, +0.0027 to +0.0031, +0.0028 to +0.0033. HELD (below 0.01); the ratio of the
  two excesses is 120 to 140, near the sigma^2 = 100 of the argument.
- Sampling floor: REFUTED, by a factor 3 to 75. Relative sd of the one-point variance of ONE box at N_b = 6:
  13.5 % (32^3), 8.6 % (128^3), 7.5 % (256^3); at N_b = 3: 24 %. My reasoning assumed a spectrum rising to the
  box's top modes; in USR every super-Hubble mode grows like 1/sqrt(eps1), so the spectrum over the box's
  band is nearly flat in ln k and the few lowest modes weigh as much per e-fold as the many highest. This is
  the "2.2 per cent for a flat spectrum" case of A-B4 (PLAN.md section 6) for 16 boxes (8.6 %/4).
  Consequence: an UNPAIRED comparison (Langevin paths with their own noise against lattice boxes) cannot see
  the sigma = 0.1 long-wavelength excess (0.3 %) with 16 x 128^3 + 2 x 256^3 boxes (sampling 2.2 % and 5.3 %);
  it sees the sigma = 1 excess (+40 %) at many standard deviations. The comparison must be PAIRED: the Langevin
  equations driven at every cell by the box's own mode amplitudes (COMPARE.md section 5).

## Entry 3 (2026-12-02 01:25 PST): predictions for the processor members at 32^3 (and 64^3)

Members (`inputs/runs32.list`, `inputs/runs64.list`; release core-v0.12 `athena_cpu`, one core each, to
t = 6 = N_b 8, dumps every 0.1 with phi Pi chi K alpha and the conformal metric): P32a (sigma = 1, full
amplitude), P32L (sigma = 1, noise_mode_scale 1e-3: linear), P32b (sigma = 0.1, full); P64a, P64b the same at
64^3 (nmax2 = 256). Disk: 61 dumps x 11 variables: 2.9 MB per dump at 32^3 (0.18 GB per member), 23 MB at 64^3
(1.4 GB per member); total about 3.4 GB.

Predictions (written before any member ran):
- All five end at t = 6 with exit 0 (no guard stop); 60 per cent confident for P32a/P64a (sigma = 1 puts
  R ~ 0.1 modes in at horizon crossing), 85 per cent for the others. A guard stop is reported, not hidden.
- P32L (linear test of the reader, review S8): on the slices phi = phi_b(t*), t* = 1, 2, 3, 4, the reader's psi
  (dN minus the trace-free scalar part) equals -R^NR of the dump nearest t* (ladder_lib convention, R^NR =
  c[chi]/(2<chi>) + (1/4) n n c[gt] + (H_b/Pi_b) c[phi]) to rms(psi + R^NR)/rms(R^NR) < 1e-2; its box variance
  is within 3 sampling standard deviations (one box: 13-24 per cent, entry 2 outcome) of sum m |W R|^2/L^3 of
  linear_lw.py. No cell flagged.
- P32a, P32b: no cell 'backward' or 'recross' at N_b = 3, 4; at N_b = 6 fewer than 1 per cent of cells 'none'
  (lagging beyond t = 6). std(dN) at N_b = 4 in [0.015, 0.08] for both (paper A's full band 0.042 at N_b = 4 with
  the printed background, 9-17 per cent less with the tuned one, repro/langevin README L154-159; the box band
  [2, 4.08] holds the injections up to N_b = 4). Skewness of dN at N_b = 5 and 6 positive (paper A: 0.3-0.6,
  Ito reading). One box: these are scouting numbers, sampling 13-24 per cent on the variance.
- P64a/P64b: std(dN) larger than at 32^3 by the e-fold of modes added (band [2, 4.77]), between 1.0 and 2.5
  times the 32^3 value at N_b = 5 and 6.

Outcome of entry 1 (run E-20261202-091726-4fc4af7, `test_reader.json`, `fig_test_reader.png` looked at; its
lower-left tick labels overlap, cosmetic):
- TA HELD: max |dN_reader - dN_exact| = 1.87e-3, 1.14e-4, 7.05e-6 at dt = 0.4, 0.2, 0.1 against the bound
  (27/384) dt^4 = 1.80e-3, 1.125e-4, 7.03e-6 (at most 1.04x); order 4.04, 4.01 (0.4 -> 0.1), all three slices.
  The 'none' flag equals the set of cells whose exact crossing comes after the last dump in every case (0, 782
  to 799, 1273 to 1315 of 4096 cells at slices t* = 1, 2, 3: cells that lose 1-2 per cent of their speed at
  N_b = 2 arrive near phi_c almost stopped and leave it at the rate 0.072 per unit time; this sensitivity is
  paper A's tuning, A L842 footnote).
- Exact-solver floor REFUTED: 2.4e-6 (exact vs DOP853, crossing times of the slowest cells included), not
  below 1e-7; it is the floor of the dt = 0.05 points at slices 2 and 3 (2.3e-6). No consequence for dt >= 0.1.
- Lapse with field-equation tangents REFUTED as written: 3.9e-4 / 1.6e-3 / 1.6e-3 at dt = 0.4 (slices 1, 2, 3),
  above my 1e-3; 3.0e-5 / 6.8e-6 / 6.6e-6 at 0.1, above my 5e-6. My bound was arithmetic, not derivation: the
  Hermite error of Pi ~ e^{-3t} is (3 dt)^4/384 relative = 5.3e-3 at 0.4 and 2.1e-5 at 0.1; against that the
  measured values hold except slice 1 at 0.1 (3.0e-5, 1.4x), where the kink of V'' at phi_c lies inside the
  interval (Pi'' jumps there). Catmull-Rom tangents: 6.2e-2 at 0.4 (above my 5e-2, REFUTED by 25 per cent),
  5.2e-4 at 0.1 (below 2e-3, held). The reader uses the field-equation tangents (pi_dot) on runs.
- TB(i) HELD: 3.6e-6 (max over 12 dump/slice pairs), curl 4.6e-6; the reader's dN on the same field 3.3e-5,
  4.1e-6, 9.0e-7 at slices 0.5, 1.5, 2.0 after a dump step of 0.1. TB(ii) HELD: rel 0.93 to 0.999 when the slice
  is 1 to 3 e-folds after the dump, 0.16 and 0.28 when the dump is at the slice: the gradient form on a geodesic
  slice is not the later uniform-field dN in USR.
- TC HELD (flags and t_x(a) = 2.0). TD REFUTED: 2.1e-5 (my bound 1e-5); the map's 2000 RK4 steps across the kink
  set it; the map is a diagnostic in read_run.py, not the reader. TE HELD: 2.2e-15.
Verdict: the reader is fit for use at dump steps <= 0.1 e-fold (error <= 7e-6 in dN, <= 3e-5 in alpha), with the
first-passage and censoring flags exact.

## Entry 4 (2026-12-02 01:30 PST): predictions for the one-box sampling floor of skewness and kurtosis (detect.py)

Gaussian fields with the first-order modes of the box (no physics beyond first order): the mean skewness and
excess kurtosis are 0 within their standard errors (sd/sqrt(n_real)); sd(var)/var reproduces linear_lw.py's
analytic values (13.5, 8.6, 7.5 per cent at N_b = 6 for 32, 128, 256 cells, sigma = 1) within 20 per cent (the
Monte Carlo has 24 to 400 realisations). For a flat spectrum dominated by the lowest modes I expect one-box
sd(skewness) about 0.1 to 0.3 at 32^3 and still 0.03 to 0.1 at 256^3 (the effective number of independent
patches grows only like the number of low modes); sd(excess kurtosis) about twice sd(skewness). Refuted: a
mean skewness or kurtosis away from 0 by more than 4 standard errors (a bug in the synthesis), or sd(var)/var
off the analytic value by more than 30 per cent.

## Entry 5 (2026-12-02 01:35 PST): predictions for the scouting read of an existing inflection run (item 4)

Member M64U of run E-20261123-020704-2b99463 (paper B's USR inflection deck `repro/scope/inputs/usr_paper.athinput`
at 64^3, nmax2 = 256, sigma = 1, core-v0.6 card build; 41 dumps every 0.261 code time = about 0.25 e-fold to
N* + 10, with the conformal metric). Reader on the slices t* = 1, 2, 3, 4, 6, 8, 9.5 of the deck's own background.
Error budget from TA: dump step 0.25 e-fold gives dN <= 2.7e-4, alpha <= 8e-4 relative in the USR stage.
Predictions:
- No cell flagged backward, recross or none on any slice (the inflection field keeps Pi > 0: the G3 table map
  asserts v > 0 at N_f on every member, zeta/zeta_reader.py).
- The separate-universe map from the dump before the slice agrees with the interpolated dN to rel rms < 1e-2 on
  the slices after the USR stage (t* >= 6), and worse (1e-2 to 0.3) on the slices during injection (t* <= 2.8,
  modes at horizon crossing with sigma = 1, gradients matter over the 0.25 e-fold the map spans).
- The gradient form on the nearest dump correlates with psi at > 0.99 for t* >= 6 (adiabatic again after USR), less
  for t* <= 3.
- std(dN) grows through the USR stage and is frozen after it: std at t* = 8 and 9.5 equal within 1 per cent;
  skewness of dN positive (local USR non-Gaussianity) on the late slices, between 0.02 and 1. Scouting: one box,
  sampling sd of the variance 10-25 per cent (entry 2 outcome), second-order statistics with the 0069 qualifier.
Refuted: any flag, a late-slice map difference above 1e-2, a late correlation below 0.99, a drift of std above 1
per cent between t* = 8 and 9.5, or a negative late skewness.

Note (01:40 PST): run E-20261202-092623-b336d43 (the three 32^3 members in one 3-core submission) started at
09:26:23Z while I believed it was still waiting for cores (its log had not yet shown the start); I killed its
nrpic-run process by number at 09:29:06Z to resubmit the members one core each, which ended the members after
162 s of processor time at t of about 2.9 (29-30 dumps each). Recorded as failed (exit -15), outputs kept, not
used. The members are rerun one per submission (`inputs/one_<member>.list`). Lesson: look at
`nrpic-run status`, not at the log tail, before stopping a submission.

## Entry 6 (2026-12-02 01:45 PST): predictions for the paired Langevin reference R3 on the three 32^3 boxes

`scripts/lgv32.sh` runs `langevin_box.py` with the decks, seeds, mode files and amplitudes of P32L, P32a, P32b
(no lattice input: the reference is built from the same modes and draws). Predictions:
- R3_P32L (linear amplitude): the three variants agree (a3, m1 and the linearised system: std of dN within 1e-3
  relative); the linearised dN differs from the box's W R field cell by cell by the long-wavelength part D_k:
  var(lin)/var(WR) - 1 between +0.2 and +0.7 at N_b = 6 (linear_lw: +0.45 summed over the full 32^3 band, but this
  is one realisation of a few low modes), rms(lin - WR)/rms(WR) between 0.1 and 0.4.
- R3_P32a (sigma = 1, full amplitude): std(dN) at N_b = 4 in [0.015, 0.08] for a3; skewness of dN at N_b = 5, 6
  larger for a3 than for m1 (A L875: alpha^3 -> 1 gives left-skewed PDFs); dead cells (|alpha| > 50) below 0.1 %.
- R3_P32b (sigma = 0.1): var(lin)/var(WR) - 1 below 0.01 at every N_b; nonlinear statistics as for P32a within a
  factor 2 (same band of injection times, amplitude set by eps1 at injection).
Refuted: variants differing at linear amplitude, a lin/WR excess outside the ranges, a3 skewness not above m1.

## Entry 7 (2026-12-02 01:55 PST): R2, the box band without the box's sampling (langevin_r2.py)

`scripts/langevin_r2.py`: paper A's equations driven at one point by the Gaussian noise process of a box's band
and window (covariance summed over shells, eigen-decomposition on the time grid, 50 000 independent paths),
variants alpha^3, 1, linear; bands N = 32..256, sigma = 1, 0.1. Disclosure: a debugging execution with 500
paths (unregistered, `scratch/E-stoch-inf/tmp/f11_dbg_r2`, not cited) preceded this entry; I saw std(dN) at
N_b = 4, 5, 6 of about 0.064, 0.22, 0.27 (sigma = 1, N = 256) and 0.049, 0.18, 0.23 (sigma = 0.1, N = 256),
against R1 (repro/langevin, tuned background, Stratonovich Heun, results/langevin.json variant bg_tuned) 0.041,
0.152, 0.191. Predictions for the registered 50 000-path run: (a) its std(dN) equal the debug values within 10
per cent (500-path sampling); (b) the linear variant's variance equals the first-order lattice sum W R + D_k of
linear_lw.py for the same band (var_LW) within 3 per cent (50 000 paths: 0.6 per cent sd on a variance); (c) for
sigma = 0.1 the ratio std(R2)/std(R1) at N_b = 6 exceeds 1.1 (window, colour and the USR mode function at N_b = 2
against paper A's (3/2pi) H/sqrt(2 eps1) on the background); refuted if (b) fails (R2's covariance or the linear
reference is wrong) or (a) is off by more than 20 per cent.

Outcome of entry 5 (run E-20261202-092915-727453e, `M64U.json`, `fig_M64U.png` looked at; the legend's "N_b" is
ln a_b since N* for this deck, not paper A's N_b): 41 dumps, step 0.270 code time; alpha - 1 in geodesic slicing
at most 6e-13 (lapse frozen, as assumed).
- Flags HELD: no cell none, backward or recross on any of the seven slices (262 144 cells each).
- SU map vs interpolation HELD: rel rms 0.076, 0.033, 0.026 on the slices t* = 1, 2, 3 (injection, inside [1e-2,
  0.3]), 3.3e-3 at 4, 1.9e-3 at 6, 1.8e-5 at 8, 2.0e-7 at 9.5 (below 1e-2 after the USR stage).
- Gradient form HELD: correlation with psi 0.9994, 0.9999, 1.0000 at t* = 6, 8, 9.5 (rel 0.046, 0.020, 2.4e-4);
  0.9918 to 0.9991 at t* <= 4.
- Frozen std REFUTED: std(dN) = 1.6e-5, 1.7e-5, 1.8e-5, 6.7e-5, 0.0176, 0.192, 0.199 at t* = 1, 2, 3, 4, 6, 8, 9.5;
  between 8 and 9.5 it still grows by 3.7 per cent (my bound 1 per cent): the USR growth of this deck lasts past
  N* + 8.
- Late skewness REFUTED as written: 0.054 at t* = 8 and -0.006 at 9.5, not in [0.02, 1] at 9.5; both within one
  one-box standard deviation of zero (detect.py, 64^3, sigma = 1: sd(skewness) 0.07 at the end of the band). One
  box cannot sign this skewness; 0069 qualifier applies anyway.
- Further readings: the threading term (1/3) Lap E is 1.1e-7 rms on every slice, against std(dN) up to 0.2, so
  dN and psi agree to 1e-6 relative after USR (eps1-suppressed, COMPARE.md 2.3); the tilt correction to alpha is
  below 9e-6; the slice lies within 0.2 code time (std of t_x - t*) of the background time at the end.

Outcome of entry 6 (run E-20261202-094046-5df468c, `R3_P32{L,a,b}.json`, figures looked at; 1054 modes per box,
no dead cell in any variant):
- R3_P32L HELD: the three variants agree to 4 digits in std and skewness. var(lin)/var(W R) - 1 = +0.18, +0.28,
  +0.42, +0.45 at N_b = 3, 4, 5, 6 (range [0.2, 0.7] at 6) and rms(lin - W R)/rms(W R) = 0.09, 0.14, 0.19, 0.21
  (range [0.1, 0.4]); the realisation's excess equals linear_lw's expectation for the 32^3 band (+0.18, +0.28,
  +0.41, +0.45, run E-20261202-092017-987f334) to 0.01: the excess is almost proportional to |W R|^2 mode by mode,
  so it is nearly free of sampling (it is a property of the band, not of the draws).
- R3_P32a HELD: std(dN) = 0.0028, 0.061, 0.174, 0.191 at N_b = 3..6 for alpha^3 (0.061 in [0.015, 0.08] at 4);
  skewness alpha^3 above multiplier 1 at N_b = 5 (0.080 vs -0.072) and 6 (-0.055 vs -0.202). This box's own
  Gaussian field has a sample skewness of -0.16 (the linear variant), so the second-order part of the skewness
  is +0.52, +0.24, +0.10 (alpha^3) and +0.30, +0.09, -0.04 (m = 1) at N_b = 4, 5, 6: the multiplier of the noise
  (paper A's undecided completion, A L814) moves the skewness by 0.15-0.2 at N_b = 4-6.
- R3_P32b HELD: var(lin)/var(W R) - 1 = +0.002, +0.002, +0.003, +0.003; std(dN) 0.049, 0.143, 0.157 at N_b = 4, 5, 6
  (alpha^3), within a factor 2 of sigma = 1.

## Entry 8 (2026-12-02 02:10 PST): the sign of R, the proper-time clock, and predictions for the paired comparison

Outcome of entry 3 for P32L (run E-20261202-094141-276887a, reader with --linear-check; the first attempt
E-20261202-094110-0b22ec3 failed: no deck in the member directory, now passed with --deck): on slices at the dump
times (t* = 1.0308, 2.0126, 3.0434, 4.0252) psi = -R^NR cell by cell to rel rms 1.0e-4, 1.4e-4, 2.7e-5, 8.4e-6
(corr 1.000000): HELD (my bar 1e-2). On the integer slices t* = 1..4 the same comparison gives 0.10, 0.030, 0.0096,
2.3e-4, because the nearest dump is 0.03, 0.013, 0.043, 0.025 later and R still grows in USR: a time mismatch,
not a reader error (I chose the integer slices before checking the dump times). No cell flagged; the threading
term Lap E/3 is 1e-12 (eps1-suppressed). Box variance: std(psi) at N_b = 6 = 1.5836e-4 against the first-order
sum over this box's own modes 1.5832e-4 (R3_P32L `WR`, 1054 modes): the lattice reproduces W R of its own draws.

Sign (checked by hand on these files, not a registered number; the registered check is entry 8's paired run):
corr(lattice psi, synthesised sum W R) = -0.99999998 at t* = 1..4. So dN = -R in the code's convention
(scalar_field.md 7.3: d_t Pi += (Pi_b/H) I_R, i.e. R = +H delta phi/Pi_b in flat gauge). The R3 of run
E-20261202-094046-5df468c used +R: its per-cell values belong to the mirrored box (all alpha_n -> -alpha_n). Its
ensemble-type statements in entry 6 stand (the global sign is a symmetry of the Gaussian draws): the linear
excess and the variances; the sample skewness of this box's linear field is +0.16, not -0.16, and the
second-order parts quoted in entry 6 (+0.52, +0.24, +0.10 for alpha^3) are those of the mirrored box.
`langevin_box.py` now multiplies every synthesised field by SIGN = -1 and adds the variant a3tau: the
separate-universe limit of the lattice in paper A's variables (the lattice kicks a cell at its proper time tau
with background coefficients at tau; in paper A's lapse equation that is alpha^3 [Pi_b(tau)/Pi_b(T)] xi(tau)/(H(tau)
H(T)) with d tau/dT = alpha, instead of alpha^3 xi(T)/H(T)^2). Derivation in the script's docstring.
A debugging execution of the new version on the P32a box (unregistered, `scratch/E-stoch-inf/tmp/f11_dbg_lgv2`)
ran before this entry; I saw its std and skewness (a3tau skewness 0.20 against a3 0.27 at N_b = 6).

Predictions for R3v2 (`lgv32.sh`, labels R3v2_*) and for `paired.py` on P32L, P32a, P32b (written before both):
- R3v2_P32L: corr(lattice psi, R3 W R) >= 0.99999 and rel rms <= 1e-3 on t* = 1..4 (same background time on both
  sides); lattice psi vs R3 lin: rel rms = rms(lin - W R)/rms(W R) of R3 within 0.01 (0.09, 0.14, 0.19, 0.21):
  per cell, the lattice minus the linearised paper-A system is exactly the long-wavelength part D_k.
- P32b (sigma = 0.1, full amplitude) against R3v2 a3tau: corr >= 0.999, rel rms <= 0.05 at N_b = 4, 5, 6; std ratio
  within 2 per cent; |skewness difference| < 0.05. This is the test that the separate-universe limit of the
  lattice is paper A's system with the proper-time clock where gradients are negligible.
- P32a (sigma = 1) against R3v2 a3tau: corr >= 0.95 at N_b = 6, rel rms 0.1-0.4 (first order: 0.21), var(R3)/var
  (lattice) between 1.2 and 1.7 (first order 1.45), |skewness difference| < 0.3 (new; second order, 0069).
- Censoring: fewer than 1 per cent of cells 'none' at N_b = 6 in P32a and P32b (run to t = 6).
Refuted: any bound above.

Outcome of entry 7 (run E-20261202-094013-25df2d9, `langevin_r2.json`, `fig_langevin_r2.png` looked at; 50 000
paths, dead paths 0-13 of 50 000):
- (a) HELD: std(dN) at N_b = 4, 5, 6 = 0.0637, 0.226, 0.279 (sigma = 1, N = 256) and 0.0504, 0.179, 0.226 (sigma =
  0.1, N = 256), within 4 per cent of the 500-path debug values.
- (b) HELD: var(linear)/var(W R) = 1.175, 1.284, 1.338, 1.378 (sigma = 1, N = 256) against linear_lw's 1.177, 1.281,
  1.336, 1.372; 1.185, 1.283, 1.412, 1.445 at N = 32 (linear_lw 1.177, 1.282, 1.412, 1.445); sigma = 0.1: 0.997 to
  1.014 against 1.0015 to 1.0033 (50 000-path sampling 0.6 per cent).
- (c) HELD: std(R2)/std(R1) at N_b = 6 = 0.226/0.191 = 1.18 for sigma = 0.1, N = 256 (R1: tuned background,
  Stratonovich Heun, results/langevin.json variant bg_tuned); 1.46 for sigma = 1.
- Read off the run (new numbers): skewness of dN at N_b = 6, alpha^3: 0.14, 0.47, 0.56, 0.53 (sigma = 1, N = 32..256)
  and 0.10, 0.31, 0.40, 0.40 (sigma = 0.1); R1 0.32. With the multiplier 1 (A L875): -0.02, -0.60, -1.04, -0.98
  (sigma = 1) and -0.06, -0.54, -1.01, -0.90 (sigma = 0.1). The multiplier of the noise, which paper A leaves
  undecided (A L814), moves the skewness of dN at N_b = 6 by about 1.4 in the bands of 128 and 256 cells; band and
  window move it by 0.1-0.2. Any F11-b statement of skewness carries this bracket (decision 0069).

Outcome of entry 8 (R3v2 run E-20261202-094650-749997d; paired run E-20261202-094824-87ce5fd, `pair_P32{L,a,b}.json`,
figures `fig_pair_P32a.png`, `fig_pair_P32b.png`, `fig_P32a.png` looked at; readers E-20261202-094750-846a456 (P32a),
-094752-7be38d0 (P32b); members E-20261202-094136-cfa6244 (P32a), -094040-14cf5b7 (P32b), both exit 0, no guard
stop):
- R3v2_P32L HELD: lattice dN vs the synthesised first-order field of the same draws: corr 1.0000, rel rms 2e-4 to
  4e-4 at N_b = 3..6. Lattice vs the linearised paper-A system (lin): rel 0.085, 0.127, 0.161, 0.171. As written
  ("within 0.01 of 0.09, 0.14, 0.19, 0.21") REFUTED at N_b = 5, 6, but only by normalisation: paired.py divides by
  rms(lin), my numbers were rms(lin - W R)/rms(W R); 0.205/1.204 = 0.170 and 0.192/1.19 = 0.161, as measured.
  Per cell the lattice minus the linearised paper-A system is the long-wavelength part D_k.
- P32b (sigma = 0.1, nonlinear) HELD, and much better than the bars: against a3tau corr 1.00000 and rel rms 7e-4,
  1.0e-3, 1.4e-3, 1.5e-3 at N_b = 3..6; std 0.1566 (lattice) vs 0.1568; skewness 0.552/0.552, 0.296/0.296,
  0.198/0.198 at N_b = 4, 5, 6. Against paper A's literal clock (a3): rel 2.5-2.8 per cent, skewness 0.613, 0.362,
  0.257; against multiplier 1 (m1): rel 4.3-6.2 per cent, skewness 0.431, 0.197, 0.095. The full lattice at
  sigma = 0.1 IS paper A's Langevin system with the proper-time clock of the noise, cell by cell, at amplitudes
  where dN has std 0.16 and skewness 0.55; the long-wavelength approximation costs 0.15 per cent per cell there.
- P32a (sigma = 1) HELD: against a3tau corr 0.9997, rel 0.170 at N_b = 6 (the first-order D_k: 0.171 on P32L),
  var(R3)/var(lattice) = (0.1907/0.1585)^2 = 1.447 (first order 1.45); skewness lattice 0.546, 0.271, 0.193 against
  a3tau 0.631, 0.319, 0.204 at N_b = 4, 5, 6: differences -0.085, -0.048, -0.011 (bar 0.3). One box, one seed.
- Censoring HELD: no cell 'none' or 'backward' on any slice of P32a and P32b.
Reading: in this one box the gradients (sigma = 1) lower the variance of dN by the first-order factor 1/1.45 and
the skewness by up to 0.085 (at N_b = 4); the clock of the noise moves the skewness by 0.06 and the multiplier by
0.16 (sigma = 0.1, N_b = 6). Second order: decision 0069 applies (the lattice uses the first-order kick).

## Entry 9 (2026-12-02 02:20 PST): more members on processors, and predictions

Members (release core-v0.12 `athena_cpu`, one core each): P32a2, P32a3 (sigma = 1, seeds 20261203, 20261204);
P32h (sigma = 0.5, new deck `inputs/pa_s05.athinput`, box 4 pi, cfl 0.25; mode files written by make_deck.py,
the existing inputs unchanged); P64a, P64b (64^3, nmax2 = 256, as entry 3). Each is read, given its R3v2 and
compared cell by cell by `scripts/analyse_member.sh` (one registered analysis per member).
Predictions:
- All exit 0.
- P32h (sigma = 0.5) against a3tau: var(R3)/var(lattice) - 1 in [0.07, 0.15] at N_b = 6 (the first-order excess,
  scaling between sigma^2 and sigma^2.2 from the sigma = 1 and 0.1 values 0.45 and 0.003); |skewness difference|
  < 0.03 at every N_b.
- P32a2, P32a3 (sigma = 1): var ratio in [1.40, 1.50] at N_b = 6; skewness difference (lattice - a3tau) at N_b = 4
  negative in both, between -0.15 and -0.03; at N_b = 6 |difference| < 0.05.
- P64a: var ratio at N_b = 6 within 0.05 of linear_lw's 1.458 (64^3); skewness difference at N_b = 4 negative.
  P64b: against a3tau corr >= 0.9999, rel rms <= 3e-3, |skewness difference| < 0.01 at N_b = 4..6.
Refuted: a guard stop, or any bound above.

Outcome of entry 4 (run E-20261202-092429-2dc065f, `detect.json`, `fig_detect.png` looked at: its x tick labels
overlapped; `detect.py --replot` remakes the figure from the json, registered below):
- Mean variance HELD: Monte Carlo over analytic 1.002, 1.004, 1.006 (sigma = 1; 32, 128, 256 cells) at N_b = 6.
- Mean skewness HELD: -0.004 +- 0.006, -0.001 +- 0.005, 0.003 +- 0.011 (sigma = 1), -0.005 +- 0.007 (sigma = 0.1,
  128); none beyond 2 standard errors.
- Mean excess kurtosis REFUTED as written: -0.053 +- 0.007 (sigma = 1, 32^3; 7.6 standard errors), -0.033
  (64^3), -0.022 +- 0.007 (128^3), -0.005 (256^3). Not a synthesis bug in my reading, but the bias of the sample
  kurtosis with an estimated variance, -6/n_eff with n_eff = 2/(sd(var)/var)^2: n_eff = 2/0.141^2 = 100 gives
  -0.060, 2/0.087^2 = 264 gives -0.023, as measured. Checked against numbers this run produced, so the check could
  have failed. Consequence: a kurtosis compared between one lattice box and an unpaired reference carries a bias
  of the same size; paired (same box) both sides carry it.
- sd(var)/var against linear_lw's analytic one-box value HELD for sigma = 1 (0.141/0.135, 0.087/0.086,
  0.079/0.075 at 32, 128, 256 cells) and for sigma = 0.1 at 32-128 (0.144/0.137, 0.101/0.106, 0.088/0.086);
  REFUTED at sigma = 0.1, 256^3: 0.116 against 0.077 (+51 per cent, 24 realisations; cause not established). The
  planned-set errors below use the analytic variance values where the two differ.
- One-box sd(skewness) HELD: 0.113 at 32^3 (bar 0.1-0.3), 0.055 (sigma = 1) and 0.030 (sigma = 0.1) at 256^3
  (bar 0.03-0.1). sd(excess kurtosis) "about twice sd(skewness)" REFUTED: ratio 1.3 (32^3), 1.3 (128^3), 0.8
  (256^3).
Unpaired detectability at N_b = 6 (sigma = 1): 16 x 128^3 gives standard errors 2.2 per cent (variance), 0.013
(skewness), 0.017 (excess kurtosis); 2 x 256^3 gives 5.3 per cent (analytic variance), 0.039, 0.031.

## Entry 10 (2026-12-02 02:35 PST): the box-to-box scatter of paired and control-variate statistics (seeds_r3.sh)

Observation behind it (numbers of entries 7 and 8, no new run): in the one sigma = 0.1 box (P32b's draws) the
skewness of R3 minus the skewness of the first-order field W R of the same draws equals R2's ensemble skewness of
the same equations: a3 0.613 - 0.169 = 0.444 (R2 0.444) at N_b = 4, 0.362 - 0.160 = 0.202 (0.209) at N_b = 5,
0.257 - 0.160 = 0.097 (0.097) at N_b = 6; m1 0.262, 0.037, -0.065 against R2 0.278, 0.050, -0.063. The
realisation's Gaussian sample skewness (0.16 here; one-box sd 0.11 at 32^3, entry 4) adds to the nonlinear part.
If that holds box by box, "skew(dN) - skew(W R)" of one lattice box is an estimator of the ensemble skewness with a
far smaller sampling floor than the raw skewness, and W R is known exactly for every lattice box (the linear member
of the same seed, or its synthesis). Test: R3 on 40 boxes (seeds 20261300-20261339), sigma = 1 and 0.1, 32^3
(`scripts/seeds_r3.sh`, `scripts/seed_stats.py`; json only, about 25 min on one core).
Predictions:
- No dead cells.
- Mean over 40 boxes of skew(a3) - skew(W R) equals R2's ensemble a3 skewness (sigma = 0.1: 0.444, 0.209, 0.097;
  sigma = 1: 0.616, 0.273, 0.137 at N_b = 4, 5, 6) within 3 standard errors plus 0.03; the same for m1 (R2
  sigma = 0.1: 0.278, 0.050, -0.063; sigma = 1: 0.358, 0.110, -0.019).
- sd over boxes of the raw skew(a3): 0.08-0.16 at N_b = 5, 6. sd of skew(a3) - skew(W R): at least 2 times
  smaller at N_b = 5, 6 (0.01-0.05); at N_b = 4, where the nonlinear part is 0.4-0.6 and scales with the box's
  own amplitude (one-box sd(var)/var 0.13), 0.03-0.10.
- Same box a3 - a3tau (the clock of the noise): sigma = 0.1, N_b = 6, mean 0.06 +- 0.02 and sd over boxes < 0.02.
- var(a3)/var(W R): sigma = 1, N_b = 6, mean in [1.40, 1.50] (first order 1.445) and sd < 0.05; sigma = 0.1 mean
  in [1.000, 1.02].
Refuted: a control-variate mean off R2 beyond the bound, or its sd not at least 2 times below the raw sd at
N_b = 5, 6 (then the estimator is no better than the raw skewness and the planned sets need the unpaired floor).

## Entry 11 (2026-12-02 02:45 PST): the lattice side of the noise completion at 32^3 (member P32N), predictions

CARDS.md entry F11-N128 asks for the level-2 noise (local coefficients, `noise_level = 2`, `noise_mode_eq =
mesh`; coord/INTERFACES/noise_level2.md) on paper A's scenario; its gate is a processor member first. P32N: deck
pa_s01 (sigma = 0.1), seed 20261202 (the draws of P32b), level 2, otherwise P32b. Read and compared with R3v2 of
P32b's box (run E-20261202-094650-749997d), and with P32b's numbers of entry 8.
Predictions:
- Exit 0 (Pi stays positive; no guard stop).
- Against a3tau: corr >= 0.999 at N_b = 4..6; var(dN) within 2 per cent of P32b's at N_b = 4, 5, 6 (the
  coefficients differ at second order).
- Skewness of dN differs from P32b's (0.552, 0.296, 0.198 at N_b = 4, 5, 6) by 0.005 to 0.1 in magnitude at
  N_b = 5, 6; sign not predicted. Below 0.005 at every slice would mean the level-2 coefficients do not reach the
  one-point skewness of dN here (then F11-N128 is withdrawn); above 0.1 would make the completion term larger
  than the whole a3 - m1 bracket at N_b = 6 (0.16) halves.
Refuted: a guard stop, a corr below 0.999, or a variance change above 2 per cent.

Failure of entry 11's first attempt (run E-20261202-095935-2f15a8f): the member P32N stopped at start-up, exit 1,
"Parameter 'noise_mode_eq' in block 'scalar_field' on command line not found": a fresh start refuses a
command-line key that the deck does not hold (CLAUDE.md, core-v0.12 paragraph). The run is registered as
completed because `run_list.sh` returns 0 whatever its members do; the member's `EXIT` file is the status (said so
in the README). Fix: `make_deck.py` also writes `inputs/pa_s01_l2.athinput` (pa_s01 with `noise_level = 2` and
`noise_mode_eq = mesh` in the deck; the other inputs are written again unchanged); `one_P32N.list` uses it.
Predictions of entry 11 unchanged.

Outcome of entry 10 (run E-20261202-095654-b761307, `seed_stats.json`; 40 boxes per window, no dead cell):
- Control-variate mean against R2 HELD in every row. sigma = 0.1: a3 0.438 +- 0.007, 0.207 +- 0.002, 0.097 +-
  0.001 against R2 0.444, 0.209, 0.097 (N_b = 4, 5, 6); m1 0.264, 0.044, -0.065 against 0.278, 0.050, -0.063.
  sigma = 1: a3 0.572 +- 0.009, 0.239 +- 0.003, 0.106 +- 0.002 against 0.616, 0.273, 0.137, inside the bound (3 se +
  0.03) by 0.013, 0.005, 0.005 only: a systematic offset of -0.03 to -0.04 at sigma = 1 that sigma = 0.1 does not
  show; m1 likewise (-0.026, -0.028, -0.026).
- Floors HELD: raw one-box sd of skew(a3) 0.146, 0.114, 0.113 (sigma = 0.1) and 0.149, 0.111, 0.111 (sigma = 1) at
  N_b = 4, 5, 6; control-variate sd 0.041, 0.014, 0.006 and 0.060, 0.018, 0.010: 3.5 to 19 times smaller.
- Same-box a3 - a3tau HELD: 0.058 +- 0.005 (sigma = 0.1, N_b = 6); 0.053, 0.063 at N_b = 4, 5.
- var(a3)/var(W R) HELD: 1.453 +- 0.008 (sigma = 1, N_b = 6), 1.008 +- 0.002 (sigma = 0.1).
Figure `fig_seed_stats.png` looked at.

## Entry 12 (2026-12-02 03:20 PST): the sigma = 1 offset of the control variate, prediction

Reading (not yet a cause): at sigma = 1 R3's own first-order field is `lin` = W R + D_k (variance 1.45 times W R's,
the excess concentrated in the first modes), so subtracting skew(W R) removes a different realisation skewness than
the one R3 carries; at sigma = 0.1 lin = W R to 0.3 per cent and no offset appears. For the lattice, whose
first-order field is W R itself (P32L), skew(W R) is the right control variate; for R3 it is skew(lin).
`seed_stats.py` now also reports skew(variant) - skew(lin) (`cv_lin`); rerun on the same 40 boxes (registered).
Prediction: with `cv_lin` the sigma = 1 means move to within 3 se + 0.01 of R2 (a3: 0.616, 0.273, 0.137) at
N_b = 4, 5, 6; at sigma = 0.1 `cv_lin` and `cv` differ by less than 0.005. Refuted: an offset above that bound
remains (then the cause is elsewhere, e.g. the box-mean subtraction or R2's own sampling of the band).

Outcome of entry 12 (run E-20261202-101836-f1ad36d, `seed_stats.json`; `fig_seed_stats.png` looked at, its top
titles were clipped; the axes are lowered and the figure remade in the run below): REFUTED. skew(variant) -
skew(lin) equals skew(variant) - skew(W R) to 0.002 in every row (sigma = 1, a3: 0.571, 0.239, 0.106 at N_b = 4,
5, 6), so the sigma = 1 offset against R2 (-0.045, -0.034, -0.031; 5 to 15 standard errors of the control-variate
mean) is not the choice of the linear field. Note that any multiple of skew(W R) can be subtracted without bias
(E skew(W R) = 0 for the Gaussian first-order field), so the control-variate mean and the raw mean (0.600 +- 0.024)
estimate the same expectation, the one-box skewness; what differs from R2 at sigma = 1 is that expectation.
Cause NOT established. Candidates, none tested: (i) the bias of the one-box skewness (box mean and box variance
estimated from the box) depending on the window through the correlation of the nonlinear part with the box
variance; (ii) R2's time grid (0.01, eigen-sampled) against R3's 0.005, where at sigma = 1 the initial slice holds
modes with W = 0.5 at t = 0 (at sigma = 0.1 W(k_min, 0) = 1e-10); (iii) a defect in R2 at sigma = 1.
Consequence for the plan: the control-variate comparison with R2 (F11-c) is fixed only for sigma = 0.1, where it
holds to 0.006; at sigma = 1 it carries an unexplained -0.03 to -0.045 at 32^3. The paired comparison (lattice
against R3 of the same box) is not affected.

Outcome of entry 9 for the 32^3 members (members E-20261202-094952-487f155 P32a2, -095709-4103e48 P32a3,
-095503-ccb958f P32h, all exit 0, no guard stop; analyses E-20261202-095901-61eb69e, -101832-cfd2258,
-100425-635ade4; summary over windows E-20261202-102004-0145499, `attribution.json`; figures `fig_P32a2.png`,
`fig_pair_P32h.png`, `fig_attribution.png` looked at; no cell censored on any slice):
- P32h (sigma = 0.5) HELD: var(a3tau)/var(lattice) - 1 = 0.092 at N_b = 6 (bar 0.07-0.15); skewness lattice -
  a3tau -0.019, -0.011, -0.003 at N_b = 4, 5, 6 (bar 0.03).
- P32a2, P32a3 HELD: var ratio 1.454, 1.443 at N_b = 6; skewness lattice - a3tau at N_b = 4 -0.081, -0.061 (bar
  -0.15 to -0.03); at N_b = 6 -0.008, -0.014.
- Over the three sigma = 1 seeds (20261202-4) the paired skewness difference lattice - a3tau is -0.076 +- 0.013,
  -0.0485 +- 0.0005, -0.011 +- 0.003 (sd over seeds) at N_b = 4, 5, 6, while the raw one-box skewness of the
  lattice moves by 0.1-0.4 between the seeds (0.546, 0.431, 0.501 at N_b = 4). The paired floor is 10 to 200
  times below the unpaired one (entry 4: 0.11-0.15 at 32^3).
- Scaling with the window (attribution.json): the variance excess goes as sigma^2.1-2.3 (0.448, 0.092, 0.0030 at
  N_b = 6 for sigma = 1, 0.5, 0.1; first order 0.445 and 0.0033 where linear_lw has the window); the skewness
  difference lattice - a3tau as sigma^2.0 between 1 and 0.5 (-0.076 to -0.019 at N_b = 4) and is 2e-4 at 0.1;
  a3tau - a3 (clock of the noise) is -0.061, -0.073, -0.108 at N_b = 4 but -0.060, -0.059, -0.066 at N_b = 6,
  almost independent of sigma; a3 - m1 is 0.16-0.27. By the rule of COMPARE.md 5: the gradient expansion lowers the
  skewness by 0.076 at N_b = 4 for sigma = 1 and by sigma^2 times that elsewhere; the clock and the multiplier of
  the noise are completions (decision 0069) of 0.06 and 0.16-0.27 at every sigma.
- Note on the P64a bar of entry 9: linear_lw's 64^3 ratio at N_b = 6 is 1.437 (run E-20261202-092017-987f334),
  not the 1.458 I wrote; the bar is judged against 1.437 +- 0.05 when P64a is read.
P64a (E-20261202-095945-76795f6) and P64b (E-20261202-100219-ba625e5) are still running at this entry.

Outcome of entry 11 (member E-20261202-101753-a19aa17, deck pa_s01_l2, exit 0, no guard stop, log line "R and Pi_R
on the mesh (local coefficients, level 2)"; analysis E-20261202-102339-64b934b, `pair_P32N.json`,
`fig_pair_P32N.png` looked at: lattice above a3tau on both tails, a convex curve):
- Exit 0 HELD.
- corr >= 0.999 against a3tau REFUTED at N_b = 5, 6 (0.99945, 0.99896, 0.99896 at N_b = 4, 5, 6); against a3 the
  level-2 lattice is closer (corr 0.9997, 0.9995, 0.9994; rel rms 0.025-0.033 against 0.035-0.046 for a3tau).
- var within 2 per cent of P32b: HELD at N_b = 5, 6 (+1.5, +1.2 per cent), REFUTED at N_b = 4 (+2.2 per cent).
- Skewness change against P32b (level 0, same draws) REFUTED on the upper side: +0.103, +0.117, +0.117 at N_b = 4,
  5, 6 (0.655, 0.413, 0.315 against 0.552, 0.296, 0.198); above a3's 0.613, 0.362, 0.257 as well. Excess kurtosis
  0.785, 0.217, 0.121 against 0.471, 0.028, -0.022.
Reading: on one box (sigma = 0.1, where the gradient part is 2e-4) the completions of the noise at second order span
skew(dN) = 0.095 (m1), 0.198 (level-0 lattice = a3tau), 0.257 (a3, paper A as printed), 0.315 (level-2 lattice)
at N_b = 6: a range of 0.22, twenty times the gradient part at sigma = 1 (-0.011). Decision 0069 in numbers: the
skewness of dN on uniform-field slices in this scenario is fixed by the completion of the noise, not by the
long-wavelength approximation. One box and one seed; the per-box spread of such paired differences is 0.005-0.016
(entry 10, a3 - a3tau), so the level-2 shift of +0.12 is far outside it.
CARDS.md entry F11-N128 is kept (the shift is large, not absent).

## Entry 13 (2026-12-02 03:30 PST): the dump settings proposed for the cards, on processors, predictions

CARDS.md proposes a dump cadence of 0.2 and lean dumps (`phi Pi chi K`, no metric, no lapse). Member P32lean: deck
`inputs/pa_s1_lean.athinput` (pa_s1 with those two lines; written by make_deck.py, the other inputs unchanged),
seed 20261202, so the evolution is P32a's to the bit (dumps do not act on it); read without the metric (psi falls
back to dN without the scalar-shear term) and compared cell by cell with P32a's read (run
E-20261202-094750-846a456) by `scripts/cmp_reads.py` (`scripts/lean_check.sh`).
Predictions: exit 0 and the same cycle count as P32a; rms over cells of dN(lean) - dN(P32a) <= 1.5e-4 at N_b =
3..6 (the cadence bound (27/384) 0.2^4 = 1.1e-4, plus P32a's own 7e-6); skewness of dN equal within 0.002; alpha - 1
relative rms difference <= 0.01 at N_b = 4 and <= 0.3 at N_b = 6 (bound (3 x 0.2)^4/384 = 3.4e-4 of alpha against
a std of alpha - 1 of 0.13 and 1.6e-3); no cell flagged. Refuted: any bound exceeded (then the cards keep
dump_dt = 0.1, doubling the disk of CARDS.md).

Outcome of entry 13 (member E-20261202-102525-2617ad5, exit 0, 123 cycles like P32a; check
E-20261202-103103-d14ebee, `cmp_lean_P32a.json`):
- dN HELD: rms over cells of dN(lean) - dN(P32a) 4.0e-6, 4.8e-5, 9.6e-6, 2.2e-7 at N_b = 3, 4, 5, 6 (bound 1.5e-4);
  skewness 0.3594/0.3594, 0.5444/0.5459, 0.2705/0.2706, 0.1925/0.1925; no cell flagged.
- alpha REFUTED at N_b = 4: relative rms difference of alpha - 1 0.030 (bar 0.01; the smooth-function bound 3.4e-4
  of alpha is 0.0026 of std(alpha - 1) = 0.13 there); N_b = 3 0.028 (bound 0.04), N_b = 5, 6 8e-4, 4e-4 (bar 0.3).
  Candidate, not tested: the kink of V'' at phi_c (crossed by the cells at N_b near 3.05) inside a 0.2 interval,
  where the Hermite of Pi loses an order (error table, COMPARE.md section 3).
Consequence for CARDS.md: dN may be dumped at 0.2 (lean); the lapse on slices N_b <= 4 needs 0.1. The sigma = 0.1
entries (where the paired lapse agrees to 1 per cent) and the linear entry keep 0.1; sigma = 1 and 0.5 entries and
the 256^3 entries use 0.2 and state the 3 per cent lapse error at N_b <= 4.

Outcome of entry 9 for P64b (member E-20261202-100219-ba625e5, 64^3, sigma = 0.1, band [2, 4.77], exit 0, 123
cycles, 46 min on one core, 1.6 GB; analysis E-20261202-104900-58222bd, `pair_P64b.json`, `fig_R3v2_P64b.png`
looked at; no cell censored): HELD. Against a3tau corr 1.00000 at every slice, rel rms 7e-4, 1.0e-3, 1.3e-3,
1.5e-3 at N_b = 3..6 (bar 3e-3), skewness 0.569/0.569, 0.306/0.307, 0.151/0.151 at N_b = 4, 5, 6 (bar 0.01); the
lapse on the slice to rel rms 1.5-2.4 per cent. So at 64^3 too the full lattice at sigma = 0.1 is paper A's system
with the proper-time clock, cell by cell.
New, and larger than at 32^3: with the band reaching N_b = 4.77 the completions of the noise separate strongly.
Skewness of dN at N_b = 5, 6: a3 (paper A as printed) 0.593, 0.446; a3tau (= lattice) 0.307, 0.151; m1 -0.110,
-0.440; var(a3)/var(lattice) 1.10, 1.07 at N_b = 5, 6 (32^3: 1.005). The clock term a3 - a3tau grows from 0.06
(band to 4.08) to 0.29-0.30 (band to 4.77), the multiplier term a3 - m1 from 0.16 to 0.70-0.89. Reading
[JUDGEMENT, not tested]: modes that cross the window after the end of ultra-slow roll (N_b > 3.05) meet cells
whose lapse alpha - 1 is of order 0.1, so evaluating the noise at proper time or at the uniform-field label, and
multiplying it by alpha^3 or by 1, differ at first order in alpha - 1 times the noise. P64a (sigma = 1, 64^3,
E-20261202-095945-76795f6) is still running at this entry (about half way); it is read with
`scripts/analyse_member.sh` as in the README.

Outcome of entry 9 for P64a (member E-20261202-095945-76795f6, 64^3, sigma = 1, band [2, 4.77], exit 0, 245 cycles,
89 min of processor time, 1.6 GB; analysis E-20261202-112851-3a22a44; summary at 64^3
E-20261202-113208-f406dbc, `attribution.json`; no lattice cell censored; 11 of 262144 cells of the a3 variant
stopped at |alpha| > 50 after N_b = 4 and are left out of its rows): HELD. var(a3tau)/var(lattice) = 1.438 at
N_b = 6 against linear_lw's 64^3 value 1.437 (entry 9 misquoted it as 1.458; the bar of 0.05 holds against
either); skewness lattice - a3tau -0.090 at N_b = 4 (negative, as predicted), -0.079 at 5, -0.023 at 6. Against
32^3 the gradient part of the skewness grows with the band (-0.076, -0.049, -0.011 there), and the variance excess
stays first order (0.357, 0.438 against 0.356, 0.437 at N_b = 5, 6). The completions separate as at sigma = 0.1:
a3tau - a3 = -0.47, -0.44 and a3 - m1 = +0.92, +1.13 at N_b = 5, 6 (sigma = 0.1: -0.29, -0.30 and +0.70, +0.89),
so at 64^3 they are not independent of sigma; at 32^3 they were (entry 9 outcome at 32^3).
Erratum to entry 11 (its last prediction line is garbled): it should read "above 0.1 would make the level-2
completion term larger than half the a3 - m1 bracket at N_b = 6 (0.16)"; the outcome (+0.117) is judged against
0.1 as written.
All members and analyses of this package have ended; nothing of F11 is running.
