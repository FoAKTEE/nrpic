# Journal of the fresh reader of the spherical-lateness reading (Track A, G2 condition (c))

Helper session, batch 76, 2026-12-04. I produced none of Track A's runs, readers or journals. Order of work, as the
request asks: predictions first (this entry, committed before any number is computed), then my own reader of the
crossing measure tested on an analytic case, then the artefacts, and only then a comparison with Track A's readers.

## Entry 1, 2026-12-04 13:50 UTC: what I expect, and what would refute the lead's reading

Sources of the statements under test: `stage/G2/OPEN.md` (section "For the fresh reader", condition (c) row) and the
outbox messages 20261202T201343Z, 20261203T222532Z, 20261204T120154Z. What I know before computing: the deck
(`periodic_threshold/inputs/peak_leak.athinput`: root 64^3, h_root = 0.3125, static refinement to level 4 inside
|x| < 0.625, deposit_adaptive with deposit_ppc = 2, CIC, two binomial passes), the cap rule in
`athenak/src/particles/nrpic.cpp` lines 841-1000 (dmin = cbrt(deposit_ppc m W / (sqrt(gamma) E_prev)), level =
root + floor(log2(h_root/dmin)), clipped), the snapshot format (docs/FORMATS.md), the snapshot spacing (P0L
snap_dt 10, P2p 5, P0C/P0S 2.5 in code time), and the initial-data metadata (id.json).

My own reader (scripts/jreader.py, written for this package, importing nothing of Track A): Lagrangian lattice from
the t = 0 snapshot (q = nearest lattice point of the t = 0 position; the largest displacement is 0.134 h, so the
rounding is unambiguous), J = det(dx/dq) with forward differences and minimum-image periodic differences, global min
over all cells, and the central element: the eight lattice cells that share the origin particle as a corner (minimum
over them, and the cell whose forward corner is the origin particle). Crossing bracket = (last snapshot with J > 0,
first snapshot with J <= 0], mapped to the probe proper time by linear interpolation of column 15 of nrpic.hst.

Analytic test before use (T0): a planted 3D Zel'dovich field x = q + D(t) A/k sin(k q_i) per axis on a periodic
lattice (J = prod_i (1 + D A cos(k q_i)), first zero at D A = 1, at q_i = pi/k); snapshots written in the code's
NRPSNAP1 layout with shuffled particle order, removed particles and a peak placed at a lattice point, so the reader
must sort by tag and survive excision. Prediction T0: the reader returns the bracket that contains D A = 1 exactly
(the snapshot schedule is chosen so that the crossing lies strictly inside one interval), and min J agrees with the
closed form to 1e-12 at every snapshot before crossing. Refuted by any other bracket or a larger difference.

R1 (P2p first J <= 0 in probe tau (51.39, 54.10]; P0L (71.95, 76.00]). Expectation: my global-J brackets are the
same snapshots, so the same tau brackets to 0.01; the central-element J crosses at the same snapshot as the global
J in all four GR members (spherical peak: the first crossing is at the centre). Refuted if a bracket moves by one
snapshot or more, or central and global J differ by more than one snapshot. Also for P0C (lead: code (85.0, 87.5],
tau (74.49, 75.50]) and P0S (code (75.0, 77.5], tau (67.18, 68.33]): I expect the same brackets.

R2 (continuum central element 48.3-49.1; P0L 46.5-57.3 per cent late, P2p 4.7-12.0). Expectation: my own central
Friedmann element of the continuum data (density and expansion at the peak from the analytic profile of id.json, or
from the ID2 slice if the analytic profile cannot be rebuilt in the time) lies within 1 of 48.3-49.1; the latenesses
recomputed from my brackets reproduce the lead's to 0.5 points. Refuted: continuum element outside [47.3, 50.1], or a
lateness moved by more than 5 points.

R3 (P0 slice crunch 56.83, so about 16-17 points of P0L's lateness are the 1-ppc sampling of the initial data; P2p's
slice 44.8-47.3, at or below the continuum). Expectation: my own crunch of the central element from each slice
(density as the code deposits it at t = 0 from the particles, expansion from the particles' velocity divergence and
K) is within 1 of 56.8 for P0 and inside or within 1 of 44.8-47.3 for P2p. Low confidence: the central element is
the one place where the 1.7 per cent density deficit of a smoothed deposit is amplified about tenfold (Omega - 1 is
about 0.16), so my number depends on exactly which smoothing I reproduce; if I cannot reproduce the code's deposit
I will say "cannot be judged" rather than refute. Refuted: my crunch differs by more than 1 with the same deposit.

R4 (P2p's peak deposited one level finer than P0L's at the same density). Expectation from the cap rule: with equal
masses the cap leaves the root where the particle number per root cell volume reaches 16 (8 deposit_ppc), so P0L
(1 per root cell at t = 0) needs a compression 1/J of about 16 and P2p (8 per root cell) about 2. Prediction: in P2p
the central particle's cap leaves the root level within the first 5-15 code units (central density doubles early),
in P0L only when the central coordinate density has grown about sixteenfold, i.e. late, within about one snapshot of
its crossing or not at all before it. Refuted (as the lead states it): P2p's peak on the root level until its
crossing. I estimate the level from the snapshots (my own CIC deposit of the particles on the 64^3 root lattice, two
binomial passes, at the central particle), with W = 1 (W cancels between particle and neighbours to first order).

