# Independent review of `scope/SCOPE_G3.md` (Track B, gate G3), before its production runs

Reviewer: helper g3/scope_review of batch 43, 2026-11-28 11:42-12:02 PST. I wrote none of the scope, none
of the population runs and neither G2 review. Reviewed: `scope/SCOPE_G3.md` at 29a60ea47 (first
committed c5f09ad48, 10:34:24 PST), against decision 0051 item 1, decision 0054 item 4, and the
conditions and reservations of `stage/G2/GATE_REVIEW.md` (parts 1 and 2). Predictions were written
and committed before my calculation (`JOURNAL.md`, c07b73a08). My numbers come from one registered
processor run, **B-20261128-195432-abda58d** (`scripts/review_calc.py`; figure `review_calc.png`
looked at). An earlier attempt, B-20261128-195349-a08d583, failed with no output and stays on
record. No card time was used. Labels: [VERIFIED] read in a registered run or a file; [BACKGROUND]
a standard result; [JUDGEMENT] my inference; [TO VERIFY] open.

**Verdict: change these items first: B1, B2, B3 (blocking), and S1-S4 should change. Then queue,
in the order of section 4. Do not queue the production set as it is written.** B1 is a fix to the
text alone. B2 adds about 0.6-0.9 card-hours of runs at one particle per cell, or 2.3-3.6 at
eight. B3 needs processor work only.

## 1. Findings, ranked

### Blocking

**B1. The estimator named for h_B carries a factor sqrt(a), so R_rel as written is offset by
about -0.29.** Scope item 2 defines h_B^2 = sum_{n<=8} S_n/n^2 over `spec_cor`. `Modes.measures`
(population/scripts/analyze_gr.py:121-129) and `bands()` (stage/G2/gate_review/review_check2.py:
66-79) build S_n from each mode's power times k^2 a/(32 pi rho_c). Dividing by n^2 removes the
k^2 but leaves the a. In the reviewer's rows, files' form over band power rises by 5.43 from
a = 25 to 132, while a rises by 5.29 (P1, run abda58d). Every G2 comparison was taken at equal a,
so the factor cancelled there. R_rel compares a with 2a, so there it does not cancel. On the
existing members (1 ppc, raw), R_rel in the files' form is -0.317, -0.279, -0.300, -0.172, -0.310
at a = 16, 25, 32, 49, 66. Without the factor a the same data give -0.034, +0.019, -0.010,
+0.171, -0.025. The two agree with R_form = (1 + R_free)/sqrt(2) - 1 to 2e-4 (P2) [VERIFIED].
Read as written, the scope's prediction (|R_rel| < 0.10 at a <= 32) is refuted by the estimator
itself, and G3-6 would call every epoch "significant". The reader test RE0 checked the exact form
at a = 1 only, where the factor cannot show.
*Proposed wording (item 2):* "h_B^2 = sum_{n=1}^{8} S_n/(n^2 c_f a), c_f = k_f^2/(32 pi rho_c),
or equivalently the exact per-mode band power (`raw_exact`, `cor_exact` of
review_check2.py). Before any G3 number, the R_rel reader is tested on two synthetic TT fields
related by h(2 sigma, a) = 4 h(sigma, 2a): R_rel = 0 to 1e-6."

**B2. No leg of the run list can separate a shift effect in R_rel from a relativistic one, and
the existing data already show a departure that a shift effect could explain.** The measured shift
dependence of the band strain (R_s = 0.984, 0.950, 0.803, 0.643 at a = 49, 64, 100, 132) belongs
to the 0.014 member only. R_rel compares the 0.028 member at a with the 0.014 member at 2a. If
the shift's effect followed the coordinate time and not the stage (H_clock), the Gamma driver
alone would put R_s(a)/R_s(2a) - 1 into R_rel. That is +0.000, +0.019, +0.052, +0.215, +0.460 at
a = 16, 25, 32, 49, 66 (P3). If it followed the stage, it would add nothing. The existing band
data, read at 1 ppc with the 0.028 member in the driver from a = 26.3, give R_rel = +0.171 at
a = 49 (largest +0.177 at a = 50.8) and -0.025 at a = 66 (P2) [VERIFIED].

