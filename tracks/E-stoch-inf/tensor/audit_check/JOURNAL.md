# Journal of tensor/audit_check (second-agent check of the audit's amplitude finding)

Owner E-stoch-inf, helper package `tensor/audit_check`, batch 48 (2026-12-01). I did not write
`tensor/spec/AUDIT.md`. Card time: none.

## Entry 0 (2026-12-01T14:38Z): start

- `git merge --no-edit main` first failed with "Unable to write index" (another helper merging in
  the same worktree at the same moment); it left MERGE_HEAD with an index equal to HEAD (main's
  changes not applied). `git merge --abort`, then the merge again: merged as bf336d20d. Recorded so
  that nobody commits a half merge.
- Pause flag absent.
- Read so far: paper B (kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex) lines 100-130, 170-330,
  474-590, 690-790; the paper B cites for its draw, Launay et al. 2025 = arXiv:2502.06783
  (kb-data/raw/arxiv/2502.06783/v3/src/main_V2PRD.tex) lines 326-365, 461-467, 830-883.
  I have NOT read tensor/spec/AUDIT.md or tensor/spec/JOURNAL.md yet; entry 1 is written before.

## Entry 1 (2026-12-01T14:45Z): derivation from the paper texts, before reading the audit

### What paper B itself prints [VERIFIED, locators]

- The draws: `<alpha_k alpha_k'^*> \propto delta^(3)(k - k')` (PRD_v2.tex:126): a
  proportionality, no constant. `R_k(t) = R_k(t) alpha_k` (PRD_v2.tex:308).
- The transform: "inverse hermitian Fourier transform F^{-1}" (PRD_v2.tex:297), no normalisation
  stated.
- The draw of the real-space fields: "Random draw of the real space Gaussian discrete fields R(x)
  and d_t R(x) from the input spectra (see methodology in [Launay2025])" (PRD_v2.tex:486).
  [Launay2025] = arXiv:2502.06783 (mybiblio.bib:3423-3426).
- The dimensionless spectrum: `Delta[.] = k^3/(2 pi^2) |._k|^2` (captions, PRD_v2.tex:454, 468,
  559).
- The lattice: N cells per side, `L = N dx`, `dk = k_min = 2 pi / L` (PRD_v2.tex:509-510),
  `L k_sigma* = 2 pi` (511), `k_max = N k_sigma*/4` (512); units `M_Pl = 100`, N = 256,
  sigma = 1, `a* = 1` (519).
- So paper B prints no draw prefactor. The prefactor is printed in the paper it cites,
  arXiv:2502.06783, appendix "Randomness with a power spectrum" (main_V2PRD.tex:834-883):
  RFFTN/IRFFTN unnormalised, `RFFTN{IRFFTN} = N^3` (837); `s_k = N^{-3/2} RFFTN{Delta(x)}` with
  Delta(x) independent unit normals per cell (871-873); final strategy (876-883):

      f(x) = (dk/2pi)^3 IRFFTN{ (dk/2pi)^{-3/2} f_k (2pi)^{3/2} s_k }      (line 880)
           = (dk/sqrt(2pi))^{3/2} IRFFTN{ f_k s_k }                          (line 881)

  The two lines are not equal as algebra: line 880 reduces to `dk^{3/2} IRFFTN{f_k s_k}`, line 881
  is `dk^{3/2} (2pi)^{-3/4} IRFFTN{f_k s_k}`.

### The normalisation that reproduces the linear spectrum (my derivation)

Take the convention of the spectrum paper B plots: the dimensionless spectrum
`Delta(k) = k^3 |f_k|^2 / (2 pi^2)` is the one whose log-integral is the real-space variance,

    <f(x)^2> = int d^3k/(2pi)^3 |f_k|^2 = int dk/k Delta(k).                        (1)

(This is the Bunch-Davies convention of the Mukhanov-Sasaki mode function `R_k = v_k/z`,
`|v_k| -> 1/sqrt(2k)`, `[f_k] = M^{-3/2}` as 2502.06783 line 850 says.) On a periodic lattice of
side L the k-integral becomes a sum with weight `(dk/2pi)^3 = 1/L^3`:

    sigma^2_target = (dk/2pi)^3 sum_k |f_k|^2 = L^{-3} sum_k |f_k|^2.                (2)

A lattice field `f(x) = A * IRFFTN{f_k s_k}(x) = A sum_k f_k s_k e^{ik.x}` with `<|s_k|^2> = 1`
(true for `s_k = N^{-3/2} RFFTN{white}`, hermitian, every k of the full lattice, also the k_z = 0
and Nyquist planes) has

    <f(x)^2> = A^2 sum_k |f_k|^2.                                                    (3)