R5 (Newton: lateness converges when particle spacing and mesh are refined together: 64.3 -> 27.6, 29.0 -> 11.2; neither
half alone cures it). Expectation: my J reader gives the seven brackets of OPEN.md's table (N-P0, NB, NP, N2, NM, N64,
NP64) to the snapshot, and my own continuum central collapse (Newtonian central element of the analytic profile,
spherical collapse of the peak element) reproduces 3.716 t_H within 1 per cent. Refuted: a bracket that moves by one
snapshot or more, or a control in which one half alone takes the lateness below 15 per cent without overshooting
(NM, the mesh alone, is already reported 32 per cent EARLY: an overshoot, which the lead counts as "not a cure").

R6 (every triaxial member runs at 1 ppc, where the spherical counterpart is late by 27-34 per cent against its own
slice, so the 1-ppc triaxial c values carry a resolution lateness of the same origin). Expectation [JUDGEMENT before
computing]: the GR evidence that the lateness "decreases with particles per root cell" rests on ONE pair of members
(P0L 1 ppc on core-v0.6 against P2p 8 ppc on core-v0.10), which differ in build, initial-data sampling, particle
spacing and source scale at once; the within-build pair P0S/P0C changes the spread, not the particle count. So I
expect to find the statement supported in direction but not isolated as a particle-count effect: one ppc pair, two
executables, no within-build ppc pair. Refuted (as the lead states it) if (5)/(6) show the spherical lateness is not
a resolution effect (for example P2p's lateness against its own slice as large as P0L's), or cannot carry over.

(vi) P0K (q0175) has not run (OPEN.md: pending); I expect "cannot be judged" for cloud against build.

## Entry 2, 2026-12-04 13:50 UTC: outcomes

Runs: A-20261204-133921-42f276b (T0, FAILED: my centre-site lookup broadcast a 3-vector against a 1-D lattice; fixed
in commit "fix the centre-site lookup"), A-20261204-133929-71c4886 (T0), A-20261204-134023-d789d1d (J of eleven
members), A-20261204-134255-bb11aec (central elements, cap), A-20261204-134450-fc48d9c (tables, fig_fresh_reader),
A-20261204-134535-312f2e9 (levels, fig_levels). Figures looked at: both, every panel.

- T0 HOLDS: bracket (0.97, 1.04] around the exact 1.00645; reader = closed form to 1.3e-15; 20 undefined cells.
- R1 HOLDS: global brackets of P0L, P2p, P0C, P0S identical to the lead's. My expectation "central = global" FAILED
  for P0L and P2p: the central cell crosses one snapshot later (the first negative J is a sign flip at |J| < 1e-5 in
  a neighbouring cell at the end of a slow tail). Within the refutation clause (more than one snapshot).
- R2: brackets and latenesses against 48.3-49.1 reproduced exactly; my expectation "continuum element within 1" FAILED:
  my central element gives 48.37 only with the lead's density 1.4763; from the data 1.4695 (id.json maxima, no
  box-mean removal) -> 50.63, Richardson of P0/ID2 deposits 1.4688 -> 50.87. Sensitivity -3.5 per 0.01 rho_m.
- R3 HOLDS within 1 (P0 centre with ID deposit 57.77 vs 56.83; P2p 47.08-47.33 vs 44.8-47.3), but the code's own t = 0
  deposit gives 60.99 (P0L), 61.31 (P0C), 53.88 (P0S): the "own slice" reference moves by 4-7 units with the choice.
  My low-confidence clause (dependence on the smoothing) came true.
- R4 HOLDS as predicted: P2p leaves the root at code t in (12, 14], P0L/P0C (48, 50], P0S (40, 42]; my expectation
  "P0L within about a snapshot of its crossing or not at all" FAILED: P0L leaves the root ~30-40 code units before.
- R5 HOLDS: seven brackets identical; continuum 3.7188 (h), 3.7162 (h/2) against 3.716.
- R6 as expected: supported in direction by one ppc pair on two executables; carry-over not testable. New, not
  predicted: P0S against P0C is accounted for by the t = 0 central deposit (-7.4 predicted by the central element,
  -7.2 measured); against as-started central elements P0S is not less late than P0C.
- Levels (not predicted beforehand; added as a robustness check): at J_c = 0.1 / 0.01 / 0.001, P0L is 19 / 29 / 33 per
  cent later than P2p; P0C leads P0L by 3.9-5.1 code units at every level, P0S by 4.9-9.7, P2p by 5.6-18.7.

REPORT.md could not be written: the session's tool refused a report file from a helper ("Subagents should return
findings as text"); the report text is in the helper's structured return to the lead, who places it.
