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
