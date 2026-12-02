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

## Entry 2 (2026-12-02 09:25 UTC): deck design, the smoke test, predictions for the 32^3 processor set

Design facts from development checks of `scripts/f4ref.py` (to be re-established by the registered reference run of
entry 3; numbers here are not cited elsewhere until then): the background from STOLAS's phi_i on the attractor reaches
the kink 0.354 e-folds later; |dphi/dN| = 0.0545 at the kink; the code cannot hold a discontinuous V' (a table is a
cubic Hermite interpolant through V and V' at the nodes, C1: between two nodes with the two slopes it gives V' linear in
phi over one spacing), so every deck tabulates a tanh-smoothed kink, V' = A_- + (A_+ - A_-)(1 + tanh((phi - phi0)/delta))/2,
delta = w |dphi/dN|, 25 rows per delta over phi0 +- 12 delta, the exact lines beyond (the code's end tangents). The
smoothing changes P by about -15 w^2 at k <= 3 k0 and up to 4 w^2 x 10 at 22 k0 (dev check); a kink of width w in
e-folds is crossed in about w code-time units, so the step must satisfy dt < w (RK4 crossing a sharp change of V'
loses its order: my estimate in the README, section "Kink and step").

Smoke test E-20261202-091317-dddb1e2 (S32_w01_c05 to t = 0.3): the release accepts the table deck, writes the lean
dump (15 variables, 3.9 MB at 32^3) and `.modes`; 2.7 s per cycle on one thread at 32^3 with nmax2 = 64
(1.2e4 zone-cycles per second, as mf_check's 32^3 runs: 1.1e4). So 64^3 (8x cells, 2x cycles) costs about 6 hours
per run on one thread: no 64^3 run in this package; the processor set is 32^3 only (stated in the README).

Processor set `inputs/proc32.list` (release core-v0.12, one thread each; to t = 5, box R to t = 8; dumps every 1.0):
S32_w02_c10, S32_w02_c05, S32_w02_c025 (box S, w = 0.02, cfl 0.1, 0.05, 0.025: dt/w = 0.98, 0.49, 0.25),
S32_w01_c025 (box S, w = 0.01, cfl 0.025: dt/w = 0.49), R32_w02_c05 (box R, k0 = 16 fundamentals, w = 0.02, cfl 0.05).
Box S: kap = k/k0 = 0.70 |n|, |n| <= 8 (kap <= 5.6); box R: kap = |n|/16 (0.0625 to 0.5).

Predictions:
- P1: all five runs end at tlim with exit 0; no non-finite value; the box mean of phi follows my background (f4ref,
  same table) within 1e-6 relative at every dump.
- P2 (paired, sampling-free): per shell, NR power of R over the realisation's own linear power (lockstep `.modes` x the
  draws) at the last dump within 2 per cent at every shell and 1 per cent for |n| <= 4, for S32_w02_c025 and
  S32_w01_c025. Refuted otherwise.
- P3 (lockstep against my reference): the code's lockstep |R_k|^2 at the last dump against f4ref (same table, same
  background, adaptive integrator) within 1e-3 per shell at cfl 0.025, the difference falling by at least 8 per halving
  of cfl (order >= 3) from 0.1 to 0.025. Refuted if larger or slower.
- P4 (step through the kink, NR): the per-shell NR power changes between cfl 0.1 and 0.05 by more than between 0.05
  and 0.025, by a factor of at least 4; at cfl 0.1 (dt ~ w) the change reaches 1e-3 or more at some shell.
- P5 (exact-formula leg, one seed): |P_NR/P_ref - 1| <= 0.01 + 3/sqrt(M_n) at every shell, with P_ref the sharp-kink
  reference (and the slow-roll offset of the exact formula, 0.3 per cent at k0, stated beside it); chi^2 over the
  shells |n| <= 4 with variance 1/M_n below its 99th percentile. Weak at one seed (M_n = 3 to 30): it tests the
  realisation, not the code; the paired leg P2 is the test of the code.
- P6 (smoothing pair, F4-b): the per-shell NR power of S32_w01_c025 over S32_w02_c025 equals my reference's ratio
  (tanh w = 0.01 over w = 0.02) within 1e-3; the ratio itself is 1.005 +- 0.002 near kap = 2-3 (so F4-b's 0.5 per cent
  is not met by the pair 0.02/0.01 at kap ~ 3: a property of the potential, not of the code).
- P7 (constraints): the `.sf.con.hst` Hamiltonian and momentum norms stay within a factor 10 of their values before
  the kink while it is crossed, and finite to the end.
