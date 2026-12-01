# JOURNAL of package future/plan (Track E, decision 0058 item 3)

Helper of E-stoch-inf, batch 48, 2026-12-01. Predictions are written before the run they concern;
outcomes are appended below them, also when a prediction fails. Run ids are those of
`tracks/E-stoch-inf/runs/<run_id>/manifest.json`.

## Entry 1, 2026-12-01 06:45 PST: what the code does with the kicks, and predictions for F9 and F3

### What the release does (read in the source, not assumed)

- `athenak/src/scalar_field/scalar_field_noise.cpp` lines 43-69 and 769-794 (core-v0.10 = main):
  in the model `noise = mukhanov_sasaki` the amplitudes alpha_n are drawn once (epoch 0), the mode
  functions R_q and the background are integrated on the host with the SAME low-storage update as
  the fields (`NoiseCopy`, `NoiseUpdate`, the rk4 coefficients of the driver), and every stage
  calls `NoiseModeRHS(y0, ...)` and `NoiseSynthesize()` with the lockstep data of that stage. The
  source of a stage is therefore evaluated at the stage, not held over the step. With frozen
  amplitudes the whole system (fields + mode functions + time) is an ODE with a smooth forcing,
  and the step is the fourth-order rk4 of the driver applied to it.
- The kb survey (`origin/kb/main:tracks/kb/future_work/SURVEY.md` line 309-310) says AthenaK holds
  the source over the stages; that is true of the `power` model only (header lines 31-42: the
  increment of the step is formed in the first stage and held), not of `mukhanov_sasaki`.
  [VERIFIED by reading; the survey line is a misreading to report to kb]
- Paper B integrates the source over the step and adds it to the right-hand side of every RK4
  stage (`PRD_v2.tex` L494-497, L698-711). Held over the step, a smooth source gives a local
  error A S' h^3/12 through the Jacobian A of the deterministic part, so second order globally
  [JUDGEMENT, derivation; tested below on a model problem in `f9/srk_ref.py`].

### F9 measurement design (registered run, processors, release core-v0.10)

Deck `inputs/f9_sr32.athinput`: the C32S deck of repro/scope (paper B's quadratic case, 32^3,
`noise_nmax2 = 64`, modes `ladder/inputs/modes_n64.txt`, sixth-order stencils, rk4, geodesic
slicing) with outputs changed only: `dump_dcycle` instead of `dump_dt`, no restart output,
`nlim` instead of `tlim`. Members: s = `noise_sharpness` in {5, 20, 80, 320} times cfl in
{0.25, 0.125, 0.0625, 0.03125}; dt = cfl x 2 pi/32 = pi/64 at cfl 0.25 (C32S log), so
nlim = 64 x 0.25/cfl stops every member at t = pi exactly (3.14 time units = about 3.1 e-folds;
the window passes shells |n| = 1..8 at N = 0..2.08). Dumps at t = 0, pi/2, pi. Controls: kicks off
(`noise_kick_pi/k/a = false`, s = 5, the same four cfl) and the inflection (USR) deck at s = 5
(the C32U set-up, four cfl). Order per pair p = log2(E(dt, dt/2)/E(dt/2, dt/4)) with
E = rms over cells of the difference of the perturbation fields (box mean removed) delta phi,
delta Pi, delta K, At_xx and the rms over the six At_ij, each over the rms of the field.
The sharpness per step is lambda = s H dt (H about 1 in these units): s = 5 at cfl 0.25 gives
0.245.

Predictions (written before the run):
- F9-P1 (control, kicks off): order 4 (3.6 <= p <= 4.4) for the two finer pairs in every field.
  Refuted if p < 3.5 in either finer pair.
