# g3/step01: steps 0 and 1 of the amended G3 order (scope/SCOPE_G3.md section 13, A10)

Lead of batch 46 (2026-12-01). Predictions are written here before each run; outcomes after,
failed ones included. `$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`.

## 2026-12-01 04:40 PST (labelled 04:47 before I read the clock; commit 61d2b3020 at 04:41): predictions for step 0 (processors) and for reading step 1 (cards)

State at the start: q0118-q0121 (step 1) waited two days on "worktree not clean" (an analysis
file of B-20261129-084952-09bf2f4 written into the worktree after the last commit; ruling 0057
item 4). The file was committed at 04:33 (1957b7ec3); the four entries dispatched at 04:36 as
runs B-20261201-123634-1957b7e (S-a, job 5991), -123636-e64750e (S-c, 5992), -123637-2834ac3
(S-b, 5993), -123638-e75338d (L1', 5994); both cards were held by another user's jobs at 04:37.
Ruling 0057 item 2: decision 0054 item 5 covers the lapse leg; q0121 (L1') is a gauge leg whose
partner is gd1, B-20261124-210431-6bf48af (0.014, 128^3, 1 ppc, Gamma driver 0.75, eta 1,
advected, conformal-time lapse; same particles and seed: data B-20261121-211707-d795743 for both).

### J: the 0.028 initial data at 128^3, eight per cell (for A2, step 2)

`population/scripts/run_gr_ic.sh 128 8 "--nc 3.2 --sigma1 0.028 --seed 1 --ppc 2 --outer 36"`, one
core, detached. Partners: the 0.028 data at one per cell (B-20261123-014850-7b7d986, same command
with --ppc 1) and the 0.014 data at eight per cell (B-20261124-135029-3fe13f6).
- J1: mesh_modes_kept 146; sigma1_realized 0.024686041063967625 within 1e-12 relative (same modes).
- J2: max_hamiltonian_residual below 1e-10; max_momentum_residual 5.60e-6 within 5 per cent (the
  1 ppc value 5.598e-6; at 0.014 the 1 and 8 ppc values agree, 6.69e-7 and 6.699e-7).
- J3: N_particles 16777216; meta's mass_min/max_over_mean within 7e-3 of one (1 ppc: 0.9938,
  1.0046); outer_last_change_of_psi below 1e-7 (the condition the 0.028 data failed once, 3.25e-7,
  before --outer 36).
- J4: wall time 4-8 h on one core (0.014 at the same size and ppc: 19820 s); refuted below 2 h or
  by a memory failure.

### RE-R: the reader test of A1 (before any G3 number)

Script `scripts/read_step1.py --test`: the pipeline that reads step 1 (dumps chosen by header time,
log-interpolated in a between the two dumps around an epoch, exact per-mode band power of
review_check2.measure_arrays) fed with synthetic members h(sigma, a) = sigma^2 G(sigma a) X, X the
raw conformal-metric perturbation of a real dump (gd1 at t = 8), at the header times of the real
dumps (0.25 n + 0.008). This h obeys h(2 sigma, a) = 4 h(sigma, 2a) exactly. File reading
(vlib.read_mesh) is not part of the synthetic path; it is the verifier's reader, used unchanged.
- RE-R1: G a power law (x^1.3): R_rel = 0 within 1e-12 at a = 4, 8, 16, 25, 32, 49, 66.
- RE-R2: the 0.028 member multiplied by 1.10: R_rel = +0.100 within 1e-12.
- RE-R3: G(x) = x^1.3 (1 + 50 x), not a power law: |R_rel| below 1e-3 (the interpolation error over
  0.25 in t) [JUDGEMENT]. Refuted above 1e-2: then the epochs must be read at dump times only.

### N6: the band TT power of the GR members at t = 0 and a <= 4

Members: the zero-shift pair at 1 ppc, 128^3 (zs1 B-20261123-014847-f295ab4, 0.014; s028_zs
B-20261123-035002-bcc82bd, 0.028), dumps by header time t <= 2 (a <= 4); and the driver pair when
S-a has run (gd1 against S-a).
- N6a: at t = 0 the raw band power is zero to round-off (below 1e-24; the data are conformally
  flat, the conformal metric is delta_ij) in both members. Refuted above 1e-20.
- N6b [JUDGEMENT]: for 0.25 <= t <= 2 the ratio P(0.028)/P(0.014) at equal t lies within 12-20 (a
  second-order source: amplitude ratio 4, the realised sigma ratio is 2.0000). A ratio within 3-6
  would mean a first-order part of the scalar sector leaks into the TT projection (finite
  differences: the discrete second derivatives are not k_i k_j of one vector), which would be a
  cause of the GR band missing the +0.158 constant-source transient at a = 16 (review B3.2).
  Refuted (as a second-order signal) outside 12-20 at any dump.

### What step 1 is read against (written in scope A2 and item 7 on 2026-11-29; restated)

Reader `scripts/read_step1.py` (exact per-mode band, raw and corrected; the model is
`../scope_check/scripts/exact_rrel.py`). Members: S-a, S-c, S-b, L1' and gd1.
- A2 survival: S-a and S-c reach a >= 66 (t >= 14.25) without a guard stop; S-b reaches t = 21.916.
- A2 first part: |R_rel(eta 2) - R_rel(eta 1)| <= 0.05 at a = 16, 25, 32 (R_rel(eta 1) = S-a at a
  against gd1 at 2a; R_rel(eta 2) = S-c at a against S-b at 2a; raw exact band). REFUTED above
  0.05 at any a <= 32: then R_rel is a property of the shift gauge at every epoch and no departure
  is claimed at all.
- A2 second part: the difference is at least 0.06 at a = 49-66. A departure at a = 49-66 is claimed
  only if the eta difference is below |Delta R|/3 (A5).
- L2 (L1' against gd1, same a, corrected exact band): R_l within 0.98-1.02 at a <= 49; REFUTED above
  5 per cent at any a <= 49.
- L3: at a = 100 and 132, |R_l - 1| at most half of |R_s - 1| (R_s = 0.768, 0.591, A1); REFUTED if
  |R_l - 1| >= |R_s - 1| at both.
- Added now, a side reading with no criterion attached [JUDGEMENT]: the eta leg at 0.014 (S-b
  against gd1 at the same a, corrected exact band) moves the band by less than R_s did (zero shift
  against eta 1): |h(eta 2)/h(eta 1) - 1| < |R_s - 1| at a = 64, 100, 132.

## 2026-12-01 04:45 PST (labelled 04:52 before I read the clock; commit a3abc1e69 at 04:45): prediction for R_rel^{N,wave} (A3), before the run

Script `scripts/newton_wave.py` (header): the code's Newtonian near-field source of the 128^3 pair
(newton_s014 B-20261124-172958-fc4a2cf to t = 21.2, newton_s028 B-20261124-172958-73b0662 to
t = 14.5, every snapshot), h_qs = F/(a k^2) per band mode (ng = 64), propagated by
h'' + (4/tau) h' + k^2 h = k^2 h_qs(tau) from h = h' = 0 at tau0 = 2.
- W0: the RK4 integrator against the closed form with a constant source (shell-1 mode) within
  1e-6 at tau = 4, 8, 16.2.
- W1: R_rel^{N,qs} from this script reproduces K5b (B-20261129-085401-c5c3943: -0.002, -0.003,
  -0.010, -0.001, +0.005, +0.012, +0.011 at a = 4-66) within 0.005 (the script interpolates in
  tau between snapshots where K5b took the nearest snapshot).
- W2 [JUDGEMENT]: R_rel^{N,wave} at a = 16 lies within +0.06 to +0.20 (the constant-source
  transient of batch 45 gave +0.158 weighted, +0.019 flat; the real source is constant only while
  linear and grows for 0.028 near a = 16). Refuted below +0.03: then the transient is not what
  separates the constant-source model from the GR band at a = 16 (review B3.2), and the rule of A3
  ("no claim at a = 16 before step 0") is settled by this number, whatever it is.
- W3: at a >= 49, |R^{N,wave} - R^{N,qs}| <= 0.03 (the transient decays as the matter era
  redshifts it; shells 1-2 dominate the band). Refuted above 0.05.

## 2026-12-01 04:50 PST: outcomes RE-R (B-20261201-124332-b13d2bc, re_r.png looked at); W0 failed in the first R^{N,wave} run; predictions RE-R1' and W0'

- RE-R1 FAILED as written: max |R_rel| = 7.2e-12 at a = 8 (the others 8.5e-14 to 3.9e-12), not
  within 1e-12. RE-R2 FAILED as written in the same way: max |R_rel - 0.1| = 8.1e-12. RE-R3 HOLDS:
  max |R_rel| = 9.6e-5 (a = 4), falling to 8e-8 at a = 66; refutation bound 1e-2 far away: the
  log interpolation over 0.25 in t is good to 1e-4 even for a source that is not a power law.
  The figure shows the RE-R1/RE-R2 residual largest where the synthetic amplitude is smallest
  (a = 4-8). Candidate cause [JUDGEMENT, untested]: the synthetic metric is stored as 1 + h with
  h of 1e-10 to 1e-6 here, and the reader subtracts the 1 again (float64 cancellation), so the
  residual is a property of my synthetic fields, not of the reader's logic. Test (can fail),
  RE-R1': the same run with the synthetic strain multiplied by 1e4 (`--amp 1e4`): max |R_rel|
  below 1e-12 for RE-R1 and RE-R2. Refuted if still above 1e-12: then the residual is in the reader.
- W0 FAILED in B-20261201-124531-a3abc1e (stopped by me after the check line; manifest closed as
  failed): integrator against the closed form 1.16e-2, not 1e-6. Cause found in the code, not yet
  tested by a run: the first rk4() recorded each output at the first step boundary after the target
  time (an error up to one step times h'). Fixed: integration segment by segment so that every
  output time is a step boundary. W0' (prediction for the rerun): below 1e-6. W1-W3 stand as
  written for the rerun.

## 2026-12-01 04:51 PST: outcomes RE-R1', W0', N6 (figures re_r.png of both RE-R runs and n6.png looked at)

(The previous entry is headed 04:50 but was written at 04:47; commit b4fcace9e.)
- RE-R1' HOLDS (B-20261201-124722-8226f3c, `--amp 1e4`): max |R_rel| = 2.0e-15 (RE-R1) and
  max |R_rel - 0.1| = 3.0e-15 (RE-R2); RE-R3 unchanged at 9.6e-5. The 7e-12 of the first run was the
  float64 cancellation in 1 + h of my synthetic fields, a cause tested by a run that could have
  failed. The reader of step 1 passes A1's test RE-R. (The same cancellation bounds the real dumps
  at about 1e-11 in R_rel for the smallest early strains; irrelevant beside 1e-2.)
- W0' HOLDS (B-20261201-124716-b4fcace): integrator against the closed form 7.06e-7 (< 1e-6).
- N6 (B-20261201-124340-b919c7c, zero-shift pair zs1/s028_zs, 1 ppc, 128^3, eight common dumps at
  t = 0-1.76): N6a HOLDS: the band power is exactly 0 at t = 0 in both members (conformally flat
  data). N6b HOLDS: P(0.028)/P(0.014) = 19.50, 17.57, 16.99, 16.71, 16.57, 16.49, 16.45 at
  t = 0.25-1.76 (a = 1.27-3.53), inside 12-20 and far from the first-order window 3-6: the early TT
  strain of the GR members is a second-order quantity of the density field, with an excess over 16
  that falls from 22 to 3 per cent as a grows [JUDGEMENT: the higher-order part of the separate
  nonlinear constraint solves, N5]. The band power grows from zero as about t^2 at first (7.6e-11,
  7.5e-10, 2.5e-9 at t = 0.25, 0.5, 0.75 for 0.014) and slower after, the shape of a transient
  started from h = h' = 0. So the absence of the constant-source transient's +0.158 at a = 16 in the
  GR band (B3.2) is not a first-order leak of the scalar sector; whether the GR band follows the
  wave reference is read against R^{N,wave} below. The driver pair (gd1 against S-a) is read when
  S-a has run.

## 2026-12-01 05:02 PST (labelled 05:05 before I read the clock; the run purpose of B-20261201-130237-fcf6527 cites 05:05): outcomes W1-W3 of R^{N,wave} (B-20261201-124716-b4fcace, newton_wave.png looked at); prediction G-early

Rows (a: R^{N,wave}, R^{N,qs}): 4: -0.208, -0.002; 8: +0.013, -0.004; 16: -0.002, -0.010;
25: -0.035, -0.001; 32: -0.004, +0.005; 49: +0.164, +0.010; 66: +0.050, +0.009. Snapshots 340
(0.014, t <= 21.19) and 233 (0.028, t <= 14.5).
- W1 HOLDS: R^{N,qs} reproduces K5b within 0.002 (largest at a = 49, 66: +0.010, +0.009 against
  +0.012, +0.011).
- W2 REFUTED: R^{N,wave}(16) = -0.002, not within +0.06 to +0.20 (refutation bound +0.03). The
  constant-source transient's +0.158 of batch 45 is not in the wave reference built from the
  code's own source sequence. Candidate cause [JUDGEMENT, from the numbers, no separate run]: the
  batch-45 model put the whole of shell n at |k| = n k_f (check_b123.hlin_exact(n, tau)), so in
  shell 1 the twelve off-axis modes at |k| = sqrt(2) k_f were given the phase of the six axis
  modes; per mode the transients of shell 1 have different phases and their power-weighted ratio
  is 0.967 (0.028 at a = 16) and 0.954 (0.014 at a = 32), so they cancel in R_rel. The same shell
  approximation that biased the files' form (A1, q) biased the transient model.
- W3 REFUTED at a = 49: |R^{N,wave} - R^{N,qs}| = 0.154 (bound 0.05); at a = 66 it is 0.041 (fails
  0.03, not refuted). The wave part does not decay after shell crossing: when the source changes
  on the light-crossing time of shell 1 (halo formation of 0.028 near a = 49), the strain lags it;
  per shell, shell 1 of 0.028 carries wave/qs = 1.269 at a = 49 against 1.061 for 0.014 at a = 98.
- What this means for the science question [JUDGEMENT, to be confirmed by a second reader]: the
  GR excess R_rel = +0.179 at a = 49 (batch 45, B-20261129-085800-8eb4cc6, members mixed in the
  shift) is matched by Newtonian sources propagated by the linear tensor equation, +0.164; the
  differences Delta R^{wave} = R^GR - R^{N,wave} are -0.001, +0.061, -0.021, +0.015, -0.027 at
  a = 16, 25, 32, 49, 66 (a = 16 and 25 use the zero-shift 0.028 member, a >= 32 the member in the
  driver from t = 8). So the candidate departure at a = 49 is a propagation (wave) effect present
  in Newtonian gravity, not a relativistic correction to the source; A3's reference for Delta R
  must be R^{N,wave}, not R^{N,qs}.
- G-early (prediction, before the run `read_step1.py step1`, which now also reads the zero-shift GR
  pair zs1/s028_zs at a = 4-25): the GR R_rel of the zero-shift pair follows R^{N,wave}: at a = 4
  within [-0.26, -0.16] (R^{N,wave} = -0.208) and at a = 8, 16 within 0.03 of +0.013, -0.002.
  REFUTED if |R^GR(4) - R^{N,wave}(4)| > 0.10: then the GR early band does not follow the
  Newtonian-sourced wave equation from zero data, and R^{N,wave} is not the reference for
  conformally flat GR data.

## 2026-12-01 05:12 PST: outcome G-early (B-20261201-130237-fcf6527: step1.json written, then the figure failed on an empty log axis; exit 1, on record; figure from the rerun B-20261201-131027-e015f8f)

Zero-shift GR pair, raw exact band, 1 ppc, 128^3: R_rel = -0.199 (a = 4), +0.023 (8), +0.004 (16),
-0.074 (25). G-early HOLDS: a = 4 inside [-0.26, -0.16] (R^{N,wave} -0.208, difference +0.009);
a = 8 and 16 within 0.03 of R^{N,wave} (+0.010, +0.006). The GR early band follows the Newtonian
sources propagated by the tensor equation from zero data: R^{N,wave} is the reference for these
conformally flat GR data. At a = 25 the zero-shift pair gives -0.074 against R^{N,wave} -0.035
(difference -0.039, no prediction was written for a = 25); batch 45's +0.026 there mixed the shift
gauges (0.028 zero shift, 0.014 in the driver) in the raw band and is not used (A11).
Scope amended accordingly: `../../scope/SCOPE_G3.md` A11 (commit 29950b58f).

## 2026-12-01 05:21 PST: prediction for the first step-1 member read alone (S-a, job 5991 running since about 05:15)

If S-a ends in this session it is read with `read_step1.py step1` (and `n6` for the driver pair) before
the other three. Predictions [JUDGEMENT], written while S-a runs and before any of its dumps is read:
- S-a survival as in A2 (a >= 66 without a guard stop; it should reach t = 21.916 like the 0.028 box
  in the driver from t = 8).
- R_rel(eta 1) = S-a at a against gd1 at 2a (both in the driver from t = 0) follows R^{N,wave} within
  0.03 at a = 4, 8, 16 (as the zero-shift pair did) and lies within +0.10 to +0.25 at a = 49
  (R^{N,wave} +0.164; batch 45 with mixed shifts +0.179). Refuted if |R_rel(eta 1) - R^{N,wave}| > 0.10
  at any a <= 32: then the driver pair departs from the wave reference where the zero-shift pair did
  not, and the shift enters R_rel before a = 32.
- N6 for the driver pair (gd1, S-a): ratio within 12-20 at t <= 1.76.

## 2026-12-01 05:42 PST: outcomes for S-a read alone (q0118 closed: B-20261201-123634-1957b7e, 0.2097 card-h; readings B-20261201-133735-2a562a1 and -133745-f6b5d70; step1.png and n6.png looked at)

- Survival (A2) HOLDS for S-a: t = 21.916 (a = 143), 89 dumps, chain DONE, no guard file.
- R_rel(eta 1), the driver pair S-a/gd1 (both in the driver from t = 0), raw exact band:
  -0.199, +0.021, +0.002, -0.059, -0.038, +0.179, +0.005 at a = 4, 8, 16, 25, 32, 49, 66.
  Against R^{N,wave} (-0.208, +0.013, -0.002, -0.035, -0.004, +0.164, +0.050):
  Delta R^{wave}(eta 1) = +0.009, +0.008, +0.004, -0.024, -0.034, +0.015, -0.045.
  Prediction (05:21) HOLDS: within 0.03 at a = 4, 8, 16; +0.179 at a = 49 inside +0.10..+0.25;
  largest |Delta R| at a <= 32 is 0.034, far from the refutation bound 0.10.
- N6 for the driver pair HOLDS: ratio 19.50 to 16.45 at t = 0.25-1.76, t = 0 exactly zero; the two
  pairs agree to 0.01 in the ratio (the shift is negligible at a <= 3.5).
- What this says [JUDGEMENT]: in the Gamma-driver gauge with eta 1, the 0.028/0.014 pair follows
  the Newtonian sources propagated by the linear tensor equation to |Delta R| <= 0.045 at every
  epoch a = 4-66; the a = 49 excess (+0.179) is a propagation effect (+0.164 in the Newtonian wave
  reference). No departure larger than 0.045 is seen in this gauge at 1 ppc, 128^3, one seed; its
  significance (A5) needs e_N, e_M(0.014), e_M(0.028), e_seed and the eta and lapse legs (S-c, S-b,
  L1' still running or pending at this entry).

## 2026-12-01 05:56 PST: A2 (the shift leg) judged (S-c B-20261201-123636-e64750e 0.2064 card-h, S-b B-20261201-123637-2834ac3 0.1944 card-h, both closed; reading B-20261201-134455-b3b4cef; step1.png looked at)

- Survival (A2) HOLDS for S-c (a = 143, no guard) and S-b (t = 21.916).
- R_rel(eta 2) = S-c/S-b: -0.199, +0.022, +0.002, -0.058, -0.038, +0.180, +0.004 at a = 4-66.
  Eta difference R_rel(eta 2) - R_rel(eta 1): +0.0002, +0.0002, +0.0006, +0.0010, +0.0008,
  +0.0008, -0.0017.
- A2 first part HOLDS: max |difference| at a = 16-32 is 0.0010 (bound 0.05).
- A2 second part FAILED: at a = 49-66 the difference is 0.0008 and 0.0017, not >= 0.06. The shift's
  damping parameter does not move R_rel at any epoch.
- Side reading HOLDS: the band ratio eta 2/eta 1 at equal a (corrected) is 1.0000-1.0003 for 0.014
  to a = 132 and 0.9986-1.0003 for 0.028 (raw within 0.5 per cent), against R_s = 0.983-0.591.
- What the gauge legs show about a relativistic departure after a = 50 (plainly) [JUDGEMENT]:
  within the Gamma-driver family the numbers do not depend on eta (|Delta| <= 0.002 in R_rel), so
  A2's rule (eta difference below |Delta R|/3) is met at a = 49 and 66; but against the Newtonian
  wave reference Delta R is only +0.015 (a = 49) and -0.045 (a = 66), the significance tests of A5
  (3e with e_M and e_seed, and the slicing leg L4) are not yet available, and eta does not probe
  what R_s measures (zero shift against the driver: 5-41 per cent in the band after a = 50). So no
  relativistic departure is claimed after a = 50: what is seen there is the Newtonian propagation
  effect, with a residual of at most 0.045 in this gauge family at 1 ppc, 128^3, one seed. The lapse
  leg (L1', q0121) was still running at this entry (42 of 89 dumps); L2/L3 are read next session.
- Note on the test [JUDGEMENT]: eta damps the shift on the time 1/eta, long against the box's
  dynamics only if the shift is small; a stronger shift leg would vary shift_Gamma, not eta.

## 2026-12-01 06:04 PST: L2, L3 (the lapse leg) judged (L1' B-20261201-123638-e75338d closed, 0.1875 card-h; reading B-20261201-135554-ff56904; step1.png looked at)

- L1' survives to t = 21.916 (a = 143), no guard file.
- R_l = h_B(volume lapse)/h_B(conformal lapse), 0.014, 1 ppc, corrected exact band: 0.979, 0.968,
  0.982, 0.999, 0.998, 1.000, 1.000 at a = 16, 25, 32, 49, 64, 100, 132 (raw: 1.005, 0.965, 0.980,
  1.002, 1.000, 1.001, 0.998).
- L2 FAILED, NOT REFUTED: R_l is outside 0.98-1.02 at a = 16 (0.979) and 25 (0.968), inside at 32
  and 49; no value is more than 5 per cent from one (largest 3.2 per cent at a = 25).
- L3 HOLDS: |R_l - 1| = 0.0003 at a = 100 and 132, against half of |R_s - 1| = 0.116, 0.205.
- What the gauge legs show together about a relativistic departure after a = 50 [JUDGEMENT]: after
  a = 50 the band strain of 0.014 is insensitive to the slicing (volume against conformal-time
  lapse, <= 0.2 per cent) and to the driver's damping (eta 2 against 1, <= 0.15 per cent), but
  depends on the shift's presence by 5-41 per cent (R_s). R_rel after a = 50 follows the Newtonian
  wave reference to Delta R = +0.015 (a = 49) and -0.045 (a = 66) in the driver gauge. So no
  relativistic departure is claimed after a = 50; the band number there is a quantity of the
  Gamma-driver gauge, robust to eta and to the lapse condition, and the slicing leg of R_rel itself
  (L4, 0.028 with the volume lapse) and the error terms of A5 are still missing. The lapse moves the
  early band (a = 16-32) by up to 3 per cent, more than predicted.
