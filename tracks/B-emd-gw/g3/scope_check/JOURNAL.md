# JOURNAL of g3/scope_check (lead of batch 45, B-emd-gw)

Purpose: check the three blocking findings of `../scope_review/SCOPE_REVIEW.md` (B1-B3) with
numbers of my own, from the registered outputs, before amending `../../scope/SCOPE_G3.md`.
`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## 2026-11-29 00:49 PST: predictions, written before any calculation of this package (committed in 09bf2f4c6)

Script `scripts/check_b123.py` (mine; it imports nothing of the reviewer's `review_calc.py`).
Inputs: `$S/B-20261125-115558-2ab4161/analysis_gr_gd.json` (0.014, 128^3, 1 ppc, Gamma driver),
`$S/B-20261126-022403-82f6e69/analysis_gr_s028gd.json` (0.028, zero shift to t = 8, then driver),
`$S/B-20261128-085358-7d3a1b4/rows.jsonl` (second G2 review: band per dump, both shifts),
`$S/B-20261125-122434-060d53d/analysis_n128.json` and the new Newtonian reading below.

- K1 (B1, synthetic): two TT fields built so that h(2 sigma, a) = 4 h(sigma, 2a) exactly, read
  through the files' estimator (shell power times k^2 a/(32 pi rho_c), then / n^2) give
  R_rel = 2^(-1/2) - 1 = -0.2929 to 1e-12, and through the exact band power R_rel = 0 to 1e-12.
  Refuted if the files' form gives R_rel = 0 (then there is no factor a and B1 is wrong).
- K2 (B1, data): in every dump of both GR members the ratio files' form / (k_f^2 a/(32 pi rho_c)
  x exact band power) is 1 to 1e-9 (the factor is exactly a, nothing else). On the five epochs
  a = 16, 25, 32, 49, 66 the relation 1 + R_form = (1 + R_exact)/sqrt(2) holds to 1e-6, and
  R_exact equals the reviewer's -0.034, +0.019, -0.010, +0.171, -0.025 within 0.005 (the
  interpolation in log a may differ). Refuted if any R_exact differs by more than 0.02.
- K3 (B2, the bracket): R_s(a)/R_s(2a) - 1 from the second review's rows (Gamma driver over
  zero shift at 1 ppc) is within 0.01 of +0.000, +0.019, +0.052, +0.215, +0.460 at the five
  epochs. Refuted if any differs by more than 0.03 (then the bracket is mis-sized). I expect B2
  to stand as a logical finding whatever the numbers: no member of the run list varies the shift
  inside the driver family.
- K4 (B3.1, linear tensor transient, own ODE): h'' + (4/tau) h' + k^2 h = s (constant source),
  h = h' = 0 at tau0 = 2, a = (tau/2)^2, k = n k_f, L = 8. The ratio h(tau(a))/h(tau(2a)) - 1 for
  shell n = 1 at a = 16 is +0.18 +- 0.03 (the reviewer's +0.18); the shells n >= 3 are below 0.05
  at all five epochs (x = k tau > 15 there, the transient falls as 1/x^2). Refuted if shell 1
  at a = 16 is outside 0.10-0.26.
- K5 (B3.3, Newtonian pair through the same band estimator): run `population/scripts/analyze.py
  --gw newton_s028` on the 128^3, L = 8 Newtonian member (B-20261124-172958-73b0662, the GR
  members' own particles), one core. Its quasi-static near field `qs` per shell n is
  sum |F|^2/k^2 over the shell, with h = F/k^2, so shell strain power = qs_n/(n k_f)^2 up to a
  factor I determine from the linear regime (a factor of a in F would show as qs/k^2 growing
  like a^2 at a <= 3 on the 0.014 member, where h should be constant). Prediction: in the band
  n <= 8, R_rel^N = h^N(0.028, a)/[4 h^N(0.014, 2a)] - 1 lies within +-0.05 at the epochs the
  saved spectra allow (a = 5, 10, 20 with partners 10, 20, 40), and the full-box all-k ratio
  departs by more (shot noise does not follow the similarity). Refuted if |R_rel^N(band)| > 0.10
  at a = 10 or 20: then the code's own Newtonian reference does not obey the similarity in the
  band and a GR departure must be measured against R_rel^N, not against 0.

## 2026-11-29 00:53 PST: K5b and L0 reading, predictions before the calculation (committed in f37c59183 at 00:53:58, before its runs started at 00:54:02)

- Started: B-20261129-084952-09bf2f4 (analyze.py --gw newton_s028, one core; K5 is judged on it).
- Read from the code before any number (`population/scripts/analyze.py:202-219`): the box source
  is F = a S^TT, and qs sums |F|^2/k^2, so the shell strain power of the near field is
  qs_n / (a^2 (n k_f)^2) up to a constant. In the linear regime S is constant, so qs/a^2 must be
  constant on newton_s014 at a <= 3 (to 5 per cent); refuted if it grows like a or a^2 there.
- K5b (own reader `scripts/newton_band.py`, the code's own TTBox source on the snapshots nearest
  a and 2a, the five scope epochs a = 16, 25, 32, 49, 66): |R_rel^N(band n <= 8)| <= 0.05 at
  every epoch [JUDGEMENT: the Newtonian quasi-static field has no transient, and the two members
  differ only by the scaled initial displacement]. Refuted above 0.10 at any epoch; then R_rel^N
  is the reference and R_rel = 0 is not.
- L0 (written 2026-11-28 10:40 in population/JOURNAL): to be judged now from the closed run
  B-20261128-185816-4861ad2 (its run.log has exit 0 and "Terminating on time limit" at
  t = 21.916, read before this entry; no pop.guard.txt in its directory). L0b is read by
  `scripts/read_l0.py`: <alpha> over cells (and weighted by chi^(-3/2)) against a at t = 8, and
  alpha_min at t = 21 against q0070 (B-20261127-232258-37c6773).

## 2026-11-29 00:57 PST: outcomes K1-K4 (run B-20261129-085431-cd54fdf; the first attempt B-20261129-085358-f37c591 failed on raw-only rows and stays on record)

- K1 HOLDS: synthetic TT fields with h(0.028, a) = 4 h(0.014, 2a) exactly, read by
  `analyze_gr.Modes.measures` + `compare_legs.band_rms2`, give R_rel = -0.292893 (= 2^(-1/2) - 1
  to 1e-15) in the files' form and 0 in form/(C a). B1's factor is in the code [VERIFIED].
- K2 first part REFUTED (a failed prediction, and a finding beyond the review): the files' form
  is not "C a times the exact band power". In the 32 rows of B-20261128-085358-7d3a1b4,
  q = raw_form/(C a raw_exact) is 1.379-1.429 for the driver members and 1.096-1.422 for the
  zero shift (corrected: 1.208-1.429), and the synthetic field of K1 gives 1/0.962. The cause is
  in the code: the shell index n = rint(|k|/k_f) divides each mode's k^2 by n^2 k_f^2, which is
  not 1 for the off-axis modes (|k| = sqrt(2) k_f sits in shell 1 with weight 2), so the files'
  form weighs the band by the spectrum's shape inside the low shells, and that shape changes with
  the gauge and the epoch. Consequence: (i) "S_n/(n^2 c_f a)" (the review's first wording) is
  still not the band power; only the exact per-mode band power is; (ii) R_s of the scope
  (0.64258 at a = 132) is the files' form; in the exact corrected band it is
  sqrt(9.6226e-9/2.7565e-8) = 0.591 (0.983, 0.947, 0.768 at a = 49, 64, 100), from the same rows.
- K2 second part HOLDS: 1 + R_form = (1 + R_form/a)/sqrt(2) to 1e-16, and R_form/a =
  -0.0337, +0.0194, -0.0103, +0.1716, -0.0246 at a = 16, 25, 32, 49, 66 (the review's
  -0.034, +0.019, -0.010, +0.171, -0.025). These still carry q of the two members.
- K3 REFUTED as computed, by my own error of input: I formed R_s from the RAW band of both
  shifts, which carries the zero shift's spatial gauge piece (raw zs1 at a = 132 is 24 times
  the corrected), and got brackets of +0.12 to +4.3. That is not the quantity of B2. Redone
  below (K3') with the corrected rows.
- K4 HOLDS: own ODE (DOP853) and the closed form 1 + c1 j1(x)/x + c2 y1(x)/x agree to 7e-12;
  shell n = 1 at a = 16: +0.183 (review +0.18); weighted by the 0.014 member's shell power at 2a:
  +0.158, -0.008, -0.067, +0.012, +0.018 at a = 16, 25, 32, 49, 66 (review's numbers to 1e-3);
  with equal weights +0.019, -0.031, -0.010, -0.001, +0.005. The shells n >= 3 are NOT all
  below 0.05 at a = 16 (n = 4: -0.085, n = 6: +0.093); that sub-prediction failed: the
  transient falls as 1/x^2 in amplitude only after averaging over its phase.

Predictions before the next reading (written 00:57, script `scripts/exact_rrel.py`):
- K3' (corrected rows, a < 49 taken as R_s = 1, log-interpolated): the files'-form bracket
  reproduces the review's +0.000, +0.019, +0.052, +0.215, +0.460 within 0.01; in the exact
  corrected band the bracket is wider: +0.20 to +0.35 at a = 49 and +0.45 to +0.75 at a = 66.
- K2' (raw dumps read again, exact per-mode band power |k| <= 8 k_f, by the second G2 review's
  reader `stage/G2/gate_review/review_check2.py bands`): R_rel in the exact band differs from
  R_rel = R_form/a by less than 0.03 at each of a = 16, 25, 32, 49, 66 [JUDGEMENT: q changes by
  at most 4 per cent within the driver member over a = 25-132]. Refuted above 0.05 at any epoch.
- Note on times: the run purposes of B-20261129-084952-09bf2f4, -085401-c5c3943 and
  -085404-660493a cite "JOURNAL 00:50" and "00:58"; those are the entries headed 00:49 and
  00:53 above (labelled before I read the clock; the commit times are the record).

## 2026-11-29 00:59 PST: outcomes K2', K3', K5b, L0, L0b (figures looked at: check_b123.png, exact_rrel.png, newton_band.png, read_l0.png)

- Figure check_b123.png (B-20261129-085431-cd54fdf): panel 1's orange curve, labelled "exact band
  power", is the files' form divided by a (it still carries q); panel 2 is the wrong (raw) bracket
  of K3. Both are superseded by exact_rrel.png; the json numbers of K1 and K4 stand.
- K2' (B-20261129-085800-8eb4cc6; 20 dumps read by header time, log-interpolated in a): R_rel in
  the exact per-mode band power (raw strain, 1 ppc) = -0.003, +0.026, -0.025, +0.179, +0.023 at
  a = 16, 25, 32, 49, 66; files' form / a = -0.034, +0.019, -0.010, +0.172, -0.025. Differences
  +0.030, +0.007, -0.015, +0.007, +0.047: FAILED (not within 0.03 at a = 16 and 66), NOT
  REFUTED (none above 0.05). q of the two members differs by up to 10 per cent (1.300 against
  1.429 at a = 66). The exact per-mode band power is the estimator G3 names.
- K3' HOLDS: corrected rows, files' form: H_clock = +0.006, +0.019, +0.046, +0.216, +0.459 (the
  review's +0.000, +0.019, +0.052, +0.215, +0.460 within 0.006); exact band: R_s = 0.983, 0.947,
  0.768, 0.591 at a = 49, 64, 100, 132 and H_clock = +0.006, +0.020, +0.049, +0.268, +0.577
  (inside my ranges 0.20-0.35 and 0.45-0.75). The measured R_rel (exact) at a = 49, +0.179, lies
  inside [0, +0.268]; at a = 66, +0.023, rules H_clock out (+0.577). B2 stands, sharper in the
  exact band.
- K5b HOLDS (B-20261129-085401-c5c3943): the code's own Newtonian near field of the 128^3 pair
  obeys the similarity in the band: R_rel^N = -0.002, -0.003, -0.010, -0.001, +0.005, +0.012,
  +0.011 at a = 4, 8, 16, 25, 32, 49, 66 (all k: the same to 6e-4; the band strain is dominated by
  n = 1-2). Per shell it is broken at n >= 6 early (-0.11 at n = 8, a = 4). Linear check: qs/a^2
  constant to 0.5 per cent at a = 1.27-2.95 (qs/a varies by 83 per cent), so the near-field strain
  is F/(a k^2) as read from the code. The quasi-static Newtonian reference is R_rel^N = 0 to 0.012.
  It contains no wave part: the transient of K4 is not in it.
- L0 HOLDS (B-20261128-185816-4861ad2, read in B-20261129-085851-76a4214): exit 0, "Terminating
  on time limit" at t = 21.916, last dump t = 21.916, no pop.guard.txt. The first reading
  (B-20261129-085404-660493a) flagged False because my reader compared the last history row
  (t = 21.61; the history is written every 0.5) with 21.9: a reader error, corrected.
- L0b (i) HOLDS: <alpha>/a = 1.00051 at t = 8.016 (chi^(-3/2)-weighted 1.00042); |<alpha>/a - 1|
  <= 6e-4 over the whole run. L0b (ii) REFUTED (indicative only, the partner q0070 has zero
  shift): alpha_min/a at t = 21.02 is 0.874 with the volume lapse against 0.850 in q0070: the
  volume lapse does not fall below the conformal one where matter collapses, at 64^3.
  Side reading: Hr at a = 132 is 0.0037 with the volume lapse and the driver against 0.029 in
  q0070; Mr 0.108 against 0.119 (64^3, 8 ppc).
