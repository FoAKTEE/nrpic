# g3/scope_check2: independent reading of SCOPE_G3 section 13 (A1-A11) before step 2

Helper of batch 48b (decision 0059 item 5, 0057 item 2). I wrote none of the scope, the review,
step 0/1 or their scripts. Predictions are written here and committed before each registered run;
outcomes after, failed ones included. `$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## 2026-12-01 06:10 PST: what I read, and predictions before any run

Read: `scope/SCOPE_G3.md` (all, section 13 closely), `g3/scope_review/SCOPE_REVIEW.md`,
`g3/step01/JOURNAL.md` and its two scripts, `stage/G2/gate_review/review_check2.py` (bands),
`population/scripts/analyze.py` (TTBox.source, cic), decision 0059. Output of
B-20261201-124716-b4fcace (`newton_wave.json`, figure looked at).

Two readers of my own, both in `scripts/`:
- `own_wave.py`: the Newtonian wave reference R^{N,wave} rebuilt with a different propagation
  scheme: the exact Green's function of h'' + (4/tau) h' + k^2 h = f (homogeneous solutions
  j1(k tau)/(k tau), y1(k tau)/(k tau)), integrated by 8-point Gauss-Legendre per snapshot
  interval, instead of RK4. The source is the code's near-field source as the scope defines it
  (analyze.TTBox.source, taken as the definition of the reference), evaluated on two analysis meshes
  (ng = 64 as the lead, and ng = 128) in one pass. Variants: linear against cubic interpolation of
  the source in tau, every snapshot against every second one, shells 2-8 only, a fine grid in a,
  and a jackknife over band modes.
- `own_band.py`: my own reader of the Z4c dumps (header and block parser, full complex FFT, TT power
  per mode as |P h P|^2 - |tr(P h)|^2/2, band 1 <= rint(|k|/k_f) <= 8), three-dump quadratic
  interpolation of ln P in ln a (the lead: two-dump linear). The "corrected" strain is a definition
  of the lead (gw_diag gauge.tt_strain_from_conformal); I call that function for it and compute the
  band with my own code. Analytic test first: plane TT wave h_xx = -h_yy = A cos(2 k_f z): band A^2.

Predictions (each can fail):

Newtonian wave reference (A3, A11):
- W-a [JUDGEMENT]: my Green's-function propagation of the same source (ng = 64, linear in tau)
  reproduces the lead's R^{N,wave} (-0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050 at
  a = 4, 8, 16, 25, 32, 49, 66) within 0.002 at every epoch. Refuted above 0.01 at any epoch (then
  the propagation scheme is itself an error of the reference of the size of the residual).
- W-b: cubic against linear source interpolation changes R^{N,wave} by at most 0.005 at every epoch;
  every second snapshot against every snapshot by at most 0.01. Refuted above 0.02 at a = 49 or 66.
- W-c: analysis mesh ng = 128 against 64 changes R^{N,wave} by at most 0.01 at a >= 16. Refuted
  above 0.03 at a = 49 or 66 (then the reference's own mesh error is of the size of |Delta R|).
- W-d: the +0.164 at a = 49 is carried by shell 1: with shells 2-8 only R^{N,wave}(49) is below
  +0.08. Refuted at +0.12 or more.
- W-e: the a = 49 value is a feature of a few oscillating horizon-scale modes, not a plateau:
  on a fine grid R^{N,wave} varies by more than 0.05 over 40 <= a <= 60. Refuted below 0.03.
- W-f (not about the reference's error but about its meaning) [JUDGEMENT]: the mode jackknife
  (R^{N,wave} from 20 random halves of the band modes) scatters by at least 0.03 at a = 49; it says
  how much a reference built from this few-mode band would move with the realisation, which no run
  of the plan measures for Delta R (no seed-2 Newtonian pair exists at L = 8, 128^3).

GR band (A1, A2, L1'):
- G-0: my reader gives the band of the analytic plane wave as A^2 within 1e-12, and the files' form
  over (c_f a) of that wave as A^2 times q = 1 (an axis mode of shell 2) within 1e-12.
- G-a: R_rel of the eta-1 pair (S-a at a, gd1 at 2a; raw exact band) reproduces the lead's -0.199,
  +0.021, +0.002, -0.059, -0.038, +0.179, +0.005 within 0.003. Refuted above 0.01 at any epoch.
- G-b: the eta difference R_rel(S-c/S-b) - R_rel(S-a/gd1) is at most 0.003 in magnitude at every
  epoch (lead: <= 0.0017). Refuted above 0.01.
- G-c: R_l (L1'/gd1, same a) reproduces the lead's raw values (1.005, 0.965, 0.980, 1.002, 1.000,
  1.001, 0.998 at a = 16, 25, 32, 49, 64, 100, 132) within 0.003, and the corrected values (0.979,
  0.968, 0.982, 0.999, 0.998, 1.000, 1.000) within 0.003. Refuted above 0.01.
- G-d (A1's q): the shell weight q = (files' form)/(c_f a x exact band) differs between the 0.028
  member at a and the 0.014 member at 2a by at least 3 per cent at some epoch, and R_rel through
  (files' form)/(c_f a) differs from the exact one by at least 0.02 at some epoch. Refuted if both
  stay below (then A1's widening, "the second still carries q", has no consequence here).

Combination (no new run; arithmetic on the outputs) [JUDGEMENT]: Delta R = R_rel(eta 1) -
R^{N,wave} stays within |Delta R| <= 0.05 at every epoch with my readers (lead: <= 0.045), and the
reference's own spread (largest of W-a, W-b, W-c changes) is below 0.045 at a = 49 and 66 but not
below a tenth of it.

## 2026-12-01 06:16 PST (labelled 06:20 before I read the clock; commit eb5cb5af7): G-0 held; prediction A for the absolute band (item 3), before own_abs.py runs

- G-0 HOLDS (B-20261201-141359-c3ea71b, first log line): plane TT waves give band/A^2 - 1 = 4e-16
  (axis mode of shell 2, q - 1 = 0) and 0 (mode (1,1,0) of shell 1, q - 2 = 0).
- The first own_wave run B-20261201-141215-bf0765f FAILED in its self-test (my closed form solved a
  stacked 2x2 system for an array of k; numpy refused it), exit 1, closed as failed; fixed and rerun
  as B-20261201-141229-a17e8db, whose self-test passes: Green's function against the closed form
  with a constant source, 2.4e-14 at k = 1, sqrt 2, 8.4 k_f, tau up to 2 sqrt(132).

Item 3 asks what a reader outside the track would conclude from R_s (5-41 per cent between the
driver and zero shift) next to the insensitivity within the driver family. A ratio of two gauges
says nothing about which of them, if either, carries the Newtonian-propagated band. `own_abs.py`
reads the absolute band strain of each GR member (raw, exact band, 1 ppc) against the Newtonian
references of the same particles (quasi-static and wave), per amplitude and gauge.
- A-1 [JUDGEMENT: the Gamma driver drives toward Gamma~^i = 0, a spatially transverse gauge like the
  spatial part of the Poisson gauge in which the Newtonian TT source is written]: for 0.014 in the
  driver, h_GR/h_wave lies within 0.85-1.15 at a = 49-132. Refuted if it leaves 0.75-1.25 at any a
  in 16-132 (then the driver's late band is not the Newtonian-propagated band either, and R_rel's
  agreement with R^{N,wave} is an agreement of ratios only).
- A-2: the zero-shift member of 0.014 departs from the wave band by more than 20 per cent at
  a = 100 (it is 1/0.768 = 1.30 times the driver's corrected band there, A1). Refuted below 20.
- Early epochs (a = 4-16) are a check of units: the GR and Newtonian bands agree within 15 per cent
  in both gauges (G3-8's zero-shift comparison found 9-13 per cent at 6 <= a <= 20); refuted above
  30 per cent (then the normalisations differ and A-1, A-2 are void).

## 2026-12-01 06:27 PST: outcomes G-a to G-d (B-20261201-141359-c3ea71b, 139 dumps, 42 with the corrected strain; own_band.png looked at)

- G-a HOLDS: R_rel of the eta-1 pair (S-a at a, gd1 at 2a; raw exact band) with my reader:
  -0.1990, +0.0219, +0.0016, -0.0593, -0.0381, +0.1791, +0.0050 at a = 4, 8, 16, 25, 32, 49, 66;
  own minus lead within 0.0009 (largest at a = 8). Zero-shift pair: -0.1988, +0.0234, +0.0040,
  -0.0735 at a = 4-25, own minus lead within 0.0005.
- G-b HOLDS: R_rel(eta 2) - R_rel(eta 1) = +0.0002, +0.0002, +0.0006, +0.0010, +0.0008, +0.0008,
  -0.0017. Band ratio eta 2/eta 1 at 0.014 and equal a (raw): 0.9976-1.0011 over a = 16-132.
- G-c HOLDS: R_l (L1'/gd1) raw 1.0050, 0.9651, 0.9798, 1.0017, 0.9995, 1.0012, 0.9984 and
  corrected 0.9793, 0.9681, 0.9818, 0.9987, 0.9978, 0.9997, 1.0003 at a = 16, 25, 32, 49, 64, 100,
  132; own minus lead within 0.0005 everywhere. So L2 (outside 0.98-1.02 at a = 16 corrected and
  a = 25 both; nothing beyond 5 per cent) and L3 (|R_l - 1| <= 0.0003 at a = 100, 132 corrected)
  read as the lead read them.
- G-d HOLDS: q(0.028, a)/q(0.014, 2a) - 1 = -0.019, +0.100, -0.059, +0.008, +0.028, -0.012, -0.086
  (q from 1.306 to 1.469), and R_rel through (files' form)/(c_f a) differs from the exact one by
  -0.008, +0.050, -0.030, +0.004, +0.013, -0.007, -0.044. The files' form itself gives R_rel =
  -0.44 to -0.17 (the 2^(-1/2) offset of B1). A1's withdrawal of both forms is needed: the second
  form alone would have moved R_rel by up to 0.05, the size of the residual it is meant to judge.
- Residual against the lead's R^{N,wave} with my GR numbers: Delta R = +0.009, +0.009, +0.004,
  -0.024, -0.034, +0.015, -0.045 (the lead: +0.009, +0.008, +0.004, -0.024, -0.034, +0.015, -0.045).

## 2026-12-01 06:35 PST (labelled 06:40 before I read the clock): outcomes W-a to W-f (B-20261201-141229-a17e8db, 340 + 233 snapshots, 1388 band modes on both analysis meshes; own_wave.png looked at)

- W-a HOLDS: my Green's-function propagation (self-test 2.4e-14) of the same source gives
  R^{N,wave} = -0.2085, +0.0126, -0.0022, -0.0353, -0.0041, +0.1636, +0.0504 at a = 4-66; minus the
  lead's RK4 values: within 0.0005 at every epoch. The propagation scheme is not an error term.
- W-b HOLDS: cubic spline against linear interpolation of the source in tau: <= 3e-5; every second
  snapshot (dt = 0.125) against every one: <= 1e-4. The snapshot cadence is not an error term.
- W-c FAILED as written, NOT refuted: analysis mesh ng = 128 against 64 changes R^{N,wave} by
  +0.0001, -0.0005, -0.0003, -0.0064, -0.0081, +0.0068, -0.0218 at a = 4-66; above 0.01 at a = 66
  (bound 0.03 not reached). At a = 66 the reference's own analysis-mesh change is half the residual
  it judges: Delta R(66) = -0.045 with ng = 64 becomes -0.024 with ng = 128.
- W-d HOLDS: the a = 49 excess is shell 1's. Per shell at a = 49: +0.208 (n = 1), +0.053 (2), +0.006
  (3), -0.025 (4); shells 2-8 alone +0.038. Shell 1 carries 78 per cent of the 0.028 member's band
  power at a = 49 (72-79 per cent at every epoch from a = 8 on).
- W-e HOLDS: on a fine grid (140 epochs) R^{N,wave} rises from +0.08 at a = 40 to +0.164 near a = 49
  and falls to +0.05 at 66: range 0.085 over 40-60. The +0.164 is the crest of one oscillation of
  shell 1, not a plateau; near a = 49 it is flat (d R/d ln a = 0.05, so a 2 per cent shift of the
  stage moves it by 0.001), at a = 25-32 and 60-66 it is not.
- W-f FAILED as written: the half-mode jackknife scatters R^{N,wave} by 0.026 at a = 49 (bound
  0.03), but by 0.060, 0.052, 0.034, 0.011, 0.023, 0.026, 0.068 at a = 4-66. A band whose power is
  three-quarters in shell 1 (18 modes) gives a ratio statistic that moves by 0.02-0.07 with the
  modes it contains [JUDGEMENT: a proxy for the realisation scatter of R_rel; divide by about
  sqrt 2 for the full band]. This scatter is common to R_rel and R^{N,wave} on one realisation and
  largely cancels in Delta R; it does not cancel in a seed scatter of R_rel alone.
- Combination: Delta R = GR(eta 1) - R^{N,wave}: +0.009, +0.008, +0.004, -0.024, -0.034, +0.015,
  -0.045 (ng = 64); with ng = 128: +0.009, +0.009, +0.004, -0.018, -0.026, +0.009, -0.024. The
  reference's measured own spread (largest of the three variants) is 0.0001-0.008 at a <= 49 and
  0.022 at a = 66: below 0.045 everywhere, as predicted, and not below a tenth of it at a = 66.
  Not measured by any run: the Newtonian member's own particle-mesh resolution (both members ran
  with the 128^3 Fourier Poisson solver) and a second seed of the Newtonian pair.

## 2026-12-01 06:37 PST (labelled 06:42 before I read the clock): outcomes A-1, A-2 and the unit check (B-20261201-142636-0c4d0c6; own_abs.png looked at)

h_GR/h_wave (raw exact band, 1 ppc; Newtonian wave band of the same particles, ng = 64):
- 0.014, Gamma driver (gd1): 1.015, 1.014, 1.013, 1.005, 1.015, 1.054, 1.086, 1.043 at a = 4, 8, 16,
  32, 49, 64, 100, 132.
- 0.014, zero shift (zs1): 1.015, 1.014, 1.009, 0.998, 1.108, 1.555, 4.52, 8.66.
- 0.028, Gamma driver (S-a): 1.027, 1.022, 1.009, 0.992, 1.018, 1.105, 0.998 at a = 4, 8, 16, 25, 32,
  49, 66.
- 0.028, zero shift (s028_zs): 1.026, 1.020, 1.004, 1.082 at a = 4-25.
- Unit check HOLDS: within 3 per cent at a = 4-16 in all four members (against the quasi-static near
  field 0.85 at a = 4: the wave transient, as N6 and G-early found).
- A-1 HOLDS: the driver's band equals the Newtonian-propagated band of its own particles within
  1.6 per cent to a = 49 and within 9 per cent to a = 132 (0.014); within 10.5 per cent to a = 66
  (0.028). The largest departures sit at equal stage (0.028 at a = 49: 1.105; 0.014 at a = 100:
  1.086), which is why they nearly cancel in R_rel.
- A-2 HOLDS, by far: the zero-shift raw band leaves the wave band from a ~ 49 (x1.11) and is 4.5 and
  8.7 times it at a = 100 and 132. (R_s of A1 is the corrected band, 0.768 and 0.591 there; the
  corrected strain removes most of the zero shift's excess but not all; I did not read the corrected
  zero-shift band.)
- Meaning for item 3 [JUDGEMENT]: the 5-41 per cent of R_s is the zero shift leaving the Newtonian
  band, not an uncertainty of the driver's band of that size. That makes the driver band a
  well-identified coordinate observable (the one a Newtonian N-body code plus linear tensor
  propagation computes), not a gauge-invariant one.

## 2026-12-01 06:40 PST: close

CHECK.md written. Line: step 2 may be queued as written. B1 answered; B2 answered in part (the eta
leg does not probe the shift's presence; the zero-shift pair bounds the shift's share in R_rel by
0.014 only to a = 25); B3 answered (R^{N,wave} reproduced within 5e-4 by an independent
propagation; its analysis-mesh change is 0.022 at a = 66). With A5's terms filled as stated, the
threshold is 0.047-0.11 at a = 16-32 and 0.12-0.19 at a = 49-66 against a measured |Delta R| <= 0.045:
step 2 cannot end in a claimed departure, only in a bound. Requests R1-R5 to the lead. No local run
of mine is still running; nothing writes into the worktree.
