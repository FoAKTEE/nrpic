# Journal of g3/scope_review (independent review of Track C's G3 scope)

Helper of owner C-sidm, batch 44 (2026-11-29 UTC). I wrote none of the scope, the decks or the
step-1a reader. Package directory: `tracks/C-sidm/g3/scope_review/`. Card time: none.

## 2026-11-29T06:40Z  entry 1: what I have seen, and predictions before my own calculations

Read before writing this: CLAUDE.md; coord/CHARTER.md to "Owners" and sheet 9.6; brief lines
380-393, 747-764, 834-860; decisions 0010, 0016-0019, 0048, 0054, 0055;
`scope/SCOPE_G3.md` (whole, including section 0 of 2026-11-29); `stage/G2/GATE_REVIEW.md`;
HANDOFF.md; JOURNAL.md 2026-11-28T02:10Z to the end; models/README.md (the b = 0.1 table);
`stage/G2/verifier/VERIFIER.md` section 4 (collision count test); collide/SPEC.md:30-60
(Knudsen number); SCOPE.md:25-140; the G3A-60 deck.

Looked at before the predictions, so not blind: in G3A-60 (C-20261128-155317-6cf328f) the status
rows at 0-28 M ("mean radius negative"), the first found rows at 233-237 M and the last at
597-599 M (M_irr 0.5616 at 233 M, 0.5912 at 234 M, 0.8817 at 599 M), the summary's hrms at
233-236 and 597-599 M (3.83e-2 at 233 M, 9.7e-3 at 599 M), the history header and its t = 0 row
(sum m = 1.036236, sum m W = 1.135381, alpha_min 0.62542); the lead's numbers of SCOPE_G3
section 0 and the E_b column of the models README. I have not opened the other three members'
files, nor any history beyond the first row.

Source facts checked for the readers: `hrms` of the summary file is the area mean of H^2
(athenak/src/z4c/fastflow.cpp:1690 `hrms += da*H*H`, :993 `hrms = integrals[ihrms]/area`), so
the residual is sqrt(hrms) M_irr (:1087 `last_res = sqrt(|hrms|)*mass`). The z4c history of the
decks has only constraint norms (columns: time, dt, C, H, M, Z, Mx, My, Mz norms, Theta, volume),
and no source file outside the initial-data code computes an ADM mass during the evolution
(grep for adm mass in athenak/src: only pgen and the id solver).

### R1 own reader of the four step-1a members (status, summary, nrpic history)

Restart rule as in the G2 review: a history row whose time is not later than the last kept row
replaces every kept row from its time on. Alpha_c = column 13 (alpha_probe at the origin),
alpha_min = column 16, m_excised = column 18; 20 M block means of alpha_c - alpha_c(0).
- R1.1 Fates as the lead states them: G3A-60 first found at 233.0 M and found in every one of
  the 367 searches to 599 M; no found search in the other three (600 each); first crossing of
  alpha_min = 0.3 in G3A-60 at 224.8 +- 0.1 M, none in the others; lowest alpha_min of G3A-56
  0.626 +- 0.001 near 187 M. Refuted by any difference beyond these tolerances (then the lead's
  reader or mine is wrong and I find which).
- R1.2 Block means of the three stable members within the lead's ranges to 1e-3 (G3A-C
  [-0.001, +0.011], G3A-52 [-0.009, +0.013], G3A-56 [-0.015, +0.022]).
- R1.3 (new) The unkicked control drifts upward: a straight-line fit of its block means over
  100-600 M has a slope between +1e-5 and +4e-5 per M. Refuted outside.
- R1.4 (new) G3A-56 minus G3A-C (block by block, same seed and mesh) has an interior minimum
  between 120 and 260 M and an interior maximum between 380 and 580 M, both within +-0.02: the
  kicked member's turn-back is a slow oscillation about the control, not a rise of its own.
  Refuted if the difference has no interior maximum before 600 M or leaves +-0.02.
- R1.5 (new) In G3A-60 the rest mass excised by the lapse rule (alpha < 0.1) before the first
  found horizon at 233 M is between 0.2 and 0.6 of sum m; at t_H + 100 above 0.98.
- R1.6 (new) Jitter of the horizon mass: the rms of M_irr about a cubic fit over
  [t_H + 150 M, 599 M] is below 1e-4 (relative). Refuted above 1e-3.
- R1.7 (new) Growth of M_irr at t_H: dM_irr/dt between 0.02 and 0.04 per M over the first two
  searches (not blind: 0.5616 to 0.5912 seen), so f_form read at a search every 1 M carries a
  cadence error of up to 0.03.

### R2 own equilibrium solver for the b = 0.1 family (and b = 1 as a test)

Isotropic static Einstein-Vlasov with f = A (exp((1 - eps/xi)/b) - 1) for eps < xi, xi(r) =
E0 exp(-nu(r)) the local cut-off energy per unit rest mass; TOV integration from xi_c outward to
xi = 1; Z(0) = xi_c / sqrt(1 - 2M/R) - 1; E_b = 1 - M/M0 with M0 the proper integral of the rest
density. Written from these definitions, not from the track's solvers.
- R2.0 Test: for b = 1 the first maximum of E_b lies at y0 = ln xi_c = 0.3340 +- 0.0005
  (2009.08163, the G2 review section 3) and Z(0) at y0 = 0.33403 is 0.5119 +- 0.0005 (models
  README). Refuted otherwise: the solver is wrong and R2.1 is not judged.
- R2.1 For b = 0.1 the first maximum of E_b lies at Z(0) = 0.5404 +- 0.0005 with E_b = 0.035179
  +- 3e-6, R/M = 20.44 +- 0.05, and K = 1/(rho_0c H_c) = 142.6 +- 0.5 there.
- R2.2 E_b(max) - E_b(0.56) = 2.4e-5 +- 0.3e-5 and E_b(max) - E_b(0.60) = 2.1e-4 +- 0.1e-4 (not
  blind: README table). So the stable member 0.56 sits as close to the maximum in E_b as the G2
  bracket members of b = 1 (2.4e-5 and 2.5e-5, GATE_REVIEW section 3).

### R3 collision numbers of the scan, from the R2 equilibria (static estimate, no run)

Rate per unit mass rho_0 sigma_m <v_Mol> with sigma_m = K/Kn_c (collide/SPEC.md:41-58), pair
average of the Moller speed from the local isotropic distribution, coordinate time (times the
lapse); collision products from isotropic CM-frame scattering of pairs drawn with weight v_Mol.
- R3.1 Mass-weighted collisions per particle per M at Kn_c = 1 between 0.01 and 0.1 for the 0.56
  and 0.60 models; so at Kn_c = 10 between 0.3 and 3 collisions per particle by 300 M, i.e.
  Kn = 10 is not a nearly collisionless member over the run [JUDGEMENT on the meaning].
- R3.2 Fraction of collision products with conserved energy above the truncation E0: between
  1e-3 and 3e-2; above 1 (unbound): below 1e-3.
- R3.3 Hence the rest mass that collisions can unbind before t_H + 100 M at Kn_c = 0.3 is below
  1e-2 of M0 in the static estimate: an effect on f_BH of U below 0.01.
- R3.4 Expected collisions in (0, t_H] of a member at N = 1e6 and Kn_c = 1 above 1e6, so the
  one per cent shortfall of G2 (z = -3.34 at N = 1e5, VERIFIER.md:223) gives |z| > 10: C1 as
  written fails by construction if that shortfall persists.
