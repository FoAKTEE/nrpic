# JOURNAL of tensor/spec (E-stoch-inf)

Predictions are written before the run or analysis they concern; outcomes follow, failed ones
included. Locators and labels as in `SPEC.md`.

## Entry 1 (2026-12-01 04:45 PST): sources read, SPEC first version, predictions for ref/

Read: CLAUDE.md, CHARTER to "Owners", decision 0057, HANDOFF/STATUS of the owner; P0:440-465,
540-781 (paper A, stochastic ADM and gravitons); P1:300-420, 540-700 (paper B: sources, table,
appendix, BSSN); `coord/INTERFACES/scalar_field.md`, `rng.md` 6.2, headings of `noise_level2.md`;
`spec/SPEC.md` 1-335 (the scalar specification); `repro/figs/RESULTS.md` 1-305;
`repro/scope/REPRO_MAP.md`; the decks `repro/scope/inputs/{sr,usr}_paper.athinput`; AthenaK
`utils/finite_diff.hpp` (Dx, Dxx, Dxy), `z4c/z4c_adm.cpp:289-435` (Ricci from Dxx and Dxy),
`scalar_field/scalar_field_noise.cpp:101-108, 223-230, 361-372`.

Derived (SPEC sections 2.2, 2.4): P0:752 lacks a^-2 (erratum T1); the source S_h of P0:775 follows
from P0:744 by inserting W h; the split is "At only" (S_At = -(1/2) sum eps S_h), equal to the
paper's second-order form at linear order. Found while reading the code: the Hamiltonian
diagnostic of AthenaK takes off-diagonal second derivatives as products of first-difference
stencils and diagonal ones with the second-difference stencil, so a field transverse to the
stencil vector qh has R_lin = sum_a (qh_a^2 - qq_a^2) h_aa != 0: a first-order truncation residual
of the diagnostic (SPEC 6.3).

Predictions for the reference computations of `ref/` (run after this entry is committed):

- R1 (exact de Sitter): the numerical h_k from the start at k/aH = 200 equals
  `(sqrt2 H/Mpl)(1/sqrt(2k^3))(1 + i k eta) e^(-i k eta)` within 1e-7 relative in |h| over the whole
  integration, and P_t = (2k^3/pi^2)|h|^2 equals 2H^2/(pi^2 Mpl^2) within 1e-7 at k/aH = 1e-3.
  Refuted if either exceeds 1e-5 (a normalisation or equation error, e.g. the k^2 of P0:752).
  The form with k^2 instead of (k/a)^2 is NOT solved by the exact solution: residual of order 1.
- R2 (start time): starting at k/aH = 100, 200, 400 changes the frozen |h| on the quadratic
  background by less than 1e-5 relative. Refuted above 1e-4.
- R3 (polarisation rule, SPEC 6.2): over all 549 k modes of nmax2 = 4096 (hemisphere) and
  nghost 2, 3, 4 and continuum: max |trace|, |kappa_j eps_ij|/|kappa|, |eps:eps - 2 delta| below
  1e-14. Refuted above 1e-13.
