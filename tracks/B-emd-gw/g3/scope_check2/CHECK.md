# Independent reading of SCOPE_G3 section 13 (A1-A11), before step 2

Reader: helper g3/scope_check2 of batch 48b (decision 0059 item 5, decision 0057 item 2),
2026-12-01 06:09-06:42 PST. I wrote none of `scope/SCOPE_G3.md`, the review
(`../scope_review/SCOPE_REVIEW.md`), the lead's checks (`../scope_check/`) or steps 0 and 1
(`../step01/`). Read at commit 9b682b087 (section 13 as committed in 29950b58f and later).
Predictions were committed before each run (`JOURNAL.md`, 3e441380b and eb5cb5af7). Readers of my
own: `scripts/own_wave.py` (R^{N,wave} by an exact Green's function), `scripts/own_band.py` (dump
parser and TT band), `scripts/own_abs.py` (absolute band against the Newtonian references). Of the
lead's code only two definitions were called: the Newtonian source (`population/scripts/analyze.py`
TTBox.source) and the corrected strain (`gw_diag` `gauge.tt_strain_from_conformal`). No card time.

| Run | What | State |
|---|---|---|
| B-20261201-141215-bf0765f | own_wave.py, first attempt | FAILED in its own self-test (my bug), exit 1, on record |
| B-20261201-141229-a17e8db | own_wave.py: R^{N,wave}, variants, shells, fine grid, jackknife | completed; `own_wave.png` looked at |
| B-20261201-141359-c3ea71b | own_band.py: R_rel (eta 1, eta 2, zero shift), R_l, q | completed; `own_band.png` looked at |
| B-20261201-142636-0c4d0c6 | own_abs.py: h_GR/h_N per member and gauge | completed; `own_abs.png` looked at |

**Step 2 may be queued as written** (A2 at eight per cell, L1, L4, seed 2). None of its runs is
wasted and each can fail on something (survival, G3-1 at 0.028, the constraint trigger, the size of
the slicing term). But its science outcome is fixed in advance: no relativistic departure will be
claimed, whatever the runs show (section 4). Before G3-6 is judged on the step-2 runs, the five
should-change items of section 2 belong in the scope (R1-R5). None of them needs card time except
R3 (0.1 card-h).

## 1. Blocking items of the review

**B1 (estimator offset by 2^(-1/2)) -> A1: ANSWERED.**
- [VERIFIED, B-20261201-141359-c3ea71b] My reader gives a plane TT wave's band as A^2 within 4e-16.
  It gives the shell weight q = 1 for an axis mode of shell 2 and q = 2 for the mode (1,1,0),
  exactly. The cause A1 names is right: rint(sqrt 2) = 1 puts the off-axis modes of shell 1 at twice
  the k^2 of their shell.
- [VERIFIED, same run] On the step-1 members the files' form gives R_rel = -0.44 to -0.17 (the
  offset of B1). The files' form divided by c_f a still carries q, which runs from 1.306 to 1.469;
  q(0.028, a)/q(0.014, 2a) - 1 reaches +0.100 (a = 8) and -0.086 (a = 66). That moves R_rel by up to
  0.050 and 0.044, the size of the residual it is meant to judge. A1 was right to withdraw both
  forms.
- [VERIFIED] The exact per-mode band is what step 1 used: my R_rel of the eta-1 pair, -0.1990,
  +0.0219, +0.0016, -0.0593, -0.0381, +0.1791, +0.0050 at a = 4-66, is within 0.0009 of the lead's.
  RE-R (A11: 2e-15 after the float64 fix) is the lead's test; mine is G-0.

**B2 (no leg separates a shift effect from a relativistic one) -> A2 with A11: ANSWERED IN PART.**
- [VERIFIED, same run] The eta leg reads as the lead read it. R_rel(eta 2) - R_rel(eta 1) =
  +0.0002, +0.0002, +0.0006, +0.0010, +0.0008, +0.0008, -0.0017 at a = 4-66. The band ratio eta 2/1
  at 0.014 is 0.998-1.001 over a = 16-132. A2's first part holds. Its second part (difference
  >= 0.06 at a = 49-66) failed. That outcome is recorded in `../step01/JOURNAL.md` but not yet in
  section 13 (R4).
- [JUDGEMENT] The eta leg does not separate what B2 asked to separate. The shift's effect on the
  band (R_s = 0.983, 0.947, 0.768, 0.591 at a = 49, 64, 100, 132) comes from having a shift at all,
  and changing its damping from 1 to 2 does not probe that. The only run that does is the zero-shift
  pair, and it exists only to a = 25. There R_rel(zero shift) - R_rel(driver) = +0.0002, +0.0015,
  +0.0024, -0.0142 at a = 4, 8, 16, 25 (my reader). After a = 25 nothing measures the shift's share
  in R_rel directly.