- F9-P2 (SR, s = 5, paper B's value): order 4 (3.6 <= p <= 4.4) in the two finer pairs of every
  field; the error at fixed dt within a factor 3 of the control's or larger (the kicks add error).
  Refuted if p < 3.5 in a finer pair.
- F9-P3 (s scan): in the asymptotic range the error at fixed dt grows like s^4 (a factor 256 per
  factor 4 in s) while lambda of the coarser member is below about 0.5; the measured order of a
  pair is >= 3.5 when lambda(coarser) <= 0.5 and < 3 when lambda(coarser) >= 2. Concretely: s = 20
  order 4 in the finest pair (lambda 0.25 -> 0.12); s = 80 below 3 in the coarsest pair (lambda
  3.9 -> 2.0), approaching 4 in the finest (0.98 -> 0.49) only partly (>= 3 not guaranteed);
  s = 320 no pair with p >= 3 (lambda >= 2 in all). Refuted if s = 320 shows p >= 3.5 in every
  pair, or s = 20 below 3 in the finest pair.
- F9-P4 (USR, s = 5): order 4 as P2 (3.5 <= p in the finer pairs). Refuted if below.
- F9-P5 (what the papers' set-ups use): paper B s = 5 (PRD_v2.tex L509-512) at N = 256 with
  our cfl 0.25 is lambda = 5 x 0.25 x 2 pi/256 = 0.031; our G3 decks at 128^3 lambda = 0.061;
  so if P3 holds the order is not lost at the papers' sharpness and core needs no new
  integrator for it (decision 0060 item 7). The order is lost only for s of order
  1/(cfl dx) = 160 at 256^3 (lambda = 1). [prediction from P3]

### F3 reading design (registered analysis of existing dumps)

The spectra of K, Kt and sqrt(3 Kt Kt/2) of paper B Fig. 6 are already read from RSF256/USF256
(`repro/figs/RESULTS.md` Fig. 6; Kt/K medians at many N). The new, cheapest reading: the split of
the momentum constraint per lattice shell into its anisotropic term D_i = d_j At_ij (the part the
separate-universe / Hamilton-Jacobi constraint drops; Artigas et al. 2504.05937 L188-191,
L375-381 per the kb survey) and its isotropic term I_i = -(2/3) d_i K, as the ratio
r_M(k, N) = sum_shell |D|^2 / sum_shell |I|^2, from the existing 64^3 paper-design dumps M64S
(35 dumps) and M64U (41 dumps) of run E-20261123-020704-2b99463 (release card build core-v0.6,
k_max = 16 dk), with spectral derivatives (continuum k) and, as a check, the sixth-order stencil
wave number.

Predictions:
- F3-P1 (linear identity): for scalar modes At_ij(k) = (khat khat - delta/3) A(k), so
  |D|^2 = (4/9) k^2 |A|^2 and Kt_ij Kt^ij = (2/3)|A|^2, so r_M = (3/2) P_Kt/P_K per shell. With the
  stencil wave number and the projector of the source the identity holds to the stencil's
  departure (< 1e-3 below k_max/2 at 64^3). Refuted if r_M differs from (3/2) P_Kt/P_K by more than
  1e-2 in a shell below k_max/2 at any dump with P_K above round-off.
- F3-P2 (SR): r_M is of order one (0.3-3) while a shell is inside the window and falls after the
  shell leaves it, like (k/aH)^2 or faster: the median over injected shells at N >= 5 is below
  1e-3 (RESULTS.md: Kt/K median 1.1e-4 at N = 5.34 at 256^3). Refuted if the median at the last
  dump is above 1e-2.
- F3-P3 (USR): r_M stays of order one or above (median >= 0.1) through the USR phase (RESULTS.md:
  Kt/K 1.1-3.3 at N = 2-5.5 at 256^3) and falls only after it. Refuted if the median falls
  below 1e-2 before N = 5.
- F3-P4 (matter term): the residual of the linear momentum constraint, |D + I - 8 pi S|^2 per shell
  over |I|^2, is small (< 1e-2) at every shell below k_max/2 (the constraints converge, G1/G2), so
  the split is a split of a satisfied constraint. S_i is computed from the dumps as -Pi d_i phi
  (sign checked against the box at one dump first). Refuted if above 1e-2 at k < k_max/2.

## Entry 2, 2026-12-01 07:00 PST: predictions for the F9 reference tests (before the registered run)

`f9/srk_ref.py` holds the additive-noise SRK class, its order conditions C1-C9 (derived in
`f9/SPEC_F9.md` section 3), five tableaux (Euler-Maruyama, RK4 with the increment held, the
Cruces-Germani tableau as printed and with beta2 reversed, and RK4-SRA of this package), exact or
exactly conditioned references, and the window-forcing problem whose exact solution is X = W R.
A smoke test of the code (not a result) gave stage-evaluated RK4 errors falling by 16 per halving
at s = 5 and held-average errors by 4. Predictions for `f9/test_srk_ref.py` (registered):
- F9-R1: RK4-SRA meets C1-C9 and the four deterministic order-4 conditions; the printed tableau
  fails C7 only (sum beta2 c1 = +1 instead of -1); the reversed one meets C1-C9.
- F9-R2 (linear, b(t) time dependent, exact reference): Euler-Maruyama and RK4-held order 1
  (0.8-1.2); printed SRK <= 1.2; reversed SRK and RK4-SRA >= 1.4 (expected near 2 for a linear
  drift). Refuted if RK4-SRA < 1.4 or printed > 1.2.
- F9-R3 (cubic drift): printed <= 1.2; reversed and RK4-SRA >= 1.35 (strong order 1.5 nominal).
- F9-R4 (window forcing, frozen draw): stage evaluation order 4 (>= 3.6) at s = 5 for
  lambda <= 0.25; held average order 2 (1.6-2.4); at s = 320 no pair with lambda(coarse) >= 2
  reaches order 3.

## Entry 3, 2026-12-01 07:00 PST: outcomes of F3 and of the F9 reference tests; predictions for the two-field reference

### F3 outcome (runs E-20261201-144726-86d8701 reading, E-20261201-145203-e0fe3ef figure and judgements;
the first figure run E-20261201-145059-61bab9a gave the same numbers with a clipped panel title)

Figure `fig_f3_momsplit.png` of E-20261201-145203-e0fe3ef looked at: per-shell r_M against k/(aH) for
M64S and M64U, and the median over injected shells against N.
- F3-P1 HELD: r_M / (1.5 P_Kt/P_K) - 1 at most 7.6e-6 below k_max/2 over all dumps after t = 0.
- F3-P2 HELD: slow roll, median r_M 1.1e-5 at most for N >= 5, 5.0e-10 at the last dump (N = 8.1).
  On super-Hubble shells r_M falls steeply with k/aH (panel a: from 1e-5 at k/aH = 1e-2 to 1e-14
  at 3e-4, all dumps on one curve).
- F3-P3 HELD: inflection (USR), median r_M at least 0.52 for 0 < N < 5 and of order one up to
  N about 7 (panel c); on shells with k < 0.1 aH it is 0.5-1 from N = 3.5 to 7, i.e. the anisotropic
  term d_j At_ij carries a share of the momentum constraint comparable with the isotropic one while
  modes are super-Hubble during USR; it falls after the USR phase ends (1.1e-4 at N = 10).
- F3-P4 HELD: linear momentum-constraint residual with S_i = -Pi d_i phi at most 7.7e-5 of |I|^2
  below k_max/2 (the code's own M_i gives 7.7e-5); the sign s = +1 gives at least 3.1e-4 (and O(1)
  at most dumps), so the sign is fixed by the data.
What this is: a new quantitative reading (one realisation, 64^3, paper-design k range) of what
paper B states qualitatively (PRD_v2.tex L570-572) and of the linear expectation of Artigas et al.
(2504.05937 L375-381, L575, L620 per the kb survey: in USR the anisotropic part does not decay). Not
yet compared with that linear prediction on the same background, not converged in mesh or box,
not at level 2. Labels: [VERIFIED] for the numbers of the runs; the reading as "the
separate-universe momentum constraint misses an O(1) share in USR" is [JUDGEMENT] until the linear
comparison and a second mesh exist (PLAN.md F3).

### F9 reference outcome (run E-20261201-145013-421cae9; figure rerun E-20261201-145207-75c14e8, same numbers)

All 15 tests PASS; `fig_f9_ref.png` looked at.
- F9-R1 HELD: RK4-SRA meets C1-C9 and D3a-D4d; the printed Cruces-Germani tableau fails C7 only
  (sum beta2 c1 = +1, residual 2); reversed meets C1-C9 (it fails D4: a 3-stage scheme).
- F9-R2 HELD: linear, strong orders EM 1.00, RK4-held 1.00, printed 1.01, reversed 2.01, RK4-SRA 1.99.
- F9-R3 HELD: cubic, printed 1.00, reversed 1.79, RK4-SRA 1.79.
- F9-R4 HELD: window forcing, stage evaluation order 4.00-4.01 at s = 5 (all pairs, lambda 0.25 to
  0.03); held average 2.00; s = 20 reaches order 4 from lambda = 0.5; s = 80 errors 26, 4.9, 0.04 of
  the solution at lambda = 3.9, 2.0, 0.98, then 1.3e-5 and 5.3e-9; s = 320 errors O(10-70) at
  lambda >= 2. The order is lost, and the error is of the size of the answer, when lambda = s H dt
  exceeds about 1; below 0.5 stage evaluation is fourth order. Held averaging is robust (error
  1e-2 at lambda = 16) but second order everywhere.

### Predictions for the two-field reference `mf/test_twofield.py` (before its registered run)

- MF1: the Wronskian matrix W^ab = a^3 sum_I (u_I^a du_I^b* - du_I^a u_I^b*) stays i delta^ab within
  1e-7 (DOP853, rtol 1e-10) in both cases. Refuted if above 1e-7.
- MF2: with a decoupled massless spectator, P_R from the two-field system equals the independent
  single-field Mukhanov-Sasaki integration within 1e-6 after crossing.
- MF3: the spectator's P_chichi tends to (H_k/2 pi)^2 within 5 eps_k (eps_k about 0.01: expected
  about +1-2 per cent); the phi-chi cross spectrum is zero to round-off.
