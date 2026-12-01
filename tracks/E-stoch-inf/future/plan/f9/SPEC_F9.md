# F9: the time integration of the stochastic sources - measurement first, then the scheme

Track E, package `future/plan`, 2026-12-01. Decision 0058 item F9 (paper B L711: "a proper stochastic
scheme ... in place of the RK4 step applied to the kicks"); decision 0060 item 7: a source item only
if Track E's measurement shows that the order in the step is lost at the window sharpness the papers
use. Labels as in `../../PLAN.md`. Paper B = arXiv:2512.14649v2 `PRD_v2.tex`.

## 1. The measurement and its outcome

Question (decision 0060 item 7): is the order in the step of the release's scalar kicks lost at the
window sharpness the papers use? Answer [VERIFIED, runs E-20261201-144554-f7a5540 (scan) and
E-20261201-155005-5e56879 (reading, `f9_order.json`, `fig_f9_order.png`); predictions and outcome
`../JOURNAL.md` entries 1 and 6]: **no**. Nothing needs fixing for the papers' set-ups; no source item
is opened.

Set-up: release core-v0.10, serial processor build; paper B's quadratic (SR) and inflection (USR)
decks at 32^3 with 64 noise shells (`../inputs/f9_sr32.athinput`, `f9_usr32.athinput`); fixed seed,
so fixed draws; cfl 0.25, 0.125, 0.0625, 0.03125 (dt = pi/64 ... pi/512, H about 1); window sharpness
s = 5 (paper B), 20, 80, 320; a kicks-off control and the USR deck at s = 5; dumps at t = pi/2 and pi.
E = rms(u_dt - u_dt/2)/rms(u) for the perturbation of phi, Pi, K, chi, At_xx, At_xy; order of two
successive pairs log2(E_j/E_j+1); lambda = s H dt.

| Group | lambda of the members | E at t = pi (phi), three pairs | Orders (all fields, both dumps) |
|---|---|---|---|
| SR s = 5 | 0.245 ... 0.031 | 4.6e-5, 2.9e-6, 1.8e-7 | 4.00-4.08; At 3.56-3.98 in the finest pair (round-off floor) |
| SR s = 20 | 0.98 ... 0.12 | 1.3e-2, 8.0e-5, 2.8e-6 | 6.7-12 (unresolved coarsest member), then 4.2-5.2 |
| SR s = 80 | 3.9 ... 0.49 | 9.9, 1.3, 4.8e-2 | 2.8-3.2, then 3.7-5.3 |
| SR s = 320 | 15.7 ... 2.0 | 33, 26, 9.3 | 0.04-1.6 (no convergence) |
| SR kicks off | (no window) | 6.1e-8, 1.2e-8, 1.6e-8 | 3.8 then floor (perturbation 1e-7 of the background; round-off) |
| USR s = 5 | 0.245 ... 0.031 | 2.9e-5, 1.8e-6, 1.1e-7 | 4.01-4.14; At 3.71-3.75 in the finest pair |

Reading: the stage-evaluated kicks keep the fourth order of the driver's rk4 while lambda <= 0.25
(and are pre-asymptotically convergent up to 0.5); between 0.5 and 1 the errors reach the per cent of
the field; above 1 they exceed the field itself. The papers' set-ups use s = 5: lambda = 0.031 for
paper B's 256^3 lattice at our cfl 0.25 (paper B's own Courant factor is not stated in the lines read
[TO VERIFY], its appendix L716-733 discusses it), 0.061 for our G3 decks at 128^3: a factor 8-16
inside the fourth-order range. The order would be lost only for s above about 80-160 at 256^3 (40-80
at 128^3), and always for a Heaviside window. The Python reference (section 2) shows the same
threshold and also that the held-average scheme paper B describes is second order there.

## 2. What the release does, what paper B does, and the exact reference of the frozen-draw case

- Release (core-v0.10, `athenak/src/scalar_field/scalar_field_noise.cpp` L43-69, L769-794, L801-825)
  [VERIFIED by reading]: `noise = mukhanov_sasaki` draws the amplitudes once (epoch 0) and integrates
  the mode functions and background on the host with the same low-storage RK update as the fields;
  every stage evaluates the window W, W', W'' and the shell factors from the lockstep state of that
  stage. With frozen amplitudes the coupled system (fields, mode functions, time) is an ordinary
  differential system with a smooth forcing, integrated by the driver's rk4. The `power` model
  (a generator test) instead forms the increment of the whole step in the first stage and holds it
  (header L31-42), and with `noise_scheme = markov` draws new amplitudes every step: that is the one
  white-noise path of the code.
