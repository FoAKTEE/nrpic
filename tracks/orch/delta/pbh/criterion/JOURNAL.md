# Journal: CRITERION, the collapse criterion on lattice peaks (PBH program on Delta)

Worktree `wt/pbh-criterion`, branch `delta/pbh-criterion` (from `delta/port` 7f53c3df8).
Predictions are written BEFORE the run that tests them; outcomes after; failures kept, never rewritten.
Debug passes are not results and are named as such. Labels: [DERIVED] here, [BACKGROUND] standard,
[JUDGEMENT], [ESTIMATE]; literature statements carry `\verify{}` and were written from memory (nothing fetched).

## Entry 0 (2026-12-04 12:50 CST): what was read, what the finding is, the plan

Read in full: AGENT_RULES.md; `th2/JOURNAL.md` (entries 0 to 7; run C = entry 5,
`orch-20261204-172246-046b69b`), `th2/scripts/{run_beta,th2_lat}.py`, `th2/results/beta_members_1e-2.json`
(structure); `m1/JOURNAL.md` entries 0, 1, 4 to 7, 12, 16, 17, `m1/scripts/m1_gauss.py`,
`m1/results/m1_build.json` (key `gauss`); `analysis/{compaction,peaks,threshold,abundance,ricci_compaction,
weights,make_shift}.py`; DESIGN 2 (all), 3.3, 14; `screen/JOURNAL.md` entries 0, 6 to 9, `screen/screen.py`
(set-up and reference route); `collapse/README.md` section 5 (the collapse leg measures, per peak, the critical
amplitude lambda_c of the family zeta -> lambda zeta).

**The finding to check (TH-2 entry 5).** 86 conditioned members, nu_t = 5.5 to 9, P_max = 1e-2: the pipeline
(find_peaks, polish, characterise, `threshold.classify(criterion="averaged")`) gives 54 (R0) to 67 (R3)
"collapsing" members with no trend in nu, probit widths 4 to 12. Stated cause: the non-linear averaged
compaction of the located peak sits at 0.39 to 0.42 (scatter 0.02 to 0.03) while its linear Cbar_l runs from
0.65 to 0.94.

**Two things I noticed while reading, before any run of mine.**

1. *The pipeline and the M1 agent average inside different radii.* `m1_gauss.profile_at` takes r_m = the first
   maximum of C_l(r) of the mean profile (r_m k_p = 2.44) and averages C inside it; `peaks.characterise` +
   `threshold.classify` average inside the radius that maximises the LINEAR average Cbar_l over r (for the
   Gaussian mean profile conditioned at r_0 that is r_0 itself, r_0 k_p = 2.89 [DERIVED: d cov(r, r_0)/dr =
   (1/2) d sigma^2/dr = 0 at r_0]). The literature's r_m is the maximum of C(r) \verify{Escriva, Germani,
   Sheth, arXiv:1907.13311: r_m is the location of the maximum of the compaction function and the average is
   taken inside it; Musco, arXiv:1809.02127 for r_m}. So "the averaged criterion, where it is known to work"
   (M1's mean profile) and "the averaged criterion as implemented" are not the same functional.

2. *On M1's own mean profile the crossing Cbar = 2/5 is almost a tangency* [DERIVED from three numbers of
   `m1_build.json`, key 1e-2/gauss/128/mean_profile, by hand]. The file gives Cbar at three amplitudes of the
   same profile: 0.38459 at nu = 6.8909 (its `shell` point), 0.39964 at 8.2870 (`shellq`), 0.40000 at 8.3790
   (`avg`). Slopes: d Cbar/d ln a = 0.0816 between the first two, 0.0325 between the last two. A parabola in
   ln a through the three has its maximum at a/a_c about 1.06 with Cbar_max about 0.401. The type-II amplitude
   of that profile is a/a_c = (4/3)/1.0608 = 1.257.
   Reason [DERIVED]: the areal weight is R^2 dR = r^2 e^{3 zeta} (1 - (3/4) C_l) dr. As C_l(r_m) -> 4/3 the
   weight of the shell where C is largest goes to zero, and e^{3 zeta} moves the weight to the centre where C
   is small. For a homogeneous core (C proportional to R^2 in areal radius up to R_m, the q -> infinity member
   of the basis of arXiv:1907.13311) the areal average is (3/5) C(r_m), which reaches 2/5 only AT the type-II
   limit C = 2/3: **2/5 = (3/5)(2/3) is the largest value the averaged compaction of a top-hat can take.**
   Profiles whose C(R) is as concentrated towards the edge as a top-hat or more can only touch 2/5, or never
   reach it. M1's critical profile has Cbar/C(r_m) = 0.400/0.639 = 0.626, against 0.600 for the top-hat and
   0.818 for the q = 1 basis profile [DERIVED: 3 e int_0^1 x^4 e^{-x^2} dx = 0.8177].

So I expect the finding to be TRUE and its cause to be a property of the criterion on these profiles, not a
bug and not lattice noise; and I expect the pipeline's radius to make it worse. Predictions below.

