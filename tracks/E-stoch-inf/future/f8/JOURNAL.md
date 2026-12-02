# Journal of package future/f8 (F8: a regime in which quantum diffusion dominates, that a box can hold)

Helper of Track E, batch 59 (2026-12-02). Predictions are written before each test runs;
outcomes are appended below them and never edited away. Labels as in the brief: [VERIFIED],
[BACKGROUND], [JUDGEMENT], [TO VERIFY]. Locators: `<arXiv id>v<k>:<file>:L<lines>` of the
fetched sources under `kb-data/raw/arxiv/` (read-only, nothing committed).
Paper P17 = 1707.00537v3 `PBH.tex` (Pattison, Vennin, Assadullahi, Wands: flat quantum well);
paper P21 = 2101.05741v3 `USRStochastic.tex` (the same group: the USR well with velocity).

## Entry 1 (2026-12-02 01:15 PST): set-up, what was read, predictions of the design calculation

Read: CLAUDE.md, CHARTER to "Owners", decisions 0010, 0058, 0065, 0066, 0069, 0071; PLAN.md F8 and
sections 6-7 (A-B3); the review's B3 (`future/plan_review/REVIEW.md` L78-93); kb survey F5 and F8
(`git show origin/kb/main:tracks/kb/future_work/SURVEY.md` L171-285); brief L445-465, L834-860;
P17 L100-108, L440-470, L540-580, L625-660, L775-790; P21 L195-378, L500-530, L630-650;
`coord/INTERFACES/scalar_field.md` (table potential: rows "phi V dV/dphi", cubic Hermite, tangent
beyond the ends), `scalar_field_2.md` sections 1-2 (initial slice; delta phi = (Pi_b/H)(A - Psi)),
`multi_field.md` section 6 (`dump_vars`); `python/nrpic/sf_inflation.py`.

What the sources fix [VERIFIED at the locators]:
- Flat well, white noise H/(2 pi), absorbing at x = 0, reflecting at x = 1, x = (phi - phi_end)/Dphi:
  mu^2 = Dphi^2/(v0 Mpl^2), v = V/(24 pi^2 Mpl^4) (P17 L462, L162-164), i.e. mu = 2 sqrt2 pi Dphi/H
  (P21 L234-237); P(N; x) = (2 pi/mu^2) sum_n (n + 1/2) sin[(n + 1/2) pi x] exp[-pi^2 (n + 1/2)^2 N/mu^2]
  (P17 L552-555; P21 L507-511); <N> = mu^2 x (1 - x/2) (P17 L640; P21 L500); <dN^2> = (2 + x(x - 2))
  mu^2 <N>/3 (P21 L504); tail rate pi^2/(4 mu^2) independent of x (P17 L574-577) and of the entry
  velocity y_in (P21 L521, L641); P_zeta = (2 mu^2/3)(1 - x)^2 in the well (P17 L645-647).
- USR well with velocity: dx/dN = -3y + (sqrt2/mu) xi, dy/dN = -3y, y = pi/pi_crit, pi_crit = -3 Dphi
  (P21 L219-232); drift-dominated P_zeta = 2/(9 mu^2 (y - x)^2), valid for mu y >> 1 (P21 L372-376).
- Ratio of the quantum kick per e-fold to the classical drift per e-fold is sqrt(P_zeta) in slow
  roll (P17 L106-108).

Predictions of the design calculation (script `scripts/design_numbers.py`, to be registered):
- D1. In slow roll the noise-to-drift ratio per e-fold is sqrt(P_zeta) exactly (P17 L106); in USR the
  coasting phase that stops a distance Dphi_rem before the exit has P_zeta = 2/(9 mu_rem^2) whatever
  the entry slow-roll parameter, and the diffusion phase that follows has P_zeta up to (2/3) mu_rem^2.
  Prediction: min over mu_rem of max[2/(9 mu_rem^2), (2/3) mu_rem^2] = 2/(3 sqrt3) = 0.385 at
  mu_rem^2 = 1/sqrt3; so every scenario that reaches diffusion domination from classical motion
  inside the box carries modes with P_zeta >= 0.38. Refuted if the scan finds an entry + well with all
  modes of the box below 0.38.
- D2. On constant-time slices a diffusion-dominated phase has a density contrast bounded by about
  (H/(2 pi Mpl))^2 = 2.5e-12 (drift per e-fold V'/(3H^2) <= H/(2 pi) gives V' dphi/V <= H^2/(4 pi^2)):
  the metric of the box stays perturbative although zeta = dN is of order 0.1-1. After the exit, on a
  slope with eps_after, delta rho/rho ~ 2 eps_after zeta. Refuted (as a design statement) by the 32^3
  run if the box rms of (K - <K>)/<K> exceeds 1e-6 at any dump (prediction below 1e-8 with the deck's
  slope beta = 1e-4, eps_after = 5e-9).
- D3. Entry from slow roll into a mu = 1 well: critical eps_in = 5.7e-12 (y = 1), P_zeta(entry) = 0.22
  (the review's LR49-4 numbers); the coasting distance over the well is 4.2e4, 419, 13 for eps_in =
  1e-2, 1e-6, 1e-9 (same). The coasting phase of candidate (c) lasts (1/3) ln[sqrt(2 eps_in)/(3 Dphi_rem)]
  e-folds: 3.55 at eps_in = 1e-2 (does not fit with a diffusion phase into 3.47 or 4.16 e-folds of
  modes), 0.86 at eps_in = 1e-9.
- D4. Survival of the first passage at the end of the box's noise interval, flat well from x = 1:
  S(DN) ~ (4/pi) exp(-pi^2 DN/(4 mu^2)). For S < 1e-3 at the end of the noise: mu^2 < 0.72 (32^3, DN =
  ln 8), 1.20 (128^3, ln 32), 1.43 (256^3, ln 64). So mu of about 1 fits 128^3 and 256^3.