- Paper B (PRD_v2.tex L494-497, L698-711) [VERIFIED]: at each RK4 step the source is integrated over
  the step and added to every stage's right-hand side; L711 calls this Euler-Maruyama-like for the
  stochastic part and expects "very little impact" in the perturbative regime.
- The kb survey (SURVEY.md F9, lines 309-310) says AthenaK holds the source over the stages; true only
  of the `power` model (request to kb, `../README.md`).

Exact reference for frozen draws [derivation; VERIFIED numerically in run E-20261201-145013-421cae9].
For any mode function R obeying R'' + gamma R' + omega^2 R = 0 and any window W(t), X = W R obeys
X'' + gamma X' + omega^2 X = R W'' + (2 R' + gamma R) W' = S, which is exactly the source of the
release and of paper B (with gamma = (3 - eps2) H for R, 3H for the flat-gauge Q). So X(t) = W(t) R(t)
is the exact solution with which any time integrator of the sources can be tested.
`srk_ref.WindowProblem` integrates it with RK4 in two ways: 'stage' (S at every stage: the release)
and 'held' (the step mean of S added to every stage: paper B). Result (test R4, k = 8, H = 1,
t = 0 .. pi, steps 64 .. 1024): 'stage' is fourth order (4.00-4.01) at s = 5; 'held' is second order
(2.00) at every s; the order and the accuracy of 'stage' are lost when lambda = s H dt exceeds about
1 (s = 80: relative errors 26, 4.9, 0.04 at lambda = 3.9, 2.0, 0.98, then 1.3e-5 at 0.49; s = 320:
10-70 at lambda >= 2), while 'held' stays bounded (1e-2 at lambda = 16) but second order. Figure
`fig_f9_ref.png` of run E-20261201-145207-75c14e8 (looked at).

## 3. Order conditions for additive white noise (derived here; the printed tableau is not copied)

Scope: dX = a(t, X) dt + sum_k b_k(t) dW_k (additive noise, any number of independent Wiener
processes; on the lattice one per mode and degree of freedom). This is the Markov limit (new draws
every step: `noise_scheme = markov`; or a window with many modes entering per step). The class:

    Y1 = Y0 + h sum_i alpha_i a(t + c0_i h, H_i) + sum_j (beta1_j dW + beta2_j dZ/h) b(t + c1_j h),
    H_i = Y0 + h sum_{l<i} A0_il a(t + c0_l h, H_l) + sum_j B0_ij b(t + c1_j h) dZ/h,

with dW = I_(1) = W(t+h) - W(t) and dZ = I_(1,0) = int_t^{t+h} (W(s) - W(t)) ds (Var dZ = h^3/3,
Cov(dW, dZ) = h^2/2; sampled exactly as dW = sqrt(h) U1, dZ = h^(3/2)(U1 + U2/sqrt3)/2).

Ito-Taylor expansion of the exact step for additive noise [BACKGROUND: Kloeden-Platen's strong
order-1.5 Taylor scheme specialised to b = b(t)]: with L0 = d_t + a d_x + (b^2/2) d_xx and
L1 = b d_x, the terms needed for strong order 1.5 are

    X(t+h) - X(t) = a h + b dW + b' (h dW - dZ) + a_x b dZ + (1/2)(a_t + a a_x + b^2 a_xx/2) h^2 + R,

R of mean O(h^{5/2}) and mean square O(h^4) (the I_(1,1) term vanishes because L1 b = 0, and
L1 L1 a = b^2 a_xx multiplies I_(1,1,0), of order 2). Expanding the scheme in h and matching term by
term (the b^2 a_xx h^2/4 term only in the mean, since its fluctuation is O(h^2) in mean square) gives
the conditions, with r_i = sum_l A0_il and q_i = sum_j B0_ij:

| | Condition | Term matched |
|---|---|---|
| C1 | sum alpha_i = 1 | a h |
| C2 | sum alpha_i c0_i = 1/2 | a_t h^2/2 |
| C3 | sum alpha_i r_i = 1/2 | a a_x h^2/2 |
| C4 | sum beta1_j = 1 | b dW |
| C5 | sum beta2_j = 0 | no b dZ/h of order h^{1/2} |
| C6 | sum beta1_j c1_j = 1 | b' h dW |
| C7 | sum beta2_j c1_j = -1 | -b' dZ |
| C8 | sum alpha_i q_i = 1 | a_x b dZ |
| C9 | sum alpha_i q_i^2 = 3/2 | mean of b^2 a_xx h^2/4 (E[(dZ/h)^2] = h/3) |