- What makes B2's risk harmless is the change in what is claimed, not the eta leg. A11 claims no
  relativistic departure, the "cannot claim" paragraph after A2 says plainly why, and B3 below and
  section 5 add indirect evidence. The 0.014 driver band follows a gauge-free Newtonian computation
  in absolute amplitude within 1.5 per cent to a = 49. A shift effect that did not follow the stage
  would have to cancel against that agreement by chance. B2 can no longer cause a wrong claim. It is
  still not measured after a = 25, so no bound on a relativistic departure after a ~ 30 can carry a
  shift term.

**B3 (the Newtonian limit of the measure is not shown) -> A3 with A11 (R^{N,wave}): ANSWERED.**
Checked with an independent propagation [VERIFIED, B-20261201-141229-a17e8db]:
- W-a: the exact Green's function (self-test 2.4e-14) gives R^{N,wave} = -0.2085, +0.0126, -0.0022,
  -0.0353, -0.0041, +0.1636, +0.0504 at a = 4-66, within 0.0005 of the lead's RK4. The Newtonian
  wave reference does produce the +0.164 at a = 49.
- W-d, W-e: the +0.164 belongs to shell 1. Shell 1 alone gives +0.208 there and shells 2-8 give
  +0.038; shell 1 carries 78 per cent of the 0.028 band power. On a fine grid it is the crest of one
  oscillation, rising from +0.08 at a = 40 and falling to +0.05 at a = 66. Near the crest
  dR/d ln a = 0.05, so a 2 per cent error in the stage moves it by 0.001.
- [VERIFIED, B-20261201-142636-0c4d0c6] Stronger than A11's ratio argument: the absolute band of
  each driver member equals the Newtonian-propagated band of its own particles. h_GR/h_wave =
  1.015, 1.014, 1.013, 1.005, 1.015, 1.054, 1.086, 1.043 at a = 4-132 (0.014), and 1.027, 1.022,
  1.009, 0.992, 1.018, 1.105, 0.998 at a = 4-66 (0.028). The a = 49 excess is a propagation effect
  of Newtonian sources, as A11 says.
- The reference's own error (asked in the task):
  - Propagation scheme: below 0.0005 (W-a).
  - Interpolation and cadence: below 1e-4 (W-b).
  - Analysis mesh (ng 128 against 64): 0.0001-0.008 at a <= 49 but 0.022 at a = 66 (W-c failed as
    written, not refuted). With ng = 128 the residual Delta R(66) is -0.024, not -0.045.
  - Seed: not measured (no second Newtonian realisation at L = 8).
  - Newtonian particle mesh: not measured (both members on the 128^3 Fourier solver).
  - So the measured part is below |Delta R| <= 0.045 at every epoch, but at a = 66 it is half of
    it, and two parts are unmeasured. A5 has no term for it (R1).

## 2. Should-change items of the review

| Review item | Amendment | Reading |
|---|---|---|
| S1 Weyl admission | A4 | ANSWERED. Rule of a third; the median fails (0.035/0.067 = 0.52, arithmetic on the quoted values, not re-measured); the 10:58 inference withdrawn. |
| S2 significance, 0.028 mesh error | A5 | ANSWERED IN PART. Threshold 3x each gauge difference and the e terms are right. But (a) e has no term for the reference's own error, which A11 made necessary (R1). (b) e_seed is defined for R_rel. The realisation scatter of this few-mode band is common to R_rel and R^{N,wave} (half-mode jackknife 0.011-0.068, W-f), so it must be measured on Delta R, which needs a seed-2 Newtonian pair (R2). (c) The 64^3/128^3 pair that A5 names as the cheap measure of e_M(0.028) is in no step of A10 (R3). |
| S3 constraints | A6 | ANSWERED (text). Window maximum, usability rule, 27-per-cell trigger. Mr values not re-read by me. |
| S4 criteria that cannot fail | A7 | ANSWERED. G3-1 at 0.028 now has its 1 ppc partner (S-a), G3-8 has a number, G3-3 is replaced for R_rel by G3-4b. G3-6 now compares with R^{N,wave} (A11), but section 10's pointer names only A5 and A7 (R4). |
| S5 F256 | A8 | ANSWERED. |
| N1-N6 | A9, A11 | ANSWERED. N1 sums re-added: 24.2-37.5 and 32.2-53.9; with step 1 24.8-38.4 and 32.8-54.8. Step 1 used 0.798 card-h (four manifests). N6: A11's step-0 outcome; my early R_rel of the zero-shift pair follows R^{N,wave} within 0.011 at a = 4-16, as A11 states. |
| order | A10 | ANSWERED; step 1 ran as written. |