- MF4: double quadratic m2/m1 = 9, phi0 = chi0 = 2.2 (G = 1): the final P_R lies within 5 per cent of
  the slow-roll delta-N value (H_*/2 pi)^2 16 pi^2 (phi_*^2 + chi_*^2), and P_R grows by more than a
  factor 2 on super-Hubble scales through the turn (the heavy field dominates the energy at
  crossing, so the adiabatic direction at crossing is mostly chi and most of the final power comes
  from the phi fluctuation fed in at the turn: factor (phi_*^2 + chi_*^2)/chi_*^2 ~ 2 at least).
- MF5: the multi-field kick factors reduce to the release's single-field ones for n = 1 exactly.

## Entry 4, 2026-12-01 07:00 PST: MF outcome, first run (E-20261201-145534-0ee1eea, exit 1)

- MF1 FAILED as written: max |W - i 1| = 8.3e-4 (case S) and 9.4e57 (case T) over the whole run.
  Cause (named after looking, could have been otherwise): after crossing W is a difference of two
  terms of size a^3 |u||du| that grows like a^3 (e^36 for case S at N_k + 12, e^165 for case T at the
  end of inflation); the absolute test measures round-off of those terms, not a violation.
  Amendment (dated 2026-12-01, earlier wording kept in the test file and in the json): MF1a, the
  deviation over 2 a^3 max sum_I |u_I^a||du_I^b| < 1e-8 at all times; MF1b, absolute < 1e-7 up to
  N_k + 1. Prediction for the rerun: both hold (a rerun could fail them).