- At a = 66 the data rule H_clock out.
- At a = 49 the data sit inside the bracket. The shift's share is therefore unmeasured exactly
  where the scope expects its first departure (a = 49-66).

Mesh and particle errors (3e) are 0.119 at a = 49 (section 2), so G3-6 as written would call the
+0.17 a "significant" relativistic departure. L4 varies the lapse at fixed shift, so it cannot
see a shift effect. The zero shift, the only other shift run, stops the 0.028 core at a = 30.7
(population JOURNAL 2026-11-25 04:00, X0). The driver is the only family that survives: the 0.028
box run in the driver from t = 8 reached a = 143 (S1 holds, JOURNAL 2026-11-25 18:51).
*What it would take:* a shift leg inside the driver family, for both amplitudes. The same pair
with a second damping, `shift_eta = 2.0` [JUDGEMENT: the damping time 1/eta is the gauge's own
clock in coordinate time, and it is the gauge setting that breaks the sigma1 a similarity], at
128^3. A claim is made only where R_rel changes between eta = 1 and 2 by less than a third of its
size.
*Proposed wording (new item 7b, G3-4b):* "Shift leg: the 0.014 and 0.028 members with
shift_eta = 2.0, all else as q0107. Prediction: |R_rel(eta = 2) - R_rel(eta = 1)| <= 0.05 at
a <= 32. REFUTED above 0.05 at a <= 32: then R_rel is a property of the shift gauge at every
epoch and no departure is claimed. At a = 49-66 a departure is claimed only if the eta difference
is below |R_rel|/3."

**B3. The Newtonian similarity is not the Newtonian prediction of the strain, even in the
Newtonian limit.** The scope says R_rel = 0 "up to the transient of starting the two members at
different stages" [JUDGEMENT in the scope]. It sizes neither the transient nor the code's own
Newtonian estimate.

1. The linear tensor equation of the matter era with a constant second-order source, started from
   conformally flat data (h = h' = 0 at tau0 = 2, as `make_field.build` gives; DESIGN.md section 9
   item 4), breaks the factor 4 by itself. Weighted by the measured shell power, the effect is
   +0.158, -0.008, -0.067, +0.012, +0.018 at a = 16-66; shell n = 1 alone gives +0.18 at
   a = 16 (P5, refuted). These modes start outside or near the horizon (k_f tau0 = 1.57). This is
   the horizon-scale effect the scope attributes to general relativity, yet a Newtonian N-body
   code with linear tensor post-processing has it too.
2. The GR band data do not show that transient (R_rel = -0.034 at a = 16 against +0.158). The
   code's early TT strain therefore does not follow the Poisson-gauge model, and no cause has
   been tested.
3. The code's Newtonian mode holds the factor 8 of the near-field energy only to -21 / +36 per
   cent in amplitude after collapse. That is P4', read on the one pair that has GW rows at both
   amplitudes (64^3, L = 4; all k, k^2-weighted), with a period of about 8 in a. It is not the
   band and not the G3 box, so it is indicative only.

The brief's S2 question (lines 368, 372) asks when Newtonian N-body plus the quadrupole formula
fails. The reference has to be that procedure applied to this box, not an abstract factor.
*Proposed wording (item 2, derived statistic):* "Delta R(a) = R_rel^GR(a) - R_rel^N(a). R_rel^N
is the same statistic read from the Newtonian-mode pair of the same box and particles
(newton_s014, newton_s028, 128^3, L = 8; run dir B-20261124-172958-fc4a2cf), through the band
near-field strain of the particles (`analyze_gr.hqs_particles`). The same particle estimator is
applied to the GR members as a cross-check. A departure is claimed for Delta R, not for R_rel."
The 0.028 Newtonian member has no GW analysis yet (`analysis_n128.json` holds `gw` for
newton_s014 only); it is a processor job.