Requests R1-R5 (to the lead; before G3-6 is judged, not before queueing):
- R1. Add the reference's own error to e in A5. Measured here: analysis mesh <= 0.008 at a <= 49
  and 0.022 at a = 66. Add a Newtonian particle-mesh leg on processors: the same particles on a 64^3
  Fourier mesh. That needs a deck change only [TO VERIFY: that run_newton.sh accepts the particle
  file of another mesh]. Quote Delta R on the analysis mesh of the GR members (ng = 128) or show
  why 64 is right.
- R2. A seed-2 Newtonian pair at 128^3, L = 8, on processors, scheduled with the GR seed-2 members.
  Each of the existing two took 12.5 h on one core (manifests of B-20261124-172958-fc4a2cf and
  -73b0662). e_seed is then the seed scatter of Delta R. Without it, the seed-2 GR members measure
  the common propagation scatter and inflate the threshold (section 4).
- R3. Put the 64^3/128^3 pair at both amplitudes (A5's alternative, 0.1 card-h) into step 2. It
  measures the mesh change of R_rel directly. A5 instead adds e_M of the two members in quadrature,
  which assumes uncorrelated errors and gives 3e ~ 0.12 at a = 49-66.
- R4. Bring the step-1 outcomes into section 13 (A2 survival held; A2 first part held, second
  failed; L2 failed not refuted; L3 held; R_l values). Name A11 in the pointer of section 10 for
  G3-6, and in section 2's derived statistic.
- R5. Before the step-2 numbers are read, write the expected size of the leading relativistic
  correction to the band at a = 16-66, with a locator (kb). Without a predicted size, a bound X
  cannot be compared with anything (section 4).

## 3. Notes

- [VERIFIED] A11's smaller numbers hold. The references differ by 0.008 at a = 16 (-0.002 against
  -0.010). The zero-shift GR pair follows R^{N,wave} within 0.011 at a = 4-16. Batch 45's +0.026 at
  a = 25 mixed shift gauges (zero-shift pair: -0.0735 with my reader).
- [VERIFIED] L2 and L3 read as the lead read them. My R_l is within 0.0005 of the lead's in both the
  raw and the corrected band at every a. Corrected: 0.979, 0.968, 0.982, 0.999, 0.998, 1.000, 1.000
  at a = 16, 25, 32, 49, 64, 100, 132.
- Not checked by me: Delta R in the corrected rather than the raw band. A11 compares the raw GR band
  with a gauge-free Newtonian band; the corrected one may differ at late a. A6's Mr values. A4's
  mesh and gauge numbers (taken from the text). The section-8 first-source items.
- The science prediction of section 10 ("first significant departure, if any, at a = 49-66") is
  expected to fail (A11), and should be judged as written, as A11 says.

## 4. Can step 2 end with a statement that could have come out otherwise? (item 2)

Smallest relativistic departure A5 lets the plan call significant, |Delta R| > max(3e, 3 x slicing
term, 3 x eta term), with the terms not yet measured filled in as stated [arithmetic on quoted and
measured numbers; JUDGEMENT on the fills]:

| a | measured abs(Delta R), ng 64 / 128 | 3e, no seed term | 3e, seed proxy | 3 x slicing bracket | 3 x eta | reference spread |
|---|---|---|---|---|---|---|
| 16 | 0.004 / 0.004 | 0.047 | 0.086 | 0.077 | 0.002 | 0.0003 |
| 25 | 0.024 / 0.018 | 0.047 | 0.053 | 0.110 | 0.003 | 0.006 |
| 32 | 0.034 / 0.026 | 0.047 | 0.067 | 0.059 | 0.002 | 0.008 |
| 49 | 0.015 / 0.009 | 0.119 | 0.131 | 0.002 | 0.002 | 0.007 |
| 66 | 0.045 / 0.024 | 0.119 | 0.186 | 0.003 | 0.005 | 0.022 |

How the columns were filled:
- e_M(0.014, 2a) is the 256/128 mesh change of the band at 1 ppc in the driver: within 1.1 per cent
  to a = 64 and 2.8 per cent to 132 (`stage/G2/GATE_REVIEW.md` P4 table). e_M(0.028, a) is
  unmeasured and set equal to it (stage similarity). The two are added in quadrature, as A5 says.
- Seed proxy: half-mode jackknife std / sqrt 2 (W-f).
- Slicing bracket: L4 not run. If the lapse effect followed coordinate time and not the stage, it
  would put R_l(a)/R_l(2a) - 1 into R_rel. Computed from my raw R_l: 0.026, 0.037, 0.020, 0.0005,
  0.001.
- eta term from G-b.

Reading [JUDGEMENT]:
- Below the threshold at every epoch. The residual is at most 0.72 of the smallest threshold
  (a = 32), and at most 0.38 at a = 49-66.
