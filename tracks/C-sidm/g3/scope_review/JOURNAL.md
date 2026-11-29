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

## 2026-11-29T06:50Z  entry 2: outcomes of R1-R3

Runs: C-20261129-064128-7adb325 FAILED (my self-test expected the crossing in replaced rows;
the reader was right, the expectation wrong), C-20261129-064147-ea7fd87 FAILED (numbers written,
then the figure import failed; its mean-expansion column also used the wrong normalisation:
column 10 of the status file is the surface integral of H, fastflow.cpp:994, not its mean),
C-20261129-064237-835af04 completed (R1; inputs checked by sha256 in the manifest);
C-20261129-064444-2cc77e7 completed (R2, R3). Both figures looked at (fig_sr_read.png,
fig_sr_equil.png in the run directories).

R1 (C-20261129-064237-835af04):
- R1.1 HOLDS: G3A-60 first found at 233.0 M, 367 of 367 searches found from there to 599 M;
  0 of 600 found in G3A-C, G3A-52, G3A-56 (all "mean radius negative"); marker crossing of
  G3A-60 224.79 M; lowest alpha_min of G3A-56 0.6259 at 187.25 M. Mass column equals the area
  mass to 3.5e-7.
- R1.2 HOLDS: block means G3A-C [-0.00089, +0.01090], G3A-52 [-0.00910, +0.01298], G3A-56
  [-0.01495, +0.02227].
- R1.3 REFUTED: the unkicked control does not drift upward. Its block means rise to +0.0109 at
  250 M and fall back to -0.0009 at 490 M (an oscillation of the unkicked model); the slope of a
  line over 100-600 M is -2.3e-5 per M. So "every stable member drifts up" (my reading before the
  run) is wrong; the 0.56 member's rise to +0.022 is its own swing.
- R1.4 SPLIT: G3A-56 minus G3A-C has its interior minimum at 210 M and its interior maximum at
  550 M (both in the predicted windows), but its range is [-0.0243, +0.0225], beyond +-0.02.
  The minimum of the kicked member itself is at 190 M, its zero crossing near 370 M, its maximum
  at 550 M: a quarter, half and three quarters of a period of about 750 M. G3A-52: minimum 110 M,
  zero near 195 M, maximum 310 M, minimum 550 M: period about 420-440 M.
- R1.5 REFUTED (narrowly): excised rest mass at t_H = 233 M is 0.184 of sum m (predicted
  0.2-0.6); the first excision at 232.5 M; 0.9735 at t_H + 50, 0.99807 at t_H + 100 (> 0.98
  holds), 0.999994 at 600 M. So the horizon found at 233 M (M_irr 0.562) encloses mostly matter
  that is not yet excised.
- R1.6 HOLDS: jitter of M_irr about a cubic over [383, 599] M is 9.5e-6 relative; search to
  search 3.2e-6. The finder's mass is reproducible to 1e-5 from search to search, while it sits
  11.4 per cent below M_ADM: the deficit is systematic, not noise.
- R1.7 HOLDS: dM_irr/dt at t_H is 0.0295 per M.
- Residual sqrt(<H^2>) M_irr: 0.110 at t_H, 0.050 at about 240 M (lowest), then rising
  monotonically to 0.087 at 599 M; median 0.083. Mean expansion integral/(16 pi M_irr) at most
  1.25e-4 in magnitude (the lead's number). The rise of the residual after 250 M accompanies the
  fall of M_irr after 345 M (figure, bottom row).

R2 (C-20261129-064444-2cc77e7):
- R2.0 HOLDS: b = 1 maximum at y0 = 0.334032, Z(0) = 0.511911, E_b = 0.0355886, R/M = 13.630,
  K = 168.9 (the track's K = 168.9, collide/SPEC.md:50); Z(0) at y0 = 0.33403 is 0.511907.
- R2.1 HOLDS: b = 0.1 maximum at Z(0) = 0.540413 (w0 = 3.16524), E_b = 0.0351789,
  R/M = 20.4397, alpha_c = 0.64918, K = 142.60, H_c = 1.114 M.
- R2.2 HOLDS: E_b(max) - E_b = 2.71e-5 (0.52), 2.38e-5 (0.56), 9.49e-5 (0.58), 2.10e-4 (0.60),
  5.05e-4 (0.6348). The stable kicked member 0.56 is as close to the maximum in E_b as the
  stable member 0.52 on the other side and as the G2 bracket members of b = 1.

R3 (C-20261129-064444-2cc77e7; static equilibrium, sigma_m = 142.60/Kn_c for all members):
- R3.1 HOLDS: mass-weighted collisions per particle per M at Kn_c = 1: 0.074 (0.5404), 0.079
  (0.56), 0.090 (0.60); at the centre 0.36, 0.39, 0.45 per M (coordinate time); t_dyn at the
  centre 1/sqrt(4 pi rho_0c) = 3.2-3.6 M. At Kn_c = 10 a particle collides 2.1 times on average
  by 233 M (0.60) and 4.7 times by 600 M (0.56); a central particle about 25 times by 600 M.
- R3.2 SPLIT: products above E0: 0.017-0.020 at the centre, 0.025 mass-weighted (holds); above
  1 (unbound): 0.006 at the centre (REFUTED, predicted below 1e-3), none beyond r = 9 M.
- R3.3 REFUTED: the static production of unbound rest mass by t_H + 100 M for U (0.60) is
  0.018 of M0 at Kn = 10, 0.18 at Kn = 1, 0.61 at Kn = 0.3; of mass pushed above E0 0.069 at
  Kn = 10. Below Kn ~ 1 these numbers overstate the escape (an unbound product re-collides
  within lambda ~ Kn H_c of the core; optical depth from the centre ~ 2/Kn) [JUDGEMENT]; at
  Kn = 10 the core is optically thin and the static number stands as an order of magnitude.
  So collisions can change the collapsed fraction of U by several per cent at Kn = 10, not
  below 1 per cent as I predicted.
- R3.4 HOLDS: expected collisions in (0, 233 M] for 0.60 at N = 1e6: 1.0e6 (Kn = 10), 1.0e7
  (Kn = 1), 3.5e7 (Kn = 0.3); a one per cent shortfall gives z = -10, -32, -59. For 0.56 over
  600 M: z = -15, -49, -89.

Not done: an offline trapped-surface check of the accepted surfaces of G3A-60 on its restart
files (the lead's next action 2 in HANDOFF.md, with the core-v0.9 processor build; left to the
lead); no run that tests the cause of the M_irr deficit.

## 2026-11-29T07:05Z  entry 3: review written

`SCOPE_REVIEW.md`: verdict "do not queue step 2 as written"; blocking B1 (M_irr not validated as
an estimator; trapped_tol 0.05 would refuse every accepted surface of G3A-60), B2 (K3/K4 cannot fail
and carry no expectation; the decisive runs and my static estimate predict S's fate and an effect
of 0.02-0.07 at Kn = 10), B3 (C1 fails by construction at N = 1e6). Ten "should change" items and
five notes. What I changed my mind about: I expected collisions to change the collapsed fraction of
U by less than one per cent (R3.3); the static estimate says several per cent at Kn = 10. Open: the
offline trapped-surface check and the cause of the M_irr deficit (lead and core); the cost of
collisional members at N = 1e6. Card-hours used: none.