Higher deterministic order adds the classical conditions on (alpha, c0, A0) only.

Check against the printed tableau (Cruces-Germani, 2107.12735v2:Stochastic_PRD.tex L793-855, as read
by kb): c0 = (0, 1, 1/2), A0 rows (), (1), (1/4, 1/4), B0 rows (), (0), (1, 1/2), c1 = (1, 0, 0),
alpha = (1/6, 1/6, 2/3), beta1 = (1, 0, 0), beta2 = (1, -1, 0). C1-C6, C8, C9 hold; C7 gives
sum beta2 c1 = +1, not -1 [VERIFIED, test R1]: the -b' dZ term enters with the wrong sign, so for
any time-dependent noise amplitude (paper B's window makes it time dependent) the scheme is strong
order 1 (measured 1.01 linear, 1.00 cubic; R2, R3); reversing beta2 restores order 1.5 (1.79 cubic;
2.01 linear, where the linear drift allows more). The kb survey's run reached the same numbers
independently (kb-20261201-133140-7d6c2c8). Roessler's own tables (SIAM J. Numer. Anal. 2010) were
not read [TO VERIFY]: the conditions above are derived here and tested numerically, not copied.

The scheme proposed for the code (RK4-SRA, `srk_ref.tableau('rk4_sra')`): the classical RK4 drift
(alpha = (1/6, 1/3, 1/3, 1/6), c0 = (0, 1/2, 1/2, 1), the classical A0) so that the deterministic part
keeps fourth order; two noise nodes c1 = (1, 0) (b at the end and at the start of the step);
beta1 = (1, 0), beta2 = (-1, 1); stage noise q = (0, 3/2, 3/2, 0) carried by b(t) (B0_22 = B0_32 =
3/2). C8: (1/3)(3/2) + (1/3)(3/2) = 1; C9: (1/3)(9/4) x 2 = 3/2. Measured strong order 1.99 (linear),
1.79 (cubic); deterministic conditions D3-D4 exact (R1). Noise output b(t+h) dW + (b(t) - b(t+h))
dZ/h is the exact stochastic integral of b to O(h^{5/2}).

## 4. What core would build, and when

Decision rule (0060 item 7): see section 1. If, and only if, a source item is opened:

1. White-noise path (`noise = power, noise_scheme = markov`, or any later Markovian model, e.g. for
   F8 diffusion-dominated runs with new draws each step): per step draw dW and dZ per mode and
   degree of freedom (two Normal draws, keys of `coord/INTERFACES/rng.md` with draw index 0 and 1),
   evaluate b at t and t + h, add q_i b(t) dZ/h to the state of stages 2 and 3 and the noise output
   b(t+h) dW + (b(t) - b(t+h)) dZ/h after the RK4 combination. Low-storage RK4 of the driver: the
   stage-state additions are made on the stage registers; core states how.
2. Sharp windows with frozen draws (s large, lambda = s H dt above about 0.5): either a step limit
   dt <= lambda_max/(s H) (cheapest; an option such as `<scalar_field> noise_dt_window = 0.25`), or
   event splitting: in the limit W -> Theta(t - t_k) the exact solution X = Theta R jumps by
   [X] = R(t_k), [X'] = R'(t_k) at the shell's crossing time, so the kick of a shell becomes jumps of
   the kicked variables at t_k (and of the variables they feed through one time derivative). The
   jump rules in the code's first-order variables are not derived here [TO VERIFY]; the reference
   test is `srk_ref.WindowProblem` with s -> infinity.
3. Tests the implementation must pass: R1-R4 of `test_srk_ref.py` reproduced with the code's
   generator on a single-mode deck (a 32^3 box with `noise_nmax2 = 1`) where an exact solution exists
   (the free-field X = W R of one mode, or the Ornstein-Uhlenbeck-like linear case); the step-order
   scan of section 1 rerun; byte identity of every existing deck when the new options are absent.

## 5. What the papers' set-ups use

Paper B: s = 5 (PRD_v2.tex L509-512), N = 256, sigma = 1; with our cfl 0.25 the sharpness per step is
lambda = s H dt = 5 x 0.25 x 2 pi/256 = 0.031 (H about 1 in units of H*); our G3 decks at 128^3:
0.061; the 32^3 scan member at cfl 0.25: 0.245. Paper A's Langevin integration uses a Heaviside
window (sharp; white noise in the uniform-field gauge, 0.01 e-fold steps, A L836-847 per the kb
survey) - a one-point SDE, which our `repro/langevin` reproduces outside the source tree.
