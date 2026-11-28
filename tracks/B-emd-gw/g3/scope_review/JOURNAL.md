# Journal of the independent review of `scope/SCOPE_G3.md` (helper g3/scope_review, batch 43)

Reviewer: a helper session of B-emd-gw that wrote none of the scope, none of the population runs
and none of the G2 reviews. Labels: [VERIFIED] read in a registered run or a file (path:line);
[BACKGROUND] standard result; [JUDGEMENT] my inference; [TO VERIFY] open.

## 2026-11-28 11:51 PST: what I read, what I saw before predicting, predictions

Read: CLAUDE.md; coord/CHARTER.md to "Owners" and sheet 9.5; brief 366-379, 727-745;
decisions 0010, 0016-0019 (heads), 0051, 0054; scope/SCOPE_G3.md whole (and its git history:
first committed c5f09ad48 10:34:24 PST, the Weyl admission band already in it); stage/G2/
GATE_REVIEW.md 192-463; population/DESIGN.md whole; population/JOURNAL.md entries 2026-11-25
04:00, 2026-11-26 13:27, 2026-11-28 10:30-11:00; first_source/README.md round 3; the scripts
`population/scripts/compare_legs.py` (band_rms2), `analyze_gr.py` (Modes.measures),
`judge_s028gd.py`, `stage/G2/gate_review/review_check2.py` (bands).

Seen before these predictions (numbers, not computed by me):
- S3 (run B-20261126-212604-a508e94, `judge_s028gd.json`): full-box raw rms strain of the 0.028
  box (Gamma driver from t = 8 only, q0044) over the 0.014 Gamma-driver leg at a' = 2a:
  4.12 (a = 26), 3.84 (30), 4.05 (36), 4.36 (42), 4.72 (49), 4.65 (56), 4.17 (64), 4.07 (70).
- The gauge ratio R_s (corrected band, Gamma driver over zero shift, 0.014, 128^3) at a = 25,
  36 raw only (1.0076, 1.0042), corrected 0.9836, 0.9503, 0.8026, 0.6426 at a = 49, 64, 100,
  132 (B-20261128-085358-7d3a1b4 `review_check2.json`); part 1 RD1: corrected 1.0000-0.9981
  for a = 2.3-36.
- The files' form of the band: `bands()` in review_check2.py and `Modes.measures` in
  analyze_gr.py weight each mode's power by k^2 a/(32 pi rho_c) before the division by n^2.

Predictions, before any calculation of mine (each with what refutes it):

- P1 (the estimator of h_B named by the scope carries a factor sqrt(a)). In the reviewer's rows
  (B-20261128-085358-7d3a1b4 `rows.jsonl`) raw_form/raw_exact = c q a with
  c = k_f^2/(32 pi rho_c) = 0.0514 and q (power-weighted mean of (|k|/(n k_f))^2 in the band)
  between 0.9 and 1.4, constant to 15 per cent over a = 25-132. So R_rel computed with the files'
  form is offset by a factor 2^(-1/2): -0.29 +- 0.05 in the Newtonian limit. REFUTED if the ratio
  of raw_form/raw_exact at a = 132 to that at a = 25 lies outside 4.5-6.0 (132/25 = 5.28).
