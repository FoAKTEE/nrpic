# kick2/family_check: journal (predictions before runs, outcomes after, failed ones included)

Helper of E-stoch-inf, batch 65, 2026-12-02. Decision 0075 item 1(b): second-agent check of the selection
argument for the family of consistent kicks (core's `kick_second_order.md` section 8.8, equations 8.4 and 8.5,
and the leading-order predictor `kf_predict.py`). Processors only, 0 card-hours.

## Entry 0 (2026-12-02 08:25 PST): what was read, in which order

Read before writing DERIVATION.md:
- CLAUDE.md, coord/CHARTER.md to "Owners", decisions 0010 and 0075 (0075 states core's claim in one paragraph:
  "the long-wavelength system both papers start from slaves K to the field and its momentum, allows no kick of the
  conformal factor, and fixes that function up to the slicing on which the first-order kick is simultaneous").
- `origin/core/kick-family:tracks/core/interfaces/kick_second_order.md` lines 1-24 (header) and sections 1 to 3
  (lines 102-209): the first-order kick as the code applies it (sPi, sK, sA_ij) and the rate J_H of the
  Hamiltonian constraint (3.3). Sections 0 and 8 NOT read.
- Paper sources through `scripts/read_lines.py` (python3 -I): P1 = arXiv:2512.14649 `PRD_v2.tex` lines 80-140
  (SIeq at 103-111, noise at 112-128); P0 = arXiv:2401.08530 `Stochastic_Inflation.tex` lines 680-760 (SImine at
  704-713, the first-order identification at 714-732).
- Disclosure: while locating the member runs I read `scratch/core/exe/core_kick-family/READY` section 1, which
  gives each member's formula in one line (k: f = 0; pi: f = J_H/(16 pi Pi); flow: a shift along the cell's own
  Friedmann flow; time: f = d/dt[sPi dt_N], dt_N = dN/(alpha H)) and the one-sentence claim. I had worked out the
  e-fold term as d/dtau(dtau sPi) with dtau = dN/H before opening READY, but the derivation below was written after
  it, so its agreement with the "time" formula is not independent of having seen that line. Section 8.8 itself
  stays closed until DERIVATION.md is committed.
- Track E's own `kick2/dn_pairs/README.md` (members off and k, seeds 0-7, run E-20261202-124925-ab2a243) and core's
  reading table `scratch/core/core-20261202-154003-54cead8/kf_dn_table.json` (per-seed Delta a_zeta of k, pi,
  flow, time).

## Entry 1 (2026-12-02 08:40 PST): prediction for the seed-2 members of flow and time (task item 5)