(2) = (3) gives the correct prefactor

    A_correct = (dk/2pi)^{3/2} = L^{-3/2}.                                           (4)

Line 881 printed: `A_881 = dk^{3/2} (2pi)^{-3/4}`. Ratio

    A_881 / A_correct = (2pi)^{-3/4} / (2pi)^{-3/2} = (2pi)^{3/4} = 3.9686           (5)

per order in the noise amplitude, i.e. `(2pi)^{3/2} = 15.75` in a variance or in any quantity of
second order. Line 880 instead gives `A_880 / A_correct = (2pi)^{3/2} = 15.75` per order.

Properties of the factor (5), from the algebra:
- it does not depend on N (both prefactors carry no N; the N^{-3/2} is in s_k), nor on the box
  size or dk (both scale as dk^{3/2}), nor on the code units (M_Pl = 100 enters neither: the ratio
  is a pure number; R is dimensionless, and the contrasts `delta phi / phi_b`,
  `delta K / K_b` scale as R does at first order);
- it is not a mode-count factor (no factor 2 from the hemisphere: hermitian symmetry is in s_k);
- it is not the 4 pi between `k^3/(2pi^2)` and `k^3/(2pi)^3` (that would give sqrt(4 pi) = 3.545
  per order), nor a box convention `dk = 1/L` instead of `2pi/L` (that would give (2pi)^{-3/2} per
  order, the other direction).

So: IF the runs of paper B drew with the printed final line 881 (the methodology paper B points
to), their real-space fields are `(2pi)^{3/4} = 3.97` times larger per order than the
normalisation (4) that reproduces the linear spectrum (1). [JUDGEMENT: that the runs used line 881
is not printed anywhere; the texts give only the formula.]

### (2) Can matching spectra and amplitudes 3.97 too large both hold?

Yes, if the spectrum estimator is the inverse of the generator: estimating
`|f_k|^2_est = |RFFTN{f}(k)|^2 / (N^3 A^2)` with the SAME A that drew the field returns `|f_k|^2`
for any A (the constant cancels), so a spectrum plotted against the Mukhanov-Sasaki `|f_k|^2` (the
STOIIC input) agrees whatever the constant. A real-space one-point statistic (percentiles of
contrasts, constraint ratios) carries `A` itself. An estimator that is fixed independently of the
generator (the continuum definition: `|f_k|^2_est = L^3 |N^{-3} RFFTN{f}(k)|^2`) would show the
spectrum 15.75 times too high. Prediction for the numerical check (entry 2): see below.

### Predictions for the numerical check NC (lattice draws, processors, seconds)

Script `norm_check.py`: white noise on N^3 (N = 32, 64, 128), a power-law `|f_k|^2 = 2 pi^2 Delta_0 / k^3`
(scale-invariant, Delta_0 = 2.1e-9) between dk and N dk/4; draw with A_correct, A_881, A_880;
measure the real-space variance and the spectrum with the two estimators.
- NC1: A_correct gives `<f^2> / sigma^2_target` = 1 within the sampling scatter (a few per cent at
  N = 32, less at 128). Refuted if off by more than 5 sigma of the scatter over seeds.
- NC2: A_881 gives the ratio (2pi)^{3/2} = 15.75 in variance, 3.97 in rms, independent of N and of
  dk (tested with two box sizes). Refuted if the ratio depends on N or dk beyond scatter.
- NC3: the round-trip estimator returns `|f_k|^2` (ratio 1 in every bin) for all three draws; the
  fixed estimator returns 1 for A_correct and 15.75 for A_881.

## Entry 2 (2026-12-01T14:45Z): outcome of NC, run E-20261201-144142-7ca0542

- NC1 held: A_correct gives `<f^2>/sigma^2_target` = 1.058 +- 0.068 (N=32), 0.985 +- 0.021
  (N=64), 1.029 +- 0.045 (N=128), 8 seeds each (sem); the fixed estimator returns 1.02, 1.000,
  1.006 of the input spectrum (mean over bins).
- NC2 held: A_881 gives 16.67 +- 1.08, 15.51 +- 0.34, 16.21 +- 0.70 (predicted 15.75); A_880 gives
  262 +- 17, 244 +- 5, 255 +- 11 (predicted (2pi)^3 = 248). The N = 64 values are the same to all
  digits for dk = 1e-3 and dk = 0.37 (same seeds): the ratio does not depend on the box size.
