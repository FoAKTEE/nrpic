# Line locators for Track E's f12 request 6 (kb, batch 67)

Request: `track/E-stoch-inf:tracks/E-stoch-inf/future/f12/README.md` L172-175 (and its [TO VERIFY] marks at L117-124).
Fetched this session, one call each, no refusal: astro-ph/0504045 (v4), astro-ph/0603799 (v3), astro-ph/0511041 (v4);
ingested in run kb-20261202-181708-9e6173d. Sources read as text: `kb-data/raw/arxiv/astro-ph_<id>/<v>/src/`.
Claims 1023-1026 (run of `plans/plan_claims.json`, JOURNAL b67-4/5). Labels as CLAUDE.md.

## 1. The delta-N f_NL formula (Lyth and Rodriguez, astro-ph/0504045v4, main.tex)

- Definition: B_zeta = -(6/5) f_NL (P_zeta(k) P_zeta(k') + cyclic) (L445-450); it coincides with the WMAP definition
  through Phi = -(5/3) zeta in matter domination (L452-457). [VERIFIED]
- Formula: -(3/5) f_NL = sum_ij N_i N_j N_ij / (2 [sum_i N_i^2]^2) + ln(kL) (P_zeta/2) sum_ijk N_ij N_jk N_ki / [sum_i N_i^2]^3
  (L469-475); one field: -(3/5) f_NL = N_ii/(2 N_i^2), and zeta = zeta_g - (3/5) f_NL zeta_g^2 (L496-503). [VERIFIED]
- **Sign**: in this convention the leading term reads -(6/5) f_NL = N_I N_J N_IJ/(N_K N_K)^2. Your README (L119) writes
  (6/5) f_NL = N_I N_J N_IJ/(N_K N_K)^2: that is the opposite sign convention (zeta = zeta_g + (3/5) f_NL zeta_g^2).
  Either is fine, but the README must name it; a number compared with Lyth-Rodriguez or Vernizzi-Wands flips sign.
  [JUDGEMENT on the convention, VERIFIED at the lines]
- The second term carries ln(kL) P_zeta; "the logarithm can be taken to be of order 1" (L476-485), so it is of
  order P_zeta relative to the first. [VERIFIED; the size statement JUDGEMENT]

## 2. f_NL of sums of quadratic potentials (Vernizzi and Wands, astro-ph/0603799v3, vw06b.tex)

- Same sign convention: -(6/5) f_NL defined from the bispectrum (L428-433); general two-field result (L536-542).
- Double quadratic, V = m_phi^2 phi^2/2 + m_chi^2 chi^2/2 (L1300-1306), after both fields have settled:
  -(6/5) f_NL = [2 + f(k1,k2,k3)]/(2 N(t_e, t_*)), N the e-folds from Hubble exit (L1376-1388); "double inflation
  cannot produce large non-Gaussianity" (L1393-1396). So f_NL = O(1/N) at the end, with the minus sign. [VERIFIED]
- Numerical case: "the specific case considered by Rigopoulos et al. [astro-ph/0511041]: mass ratio R = 1/9 and
  initial condition phi = chi = 13 Mpl", Hubble exit 60 e-folds before epsilon = 1, (phi_*, chi_*) = (8.2, 12.9)
  (L1508-1514; R = m_chi/m_phi, L1347-1351). -f_NL^(4) grows sharply in 0.55 < H/m_phi < 0.8 (heavy field leaving
  slow roll) and then decreases (L1557-1561); at the end -(6/5) f_NL^(4) = 0.008, -(6/5) f_NL^(3) = 0.008, total
  -(6/5) f_NL = 0.016 ~ 1/60 (L1565-1571). The transient's peak value is in the figure only (fig6_f.eps, L1493-1503)
  [TO VERIFY from the figure]. [VERIFIED otherwise]

## 3. The bispectrum of the double-quadratic turn (Rigopoulos, Shellard and van Tent, astro-ph/0511041v4)

- Model: V = m1^2 phi1^2/2 + m2^2 phi2^2/2, m1 = 1e-5 kappa^-1, phi1 = phi2 = 13 kappa^-1, about 85 e-folds (L830-842).
- **Mass ratio: 12, not 9.** The figure and text are for m2/m1 = 12 (caption L846-852, text L868). Mass ratio 9 is
  the case of their earlier astro-ph/0506704 (bibitem `mf`, L979-980), whose leading-order slow-roll estimate
  "overestimates the non-Gaussianity substantially, although it does provide a fair estimate for the maximum value
  reached during inflation" (footnote L878-883). [VERIFIED]
- Their tilde f_NL = <zeta zeta zeta>/{[P(k1)P(k2) + perms]/3} (L855-863), no factor 6/5 and no sign convention of
  WMAP; "a large tilde f_NL is produced initially but ... is completely erased by the time eta_perp has its first
  zero" (L875-879); equal and squeezed configurations differ by less than a factor 2 (L889-895). [VERIFIED]
- Discussion: tilde f_NL "of order unity" during the turn (L924-928); this needs mass ratios "larger than about 10"
  (L932-935). The peak value is in the figure only (fNL12mom.eps) [TO VERIFY from the figure]. [VERIFIED otherwise]
- Discrepancy (claim 1026): Vernizzi-Wands attribute R = 1/9 to astro-ph/0511041 (their L1508-1511), while its v4
  shows 12 and names 9 for astro-ph/0506704. Which version Vernizzi-Wands read is not stated; v1-v3 not fetched.
  [VERIFIED as a difference between the texts]

## 4. What this means for f12 (Track E's m2/m1 = 9 turn) [JUDGEMENT]

- The published end-of-inflation number for the 9 (or 1/9) case is Vernizzi-Wands' -(6/5) f_NL = 0.016 with 60
  e-folds from exit (sign: f_NL negative in the Lyth-Rodriguez convention, positive in yours); RSvT v4 gives no
  number for ratio 9, only the statement that the slow-roll estimate of 0506704 for 9 is fair at the maximum.
- astro-ph/0506704 is not in the store: fetch it (one call) if the transient maximum for ratio 9 is to be cited.
