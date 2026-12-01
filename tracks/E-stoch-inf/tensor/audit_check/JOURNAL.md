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