### Should change

**S1. The Weyl admission rule was fixed before the decisive datum, but it admits a statistic that
cannot bound the band's gauge dependence.**

- The rule was committed at 10:34:24 PST (c5f09ad48), before W5c was judged at 10:57
  (B-20261128-185702-62d5af1). The a = 49 and 100 rows were seen before the rule, and the scope
  says so [VERIFIED by git log]. That part is in order.
- The band 0.95-1.05 in power admits the median with a mesh change of 3.5 per cent in power at
  a = 132. The gauge difference it is used against is 6.7 per cent in power (R8 = 0.933), so the
  ratio is 0.52. W5b's own criterion asked that the median should *not* have mesh change at least
  equal to gauge difference; it is half.
- The mesh ratio was read at 1 ppc and the gauge ratio at 8 ppc.
- In the late corrected spectrum, the band n <= 8 carries 1.4-0.8 per cent of the k^4-weighted TT
  power at a = 100-132, against 99 per cent of the plain power (P8) [VERIFIED]. A cell median of
  a curvature quadratic is therefore a small-scale, bulk quantity, not the band signal
  [JUDGEMENT: B_ij weighs a TT wave by k^4; its near-field part is gravitomagnetic].
- The inference in population JOURNAL 10:58, "the band strain's 36 per cent gauge dependence is
  almost all coordinate", does not follow from the median.

*Proposed wording (item 3):* "A Weyl statistic is admitted if its 256^3/128^3 mesh change, at the
sampling of the gauge comparison, is at most a third of the gauge difference it is compared with.
The admitted median supports only: 'the bulk curvature of the two shift gauges differs by at most
3.4 per cent in amplitude at a = 132'. It is not used for the band strain."

**S2. G3-6 lets a claim stand next to a slicing difference almost as large as the claim, and it
assumes the 0.028 mesh error.** "> the slicing difference" passes at 0.99 |R_rel|, and L4's
"less than |R_rel| itself" is the same. e uses e_M of both members, but the 0.028 mesh error is
measured only by the conditional M8b (step 8). With e_M(0.028, a) = e_M(0.014, 2a) [JUDGEMENT],
the envelopes of GATE_REVIEW part 2 P4 give 3e = 0.047 at a <= 32 and 0.119 at a = 49-66.
*Proposed wording:* "significant = |Delta R| > 3e and > 3 x each measured gauge difference of
R_rel (slicing L4, shift B2), with e = sqrt(e_N^2 + e_M,0.014^2 + e_M,0.028^2 + e_seed^2). The
0.028 mesh error is measured, either by M8b or by R_rel at 64^3 against 128^3 at both amplitudes;
without one of these no claim is made at a >= 49."

**S3. The constraint trigger is read at the wrong epoch for the 0.028 member, and it is not tied
to how usable a number is.** In the existing 0.028 driver box (1 ppc) Mr peaks at 0.279 at
a = 43.7, inside its science window, and falls to 0.066 at a = 132 (P6, refuted). Carried over
with the 0.014 ratio of 8 to 1 ppc (0.20-0.29), the 8 ppc level is about 0.019-0.023 at a = 132
and 0.056-0.08 at a = 44. The trigger "Mr at a = 132 > 0.10" will therefore not fire on A2, and it
tests an epoch A2's science does not use. Between 1 and 8 ppc, Mr changed 3.5 times (0.198 to
0.057 at a = 132) and h_B changed by 1e-5 (RE1). 0.10 is not the level at which h_B becomes
unusable. Halo masses and the Weyl median do move with sampling (13 per cent at zero shift, RE5).
*Proposed wording (item 5, G3-5):* "Each member's largest Mr over the epochs its science uses
(a <= 132 for 0.014; a <= 66, equal stage, for 0.028) is quoted. A late number is usable if its
change between 1 and 8 ppc at that epoch is below a third of its quoted error. For h_B that holds
(1e-5). For halo counts and masses, and for the Weyl median, it is read per epoch before they are
quoted. If Mr > 0.10 at 8 ppc anywhere in a member's window, a 27-per-cell member is run first."

