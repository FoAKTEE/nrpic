# The gauge of the second-order transverse-traceless field: check of core's equation (9.1)

kb/gauge_tt2, batch 59 (2026-12-02); decisions 0065 item 3(d), 0069 item 2(e). Checked text:
`git show origin/core/kick-order2:tracks/core/interfaces/kick_second_order.md`, section 9.
Runs: G = kb-20261202-092018-22535c4, S = kb-20261202-092032-3a4a920 (processors, 1 core, 0
card-hours; outputs in `scratch/kb/<run id>/`). Locators `<arXiv id>:L<lines>` are lines of
the fetched sources under `kb-data/raw/arxiv/<id>/<version>/src/` (read-only; nothing of them is
committed).

## Verdict

1. **Equation (9.1) is right**, term by term, in core's convention (cosmic time t, E' = dE/dt,
   dg_ij = a^2(-2 psi delta + 2 d_i d_j E + h_ij), X = TT[G2_ij/a^2] with G2 the second-order part
   without a factor 1/2, change x -> x + xi with dg1 -> dg1 + L_xi g0, symmetrisation A_(i B_j) =
   (A_i B_j + A_j B_i)/2). [VERIFIED three ways:]
   - Run G: the exact second-order coordinate change of a synchronous metric built from plane
     waves (no Lie-derivative rule used; tensor transformation law expanded to eps^2, exact TT
     projector per mode) gives the TT part of (9.1)'s right-hand side to 1.9e-15 relative at two
     times; every one of the six terms contributes 0.6 to 94 per cent of the total and halving
     one of them (psi-E) fails by 13-18 per cent; three choices of the second-order generator agree
     to 1e-15 (a second-order generator adds no TT part, as section 9 says); the first-order part
     is the Poisson gauge with Psi = psi + H a^2 E', Phi = -(a^2 E')' to 1e-15.
   - Literature, general rule: De Luca, Franciolini, Kehagias, Riotto (1911.09689:L1675-1797,
     X_ij of L1735-1755 [locator corrected from L1737-1754 by the kb lead, 2026-12-02], h-tilde_2ij of L1789; their conventions dg_ij = 2 a^2 C_ij, C_ij =
     -psi delta + E_,ij + h_ij/2 (L1501-1506), h = h1 + h2/2 (L1533)) specialised to the generator
     alpha = B - E' = -E', beta = -E (L842-844) gives TT[X_ij] = 2 x (9.1)'s bracket, i.e.
     exactly (9.1) after their factor 1/2 at second order (hand reduction, journal entry 1).
   - Literature, exponential form: with core's item 1 (TT[gamma2/a^2] = TT[gt2] + TT[c1 gt1]),
     (9.1) becomes, for the unit-determinant conformal metric gt_ij of the code,
         X(Poisson) = TT[(ln gt)_2] + TT[a^2 d_i E' d_j E' + d_i d_k E d_j d_k E]
                      + TT[-2 psi h_ij - E' (a^2 h_ij)' - d_k E d_k h_ij] + TT[h_ik h_kj]/2      (G.1)
     (ln gt the matrix logarithm). Its scalar x scalar part is the gauge-invariant combination of
     Domenech-Sasaki (2012.14016:L254-262, metric L202-210: [ln Upsilon]_ij = h_ij +
     2(d_i d_j - delta Delta/3)E, the code's gt is Upsilon) and of Domenech-Pi-Wang
     (2512.15704:L236-240), with sigma = beta - E' (2012.14016:L239) = -E' at zero shift. Run G
     tests (G.1), including the scalar x tensor and tensor x tensor terms (not in those papers,
     derived here), to 8.9e-16. (G.1) needs fewer terms than (9.1) plus item 1 and is the form
     I recommend for the analysis tool.
   - Code variables: E = (3/4) lap^-2 d_i d_j gt1_ij and E' = -(3/2) lap^-2 d_i d_j At1_ij
     (alpha = 1, beta^i = 0) recover the input fields to 1.3e-15 in run G; psi = chi1/(2 chi_b) +
     lap E/3 and c1 = -chi1/chi_b follow from chi = (det gamma)^(-1/3) (algebra in journal entry 1).
2. **What a run can feed into the published kernel: its spectrum of the curvature perturbation,
   not its TT field** - confirmed. The kernel paper (1804.08577:L126-128) is written in the
   longitudinal (Poisson) gauge with spatial metric (1 - 2 Psi) delta_ij + h_ij/2, so its h_ij is
   2X [VERIFIED]; its source is built from Phi of a radiation (or w = const) era with Gaussian
   P_zeta (L176-201, L209-215). A run that ends during inflation has neither the era nor the
   gauge; its P_zeta(k) at the end, read in a gauge the delta-N map fixes, is the only input
   the kernel accepts. [VERIFIED for the kernel's gauge and inputs; JUDGEMENT for the program]
3. **The synchronous gauge of the runs: its second-order TT field is not the observable, even
   late and sub-horizon, unless its residual gauge freedom is fixed for that purpose.**
   - Observable: the strain measured by geodesic observers exchanging light at second order is
     the Newton-gauge TT field, computable in any gauge as h^N = h + TT[sigma_k sigma_l +
     E_,km E_,ml] (scalar x scalar only) (2512.15704:L109, L236-248, L269); scalar x tensor terms
     are not covered (L291); the GW energy density has a further ambiguity (L294). [VERIFIED]
   - Radiation era: Inomata-Terada (1912.00785:L78, L191-203) and De Luca et al. v3
     (1911.09689:L1416) find the late-time synchronous ("TT") and Newtonian spectra equal. Their
     synchronous-gauge source contains psi and sigma = E' only (1912.00785:L172-181); run G shows
     that their gauge difference L191 is exactly the E'E' term of (9.1) (to 4e-11 ... 1e-7 over
     x = 1e-2 ... 1e4), i.e. the terms with E itself are absent. Domenech-Sasaki state that the
     synchronous source contains terms in E that those works neglected (2012.14016:L247-250,
     L470) and Lu et al. the same (2006.03450:L112-115, L185-186, L609). [VERIFIED]
   - With E kept: E grows like ln(k eta) in the radiation era when the residual gauge is fixed
     on super-horizon scales (Lu et al.: T_beta contains -ln(x/sqrt3), 2006.03450:L611-625; the
     growing ln x ln x mode "is a gauge mode", L633-634); Domenech-Sasaki: the superhorizon-regular
     choice gives a different spectrum, a properly fixed synchronous gauge gives the Newtonian
     one (2012.14016:L456-472), so the synchronous gauge "might not be a suitable gauge"
     (L467-468; Lu et al. L642). Run G: with D1 = 0 (Inomata-Terada's choice, 1912.00785:L317)
     the E terms of (9.1) reach |x Delta I| = 6.1e6 at x = 1e4 (u = v = 1) against a late-time GW
     level of 2.27, growing as 9 x [ln(x/sqrt3) + gamma - 1]^2; with the residual gauge fixed so
     that E decays inside the horizon, all terms of (9.1) fall to 1e-10 by x = 1e4. [VERIFIED
     at the lines and in run G]
   - So: the late-time sub-horizon TT field of a synchronous gauge agrees with the Poisson one
     only after the residual gauge is chosen to make E and E' decay inside the horizon, or after
     (9.1)/(G.1) is applied; a zero-shift run's residual freedom is fixed by its initial slice,
     not by that requirement. [JUDGEMENT from the above]
4. **During inflation nothing in the corpus computes the second-order TT field in the
   synchronous gauge.** The lattice of inflation-era induced waves uses the flat gauge in the
   decoupling limit with a cut-off and no renormalisation (2604.03628:L640-649, L695); the
   general-relativistic treatments it cites (L656) are "Stochastic inflation in general
   relativity", "Stochastic Inflation in Numerical Relativity" and two papers on vacuum tensors
   and Bunch-Davies data in NR (main.bib L772-795, L923-945), i.e. paper A, paper B and their
   companions, none of which computes an induced TT spectrum. Domenech-Sasaki's remark that a dust-era tensor "can be gauged away" in the same
   sense as super-horizon zeta during inflation (2012.14016:L339-343) is an analogy, not a
   result for inflation. The size of the E terms in a run during inflation is therefore not
   known from the literature; it is measurable from a dump (E, E', psi, h by the Fourier solves
   of section 9) and should be measured before any second-order TT statement. [VERIFIED for the
   corpus at the lines; "nothing" bounded by the corpus and the bibliographies read here; JUDGEMENT
   for the recommendation]

Additional findings:
- The printed synchronous transfer function T_sigma of Inomata-Terada (1912.00785:L179) lacks a
  factor x in its first term: (-3 sqrt3 + 9 sin(x/sqrt3))/x^2 fails their own equation L307 and
  the quadrature of L314 (relative error 1.4e5 at small x, run G C1); (-3 sqrt3 x + 9
  sin(x/sqrt3))/x^2 satisfies both (4.8e-14) and is the one their L191 implies. A typo with no
  effect on their results. [VERIFIED in run G; JUDGEMENT that it is typographical]
- The "TT gauge" of De Luca et al. and Inomata-Terada is phi = B = 0 (1911.09689:L628-636;
  1912.00785:L300): the code's gauge (geodesic slicing, zero shift) is the same gauge; the
  difference from their numbers is the E terms they dropped and the residual-gauge choice.

## What core's section 9 can now say (proposals for core; nothing here edits core's text)

- Replace "[TO VERIFY] against arXiv:1912.00785 and the second-order gauge literature" by:
  verified against 1911.09689 (L1735-1797 with L842-844; L1735 corrected by the kb lead, 2026-12-02), 2012.14016 (L254-262) and 2512.15704
  (L236-240) and by an exact coordinate change (kb run kb-20261202-092018-22535c4).
- Replace "the kernel is for the Poisson-gauge tensor (its h_ij is twice X) [TO VERIFY at the
  source]" by [VERIFIED, 1804.08577:L126-128].
- "[BACKGROUND, TO VERIFY: the literature disagrees on the synchronous gauge]" can read: the
  literature agrees once the E terms are kept: they grow in the radiation era for the
  superhorizon-regular residual gauge and are a gauge artefact; the observable is the
  Newton-gauge TT field (2512.15704). The papers that reported agreement without them
  (1912.00785, 1911.09689) dropped the E terms.
- For the analysis tool: (G.1) on ln(gt) needs E, E', psi and h of the same dump; tested on
  plane waves in run G. The tool itself (Fourier solves on a dump, kept outside the source
  tree) is not written here.

## Not done

- No dump of a run was transformed (no tool on mesh data; run G works on exact plane waves).
- The size of the E terms during inflation in Track E's decks is not estimated.
- Scalar x tensor terms are checked against the general rule (1911.09689) and the exact
  coordinate change, not against a published induced-wave calculation (none in the corpus).
- Matarrese-Mollerach-Bruni (astro-ph/9707278) and Tomikawa-Kobayashi (1910.01880) not read
  here (the first is in the store, the second not fetched).
