# Journal of package future/f4 (F4 groundwork: Starobinsky's linear potential with a kink)

Helper of Track E, batch 59 (2026-12-02). Predictions are written before each test runs; outcomes
are appended below them, also when a prediction fails. Locators: `2405.10692v2:L<n>` is
`kb-data/raw/arxiv/2405.10692/v2/src/draft_JCAP.tex` line n (read-only, never committed).

## Entry 1 (2026-12-02 09:06 UTC): the scenario and predictions for the linear reference

Read: PLAN.md F4.1 and amendment A-B2; the review `future/plan_review/REVIEW.md` B2; kb's survey F4
and kb's answer of batch 56 (`origin/kb/main:tracks/kb/outbox/20261202T055416Z__to-E-stoch-inf__future-work-answers-b56.md`
item 1); the paper at 2405.10692v2:L340-L470, L518-L548, L679-L760.

Scenario [VERIFIED at the lines]: V = V0 + A_+(phi - phi0) above phi0, V0 + A_-(phi - phi0) below
(L683-692); H0 = 1e-5 Mpl, A_+ = sqrt(9 H0^6/(4 pi^2 x 8.5e-10)), A_- = A_+/1700, (phi_i, varpi_i) =
(1.93e-2 Mpl, -5.45e-7 Mpl^2), end surface phi = -1.87e-2 Mpl (L745); varpi is d phi/dt (L354:
d phi/dN = varpi/H); H0 = sqrt(V0/(3 Mpl^2)) (L718); exact linear spectrum with Lambda = A_+/A_- =
1700, P_IR = 8.5e-10, k in units of the mode at the kink (L748-756); lattice N_L = 64 (L370), sigma
= 0.1 (L639, L670), a(N=0) H L = 2 pi (L518), the noise on the shell |n - n_sigma| <= 1/2 (L448-451),
spectrum binned in Delta ln n = 0.1 (L670), peak n_* = 4.47 (L737, L758), one-point PDF Gaussian with
sigma_zeta = 0.095 (L760), zeta from the classical e-folds N_cl after the lattice stops (L545-546).
Not stated at the lines read: the value of phi0, the time at which the lattice stops (so which
shells received noise), the time step. [TO VERIFY] phi0 = 0 (test R6 below checks its consistency
with n_* = 4.47).

Predictions (reference code `scripts/f4ref.py`, tests `scripts/test_f4ref.py`):
- R1: my own derivation of the late-time spectrum (de Sitter, Bunch-Davies, matching R and R' at the
  kink: alpha = 1 + i D |u|^2, beta = -i D u^2, D = 3(Lambda - 1)/(Lambda tau0)) equals the paper's
  formula L748-754 to 1e-12 relative for k/k0 in [1e-3, 1e2]. Refuted by any difference above 1e-10.
- R2: limits: P/P_IR -> 1 for k -> 0 (within 1e-5 at k = 1e-3 k0), -> Lambda^2 for k -> infinity
  (within 3/k relative).
- R3: the lead's LR49-3 numbers (PLAN section 6, A-B2): maximum P = 6.41e-3 at 3.14 k0, the dip at
  0.038 k0 (kb run kb-20261201-133140-7d6c2c8). Refuted if the maximum is outside 6.40-6.42e-3 or
  3.13-3.15 k0, or the dip outside 0.037-0.039 k0.
- R4: sigma_lin^2 = int P dln k: over 0.0625-4 k0 0.0685 +- 0.0005 (LR49-3). Over STOLAS's range taken
  as n = 1 to 32 (kb: shells 1 to the Nyquist shell enter, [JUDGEMENT]) and k0 = n0 = 1.42 (R6):
  continuum sigma_lin in [0.090, 0.105]; the lattice sum over the sphere |n| <= 32 within 3 per cent
  of the continuum value; the cube (all 64^3 modes) larger by 10-20 per cent.
- R5: the numerical Mukhanov-Sasaki route (my integrator, slow-roll background of the real potential,
  Planck units, sharp kink with an event) agrees with the exact formula after freeze-out to within 1
  per cent for 0.1 <= k/k0 <= 30, the remainder smooth in k (slow roll: eps1 = 1.5e-3 before the kink,
  H varying by about eps1 per e-fold); near the dip (P/P_IR ~ 1e-2 or less) the relative difference
  can be larger.
- R6: with phi0 = 0 the kink lies 0.354 +- 0.005 e-folds after the initial condition, so the kink
  mode is n0 = exp(0.354) = 1.42 in STOLAS's units and n_* = 3.14 n0 = 4.47 +- 0.03 (L758). Refuted
  otherwise (then phi0 is not 0 or my reading of varpi is wrong).
- R7: a kink smoothed in V' by a tanh of e-fold width w changes P by at most about (k w / k0)^2:
  below 0.5 per cent for w = 0.01 and k <= 11 k0.