- NC3 FAILED as run, through a defect of my script, not of the physics: the "round-trip"
  estimator returned N^3 (33468 at N=32, 2.6e5 at 64, 2.1e6 at 128) for all three draws. Cause:
  `RFFTN{f} = A N^3 f_k s_k`, so the inverse of the generator is `|RFFTN{f}|^2/(N^6 A^2)`, not
  `/(N^3 A^2)` as I wrote in entry 1 and in the script. The N^3 is the same for the three draws,
  which already shows the A-independence the prediction was about; corrected the formula
  (`N ** 6`) and rerun below. The fixed estimator gives 1, 15.7-16.1, 248-253 for the three draws,
  as predicted.

## Entry 3 (2026-12-01T14:47Z): NC rerun, run E-20261201-144208-d15fac1

- NC3 held after the fix: the round-trip estimator returns the input spectrum (bin mean 1.02,
  1.000, 1.006 at N = 32, 64, 128) for all three prefactors; the fixed estimator returns 1, 15.7-16.1,
  248-253. Variances as in entry 2 (same seeds). Figure `norm_check.png` of the run looked at:
  left, the three draws sit on 1, (2pi)^{3/2}, (2pi)^3 at every N and both box sizes; right, the
  dotted round-trip curves of the three draws lie on top of each other at 1 while the solid fixed
  curves sit at 1, 15.7, 248. (The legend of the left panel overlaps the N = 64 points; cosmetic.)
- Conclusion of (1) and (2) on the lattice [VERIFIED, run E-20261201-144208-d15fac1]: the final
  printed line 881 of 2502.06783 gives real-space amplitudes (2pi)^{3/4} = 3.97 times the
  normalisation that reproduces `<f^2> = int dk/k Delta`, independent of N and of the box; a
  spectrum estimated by inverting the generator agrees with the input for any prefactor.

(Timestamps of entries 1-3 were written by estimate; the clock (`date -u`) read 14:37Z at the
merge, 14:41Z at run E-20261201-144142-7ca0542 and 14:45Z now. From here on `date -u`.)

## Entry 4 (2026-12-01T14:46Z): the audit read; predictions for steps (3) and (4)

Read after entries 1-3 were committed: tensor/spec/AUDIT.md (whole), tensor/spec/JOURNAL.md entry 4,
repro/figs/RESULTS.md lines 70-130 and 195-232, repro/figs/figures/runs.py (run registry),
coord/INTERFACES/scalar_field_2.md sections 3-4 (record columns, dump layout NRSFDMP2).