- R4 (split = paper's form): integrating the sourced first-order system (gt, At) with
  S_At = -(1/2) S_h from the coarse-grained slice reproduces W h_q within 1e-8 relative (solver
  tolerance) at every time for shells |n| = 1, 8, 64 on both backgrounds. Refuted above 1e-6.
- R5 (own background): my Friedmann integration (written here, not imported) gives at N* the
  values of S section 6 (quadratic H* = 9.48692e-6, eps1 = 1.1107e-2; inflection H* = 9.36232e-6,
  eps1 = 1.3164e-2) within 1e-4 relative. Refuted above 1e-3.
- R6 (ratio, quadratic deck): after freezing, r(k) = P_t/P_R per shell lies within
  [0.97, 1.00] times 16 eps1 evaluated at the crossing k = aH, and within 1e-2 of the next-order
  slow-roll value 16 eps1 [1 + C eps2_std], C = gamma_E + ln 2 - 2 = -0.7296, eps2_std = -eps2
  (Launay sign) = 0.022 at N*, i.e. about 0.984 x 16 eps1. Refuted outside [0.95, 1.01].
- R7 (inflection deck): r is far below 16 eps1 for shells crossing before the USR phase (P_R grows
  by orders of magnitude after crossing while P_t freezes): r/(16 eps1(crossing)) < 1e-2 for the
  shells that cross before N = 2.5, and P_t itself stays within 10 per cent of 2 H^2/(pi^2 Mpl^2) at
  crossing for every shell. Refuted if P_t departs by more than 30 per cent.
- R8 (anisotropic panel of P1 Fig. 6 with tensors): near the crossing the tensor contribution to
  Delta[At] exceeds the scalar (longitudinal) one by about 4/eps1, i.e. 100 to 1000 in the
  quadratic deck; in the inflection deck the ratio grows to above 1e6 once eps1 has fallen
  (scalar part of At is proportional to eps1 times eps1 P_R, eps1 P_R = H^2/(8 pi^2 Mpl^2)).
  Refuted if the ratio near crossing is below 10 in SR.
- R9 (lattice dispersion, SPEC 6.3): the lattice equation with qq^2(n) moves the frozen amplitude
  of W h_q by up to about 1e-2 at |n| = 64 (theta = pi/2 on 256^3) and below 1e-4 for |n| <= 32;
  the Hamiltonian-diagnostic residual |sum_a (qh_a^2 - qq_a^2) eps_aa|/k^2 reaches about 0.1 at
  theta = pi/2 and falls as theta^6. Refuted if the top-shell numbers are off by a factor 10.
- R10 (second-order scalar-induced tensor power, order of magnitude only): during inflation the
  induced P_h is of order (H^2/(4 pi^2 Mpl^2))^2 ~ 1e-23, i.e. below 1e-10 of P_t in both decks.
  Refuted if the estimate exceeds 1e-6 of P_t.

## Entry 2 (2026-12-01 05:10 PST): prediction for the audit arithmetic (run E of README)

Hypothesis (AUDIT.md section 3): P1's real-space figures (Figs. 2, 4, 8, S10) carry the factor
(2 pi)^(3/4) = 3.97 per order in the noise amplitude relative to ours, the factor between P2's
printed real-space draw prefactor and the correct one (spec/SPEC.md 5.4).
Prediction for `ref/audit_amp.py` on the ten rows quoted from RESULTS.md: P1(read)/(ours x 3.97^n)
lies in [0.5, 2] for at least seven of the ten rows and the median over rows lies in [0.7, 1.4];
P1(read)/ours (without the factor) has a median in [2.5, 6]. Refuted if fewer than five rows fall
in [0.5, 2] or the median with the factor is outside [0.5, 2]. (Reading precision of P1's figures:
about 10 per cent at best, a factor 2 on log axes, RESULTS.md line 10-11.)

Reference runs started 05:00 PST: E-20261201-125341-f0a2854 (checks, stopped by me after 8 min:
the sourced system with atol = 1e-30 crawled; recorded failed, exit -15), its second attempt
E-20261201-130021-13d9216 (atol scaled by |h0|), and E-20261201-130014-3119a26 (predictions, 5
processes).

## Entry 3 (2026-12-01 05:05 PST): outcomes of the checks R1-R5, R9 (run E-20261201-130021-13d9216)

Closed run, `checks.json` and `fig_checks.png` (looked at: R1 error plateau at 1.2e-11 after the
start, R4 errors at or below 2e-10 for all six cases, R9 curves rising monotonically to the top
shell with the sampled frozen effects below them). Copies in `fig/`.

- R1 HELD. Numerical h against the exact de Sitter mode: max relative error 1.22e-11 (k = 1, 10,
  50). P_t/(2H^2/pi^2 Mpl^2) = 1.000001000 at k/aH = 1e-3: my prediction "within 1e-7" was wrong in
  its bookkeeping, not in the physics: the exact |h|^2 carries (1 + x^2) = 1 + 1e-6 at x = 1e-3, and
  the measured excess equals that to 4e-12. The printed form of P0:752 (k^2 without a^-2) leaves a
  residual of the exact solution of 140 (k = 10) and 3534 (k = 50) against 2.2e-16 for (k/a)^2:
  erratum T1 confirmed by run.
- R2 HELD: start at k/aH = 100, 200, 400 moves the frozen |h| by 1.6e-7 (prediction < 1e-5).
- R3 HELD: over 548958 hemisphere modes, for continuum and stencil nghost 2, 3, 4: trace <= 7.8e-16,
  divergence <= 3.0e-16 |kappa|, eps:eps - 2 delta <= 3.1e-15, symmetric exactly, right-handed
  to 8.9e-16.
- R4 HELD: the At-only first-order system reproduces W h within 2.3e-10 (usr, |n| = 8) and 2.1e-11
  or better elsewhere; final ratios 1 - 2e-12 ... 1 + 2.2e-10 (prediction 1e-8).
- R5 HELD: from Table I alone, the deck's phi* is reached at N* - N0 = 5.0000000 (SR) and 3.0000000
  (USR); H* agrees with the mode-file header to 1.6e-12 and 2.2e-16, dphi/dN with the deck's pi0 to
  3e-16 and 2e-14; lambda = 1.5050167e-12, phi0 = -14.094995 (prediction 1e-4).
- R9 IN PART. Top shell |n| = 64 of 256^3 (theta = pi/2 on the axis): the Hamiltonian-diagnostic
  residual |sum_a (qh_a^2 - qq_a^2) eps_aa|/k^2 is 1.1e-2 at most and 5.8e-3 rms, not "about 0.1":
  the prediction was a factor 9 high, at the edge of its refutation bound (factor 10). Cause found
  by looking at the formula, not tested separately: the large single-axis mismatch (0.11 of k^2
  along a lattice axis) multiplies eps_aa of that same axis, which is small for a wave vector close
  to it. The dispersion part held: |qq^2/k^2 - 1| at most 1.8e-2 at the top shell, frozen amplitude
  moved by 3.8e-3 (axis), 5.6e-4 (face diagonal), 1.8e-4 (body diagonal) at |n| = 64 and at most
  8.0e-5 at |n| = 32 (prediction: about 1e-2 at 64, below 1e-4 at 32).

## Entry 4 (2026-12-01 05:10 PST): outcome of the audit arithmetic (run E-20261201-130246-b7bcb69)

`audit_amp.json`, `fig_audit_amp.png` (looked at: the open circles sit near the dotted line
(2 pi)^(3/4) except the H row near (2 pi)^(3/2) x 2.5; the filled squares sit on 1 except the two
early USR rows near 0.6 and the H row at 2.5). Prediction of entry 2 HELD: P1/(ours x 3.97^n) in
[0.5, 2] for 9 of 10 rows (0.57 to 1.02; the second-order H plateau 2.54 is the exception), median
0.92; without the factor the median is 3.67 (2.26 to 4.03 for the one-point rows). This supports,
and does not prove, that P1's real-space figures carry P2's printed draw prefactor (a reading
precision of 10 per cent to a factor 2 limits it; P1's code is not available). The remaining
factor 2.5 in the second-order H plateau is not explained by it (A11, Z4c against BSSN, is the
candidate; AUDIT.md section 5 item 3).

## Entry 5 (2026-12-01 05:15 PST): outcomes of the predictions R5b-R10 (run E-20261201-130014-3119a26)

Closed run (completed, 7.5 min on five processes); `predictions.json`, figures `fig_modes.png`,
`fig_ratio.png`, `fig_power_aniso.png` looked at (tensor modes freeze after crossing and W h joins
h; the USR scalar |n| = 1 mode shows its deep minimum near N = 4.7 before the USR growth, the
known dip of such potentials; the SR ratio curve lies 2.6e-4 below the next-order line over the
whole range; the right panel shows the predicted tensor median above the measured scalar medians
from N = 2 on). Copies in `fig/`; the four tensor mode files in `modes/`.

- R5b (cross-check, no number was predicted in entry 1, recorded as such): my scalar R_q at t*
  from Bunch-Davies at k/aH = 200 against Track E's scalar mode files: SR max |R| difference
  1.6e-6 over all 3414 shells (median 1.1e-6); USR max 2.1e-4, median 2.3e-6 (the USR file starts
  every shell at N0 = N* - 3, i.e. at k/aH = 20 for |n| = 1). The normalisation chain of the
  reference (code units, H*/Mpl, eps:eps convention aside) is the one of the scalar files.
- R6 HELD (quadratic): r/(16 eps1 at crossing) between 0.98195 and 0.98364 over all shells
  (prediction [0.97, 1.00]); against the next-order 16 eps1 (1 + C eps2_std): 0.99974 to 0.99978
  (prediction within 1e-2); P_t/(2 H_c^2/(pi^2 Mpl^2)) 0.9935 to 0.9939. r = 0.175 at k_min and
  0.192 at k_max.
- R7 HELD (inflection): r/(16 eps1 at crossing) between 2.4e-9 and 8.2e-6 (prediction below 1e-2
  for shells crossing before N = 2.5; in fact all shells cross before N = 4.21); P_t at the end
  within 0.989 to 1.00003 of 2 H_c^2/(pi^2 Mpl^2) (prediction within 10 per cent). r = 1.7e-6 at
  k_min and 1.6e-11 at k_max.
- R8 IN PART. Median over all 3414 shells of the tensor Delta[At] against the medians of the
  scalar Delta[Kt] measured by repro/figs (fig6 json; P1 units): SR ratio 406, 444, 807, 540 at
  N = 1.98, 2.71, 3.44, 5.57 (prediction 100 to 1000 near crossing: held), 39 at N_f = 8.10, but
  2.4e-5 and 5.0 at N = 0.75 and 1.49: there my median runs over all shells, most of them still
  outside the window, while the measured scalar medians are over the injected shells of the
  repro reader; the early ratios compare different shell sets and are not a test. USR: 225, 1.5e3,
  2.5e4, 8.5e5, 3.0e6, 3.4e6 at N = 2.05, 2.80, 3.55, 5.53, 8.01, 10.0 (prediction above 1e6 once
  eps1 has fallen: held from N = 8; 8.5e5 at 5.53). A per-shell comparison needs the per-shell
  scalar spectra of the repro dumps (not done; T9 (d) does it on the run with both sectors).
- Coarse-grained lattice tensor variance at the end: <h_ij h_ij> = 7.74e-11 (SR), 7.41e-11 (USR),
  equal to the unwindowed lattice sum (all shells in); sampling standard deviation of one draw
  5.4 and 5.5 per cent (dominated by the few lowest shells).
- R10 HELD: (H*/(2 pi Mpl))^4 = 5.2e-24 (SR), 4.9e-24 (USR); with a factor 10 for the geometry the
  estimate stays below 2.8e-12 of P_t (prediction below 1e-10). Order-of-magnitude only; not a
  second-order computation.

## Entry 6 (2026-12-01 05:12 PST): close of the session

Delivered: SPEC.md (first complete version deea673bd, values entered from the runs), TESTS.md
(T0-T10, fixed before any implementation), AUDIT.md, ref/ with four registered runs, tensor
mode files in modes/, the post draft in outbox_draft/. No card entry queued (AUDIT.md section 5).
Not done here: pushing (helper rule; core reads `track/E-stoch-inf` through the shared object
store), copying the post into the owner's outbox, the processor analyses of AUDIT.md section 5,
a real second-order computation of the scalar-induced tensor power (R10 is an order of
magnitude), and a per-shell comparison of tensor and scalar Delta[At] (R8 compares medians over
different shell sets at early times). No local run writes into the worktree.
