# Journal of package future/f8 (F8: a regime in which quantum diffusion dominates, that a box can hold)

Helper of Track E, batch 59 (2026-12-02). Predictions are written before each test runs;
outcomes are appended below them and never edited away. Labels as in the brief: [VERIFIED],
[BACKGROUND], [JUDGEMENT], [TO VERIFY]. Locators: `<arXiv id>v<k>:<file>:L<lines>` of the
fetched sources under `kb-data/raw/arxiv/` (read-only, nothing committed).
Paper P17 = 1707.00537v3 `PBH.tex` (Pattison, Vennin, Assadullahi, Wands: flat quantum well);
paper P21 = 2101.05741v3 `USRStochastic.tex` (the same group: the USR well with velocity).

## Entry 1 (2026-12-02 01:15 PST): set-up, what was read, predictions of the design calculation

Read: CLAUDE.md, CHARTER to "Owners", decisions 0010, 0058, 0065, 0066, 0069, 0071; PLAN.md F8 and
sections 6-7 (A-B3); the review's B3 (`future/plan_review/REVIEW.md` L78-93); kb survey F5 and F8
(`git show origin/kb/main:tracks/kb/future_work/SURVEY.md` L171-285); brief L445-465, L834-860;
P17 L100-108, L440-470, L540-580, L625-660, L775-790; P21 L195-378, L500-530, L630-650;
`coord/INTERFACES/scalar_field.md` (table potential: rows "phi V dV/dphi", cubic Hermite, tangent
beyond the ends), `scalar_field_2.md` sections 1-2 (initial slice; delta phi = (Pi_b/H)(A - Psi)),
`multi_field.md` section 6 (`dump_vars`); `python/nrpic/sf_inflation.py`.

What the sources fix [VERIFIED at the locators]:
- Flat well, white noise H/(2 pi), absorbing at x = 0, reflecting at x = 1, x = (phi - phi_end)/Dphi:
  mu^2 = Dphi^2/(v0 Mpl^2), v = V/(24 pi^2 Mpl^4) (P17 L462, L162-164), i.e. mu = 2 sqrt2 pi Dphi/H
  (P21 L234-237); P(N; x) = (2 pi/mu^2) sum_n (n + 1/2) sin[(n + 1/2) pi x] exp[-pi^2 (n + 1/2)^2 N/mu^2]
  (P17 L552-555; P21 L507-511); <N> = mu^2 x (1 - x/2) (P17 L640; P21 L500); <dN^2> = (2 + x(x - 2))
  mu^2 <N>/3 (P21 L504); tail rate pi^2/(4 mu^2) independent of x (P17 L574-577) and of the entry
  velocity y_in (P21 L521, L641); P_zeta = (2 mu^2/3)(1 - x)^2 in the well (P17 L645-647).
- USR well with velocity: dx/dN = -3y + (sqrt2/mu) xi, dy/dN = -3y, y = pi/pi_crit, pi_crit = -3 Dphi
  (P21 L219-232); drift-dominated P_zeta = 2/(9 mu^2 (y - x)^2), valid for mu y >> 1 (P21 L372-376).
- Ratio of the quantum kick per e-fold to the classical drift per e-fold is sqrt(P_zeta) in slow
  roll (P17 L106-108).

Predictions of the design calculation (script `scripts/design_numbers.py`, to be registered):
- D1. In slow roll the noise-to-drift ratio per e-fold is sqrt(P_zeta) exactly (P17 L106); in USR the
  coasting phase that stops a distance Dphi_rem before the exit has P_zeta = 2/(9 mu_rem^2) whatever
  the entry slow-roll parameter, and the diffusion phase that follows has P_zeta up to (2/3) mu_rem^2.
  Prediction: min over mu_rem of max[2/(9 mu_rem^2), (2/3) mu_rem^2] = 2/(3 sqrt3) = 0.385 at
  mu_rem^2 = 1/sqrt3; so every scenario that reaches diffusion domination from classical motion
  inside the box carries modes with P_zeta >= 0.38. Refuted if the scan finds an entry + well with all
  modes of the box below 0.38.
