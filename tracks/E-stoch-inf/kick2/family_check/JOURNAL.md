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