**Plan.** My own code (`criterion/scripts/crit_lib.py`): Fourier representation of a periodic map; maximum of
Cbar_l over (x, r) by a Newton iteration on the exact Fourier sum (value, gradient, Hessian analytic); profile
about the centre from shell sums with my own kernel formulas (derived in the file header); C from
(2/3)[1 - (1 + r zeta_bar')^2]; areal average by the trapezoid rule in the variable R^3 (signed, so a throat
needs no special case); the scaling family zeta -> lambda zeta evaluated on the same profile. A second,
kernel-free route (zeta sampled on spheres in real space by spline interpolation, radial derivative by a
spline) checks the definitions on a subset. From the pipeline I take only field synthesis (`th2_lat.Lattice`
for TH-2's members; the screen's twin for screened seeds) and `abundance.fit_probit` (a fit, not a criterion).
Nothing of `peaks.py`, `compaction.py`, `threshold.py` is called.

Runs (all registered, processor lane, 16 cores):
- **A** mean profile (deterministic): Cbar(lambda) for both radii and both weights, Gaussian and with the map.
- **B** TH-2's own 86 members (same seeds and nu_t, R0 and R3), member by member against its file.
- **C** 384 conditioned members, nu_t uniform on [5.0, 9.5], R0 and R3, Gaussian band |n| <= 32 and the same
  realisation truncated to |n| <= 16 (the cutoff test): every candidate criterion as a critical scale
  lambda_c (collapse iff lambda_c <= 1), probit in nu_t per candidate.
- **D** the screened members of `strata_m1_p1e-2.list` (upper strata), R3: lambda_c of every candidate; the
  list for C1.

Candidates (each returns lambda_c of a peak; "collapse" = lambda_c <= 1; all are evaluated at the same located
peak, the global maximum of Cbar_l[zeta] over (x, r), unless said):
- K0: the pipeline's decision at lambda = 1 (Cbar_areal(rbar) >= 2/5 and type I, or type II).
- A1: averaged, monotone: lambda_c = first lambda with Cbar_areal[lambda zeta](rbar) = 2/5, else the type-II
  scale lambda_II = (4/3)/max C_l ("type II collapses"). rbar = argmax_r Cbar_l.
- A2: the same inside r_sh = the radius of the largest C_l (M1's and the literature's r_m).
- B: shell, C(r_sh) >= delta_c(q), q with its factor (1 - 3C/2), solved for lambda (q grows with lambda);
  on the full profile (Bfull) and on the profile restricted to |n| <= 8 (B8) and <= 16 (B16).
- S587: C_l(r_sh) >= 0.8724 (delta_c = 0.587 fixed).
- L0: Cbar_l(x; r_0) maximised over x, threshold c_c = 0.883 (TH-2's variable; M1's Gaussian mean-profile value).
- L1: Cbar_l maximised over (x, r) (the peak's own scale), threshold 0.883.
- Z: the peak value of zeta against M1's critical zeta(0) = 0.8214.
- T2: type II alone, lambda_c = lambda_II.

## Entry 1 (2026-12-04 12:55 CST): predictions before the runs

Run A (mean profile, P_max = 1e-2, band 32, shell factors of the build):
- **P-CR-1 (M1's number, independently).** With r_m = first maximum of C_l and the areal weight: Cbar = 2/5 at
  a_c = nu_c sigma = 0.883 +- 0.005, r_m k_p = 2.45 +- 0.03, C(r_m) = 0.639 +- 0.004, zeta(0) = 0.821 +- 0.008.
  Refuted outside (then one of the two codes is wrong).
- **P-CR-2 (tangency).** On that profile Cbar(a) has its maximum between 0.4000 and 0.4040, at a/a_c between
  1.02 and 1.12, i.e. before the type-II amplitude 1.257 a_c; d ln Cbar/d ln a at a_c is below 0.12 (a linear
  functional has 1). Consequence: with the criterion value lowered by 2 per cent (0.392) a_c falls by more than
  8 per cent; raised by 2 per cent (0.408) there is NO crossing. Refuted if the maximum exceeds 0.41 or the
  slope at a_c exceeds 0.2.
- **P-CR-3 (the pipeline's radius on the mean profile).** Averaging inside r_0 instead of r_sh raises Cbar by
  0.015 to 0.04 at a_c [ESTIMATE: 3 (dR/R) (C - Cbar) with dR/R = 0.18 x (1 - 0.75 C_l) = 0.04 to 0.05 and
  C - Cbar = 0.2], so the crossing of 2/5 moves DOWN to a between 0.60 and 0.80 (nu between 5.7 and 7.6) and
  the maximum is between 0.415 and 0.45. Refuted if the crossing with r_0 is within 3 per cent of 0.883.
- **P-CR-4 (coordinate weight).** With the weight r^2 dr instead of R^2 dR the average at a_c is between 0.50
  and 0.58 and still rises with slope d ln/d ln a above 0.4: the plateau is made by the areal weight.

Run B (TH-2's members):
- **P-CR-5 (reproduction).** zeta_g at the centre equals the file's `zg0` to 1e-9 for all 86 (same members).
  My Cbar_l at the located maximum agrees with the file's `cbl` to 1e-4 and my areal average inside rbar with
  `cbar_nl` to 2e-3, for at least 80 of 86 members per rung (the rest: a different maximum chosen, counted).
  Hence the finding is REPRODUCED: R0 means of Cbar_areal(rbar) in half-sigma bins of nu_t all inside
  [0.38, 0.43], member scatter 0.015 to 0.035 per bin, slope of a straight-line fit against the peak's Cbar_l
  between 0.1 and 0.3 (so the scatter is worth +-0.1 to 0.2 in Cbar_l, more than one sigma in nu).
  K0 on the main peak alone: between 45 and 60 of 86 for R0 and 55 to 72 for R3 (the file counts any peak:
  54 and 67). Refuted if my numbers differ from the file's by more than 0.01 systematically (a bug in one
  code), or if the mean rises by more than 0.08 from the lowest to the highest bin.
- **P-CR-6 (it is the profile, not the lattice).** (a) The real-space route (spheres, splines) agrees with the
  Fourier route within 3e-3 in Cbar_areal on 8 members. (b) Each member's Cbar_areal lies within 0.03 of the
  MEAN-PROFILE curve Cbar(a; r_0) of run A evaluated at the member's own Cbar_l (mean residual within 0.012):
  the plateau of the members is the plateau of the mean profile. (c) Restricting the profile to |n| <= 16
  changes Cbar_areal by less than 0.006 rms (short modes are not the cause). (d) The coordinate-weighted
  average of the members rises with slope above 0.35 against Cbar_l. (e) The pipeline's "innermost maximum of
  C_l" is noise: for more than 30 per cent of the members it lies below 0.7 x the radius of the largest C_l.

Run C (384 members; probit of "lambda_c <= 1" against nu_t; R3 unless said):
- **P-CR-7 (widths).** K0: w_c above 2 (no threshold; possibly non-monotone). A1 (pipeline radius): 0.6 to 2.5,
  lambda_c bimodal (a cluster at the crossing, a cluster at lambda_II). A2: 0.4 to 1.5. Bfull: 0.3 to 0.8;
  B8: 0.15 to 0.4. S587: 0.2 to 0.5 (C_l at one radius carries the short modes). L0: below 0.12. L1: below
  0.15. Z: 0.15 to 0.4. T2: 0.2 to 0.5. Refuted for a candidate outside its range by more than a factor 1.5.
- **P-CR-8 (thresholds, R3, in nu of the Gaussian Cbar_l at the centre).** L0: 7.0 to 7.3 (TH-2: the R3 tail at
  0.883 is a Gaussian tail at 0.761, i.e. 7.22; the maximum over x lowers it a little). L1: 0.1 to 0.3 below
  L0. A2 where it has a threshold: 6.0 to 7.0 (M1's map on the mean profile: 6.33). Z: 6.7 to 7.1 [DERIVED:
  F^-1(0.8214) = 0.673, zeta_g(0)/a = 0.930 on the mean profile, so a = 0.723, nu = 6.87]. S587: 5.3 to 6.0.
  T2: 7.6 to 8.6. For R0: L0 8.2 to 8.4 (0.883/0.1054 = 8.38 less the maximum over x), S587 6.6 to 7.0.
- **P-CR-9 (sensitivity).** Across the candidates with w_c < 0.5 the amplitude for beta = 2.6e-15 (single-patch
  convention of TH-2: Q(nu_c/sqrt(1 + w_c^2)) = 2.6e-15, nu = 7.82, sigma proportional to sqrt(P_max)) spans a
  factor 1.6 to 2.6 in P_max (from S587 to T2), and log10 beta at 1e-2 spans 5 to 9 decades. Between the two
  that are defensible as central (L1 at 0.883 and A2/B8) less than a factor 1.35 in P_max.
- **P-CR-10 (cutoff).** Truncating the Gaussian band from 32 to 16 on the same realisation moves ln lambda_c
  of L0 and L1 by less than 0.5 per cent (rms), of S587 and T2 by 1 to 4 per cent (mean shift positive: less
  short power, smaller largest C_l), of Bfull by more than 3 per cent rms.

Run D: predictions written before it, in its own entry.

## Entry 2 (2026-12-04 12:52 CST, written up 18:05 after a forced stop of the session): outcome of run A

Debug pass before it (unregistered, NOT a result): `scripts/test_lib.py` on an analytic Gaussian bump on a
96^3 lattice at a sub-cell centre: kernels exact to 2e-15, Newton maximum to 1e-14 cells and 2e-9 in r, areal
average against an adaptive quadrature of the analytic profile to 1e-6 (at lambda 0.6, 1, 1.3), the kernel-free
sphere route to 6e-9. Run A: **`orch-20261204-185054-47b86ec`** (exit 0; scripts at 5e2b3c242;
`meanprofile.json`, `meanprofile_curves.npz`). Three shell tables give the same numbers to four digits: the
build's X_f in the bands 32 and 64, and the code's own lockstep record at N_f (`screen/inputs/..._Nf.modes`).
Band 32 unless said; a = nu sigma, sigma = 0.105376, r_0 k_p = 2.889.

**P-CR-1: PASSED.** Averaging inside r_sh (largest C_l): Cbar = 2/5 at a_c = 0.8849 (nu_c = 8.397; M1 8.379,
0.2 per cent, my radial grid is finer), r_sh k_p = 2.448, C(r_sh) = 0.6393, zeta(0) = 0.8232, q = 20.1. The M1
agent's number is right.

**P-CR-2: PASSED. On M1's own mean profile the criterion is a tangency.** max over amplitude of
Cbar_areal(r_sh) = **0.40065**, at a = 0.926 = 1.046 a_c, well before type II at a = 1.110; d ln Cbar/d ln a at
the crossing = **0.070**. Crossing amplitude against the criterion value:

| criterion value | 0.380 | 0.390 | 0.392 | 0.396 | 0.400 | 0.404 and above |
|---|---|---|---|---|---|---|
| a_c (Gaussian mean profile, r_sh) | 0.701 | 0.763 | 0.779 | 0.817 | 0.885 | no crossing |
| nu_c | 6.65 | 7.24 | 7.39 | 7.76 | 8.40 | (type II: 10.53) |

So the literature's stated accuracy of the averaged criterion (2 per cent \verify{arXiv:1907.13311: the
threshold of the averaged compaction is 2/5 "within 2 per cent" over the profiles tested}) is, on this profile,
anything between nu_c = 7.4 and "never before type II at 10.5": 12 decades of Q.

**P-CR-3: PASSED.** Averaging inside the pipeline's radius (r_0 = argmax_r Cbar_l, 18 per cent larger than
r_sh) gives Cbar = 0.4256 at the SAME amplitude (+0.026), so the crossing of 2/5 moves to **a = 0.644,
nu_c = 6.12** (27 per cent lower), slope there 0.39, maximum 0.4259 at a = 0.862. The pipeline's criterion and
the M1 agent's are different functionals and differ by 2.3 sigma in nu on the same noiseless profile.
TH-2's probit for R0 (5.8 +- 1.0) is this number.

**P-CR-4:** coordinate-weighted average at a_c: 0.540 (r_sh), 0.572 (r_0): inside the predicted 0.50 to 0.58.
Its slope: read from the curves in the analysis run (entry to come).

With the map applied to the spherical mean field (R3): the profile is LESS extreme (q = 8.2, C(r_sh) = 0.591,
close to a sinc profile's 0.587): Cbar_areal(r_sh) = 2/5 at a = 0.6668 (nu_c = 6.328: the M1 agent's 6.33),
slope 0.39, maximum 0.417 at a = 0.822, type II at 0.954. Criterion value 0.392 / 0.408: a_c = 0.634 / 0.709,
nu_c = 6.01 / 6.73 (a factor 110 in Q); at 0.42 no crossing.

Candidates on the mean profile (nu_c; band 32 / band 64 where they differ by more than 0.01):

| | K0=A1 (pipeline radius) | S587 | A2 (r_sh) | B (delta_c(q)) | Z | L1 | L0 | T2 |
|---|---|---|---|---|---|---|---|---|
| R0 | 6.12 | 6.89 / 6.92 | 8.40 / 8.42 | 8.28 / 7.86 | 8.38 | 8.38 | 8.38 | 10.53 / 10.57 |
| R3 | 5.32 | 6.25 | 6.33 / 6.38 | 6.82 / 6.76 | 6.87 | 7.24 | 7.27 | 9.06 |

(L0, L1, Z take their constants 0.883 and 0.8214 from the R0 column by construction.) B moves by 5 per cent
with the band on the Gaussian profile (q_lin = 2.45 against 1.97: the second derivative of C_l at its maximum
is fed by the k^-1 tail); the averages do not (0.3 per cent).

## Entry 3 (2026-12-04 18:25 CST): derivations made while the processor lane was down (no run)

The lane expired at 18:00 and its replacement (24996087) was still pending at 18:18; no step could be
started. What follows is algebra, labelled [DERIVED]; numbers quoted are those of run A.

1. **The average of the 2/5 criterion is over the areal radius, inside the radius of the maximum of C**
   [DERIVED, by reproducing the closed form]. With C(R) = C_m (R/R_m)^2 exp[(1 - (R/R_m)^(2q))/q] the average
   (3/R_m^3) int_0^R_m C R^2 dR equals C_m (3/2) e^(1/q) q^(5/(2q) - 1) gamma(5/(2q), 1/q) (substitute
   t = (R/R_m)^(2q)/q), and setting it to 2/5 gives delta_c(q) = (4/15) e^(-1/q) q^(1 - 5/(2q)) /
   gamma(5/(2q), 1/q): the published formula, and the series of `crit_lib.delta_c`. That family is
   C = (2/3) K(R) R^2 with K = K_0 exp[-(R/R_m)^(2q)/q] in the metric dR^2/(1 - K R^2), whose radial coordinate
   is the comoving AREAL radius. So the weight is R^2 dR with R = r e^zeta in the zeta gauge, and the radius is
   that of the largest C (r_sh here), not the radius where the averaged LINEAR compaction is largest.
   \verify{Escriva, Germani and Sheth 2020, arXiv:1907.13311: the basis K(r) = A exp[-(r/r_m)^(2q)/q], the
   average over the areal volume inside r_m, and the value 2/5}. This settles TH-2's open question "which
   radius, which average" in favour of the M1 agent's reading and against `peaks.characterise`'s radius.
2. **2/5 is the top of the range, not a generic value** [DERIVED]. The q -> infinity member is C = C_m
   (R/R_m)^2 (constant K: a cap of a closed Friedmann model), average (3/5) C_m. It reaches 2/5 only at
   C_m = 2/3, the type-II limit. For any profile the average is C_m times a shape factor
   f = <C/C_m>_areal, with f = 3/5 for the uniform cap and f > 3/5 only if C/R^2 falls outwards inside R_m.
   A crossing of 2/5 needs C_m >= (2/5)/f. As the profile approaches type II the weight of the shell where
   C is largest goes to zero: dR/dr = e^zeta (1 - 3 C_l/4), and dC/dC_l = 1 - 3 C_l/4 too. So under
   zeta -> lambda zeta both the integrand at r_sh and its weight stall, f FALLS with lambda, and
   Cbar(lambda) has a maximum before type II. Run A: maximum 0.4007 (Gaussian mean profile), 0.4171 (with the
   map). A profile whose maximum is below 2/5 is declared stable at every type-I amplitude.
3. **The shell criterion near type II** [DERIVED]. With eps = 1 - 3 C_l(r_sh)/4: C_m = (2/3)(1 - eps^2), the
   non-linear shape parameter is q = q_lin / [(1 - 3C_l/8)(1 - 3C_l/4)] = 2 q_lin / [eps (1 + eps)], and
   delta_c(q) = (2/3)(1 - 1/q + 3/q^2 + O(q^-3)) (expand the incomplete gamma function). C_m = delta_c(q) gives
   eps_c = 1/(2 q_lin - 1) at leading order: **the threshold of C_l is a function of q_lin alone, C_l,c =
   (4/3)[1 - 1/(2 q_lin - 1)], the crossing is transversal (it exists for every q_lin > 1), and all of the
   shape dependence is in one second derivative.** With the next order and q_lin = 2.454: eps_c = 0.209,
   C_l,c = 1.055; run A found 1.048 (C_l(r_sh) = 1.0631 at a = 0.8849, B at a = 0.8726). Doubling the band
   changes q_lin from 2.45 to 1.97 and B's nu_c from 8.28 to 7.86 (run A): B is sharp in amplitude and NOT
   cutoff-safe; A2 is cutoff-safe (8.40 against 8.42) and flat. Neither is both.
4. **The criterion's own tolerance in decades** [DERIVED from run A and TH-2's slopes]. Criterion values
   0.392 to 0.408 (the 2 per cent of item 1's reference, \verify{same paper}) are, on M1's mean profiles,
   a_c = 0.634 to 0.709 with the map (-5.0, +6.3 per cent) and 0.779 to "type II at 1.110" without. With
   d log10 beta / d ln c_c = -19 (R3) and -31 (R0) at 1e-2 (TH-2): +1.0 / -1.2 decades for R3; +3.9 / at
   least -7.0 decades for R0. This is before any lattice effect and is the floor of what a compaction
   criterion can say for this spectrum without a collapse run.

## Entry 4 (2026-12-04 18:30 CST): runs B and C started; predictions for run D (before it)

Lane back at 18:23. Debug pass (unregistered, NOT a result; 4 members of each set on 4 cores) to exercise
`run_members.py`, which had never been executed. What I saw in it and cannot unsee: TH-2's first four members
come out equal to its file to 5 digits; the four screened members of stratum 8 that were drawn have my
nu_max equal to the strata file's `s_full` to 1e-6, X = 0.84 to 0.90, rbar = 0.45 to 0.65, and
lambda_c(A2 on |n| <= 8) = 0.84 to 0.87. Run B: `orch-20261205-002631-c2f7193` (exit 0); run C started 18:28.
Their outcomes: next entry, from the registered analysis run.

Run D: the screened members of `screen/results/strata_m1_p1e-2.list`, strata 5 to 8 (4 x 32 seeds, full
s = 4.76 to 7.38), the code's own Gaussian draw (`weights.draws_twin`, sign -1) through the map (R3), the
global maximum of Cbar_l[zeta] over centre and radius, every candidate's lambda_c. Predictions:
- **P-CR-11 (the field is the member's).** My max_x Cbar_l,G(x; r_0)/sigma equals `s_full` of the strata file
  to 1e-5 for all 128. Refuted otherwise (then nothing below is about the listed members).
- **P-CR-12 (the peak's own scale).** rbar k_p between 1.7 and 3.1 with a median BELOW the screening radius
  (r_0 k_p = 2.89; the maximum over r of an unconditioned draw picks smaller radii); X/(sigma s_full)
  between 1.05 and 1.55 (the map and the maximum over r). No trapped cell (zeta_g >= 2) in any member.
- **P-CR-13 (who collapses).** Members with lambda_c <= 1, by stratum (5, 6, 7, 8), of 32 each:
  L1 with the R3 mean-profile constant (X >= 0.7558): 0-10, 8-24, 24-32, 30-32.
  A2 on the |n| <= 8 profile: 0-6, 4-18, 18-30, 28-32.
  L1 with the Gaussian constant 0.883: 0, 0-3, 1-10, 6-20.
  Type II on the |n| <= 8 profile: 0 to 2 in all.
- **P-CR-14 (the ambiguous range).** Members on which the four candidates A2(|n|<=8), B(|n|<=8), L1(0.7558),
  Z(R3 mean-profile constant) do not all agree: between 15 and 50 of 128, most of them in strata 6 and 7.
  Member-to-member scatter of ln[lambda_c(A2,8)/lambda_c(L1)]: 2 to 6 per cent; of ln[lambda_c(Z)/
  lambda_c(L1)]: 4 to 12 per cent. Refuted if fewer than 8 are ambiguous (then the list for C1 cannot
  discriminate and must be built differently).

## Entry 5 (2026-12-04 18:56 CST): a relay from the collapse leg; my own derivation of its three coefficients, before reading its

Runs C (`orch-20261205-002931-5979f6b`), D (`orch-20261205-004620-803fdae`) and the analysis
(`orch-20261205-004945-fa1705c`) are done; their outcomes are entry 7. Before writing them up, a message
from the orchestrator: the collapse leg found that on a lattice peak the compaction depends on how the
average is taken (reader: angular mean of zeta, then C_l - 3 C_l^2/8; geometric: area-weighted mean Ricci
scalar, `analysis/ricci_compaction.py`; density and conformal factor averaged separately,
`collapse/nr_member_id.py`), and reads it as: the coordinate, area and proper-volume means of the
3-curvature are -10, -2, +2 times <|grad zeta|^2>. I am asked to re-derive the three coefficients without
reading its derivation, and to say whether "no threshold on the averaged criterion" survives under each
weighting. I have NOT opened collapse/JOURNAL entries 13 to 15 or README section 13 at this point; from the
collapse leg I have read only README sections 0 to 8 (this morning) and, just now, the docstring and code of
`analysis/ricci_compaction.py` (the definition of the geometric construction, not a derivation).

**Derivation [DERIVED].** gamma_ij = e^(2 zeta) delta_ij = psi^4 delta_ij with psi = e^(zeta/2). In three
dimensions R = -8 psi^-5 lap psi, and lap psi = e^(zeta/2) (lap zeta / 2 + |grad zeta|^2 / 4), so

    R = -e^(-2 zeta) (4 lap zeta + 2 |grad zeta|^2).

On the torus, for a weight e^(p zeta): int e^(p zeta) R = -int e^((p-2) zeta) (4 lap zeta + 2 |grad zeta|^2),
and int e^(s zeta) lap zeta = -s int e^(s zeta) |grad zeta|^2 (one integration by parts, no boundary), hence

    int e^(p zeta) R d^3x = (4p - 10) int e^((p-2) zeta) |grad zeta|^2 d^3x        (exact, any amplitude).

- coordinate mean (p = 0): <R> = **-10** <e^(-2 zeta) |grad zeta|^2>;
- area weight (p = 2): <e^(2 zeta) R> / <e^(2 zeta)> = **-2** <|grad zeta|^2> / <e^(2 zeta)> (the Laplacian
  integrates to zero: no approximation);
- proper-volume weight (p = 3): <e^(3 zeta) R> / <e^(3 zeta)> = **+2** <e^zeta |grad zeta|^2> / <e^(3 zeta)>.

The three numbers -10, -2, +2 are right, as exact statements with the weights shown; at leading order all
three multiply the same <|grad zeta|^2>. The sign changes at p = 5/2. For a spherical profile the same
identity is the statement that C(r) = (1/3R) int_0^R R[gamma] R'^2 dR' = (2/3)[1 - (1 + r zeta')^2] with the
AREAL element R^2 dR = e^(3 zeta)(1 + r zeta') r^2 dr (I checked the total derivative term by term): the
measure that makes the mass excess a boundary term is neither the coordinate, nor the area, nor the proper
volume one, and for non-spherical data no shell-by-shell measure does it. The box-mean density on the
constant-mean-curvature slice follows from the Hamiltonian constraint with 16 pi G rho_b = 6 H^2:
<delta> = <R>/(6 H^2) = -(5/3) <e^(-2 zeta)|grad zeta|^2>/H^2, the collapse leg's checked number.
Honesty about the order: I did this derivation before writing any expectation down, so there is no
prediction to score for it; the result agrees with the relayed coefficients.

**What it means for a lattice peak** [DERIVED]. With the angular mean zbar(r) and the angular variance of
the gradient, D(r) = <|grad zeta|^2>_shell - zbar'(r)^2 >= 0 (all multipoles above the monopole and all
radial structure that averages out of zbar), the area-weighted shell mean of e^(2 zeta) R is the reader's
integrand minus 2 D(r): to leading order the geometric compaction is the reader's less
(2/9) <D> R^2, and a coordinate-weighted density gives about -(10/9) <D> R^2 before the correlation terms.
D is fed by k^2 P(k): by the SHORT modes. This is the same disease as the tangency of entry 2 and the
q_lin of entry 3, in a second place: every non-linear compaction of a lattice peak contains the short
modes at second order with a weight that depends on the construction.

## Entry 6 (2026-12-04 19:01 CST): the three constructions on my members: definitions, an identity, predictions (before run E)

Read after entry 5 was committed: collapse/README sections 12 and 13 and `collapse/scripts/check_id.py`
`compaction_from_data` (definitions only). The three constructions, all with the same outer form
C_X(r) = (1/(3 R_X)) int_0^r <R[gamma]>_X R_X^2 dR_X (on the constant-mean-curvature slice the density is
R[gamma]/(6 H^2) at leading order, so 2 H^2 int delta R^2 dR / R is this):
- **reader (R)**: R[gamma] of the angular mean zbar(r), R_R = r e^zbar; closed form (2/3)[1 - (1 + r zbar')^2].
  Everything in entries 0 to 4, TH-2's run and `peaks.characterise`/`threshold.classify` use THIS one.
- **geometric (G)**: area-weighted shell mean <e^(2 zeta) R>/<e^(2 zeta)> = -(4 <lap zeta> + 2 <|grad zeta|^2>)
  / <e^(2 zeta)>, R_A = r <e^(2 zeta)>^(1/2) (`analysis/ricci_compaction.py`, DESIGN (2.5)).
- **separate (S)**: plain shell mean of R[gamma] (of the density), R_S = r e^zbar (`check_id.py`).

**An identity for the quasi-local mass [DERIVED].** The Hawking mass of the coordinate sphere on a slice
with K = -3H gives the compaction (2/3)[1 - (1/16 pi) oint H_S^2 dA] (DESIGN 13.4). For gamma = e^(2 zeta)
delta the mean curvature of the coordinate sphere is H_S = 2 e^(-zeta) (1/r + d_r zeta) and dA = e^(2 zeta)
r^2 dOmega, so (1/16 pi) oint H_S^2 dA = <(1 + r d_r zeta)^2>_shell and

    C_Hawking(r) = (2/3)[1 - (1 + r zbar')^2] - (2/3) r^2 Var_shell(d_r zeta)     (exact).

The reader's value is an UPPER bound of the Hawking compaction of the same sphere; the deficit is the
angular variance of the radial gradient, (1/3) <D> for isotropic short modes, i.e. (2/9) <D> r^2: the same
leading term as the area-weighted Ricci mean. So G is the construction with a quasi-local-mass meaning, and
its deficit against R measures how wrinkled the coordinate sphere is in the physical geometry, not a
smaller mass inside a round surface. I do not compute C_Hawking in run E (it needs the l = 2 shell
projections of grad zeta grad zeta); G stands for it.

**Run E**: the 384 members of run C again (same seeds, both rungs, band 32), at the centre, rbar and r_sh
that run C found with R; the angular means of e^(2 zeta), lap zeta, |grad zeta|^2 and R[gamma] by the same
Fourier-shell route (derivatives spectral); C_R, C_G, C_S and their areal averages
A_X(r) = (1/R_X^3) int C_X d(R_X^3) at lambda = 1; the same with the box mean of the curvature removed
under the construction's own weight (C_G', C_S'); the same on the field low-passed to |n| <= 8.
Predictions (an estimate of the box mean <|grad zeta|^2> of 1.3 to 1.6 at P_max = 1e-2 is inferred from the
relayed numbers of the collapse leg's test peak: 0.107 - 0.072 at r = 0.32; I have not measured it):
- **P-CR-15 (identities on the lattice).** mean(R)/mean(e^(-2 zeta)|grad zeta|^2) = -10 and
  mean(e^(3 zeta) R)/mean(e^zeta |grad zeta|^2) = +2 within 2 per cent for every member (products on the
  128^3 mesh alias a little for the mapped field); the trapezoid form of C_R equals the closed form to 2e-3.
  Box mean <|grad zeta|^2> between 1.0 and 2.0 (R0), larger by 5 to 30 per cent for R3.
- **P-CR-16 (full field, as is).** At r_sh: C_G - C_R between -0.06 and -0.18 (mean over members, R0) and
  -0.10 to -0.30 (R3); C_S - C_R between -0.3 and -0.9 (R0). Averages: A_G(r_sh) mean between 0.27 and
  0.34 (R0), 0.20 to 0.33 (R3); fewer than 5 per cent (R0) and 12 per cent (R3) of the members have
  A_G >= 2/5 at r_sh or at rbar; no member has A_S >= 2/5. So with G or S "no threshold" turns into "no
  collapse in the sampled range": the plateau stays (slope of A_G against X below 0.15) and sinks.
- **P-CR-17 (box mean removed).** C_G' - C_R at r_sh: |mean| below 0.03 for R0; -0.02 to -0.12 for R3
  (the gradient energy is larger near the peak after the map). A_G'(r_sh) has R0 bin means inside
  [0.33, 0.42] at every nu_t, slope against X below 0.15, and the probit of "A_G' >= 2/5" is wider than
  1.5: **the finding survives under G' as under R**. A_S': members scatter by more than 0.05 (rms) about R.
- **P-CR-18 (smooth field, |n| <= 8).** The constructions come closer: C_G - C_R at r_sh(8) between -0.01
  and -0.04, C_S - C_R between -0.05 and -0.20 (box mean kept). "A_X >= 2/5 inside r_sh(8)" has a probit
  width below 0.7 under R and G for both rungs, nu_c(G) above nu_c(R) by 0.1 to 0.6; under S the threshold
  rises by more than 0.8 or leaves the sampled range.
Refuted: the identities by more than 5 per cent (then my derivation or my spectral code is wrong); P-CR-16
if more than a quarter of the members reach 2/5 under G; P-CR-17 if G' has a probit width below 1.

## Entry 7 (2026-12-04 19:05 CST): outcomes of runs B, C, D (analysis run `orch-20261205-004945-fa1705c`)

Runs: B `orch-20261205-002631-c2f7193` (86 members of TH-2), C `orch-20261205-002931-5979f6b` (384
conditioned members, nu_t 5.0 to 9.5, both rungs, Gaussian band 32 and the same realisation cut to 16),
D `orch-20261205-004620-803fdae` (128 screened seeds, R3). All numbers below are printed by the analysis
run (scripts at 9cb35fec0); construction everywhere: the READER's (angular mean of zeta, entry 6).
Figures looked at (all five PNGs of the analysis run opened): `fig_meanprofile`, `fig_repro`,
`fig_candidates`, `fig_lambda`, `fig_profiles`; two have colliding labels and are redrawn in analysis 2.

### Run A, the open item of entry 2
**P-CR-4: PASSED.** d ln/d ln a at the A2 crossing, Gaussian mean profile: coordinate weight 0.495 (inside
r_sh), 0.454 (rbar); areal weight 0.070 and -0.049. With the map: 0.727, 0.664 against 0.388, 0.313. The
plateau is made by the areal weight. New: on the Gaussian mean profile Cbar_areal(r_sh) >= 2/5 holds ONLY
for a in [0.885, 0.968] (nu 8.40 to 9.19); from 9.19 to the type-II amplitude (10.53) the profile is
BELOW 2/5 again (0.389 at type II). The averaged criterion is not monotone in the amplitude.

### Run B: the finding is REPRODUCED
- zeta_g(0) equals TH-2's `zg0` exactly (max difference 0.0) for all 86: the same members.
- Same peak as the file (X within 1e-4): 80 of 86 (R0), 79 of 86 (R3); on those max |dX| 2e-11 / 4e-7,
  max |d Cbar| 3e-6 / 1.4e-4, max |dr/r| 2e-6 / 4e-4. Members with |d Cbar| > 2e-3: 5 / 6 (my code takes
  the global maximum over centre and radius; the file's peak is another one there).
- R0: Cbar(rbar) >= 0.4 for 54 of 86 (file: 54 events), type II 0. R3: 58, type II 12 (file 12), K0 on the
  main peak 65 (file: 67 with any peak, 60 main peaks >= 0.4).
- R0 bin means of Cbar(rbar), nu_t 5.5 to 9 in halves: 0.395, 0.401, 0.412, 0.413, 0.408, 0.418, 0.409
  (file: 0.395, 0.400, 0.412, 0.414, 0.408, 0.419, 0.409); member scatter 0.021 to 0.033; largest 0.462.
  Probit of K0: nu_c 5.81, w_c 4.36 (TH-2: 5.8, 4.4). Slope of Cbar against the peak's X: **0.070** (R0),
  -0.014 (R3).
- The real-space route (spheres, quintic splines) on 8 members: max |d Cbar| 3e-6.

**P-CR-5: the reproduction PASSED; two sub-items FAILED.** (i) "at least 80 of 86 per rung on the same
peak": R3 has 79. (ii) "slope against X between 0.1 and 0.3": it is 0.07 and -0.01, flatter than I said.
Not a bug in either code: two independent implementations agree to 1e-6 on the same peak.
**P-CR-6:** (a) PASSED (3e-6). (b) FAILED as stated: the members follow the mean-profile curve only on
average (R0 mean residual -0.009, inside 0.012) but scatter about it by 0.024 (R0) and 0.038 (R3), largest
0.076 and 0.11, and R3 sits 0.019 below it; I had said every member within 0.03. The scatter is as large as
the whole excursion of the mean curve above 2/5 (0.026). (c) R0 PASSED (0.0023 rms for |n| <= 16), R3
FAILED (0.011); and cutting to |n| <= 8 RAISES Cbar by 0.023 on average (rms 0.032 / 0.044): the modes
with 8 < |n| <= 16 matter, I had said short modes do not. (d) R0 PASSED (0.36), R3 FAILED (0.27; in logs
0.54 and 0.44). (e) FAILED: the innermost maximum of C_l lies below 0.7 r_sh for 21 per cent (18 of 86;
22 and 28 per cent of run C's 384 for R0 and R3), not "more than 30".

### Run C: every candidate on the same 384 members
Probit of "lambda_c <= 1" against nu_t; nu_eff = nu_c / sqrt(1 + w_c^2); Q the Gaussian tail;
P(f=1) = 1e-2 (nu_eff/7.822)^2 (TH-2's single-patch convention, Q = 2.6e-15). Band 32.

| candidate | R0 nu_c | R0 w_c | R0 P(f=1) | R3 nu_c | R3 w_c | R3 nu_eff | R3 log10 Q | R3 P(f=1) |
|---|---|---|---|---|---|---|---|---|
| K0: pipeline decision (Cbar(rbar) >= 2/5 or type II) | 6.11 | 3.55 | - | 4.77 | 3.24 | 1.41 | -1.1 | - |
| A1: first crossing of 2/5 inside rbar | 6.16 | 2.45 | - | 5.13 | 2.04 | 2.26 | -1.9 | - |
| A2: the same inside r_sh (M1, literature) | 8.75 | 2.28 | - | 6.78 | 1.86 | 3.21 | -3.2 | - |
| A2 on the profile of |n| <= 16 | 9.09 | 2.00 | - | 7.00 | 1.68 | 3.57 | -3.8 | - |
| **A2 on the profile of |n| <= 8** | 7.05 | 0.33 | 7.3e-3 | 6.03 | 0.43 | 5.54 | -7.8 | 5.0e-3 |
| B: C(r_sh) >= delta_c(q), full profile | 8.41 | 0.90 | 6.4e-3 | 7.13 | 0.63 | 6.03 | -9.1 | 5.9e-3 |
| B, |n| <= 16 | 7.71 | 0.50 | 7.8e-3 | 6.44 | 0.66 | 5.38 | -7.4 | 4.7e-3 |
| **B, |n| <= 8** | 7.19 | 0.28 | 7.9e-3 | 6.22 | 0.47 | 5.62 | -8.0 | 5.2e-3 |
| S587: C(r_sh) >= 0.587, full profile | 6.24 | 0.55 | 4.9e-3 | 5.52 | 0.45 | 5.04 | -6.6 | 4.2e-3 |
| **S587, |n| <= 8** | 7.40 | 0.28 | 8.3e-3 | 6.34 | 0.48 | 5.71 | -8.2 | 5.3e-3 |
| L0: max_x Cbar_l(x; r_0) >= 0.883 | 8.19 | 0.08 | 1.09e-2 | 7.08 | 0.26 | 6.84 | -11.4 | 7.7e-3 |
| L1: max_(x,r) Cbar_l >= 0.883 | 8.17 | 0.15 | 1.07e-2 | 6.97 | 0.36 | 6.56 | -10.6 | 7.0e-3 |
| **L1 with the rung's mean-profile constant** (0.885 / 0.756) | 8.20 | 0.10 | 1.09e-2 | 5.87 | 0.37 | 5.51 | -7.7 | 5.0e-3 |
| Z: zeta peak >= mean-profile value | 7.02 | 0.80 | 4.9e-3 | 4.69 | 0.83 | 3.62 | -3.8 | 2.1e-3 |
| T2: type II, full profile | 10.4 (3 hits) | 0.71 | 1.2e-2 | 8.54 | 0.43 | 7.85 | -14.7 | 1.01e-2 |
| T2, |n| <= 8 | none | - | - | 9.16 | 0.32 | 8.73 | -17.9 | 1.25e-2 |

K0's collapse fraction by half-unit bins of nu_t from 5.0: R0 9/43, 17/42, 26/43, 32/43, 31/42, 30/43,
32/43, 33/42, 28/43; R3 24/43, 28/42, 27/43, 36/43, 32/42, 31/43, 32/43, 39/42, 43/43. For the Gaussian
rung it saturates at about three quarters and FALLS in the last bin: with 384 members the absence of a
threshold is a measured shape, not a small-sample accident.

What the members look like (band 32, R0 / R3): largest Cbar_areal(r_sh) over the scaling family below type
II: 0.393 +- 0.037 / 0.403 +- 0.043; **207 / 171 of 384 members never reach 2/5 at any type-I amplitude**
(inside rbar: 97 / 72). q_lin of the full profile 4.6 +- 2.4 / 3.9 +- 2.1 (mean profile: 2.45); of the
profile of |n| <= 8: 1.17 +- 0.10 / 1.15 +- 0.07 (a sinc has 1.38); there 383 of 384 cross 2/5.
The largest C_l of the full profile exceeds that of the |n| <= 8 profile by 0.127 +- 0.065 / 0.110 +- 0.074.
r_sh/rbar = 0.856 +- 0.046 / 0.845 +- 0.056; rbar k_p = 2.86 +- 0.18 / 2.69 +- 0.21.

X at threshold, X_c = lambda_c X, where a crossing exists: A2 on |n| <= 8: geometric mean **0.778 (R0),
0.765 (R3)**, member scatter 3.4 / 3.2 per cent, reduced to 1.4 per cent by a linear fit on three
cutoff-safe shape ratios (Cbar_l at 0.7 rbar and 1.2 rbar, zeta(0), all over X). A2 on the full profile:
0.739 / 0.703 with scatter 11 per cent among the 177 / 213 that cross at all.

Cutoff (Gaussian band 16 against 32 on the same realisation; mean and rms of d ln lambda_c; decisions
changed of 384; R0 / R3): L1 +0.7 / +0.7 per cent, rms 1.3 / 1.2, changed 7 / 8 (3 / 5 with the rung
constant); A2 on |n| <= 8: -0.1, rms 0.6 / 0.8, changed 7 / 1; B on |n| <= 8: -0.1, rms 0.6 / 0.8, 6 / 6;
S587 on |n| <= 8: -0.2 / -0.1, rms 0.6 / 0.8, 2 / 2; A2 full: +4.2 / +3.6, rms 12 / 16, changed 38 / 46;
B full: -8.0 / -11.0, rms 13 / 16, changed 75 / 65; S587 and T2 full: +2.8 / +2.9, rms 5.0, changed 26 / 24;
Z: +6.1 / +8.1, changed 42 / 35; K0: 17 / 39.

**P-CR-7 (widths, R3): 5 of 10 inside the range.** K0 3.24 (said above 2: PASSED). A1 2.04 (0.6 to 2.5:
PASSED). A2 1.86 (0.4 to 1.5: FAILED, wider). B full 0.63 (PASSED). B8 0.47 (0.15 to 0.4: FAILED). S587
0.45 (PASSED). **L0 0.26 (said below 0.12: FAILED, refuted by my own factor 1.5). L1 0.36 (below 0.15:
FAILED, refuted). Z 0.83 to 0.96 (0.15 to 0.4: FAILED, refuted).** T2 0.43 (PASSED). What I had wrong: I
took a linear functional of zeta to be sharp in nu_t. It is for the Gaussian rung (0.08, 0.10 to 0.15); with
the map the non-linear zeta scatters against the Gaussian height (sd of ln lambda_c at fixed nu_t 0.043 to
0.048), and 0.26 is the FLOOR of w_c in this conditioning variable for any criterion: no candidate can be
sharper against nu_t than max_x Cbar_l(x; r_0) itself. Z: the largest lattice value of zeta near the peak
is not the centre of the angular-mean profile; it carries the short modes.
**P-CR-8 (thresholds): 5 of 8.** R3: L0 7.08 (7.0 to 7.3: PASSED); L1 0.10 below L0 (0.1 to 0.3: PASSED);
A2 6.78 with no real threshold, on |n| <= 8 6.03 (6.0 to 7.0: PASSED); Z 5.07 (6.7 to 7.1: FAILED); S587
5.52 (PASSED); T2 8.54 (PASSED). R0: L0 8.186 (8.2 to 8.4: FAILED by 0.014); S587 6.24 (6.6 to 7.0:
FAILED, the largest C_l of a noisy profile is biased upwards by 0.13).
**P-CR-9: the span PASSED, the central pair FAILED.** Candidates with w_c < 0.5 (R3): P(f=1) from 4.2e-3
(S587) to 1.01e-2 (T2), a factor 2.4 (said 1.6 to 2.6), log10 Q from -6.6 to -14.7, 8.1 decades (said 5 to
9); with T2 on |n| <= 8 a factor 3.0. L1 at 0.883 against A2/B on |n| <= 8: 7.0e-3 against 5.0e-3 and
5.2e-3, factors 1.40 and 1.36 (said below 1.35).
**P-CR-10: FAILED for the linear candidates.** L0, L1: rms 1.0 to 1.3 per cent, mean +0.6 to +0.7 (said
below 0.5 rms): the modes 16 < |n| <= 32 carry 0.7 per cent of X. S587, T2: mean +2.8 per cent (said 1 to
4, positive: PASSED), rms 5.0. B full: rms 13 to 16 per cent (said above 3: PASSED).

### Run D: the screened members
**P-CR-11: PASSED.** max |my nu_max - `s_full`| = 6e-15 over the 128: the fields are the listed members'.
**P-CR-12: range FAILED, rest PASSED.** rbar k_p from 1.79 to 3.52 (said 1.7 to 3.1), median 2.57 (below
2.89: PASSED); X/(sigma s_full) from 1.06 to 1.36 (PASSED); no trapped cell (PASSED); 3 of 128 Newton
searches not converged (flagged NC, not used below).
**P-CR-13: 9 of 12 cells.** lambda_c <= 1 by stratum (5, 6, 7, 8) of 32: L1 with 0.7558: 0, 6, 27, 32
(said 0-10, 8-24, 24-32, 30-32: stratum 6 below my range); A2 on |n| <= 8: 0, 3, 27, 32 (said 0-6, 4-18,
18-30, 28-32: stratum 6 below); L1 with 0.883: 0, 0, 0, 8 (said 0, 0-3, 1-10, 6-20: stratum 7 FAILED);
type II on |n| <= 8: none (PASSED). Also: B on |n| <= 8: 0, 2, 24, 32; S587 on |n| <= 8: 0, 0, 11, 32; A2 on
the full profile: 7, 10, 21, 20 (no order in the strata); pipeline radius A1: 16, 28, 27, 29.
**P-CR-14: count FAILED, scatter PASSED.** Among {A2(8), B(8), L1(0.7558), Z} 69 members are "ambiguous"
(said 15 to 50), but only because Z says "collapse" for 125 of 128: Z is not a criterion (see P-CR-7) and
I drop it. sd of ln[lambda_c(A2,8)/lambda_c(L1)] = 3.7 per cent (said 2 to 6), mean +0.4; B(8) against L1:
3.7 per cent, mean +1.8; Z against L1: 10.9 per cent, mean -27. The ambiguous range and the list for the
collapse leg: entry 9, after analysis 2 counts them without Z.

## Entry 8 (2026-12-04 19:20 CST): outcome of run E (P-CR-15 to 18); the finding under each weighting; the two derivations compared

Run E: `orch-20261205-010334-99ef62b` (16 cores, 230 s; `scripts/run_weightings.py`; the 384 members of run C,
regenerated, max |zg0 - run C| = 0; table in `results/runE_weightings_run.log`). Figure:
`fig/fig_weightings.png` (looked at: five curves per panel, the reader's black curve on the 2/5 line in the
upper panels and the plain shell mean far below and, with the box mean removed, far above; in the lower
panels the reader and the geometric curves lie on each other).

| Clause | Outcome |
|---|---|
| P-CR-15 identities | HOLD exactly: -10.0000 and +2.0000 for every member, both rungs, both bands (no aliasing at four digits). Closed form against quadrature: 1.8e-4 (R0), 3.8e-4 (R3): HOLDS. Box mean <\|grad zeta\|^2> = 1.540 +- 0.012 (R0): HOLDS. R3: 1.566 +- 0.014, larger by 1.7 per cent, not 5 to 30: **FAILS** (the box mean is the typical field, not the peak). On \|n\| <= 8: 0.260 and 0.266: the modes 8 < \|n\| <= 32 carry 83 per cent of the gradient energy. |
| P-CR-16 full field, as is | C_G - C_R at r_sh: -0.066 +- 0.018 (R0, HOLDS at the edge), -0.090 +- 0.024 (R3, **FAILS** narrowly: -0.10 to -0.30). C_S - C_R: -0.333 +- 0.088 (R0, HOLDS; R3 -0.432). Mean A_G(r_sh): 0.348 (R0) and 0.342 (R3): both **FAIL** narrowly on the high side (0.27 to 0.34; 0.20 to 0.33). Members with A_G >= 2/5: R0 31 of 384 at r_sh (8 per cent) and 77 at rbar (20): **FAILS** (below 5 per cent); R3 34 (9 per cent, HOLDS) and 50 (13.0, **FAILS** narrowly). No member with A_S >= 2/5 at any radius, both rungs: HOLDS. Slope of A_G against X: 0.158 at r_sh (R0, **FAILS** narrowly: below 0.15), 0.146 at rbar, 0.051 and 0.005 (R3). Not refuted (the stated condition was a quarter of the members). |
| P-CR-17 box mean removed | C_G' - C_R at r_sh: +0.124 +- 0.032 (R0), +0.104 +- 0.038 (R3): **FAILS, sign wrong for both**. A_G'(r_sh) bin means 0.418 to 0.498 (R0): **FAILS** (inside [0.33, 0.42]); slope 0.219 (R0, **FAILS**), 0.121 (R3). Probit of "A_G' >= 2/5": R0 nu_c 4.70 +- 0.29, w_c 1.44 (**FAILS** narrowly: wider than 1.5), 347 of 384 above; R3 nu_c 2.9 +- 1.1, w_c 4.1 (HOLDS), 324 above. Not refuted (the condition was a width below 1). A_S': every member above 2/5; sd of C_S' - C_R 0.16 to 0.19: HOLDS. |
| P-CR-18 smooth field | C_G - C_R at r_sh(8): -0.0045 +- 0.0030 (R0), -0.0027 +- 0.0038 (R3): **FAILS on the good side** (-0.01 to -0.04). C_S - C_R: -0.026, -0.023: **FAILS on the good side** (-0.05 to -0.20). Probit widths of "A_X >= 2/5 inside r_sh(8) at the member's own amplitude": R0 0.326 (R), 0.334 (G): HOLDS. R3: 2.47 (R), 1.79 (G): **FAILS** (see below). nu_c(G) - nu_c(R) = +0.003 (R0): **FAILS on the good side** (0.1 to 0.6). Under S: +0.58 (R0; **FAILS** narrowly: more than 0.8). |

Why my estimates were off [DERIVED after the run, order of magnitude only, not checked by a run]. (a) The
local deficit is (1/(3R)) int (-2 D / <e^(2 zeta)>) R^2 dR with R^2 dR / <e^(2 zeta)> = r^2 e^zbar (1 + u) dr,
and 1 + u = 1 - 3 C_l/4 is about 0.5 at r_sh of a peak near threshold: the deficit is about two thirds of
(2/9) D r^2 (measured ratio 0.67 to 0.69). At the low test peak of the collapse leg (C_l small, 1 + u near 1)
the leading term is the whole of it: (2/9) x 1.534 x 0.319^2 = 0.0347 against its 0.107 - 0.072 = 0.035, and
its ratio (reader - separate)/(reader - geometric) = 4.4 against my 5.0 (R0) and 4.8 (R3), the -10 : -2 of the
derivation. (b) The uniform term goes with the AREAL radius, (c/9) R^2 = (c/9) r^2 e^(2 zbar), and
e^(2 zbar(r_sh)) is about 2 at these peaks: removing the box mean adds 0.19, twice the local deficit, and
overshoots. So "the box mean removed" is not a neutral correction either: it is a third construction.

**R3 on the smooth field: the decision rule matters.** The R3 bin means of the reader's average inside
r_sh(8) are 0.380, 0.400, 0.413, 0.419, 0.415, 0.401 for nu_t 5.0 to 9.5: the average rises through 2/5,
passes its maximum (entry 3: it falls again before type II) and comes back to 2/5 at the top of the range.
"The value at the member's own amplitude is at least 2/5" (run E: 268 of 384, width 2.5) is therefore not a
threshold rule; "the amplitude is beyond the FIRST crossing of 2/5 along zeta -> lambda zeta" (run C's A2,8:
295 of 384, nu_c 6.03, width 0.43) is. The pipeline's `threshold.classify` uses the value at the member's own
amplitude with type II as an override; any rule built on the areal average must use the first crossing.

### The answer asked for: does "no threshold on the averaged criterion" survive under each weighting?

The finding of TH-2 and my reproduction of it (entries 2 and 7) used the **reader's construction**: the
angular mean of zeta about the centre, C = C_l - (3/8) C_l^2, the areal average inside rbar (pipeline) or
r_sh (literature). Under the other constructions, on the same 384 members, same centres and radii, all modes:

| construction (full field) | mean A(r_sh), R0 / R3 | members >= 2/5 of 384, R0 / R3 | probit nu_c, w_c: R0 | R3 |
|---|---|---|---|---|
| R: reader | 0.378 / 0.388 | 106 / 168 | 8.92 +- 0.26, 2.45 | 8.5 +- 0.7, 7.6 |
| G: geometric (area-weighted Ricci, `analysis/ricci_compaction.py`) | 0.348 / 0.342 | 31 / 34 | 10.6 +- 0.6, 2.0 | 13.9 +- 2.3, 4.7 |
| G': the same, box mean removed | 0.462 / 0.458 | 347 / 324 | 4.70 +- 0.29, 1.44 | 2.9 +- 1.1, 4.1 |
| S: plain shell mean of the curvature (coordinate weight; `check_id.py compaction_from_data`) | 0.219 / 0.165 | 0 / 0 | none | none |
| S': the same, box mean removed | 0.819 / 0.750 | 384 / 384 | none | none |

**It survives under every weighting, and gets worse.** No construction gives a transition narrower than
1.4 sigma inside the sampled range nu_t 5 to 9.5. What the weighting changes is the LEVEL of the plateau,
from 0.17 to 0.82, so the verdict at 2/5 runs from "nothing collapses" (S) through 8 to 9 per cent (G), 28 to 44
per cent (R), 84 to 90 per cent (G') to "everything collapses" (S'). On the full field the non-linear
averaged compaction of a lattice peak is not a defined number: it contains the gradient energy of the short
modes at second order with a coefficient set by the construction (0 for the reader, -2 for the area weight,
-10 for the coordinate weight, and a uniform term of the opposite sign if the box mean is removed), and that
gradient energy is 83 per cent cutoff (8 < |n| <= 32). On the field restricted to |n| <= 8 the reader and the
geometric constructions are the same thing to 0.005 in C(r_sh) and 0.003 in nu_c (R0: 7.062 and 7.065, width
0.33), the plain shell mean is 0.026 lower (nu_c + 0.58), and the box-mean-removed versions are higher
(G': +0.026 to +0.030, nu_c 6.30; S': +0.13 to +0.14, nu_c 4.79). So a threshold exists on the smooth field
under every construction, R and G agree on where, and the treatment of the box mean is the one choice that
still moves it (0.8 in nu_c for G' against G).

**The two derivations compared** (collapse/JOURNAL entries 13 to 15, read at 19:14 after entries 5 and 6 and
run E were done). The same formula for R[e^(2 zeta) delta], the same integration by parts, the same three
numbers; the collapse leg writes the area-weighted identity unnormalised, I carry the weights
(<e^(2 zeta) R>/<e^(2 zeta)> = -2 <|grad zeta|^2>/<e^(2 zeta)>). Mine adds the general weight e^(p zeta) with
coefficient 4p - 10 (sign change at p = 5/2), the statement that the spherical mass excess uses the areal
element, which is none of the three, and the Hawking-mass identity of entry 6 (the reader's value is an upper
bound; the geometric construction is the one with a quasi-local-mass meaning). Its measured box mean
(-605.6 = -10 <e^(-2 zeta)|grad zeta|^2> in units of the box, i.e. 1.534 in mine) agrees with my 1.54 to 1.57.
I agree with its conclusion that `compaction_from_data` is not a comparator for the reader on a member.
One sentence of the relay I would tighten: "the difference vanishes for spherical profiles" holds about the
centre of symmetry, and on a lattice peak it does NOT become small near threshold: at r_sh it is 0.07 to
0.09 (G) and 0.33 to 0.43 (S) for the peaks that matter.

## Entry 9 (2026-12-04 19:23 CST): analyses 2 and 3; the diagnosis; the proposed criterion; r_m; the peaks for the collapse leg

Analysis 2 `orch-20261205-011039-25c0275` and analysis 3 `orch-20261205-011148-68489bb` (the same tables;
3 reduces the centres modulo the box and corrects figure labels; `results/analysis3_run.log`,
`results/analysis.json`, `results/pilot_peaks.txt`, six figures in `fig/`, all six opened and looked at in
the version of analysis 3). **No prediction was written before these two runs.** They recount outputs of
runs A to E (the ambiguous set without Z, the X_c statistics of three more candidates, the pilot selection by
a fixed rule) and add ONE new computation, the candidates on the Gaussian mean profile against the band of
the profile. That one should have had a prediction; it has none, and I do not score it.

**Recount of P-CR-14 without Z.** Among {A2(8), B(8), S587(8), L1 with 0.77} 22 of the 128 screened members
are ambiguous (strata 5 to 8: 0, 5, 17, 0), X from 0.730 to 0.829, `s_full` from 5.56 to 6.77. This is not
the set of the prediction (Z dropped, S587(8) added, the constant moved from 0.7558 to 0.77), so the count,
though inside the predicted 15 to 50, does not rescue it: P-CR-14 stays failed as scored in entry 7.
Collapse by stratum (5, 6, 7, 8; of 32) with X_c = 0.77: 0, 3, 20, 32.

**The mean profile against the band of the profile** (statistics of the full band, profile restricted to
|n| <= n_cut; amplitudes in units of sigma = 0.105376):

| n_cut | areal average inside r_sh: first crossing of 2/5 | largest average at type-I amplitudes | shell delta_c(q) | C_l(r_sh) = 0.872 | type II | q_lin | r_sh k_p |
|---|---|---|---|---|---|---|---|
| 4 | 13.74 | 0.4106 | 14.06 | 13.98 | 21.37 | 1.29 | 3.47 |
| 6 | 7.78 | 0.4184 | 7.93 | 8.04 | 12.28 | 1.21 | 2.54 |
| 8 | 7.26 | 0.4202 | 7.38 | 7.61 | 11.64 | 1.14 | 2.31 |
| 12 | none | 0.3898 | 7.70 | 7.07 | 10.80 | 1.69 | 2.36 |
| 16 | none | 0.3971 | 7.96 | 6.94 | 10.61 | 2.04 | 2.39 |
| 24 | none | 0.3995 | 8.21 | 6.89 | 10.54 | 2.37 | 2.43 |
| 32 | 8.41 | 0.4006 | 8.28 | 6.89 | 10.53 | 2.45 | 2.45 |

The areal criterion exists for n_cut <= 8, has NO threshold short of type II for 12 to 24 and comes back by
6e-4 at 32: on this spectrum the largest areal average of the mean profile sits within 2.6 per cent of 2/5
for every band above 8. That is the finding of TH-2 on one line, without a lattice: the criterion is tangent.
It also says what my band limit costs: between n_cut 6 and 8 the three smooth candidates move by 6 to 8 per
cent in amplitude. The band limit is a smoothing choice and X_c inherits it (below).

### Diagnosis (for the report)

1. **Not a bug.** Reproduced with independent code (entry 7: same members, 54 of 86 for R0 as the file,
   bin means 0.395 to 0.418, widths 4.4 and 3.6; the real-space sphere route agrees to 3e-6).
2. **The areal average is not monotone in the amplitude.** Its weight d(R^3) vanishes at type II
   (dR/dr = e^zbar (1 - 3 C_l/4)), 2/5 is the top hat at the type-II limit, and for a profile whose C_l(r)
   is sharply peaked the average reaches its maximum near 2/5 and falls: on the Gaussian mean profile it
   is at or above 2/5 only for nu between 8.40 and 9.19 (run A), on 207 (R0) and 171 (R3) of 384 members
   it never reaches 2/5 at a type-I amplitude, and the pipeline's rule (the value at the member's own
   amplitude) loses the peaks that have passed the maximum.
3. **The short modes make the profile sharp.** q_lin = 4.6 +- 2.4 (R0), 3.9 +- 2.1 (R3) on the full
   profile, 1.17 +- 0.10 and 1.15 +- 0.07 on |n| <= 8, where 383 of 384 members cross 2/5 and the
   transition has a width of 0.33 (R0) and 0.43 (R3) in nu_t. Against the spherical mean profile: the
   members scatter by 0.024 (R0) and 0.038 (R3) about its curve (largest 0.076 and 0.11), which is the whole
   lever of the criterion, because the curve itself is flat (d ln A/d ln a = 0.07 at the crossing for R0).
4. **The radius.** The pipeline averages inside rbar (the arg-max radius of Cbar_l); the literature's radius
   is the maximum of the compaction function. Same peaks, first-crossing rule: nu_c 5.13 against 6.78 (R3),
   6.16 against 8.75 (R0). Neither is sharp (widths 1.9 to 2.5).
5. **The construction** (entry 8): on the full field the level of the plateau is anything from 0.17 to
   0.82. All constructions agree at linear order, which is why the proposal below is linear.

### The proposed criterion

**A peak collapses when X = max over centre and radius of Cbar_l[zeta] >= X_c, with X_c = 0.77 until the
collapse runs measure it.** Cbar_l(x; r) = (3/r^3) int_0^r C_l r'^2 dr' = sum_k 4 j_2(kr) zeta_k e^(ikx) is
linear in the full non-linear zeta: it is the same number under the reader's, the geometric and the
separate constructions, and it is cutoff-safe (band 16 against 32 on the same realisation: +0.7 per cent
mean, 1.2 per cent rms in lambda_c). X_c = 0.77 is where the literature's criterion sits when it is applied
where it is calibrated, on the profile restricted to |n| <= 8: the first crossing of the areal average 2/5
inside r_sh gives X_c = 0.778 (R0) and 0.765 (R3) with a member scatter of 3.4 and 3.2 per cent; the shell
criterion delta_c(q) gives 0.790 and 0.777 (3.4 per cent), C(r_sh) = 0.587 gives 0.810 and 0.800 (3.0).
On lattice peaks (384 members, R3 / R0): nu_c = 6.05 +- 0.05 / 7.07 +- 0.04, probit width in nu_t 0.38 /
0.19 (the width is the spread of X at fixed nu_t, not a spread of the rule: in X the rule is a step).
Shape-corrected form, if the collapse runs show the scatter is real: ln X_c = 0.324 - 0.291 Cbar_l(0.7 rbar)/X
- 0.402 Cbar_l(1.2 rbar)/X - 0.018 zeta(0)/X reproduces the areal criterion on |n| <= 8 to 1.4 per cent
(R3; R0 coefficients 0.401, -0.338, -0.439, -0.033); all three shape numbers are linear and cutoff-safe.

What is NOT settled by the literature, and why "until the collapse runs measure it": the smoothing. The
candidates span X_c = 0.756 (the mean profile's own crossing, R3) to 0.883 (the pipeline's constant) to 0.91
(the shell criterion on the full profile); 0.77 is the areal criterion at one smoothing, |n| <= 8 = 2 k_p,
k r_m about 4.2. The physical argument for a smoothing of this order [DERIVED, qualitative]: the
long-wavelength construction treats all modes as outside the horizon, but k_max r_m is about 17, so the
shortest modes enter and turn into sound waves long before r_m enters; the gradient energy they put into
the non-linear compaction at second order (83 per cent of it) is not there when the peak collapses. The
collapse leg's transfer function is the tool that would turn this into a number; I have not used it.

### Sensitivity across the candidates (384 members, band 32, first-crossing rule; R3 unless said)

P_f1 = 1e-2 (nu_eff/7.822)^2 with nu_eff = nu_c/sqrt(1 + w_c^2) is TH-2's single-patch convention for the
amplitude at which f_PBH = 1 (Q = 2.6e-15); only ratios between rows mean something.

| candidate | nu_c | w_c | nu_eff | log10 Q | P_f1 (R3) | P_f1 (R0) | X_c, sd of ln X_c | band 16 vs 32: rms d ln lambda_c, decisions changed |
|---|---|---|---|---|---|---|---|---|
| K0 pipeline rule (value at own amplitude, inside rbar) | 4.77 +- 0.48 | 3.24 | 1.41 | -1.1 | (3.2e-4) | (4.5e-4) | none | 39 |
| A1 areal 2/5 inside rbar | 5.13 | 2.04 | 2.26 | -1.9 | (8.3e-4) | (8.9e-4) | 0.625, 7.6 %, 312 cross | 9.0 %, 19 |
| A2 areal 2/5 inside r_sh, full profile | 6.78 | 1.86 | 3.21 | -3.2 | (1.7e-3) | (2.0e-3) | 0.703, 10.7 %, 213 cross | 15.8 %, 46 |
| A2 on \|n\| <= 16 | 7.00 | 1.68 | 3.57 | -3.8 | (2.1e-3) | (2.7e-3) | | 9.8 %, 18 |
| **A2 on \|n\| <= 8** | 6.03 +- 0.05 | 0.43 | 5.54 | -7.8 | 5.01e-3 | 7.34e-3 | 0.765, 3.2 % | 0.8 %, 1 |
| B shell delta_c(q), full profile | 7.13 | 0.63 | 6.03 | -9.1 | 5.94e-3 | 6.39e-3 | 0.908, 9.7 % | 15.7 % (mean -11), 65 |
| B on \|n\| <= 16 | 6.44 | 0.66 | 5.38 | -7.4 | 4.73e-3 | 7.80e-3 | 0.814, 8.2 % | 3.8 %, 10 |
| **B on \|n\| <= 8** | 6.22 +- 0.06 | 0.47 | 5.62 | -8.0 | 5.16e-3 | 7.86e-3 | 0.777, 3.4 % | 0.8 %, 6 |
| S587: C_l(r_sh) >= 0.872, full profile | 5.52 | 0.45 | 5.04 | -6.6 | 4.15e-3 | 4.90e-3 | | 5.0 % (mean +2.9), 24 |
| **S587 on \|n\| <= 8** | 6.34 +- 0.06 | 0.48 | 5.71 | -8.2 | 5.33e-3 | 8.30e-3 | 0.800, 3.0 % | 0.8 %, 2 |
| L0: Cbar_l at the fixed radius r_0 >= 0.883 | 7.08 | 0.26 | 6.84 | -11.4 | 7.65e-3 | 1.09e-2 | 0.883 | 1.0 %, 8 |
| L1: X >= 0.883 (pipeline constant) | 6.97 | 0.36 | 6.56 | -10.6 | 7.02e-3 | 1.07e-2 | 0.883 | 1.2 %, 8 |
| L1: X >= 0.7558 (mean-profile crossing) | 5.87 | 0.37 | 5.51 | -7.7 | 4.95e-3 | (1.09e-2 at its own 0.885) | 0.756 | 1.2 %, 5 |
| **L1: X >= 0.77 (proposed)** | 6.05 +- 0.05 | 0.38 | 5.65 | -8.1 | **5.21e-3** | 7.88e-3 | 0.770 | 1.2 %, 6 |
| Z: zeta at the profile centre (dropped) | 4.69 | 0.83 | 3.62 | -3.8 | (2.1e-3) | (4.9e-3) | | 9.3 %, 23 |
| T2: type II on the full profile | 8.54 | 0.43 | 7.85 | -14.7 | 1.01e-2 | 1.17e-2 (3 hits) | | 5.0 %, 25 |
| T2 on \|n\| <= 8 | 9.16 | 0.32 | 8.73 | -17.9 | 1.25e-2 | none | | 0.8 %, 3 |

Brackets mark rows whose width makes the single number meaningless. Reading: the four sharp, cutoff-safe
rows agree on P_f1 to +- 4 per cent (4.95e-3 to 5.33e-3; half a decade in beta at fixed amplitude). The
pipeline's constant 0.883 instead of 0.77 moves P_f1 by +35 per cent (2.5 decades in beta); the full-profile
shell rule by +14 per cent with a cutoff dependence of 16 per cent; type II is the upper bound, a factor 1.9
to 2.4 in P_f1 (7 to 10 decades in beta). Between the rungs the ratio P_f1(R3)/P_f1(R0) is 0.64 to 0.68
for the sharp rows (TH-2's table: 0.73).

Figures (analysis 3): `fig/fig_candidates.png` (twelve panels, collapse fraction against nu_t with probit
curves: K0, A1, A2 never reach a step, the smooth and the linear rows do), `fig/fig_lambda.png` (lambda_c
against nu_t: A1 and A2 in two bands with a gap, A2 on |n| <= 8, B on |n| <= 8 and L1 as one tight band each),
`fig/fig_meanprofile.png` (coordinate weight rises to 0.59 to 0.61 at type II, the two areal curves turn over
at 0.40 to 0.44; the members' averages on |n| <= 8 lie on the red curve), `fig/fig_repro.png` (left: my
Cbar(rbar) against the file's on the 86 members, on the diagonal but for the 13 that found another peak;
right: the plateau), `fig/fig_profiles.png` (eight members: the full C_l has a narrow peak on top of the
smooth one), `fig/fig_weightings.png` (entry 8).

### r_m of a lattice peak (my choice, as asked)

**Construction: the reader's (angular mean of zeta about the centre). Centre: the point that maximises
Cbar_l[zeta](x; r) jointly over x and r (sub-cell). Radius: r_m = r_sh(8), the radius of the largest
C_l(r) = -(4/3) r zbar'(r) of the angular-mean profile restricted to |n| <= 8.** Reasons: it is the
literature's r_m (the maximum of the compaction function) taken on the profile on which that maximum is
single and stable; the innermost maximum of the full profile is a short-mode feature on a low peak (the
collapse leg's test peak, Cbar_l = 0.27: 6.5 cells against the finder's 27.5); rbar is the arg-max of an
averaged quantity and is larger. On the pilot peaks r_m is 10.0 to 14.5 cells of the 128^3 mesh (0.078 to
0.113 of the box, box = 8.9 to 12.8 r_m), rbar/r_m is 0.87 to 1.41 (both are listed; the refined region
should hold the larger). On the 384 members r_sh(8)/rbar = 0.82 +- 0.06 (R3).

### The peaks for the collapse leg (README section 13)

Criterion variable X (above), expected threshold X_c = 0.77, bins of X/X_c: 0.85-0.95, 0.95-1.00, 1.00-1.05,
1.05-1.15 (they hold 38, 20, 19 and 28 of the 128 screened members of strata 5 to 8; the 3 members whose
Newton search did not converge are excluded). One main peak per member, 16 members. Rule, fixed before
looking at the names: in each bin the largest and the smallest ln[lambda_c(A2,8)/lambda_c(L1)] ("shape+",
"shape-") and the largest and the smallest ln[lambda_c(A2,full)/lambda_c(A2,8)] ("short+", "short-").
Field: the R3 model field zeta = -2 ln(1 - zeta_g/2) of the member's own Gaussian draw at P_max = 1e-2
(128^3, |n| <= 32; `s_full` reproduces the strata file to 6e-15). Member name as in
`screen/results/strata_m1_p1e-2.list` (all 32 names are in it). Centre in index units of the 128^3 array
(the convention of `nr_member_id.recentre`), periodic. lambda_c: the scale of zeta -> lambda zeta at which
each candidate predicts the threshold (X_c of the peak = lambda_c X).

| bin | rule | member | X | X/X_c | centre (index units) | r_m/box | r_m cells | rbar cells | C(r_m) | lambda_c: L1 | A2(8) | B(8) | S587(8) | A2 full | type II (8) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | shape+ | s05_20000072127864 | 0.7068 | 0.918 | (15.050, 109.243, 86.418) | 0.0816 | 10.45 | 9.13 | 0.521 | 1.089 | 1.167 | 1.181 | 1.229 | 1.466 | 1.878 |
| 0 | shape- | s07_20000096356729 | 0.7301 | 0.948 | (126.925, 46.601, 4.939) | 0.0804 | 10.29 | 14.52 | 0.583 | 1.055 | 0.972 | 0.988 | 1.014 | 0.803 | 1.549 |
| 0 | short+ | s06_20000073810202 | 0.6796 | 0.883 | (27.869, 24.310, 29.828) | 0.0825 | 10.57 | 10.64 | 0.559 | 1.133 | 1.059 | 1.080 | 1.093 | 1.654 | 1.671 |
| 0 | short- | s05_20000007931501 | 0.7298 | 0.948 | (61.707, 88.570, 127.628) | 0.0783 | 10.03 | 12.13 | 0.556 | 1.055 | 1.053 | 1.067 | 1.104 | 0.807 | 1.688 |
| 1 | shape+ | s05_20000007830243 | 0.7354 | 0.955 | (10.280, 76.311, 60.516) | 0.0786 | 10.06 | 9.94 | 0.536 | 1.047 | 1.124 | 1.141 | 1.175 | 1.313 | 1.796 |
| 1 | shape- | s07_20000096100255 | 0.7475 | 0.971 | (36.023, 61.791, 25.690) | 0.0953 | 12.20 | 13.04 | 0.585 | 1.030 | 0.965 | 0.978 | 1.007 | 1.447 | 1.539 |
| 1 | short+ | s07_20000027710379 | 0.7547 | 0.980 | (43.615, 44.348, 25.942) | 0.0852 | 10.90 | 12.42 | 0.576 | 1.020 | 0.991 | 1.008 | 1.036 | 1.449 | 1.583 |
| 1 | short- | s06_20000017908085 | 0.7455 | 0.968 | (0.722, 45.166, 86.115) | 0.0829 | 10.62 | 10.55 | 0.576 | 1.033 | 0.991 | 1.006 | 1.038 | 0.818 | 1.586 |
| 2 | shape+ | s06_20000092706040 | 0.7792 | 1.012 | (6.982, 26.223, 21.365) | 0.1130 | 14.46 | 17.19 | 0.581 | 0.988 | 1.093 | 1.076 | 1.021 | 1.290 | 1.561 |
| 2 | shape- | s07_20000009358316 | 0.7878 | 1.023 | (33.298, 92.561, 115.138) | 0.0866 | 11.09 | 14.00 | 0.595 | 0.977 | 0.909 | 0.914 | 0.974 | 0.750 | 1.488 |
| 2 | short+ | s07_20000034637066 | 0.7831 | 1.017 | (27.146, 81.096, 116.960) | 0.0881 | 11.27 | 13.27 | 0.576 | 0.983 | 0.983 | 0.997 | 1.036 | 1.355 | 1.583 |
| 2 | short- | s07_20000015871921 | 0.7982 | 1.037 | (59.788, 113.509, 40.759) | 0.0801 | 10.26 | 13.35 | 0.595 | 0.965 | 0.930 | 0.943 | 0.975 | 0.718 | 1.490 |
| 3 | shape+ | s07_20000064084449 | 0.8521 | 1.107 | (16.563, 7.715, 103.819) | 0.0812 | 10.39 | 11.05 | 0.588 | 0.904 | 0.949 | 0.962 | 0.997 | 0.889 | 1.524 |
| 3 | shape- | s08_20000056887361 | 0.8202 | 1.065 | (126.179, 15.074, 18.168) | 0.0874 | 11.18 | 13.51 | 0.614 | 0.939 | 0.862 | 0.874 | 0.911 | 0.693 | 1.393 |
| 3 | short+ | s08_20000047574783 | 0.8494 | 1.103 | (104.688, 87.523, 115.479) | 0.0811 | 10.37 | 12.60 | 0.613 | 0.907 | 0.872 | 0.886 | 0.912 | 1.377 | 1.394 |
| 3 | short- | s07_20000068667162 | 0.8353 | 1.085 | (121.409, 5.246, 15.165) | 0.0797 | 10.20 | 11.13 | 0.595 | 0.922 | 0.938 | 0.956 | 0.973 | 0.748 | 1.486 |

Machine-readable, with the 16 peaks of the second stage (8 in each middle bin, the same cycle continued):
`results/pilot_peaks.txt` (centre in cells, rbar and r_m in units with box = 2 pi; r_m cells = r_m x 20.372).
What the as-is runs of this set can show: across the four smooth candidates 10 peaks are unanimous (4 "no"
in bins 0 and 1, 6 "yes" in bins 2 and 3: if the true X_c is 0.88 or 0.91 these six do NOT collapse) and 6
split them: A2(8) against L1 on 96356729, 96100255, 27710379, 17908085 (yes/no) and 92706040 (no/yes);
S587(8) against the other three on 34637066. On two of the unanimous ones the full profile says the
opposite of the smooth one: 07931501 (full: yes, smooth: no) and 47574783 (full: no, smooth: yes). **For the bisection in lambda (8 of 16): the eight "shape" peaks**
(two per bin): on each the L1 and A2(8) predictions differ by 5 to 10 per cent, which a 3 per cent bisection
resolves. Notes: (i) 92706040 has box = 8.85 r_m, below the README's 9; if that is a limit, take
s06_20000016146265 of the second stage in its place (X 0.7714, r_m 10.40 cells, lambda_c 0.998 / 1.030).
(ii) The list is for X_c = 0.77; if the first stage puts X_c elsewhere by more than 3 per cent, the second
stage should be re-drawn about the measured value by the same rule (`analyse.py`, `pilot`, one constant).
(iii) Anchors above the top bin, if wanted: s08_20000070164954 (X 0.9375), s08_20000047802707 (0.9232),
s08_20000053024626 (0.9126), s08_20000017030447 (0.9012); their centres and radii are in
`results/analysis.json` under D/rows. (iv) These centres and radii belong to the model field. On an NR dump
of the same seed they must be refined again by the same construction (`crit_lib.study_map` with
`extra_mcut=(64,)` and `start` at the listed centre; keys `x`, `rbar`, `rsh_m64`); for the first stage the
model field itself can be the input, since the question (which functional of zeta predicts collapse) does
not depend on where zeta came from.

### What only a collapse simulation can decide; what C1 should calibrate

1. **Smooth or full profile**: whether the threshold follows the profile with the short modes removed
   (A2(8), B(8), L1) or the full one (A2 full, B full, S587 full). Nothing in the long-wavelength analysis
   can tell; the two differ by 14 per cent in P_f1 and by 16 per cent in cutoff dependence.
2. **X_c and its scatter s** from peak to peak: the candidates say 0.756 to 0.81 with 3 per cent scatter,
   1.4 per cent after the shape term; the pilot's logistic fit and the eight bisections measure both.
3. **The smoothing scale** behind X_c (2 k_p here): a 6 to 8 per cent effect between n_cut 6 and 8.
4. **Past the maximum of the areal average and at type II** (R0-like peaks, nu_t above 8.5): the first
   crossing rule says they collapse; no run of mine can check it.
5. **Non-sphericity**: the Hawking deficit of entry 6 and the box mean of entry 8 are real properties of the
   data; whether they shift the threshold is a question for the full run.
6. **Periodic images**: the box is 9 to 13 r_m.

C1's spherical runs should calibrate, in this order: (a) the q family at **q = 5 as well as 1 and 3**
(the smooth lattice profiles next to the threshold, bins 1 and 2 of the table, have C(r_m) = 0.54 to 0.60, seven of the eight 0.576 to 0.595: the
regime of delta_c(q = 5) = 0.582, the collapse leg's value, not of q = 1); (b) the **Gaussian mean profile of this spectrum restricted to |n| <= 8** (predicted threshold
amplitudes 7.26 (areal), 7.38 (shell), 7.61 (C = 0.587) sigma: three candidates, 5 per cent apart) and
(c) **the same with all modes** (8.41, 8.28, 6.89, type II at 10.53: a spherical profile with a sharp C_l,
on which the candidates are 20 per cent apart and the areal one is tangent): (c) is the cheapest decisive
test of point 1, short of the non-spherical pilot. On the pilot peaks: L1 (X_c), A2(8), B(8), S587(8),
with A2 full and type II as the contrasts.

## Entry 10 (2026-12-04 19:27 CST): text proposed for the technical paper and for DESIGN; failed predictions; temporary files

### Proposed subsection for `techpaper/sections/08-abundance.tex` (after "Estimator"; not mine to edit)

Every literature statement is inside `\verify{}`: none of them was checked against a source in this work
(no fetching), they are from memory.

```latex
\paragraph*{Collapse criterion on lattice peaks} (branch delta/pbh-criterion; runs
orch-20261205-002931-5979f6b, orch-20261205-010334-99ef62b, orch-20261205-011148-68489bb).
The criterion of the literature is stated for a spherical profile: with $\Cl(r)=-\tfrac43 r\bar\zeta'(r)$,
$\mathcal{C}=\Cl-\tfrac38\Cl^2$ \verify{Harada, Yoo, Nakama, Koga 2015; Young, Musco, Byrnes 2019: non-linear
compaction of a long-wavelength profile, type II for $\Cl>4/3$} and $r_m$ the radius of the largest
$\mathcal{C}$ \verify{Shibata and Sasaki 1999; Musco 2019}, a peak collapses when the average of $\mathcal{C}$
over the areal volume inside $r_m$ exceeds $2/5$, a value that holds within 2 per cent over a family of
profiles \verify{Escriv\`a, Germani, Sheth 2020, arXiv:1907.13311: universality of the averaged compaction,
the family of profiles and its range in $q$, the equivalent $\delta_c(q)$}. On the peaks of a lattice field
with power to $k_{\max}=8k_p$ this rule has no threshold. Of 384 members conditioned on the height $\nu_t$
of the Gaussian $\Cbar$ between 5 and 9.5, the fraction above $2/5$ rises from 0.2 to a plateau near 3/4
(Gaussian $\zeta$); a probit fit has width 3.2 to 3.6 in $\nu_t$ (pipeline rule) and 1.9 to 2.3 (first
crossing inside $r_m$), against 0.4 for a usable criterion. Three properties of the average cause this,
none of them an error of implementation.
(i) The areal weight $\dd(R^3)$, $R=r\ee^{\bar\zeta}$, vanishes at the type-II limit, where the top-hat value
of the average is exactly $(3/5)(2/3)=2/5$; along $\zeta\to\lambda\zeta$ the average has a maximum before
type II, and for a profile with a narrow maximum of $\Cl$ that maximum is at $2/5$: $0.4006$ for the
Gaussian mean profile of this spectrum, and $0.390$ to $0.3995$ when the profile is restricted to
$|n|\le12$ to $24$.
(ii) The modes $2k_p<k\le8k_p$ make $\Cl(r)$ narrow: the linear curvature parameter
$q_{\rm l}=-r_m^2\Cl''/(4\Cl)$ is $4.6\pm2.4$ on the full profile and $1.17\pm0.10$ on the profile
restricted to $|n|\le8$.
(iii) Away from spherical symmetry the non-linear compaction depends on its construction. For
$\gamma_{ij}=\ee^{2\zeta}\delta_{ij}$,
\begin{equation}
  R[\gamma]=-\ee^{-2\zeta}\bigl(4\nabla^2\zeta+2|\nabla\zeta|^2\bigr),\qquad
  \int \ee^{p\zeta}R\,\dd^3x=(4p-10)\int \ee^{(p-2)\zeta}|\nabla\zeta|^2\,\dd^3x
\end{equation}
on the torus, so the coordinate, area and proper-volume means of the curvature are $-10$, $-2$ and $+2$
times a mean of $|\nabla\zeta|^2$, 83 per cent of which comes from $|n|>8$. The compaction built from the
angular mean of $\zeta$ carries none of it and is an upper bound of the Hawking-mass compaction of the same
coordinate sphere, $\tfrac23[1-(1+r\bar\zeta')^2]-\tfrac23r^2\,{\rm Var}_{S^2}(\partial_r\zeta)$. On the same
members the mean areal average inside $r_m$ is 0.38 to 0.39 (angular mean of $\zeta$), 0.34 to 0.35
(area-weighted curvature), 0.17 to 0.22 (coordinate-weighted curvature), and 0.46 and 0.75 to 0.82 for the
last two with the box mean of the curvature removed: the verdict at $2/5$ runs from none to all of the
members. All constructions coincide at first order in $\zeta$.

We therefore decide collapse on a quantity that is linear in $\zeta$,
\begin{equation}
  X\equiv\max_{\vx,\,r}\Cbar(\vx;r)\ \ge\ X_c,\qquad
  \Cbar(\vx;r)=\frac{3}{r^3}\int_0^r\Cl\,r'^2\,\dd r'=\sum_{\vk}4j_2(kr)\,\zeta_{\vk}\,\ee^{\mathrm{i}\vk\cdot\vx},
\end{equation}
which is the same under every construction and changes by 1.2 per cent (rms) when the band is halved.
$X_c$ is set where the criterion of the literature is inside its calibrated range, on the profile
restricted to $k\le2k_p$ ($q_{\rm l}=1.15\pm0.07$): the first crossing of $2/5$ along $\zeta\to\lambda\zeta$
gives $X_c=0.765$ (0.778 for a Gaussian $\zeta$) with a peak-to-peak scatter of 3.2 per cent, 1.4 per cent
after a shape term linear in $\Cbar(0.7\bar r)/X$ and $\Cbar(1.2\bar r)/X$; the shell form $\delta_c(q)$
gives 0.777 and $\mathcal{C}(r_m)=0.587$ gives 0.800. We adopt $X_c=0.77$ \tbd{replace by the value and the
scatter measured by the collapse runs}. On the 384 members the transition is at $\nu_t=6.05\pm0.05$ with
width 0.38 (M1 map; $7.07\pm0.04$ and 0.19 for a Gaussian $\zeta$). The amplitude at which
$f_{\rm PBH}=1$ changes by $\pm4$ per cent among the criteria evaluated on the smooth profile, by $+35$ per
cent for $X_c=0.883$, by $+14$ per cent for the shell criterion on the full profile (which itself changes
by 16 per cent when the band is halved), and by a factor 1.9 to 2.4 if only type-II peaks collapse
\tbd{table of candidates}. What the long-wavelength analysis cannot decide is the smoothing: modes with
$kr_m\gg1$ enter the horizon and disperse before the peak does, so the profile that collapses is not the
profile of the initial slice \verify{Young 2019; Kalaja et al.\ 2019: dependence of the threshold on the
window function, linear transfer function at horizon entry; Musco, De Luca, Franciolini, Riotto 2021:
threshold from the shape of the power spectrum}; between cuts at $1.5k_p$ and $2k_p$ the threshold amplitude
of the mean profile moves by 6 to 8 per cent. The collapse runs measure $X_c$, its scatter, and whether the
full or the smooth profile decides \tbd{pilot of 16 peaks; spherical runs of the mean profile with and
without the modes above $2k_p$}.
```

### Proposed text for DESIGN (not edited by me)

- **2.4, step 3**: replace "r_m,shell = innermost maximum of C_l(r)" by "r_m = the radius of the largest
  C_l(r) of the profile restricted to |n| <= 2 n_p, searched inside 1.6 rbar (criterion/JOURNAL entry 9); the
  innermost maximum of the full profile is recorded, not used".
- **2.5, primary criterion**: "collapse iff X = max over (x, r) of Cbar_l >= X_c, X_c = 0.77 [PROVISIONAL:
  the areal criterion of arXiv:1907.13311 applied with the first-crossing rule to the profile restricted to
  |n| <= 2 n_p; to be replaced by C1's measured value and scatter]. The areal average of the full profile is
  a diagnostic, never a decision: it has no threshold on lattice peaks (TH-2; criterion/JOURNAL entries 7 to
  9). Any rule built on an areal average uses the first crossing along zeta -> lambda zeta, not the value at
  the member's own amplitude."
- **2.5, after (2.5)**: "On a member (2.5) and (2.4) agree at first order only. C_R <= C by the angular
  variance of the radial gradient (Hawking-mass identity, criterion/JOURNAL entry 6); the coordinate, area
  and proper-volume means of the curvature are -10, -2, +2 times a mean of |grad zeta|^2
  (collapse/JOURNAL 14, criterion/JOURNAL 5). Quote which construction every non-linear compaction uses."
- **2.5, mass**: the X of M = K M_H (X - X_c)^gamma is then the linear X; its K and gamma need C1.

### Failed predictions (all of them, for the report)

- P-CR-5: same peak as the file for R3 on 79 of 86, not at least 80; slope of the average against X 0.07
  and -0.01, not 0.1 to 0.3.
- P-CR-6: (b) member scatter about the mean-profile curve 0.024 and 0.038 (largest 0.076 and 0.11) with a
  bias of -0.019 for R3; (c) R3 (0.011 rms; the cut at |n| <= 8 raises the average by 0.023); (d) R3 (0.27);
  (e) 21 to 28 per cent, not above 30.
- P-CR-7: widths of A2 (1.86), B on |n| <= 8 (0.47), L0 (0.26), L1 (0.36), Z (0.83 to 0.96). L0, L1 and Z
  were refuted outright: the map decorrelates X from nu_t, and zeta at the centre is not a criterion.
- P-CR-8: Z 5.07; R0 L0 8.19; R0 S587 6.24.
- P-CR-9: the central pair (factors 1.40 and 1.36, above 1.35).
- P-CR-10: the linear candidates under the cutoff test (1.0 to 1.3 per cent rms, not below 0.5).
- P-CR-12: range of rbar k_p (up to 3.52). P-CR-13: three of twelve cells. P-CR-14: the count (69, through Z).
- P-CR-15: the box mean of |grad zeta|^2 under the map (+1.7 per cent, not +5 to 30).
- P-CR-16: R3 deficit of G (-0.090), mean A_G (0.348, 0.342), shares above 2/5 (8 and 20 per cent for R0,
  13.0 at rbar for R3), slope 0.158: all narrowly; the plateau sinks by less than I said.
- P-CR-17: the SIGN of C_G' - C_R (+0.12, +0.10: removing the box mean overshoots); the level and slope of
  A_G' for R0; its width for R0 (1.44, not above 1.5).
- P-CR-18: the constructions agree better on the smooth field than predicted (G - R -0.004 and -0.003,
  S - R -0.026 and -0.023, nu_c(G) - nu_c(R) +0.003, S +0.58); and the width under R and G for R3 (2.5 and
  1.8, not below 0.7): the areal average at the member's own amplitude is not monotone.
- No prediction was written for analyses 2 and 3 (entry 9), and none for the derivation of entry 5.

### Temporary files (mine)

`scratch/orch/tmp/pbh-criterion/` in the main checkout: the launcher `sub.sh`, the debug outputs `dbg_th2/`,
`dbg_grid/`, `dbg_screen/`, `dbg_an/`, `dbg_an2/`, `dbg_w/`, the logs `dbg_an.log`, `dbg_an2.log`, `an1.log`,
`an2.log`, `an3.log`, `runC.log`, `runE.log`, and `collapse_journal_copy.md` (a copy of the collapse leg's
journal as of delta/port, for reading). In my worktree: `criterion/scripts/__pycache__/`. Nothing of anyone
else's was touched or deleted; I deleted nothing.

## Entry 11 (2026-12-11 17:23 CST): resumed after a week; state; the NR members of the screened strata exist now; predictions for run F (before any NR number was seen)

A message from the orchestrator, dated today, takes my state to be "stopped after run C, run D next" and
repeats the relay of 2026-12-04 as four requests. For the record, all four were done on 2026-12-04 before the
stop and are on the branch (head 70bbb1e9a, pushed, delta/port merged): (1) the coefficients re-derived
before reading the collapse leg's derivation: entry 5; (2) the construction named and the finding under each
weighting: entries 6 and 8 (run E); (3) r_m of a lattice peak: entry 9; (4) the pilot list: entry 9 and
`results/pilot_peaks.txt`. Runs D, E and three analyses are entries 7 to 9.

**New since then**: the NR members of the screened strata were run on batch cards (queue/done, 36 groups
`35-pbhP1-p1e-2-gNN-sSS`, 8 members each; strata 5 to 8 are groups 00 to 15, i.e. the 32 members per stratum
that my run D took from the strata file; each member directory holds eight dumps `pbh.sf.0000N.dump`).
Note (iv) of entry 9 said the centres and radii of the pilot list belong to the MODEL field
zeta = -2 ln(1 - zeta_g/2) and must be refined again on an NR dump. That can now be done, and it turns the
list into what README 13 asks for: (member, dump, centre, r_m). The 384 plain non-Gaussianity members
(prefixes 39 and 41) are unconditioned boxes at six amplitudes; I do not use them: at P_max = 1e-2 an
unscreened box has its highest peak near nu = 4.4 (stratum 0 to 2), far below the bins of the pilot.

**Run F** (`scripts/run_members.py --set nr`, written after this entry): for the 128 members of strata 5 to 8,
the READER's zeta of the last dump (`collapse/nr_member_id.reader_zeta`, i.e. `th1_reduce.full_reader`, box
mean removed), then exactly what run D did to the model field: `crit_lib.study_map` (centre and rbar by the
maximum of Cbar_l over x and r, r_sh on |n| <= 8, every candidate's lambda_c), and beside it the model field
of the same seed for a point-by-point comparison. Then `analyse.py --D` on the NR records (the same tables
and the same pilot rule) and `scripts/compare_nr.py`.

Predictions. I have no measured number for how well the model field reproduces an NR member map; section 05
of the technical paper quotes 2 to 3 per cent agreement for one-point quantities. What follows is my
expectation from that and from the slope of the map at a high peak (d zeta/d zeta_g = 2 at zeta_g = 1).

- **P-CR-19 (the same field).** Correlation coefficient between the NR reader zeta and the model field of the
  same seed above 0.97 for every one of the 128 members; rms(NR)/rms(model) inside [0.93, 1.07].
  Refuted (and with it "run D's fields are the members' fields") if any member has a correlation below 0.9.
- **P-CR-20 (the criterion variable, centre and radius).** The main peak is the same (centres within 2 cells)
  for at least 102 of 128 (80 per cent). On those: mean of ln(X_NR/X_model) inside +-5 per cent, sd at most
  5 per cent; median centre displacement below 0.5 cell; ln(r_m,NR/r_m,model) with r_m = r_sh(8): mean inside
  +-4 per cent, sd at most 8 per cent. Refuted if |mean| of ln X ratio exceeds 10 per cent.
- **P-CR-21 (the step across strata on NR fields).** Members with X_NR >= 0.77 by stratum (5, 6, 7, 8) of 32:
  0 to 3, 0 to 9, 12 to 27, 29 to 32 (model: 0, 3, 20, 32).
- **P-CR-22 (TH-2's finding on real NR members, reader's construction).** The areal average of C inside rbar at
  the member's own amplitude has stratum means inside [0.37, 0.45] with a spread between the four strata
  below 0.04, and the share of members at or above 2/5 is between 30 and 90 per cent in EACH stratum: a
  plateau, no step. Refuted if the share goes from below 20 per cent (stratum 5) to above 90 (stratum 8):
  then the averaged criterion has a threshold on NR members and the finding was a property of the model fields.
- **P-CR-23 (the smooth candidates on NR fields).** sd of ln[lambda_c(A2 on |n| <= 8)/lambda_c(L1)] between
  2.5 and 5.5 per cent (model: 3.7); geometric mean of X_c = lambda_c X of A2 on |n| <= 8 between 0.74 and
  0.79 (model R3: 0.765); at most 2 members without a first crossing on |n| <= 8.
- **P-CR-24 (the pilot peaks).** Of the 16 first-stage peaks of entry 9, at least 12 are still inside
  X/X_c = 0.85 to 1.15 on the NR field and at least 8 are in the same bin.

## Entry 12 (2026-12-11 17:32 CST): outcome of runs F and G (P-CR-19 to 24); a defect of my peak search found; prediction P-CR-25 before the repeat

Run F `orch-20261211-232546-3fa6bd9` (16 cores, 231 s; the reader's zeta of dump 7 of all 128 members, dump
time 7.1609) and run G `orch-20261211-233003-1cbdc95` (`scripts/compare_nr.py`).

**The NR member IS the model field, on a mesh shifted by half a cell.** With the model field
zeta = -2 ln(1 - zeta_g/2) of the same seed evaluated at the cell centres (a shift of +1/2 cell on each axis:
the draws live on the nodes, the dump on the cell centres) the reader's zeta of the dump differs from it by
3.2e-4 to 6.7e-4 of its rms (largest point difference 5e-4 to 3.7e-3, at the peak), correlation 1.000000 for
all 128, rms ratio 0.99978 to 0.99997. So everything run D found on the model fields holds for the NR
members, with centres moved by -1/2 cell on each axis in the index units of the dump.

| Clause | Outcome |
|---|---|
| P-CR-19 correlation above 0.97 for every member, rms ratio in [0.93, 1.07] | HOLDS as written (0.9738 to 0.9785 on the meshes as stored; rms ratio 0.9998 to 1.0000), for a reason I had not written down: the whole deficit from 1 is the half-cell offset. I had put that shift into the script as a diagnostic, not into the prediction. |
| P-CR-20 same peak for at least 102 of 128 | HOLDS: 125. ln(X_NR/X_model): mean -0.15 per cent, sd 0.09: HOLDS (far inside). Median displacement below 0.5 cell: **FAILS** as written (0.866 = the half cell on three axes; after adding it, 0.003). ln(r_m ratio): mean -0.03 per cent, sd 0.4: HOLDS. |
| P-CR-21 X >= 0.77 by stratum: 0-3, 0-9, 12-27, 29-32 | HOLDS: 0, 3, 18, 32 (model: 0, 3, 20, 32). |
| P-CR-22 plateau of the areal average inside rbar: stratum means in [0.37, 0.45], spread below 0.04, share above 2/5 between 30 and 90 per cent in each stratum | Means 0.403, 0.422, 0.439, 0.440: inside the band, spread 0.037: HOLDS. Shares 17, 28, 27, 28 of 32 = 53, 88, 84, 88 per cent: HOLDS, and not refuted (53 to 88 is no step; the refutation needed below 20 to above 90). Slope against X +0.17. On the profile restricted to \|n\| <= 8 the same average gives 0, 3, 27, 32 of 32: a step. |
| P-CR-23 sd of ln[lambda_c(A2,8)/lambda_c(L1)] in 2.5 to 5.5 per cent; X_c of A2(8) in 0.74 to 0.79; at most 2 without a crossing | HOLDS: 3.70 per cent; 0.759 (B(8): 0.770; S587(8): 0.793); none. |
| P-CR-24 at least 12 of the 16 peaks still inside the range, at least 8 in the same bin | HOLDS: 16 and 16. |

So TH-2's finding is a property of the real NR members too (reader's construction, areal average inside rbar:
no step across strata 5 to 8), and the proposed variable is a step on them: 0, 3, 18, 32 of 32.

**A defect of my search, found by this comparison.** The same field on two meshes half a cell apart should
give the same maximum of Cbar_l over (x, r). It does for 120 members (ln X within 0.26 per cent, mean -0.15),
but for 3 members the two searches end on different local maxima (2.0, 2.8 and 3.4 cells apart, X different
by up to 1.2 per cent), on a few more the radius differs (ln rbar up to 14 per cent at nearly the same X:
the maximum is a flat ridge in r), and 3 (model) and 4 (NR) Newton searches did not converge. Cause:
`crit_lib.study_map` starts ONE Newton iteration from the best cell of a ladder of 13 radii; two maxima of
nearly equal height can swap order between the two samplings. Consequences: X of runs C and D can be low
by up to about 1 per cent for a few per cent of the members (far below the 3 per cent scatter of X_c, but
part of the 1.2 per cent rms of the cutoff test may be this); and the pilot rule, which picks extremes,
changed 3 of 16 picks in each stage between the model and the NR fields. Also wrong in entry 9, note (iv):
`study_map` has a `start` argument that it does not use; refining "from the listed centre" was not possible
with it. Repair (before the list goes out): Newton from the best cell of EVERY ladder radius whose grid
maximum is within 3 per cent of the best one, itmax 80, the largest converged value wins (`multi=0.03`).

**P-CR-25 (before the repeat: run D2 on the model fields and run F2 on the NR dumps, both with `multi`).**
(a) NR and model end on the same maximum for at least 126 of 128 (distance below 0.05 cell after the half
cell) with |ln(X_NR/X_model)| below 0.4 per cent for all of those; (b) against the single-start search X
rises for at most 10 of 128 members, by at most 1.5 per cent, and falls for none by more than 1e-6;
(c) at most 2 searches not converged in each set; (d) the pilot rule then picks the same peak on the NR and
the model fields for at least 15 of the 16 first-stage places; (e) no candidate's decision differs between
NR and model for more than 1 member. Refuted, and the centre and rbar declared ill-conditioned (X itself is
not), if more than 4 members still end on different maxima.

## Entry 13 (2026-12-11 17:54 CST): outcome of P-CR-25; the pilot list on the NR dumps (this one replaces the list of entry 9)

Run D2 `orch-20261211-233415-887dfa1` (model fields, 414 s), run F2 `orch-20261211-234252-8e66647` (NR dumps,
496 s), run G2 `orch-20261211-235144-aed259e` (comparison and pilot); all with the multi-start search
(`multi = 0.03`: 3.0 starts per member on average). Tables: `results/runG2_compare_nr_run.log`,
`results/compare_nr.json`; the list: `results/pilot_peaks_nr.txt`.

| Clause of P-CR-25 | Outcome |
|---|---|
| (a) NR and model on the same maximum for at least 126 of 128, \|ln X ratio\| below 0.4 per cent | HOLDS: 128 of 128 (largest distance after the half cell 0.014 cell, median 0.003); ln(X_NR/X_model) mean -0.136 per cent, sd 0.041, largest 0.256; ln rbar and ln r_m ratios below 7e-4. |
| (b) X rises against the single start for at most 10 members by at most 1.5 per cent, falls for none | HOLDS: 9 (NR, largest 0.75 per cent) and 4 (model, largest 1.2 per cent); none fell. |
| (c) at most 2 searches not converged per set | HOLDS: none (the single start left 4 and 3). |
| (d) the pilot rule picks the same member on NR and model fields in at least 15 of 16 first-stage places | HOLDS: 15 (second stage: 12 of 16). |
| (e) no candidate's decision differs between NR and model for more than 1 member | **FAILS** for L1 with 0.77: 2 members (stratum 7: 18 on the NR fields, 20 on the model fields). X_NR is 0.14 per cent below the model's, and two members sit within 0.3 per cent of 0.77. One member each for A2 full, S587(8) and L1 with 0.883; none for A2(8), B(8), A1, K0. |

What the repair changed: 49 (model) and 55 (NR) of the 128 members have more than one maximum of Cbar_l among
the starts, the runner-up at 0.97 to 1.00 of X. The single start missed the larger one in 3 to 7 per cent
of the members, by at most 1.2 per cent in X. Runs C and D (single start) carry that error; I have not
repeated run C (it would be more than an hour of 16 cores) because it is well below the 3 per cent scatter
of X_c and cannot move a row of the candidate table by more than its quoted error. The centre and rbar are
now reproducible to 0.014 cell and 7e-4 under a half-cell shift of the mesh.

**On the NR members** (128, strata 5 to 8, reader's zeta of dump 7, robust search): X >= 0.77 for 0, 3, 18, 32
of 32; areal average inside rbar at the member's own amplitude (the pipeline's rule, reader's construction):
16, 28, 27, 28 of 32, stratum means 0.402, 0.421, 0.438, 0.439 (no step); the same average on |n| <= 8 inside
r_sh(8): 0, 3, 27, 32; shell criterion on |n| <= 8: 0, 2, 24, 32; C(r_sh) = 0.587 on |n| <= 8: 0, 0, 10, 32; the
pipeline's constant 0.883: 0, 0, 0, 7; type II: none. X_c of the smooth candidates on these members: 0.759
(areal, sd 3.7 per cent), 0.770 (shell, 3.6), 0.793 (C = 0.587, 3.4).

### The pilot list (first stage): NR members, dump 7, reader's construction

X = max over centre and radius of Cbar_l of the reader's zeta; X_c = 0.77. Centre in index units of the dump's
128^3 array (what `nr_member_id.recentre` takes); r_m = r_sh(8) and rbar in cells of that mesh. The dump of
each member (`scratch/orch/<run>/<member>/pbh.sf.00007.dump`) is in the last column of
`results/pilot_peaks_nr.txt`, which also holds the 16 peaks of the second stage.

| bin | rule | member | X | X/X_c | centre (index units of the dump) | r_m cells | rbar cells | r_m/box | C(r_m) | lambda_c: L1 | A2(8) | B(8) | S587(8) | A2 full | type II (8) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | shape+ | s05_20000072127864 | 0.7057 | 0.916 | (14.553, 108.743, 85.919) | 10.45 | 9.13 | 0.0816 | 0.520 | 1.091 | 1.169 | 1.183 | 1.231 | 1.469 | 1.881 |
| 0 | shape- | s07_20000096356729 | 0.7294 | 0.947 | (126.423, 46.099, 4.437) | 10.30 | 14.52 | 0.0804 | 0.583 | 1.056 | 0.973 | 0.989 | 1.015 | 0.804 | 1.551 |
| 0 | short+ | s06_20000073810202 | 0.6789 | 0.882 | (27.368, 23.810, 29.327) | 10.57 | 10.64 | 0.0826 | 0.559 | 1.134 | 1.060 | 1.081 | 1.094 | 1.656 | 1.673 |
| 0 | short- | s05_20000007931501 | 0.7288 | 0.946 | (61.208, 88.069, 127.128) | 10.03 | 12.13 | 0.0783 | 0.555 | 1.057 | 1.054 | 1.069 | 1.106 | 0.809 | 1.690 |
| 1 | shape+ | s05_20000007830243 | 0.7347 | 0.954 | (9.781, 75.811, 60.016) | 10.06 | 9.95 | 0.0786 | 0.535 | 1.048 | 1.125 | 1.142 | 1.176 | 1.318 | 1.797 |
| 1 | shape- | s07_20000096100255 | 0.7460 | 0.969 | (35.523, 61.293, 25.192) | 12.21 | 13.04 | 0.0954 | 0.584 | 1.032 | 0.966 | 0.980 | 1.009 | 1.449 | 1.542 |
| 1 | short+ | s07_20000027710379 | 0.7537 | 0.979 | (43.115, 43.849, 25.444) | 10.90 | 12.42 | 0.0852 | 0.576 | 1.022 | 0.992 | 1.009 | 1.037 | 1.450 | 1.585 |
| 1 | short- | s07_20000018274622 | 0.7694 | 0.999 | (119.467, 30.816, 122.245) | 11.03 | 14.22 | 0.0862 | 0.582 | 1.001 | 0.964 | 0.977 | 1.016 | 0.784 | 1.552 |
| 2 | shape+ | s06_20000092706040 | 0.7781 | 1.011 | (6.484, 25.723, 20.865) | 14.47 | 17.19 | 0.1131 | 0.580 | 0.990 | 1.096 | 1.078 | 1.023 | 1.290 | 1.563 |
| 2 | shape- | s07_20000009358316 | 0.7863 | 1.021 | (32.799, 92.062, 114.638) | 11.09 | 14.00 | 0.0867 | 0.594 | 0.979 | 0.911 | 0.916 | 0.976 | 0.752 | 1.491 |
| 2 | short+ | s07_20000034637066 | 0.7819 | 1.015 | (26.644, 80.595, 116.462) | 11.28 | 13.27 | 0.0881 | 0.576 | 0.985 | 0.984 | 0.999 | 1.037 | 1.357 | 1.585 |
| 2 | short- | s07_20000015871921 | 0.7972 | 1.035 | (59.287, 113.008, 40.258) | 10.26 | 13.35 | 0.0802 | 0.594 | 0.966 | 0.931 | 0.945 | 0.976 | 0.720 | 1.492 |
| 3 | shape+ | s07_20000064084449 | 0.8509 | 1.105 | (16.062, 7.221, 103.321) | 10.40 | 11.05 | 0.0812 | 0.587 | 0.905 | 0.950 | 0.963 | 0.999 | 0.890 | 1.526 |
| 3 | shape- | s08_20000056887361 | 0.8187 | 1.063 | (125.679, 14.573, 17.666) | 11.19 | 13.51 | 0.0874 | 0.613 | 0.940 | 0.864 | 0.875 | 0.913 | 0.694 | 1.395 |
| 3 | short+ | s08_20000047574783 | 0.8481 | 1.101 | (104.192, 87.021, 114.979) | 10.38 | 12.61 | 0.0811 | 0.613 | 0.908 | 0.874 | 0.887 | 0.914 | 1.379 | 1.396 |
| 3 | short- | s07_20000068667162 | 0.8342 | 1.083 | (120.912, 4.747, 14.666) | 10.20 | 11.14 | 0.0797 | 0.595 | 0.923 | 0.939 | 0.957 | 0.974 | 0.749 | 1.488 |

16 peaks, one per member, 16 members, four per bin (the bins hold 40, 22, 17 and 29 of the 128). Against
entry 9: the same 16 members but one (bin 1, "short-": s07_20000018274622 in place of s06_20000017908085,
whose X/X_c of 1.001 on the model field is 0.999 on the NR field), and every centre lower by half a cell.
The remarks of entry 9 hold with that one change: across the four smooth candidates 10 peaks are unanimous
(4 "no": 72127864, 73810202, 07931501, 07830243; 6 "yes": 09358316, 15871921, 64084449, 56887361, 47574783,
68667162) and 6 split them (A2(8) yes, L1 no: 96356729, 96100255, 27710379, 18274622; L1 yes, A2(8) no:
92706040; S587(8) alone no: 34637066); the full profile contradicts the smooth one on 07931501 and
47574783. **Bisection in lambda: the eight "shape" peaks.** s06_20000092706040 has box = 8.85 r_m (below the
README's 9): if that is a limit, its replacement is s06_20000016146265 (second stage; X 0.7705, r_m 10.40 cells).
A remark for the collapse leg: since the dump's zeta is the model field at the cell centres to 3e-4 to 7e-4 of
its rms, a member's zeta can also be made from its seed without the dump.

### Additions to the lists of entry 10

Failed predictions: P-CR-20, the clause on the displacement (0.87 cell: the half-cell offset of the dump's
mesh, which I had not predicted); P-CR-25 (e) (two members flip for L1 with 0.77). An error of mine in entry
9, note (iv): `study_map` does not use its `start` argument. A defect found and repaired: the single-start
search (entry 12). No prediction was scored for runs D2/F2/G2 beyond P-CR-25.
Temporary files added under `scratch/orch/tmp/pbh-criterion/`: `dbg_nr/`, `dbg_nr2/`, `dbg_nr.log`,
`dbg_nr2.log`, `runF.log`, `runG.log`, `runD2.log`, `runF2.log`, `runG2.log`. Nothing deleted.

## Entry 14 (2026-12-11 18:01 CST): the roadmap's section on thresholds, read after the merge; one claim of entry 9 withdrawn; the full-profile shell rule on the pilot peaks

delta/port (b5cbee7a7, merged into this branch) brought `roadmap/sections/06-compaction-threshold.tex`
(owner: the collapse agent; it says its statements about papers were checked in the papers' sources). I
read its subsections on the volume average, on non-spherical data and "Where the literature stops". I have
checked none of its literature statements myself; where I lean on them below I say "per roadmap 06".

**Agreements** (independent work, same results): the general weight identity (4p - 10) of entry 5; the
deficit of the Hawking/area-weighted compaction, -(2/9) sigma_s^2 r^2, and of the coordinate-weighted one,
-(10/9) sigma_s^2 r^2 (entries 5, 6); q = q_l / ((1 - 3 C_l/8)(1 - 3 C_l/4)) (entry 3); 2/5 as the only
value that gives 2/3 for q to infinity; the averaged criterion touching 2/5 on the mean profile (its 0.4007,
my 0.4006) and never reaching it for q_l above about 2; the pipeline's radius against the literature's
(its "18 per cent larger", my r_sh/rbar = 0.84 to 0.86); the need for a variable monotonic in amplitude
whose critical value comes from the collapse runs.

**What it adds, per roadmap 06.** (1) The literature's radius is the FIRST maximum of C; mine is the largest
C_l of the |n| <= 8 profile inside 1.6 rbar (the same thing where that profile has one maximum, which I
have seen in the eight members of `fig/fig_profiles.png` and not counted over all). (2) Spherical simulations
of profiles with a sharp maximum (zeta proportional to exp[-(r/r_m)^(2p)], q_l = p^2 up to 4) collapse at
type-I thresholds 0.44 to 0.66 that follow delta_c(q) with the non-linear q, while the averaged rule fails
there; the threshold enters type II only for q_l above about 6. (3) Unsmoothed stochastic profiles in the
literature show the same disease (several maxima, q of 1e3 to 1e4), and their authors say smooth-profile
criteria cannot be applied to them. (4) C-bar_l, my X, has no threshold in the literature.

**Consequences for my proposal.**
- Point (4) is how the proposal is already framed (X_c = 0.77 is provisional and set by mapping the areal
  rule through the |n| <= 8 profile); the report says so in the first line.
- Point (2) makes the **shell rule on the full profile (B full)** the literature-backed alternative for a
  COHERENT sharp profile, not a strawman: X_c about 0.91 with 10 per cent scatter from peak to peak and a
  16 per cent dependence on the cutoff, P_f1 higher by 14 per cent. Whether incoherent, non-spherical short
  modes act on the collapse like a coherent sharp spherical profile, or are gone by horizon entry, is the
  one question, and only the three-dimensional pilot answers it.
- **Withdrawn**: entry 9's "(c) is the cheapest decisive test of point 1". A spherical run of the full-band
  mean profile (q_l = 2.45) is a coherent sharp profile; per roadmap 06 it should collapse at the shell
  value (8.28 sigma), and it tests the solver in the sharp regime, not the lattice question. Items (a) and
  (b) stand.

**B full on the first-stage pilot peaks** (not in `pilot_peaks_nr.txt`; every candidate's lambda_c of all 32
peaks is in `results/compare_nr.json` under `pilot_nr`; q_l of the full profile runs from 0.6 to 11.4 on
these 16 peaks, against 1.02 to 1.51 on |n| <= 8):

| bin | member | lambda_c (B full) | q_l full | | bin | member | lambda_c (B full) | q_l full |
|---|---|---|---|---|---|---|---|---|
| 0 | s05_20000072127864 | 1.209 | 3.02 | | 2 | s06_20000092706040 | 1.232 | 11.39 |
| 0 | s07_20000096356729 | 1.272 | 2.46 | | 2 | s07_20000009358316 | 1.361 | 7.88 |
| 0 | s06_20000073810202 | 1.265 | 2.19 | | 2 | s07_20000034637066 | 1.098 | 2.78 |
| 0 | s05_20000007931501 | 1.369 | 3.63 | | 2 | s07_20000015871921 | 1.342 | 7.51 |
| 1 | s05_20000007830243 | 1.214 | 4.08 | | 3 | s07_20000064084449 | 0.741 | 0.62 |
| 1 | s07_20000096100255 | 1.212 | 3.27 | | 3 | s08_20000056887361 | 1.303 | 6.26 |
| 1 | s07_20000027710379 | 1.041 | 1.74 | | 3 | s08_20000047574783 | 0.973 | 1.64 |
| 1 | s07_20000018274622 | 1.260 | 3.36 | | 3 | s07_20000068667162 | 1.123 | 2.91 |

So the as-is runs of the first stage separate the hypotheses by a count: peaks predicted to collapse, of 16:
A2(8) 11, B(8) 10, L1 with 0.77: 8 (all of bins 2 and 3), S587(8) 6, **B full 2** (64084449 and 47574783,
both in bin 3), X_c = 0.883: 0, type II: 0 (A2 full: 8, S587 full: 13, for completeness). And the eight
bisections reach every B-full prediction (largest lambda_c 1.37).