**S4. Several criteria cannot fail, or lack the run that would test them.**

| Id | Number fixed in advance | Can it fail? | Note |
|---|---|---|---|
| G3-1 | yes | 0.014: already read (1e-5, RE1), so it cannot fail; 0.028: **no 1 ppc member from t = 0 in the run list** | add a 0.028 driver member at 1 ppc (0.2-0.3 card-h; GD1 took 0.185, JOURNAL 2026-11-25 04:00). It also serves B2 |
| G3-2 | yes (0.97-1.03; refuted > 0.05) | in effect no: refutation only changes how the error is quoted | acceptable for a measurement; say "no order claimed if refuted" |
| G3-3 | no | no, by design | the shift leg of B2 should replace it for R_rel |
| G3-4 | L0, L1, L4 yes; L2 yes but without consequence for the plan; L3 no, by design | partly | L4 threshold: S2 |
| G3-5 | yes (0.10) | in effect no for A2 (P6) | S3 |
| G3-6 | yes | yes, but on a biased estimator (B1) against an incomplete reference (B3) and without the shift (B2) | B1-B3, S2 |
| G3-7 | F1, F2 yes | yes; F2 confounded (S5) | |
| G3-8 | **no number** | no | proposed: "band strain of 0.014 against the particles' near-field estimate in the driver within 15 per cent for 6 <= a <= 20 (zero shift: 9-13 per cent); refuted above 25 per cent" |

### Notes

- **S5 (F256, first source).** F1 can fail and means what it says. F2 is confounded: at 1 ppc,
  going from 128^3 to 256^3 multiplies the particles by 8. The pre-crossing floor (~1e-4 of |s|)
  is the size of the particle-lattice offset P12 (<= 7.8e-5 between 1, 8 and 27 ppc, "a fixed
  offset of each lattice's initial data", first_source/README.md:207-212) [VERIFIED as text]. A
  fall of 3 or more would not show that the floor is truncation.
  *Wording:* "F2 is judged as mesh-and-particles together, unless a 128^3 member at 8 ppc or a
  256^3 member on the 128^3 particle lattice [TO VERIFY that the generator allows it] separates
  them."
  The scope also places F256 after the population steps because "the population can end the
  plan first". But the pancake convergence is the track sheet's own G3 criterion (CHARTER 9.5:
  "three-way convergence of the pancake gravitational waves"), and the population's fate does
  not end it. Run F256 independently of the population's outcome.
- **N1 (budget arithmetic, P7).** The table sums to 24.2-37.5 card-h without step 8 and to
  32.2-53.9 with it; the printed ranges are 24-36 and 32-52. Both stay within 60.
- **N2 (table against text).** Step 0 still says "L0 at 32^3"; item 7 was amended to 64^3 at
  8 ppc. L0 (B-20261128-185816-4861ad2) was at t = 7.1 of 21.9 at 11:57 PST, still running.
- **N3 (scope item 2, "measured so far").** The 3.84-4.76 is S3. That is the **full-box** rms,
  with the 0.028 member in the **Gamma driver from t = 8**, not the zero shift. In the band
  (without a) the same data give R_rel between -0.053 and +0.177 over a = 12-70 (P2).
- **N4 (the science prediction).** The prediction (|R_rel| < 0.10 at a <= 32; first departure at
  a = 49-66) was written after S3 had been seen, and the existing band data already meet it. It
  describes the data rather than testing them. A prediction about the new legs would be a test,
  for example the eta-difference of B2.
- **N5 ("equal stage").** The definition sigma1 a, with a the background scale factor of
  coordinate time, is sound for the matter. It is the same in both lapses (alpha = a on the
  background), and the Newtonian pair's sigma1 ratio is 2.000000 (P4') [VERIFIED]. The GR
  initial data of the two amplitudes come from a nonlinear constraint solve and are not exactly
  scaled copies. That difference is part of what R_rel measures, and it should be said.