- D2. On constant-time slices a diffusion-dominated phase has a density contrast bounded by about
  (H/(2 pi Mpl))^2 = 2.5e-12 (drift per e-fold V'/(3H^2) <= H/(2 pi) gives V' dphi/V <= H^2/(4 pi^2)):
  the metric of the box stays perturbative although zeta = dN is of order 0.1-1. After the exit, on a
  slope with eps_after, delta rho/rho ~ 2 eps_after zeta. Refuted (as a design statement) by the 32^3
  run if the box rms of (K - <K>)/<K> exceeds 1e-6 at any dump (prediction below 1e-8 with the deck's
  slope beta = 1e-4, eps_after = 5e-9).
- D3. Entry from slow roll into a mu = 1 well: critical eps_in = 5.7e-12 (y = 1), P_zeta(entry) = 0.22
  (the review's LR49-4 numbers); the coasting distance over the well is 4.2e4, 419, 13 for eps_in =
  1e-2, 1e-6, 1e-9 (same). The coasting phase of candidate (c) lasts (1/3) ln[sqrt(2 eps_in)/(3 Dphi_rem)]
  e-folds: 3.55 at eps_in = 1e-2 (does not fit with a diffusion phase into 3.47 or 4.16 e-folds of
  modes), 0.86 at eps_in = 1e-9.
- D4. Survival of the first passage at the end of the box's noise interval, flat well from x = 1:
  S(DN) ~ (4/pi) exp(-pi^2 DN/(4 mu^2)). For S < 1e-3 at the end of the noise: mu^2 < 0.72 (32^3, DN =
  ln 8), 1.20 (128^3, ln 32), 1.43 (256^3, ln 64). So mu of about 1 fits 128^3 and 256^3.

Outcome of entry 1 (run E-20261202-091135-4c05fc0, `results/design.json`, `fig/fig_design.png`, looked at):
- D1 held: min over mu_rem of the larger P_zeta is 0.3851 at mu_rem^2 = 0.578 (exact 2/(3 sqrt3) =
  0.3849 at 1/sqrt3 = 0.5774).
- D3 held (numbers in design.json, candidates c_*): coasting 3.55 e-folds at eps_in = 1e-2, 0.86 at 1e-9.
- D4 held within the rounding of my prediction: mu^2 for S < 1e-3 at the end of the noise is 0.717
  (32^3), 0.956 (64^3), 1.195 (128^3), 1.435 (256^3); S(mu = 1) = 7.5e-3, 1.4e-3, 2.5e-4, 4.4e-5.
- D2 is tested by the 32^3 run below (entry 3).

## Entry 2 (2026-12-02 01:40 PST): tests of the one-patch reference, predictions

Script `scripts/onepatch_tests.py` (module `scripts/onepatch.py`), 4e5 patches per white-noise case.
- R-T1: the series PDF of P17 L552-555 integrates to 1 within 1e-4 and its first two moments equal
  mu^2 x(1 - x/2) and (2 + x(x-2)) mu^2 <N>/3 within 1e-4 relative (x = 1 and 0.5, mu = 1).
- R-T2: white-noise Monte Carlo, mu = 1, x = 1, dN = 1e-3: mean within 1 per cent of 0.5 (bias of the
  step about +0.5 dN plus the bridge test's residual), variance within 3 per cent of 1/6, chi^2 of the
  binned PDF below 1.5 per degree of freedom, tail rate (fit of ln S for 1e-4 < S < 1e-2) within 5 per
  cent of pi^2/4 = 2.467 (the plan's F8-a). Refuted if any of the four fails.
- R-T3: y_in = 0.5 (P21 set-up): tail rate within 5 per cent of 2.467 (P21 L641).
- R-T4: tilt v = 0.5: tail rate within 5 per cent of the root of tan k0 = -2 D k0/v (D k0^2 + v^2/(4D));
  mean within 1 per cent of 1/v - (D/v^2) e^(-v/D) (e^(v/D) - 1) = 1.135 (my derivation, DESIGN.md 3).
- R-T5: free field, nmax2 = 1024 (the 128^3 mode set), s = 5: the exact lattice variance R2 at the end
  equals the continuum (2/mu^2) ln 32 within 10 per cent (shell discreteness, window tails); the
  gradient-free R1 differs from R2 by more than 10 per cent at sigma = 1 and by less than 2 per cent at
  sigma = 0.1 (gradients at the coarse-graining scale scale as sigma^2).
- R-T6: box-like R1 (sigma = 0.1, s = 5, nmax2 = 1024, deck potential beta = gamma = 1e-4 Mpl^-1, C2
  edges of width Dphi/4) against the exact white-noise survival from x = 1: median within 10 per cent;
  S within 20 per cent where S > 1e-2 and N < ln 32 - 0.5 (the window's slow start delays exits a
  little: S_box-like >= S_exact early).

Entry 2, addendum before the registered run (2026-12-02 02:00 PST). An unregistered dry run with 2e4
patches (scratch/E-stoch-inf/tmp/f8_tests_dry, kept) showed three things before the registered run;
recorded here as they happened:
- My reference first lacked the initial slice of the box (the IR field W dphi at N*, 0.24 in Var x
  from the |n| = 1 shell alone at sigma = 0.1, mu = 1); added to `box_like` and `linear_variances`.
  With it, R1/R2 of the free field is 1.003 at sigma = 0.1 and 1.36-1.45 at sigma = 1 (R-T5 as
  predicted in direction; the sigma = 1 gap is larger than I guessed).
- R-T6 fails as written: the box-like survival is far slower than the white-noise one (S(2) = 0.12
  against 0.009). Cause, named only as a hypothesis to be tested by T7: the frozen draws with s = 5
  make the coarse-grained patch a smooth Gaussian process on scales below about 1/s = 0.2 e-folds,
  and the box's first e-fold is carried by a handful of shells (|n|^2 <= 7), so the patch does not
  diffuse like Brownian motion on the scale of a mu = 1 well; the variance itself is right
  (box_like = R1 linear variance to 1 per cent at N = 0.5-3, checked by hand in the dry run).
- New test T7 (prediction): the same box-like patches with s = 20 and s = 100 (same draws): the late
  decay rate of S between N = 1.5 and 3 rises towards the white rate 2.47 as s grows: below 1.5 at
  s = 5, above 1.5 at s = 100. Refuted if the rate does not increase with s.

## Entry 3 (2026-12-02 01:25 PST): 32^3 feasibility runs on the release processor build, predictions

Decks `inputs/f8w32_s0.1.athinput` (W01: flat well mu = 1, C2 edges of width Dphi/4, exit slope
beta = 1e-4, wall gamma = 1e-4 Mpl^-1, slice at x = 1 with y = 1e-3, sigma = 0.1), `f8l32_s0.1`
(L01: the same with a flat table everywhere: a free massless field, the linear control), `f8w32_s1`
(W1: W01 with sigma = 1). Release core-v0.12 processor executable, 1 core each, `scripts/run32.sh`;
tables, mode files and decks from `scripts/make_deck.py` (inputs/deck_params.json: eps1(N*) =
5.7e-18, eps2(N*) = 6.000, edge curvature m = 44.7 H, dt = 0.0196 so m dt = 0.88). nmax2 = 64,
noise interval about ln 8 = 2.1 e-folds (+0.3 of window). Reference numbers (onepatch.py, nmax2 = 64,
6000 patches, computed just now, unregistered; the registered reading recomputes them):
free-field Var x (R2) 0.242 (N = 0), 2.42 (1), 4.40 (2), 4.76 (3-5) at sigma = 0.1; exited
fraction (x < 0) of the well 0.71 (N = 1), 0.86 (2), 0.89 (3), 0.90 (5) at sigma = 0.1 (R1 = R2),
0.80, 0.93, 0.96-0.97, 0.96-0.97 at sigma = 1 (R1 and R2 within 0.01).

Predictions:
- F-1 Background: every run ends at t = 5 without a guard stop; ln a = t to 1e-6 (H = 1 in the well,
  eps1 ~ 1e-17); box mean of K equals -3 to 1e-7 relative at every dump. Wall time below 10 min each.
- F-2 Free control L01: the box variance of phi/Dphi_code over the 32768 cells follows R2 within
  15 per cent at every dump from N = 0.5 (one realisation; the |n| = 1 shell has 6 vectors), and the
  ratio box/R2 is constant within 5 per cent after N = 2.5 (no new modes; the free field's IR part is
  frozen at sigma = 0.1). The cell-value distribution stays Gaussian (|skewness| < 0.3).
- F-3 Well W01: the fraction of cells with x < 0 is within +-0.1 of the reference at N = 1, 2, 3, 5
  (one realisation: the scatter of a box fraction is dominated by the few lowest modes); no cell
  beyond the wall (x > 1.3) after N = 1; exited cells sit on the slope at x of order -(beta/Dphi)(N -
  N_exit) ~ -90 per e-fold (Dphi_code = 2.245e-7, so phi_code ~ -2e-5 per e-fold).
- F-4 Metric (decision 0069, design D2): rms over cells of (K - <K>)/<K> stays below 1e-7 at every
  dump of W01 and W1, and below 1e-10 in L01 (no slope: only gradient and kinetic energy of the
  fluctuations, of order H^2/(4 pi^2) ~ 1e-11 relative); the record of |H|/[H] stays below 1e-6 and
  does not grow exponentially. Refuted (the box is not metric-perturbative) if rms dK/K > 1e-6.
- F-5 Noise factor regular as Pi_b -> 0: no non-finite value in any record or dump although the
  lockstep eps1 falls from 5.7e-18 to about 5e-31 at t = 5 (USR, e^(-6N)); the free control reproduces
  the R2 variance (F-2), which it could not if (Pi_b/H) R lost precision.
- F-6 sigma = 1 (W1): the exited fraction follows the sigma = 1 reference within +-0.1, but the free-
  field variances of R1 and R2 differ by up to 45 per cent at sigma = 1 (T5), so only R2-type
  references are like-for-like there.

Outcome of entry 2 (run E-20261202-092042-92d134e, 3e5 patches per white case; `results/onepatch_tests.json`,
`fig/fig_onepatch_tests.png`, looked at). An earlier submission (E-20261202-091758-... not registered:
refused for cores) never ran.
- R-T1 held: normalisation 1 - 1.5e-14 (x = 1) and 1 - 1.1e-7 (x = 0.5, from N = 0.01 plus the survival
  series below it); moments equal the closed forms to 3e-14 (x = 1) and 1e-5 relative (x = 0.5).
- R-T2: mean 0.50139 +- 0.00075 (exact 0.5; +0.28 per cent) held; variance 0.16855 (+1.1 per cent) held;
  tail rate 2.499 +- 0.129 against 2.467 (+1.3 per cent) held: the plan's F8-a (5 per cent) is met by
  the reference. FAILED as written: chi^2 of the binned PDF 151 for 63 bins (2.4 per bin, predicted
  below 1.5). The figure shows the binned PDF on the exact curve over four decades; the excess is not
  located; [TO VERIFY] whether it sits in the first bins (the time step's bias at N < 0.1). Not used
  for any statement below.
- R-T3 held: tail rate 2.454 +- 0.126 at y_in = 0.5 (-0.6 per cent).
- R-T4 held: tail rate 2.936 +- 0.151 against 3.005 from tan k0 = -2 D k0/v (-2.3 per cent); mean
  0.42646 against 0.42612 (+0.08 per cent). (My entry-2 number "1.135" for the closed-form mean was an
  arithmetic slip; the formula itself gives 0.4261 at v = 0.5, D = 1; the script used the formula.)
- R-T5 held: R2 at the end over the continuum (2/mu^2) ln 32 = 1.09 (both sigma); R1/R2 = 1.47 at
  sigma = 1 (1.30 mid-interval), 1.0035 at sigma = 0.1. So at sigma = 1 a gradient-free one-patch
  reference carries 30-47 per cent more field variance than the lattice: at the papers' sigma = 1 no
  separate-universe reference is like-for-like with the box even for a free field.
- R-T6 FAILED (as anticipated in the addendum): median 0.292 against 0.378 (white), survival up to 12
  times the white one, 4.2 per cent of patches still in the well when the 128^3 noise ends.
- T7 held: the late decay rate between N = 1.5 and 3 is 0.86 at s = 5 and 3.08 at s = 20; at s = 100
  every patch had left by N = 2.4 (4000 patches). S(N = 1) = 0.270, 0.089, 0.062 for s = 5, 20, 100
  against 0.108 white. So with paper B's window the first passage through a mu = 1 well is set by the
  colour of the noise, not by the Markovian (white) diffusion the exact formulas assume; a window of
  s >= 20 brings the box-like patch to within a factor 1.5 of the white survival down to S ~ 1e-3.

Outcome of entry 3 (run E-20261202-092234-1e045ef): all three runs FAILED. W01 and L01 ended in a
segmentation fault at t = 0.75 (exit 139, after the fields had become non-finite), W1 was stopped by
the guard (exit 3) at t = 0.5. Since the free control L01 (V' = 0 everywhere) fails exactly like the
well W01, the walls and edges of the table are not the cause. What the histories show
(`<case>/f8.sf.hst`, columns 8, 9, 19, 20): rms phi and rms Pi follow the expected sizes to t = 0.39
(rms phi 1e-7 to 1e-6 code units; Delta phi_code = 2.245e-7) and jump by four decades between
t = 0.39 and 0.43 (rms Pi 4e-5 -> 0.40), then run away; and the lockstep momentum Pi_b of level 0,
which should decay as -6.73e-10 exp(-3t) in a flat potential, departs from it within 0.06 e-folds
(-6.01e-10 at t = 0.059 against -5.64e-10), changes sign at t = 0.22 and oscillates about zero
(+3.6e-10 at 0.27, -3.5e-10 at 0.63) although V' = 0 exactly there. F-1, F-2, F-3, F-6 not testable;
F-5 REFUTED as written: the release is not regular at Pi_b ~ 1e-9 code units as configured. No cause is
named yet (entry 4 tests).

## Entry 4 (2026-12-02 01:30 PST): diagnostics of the failure, predictions

`scripts/run32diag.sh`, free control to t = 1.0, release processor build:
- D1 kicks off (slice kept): prediction: stays finite to t = 1 (the runaway needs the kicks); whether
  Pi_b still leaves exp(-3t) tells whether the lockstep integration itself is at fault.
- D2 y* = 0.1 (Pi_b 100 times larger, mode file regenerated): prediction: finite to t = 1 and Pi_b
  within 1 per cent of exp(-3t) (the failure needs a lockstep momentum near the rounding of phi_b's
  integration).
- D3 noise_mode_scale = 0: finite, homogeneous, Pi_b = -6.73e-10 exp(-3t) within 1e-6 relative.
- D4 noise_level = 1 (box means as the background of the sources): no prediction on stability; it
  shows whether the failure is tied to the level-0 lockstep.
Refuted (for my reading "tiny Pi_b in the lockstep is the trigger") if D2 fails like L01 or D3 fails.

Partial outcome of entry 4 (run E-20261202-093733-d890ced, still running D3, D4 at the time of
writing; read in entry 6): D1 (kicks off) stayed finite to t = 1 (rms phi grows smoothly from 0.43 to
1.07 Dphi_code) and its lockstep Pi_b follows exactly the same wrong curve as L01 (-4.809e-10 at
t = 0.079, +7.55e-11 at 0.236 in both): the departure of Pi_b is in the lockstep and does not need the
kicks; the runaway needs the kicks. D2 (y* = 0.1, Pi_b(0) = -6.73e-8) stayed finite to t = 1 with
Pi_b within 2.6 per cent of -6.73e-8 exp(-3t) (-6.56e-9 at t = 0.77 against -6.75e-9): an absolute
error of the lockstep momentum of a few 1e-10 code units, harmless at 6.7e-8, fatal at 6.7e-10.
Found while preparing entry 5: with V itself in the table, the Hermite slope between two rows is
quantised by one ulp of V0 = 0.119 (1.4e-17 over a spacing of 4.5e-10, i.e. 2e-8 code units in V'),
12 per cent of a tilt with v = 0.3; the decks now store V - V0 and add V0 with `v_offset` (no change
for the flat tables of entry 3, whose V' was exactly zero).

## Entry 5 (2026-12-02 01:55 PST): candidate (b), a tilted well, at 32^3, predictions

Deck `inputs/tilt/f8t32_s0.1.athinput` (make_deck.py --tilt 3.376e-7 --y0 0.1): the well of W01 with
a constant tilt V'/V0 = 3.376e-7 Mpl^-1 (drift v = 0.3 x per e-fold, Peclet v mu^2 = 0.3: diffusion
dominated), the background on the tilt's slow-roll attractor (y* = 0.1, Pi_b = -6.73e-8 code units,
constant while the background is in the well), sigma = 0.1, s = 5, nmax2 = 64. Script
`scripts/run32tilt.sh`. Predictions:
- T-1: finite to t = 5 (no guard stop, no fault).
- T-2: lockstep Pi_b within 2 per cent of -6.73e-8 until the background reaches the exit (x = 0 at
  t ~ 1/v = 3.3), then it grows to the slope's attractor (beta: about -2e-5 code units).
- T-3: fraction of cells past x = 0 within +-0.1 of the tilted box-like reference R1 (same noise,
  potential, slice; read in entry 6) at N = 1, 2, 3; at N = 5 above 0.97 (the tilt finishes the exits
  after the noise ends).
- T-4: rms (K - <K>)/<K> below 1e-7 at every dump; mean |H|/[H] below 1e-6.
Refuted (for "candidate (b) is feasible on the release") by any of T-1, T-2 or T-4 failing.

## Entry 6 (2026-12-02 01:50 PST): outcome of entry 4 (run E-20261202-093733-d890ced)

- D1 (kicks off): finite to t = 1, as predicted; lockstep Pi_b leaves exp(-3t) exactly as in L01:
  the departure does not need the kicks (it needs no noise at all, D3).
- D2 (y* = 0.1): finite to t = 1, as predicted; Pi_b within 2.6 per cent of the free decay (the same
  absolute error, a few 1e-10 code units, now small against 6.7e-8). Prediction "within 1 per cent"
  FAILED as written (2.6 per cent at t = 0.77).
- D3 (noise_mode_scale = 0: no slice perturbation, no kicks, homogeneous box, rms phi 1e-20):
  REFUTED my prediction "Pi_b = -6.73e-10 exp(-3t) within 1e-6": the lockstep Pi_b AND the box mean
  of Pi (history columns 4 and 20) agree with each other to ten digits up to t = 0.47 and both change
  sign at t ~ 0.22 (+7.55e-11 at t = 0.236), although the table's V' is exactly zero there (the code's
  Hermite formula evaluated on `inputs/flat_table.txt` at phi = 2.2439e-7 to 2.2448e-7 gives 0.0, by
  hand in this session). So the homogeneous Klein-Gordon evolution of the release itself departs from
  Pi_0 exp(-3t) by an absolute few 1e-10 code units in 0.2 time units in this set-up; the cause is not
  found (not the noise, not the table's slope, not the walls); after t = 0.5 box and lockstep separate.
  This is the minimal reproducer for core.
- D4 (noise_level = 1, box means as the background of the sources): fails like L01 (rms phi
  5.8e-3 at t = 0.63, segmentation fault, exit 139): the failure is not tied to the level-0 lockstep.
My reading "tiny Pi_b is the trigger" stands for the runaway (D2 survives, L01/D4 do not); the
departure of the homogeneous momentum is a separate defect present without any noise (D3).

## Entry 7 (2026-12-02 02:05 PST): outcome of entry 5, the tilted well T01

Run E-20261202-094306-79229b0 (core-v0.12 processor build, 1 core, 797 s); reading
E-20261202-100138-68ca4b2 (`results/read_tilt.json`, `fig/fig_read_tilt.png`, looked at). A first
reading, E-20261202-095643-d12b387, compared three dumps (t = 0.26, 0.51, 4.26) with uninitialised
reference arrays: `box_like` recorded an output time only when a step fell strictly within half a step
of it; fixed (nearest step, NaN otherwise) and read again; the first reading is superseded, kept.
- T-1 HELD: finite to t = 5, exit 0.
- T-2 FAILED as written (2 per cent): the lockstep Pi_b stays within 3.5 per cent of -6.73e-8 until
  the background reaches the exit at t ~ 3.4 (the same absolute floor of a few 1e-10 code units as in
  entry 6, here at most 3.5 per cent of Pi_b), then rises to the slope's attractor
  (factor 280), as predicted in form.
- T-3 HELD: the fraction of cells past x = 0 follows the tilted box-like reference within 0.013 at
  every dump from t = 0.26 to 5 (0.487/0.492 at 0.26, 0.768/0.756 at 1.0, 0.915/0.907 at 2.0,
  0.959/0.946 at 3.0, 0.997/0.992 at 5.0, box/R1; R1 and R2 agree to 0.001 at sigma = 0.1). One
  realisation of the box against 2e4 reference patches; the box runs about 0.01 ahead from t = 1 on
  (not significant with one seed: the scatter of a 32^3 box fraction is set by the few lowest modes).
- T-4 HELD for K and H: rms (K - <K>)/<K> <= 4.6e-9 (design D2 said 2 eps_after zeta ~ 1e-8), mean
  |H|/[H] <= 1.5e-11. NOT PREDICTED: the mean |M|/[M] of the momentum constraint is 0.80 at t = 0 and
  falls to 0.27 (t = 1), 0.06 (t = 3), 0.0085 (t = 5): the initial slice's momentum constraint is not
  small relative to its own (tiny) magnitudes in this regime; cause not examined [TO VERIFY with core;
  the slice is first order in R with Pi_b ~ 1e-8 relative to the field's own momentum fluctuations].
So candidate (b) runs on the release at 32^3 and its exits follow the one-patch reference; the
flat-start candidate (a) does not run (entries 3-4).