- P8 (box R): paired leg within 2 per cent at every shell; NR over the sharp-kink reference within 3/sqrt(M_n); the
  exact formula differs from the reference by +1 to +5 per cent in this band (slow roll before the kink).

## Entry 3 (2026-12-02 09:30 UTC): outcomes R1-R7 (run E-20261202-092356-32d075a: unit tests T1-T8 all PASS, `ref_design.json`)

- R1 FAILED as written, the identity holds: in double precision the two forms differ by up to 2.3e-6 (at k = 1.1e-3 k0;
  1.2e-9 for k >= 0.05 k0) because both cancel catastrophically at small k (terms of order Lambda that leave 1); at 60
  digits (mpmath) they agree to 1.6e-52 at ten k from 1e-3 to 1e2. My derivation (matching R, R' at the kink) is the
  paper's formula L748-754. [VERIFIED]
- R2 FAILED as written for small k: P/P_IR = 1 - 0.8 (Lambda - 1) k^2 + O(k^4) (my expansion, checked: -1.3594e-3 at
  k = 1e-3 against -1.3592e-3), not 1 + O(1e-5): the coefficient carries Lambda; that is what sets the dip at 0.038 k0.
  Large k: -3.6e-2 at 30 k0, -2.5e-2 at 100 k0, inside 3/k. [VERIFIED]
- R3 HELD: maximum P = 6.4131e-3 at 3.1388 k0; dip 8.68e-13 at 0.03834 k0 (LR49-3 and the kb run reproduced). [VERIFIED]
- R4: sigma_lin over 0.0625-4 k0 = 0.06851 (held); over STOLAS's n = 1 to 32 (0.70-22.5 k0) 0.0953 (held, inside
  [0.090, 0.105]); lattice sum over the sphere |n| <= 32 of a 64^3 lattice 0.09542 (held: 0.1 per cent from the
  continuum); over all 64^3 modes 0.0979, only 2.6 per cent above the sphere (FAILED: I predicted 10-20 per cent; the
  corners carry the plateau over ln sqrt3 of k with few modes). k_max for 0.095 from n = 1: 21.96 k0 (from 0.0625 k0:
  21.76, the lead's 21.8). So STOLAS's 0.095 (L760) equals the linear lattice sum over the sphere |n| <= 32 to 0.4 per
  cent (cube: +3.0 per cent) [VERIFIED arithmetic; that STOLAS's set is the sphere stays JUDGEMENT/TO VERIFY].
- R5 FAILED marginally as written (1 per cent from 0.1 k0): the real slow-roll background makes the spectrum differ from
  the de Sitter formula by +4.7 per cent at k < 0.03 k0 (tilt -6 eps1 before the kink), +1.2 per cent at 0.1 k0, +0.8
  per cent at 0.25 k0, +0.45 per cent at 0.70 k0 (box S's fundamental), +0.17 per cent at 2 k0, within +-0.1 per cent
  above 4 k0; near the dip the relative difference diverges. Freezing (sharp kink, against N* + 9): at N* + 6.5 the
  shells up to 5.6 k0 are within 1.1e-4, 11.2 k0 5.4e-4, 22.5 k0 2.3e-3; at N* + 8.5 all within 2.7e-5. [VERIFIED]
- R6 HELD: N_kink - N* = 0.35408 e-folds, n0 = 1.4249, n_* = 3.1388 x 1.4249 = 4.4724 (paper 4.47, L758); the attractor
  velocity at phi_i is varpi = -5.4521e-7 (paper -5.45e-7, L745: the attractor to its three digits). phi0 = 0 is
  consistent [JUDGEMENT; not printed].
- R7 HELD in part: the tanh kink changes P by -0.15 per cent (w = 0.01) for k <= 3 k0, as w^2 (-0.036, -0.145, -0.595
  per cent for w = 0.005, 0.01, 0.02 at 0.5 k0); in the oscillating region the change oscillates, up to +-0.43 per cent
  (w = 0.01) for 4-18 k0 and -1.07 per cent at 22.5 k0. Consequences fixed here: F4-b (w to w/2 below 0.5 per cent)
  holds for w = 0.01 only up to 18.5 k0 (0.33 per cent there, 0.80 at 22.5 k0) and for w = 0.005 over the whole of
  box S at 128^3 (0.28 per cent at 22.5 k0 against 0.0025 [to be confirmed on the card member]); w = 0.02 fails it
  at 4-22 k0 (up to 1.3 per cent).

## Entry 4 (2026-12-02 09:45 UTC): predictions for the F4-c pipeline on the 32^3 runs (before it runs on a final dump)

`scripts/f4_zeta.py`: per cell zeta = -1/2 ln(chi/<chi>) + Delta N - <Delta N>, Delta N the e-folds of the homogeneous
universe from (phi, y = -3 Pi/K) to phi = -1.87e-2 Mpl (the construction of g3/zeta_verify, its zv_lib integrator, with a
vectorised twin of the code's table potential; the twin is checked against f4ref's at five phi). A development read
of the cfl 0.1 run at t = 3 gave sigma_deltaN = 0.0739 against 0.0468 for the realisation's linear field at t = 3:
the delta-N map carries every cell to the end surface while the lockstep R at t = 3 is not yet frozen after the USR
phase, so the comparison must be with the realisation's frozen linear field (f4ref modes at N* + 9 x the draws).
Predictions on the last dump (t = 5) of each box-S run:
- Z1: sigma_deltaN / sigma_lin,own,late = 1 within 1 per cent (gradients (k/aH)^2 <= 3e-3 at |n| = 8, second order of
  the map of order sigma ~ 0.07 times a small coefficient on the phase-2 attractor, where N is nearly linear in phi).
- Z2: the power of the zeta map outside the injected modes is below 1e-3 of its variance; |skewness| < 0.1.
- Z3: the same ratio at t = 3 (development read, cfl 0.1) is also 1 within 2 per cent once the frozen field is used.

## Entry 5 (2026-12-02 10:25 UTC): an added prediction before S32_w01_c025 is read

The step ladder at w = 0.02 (development read of the three finished runs; registered reading in entry 6) shows the
paired deviation of the lowest shell (|n|^2 = 1, k = 0.70 k0, the mode that crosses the window at N* just before the
kink) falling as 1.5e-3, 6.4e-4, 2.8e-4 for cfl 0.1, 0.05, 0.025 (about first order), while every other shell up to
|n|^2 = 16 stays below 2.3e-4. Two causes are possible: the kink crossing (error set by dt/w) or something that depends
on dt alone (the initial slice of the first shell, W = 1/2 at N*). P9, written before S32_w01_c025 (w = 0.01, cfl 0.025,
dt/w = 0.49) is read: if the kink sets it, its |n|^2 = 1 paired deviation is about 6e-4 (as w02_c05, same dt/w); if dt
alone sets it, about 3e-4 (as w02_c025, same dt). A value outside 2e-4 to 9e-4 refutes both readings.

## Entry 6 (2026-12-02 10:55 UTC): box R ran on box S's table; P9 undecided; predictions P10, P11 before the rerun

Registered reading E-20261202-103351-2d96586 (`f4_read.json`, still running its delta-N part when this was written).

- P9 (entry 5): S32_w01_c025 has paired |r - 1| = 4.23e-4 at |n|^2 = 1, between the two readings (3e-4 if dt alone
  sets it, 6e-4 if dt/w does; it is their geometric mean). Inside 2e-4 to 9e-4, so neither reading is refuted and
  neither is chosen. The w = 0.02 ladder at |n|^2 = 1 alternates in sign: -1.50e-3, +6.43e-4, -2.83e-4 for cfl 0.1,
  0.05, 0.025 (ratios 2.33, 2.27): the error falls a little faster than first order and is not a smooth truncation
  term of one sign. Recorded as undecided.
- R32_w02_c05 (run E-20261202-094531-a9f15a6) failed as a test: H_rel = 3.58e-3 at every dump, paired max 5.6e-2
  (|n|^2 = 1), lockstep against the reference -2.7e-2. Cause found in the inputs, not in the code: make_deck.py named
  the table by w only, so the box R deck reused `inputs/table_w0p02.txt`, written in code units of box S
  (H* = 1.000774198e-5 Mpl in its header) while box R's H* is 1.004352419e-5. Its potential is therefore 0.992887 of
  the intended one and the code's H is low by the square root: H_ref/H_code - 1 = 1/sqrt(0.992887) - 1 = 3.576e-3,
  measured 3.58e-3 at every dump (a number that could have disagreed). Every other deck checked: the box S decks and
  the card decks carry tables of their own box (cards/table_w0p01.txt is box R, used by R128 and R256 only).
  make_deck.py now names the table by box and refuses a table whose header holds another H*.
- That cause explains H_rel and the lockstep-reference offset; it does not obviously explain the PAIRED offset
  (NR against the code's own lockstep in the same background). The paired deviation is 1e-8 up to t = 2, grows
  through the kink (t = 2.78), swings to -15 per cent at t = 5 (|n|^2 = 1) and is constant from t = 6:
  +5.6, +2.0, +1.2, +1.1 per cent at |n|^2 = 1, 2, 3, 4. The exact power there is 2.74, 18.6, 48.5, 92.4 times P_IR
  (f4ref.p_paper); 0.056/sqrt(1/2.74)/2 = 0.046 and 0.011/sqrt(1/92.4)/2 = 0.053: the paired error is about a
  constant 5 per cent of the pre-kink amplitude in R, k-independent, showing up in relative terms only where the
  final power is small (the shells near the dip at 0.038 k0). In box S every shell has P/P_IR > 1e4 and the same
  absolute error would be invisible.

Predictions, written before R32b_w02_c05 and R32b_w02_c025 are run (box R table, tlim 6, otherwise as R32_w02_c05,
same seed 20261202):
- P10 (R32b_w02_c05): H_rel below 1e-11 at every dump; lockstep against the reference (route 3, table potential)
  within 1e-3 at every shell at t = 6. Paired at |n|^2 = 1: if the 5.6 per cent came from the table normalisation, it
  falls below 1e-2; if it does not, it stays within 5.0 to 6.2 per cent (my expectation: it stays, because the
  normalisation acts on NR and lockstep alike).
- P11 (R32b_w02_c025 against R32b_w02_c05): if the paired error is a step error through the kink, |n|^2 = 1 changes
  by at least a factor 2; if it changes by less than 20 per cent, the step is not its cause and the cause is left
  open (candidates: the R^NR estimator's terms near the dip, where its chi and phi parts cancel; the lockstep's
  background).

## Entry 7 (2026-12-02 11:05 UTC): outcomes P1-P7, Z1-Z2 (registered reading E-20261202-103351-2d96586)

Runs: S32_w02_c10 E-20261202-092814-8ccf310, S32_w02_c05 E-20261202-092917-e7142a2, S32_w02_c025
E-20261202-092921-c84f9f6, S32_w01_c025 E-20261202-094138-7070f1c, R32_w02_c05 E-20261202-094531-a9f15a6 (all release
core-v0.12 processor build, one thread, exit 0; 704, 1424, 2971, 2965, 2442 s). Figures read: fig_f4_paired,
fig_f4_ref, fig_f4_step, fig_f4_con (and the reworked figure code on the same json, development check). Box R is
judged in entry 8 (its first run is invalid as a test, entry 6).

- P1 HELD (box S): exit 0, all histories finite; box mean of phi against f4ref's background (same table) at every
  dump: max 3.1e-7 (c10), 1.2e-7 (c05), 5.4e-9 (c025), 2.5e-8 (w01_c025). R32_w02_c05: 3.6e-3 (wrong table).
- P2 HELD: paired leg (NR over the realisation's own linear power, sampling-free) max 6.98e-3 at every cfl (largest
  at the top shell |n|^2 = 64, 5.6 k0, and the same for every step: a mesh term), |n|^2 <= 16: 2.8e-4 (c025),
  4.2e-4 (w01_c025). Inside 2 and 1 per cent.
- P3 HELD: lockstep |R_k|^2 against f4ref at t = 5: max 4.65e-5, 1.93e-6, 7.83e-8 for cfl 0.1, 0.05, 0.025, factors
  24.1 and 24.6 per halving (order 4.6).
- P4 FAILED as written: the NR change c10->c05 over c05->c025 is 23.9 (median over |n|^2 >= 3) but 2.35 and 2.21 at
  |n|^2 = 1 and 2 (the alternating error of entry 6) and 1.9-2.7 at |n|^2 = 30, 32, 43 where both changes are below
  1.1e-6 (zero crossings of the change near 3.9 and 4.6 k0). Second clause held: c10->c05 reaches 2.2e-3 (|n|^2 = 1).
- P5 HELD: exact-formula leg, one seed, 54 shells all inside 0.01 + 3/sqrt(M_n) (worst 0.80 of the tolerance);
  chi^2 over |n| <= 4: 9.37 for 14 shells (9.49 for w01), below the 99th percentile 29.1. (Tests the realisation.)
- P6 HELD: the w pair (0.01 over 0.02 at cfl 0.025) changes the NR power by +0.52 to +0.53 per cent at 2-3 k0, my
  reference's ratio +0.52 to +0.53 per cent; NR minus reference at most 7.1e-4, at |n|^2 = 1 (where the two members'
  paired errors, +4.2e-4 and -2.8e-4, differ by that), 1.9e-4 at every other shell.
- P7 FAILED as written (Hamiltonian part): <|H|/[H]> before the kink 8.4e-13, at the crossing 8.9e-10 (c10, x1057),
  6.4e-11 (c05, x76), 6.1e-11 (w01_c025, x73), 1.0e-11 (c025, x12). The spike is set by dt/w, not dt: the two
  members with dt/w = 0.49 agree within 4 per cent though their dt differ by 2 (a test that could have failed); it
  falls as order 3.8 then 2.7 with dt/w, and is gone by t = 2 (back to the members' common curve). Momentum part held
  during the crossing (x2.1 at c10, x1.0 otherwise), but <|M|/[M]> then grows to 4.1e-3 at t = 3 identically in every
  member (independent of dt and w: a mesh term, the 32^3 gradients of the modes that are near the horizon after the
  kink) and falls to 2.9e-4 at t = 5. Health criterion of CARDS.md rewritten on these numbers.
- Z1 HELD: sigma_deltaN / sigma_lin,own,late = 1.00024, 1.00026, 1.00026, 1.00026 (c10, c05, c025, w01_c025);
  sigma_deltaN = 0.07333 (w02), 0.07347 (w01). Against the lockstep sigma at t = 5 (not yet frozen) the ratio is
  1.0013.
- Z2 HELD: power of the zeta map outside the injected modes 6e-16 of its variance (zero to rounding; the measure
  finds 3.7e-2 for zeta + 5 zeta^2, development check); skewness 0.033 for every box-S member (the same draws). The
  map is linear to rounding here because the cells are on the lower slope's attractor at t = 5, where (slow roll,
  V'' = 0) N(phi) = int V/V' dphi has d2N/dphi2 = 1: the quadratic term is (V'/2V) delta phi ~ 3e-5 x 2e-6 ~ 4e-11
  of the linear one [JUDGEMENT, order of magnitude]; and phi, Pi themselves carry no power outside the
  injected modes (0 and 4e-16), chi 5e-12, K 1e-8. So the 32^3 runs say nothing about f_NL beyond "consistent with
  STOLAS's -1.44e-3 +- 2.77e-3 (L761)"; any statistic beyond first order depends on the second-order completion of
  the kicks (decision 0069), which these first-order runs do not contain.
- Z3: deferred to the final reading (dump 3 of S32_w02_c10 with `f4_zeta.py --dump-index 3`).

## Entry 8 (2026-12-02 11:25 UTC): P10 outcome (development read of R32b_w02_c05); conditioning of box R's low shells; P12

R32b_w02_c05 (run E-20261202-104928-a55b75d, exit 0, 1530 s), development read with f4_read.py (unregistered, into
scratch/E-stoch-inf/tmp; the registered reading follows in entry 9):
- P10, lockstep part HELD: H_rel 2e-14 at every dump (the table defect is gone); lockstep against route 3 at most
  1.9e-6 at t = 6. Paired part: |n|^2 = 1 deviation +3.5 per cent at t = 6 (+1.3, +0.9, +0.4 per cent at
  |n|^2 = 2, 3, 4), so BOTH readings of P10 are refuted: it is neither below 1e-2 nor within 5.0-6.2 per cent. The
  table normalisation changed it (6.0 per cent at t = 6 in R32_w02_c05) but did not remove it. Note: t = 6 is not
  yet frozen in box R (route 3: the power at N* + 6 is 16-29 per cent below its N* + 12 value, at N* + 7 1-1.7 per
  cent, at N* + 8.5 2e-4; development check), so t = 6 numbers compare members, not the frozen spectrum.
- Development check (no prediction was written before it; recorded as such): conditioning of the late power with
  respect to the mode's state, route 3. An error eps R_k added to dR_k/dN at 0.2 e-folds before the kink changes the
  late power of box R's |n|^2 = 1 shell (0.0625 k0) by -379 eps, of |n|^2 = 4 by -65 eps, of |n|^2 = 64 by -4 eps;
  at 1 e-fold after the kink by -34 eps (|n|^2 = 1); for box S's shells the same numbers are O(1) (-2.1 to +0.6).
  Errors at N* are not amplified (O(1) in both boxes). Reading [JUDGEMENT]: the shells near Starobinsky's dip come
  out of a cancellation, and a velocity error of about 1e-4 R_k made near the kink (3.5e-2/379 = 9e-5 at |n|^2 = 1,
  4e-3/65 = 6e-5 at |n|^2 = 4, consistent with one k-independent source) is enough for the observed paired
  deviation; the same error is below 2e-4 in box S. The registered run of this table is `scripts/sens.py`.
- P12, written before R32b_w02_c025 is read: (a) its |n|^2 = 1 / |n|^2 = 4 ratio of paired deviations stays within a
  factor 2 of the c05 ratio (8.7), whatever the cause (any velocity error is filtered by the same conditioning);
  (b) P11 decides whether the velocity error is the step's.

## Entry 9 (2026-12-02 11:30 UTC): prediction P13 before the 64^3 member runs

S64_w02_c05 (box S, 64^3, noise_nmax2 = 256, w = 0.02, cfl 0.05: dt = 4.9e-3, the dt of S32_w02_c025, dt/w = 0.25),
on the release's threaded processor build (`athena_cpu_omp`, 5 threads; core says it ran in no test, so this member
is scouting and not a byte reference), to t = 5. Against S32_w02_c025 (same dt, same seed, same draws on the common
shells |n| <= 8: a mesh leg at fixed step):
- P13a: paired leg at |n|^2 = 64 (5.6 k0) falls from 6.98e-3 to below 5e-4 (sixth-order stencils, kdx halved:
  2^-4 at least); the new top shell |n|^2 = 256 has about 7e-3 again (same kdx as the 32^3 top).
- P13b: lockstep against route 3 within 1e-6 at every shell (same dt as S32_w02_c025: 7.8e-8 there).
- P13c: the Hamiltonian spike at the kink within a factor 2 of S32_w02_c025's 1.0e-11 (it is set by dt/w);
  <|M|/[M]> at t = 3 below 4.1e-3/4 (a mesh term).
- P13d: per-shell NR power on |n| <= 8 against S32_w02_c025 within 1e-3 except |n|^2 = 64 (within 1e-2).
Refuted otherwise. Wall time unknown: if the first cycles project beyond 2.5 hours the run is stopped and recorded.

## Entry 10 (2026-12-02 11:45 UTC): P11, P12 outcomes (development read of R32b_w02_c025; registered reading in entry 11)

R32b_w02_c025 (run E-20261202-104948-88f5d6a, exit 0, 3061 s). Conditioning table registered: run
E-20261202-112012-5b9bf42 (`sens.json`, `fig_f4_sens`; the same numbers as the development check of entry 8).
- P11 UNDECIDED (between its two branches): paired deviation at |n|^2 = 1, t = 6: +3.5 per cent (cfl 0.05,
  dt/w = 0.49) and +2.6 per cent (cfl 0.025, dt/w = 0.25), a change by a factor 1.36 (more than 20 per cent, less than
  2). |n|^2 = 2, 3, 4: 1.3, 0.9, 0.4 per cent -> 0.9, 0.6, 0.4 per cent. The step is part of the cause, not all of it;
  lockstep against route 3: 1.9e-6 -> 7.8e-8 (order 4.6, as in box S).
- P12(a) HELD: the ratio of the |n|^2 = 1 and |n|^2 = 4 deviations is 8.7 (c05) and 6.8 (c025); the conditioning
  table gives 379/65 = 5.8 at 0.2 e-folds before the kink and 34/5.3 = 6.4 at 1 e-fold after. Both members are
  consistent with one k-independent velocity error near the kink of about 9e-5 R (c05) and 7e-5 R (c025), filtered
  by the conditioning of Starobinsky's dip [JUDGEMENT on the reading; the numbers are registered].
- Observed besides: at t = 4 (inside the USR phase after the kink) every shell of box R shows the same paired offset,
  -0.10 per cent (c05) and -0.09 to -0.11 per cent (c025), independent of the step; box S shows a uniform -1.4e-5 at
  t = 5 (shells |n|^2 = 5, 6, every member). A uniform offset of the NR power against its own lockstep is a
  normalisation difference of R^NR (the box-mean background enters it through H_b/Pi_b) or of the injected field,
  not a gradient term. Not identified here; it is of the size (1e-4 in R) that the conditioning turns into the
  per-cent deviations of box R's lowest shells. Card consequence (CARDS.md): box R's F4-a1 at k < 0.15 k0 cannot be
  read as a test of the code without this source identified; the 128^3 member of entry 5 is the mesh leg that
  separates mesh from step, and should run before entry 4.

## Entry 11 (2026-12-02 12:10 UTC): registered reading A (E-20261202-114333-6e20365): P8, Z3, box R delta-N

Reading A covers the seven 32^3 members (f4_read, f4_zeta at the last dump, f4_zeta at dump 3 of S32_w02_c10). It
reproduces every development number of entries 7, 8 and 10 (same code; the box S rows are identical to reading
E-20261202-103351-2d96586). Figures read: fig_f4_paired, fig_f4_con, fig_f4_step, fig_f4_ref.
- P8 (box R, judged on the R32b pair): paired leg within 2 per cent at every shell FAILED (|n|^2 = 1: 3.49e-2 at
  cfl 0.05, 2.57e-2 at cfl 0.025; every other shell within 1.3e-2; t = 6); NR over the sharp-kink reference within
  0.01 + 3/sqrt(M_n) HELD (worst 0.75 of the tolerance, chi^2 9.40 and 9.39 for 14 shells); exact formula against
  route 3 (frozen, N* + 9): the formula lies 1.1-1.3 per cent below the reference at 0.0625-0.2 k0 and 0.6 per cent
  at 0.5 k0 (my "+1 to +5 per cent" held in sign and size below 0.2 k0, not at 0.5 k0, where it is 0.6).
- Z3 HELD: at t = 3 (S32_w02_c10) sigma_deltaN / sigma_lin,own,late = 1.0082 (within 2 per cent), against the
  unfrozen lockstep at t = 3 the ratio is 1.58 (the lockstep is mid-USR there).
- Box R delta-N (R32b, t = 6): sigma_zeta = 0.00237, 0.9987 of the realisation's frozen linear sigma for both steps;
  power outside the injected modes 1e-8 and 3e-9 of the variance; skewness 0.004. R32_w02_c05 (box S table):
  0.9893, and the table twin check flags it (7.2e-3 against 1e-10 for every correct deck).
- Constraints in box R: <|M|/[M]> reaches 1.5e-2 at t = 3.6 for both steps (box S: 4.1e-3 at t = 3); <|H|/[H]> has
  a spike at the kink of 6.6e-11 (cfl 0.05) and 1.8e-11 (cfl 0.025, a hump at t = 2.3 before the kink). Whether
  the momentum term is mesh or kicks is open until the 64^3 member (P13c) is read; entry 7 called it a mesh term
  without a mesh test: that was a judgement, now to be tested.

## Entry 12 (2026-12-02 12:45 UTC): P13 outcomes (64^3 member, run E-20261202-112149-a4a07f1; reading B E-20261202-121930-bd96bc7)

S64_w02_c05 on the threaded processor build, 5 threads: exit 0, 3447 s, 3.4 s per cycle (7.8e4 zone-cycles per
second), 181 MB of output. Figures read: fig_f4_paired, fig_f4_con (reading B).
- P13a HELD: paired deviation at |n|^2 = 64 falls from 6.98e-3 (32^3) to 1.45e-4 (64^3), a factor 48; the new top
  shell |n|^2 = 256 has 7.58e-3 (as the 32^3 top). |n|^2 = 9 to 49: 3.6e-6 to 1.8e-3 at 32^3, 9e-7 to 3.4e-5 at 64^3.
- Found besides: the paired deviation of the three lowest shells is IDENTICAL on the two meshes (-2.83e-4, -9.96e-5,
  +2.15e-4 at |n|^2 = 1, 2, 3, same dt): it is a time-integration term, not a mesh term, and (entries 6 and 7) it
  depends on dt and on w with an alternating sign; it is the shell that crosses the window at the kink.
- P13b HELD: lockstep against route 3 within 1.8e-7 at every shell (S32_w02_c025: 7.8e-8).
- P13c: Hamiltonian part HELD exactly: the spike at the kink is 1.01e-11 on both meshes (a time-integration term).
  Momentum part FAILED: <|M|/[M]> at t = 3 is 3.6e-3 against 4.1e-3 (not below a quarter), its peak 9.4e-3 at
  t = 2.7 is higher than the 32^3 peak (4.1e-3), and at t = 5 it is 5.4e-4 against 2.8e-4. The comparison is not
  like-for-like (the 64^3 member injects |n| <= 16, the 32^3 one |n| <= 8, so the later-crossing shells add their own
  momentum residual), but it refutes entry 7's label "a mesh term": the momentum residual of 1e-3 to 1e-2 does not
  fall with the mesh. Candidate [JUDGEMENT, untested]: the first-order kicks of K and A_ij (they are built at linear
  order; their residual in the momentum constraint is not discretisation). A clean test is a 64^3 member with
  noise_nmax2 = 64 (same modes as 32^3), not run here.
- P13d FAILED as written: per-shell NR power, 64^3 against 32^3 on the common shells, differs by at most 1.4e-4 for
  |n|^2 <= 16 and 8.4e-4 for |n|^2 <= 36, but 2.9e-3 at |n|^2 = 58 (the 32^3 mesh error there, which I under-predicted)
  and 6.8e-3 at |n|^2 = 64 (inside its 1e-2).
- Exact-formula leg at 64^3 (one seed, 214 shells): chi^2 39.6 for the 54 shells |n|^2 <= 64, one shell at 1.41 of
  0.01 + 3/sqrt(M_n) (expected about 0.6 such shells among 214 at three sigma).

## Entry 13 (2026-12-02 12:45 UTC): delta-N of the 64^3 member; where this package stops

Reading B (E-20261202-121930-bd96bc7): S64_w02_c05 at t = 5, sigma_zeta (delta N to phi = -1.87e-2) = 0.0854 for the
modes |n| <= 16 (0.70-11.2 k0), 1.00047 of the realisation's frozen linear sigma (32^3: 1.00026); power outside the
injected modes 2e-16 of the variance; skewness 0.035; table twin check 5.6e-11. The F4-c ratio is therefore at the
4e-4 level on processors, well inside STOLAS's rounding band (0.990-1.001 around 0.9956), with first-order kicks
(decision 0069: any statistic beyond first order rests on the second-order completion of the kicks, absent here).
Open at the end of this package: the source of box R's velocity error near the kink (entries 8, 10, 11), the source of
the momentum residual (entry 12), phi0 and STOLAS's stop time (kb), the card entries (CARDS.md, not queued).

## Entry 14 (2026-12-02 17:38 UTC, lead of E, batch 66): box R retest on the table-repair build; prediction before the run

Decision 0075 items 5 and 7, decision 0076 item 1, and the batch-66 task: is the box-R paired deviation at the lowest
shell (|n|^2 = 1: 3.485e-2 at cfl 0.05, 2.571e-2 at cfl 0.025, ratio 1.36; reading A, E-20261202-114333-6e20365) caused
by the rounding of the table's Hermite derivative? Run: R32b_w02_c05 unchanged (same deck, table, seed, mode file) on
`scratch/core/exe/core_defects/athena_cpu` (scouting; branch core/defects, table derivative in node differences),
list `inputs/one_R32b_w02_c05_def.list`, one core, about 26 min (1530 s on the release). Read with f4_read.py.
Single variable: the executable (the deck is not changed to V - V0; the repaired build makes that unnecessary).
- Prediction [JUDGEMENT]: the deviation at |n|^2 = 1 stays at 3.485e-2 within 1e-3 absolute (the repair moves the
  background momentum of this deck by 4.8e-12 of max|Pi_b|, core's READY of core_defects item 1, exactly 0 before the
  kink at t = 2.5): table rounding is NOT its cause.
- Refuted (table rounding the cause) if it falls by much more than the cfl factor 1.36, written here as below
  1.75e-2 (a factor 2). Between 1.75e-2 and 3.385e-2: a partial effect, reported as such without a cause.

## Entry 15 (2026-12-02 18:06 UTC, lead of E, batch 66): outcome of entry 14 (box-R retest on the table-repair build)

Run E-20261202-173834-d890fdc (R32b_w02_c05 on scratch/core/exe/core_defects/athena_cpu, rc 0, 1556 s, one core),
read with f4_read.py (run E-20261202-180456-7623e31, `fig_f4_paired.png` looked at: the same shape as reading A, the
lowest shell alone above the 2 per cent line). Paired deviation at |n|^2 = 1: 3.484e-2 against 3.485e-2 on the
release (reading A); lock/ref 1.913e-6, H_rel -2.09e-14, chi^2_half 9.40/14, all equal to the release's to the printed
digits. PREDICTION HOLDS: the table rounding is NOT the cause of the box-R deviation at the lowest shell (it does not
fall at all, let alone by much more than 1.36). Core's candidate 4 of 14:48Z is refuted by a run in which it could
have succeeded. The cause stays unnamed; what remains: the dt dependence (1.36 per halving, reading A) points to the
time integration across the kink [JUDGEMENT, untested here].
