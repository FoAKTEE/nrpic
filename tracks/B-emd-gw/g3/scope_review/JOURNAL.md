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

## 2026-11-28 11:54 PST: first run failed; P4 amended to the only Newtonian pair with GW rows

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

## 2026-11-28 11:57 PST: outcomes of P1-P8 (run B-20261128-195432-abda58d, exit 0; figure looked at)

Run B-20261128-195432-abda58d (`scripts/review_calc.py`, processors, one core, seconds; outputs
`review_calc.json`, `review_calc.png/.pdf` in scratch/B-emd-gw/B-20261128-195432-abda58d). The
figure was looked at: (a) R_rel against a for the existing members, the shift bracket, the
Newtonian pair and the linear transient; (b) files' form over band power against a for the four
128^3 members; (c) Mr against stage; (d) 3e, the shift bracket and |R_rel| at the five epochs.
Cosmetic defect: in (a) the legend touches the highest Newtonian peak (a = 23.5). [VERIFIED by
that run unless said otherwise]

- P1 HOLDS (its refutation edge): raw_form/raw_exact of gd1 grows by 5.426 from a = 25 to 132
  (a grows by 5.285); q = 1.096-1.429 over the four members and eight epochs (my band 0.9-1.4
  missed by 0.03 at the top: gd8/gd1 at a = 132). The files' form named by SCOPE_G3 item 2 is
  sqrt(a) times the band rms up to q, so R_rel computed with it carries 2^(-1/2).
- P2 HOLDS in its refutation part: R_form equals (1 + R_free)/sqrt(2) - 1 to 2e-4 at every
  epoch. Values (raw, 1 ppc, 0.028 with the driver from a = 26.3): R_free = -0.034, +0.019,
  -0.010, +0.171, -0.025 at a = 16, 25, 32, 49, 66 (largest +0.177 at a = 50.8, smallest
  -0.053 at a = 19.2); R_form = -0.317, -0.279, -0.300, -0.172, -0.310. My band "0.0 to +0.25 at
  a = 49-66" FAILED at a = 66 (-0.025). The full-box rms reproduces S3 (R_rms +0.179 at a = 49,
  +0.025 at a = 66).
- P3 as predicted (arithmetic): H_clock = +0.000, +0.019, +0.052, +0.215, +0.460 at a = 16-66
  (RD1's lower edge changes the a <= 32 values by 2e-3). It is NOT refuted as a concern. The data
  of P2 refute H_clock itself at a = 66 (measured -0.025 against +0.46) and are within it at
  a = 49 (+0.171 against +0.215): the shift's share of R_rel lies between the two hypotheses and
  is not measured.
- P4' NOT REFUTED (|R^N| > 0.05 at many epochs); its range FAILED: R^N of the 64^3, L = 4
  Newtonian pair (all k, k^2-weighted near field, sigma1 ratio 2.000000) runs from -0.214 to
  +0.361 over 12 <= a <= 50, oscillating with a period of about 8 in a (+0.013, -0.013, +0.040,
  -0.153 at a = 16, 25, 32, 49), against my -0.13 to +0.18. Not the band and not the box of G3:
  it shows that a near-field estimator of the code's Newtonian mode does not keep the factor 8 to
  5 per cent after collapse; what the band of the L = 8 pair does is unread.
- P5 REFUTED: the linear transient from h = h' = 0 is not small. Band-weighted (measured shell
  power of 0.014 at 2a): +0.158, -0.008, -0.067, +0.012, +0.018 at a = 16-66; the shell n = 1
  alone +0.18 at a = 16. My bounds were 0.04 at a = 16 and 0.05 at a >= 25. The ODE and the
  closed form agree to 1.1e-11. The GR data of P2 do NOT show this transient (R_free = -0.034 at
  a = 16 against the model's +0.158): either the code's TT strain does not start from h = h' = 0
  in the band, or its early evolution is not that of the Poisson-gauge source; no cause named.
- P6 REFUTED: Mr(0.028, 1 ppc) falls late: 0.258, 0.181, 0.110, 0.066 at a = 49, 66, 100, 132
  (largest 0.279 at a = 43.7, inside the science window); stage check 0.917 (holds). With the
  0.014 ratio 8/1 = 0.287 at a = 132 the 8 ppc estimate at a = 132 is 0.019-0.023: the trigger of
  scope item 5 will not fire on A2 at a = 132; at the epoch where the 0.028 member's constraint
  is largest (a = 44, 1 ppc 0.279) the 8 ppc level would be 0.056-0.08 [JUDGEMENT: ratio 0.20-0.29
  of the 0.014 member carried over].
- P7 HOLDS: steps 1-7 and reserve sum to 24.2-37.5 card-h (printed 24-36), with step 8 to
  32.2-53.9 (printed 32-52). Within 60 either way.
- P8 HOLDS: the band n <= 8 carries 1.4, 1.2, 1.0, 0.8 per cent of the k^4-weighted corrected
  TT power at a = 100, 110, 121, 132 (99 per cent of the plain power, 44-60 per cent of the
  k^2-weighted). A curvature statistic of the TT field is set by k > 8 k_f.
- Detectability (envelopes of GATE_REVIEW part 2 P4, e_R = sqrt(2) e_M(2a)): 3e = 0.047 at
  a <= 32 and 0.119 at a = 49-66. The measured +0.171 at a = 49 exceeds 3e and lies inside the
  shift bracket (0.215).

## 2026-11-28 12:02 PST: review written

SCOPE_REVIEW.md written from the outcomes above: verdict "change B1-B3 (blocking) and S1-S4
first, then queue in the order of its section 4". README.md written. The script's docstring was
edited after the run only to correct a journal time it cites (11:55 to 11:54); the computation
is unchanged from the run's commit abda58d15. Not done: the band reading of the 128^3 L = 8
Newtonian pair (needs analyze.py --gw newton_s028 first; requested), the initial TT content
check (N6), any card run.