- To cross the threshold the step-2 runs would have to move Delta R by >= 0.07 at a = 49-66.
  - A2 cannot. It differs from S-a only in sampling, and the band moved by 1e-5 between 1 and
    8 ppc (RE1, 0.014).
  - L4 and seed 2 only add terms to the threshold.
- So "no relativistic departure is claimed" is the outcome step 2 will produce whatever its runs
  show. As a detection test, step 2 cannot come out otherwise.
- What can come out otherwise is the bound. The statement the runs can support is "in the
  Gamma-driver family, at 128^3, the band of the pair follows the Newtonian-propagated band of the
  same particles to |Delta R| < X(a)".
  - X(a) is about 0.05-0.11 at a = 16-32 and 0.12-0.19 at a = 49-66 as the terms stand.
  - A5 forbids any statement at a >= 49 until e_M(0.028) is measured. Strictly, that includes the
    bound.
- Two cheap measurements would make the bound sharp enough to mean something: R3, which can
  replace the quadrature sum by a direct and probably much smaller mesh change of R_rel, and R2.
  Even then, the bound is a result only if it is compared with an expected relativistic correction
  (R5). Without one, G3's answer to "when do relativistic corrections become significant" is "not
  in this box to a = 66, at X", with X larger than any effect anyone has predicted for it here.
- Another statistic is now available that does not lean on the similarity: the absolute departure
  h_GR/h_wave - 1 per member. In the 0.014 driver member it is 0.5-1.5 per cent to a = 49 and 4-9
  per cent at a = 64-132. Its numerical error is known to 2.8 per cent. Its gauge dependence is the zero shift's
  divergence (section 5), so it is no better as a relativistic measure. It is a cleaner test of the
  code against the Newtonian limit.

## 5. What the track may claim about the gauge (item 3)

Measured [VERIFIED; runs as named]:
- The band moves by 1.7, 5.3, 23 and 41 per cent in amplitude between the Gamma driver and zero
  shift at a = 49, 64, 100, 132 (R_s, corrected band, A1, B-20261129-085800-8eb4cc6).
- Within the driver family it moves by at most 0.24 per cent with the damping (eta 1 to 2) and
  0.2 per cent with the lapse condition after a = 49. The lapse moves it by up to 3.5 per cent
  (raw; 3.2 corrected) at a = 16-32 (my G-b, G-c).
- The driver's band equals the Newtonian-propagated band of its own particles within 1.5 per cent
  to a = 49 and 9 per cent to a = 132 (0.014), and within 2.7 per cent to a = 32 and 10.5 per
  cent to a = 66 (0.028).
- The zero shift's raw band leaves the Newtonian one from a ~ 49: 1.11, 1.56, 4.5 and 8.7 times it
  at a = 49, 64, 100, 132 (B-20261201-142636-0c4d0c6).

What a reader outside the track would conclude [JUDGEMENT]:
- The late band strain of the conformal metric is a coordinate observable. Its value depends on the
  spatial coordinate condition (shift or no shift) at the level of tens of per cent after collapse.
- Its insensitivity to eta and to the slicing says that those two settings do not reach the
  freedom that matters. It does not say that the number is gauge independent. "Robust within the
  Gamma-driver family" is a true and weak statement. The family was chosen, and only its
  parameters were varied.
- The new fact is which coordinate observable the driver band is: the one a Newtonian N-body code
  with linear tensor propagation computes for the same particles, to 1.5-10.5 per cent. The 5-41 per
  cent is the zero shift leaving that band as matter clusters (the raw zero-shift band grows to 8.7
  times it). It is not an uncertainty of the driver band of that size.
- What the track may write:
  - "In the Gamma-driver gauge the band strain of the box agrees with the Newtonian N-body plus
    linear tensor estimate of the same particles to X per cent (a, amplitude); with zero shift it
    does not after a ~ 50."
  - "The pair similarity holds against that estimate to |Delta R| < X(a)."
- What it may not write:
  - that the band strain or R_rel is gauge invariant;
  - that the driver's 5-10 per cent absolute excess near the stage sigma1 a ~ 1.4 is relativistic.
    It sits within the mesh error plus an unmeasured gauge term.
  - that the zero-shift excess is radiation.
- A statement independent of the gauge still needs an invariant band observable (A2's "cannot
  claim" paragraph). I agree it belongs to G4 or later.

## 6. Requests

- To the lead of B-emd-gw: R1-R5 above. R1, R2 and R5 need processors or text only. R3 needs about
  0.1 card-h. Also, when queueing step 2, the disk line of decision 0059 item 7 for A2 at eight per
  cell.
- To core: none.
- To orch: none, unless the lead disputes the line above. In that case the question is whether G3-6
  may be judged before R1-R3.