Run: 4 members, `inputs/seed2.list` (flow and time, s = +1 and -1, rng_seed 20262002, the deck
`kick2/dn_pairs/inputs/usr_prod_k2.athinput`, identical to core's `kick_family/inputs/usr_prod_k2.athinput`
(diff empty), overrides identical to core's `dn_a.list` but for the seed), executable
`scratch/core/exe/core_kick-family/athena_cpu` (sha256 9c39109e..., equal to its SHA256SUMS). The option-absent
and k members of seed 2 exist in E-20261202-124925-ab2a243 (fp002/fm002, op002/om002).

Values so far (core's reading -154003-54cead8, Delta a_zeta = member - absent at N* + 10):
- flow: seed 0 -6.355e-5, seed 1 -6.578e-5; ratio to pi of the same seed -0.513, -0.521.
- time: seed 0 +3.332e-6, seed 1 +3.277e-6; time - k: +2.450e-6, +2.417e-6.
- pi seed 2: +1.2989e-4; k seed 2: +8.799e-7.

Predictions for seed 2 (read with my own reader, item 4):
- P1a: Delta a_zeta(flow, seed 2) = -0.517 x pi(seed 2) = -6.7e-5, inside [-6.9e-5, -6.5e-5]
  (ratio to pi in [-0.53, -0.50]). Refuted if outside.
- P1b: Delta a_zeta(time, seed 2) - Delta a_zeta(k, seed 2) in [+2.33e-6, +2.53e-6] (mean of seeds 0-1 +- 4 of
  their half-difference); Delta a_zeta(time, seed 2) in [+3.21e-6, +3.41e-6]. Refuted if outside.
- P1c: the odd (first-order) parts of zeta, phi, chi equal those of the absent member to < 1e-7 relative
  (third-order effects only). Refuted above 1e-7.
- P1d: every run ends at t = 10.4375 with exit 0 in 550-650 s on one core; no non-finite stop (flow needs V' != 0:
  seeds 0-1 ran).

## Entry 2 (2026-12-02 08:45 PST): predictions for the initial-slice test and the dense-dump pair (items 3, 4)

Read after DERIVATION.md was committed (cf95490a8): core's section 8.8, `kf_predict.py` docstring and journal
entries 3b and 6 of `JOURNAL-kick-family.md`. Core's leading-order model leaves out "the part of the modes that the
initial slice already holds (W(0) > 0 for the lowest shells)"; its first-order variance of zeta is 1.585e-3 against
the measured 4.413e-3 (core journal entry 3b); its Delta a_zeta: pi +2.95e-4, flow -1.01e-4, time +2.34e-6 (each
against "no second-order kick of Pi", i.e. member k), measured with the standard slice +1.276e-4, -6.47e-5,
+2.43e-6 (time minus k).

Test (h), a run in which the initial-slice explanation can fail: the same deck, seed 0, both signs, with a
homogeneous initial slice (`problem/id = flrw`), so that the first-order field is made by the kicks alone, which is
what the model contains (W(t) - W(0) of every mode; nothing at t = 0). Members absent, k, pi, flow, time (10 runs,
`inputs/test2.list`, group h). Smoke test of the override: `scratch/E-stoch-inf/tmp/fc_smoke` (t = 0.05, exit 0,
"initial data, id = flrw"; not registered, a start-up check only).

If the initial slice is the cause, the model must hold for (h):
- P2a: first-order variance of zeta (pair, odd part) at N_f in [1.27e-3, 1.90e-3] (model 1.585e-3 +- 20 %).
- P2b: Delta a_zeta(pi) - Delta a_zeta(k) in [+2.2e-4, +3.7e-4] (model +-25 %).
- P2c: Delta a_zeta(flow) - Delta a_zeta(k) in [-1.27e-4, -0.76e-4].
- P2d: Delta a_zeta(time) - Delta a_zeta(k) in [+1.75e-6, +2.9e-6].
The initial-slice explanation is REFUTED for pi (flow) if P2a holds and P2b (P2c) fails; if P2a fails the test is
not clean (the model's first order is then wrong too) and nothing is concluded about the factor.
My own expectation, written before the runs [JUDGEMENT]: the factor is set mainly by the gradient terms that the
model drops when it propagates the second-order kick (f has wave numbers up to 2 k_max, kicked at k = aH), not by
the slice; I expect P2a to hold and P2b to fail with Delta a_zeta(pi) - k in [+1.0e-4, +2.2e-4]. The shear term of
J_H that the model also drops is of relative size about eps1/2 ~ 0.5 per cent of pi's f (estimate in CHECK.md)
and cannot make a factor 2.

Run (d): option absent, seed 0, both signs, standard slice, dumps every 0.261 to t = 5.22 (21 dumps), for the
sizes of D6 (gradient terms) and of the terms of (3.3) and (3.5):
- P3a: rms(chi_b lap(delta phi)) / rms(K_b delta Pi) (the Laplacian against the friction term of the field
  equation, first-order odd parts) above 0.1 at t <= 2 (sigma = 1: modes kicked at k = aH) and smaller by at least
  10 at t = 5.2 than at t = 1. Refuted if below 0.1 at all t <= 2, or if it does not fall by 10.
- P3b: rms(delta R) / rms(16 pi Pi_b delta Pi) (3-curvature against the matter term of the first-order Hamiltonian
  constraint) above 0.1 at t <= 2. Refuted if below 0.1 throughout.
- P3c: rms(delta K/K_b) / rms(delta Pi/Pi_b) within a factor 2 of eps1/3 at every dump (Friedmann with the phi
  term small). Refuted if outside at any dump with t >= 0.5.
- P3d: the extra term of the carrier pi = dphi/dN, rms[delta H/H + delta eps1/(3 - eps1)], is between 0.3 eps1 and
  3 eps1 times rms(delta Pi/Pi) at every dump.

## Entry 3 (2026-12-02 08:55 PST): prediction for a level-2 ablation pair (item 3: assumption A3)

Found while checking core's assumptions at their locators: P1 prints three levels of "stochastic backreaction",
the coefficients of the mode equation of R from the Friedmann background (0), its box means (1) or the local fields
(2) (PRD_v2.tex 783-788); P1's runs use it ("stochastic backreaction is switched on", 520; level 2, 487); and P1
says the corrections "would be of second order in perturbation theory and so do not matter if the leading behavior
is of interest but would be important for e.g. non-gaussianity" (790). Level 2 changes I_R at second order through
the local coefficients, so it adds to every first-order kick the increment (sPi, sK, sA) dI_R/I_R: a second-order
completion inside the constraint surface (K slaved), not of the slicing form (no term dtau d_t sPi). Core's (L3)/(A3)
exclude it; Track E measured level 2 minus level 0 at 128^3 (band to |n| = 32, G3 deck): skewness of zeta
+1.81e-4 +- 0.017e-4 on 1.97e-2, i.e. +0.92 per cent (E-20261201-134431-f4001b0, `level2/level2.json`), but there
the reference was level 0 on shells (mode equation and coefficients changed together).

Run (L): seed 0, both signs, option absent, the dn deck at 32^3, level 0 and level 2 both on the mesh mode
equation with `noise_background_eq = evolved` (core's clean ablation, `coord/INTERFACES/noise_level2.md` section 2),
`inputs/level2.list`, 4 runs.
- P4a: the first-order (odd) zeta of L2 equals that of L0m to < 1e-6 relative (backreaction is second order).
  Refuted above 1e-6.
- P4b: |Delta a_zeta(L2 - L0m)| / a_zeta above 3.6e-4 (the {k, time} separation of 0075), my expectation between
  1e-3 and 5e-2 [JUDGEMENT: local Z carries 2 dPi/Pi, the same order as member pi's f]. Refuted below 3.6e-4.
- P4c: L0m against the shells reference (absent pair of E-20261202-124925-ab2a243): first-order zeta differs at
  the 1e-3 level (stencil k^2 of the mesh mode equation against the continuum k^2 of the shells); reported only.
- Failed run, on record: E-20261202-170151-9b435a1 (the four level-2 members) stopped at start-up, exit 1 in 4 ms:
  "Parameter 'noise_mode_eq' in block 'scalar_field' on command line not found" (a fresh start refuses a key the
  deck does not hold). Fix: `inputs/usr_prod_l2.athinput`, the G3 deck with the two keys at their defaults (diff:
  three comment lines and two keys); start-up smoke test of level 2 with it, t = 0.02, exit 0, "R and Pi_R on the
  mesh (local coefficients, level 2)" (`scratch/E-stoch-inf/tmp/fc_smoke`, not registered). Predictions P4 unchanged.

## Entry 4 (2026-12-02 09:12 PST): outcomes of P1 (seed 2), P2 (test h) and P3 (dense pair)

Reading E-20261202-170244-db7c776 (`scripts/fc_read.sh`, 2 cores; level 2 not yet included). Figures
`fig_members.png`, `fig_terms.png` of that run looked at (panel (c) of fig_terms had a zero plotted on a log axis at
t = 0, the initial slice has At_ij = 0: masked in the script for the final reading).

Own reader against core's reading, standard slice: every value of core's table reproduced to the printed digits
(k s0 +8.8142e-7, pi s0 +1.2390e-4, flow s0 -6.3551e-5, time s0 +3.3317e-6; seeds 1-3 likewise).

- P1a HELD: flow seed 2 = -6.6753e-5, ratio to pi seed 2 (+1.2989e-4) -0.514.
- P1b FAILED: time seed 2 = +3.4421e-6 (band [3.21, 3.41]e-6), time - k = +2.5622e-6 (band [2.33, 2.53]e-6): outside
  by 1 per cent. My band from two seeds was too narrow; over three seeds time - k = +2.4766e-6 +- 0.044e-6 (s.e.;
  sd 3.1 per cent), flow = -6.536e-5 +- 0.095e-5.
- P1c HELD: odd parts against absent 2.98e-8 (flow), 1.65e-8 (time).
- P1d HELD: 596-604 s, exit 0, no stop.
- P2a FAILED: first-order variance with the homogeneous slice 4.4706e-3, against the model's 1.585e-3 (x 2.82) and
  the standard slice's 4.4793e-3 (seed 0): removing the initial slice changes the first-order variance by -0.19 %.
- P2b FAILED (pi - k = +1.1712e-4 against [2.2, 3.7]e-4; my own expectation [1.0, 2.2]e-4 held); P2c FAILED (flow - k
  = -6.156e-5 against [-1.27, -0.76]e-4); P2d HELD (time - k = +2.112e-6). Model over measured with the homogeneous
  slice: 2.52 (pi), 1.64 (flow), 1.11 (time); with the standard slice (seed 0): 2.40, 1.57, 0.95.
  By the rule written before the run, P2a failing means the test does not decide what the factor is. What the run
  does show, by comparison with the standard-slice run of the same seed (not with the model): removing the initial
  slice moves the first-order variance by 0.2 per cent and Delta a by -4.8 % (pi - k), -4.5 % (flow - k), -14 %
  (time - k). Core's named cause, "the model leaves out what the initial slice already holds", therefore explains
  neither the model's variance deficit (x 2.8) nor the factor 2.4 on pi: REFUTED as the explanation. The cause is in
  the model's first order (its variance is 2.8 times low with or without the slice) [JUDGEMENT: gradients at
  sigma = 1, item P3].
- P3a FAILED as written: Laplacian/friction 0.114-0.160 for 0.3 <= t <= 2.1 (first clause held), but the fall from
  t = 1.08 (0.1167) to t = 5.22 (0.0118) is a factor 9.9, not 10 (minimum 2.1e-3 at t = 3.44, then it rises as Pi
  falls).
- P3b HELD: dR/(16 pi Pi dPi) = 0.95 (t = 0), 0.90, 0.48, 0.23, 0.13, 0.11, 0.14, 0.16 for t <= 1.87.
- P3c FAILED: (dK/K)/(dPi/Pi) is 3.0-3.9 times eps1/3 for 0.3 <= t <= 2.1 (the phi and curvature terms are not
  small), and far above after t = 3.9 (eps1 -> 1e-8).
- P3d FAILED as written: m_P1/(eps1 dPi/Pi) in [0.46, 1.9] for t <= 3.93 (held there), 3.6 to 176 for t >= 4.22,
  after the band's kicks, where eps1 falls to 1e-8 and the dH/H part does not scale with eps1.
Sizes for CHECK.md: rms m_P1 / rms m_pi = 0.017-0.038 for 0.3 <= t <= 2.1 (correlation -0.42 to -0.90), 0.022 and
0.008 at t = 2.36, 2.65 (correlation -0.996, -0.998); shear share of pi's f 0.007-0.010 during the kicks; rms dN
3.64e-7 at t = 0 (the slice's Psi), 1.1e-7 at t = 1.5, 3.0e-7 from t = 2.9 on.

## Entry 5 (2026-12-02 09:18 PST): outcome of P4 (level 2) and the final reading

Runs: E-20261202-170230-822b879 (the four level-2 ablation members, 552-566 s each, exit 0), reading
E-20261202-171218-f498ab7 (all groups; figures `fig/fig_members.png`, `fig/fig_terms.png` copied and looked at: in
panel (c) of fig_members the level-2 bar stands between flow - k and time - k on the log axis, an order above
time - k; panel (c) of fig_terms now starts at t = 0.29). Standard-slice and h numbers identical to entry 4.

- P4a HELD: first-order zeta of L2 against L0m differs by 6.6e-8 relative.
- P4b HELD: Delta a_zeta(L2 - L0m) = +2.994e-5 = +4.43e-3 of a_zeta (6.758e-3): 12 times the {k, time} separation
  (3.67e-4 of a_zeta over three seeds), 0.24 of pi - k (seed 0); one seed only (members' seed scatter 2-3 per cent).
- P4c (reported): L0m against the shells reference: first-order zeta differs by 1.19e-2 relative, ten times my 1e-3
  expectation (the mesh mode equation with the stencil k^2 against the shells' continuum k^2).

## Entry 6 (2026-12-02 09:25 PST): close of the package

Deliverables: DERIVATION.md (cf95490a8, before 8.8), CHECK.md (verdicts, assumptions, gradients, level 2, carrier,
numbers, predictor test, sentence for a note, requests), README.md, scripts/, fig/ (looked at). Failed predictions on
record: P1b (time's seed band too narrow), P2a-P2c (the model's first order is 2.8 times low with or without the
initial slice), P3a (factor 9.9 instead of 10), P3c, P3d (late times), P4c (expectation 1e-3, measured 1.2e-2), and the
first level-2 run (start-up failure). Not done: the members with carrier dphi/dN and with local kick factors (not built:
estimates only); no rerun or reimplementation of core's kf_predict.py (its JSON and docstring only); claim 18 of 8.8
(change made while the band enters; Delta a_R = -Delta a_zeta) not read. No process of this package is running.