Comparison with my derivation: the audit says the two prefactors are printed by "P2" (it calls
arXiv:2502.06783 P2, not paper B): agrees with entry 1 (paper B prints none; it cites 2502.06783).
The audit's factors (2pi)^3 and (2pi)^{3/2} in the power for lines 880 and 881 agree with mine
(NC: 244-262 and 15.5-16.7; the audit's earlier run 241.8 and 15.35). The work package text says
"the draw prefactor as printed in paper B": that wording is not right; the prefactor is printed in
2502.06783 (main_V2PRD.tex:881), which paper B cites at PRD_v2.tex:486 for its draws.

### Step (3): the ten rows with my own reader (`amp_rows.py`), predictions

My reader: own NRSFDMP2 parser (header, one MeshBlock, seek to the named variables), e-folds from
the run's `sf.con.hst` (column 3 against column 1, linear interpolation at the dump time),
contrasts `(f - <f>)/|<f>|`, 68 per cent half-width `(P84.13 - P15.87)/2`, 100 per cent band as
`(max - min)/2` and as `max |f - <f>|`; R^NR from chi and gt_ij myself:
`Psi = (1/2)(ln chi - <ln chi>) + (1/3) lap E`, `lap E = -(3/4) k_i k_j hgt_ij(k)/k^2` (continuum
k, my choice), `R^NR = Psi + (H/<Pi>)(phi - <phi>)`, `H = -<K>/3`. Constraint plateaus: median of
columns 4 and 7 of the records over N in [0.75, 2.0] (my window; P1's Fig. 8 runs give ln 8 = 2.08
e-folds of sourcing), for C64S, C128S, CL256S.
Dumps: SR P256v6 (E-20261121-202935-31520bc/P256, same bits as RSF256 at N_f per RESULTS) 00002,
00004, 00006, 00017; USR USF256 (E-20261123-021204-2f573ec) 00006-00010 and 00040.

Predictions (refuted if outside):
- P3a: the one-point 68 per cent rows (1, 2, 4, 5, 6, 7) equal the audit's "ours" within 3 per cent
  when read at the same N (rows 2, 4, 5 move with N: I report the dump nearest the stated N and the
  neighbours; within 10 per cent there).
- P3b: the R^NR rows: 68 per cent at N_f within 3 per cent of 2.28e-5 (SR) and 0.89 (USR); the USR
  100 per cent band within 5 per cent of 4.57 in one of my two definitions.
- P3c: the constraint plateaus: SR <|M|/[M]> within a factor 1.3 of 5e-6, SR <|H|/[H]> within a
  factor 1.3 of 5e-13 (the audit's "plateau" values are rounded, "about").
- P3d: after multiplying by 3.97^n, P1/(ours x 3.97^n) stays in [0.5, 2] for 9 of 10 rows with my
  numbers too (the P1 values are the audit's readings, re-quoted, not mine).

### Step (4): candidate causes of the factor 2.5 in the SR H plateau, cheapest refuting tests

Facts that bound it: our plateau is the same at N = 64, 128, 256 with Courant 0.25 fixed (RESULTS
Fig. 8 line: ratios 0.99-1.17, 1.03-1.12), so it does not depend on dx at fixed dt/dx. Each test is a
64^3 processor run of the C64S deck to t = 2.2 (N about 2.1), release build core-v0.10
(`.work/build_cpu_v10/src/athena`), records only; plateau = median <|H|/[H]> over N in [0.75, 2.0].
- (a) Z4c against BSSN (A11, the audit's candidate): run B1 with `<z4c> use_z4c = false` against Z1
  (`use_z4c = true`). Refuted as the cause of 2.5 if plateau(B1)/plateau(Z1) is in [0.8, 1.25];
  supported if it is 2 or more.
- (b) Courant number (P1's theta is not printed in the parts read): C1 at `cfl_number = 0.125`.
  Refuted if plateau(C1)/plateau(Z1) in [0.8, 1.25].
- (c) Backreaction level (P1's runs are level 2, "back" in its file names and PRD_v2.tex:520; ours
  level 0): L2 with `noise_level = 2`. Refuted if ratio in [0.8, 1.25]. (Level 2 changes the noise at
  second order, the order of the H plateau, so this is a live candidate.)
- (d) Our plateau is not pure second order (background step residual, first-order truncation):
  Z2 (`noise_mode_scale = 0.5`) and Z3 (`= 0`). Prediction: plateau(Z3) <= 0.35 plateau(Z1);
  plateau(Z1)/plateau(Z2) in [3.4, 4.2] (pure second order would give 4; the background residual,
  even in s, pulls it below 4). Also from existing records: C128S against FL128h
  (E-20261125-041742-71d74fb, half amplitude): ratio in [3.4, 4.2]. If the plateau were first order
  the ratio would be 2, and P1/ours would be predicted 3.97, not 15.7: that would turn the "2.5" into
  "6.3" and change the reading.
- (e) Z1 against the card record of C64S: equal within 10 per cent (same deck, other build and
  device); otherwise the comparison of (a)-(d) with the card ladder is not like with like.
- (f) The reading of P1's Fig. 8 (about 2e-11): I look at the figure myself (rendered from the
  paper source into scratch, not committed). A misreading by 2.5 is 0.4 decades on a log axis; I
  predict my reading agrees with 2e-11 within a factor 1.5.
- Not tested (no processor test can): P1's code, its [H] evaluation (stencil order, where in the RK
  stage the constraint is taken), its time-integration of the noise (P1 App. D: RK4 applied to the
  stochastic term).

## Entry 5 (2026-12-01T14:49Z): runs under way; B1 failed at start; my reading of P1's figures

- Run E-20261201-144630-eb61ebc (six 64^3 tests, 6 cores, serial release build): Z1, Z2, Z3, C1, L2
  running (about 17 s per cycle on this machine, so about 25 min for 90 cycles, 50 min for C1).
  B1 FAILED at start: "Parameter 'use_z4c' in block 'z4c' on command line not found" (a fresh start
  refuses a command-line name its deck does not hold). Not a result about BSSN. Redone as a separate
  run from a deck copy with the one line added (decks/sr_paper_bssn.athinput, run_bssn.sh),
  launched with --wait (my six cores are taken until the first five end).
- Test (f), my own reading of P1's figures (rendered from the paper source into
  scratch/E-stoch-inf/tmp/audit_check/p1fig/, not committed; values approximate, read by eye on log
  or linear axes):
  - P1 Fig. 8a (quad__convergence.pdf): the N = 256 (solid) blue <|H|/[H]> curve sits at about 2e-11
    from N = 0.7 to 2.0, the 32 and 64 curves above it after N = 1; at N = 0 the 128/256 curves start
    near 4e-12 and rise to the plateau by N about 0.7. Red <|M|/[M]> plateau about 1.5e-5 to 2e-5.
    The audit's readings (2e-11, 1.5e-5) agree with mine within a factor 1.3: prediction (f) HELD.
  - P1 Fig. 2 (256quad_back__Contrastfields.pdf), 68 per cent bands: delta phi/phi_b +-1.0e-6 and
    delta K/K_b +-1.0e-6 at the end, delta Pi/Pi_b about +-0.6e-4 before N = 4.3, R^NR about
    +-0.8e-4 at the end: the audit's readings agree with mine.
  - Ratios inside one P1 figure do not depend on the draw normalisation: P1 R^NR/(delta phi/phi_b) at
    the end about 0.8e-4/1.0e-6 = 80, ours 2.28e-5/2.88e-7 = 79 (the audit's "ours"); P1
    (delta Pi/Pi_b before entry)/(delta phi/phi_b at the end) about 60, ours 1.5e-5/2.88e-7 = 52. So
    P1's first-order real-space bands are ours times one common factor, within the reading
    precision. [JUDGEMENT, from figure readings]
  - P1 Fig. 2, |H|/[H] per cell during the plateau: 68 per cent band about 8e-12 to 4e-11 (a factor of
    about 5 wide); ours (RESULTS.md line 70, P256v6) 6.4e-14 to 1.3e-12 (a factor 20 wide). A pure
    rescaling of a second-order field moves the band on a log axis without changing its width: the
    distributions differ in shape, not only in level. [JUDGEMENT, reading by eye; a hint that P1's
    H plateau holds a part that ours does not, e.g. a part with a nonzero box mean]

## Entry 6 (2026-12-01T15:05Z): pixel reading of P1's band figures (band_read.py)

To read P1's 68 per cent bands more precisely than by eye, `band_read.py` renders P1's figure files
(paper source, PDF) at 400 dpi with pdftoppm into the run directory, finds the axes frames, the y
ticks (outward, left) and the x ticks (inward, bottom), maps rows to values with the tick labels
(read by eye from the figure: SR panels -6..6 x1e-6, -4..6 x1e-4, -6..6 x1e-6, -6..6 x1e-4; USR
-1.2..1.2 x1e-4, -3..4 x1e-1, -4..4 x1e-6, -2.4..2.4 x1e1), and measures the darkest band (68 per
cent) and the non-white extent (100 per cent) in a column at a given N. Development passes in
scratch/E-stoch-inf/tmp/audit_check/bandtest (unregistered, three fixes: outward y ticks, inward x
ticks, right frame dropped) gave e.g. SR R^NR 68 per cent half-width 7.96e-5, USR R^NR 3.51 (100
per cent 18.3). Prediction for the registered run: the same numbers to all digits (deterministic
rendering and reading); the pixel precision is one row in 249 per 2 tick units, i.e. 0.5 per cent of
a band of +-1 tick unit, plus antialiasing of the band edge (one row).

## Entry 7 (2026-12-01T15:13Z): a look at the partial records at N = 1; predictions for S4, B4, B0

Looked (by awk on the records, not a registered analysis; the registered reading follows at the end
of the runs) at the first record past N = 1 of the running tests, in code units ([H] about 12):

| case | <\|H\|/[H]> | <\|M\|/[M]> | <H> |
|---|---|---|---|
| Z1 (Z4c, s=1) | 4.404e-13 | 5.131e-6 | -4.13e-12 |
| card C64S (same deck, release v0.6, card) | 4.404e-13 | 5.131e-6 | -4.13e-12 |
| Z2 (s=1/2) | 1.313e-13 | 2.585e-6 | +3.9e-13 |
| Z3 (s=0) | 1.632e-13 | (meaningless, [M] ~ 0) | +1.91e-12 |
| L2 (level 2) | 4.404e-13 | 5.131e-6 | -4.13e-12 |
| B1 (BSSN, s=1) | 1.693e-12 | 5.348e-6 | -1.99e-11 |

Reading: (e) holds (Z1 = card to 4 digits). The H "plateau" of our SR set-up is not a pure second
order of the fluctuations: H has a uniform part (the s = 0 run carries +1.9e-12, the background step
residual) and the second-order part has a large negative box mean (from Z1 and Z3: about -6.0e-12 at
s = 1; at s = 1/2 it is -1.5e-12 and nearly cancels the residual, which is why Z2's |H| is below Z3's).
So Z1/Z2 = 3.35, not 4. Level 2 changes nothing at N = 1. BSSN raises <|H|/[H]> by 3.8 at N = 1, the
box mean by 4.8. These are first looks; the verdicts come from the registered reading.

This makes the simplest direct test possible: run our code at P1's apparent amplitude
(noise_mode_scale = (2pi)^{3/4} = 3.9686) and compare the plateau with P1's 2e-11 directly, in Z4c (S4)
and BSSN (B4), with the BSSN residual B0 (s = 0). Run script `run_scaled.sh`.
Predictions (superposition of the residual and 15.75 times the second-order part, from the numbers
above; plateau = median over N in [0.75, 2.0]):
- S4 (Z4c): <|H|/[H]> plateau 6e-12 to 1.0e-11, so P1 (2e-11, read) / S4 in [2, 3.5]: the factor 2.5
  survives under Z4c. <|M|/[M]> plateau 2.0e-5 within 10 per cent (first order, 3.97 x 5.1e-6), against
  P1's 1.5e-5 to 2e-5 (read). Refuted if P1/S4 for H is below 1.5 or above 5.
- B4 (BSSN): <|H|/[H]> plateau 2e-11 to 4e-11, so P1/B4 in [0.5, 1.0]. Refuted if P1/B4 is above 1.5
  (then BSSN does not explain the 2.5) or below 0.33.
- B0: <|H|/[H]> between 0.5 and 2 times Z3's (the residual of the background step does not depend
  much on the formulation in a homogeneous box) [weak prediction; a homogeneous Z4c run keeps Theta
  at its own residual].

## Entry 8 (2026-12-01T15:25Z): outcomes of step (3), run E-20261201-152111-b18ce53; C1 stopped

Ten rows with my reader (`rows.json`, `fig_rows.png` looked at: red dots on 1 for all ten rows;
filled blue squares near 1 except rows 4, 5 near 0.58 and row 10 at 2.4):

| Row | audit's ours | mine | mine/ours | P1(audit's reading)/(mine x 3.97^n) |
|---|---|---|---|---|
| 1 SR dphi/phi_b 68% at N_f = 8.10 | 2.88e-7 | 2.893e-7 | 1.005 | 0.871 |
| 2 SR dPi/Pi_b at N = 1.98 (0.99: 1.587e-5, 2.95: 1.549e-5) | 1.5e-5 | 1.613e-5 | 1.075 | 0.937 |
| 3 SR R^NR 68% at N_f (without the lap E term: 2.287e-5) | 2.28e-5 | 2.294e-5 | 1.006 | 0.879 |
| 4 USR dphi/phi_b at N = 2.05 (1.80: 8.25e-6, 2.30: 8.10e-6) | 8.5e-6 | 8.611e-6 | 1.013 | 0.585 |
| 5 USR dK/K_b at N = 1.80 (1.55: 4.203e-7) | 4.2e-7 | 4.15e-7 | 0.988 | 0.577 |
| 6 USR dPi/Pi_b at N_f = 10.0 | 1.24e-2 | 1.243e-2 | 1.002 | 1.014 |
| 7 USR R^NR 68% at N_f | 0.89 | 0.8947 | 1.005 | 0.958 |
| 8 USR R^NR 100% (max\|R - <R>\| 4.568; (max-min)/2 4.513) | 4.57 | 4.513 | 0.988 | 1.005 |
| 9 SR <\|M\|/[M]> plateau, median C64S/C128S/CL256S (5.314e-6, 5.296e-6, 6.151e-6) | 5e-6 | 5.314e-6 | 1.063 | 0.711 |
| 10 SR <\|H\|/[H]> plateau, same (5.124e-13, 5.339e-13, 6.654e-13) | 5e-13 | 5.339e-13 | 1.068 | 2.378 |

- P3a HELD (one-point rows within 3 per cent at the same N; row 2 within 8 per cent over N = 1-3).
- P3b HELD (R^NR rows within 1 per cent; the 100 per cent band is max|R - <R>| = 4.568 in the
  audit's definition, 1 per cent below with (max - min)/2).
- P3c HELD (M and H plateaus within 7 per cent of the rounded "about" values).
- P3d HELD: 9 of 10 in [0.5, 2] (0.577 to 1.014), the H row at 2.38; median of the nine 0.879.
- Extra, existing records: half amplitude against full, plateau ratio C128S/FL128h = 3.58,
  CL256S/FL256h = 2.47: the plateau of our records does not scale as a pure second order (4).

C1 (Courant 1/8) stopped by me at 15:20Z by its PID (exit 143 in exits.txt of
E-20261201-144630-eb61ebc) after 96 records to N = 1.158: the run held the owner's core allotment
(16 of 16 busy) so that the analyses could not start. Its record covers N in [0.75, 1.16]; it is
read time-matched against Z1 over that range only.

## Entry 9 (2026-12-01T15:30Z): step-4 tests read (run E-20261201-152411-0ea9d3a); seed-scatter test planned

Registered reading of the finished 64^3 tests (`tests.json`, `fig_tests.png` looked at: B1 sits a
factor 3-4 above Z1 over the window and does not fall from its initial value as Z4c does; Z2 and Z3
near a quarter and a third of Z1; C1 and L2 on Z1; P1's 2e-11 line a decade above all of them).
Plateaus (median over N in [0.75, 2.0]) and time-matched ratios:
- (e) HELD: Z1/C64S(card) = 1.00001 (H), 1.000003 (M).
- (d) HELD: Z1/Z2 = 3.42 (in [3.4, 4.2]); Z3/Z1 = 0.32 (<= 0.35); existing records C128S/FL128h =
  3.95 time-matched (the uniform residual of the step, s-independent, is 16 times smaller at 128).
  <|M|/[M]>: Z1/Z2 = 1.98 (first order). The H field of Z1 is dominated by its box mean: median
  |<H>|/<|H|> = 0.82 (Z1), 0.97 (C128S), 0.9998 (B1).
- (a) BSSN: B1/Z1 = 3.44 for H, 1.04 for M: NOT in [0.8, 1.25]; >= 2: the formulation changes the H
  plateau by a factor of the size in question. Supported as a candidate, not yet as the cause.
- (b) Courant 1/8: C1/Z1 = 1.18 over N in [0.75, 1.16] (C1 stopped there): in [0.8, 1.25], refuted
  as a cause of 2.5.
- (c) level 2: L2/Z1 = 1.000008: refuted.
- P1 (2e-11, read)/Z1 = 39; /B1 = 11.5 (15.75 expected from the amplitude factor alone).

Summary of implied factors (run E-20261201-152513-067a4d4, `fig_factor.png` looked at: SR rows at 3.46-3.92,
USR late at 3.92-4.05 on the (2pi)^{3/4} line, USR early at 2.16-2.45, H square points off).

Next: seed scatter of the early USR rows. Their P1/ours (2.2-2.5 instead of 3.97) is either a
realisation effect (only the |n| <= 7 shells have entered by N = 2; the lowest shells hold few modes)
or a real difference in the early USR evolution. Test: `run_seeds.sh`, USR deck at 64^3 (n <= 16, as
M64U) to t = 2.36, three seeds. Prediction: U0 (same per-wave-vector draws as USF256) gives
dphi/phi_b 68 per cent at N = 2.05 within 10 per cent of USF256's 8.61e-6 (the 64^3 lattice carries
the same entered modes); U1 and U2 differ from U0 by 10 to 40 per cent [JUDGEMENT on the size]. If
max/min over the three seeds exceeds 1.7, a factor 1.7 between P1 and ours in these rows is within
realisation scatter; if all three are within 15 per cent of each other, it is not, and the early-USR
difference is real (cause open). Disk: three runs x 10 dumps x 17 fields x 64^3 x 8 B = about 1.1 GB on
/data (scratch/E-stoch-inf).

## Entry 10 (2026-12-01T15:37Z): first look at S4, B4, B0 at N = 1 (awk on the running records)

S4 (Z4c, s = 3.97): <|H|/[H]> 8.14e-12, <|M|/[M]> 2.04e-5. B4 (BSSN, s = 3.97): 2.68e-11, 2.12e-5.
B0 (BSSN, s = 0): 1.34e-14. So far: S4 and B4 inside their predicted ranges (P1/S4 = 2.5, P1/B4 = 0.75
with P1's 2e-11 read); B0 is 12 times below Z3, outside the predicted [0.5, 2] x Z3: the uniform residual
of the background step is mostly a Z4c (Theta) effect, the prediction FAILED. Registered reading at
the end of the runs. Seed runs (E-20261201-152621-a6d5ea6) at 32 of 97 cycles.

## Entry 11 (2026-12-01T15:54Z): outcome of S4, B4, B0 (runs E-20261201-152103-fae3aad, reading E-20261201-155334-cd44000)

Plateaus over N in [0.75, 2.0] (`tests.json`, `fig_tests.png` looked at: S4 and B4 start at 4e-11 at N = 0
and relax, B4 runs along P1's 2e-11 line from above, S4 a factor 2-3 below it; B0 near 1.4e-14):

| run | <\|H\|/[H]> | <\|M\|/[M]> | P1 (read 2e-11; 1.6e-5) / run |
|---|---|---|---|
| S4 Z4c, s = 3.97 | 8.41e-12 | 2.064e-5 | H 2.38, M 0.78 |
| B4 BSSN, s = 3.97 | 2.756e-11 | 2.086e-5 | H 0.73, M 0.77 |
| B0 BSSN, s = 0 | 1.39e-14 | - | - |

- S4 prediction HELD (P1/S4 = 2.38 in [2, 3.5]; M 2.06e-5 within 10 per cent of 2.0e-5).
- B4 prediction HELD (P1/B4 = 0.73 in [0.5, 1.0]).
- B0 prediction FAILED: B0/Z3 = 0.085, not in [0.5, 2]. The uniform residual of the background step
  in H is 12 times larger with Z4c than with BSSN at 64^3, Courant 1/4.
- Time-matched: S4/Z1 = 18.3 for H (above 15.75 because Z1's plateau contains the s-independent Z4c
  residual of opposite sign to the second-order mean), 3.966 for M (first order, 3.969 expected);
  B4/B1 = 15.86 for H (15.75 expected: BSSN's residual is negligible), 3.955 for M; B4/S4 = 3.14.
- So our own code, run at P1's apparent amplitude, brackets P1's plateau: Z4c 2.4 below, BSSN 1.4
  above. The "unexplained 2.5" is of the size of the evolution-system choice. Not identified: P1's
  text names CCZ4 with the damping switched off (PRD_v2.tex:483) and writes the BSSN equations
  (477, appendix); a Z4-type system without damping is what our Z4c with kappa = 0 is, which is the
  one 2.4 below. [JUDGEMENT] The time profile also differs: P1's 128/256 curves start near 4e-12 at
  N = 0 and rise to the plateau by N about 0.7 (Fig. 8a, read), ours at P1's amplitude start at 4e-11
  (the second order of our initial slice, 2.6e-12 x 15.75) and relax; the initial slices differ
  (P1:488 item iii, the procedure of 2502.06783; ours core's slice), so the plateau is not a clean
  measure of the amplitude in either code.

## Entry 12 (2026-12-01T16:01Z): seed scatter of the early USR rows (runs E-20261201-152621-a6d5ea6, reading E-20261201-160044-bceeea9)

`seeds.json`, `fig_seeds.png` looked at (U0 lies on USF256 at all four dumps; U1 and U2 about 30 per cent
lower; P1's pixel values sit 10-20 per cent below U1, U2 times 3.97 for delta phi; P1's delta K stays flat
to N = 1.8 where ours falls after 1.8).
- U0 against USF256: delta phi/phi_b 68% 8.606e-6 (N 2.07) against 8.611e-6 (N 2.05); delta K/K_b
  4.200e-7 against 4.203e-7 (N 1.55). Prediction (within 10 per cent) HELD: the early-USR widths are set
  by the per-wave-vector draws of the |n| <= 16 modes, which 64^3 and 256^3 share.
- Seeds: max/min over U0, U1, U2 = 1.42-1.48 (delta phi), 1.44-1.53 (delta K) at the four dumps; U1 and
  U2 lie 27-35 per cent below U0. Neither branch of my criterion (> 1.7: within scatter; < 1.15: real)
  holds: the scatter is large but three seeds do not reach 1.7.
- P1 (pixel) / (seed x 3.97): U0 0.55-0.62 (as USF256), U1 0.83-0.86, U2 0.78-0.83 (delta phi at N
  about 2.0-2.07 and delta K at 1.55-1.8). With either other seed the early-USR rows sit where the SR
  end-time rows sit (0.87). Our USF256 realisation is the largest of the three in these rows.
- Reading [JUDGEMENT]: the early-USR deficit of the audit is mostly the realisation of the lowest modes
  (USF256's draw is on the high side), not a second discrepancy; what remains (0.78-0.86) is of the
  size of the SR end-time rows. The timing difference of the delta K peak (P1 later) is not explained.

## Entry 13 (2026-12-01T16:02Z): close

CHECK.md written (verdict in section 0; wording for the note in section 5; requests in section 6);
README.md lists every run with its disk use (about 3.1 GB on /data, all processor runs). Card time: none.
Cores: at most six of mine at once, except a development pass of band_read.py (seconds) while the six
64^3 tests ran (recorded here). Not done: the per-cell |H|/[H] band of S4/B4 against P1's Fig. 2 (needs a
rerun with dumps, about 30 min); P1's initial-slice construction (not in our code); more than three
seeds. Nothing pushed (helper rule); commits path-limited to tensor/audit_check and runs/.