- MF2 HELD: 1.2e-10. MF3 HELD: P_chichi/(H_k/2 pi)^2 - 1 = -0.0054 at eps_k = 0.0096; cross 0.
- MF4 HELD: final P_R / delta-N - 1 = +0.0075; growth through the turn 2.08 (predicted > 2, from an
  estimate of 2.2).
- MF5 HELD.

## Entry 5, 2026-12-01 07:05 PST: MF rerun (E-20261201-145608-053a3e5, exit 0)

MF1a HELD (relative 6.3e-10 case S, 4.3e-10 case T); MF1b HELD (7.0e-10, 4.8e-10); MF1 as first
written still FAILS (kept in the json, marked "failed as written"; the printed count "12 of 12"
counts it as excluded, so: 11 tests pass, 1 failed as written). MF2-MF5 as in entry 4.
Figure looked at: panel (c) shows P_R/P^dN at 0.46 from crossing to the turn near N = 34 and 1.0075
after it, the entropy power decaying by 40 decades after the turn; the log range hid P_R, so the
next figure run limits the axis to 1e-4..10 (no number changes).

## Entry 6, 2026-12-01 07:52 PST: F9 outcome (scan E-20261201-144554-f7a5540, reading E-20261201-155005-5e56879)

Scan: 24 members, all exit 0, 404 MB on /data (scratch), 2.5 s per cycle per member (one core each,
4 at a time), 64 min wall. Reading: `f9_order.json`, figure `fig_f9_order.png` (looked at: pair
difference against lambda = s H dt of the coarser member for delta phi, delta K, At_xx at t = pi,
grey lines at paper B's 0.031 and the G3 decks' 0.061). E = rms(u_dt - u_dt/2)/rms(u) per field.