- **N6 (P5's unexplained absence).** The GR band does not show the linear transient that
  conformally flat data should excite. A short processor reading of the band TT power of both
  members at t = 0 and a <= 4 would say whether the initial TT content is zero, as assumed.

## 2. The questions of the brief, answered

1. **Statistic and reference.**
   - The estimator is biased for R_rel (B1).
   - The Newtonian-mode prediction is the right *kind* of reference, but as a reference run read
     through the same estimator, not as an abstract factor 4 (B3).
   - "Equal stage" is well defined (N5).
   - The test resolves |R_rel| of 0.047 at a <= 32 and 0.119 at a = 49-66 (3e, S2).
   - The shift bracket is 0.215 at a = 49 and 0.46 at a = 66. No claim of a relativistic effect
     after a ~ 40 can survive as written. It takes the shift leg of B2, plus a measured 0.028 mesh
     error (S2).
2. **Weyl statistics.** The rule was fixed before the decisive datum. The median measures the
   small-scale bulk, not the band (S1).
3. **Criteria.** See the table in S4. G3-1 (0.014), G3-2, G3-3, G3-5 and G3-8 cannot fail in
   effect, and L3 is not a pass/fail item.
4. **Gauge leg.** L0, L1 and L4 can fail. A failure of L4 withdraws slicing-dependent claims, but
   the lapse leg is blind to the shift, which is the measured dominant dependence (B2).
5. **F256.** F1 is sound. F2 is confounded. Its placement should not depend on the population
   (S5).
6. **Constraints.** The level 0.10 is fixed in advance but tied neither to the epoch (S3) nor to
   any measured loss of usability. For h_B no level in 0.06-0.20 changed the number.
7. **Budget and order.** See section 4.

## 3. Runs of this review

| Run | What | State |
|---|---|---|
| B-20261128-195349-a08d583 | review_calc.py, first attempt | FAILED, exit 1, no output (newton_s028 has no GW rows) |
| B-20261128-195432-abda58d | review_calc.py, P1-P8, figure `review_calc.png` | completed, exit 0; figure looked at |

## 4. What should run first, because it could end the plan

0. *Processors, now.*
   - Correct B1 in the text.
   - Run `analyze.py --gw newton_s028` on the 128^3 L = 8 Newtonian member, then read R_rel^N in
     the band (B3).
   - Read the initial TT content (N6).
   - L0 is running.
1. *About 0.6-0.9 card-h at 1 ppc* (2.3-3.6 card-h if a ruling keeps 8 ppc for legs), three
   members at 128^3, all else as q0107:
   - (a) 0.028 in the driver from t = 0, eta = 1. This serves G3-1 for 0.028 and is the eta = 1
     partner of the existing 0.014 gd1.
   - (b) 0.014 with eta = 2.
   - (c) 0.028 with eta = 2.

   This decides B2. If R_rel moves with eta by more than a third of its size at a = 40-66, no
   departure after a ~ 40 is claimed, and L4, seed 2 at 0.028, A3 and M8b lose their purpose for
   the science question. That saves about 10-19 card-h (L4 0.8-1.2, seed 2 at 0.028 0.8-1.2, A3 0.2-0.3, M8b 8.0-16.4).
2. A2 at 8 ppc, then L1 and L4 (the lapse leg), seed 2.
3. M8 (8.0-16.4 card-h; it serves G3-2 and the halo catalogue, not R_rel).
4. F256 at any point, independent of the population (S5). A3 and M8b last.

## 5. Requests

- To the lead of B-emd-gw (the scope text is the lead's): B1-B3 and S1-S5, with the proposed
  wordings above or the lead's own; N1-N4 corrections.
- To orch: a ruling on whether gauge legs of the band strain (B2's three members) may run at one
  particle per cell. Decision 0051 asks eight per cell for population runs, but G8a measured that
  h_B does not move with the sampling (1e-5).
- None to core.
