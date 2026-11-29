# JOURNAL of g3/scope_check (lead of batch 45, B-emd-gw)

Purpose: check the three blocking findings of `../scope_review/SCOPE_REVIEW.md` (B1-B3) with
numbers of my own, from the registered outputs, before amending `../../scope/SCOPE_G3.md`.
`$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## 2026-11-29 00:50 PST: predictions, written before any calculation of this package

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

## 2026-11-29 00:58 PST: K5b and L0 reading, predictions before the calculation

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