- P2 (R_rel of the existing 1 ppc members, band |k| <= 8 k_f). From the spectra of the 0.028
  box of q0044 (Gamma driver from t = 8; B-20261126-022403-82f6e69 `analysis_gr_s028gd.json`)
  and of the 0.014 Gamma-driver leg (B-20261125-115558-2ab4161 `analysis_gr_gd.json`), raw:
  with the a-free band (files' form divided by a) |R_rel| <= 0.06 at a <= 32 and R_rel between
  0.0 and +0.25 at a = 49-66; with the files' form as written, R_rel within 0.03 of
  (1 + R_rel,a-free)/sqrt(2) - 1 at every epoch. REFUTED if that second relation fails by more
  than 0.03 anywhere (then P1's offset is not what the data carry).
- P3 (shift systematic of R_rel, arithmetic bracket). If the shift's effect on the corrected band
  strain depends on the coordinate time only (H_clock: the same factor R_s(a) at both
  amplitudes), the Gamma-driver R_rel carries R_s(a)/R_s(2a) - 1 from the gauge alone: about
  +0.002 at a = 16, +0.02 at 25, +0.05 at 32, +0.15 to +0.25 at 49, +0.40 to +0.55 at 66; if it
  depends on the stage only (H_stage), zero. REFUTED as a concern (the shift could not matter
  for R_rel even at this bound) if H_clock gives below 0.05 at a = 66.
- P4 (the Newtonian mode against the factor 4). From the Newtonian-mode pair at 128^3, 1 ppc,
  the same particles (B-20261125-122434-060d53d `analysis_n128.json`, cases newton_s014,
  newton_s028), R^N(a) = sqrt(Omega_qs(0.028, a)/(8 Omega_qs(0.014, 2a))) - 1 (near-field energy
  scales as a h^2, so 16/2 = 8): |R^N| <= 0.03 at a = 16-66. REFUTED if |R^N| > 0.05 at any of
  them (then the abstract similarity is not the Newtonian mode's own prediction to the precision
  G3-6 asks, and the reference must be the Newtonian pair itself).
- P5 (linear wave-equation transient, Newtonian limit). For a constant TT source in the matter
  era, h'' + (4/tau) h' + k^2 h = S, h = h' = 0 at tau0 = 2 (conformally flat data), the
  similarity ratio g(k tau_a)/g(k tau_2a) - 1 (g = h k^2/S, tau = 2 sqrt(a)): band-weighted with
  the measured shell power, |R^wave| <= 0.04 at a = 16 and <= 0.015 at a >= 49; the shell n = 1
  alone up to 0.10 at a = 16. REFUTED if the band-weighted value exceeds 0.05 at any a >= 25.
- P6 (the constraint trigger of scope item 5 on the 0.028 member). From q0044's
  `s028_gd/pop.cstat.hst` (0.028, 1 ppc): Mr at a = 132 between 0.25 and 0.45; times the
  measured 8/1 per cell ratio of 0.014 at a = 132 (0.287, B-20261128-183000-6803658) gives
  Mr(0.028, 8 ppc, a = 132) of 0.07-0.13: the trigger (0.10 at a = 132 in any member) may fire
  on A2 at an epoch its science (a <= 66) does not use. Stage check: Mr(0.028, a = 66, 1 ppc)
  within 25 per cent of Mr(0.014, a = 132, 1 ppc) = 0.198. REFUTED if Mr(0.028, 1 ppc, a = 132)
  < 0.25.
- P7 (budget arithmetic of scope item 9). Steps 1-7 plus reserve sum to 24.2-37.5 card-h
  (scope: 24-36), with step 8 to 32.2-53.9 (scope: 32-52). REFUTED if my sum equals the printed
  ranges.
- P8 (what part of a curvature statistic of the TT field lies in the band). In the corrected
  spectrum of the 0.014 Gamma-driver leg at a = 100 and 132 the share of k^4-weighted TT power
  (sum of spec_n n^2) in n <= 8 is below 0.05 of the share up to Nyquist. REFUTED above 0.3.
  [JUDGEMENT on what it means: B_ij B^ij of a TT wave weighs |h|^2 by k^4; the near-field part
  of B_ij is gravitomagnetic, not TT, so this indicates the k-content, it does not compute B.]

One registered processor run computes P1-P8 and draws one figure (`scripts/review_calc.py`).

## 2026-11-28 11:55 PST: first run failed; P4 amended to the only Newtonian pair with GW rows

Run B-20261128-195349-a08d583 (review_calc.py) FAILED, exit 1, before any output: the Newtonian
128^3 analysis carries GW rows only for newton_s014 (`analysis_n128.json`: newton_s028 has no
`gw` key; analyze.py was run with `--gw newton_s014`). Nothing of P1-P8 was printed.

P4 amended before the rerun (no number of the replacement read; seen earlier, DESIGN.md
section 6: "doubling sigma1 raises ... the near field 6.1 to 11.1 times (8 expected)" at equal
stage, 64 cells, L = 4, P9): the Newtonian pair with GW rows at both amplitudes is the 64^3,
L = 4 pair fid (sigma1 0.0495 realised) and amp2 (0.0991, stopped at a = 57) of
`population/results/analysis_fid.json`, `analysis_amp2.json`. P4': R^N(a) =
sqrt(Omega_qs(amp2, a)/(8 Omega_qs(fid, 2a))) - 1 for 12 <= a <= 50. Given P9's range I now
expect |R^N| > 0.05 at some a in 12-50 and R^N within -0.13 to +0.18 (the square roots of
6.1/8 and 11.1/8). REFUTED if |R^N| <= 0.05 at every a in 12-50 (then the code's Newtonian
near-field estimator does deliver the factor 4 to 5 per cent and P9's spread came from
elsewhere). The 128^3 L = 8 Newtonian pair would need `analyze.py --gw newton_s028` first
(a request in README).