- F9-P2 HELD (SR, s = 5): orders 4.00-4.08 in phi, Pi, K, chi at both dump times; At_xx, At_xy
  4.01-4.02 in the first pair, 3.94/3.98 (t = pi/2) and 3.60/3.56 (t = pi) in the finest pair, where
  At has decayed to rms 1.3e-9 and the pair difference (5.9e-7 of it) approaches the round-off floor
  seen in the control. Smallest value 3.56 against the bar 3.5: held, narrowly, for At_xy at t = pi.
  The second half of P2 ("error within a factor 3 of the control's or larger") is not a meaningful
  comparison (the control's perturbation is a different, much smaller field, below); not judged.
- F9-P1 FAILED as written (kicks off): phi, K, Pi show 3.8 in the first pair and 0.4 to -0.5 in the
  second; chi 4.08/3.92 and 4.09/3.59. Cause, named after looking (a run could have shown otherwise):
  with the kicks off the perturbation is the initial slice's part only, Pi rms 8e-9 and At_xx 4e-9 at
  t = pi/2 (with kicks 4.8e-7 and 5.9e-8), and the pair differences stop at about 1e-8 of phi's rms,
  i.e. about 5e-15 absolute, the accumulated round-off of the background (phi_b about 2.6) over 512
  steps [JUDGEMENT; not tested by a run with a larger slice amplitude].
- F9-P3 in parts:
  - HELD: s = 20 gives orders 4.2-5.2 (pre-asymptotic, approaching 4 from above) for the pairs whose
    coarser member has lambda <= 0.5; s = 320 (lambda >= 2 for every coarser member) gives 0.04-1.6,
    no pair above 3; s = 20 not below 3 in the finest pair.
  - FAILED: "the error at fixed dt grows like s^4": at the finest pair E(s = 20)/E(s = 5) = 15.6
    (phi, t = pi), not 256. The reference shows why (R4, entry 3): at lambda <= 0.25 the error of the
    stage-evaluated scheme is dominated by the s-independent part (mode-function oscillation; the
    reference's errors at h <= pi/256 are equal for s = 5 and 20), so s^4 holds only where the window
    term dominates.
  - PARTLY FAILED: "< 3 when lambda(coarser) >= 2": s = 80's first order (pairs at lambda 3.9 and 2.0)
    is 2.77-3.24 (chi 3.24, Axy 3.14 above 3).
  - The sizes matter more than the orders: at lambda(coarser) = 0.98 the pair difference is 1.3e-2
    (s = 20) and 4.8e-2 (s = 80) of the field; at 2.0 it is 1.3 (s = 80); at 3.9-15.7 it is 9-33 (s = 80,
    320): such runs are wrong by more than the signal. At lambda <= 0.25: below 3e-6 (s = 20) and
    1.8e-7 (s = 5) at t = pi.
- F9-P4 HELD (USR, s = 5): 4.01-4.14 in every field and pair except At_xx, At_xy 3.71/3.75 in the
  finest pair at t = pi (same floor effect).
- F9-P5 HELD: the papers' sharpness lies well inside the fourth-order range: paper B, s = 5 at 256^3
  with our cfl 0.25, lambda = 0.031; the G3 decks (128^3) 0.061; the order and the accuracy are lost
  only for lambda = s H dt above about 0.5-1, i.e. s above about 80-160 at 256^3 and 40-80 at 128^3
  with cfl 0.25; a Heaviside window (s -> infinity) is never resolved by stage evaluation.

Consequence for decision 0060 item 7: the order is not lost at the sharpness the papers use, so no
stochastic-integrator source item is needed now; `f9/SPEC_F9.md` sections 3-4 hold the scheme if a
sharp-window or Markovian model is ever run. Paper B's own step as described (step integral of the
source held over the stages, L494-497, L698-711) is second order for a smooth window in our reference
(R4); this is a statement about the scheme as described, implemented in `srk_ref.py`, not about the
authors' code (decision 0060 item 5's caution applies).

## Entry 7, 2026-12-01 07:58 PST: close of the package

Done: `../PLAN.md` (F1-F13), `f9/SPEC_F9.md` (measurement, reference, order conditions, scheme),
`mf/SPEC_MULTIFIELD.md` (equations, noise correlation, kicks, tests M0-M8), the references with their
tests (F9: 15/15; two-field: 11 pass + MF1 failed as written and amended), the F3 reading (P1-P4 held).
Not done (stated in the plan): the linear prediction of r_M for F3 and its 256^3 reading; the
mapping to Artigas et al.; the sharp-window jump rules in the code's variables (SPEC_F9 4.2, TO
VERIFY); paper B's own Courant factor (TO VERIFY); the s-dependence at small lambda not explained by
a run of the code (only by the reference); the control's round-off floor not tested with a larger
slice amplitude. The independent review of the plan (decision 0058 item 3) is for the next round.
Cards used: 0. Processor: about 4.3 core-hours (scan) plus a few minutes of analyses.
