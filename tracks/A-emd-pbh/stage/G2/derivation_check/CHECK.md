# Independent check of DERIVATION_C.md and of the late collapse of P0L (decision 0059 item 4, 0056 item 1)

Checker: helper of A-emd-pbh, batch 48b, 2026-12-01 (06:06-06:45 PST). I wrote neither DERIVATION_C.md nor the P0X
statement. Everything below comes from my own scripts (scripts/c1_check.py, scripts/p0l_check.py; neither imports
or reads c_sph.py, ltbref.py, ltb_reference.py, a2_invariant.py) run as registered runs on processors:
- A-20261201-142451-ca57a5d: c1_check.py (symbolic and numerical check of DERIVATION_C.md sections 2-6).
- A-20261201-142506-b190f2d and A-20261201-142716-8307a10 (same reader, the second adds the coordinate distance and
  areal radius of each shell at fixed coordinate times; all other numbers identical): p0l_check.py on P0L
  (A-20261122-235305-4ea0aa5), its initial data (A-20261120-223123-f436c39/P0_mu0.3: fields.bin, particles_track.nrp,
  track.json) and the Newtonian control N-P0 (A-20261201-125233-f505653/N-P0, snapshots only).
Predictions: JOURNAL.md 2026-12-01 06:20 PST, written before any run. Figures (looked at): figures/fig_c1_check.png,
figures/fig_p0l_shells.png, figures/fig_p0l_centre.png (copies of the run directories' PNGs).
Labels: [VERIFIED] = recomputed here by a registered run; [BACKGROUND] = textbook; [JUDGEMENT] = my reading.

## 0. Verdict in six lines

1. The derivation (DERIVATION_C.md sections 2-5) is right as algebra: every step AGREES, c1 = 18/25 + 27/(50 eps_i^2)
   + 4 eps_i^2/25 - 2/5 exactly (sympy), 1.0199 by finite differences; finite-amplitude 0.93/0.85/0.67 reproduced.
   Two table entries of section 6 DIFFER (S1L's lower end; S1L-q's bracket). [VERIFIED]
2. P0X: the lateness HOLDS, WITH ANOTHER NUMBER: the first-crossing shell (r0 = 0.30) passes the centre at its own
   proper time 75.87 against its LTB crunch 56.83, 33.5 per cent late (not 27-34: the lower end came from the
   snapshot at t = 80, when that shell was still at 2.5 times its initial areal radius). [VERIFIED]
3. The lateness is confined to the inner three lattice spacings: 33.5 / 23.5 / 12.4 / 4.6 per cent for r0 = 0.30 /
   0.60 / 0.91 / 1.21, and 0.2 per cent for r0 = 1.52 (R = R0 on the way in). The inner shells feel 5-11 per cent
   less mass than the slice holds from tau ~ 5 on, so they turn around later and larger. [VERIFIED]
4. The Newtonian control of the same particles (N-P0, same pipeline) is late by a similar fraction, 31-36 per cent
   against its own continuum central collapse; the code's spherical pair therefore gives c_sph = 0.99-1.07, not the
   1.2-1.3 the P0X addendum adds up. [VERIFIED as reading of N-P0's snapshots; the run itself is the lead's]
5. Cause [JUDGEMENT supported by 3 and 4]: under-resolution of the peak by the particle lattice and its deposit
   (h = 0.3125 against a peak of width sqrt(3)), common to both codes - not the periodic box (no effect at the centre
   by symmetry; resolved shells follow LTB) and not the lapse (all clocks here are proper times).
6. Part of the GR-specific excess is in the initial data, before the code runs: the reference B is 16-17 per cent
   later than the continuum data's central collapse because psi was solved with the smoothed deposit; the code's own
   re-deposit at t = 0 is lower again at the centre. [VERIFIED numbers; attribution JUDGEMENT]

## 1. Part 1: the derivation, step by step (run A-20261201-142451-ca57a5d, c1_check.json)

| step (DERIVATION_C.md) | my check | verdict |
|---|---|---|
| 2(a) linear growing mode, delta_c grows as a on all scales for dust | textbook (comoving-synchronous dust, no Jeans term) | agree [BACKGROUND] |
| 2(b) GR and Newton cross at the same a to first order | follows from 2(a) for the same growing mode | agree |
| 2(c) ln lag_a = c zeta + O(zeta^2) | scaling argument; c fixed by shape and eps_i | agree [JUDGEMENT] |
| 3(a)-(b) central shell obeys the closed Friedmann equation in both theories | Raychaudhuri + continuity along the central worldline with sigma = omega = 0, geodesic: closes without the Hamiltonian constraint. Stronger than stated: cubic symmetry suffices, so it holds in the periodic box (image masses cannot act at the centre) | agree |
| 3(c) cycloid crunch time B (2 pi - theta0 + sin theta0) | against a direct integration of Raychaudhuri + continuity (DOP853, rtol 1e-12): largest relative difference 1.7e-12 over six cases | agree [VERIFIED] (D2) |
| 4 GR: theta = -K + d_i V^i, V = v/alpha, H0 = (1 - Phi) - (1/alpha)(d/3)/(1 - d/3) | redone from u^mu = W(n^mu + V^mu), sqrt(-g) = alpha sqrt(gamma), zero shift; W = 1, dW = 0, V = 0 at the centre. make_field.py: u_i = psi^4 W v/alpha so dx/dt = v (checked in the code, lines 99-106 of build) | agree |
| 4 GR: rho0 = rho_m (1 + d - 2 Phi) | make_field.py line 98 (rho_p); masses m = rho W psi^6 J h^3 so the CONTINUUM density of the particles is rho_p. The deposited density is lower (section 2.2 below); the derivation is about the continuum data | agree (continuum) |
| 4 Newton: rho0 = rho_m/J, H0 = 1 - (d/3)/(1 - d/3) | a2_newton_ic.py: equal masses, p = x - q at a = 1 | agree |
| 5 eps_GR = (5/3)d + (11/9)d^2 + 2 Phi d - Phi^2, eps_N = (5/3)d + (17/9)d^2 | sympy series: 2 eps_i^2 mu/3 + 44 eps_i^4 mu^2/225 - 12 eps_i^2 mu^2/25 - 9 mu^2/25 and 2 eps_i^2 mu/3 + 68 eps_i^4 mu^2/225: identical | agree [VERIFIED] |
| 5 c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02 | sympy: 4 eps_i^2/25 + 8/25 + 27/(50 eps_i^2), difference from the document 0; finite differences at mu = 1e-4: 1.01988 (the document 1.0199) | agree [VERIFIED] (D1) |
| 5 finite amplitude, same-amplitude Newton: 0.93 / 0.85 / 0.67 | 0.931 / 0.846 / 0.673 (mu = zeta); 0.928 / 0.842 / 0.669 with mu = zeta/0.98787 and the box mean of zeta removed | agree [VERIFIED] (D3) |
| 5 against Newton scaled from 0.296: 0.69 / 0.77 / 0.67 | 0.692 / 0.766 / 0.673 | agree [VERIFIED] |
| 1/6 measured c, S1L-h: 1.38-1.54 | 1.378-1.541 from (13.85, 14.36] and 10.2 | agree |
| 1/6 measured c, S1L-q: 1.45-1.78 | from the table's bracket (34.77, 35.28] and 28.7-29.8: 1.39-1.86. 1.45-1.78 uses the interpolated crossing 34.99 (periodic_threshold JOURNAL 2026-11-28 08:14), not the bracket the table prints | differ (presentation): state which |
| 1/6 measured c, S1L: 1.06-1.57 | from (6.19, 7.21] and 3.59-3.73: 1.14-1.57 (with 3.62: 1.21-1.55). I could not reproduce 1.06 from any number in the table | differ: 1.14-1.57 |
| 6 "the data map accounts for about half; the other half has no named cause" | the comparison mixes the continuum proxy (0.67) with code measurements; the code's own spherical pair gives 0.99-1.07 (section 2.5), so against S1L's 1.14-1.57 the unexplained triaxial part is 0.1-0.5, not half | differ in reading [JUDGEMENT] |

Figure figures/fig_c1_check.png: the proxy's c(zeta) for both Newtonian references, the first-order line 1.02 and the
measured triaxial brackets recomputed from the table. Note in it: the scaled-reference curve falls steeply below
zeta ~ 0.07 (the scaled Newtonian premise departs from the same-amplitude Newton by more at small amplitude in this
proxy), which is why N-q128 matters for the quarter member.

## 2. Part 2: P0X - the spherical member against the exact evolution of its own initial slice

### 2.1 Which clock (prediction Q1: HOLDS)

P0L uses the relaxed 1+log lapse with a Gamma-driver shift (chain/input.athinput), not the conformal-time lapse; the
background lapse tends to 1, so coordinate time is close to the background dust's proper time, but not at the peak.
- The probe (nrpic.hst column 15) is the central particle (tag 0, at rest at the origin by symmetry): tau_probe equals
  int alpha_probe dt to 4e-8 at t = 60, 70, 80, 90 (58.259, 65.779, 71.949, 75.996), and the trajectory file's own
  proper time of tag 0 (trajmet column 13) agrees to 0.2 per cent (75.833 at t = 90). [VERIFIED]
- I compare each shell on its own proper time (trajmet column 13 of that particle) with the LTB proper time of the
  same shell; the box-average lapse cannot enter. The lead's statement used the central particle's clock at the
  snapshot times; for the first-crossing cell the two clocks agree to 0.05 (75.87 shell, 75.92 tag 0 at the first
  non-positive Jacobian).

### 2.2 How the slice is mapped to LTB (prediction Q3: HOLDS, one clause failed narrowly)

From fields.bin (psi, K, Ahat; Fourier interpolation at each tracked particle) and the particle momenta, with
gamma_ij = psi^4 delta_ij, K_ij = psi^-2 Ahat_ij + psi^4 delta_ij K/3 (cosmo/ic/cosmo_id.py conventions):
areal radius R = psi^2 r; Misner-Sharp 2M/R = 1 - psi^-4 (d_r R)^2 + (n.dR)^2 with n.dR = -R (psi^-6 Ahat_tt + K/3);
LTB energy E = (dR/dtau)^2/2 - M/R with dR/dtau = W n.dR + psi^-4 (u.n) d_r R; cycloid crunch and bang time.

| shell (track.json) | r0 | R0 | M | E | LTB crunch from slice | bang time rel. slice |
|---|---|---|---|---|---|---|
| +x offset 1 (corner of the first-crossing cell) | 0.300 | 0.3534 | 0.03192 | -0.01151 | 56.83 | -0.577 |
| diagonal offset 1 | 0.521 | 0.6103 | 0.1621 | -0.03283 | 59.94 | -0.580 |
| +x offset 2 | 0.602 | 0.7036 | 0.2468 | -0.04275 | 61.45 | -0.582 |
| +x offset 3 | 0.905 | 1.0478 | 0.7893 | -0.08537 | 69.71 | -0.590 |
| +x offset 4 | 1.211 | 1.3832 | 1.745 | -0.1295 | 82.55 | -0.600 |
| +x offset 5 | 1.521 | 1.7083 | 3.145 | -0.1671 | 101.65 | -0.611 |
The lead's reference B (56.8 for the innermost shell, 61.5 for the outer corner) is reproduced to the printed digits
by my own code. [VERIFIED] The six +-x, +-y, +-z offset-1 shells give identical numbers (symmetry check). The bang
times lie 0.09 after the background's -2/3 at the centre: a small decaying-mode content of the data (irrelevant to
the crunch at the 0.2 per cent level).
Central element (closed Friedmann from rho0 and theta0 = -K + (1/alpha) d_i v^i, d_x v^x from the +-x offset-1
particles): H0 = 1.1271 (K0 = -3.5345, alpha0 = 0.8023, div v = -0.1229; the analytic -0.125 gives 48.4-48.5 below)
| central density used | rho0/rho_m | Omega | crunch from slice |
|---|---|---|---|
| continuum target of the data, 1 + delta_N - 2 psi_N at the peak (box mean removed) | 1.4763 | 1.1621 | 49.05 (analytic div v: 48.42) |
| my own re-deposit as the ID solve forms it (CIC, two binomial passes, compensation), at the peak | 1.4512 | 1.1424 | 58.70 |
| the code's deposited E at the central particle at t = 0 (trajmet) | 1.4442 | 1.1369 | 62.01 |
My deposit reproduces id.json's E max (1.45122) to 1e-12. [VERIFIED] Prediction Q3's clause "continuum 48.4 +- 0.5"
FAILED by 0.15 with the finite-difference divergence (49.05); with the analytic divergence it is 48.42.
Reading [JUDGEMENT]: "the exact evolution of its own initial slice" is B, the LTB of the slice's METRIC; psi was
solved with the smoothed deposit (0.025 rho_m below the continuum at the peak), and because the peak's excess of
0.476 rho_m is almost cancelled by the expansion term (Omega - 1 = 0.16), that 1.7 per cent density loss delays the
central crunch by 20 per cent. B is therefore already 16-17 per cent later than the continuum data's central
collapse (48.4-49.1). The code's t = 0 re-deposit is lower still at the centre (1.4442) and has steps
of 2-3 per cent (0.03 rho_m) at the root-cell faces x = +-0.3125, +-0.625 (figures/fig_p0l_centre.png, left; tab
tmunu_E at t = 0): the code
does not start from exactly the matter content B's metric was solved with.

### 2.3 What the crossing criterion measures (prediction Q2: HOLDS for the snapshot bracket, refined)

J = det(dx/dq) on the lattice (forward differences) changes sign when the offset-1 particles pass through the centre;
its sign is invariant under orientation-preserving coordinate maps, its magnitude is not. From the trajectories
(every 16 cycles, about 0.15 in t) the central cell (tags 0 and the +x, +y, +z offset-1 particles) is positive at
t = 90.125 and non-positive at t = 90.281 (tau of tag 0: 75.870 / 75.915); the +x offset-1 particle crosses x = 0 at
t = 90.127, tau = 75.867 on its own clock. The lead's snapshot reader found other cells non-positive already at
t = 90.008 (min J -4.8e-6): same event within 0.3 in t. [VERIFIED]
The magnitude misled the P0X reading: "min J 7.9e-5 at t = 80: the central cell compressed 1e4-fold but not crossed"
and "min J ~0.01 at t = 60 when the probe has lived about the exact crunch time". The offset-1 shell's coordinate
distance had fallen to 0.045 r0 by t = 80, but gamma_yy at the particle was 4286, so its AREAL radius was 2.50 R0;
at t = 60 it was 6.87 R0 (gamma_yy 1301, coordinate distance 0.22 r0); at t = 20, 7.98 R0 while the coordinate
distance was 0.65 r0 (run A-20261201-142716-8307a10, shells[].at_t*). The Gamma-driver coordinates contract around the
peak; a small coordinate J is not a compressed cell. At the exact crunch time the shell had not even started its
final infall: R/R0 = 0.1 is reached at tau = 75.73 (LTB: 56.81). This removes the lower end of "27-34 per cent".

### 2.4 The code against its own exact map, shell by shell (prediction Q4: first clause REFUTED in detail, rest holds)

| r0 | R/R0 code/LTB at tau 10 / 20 / 30 | felt mass -R^2 R''/M, tau 2-20 / 30-50 | turnaround tau code (LTB) | Rmax/R0 code (LTB) | tau at R = R0 inbound code (LTB) | passage through centre (tau) | late |
|---|---|---|---|---|---|---|---|
| 0.300 | 1.009 / 1.059 / 1.137 | 0.894 / 0.948 | 35.6 (28.1) | 9.04 (7.85) | 74.51 (56.25) | 75.87 | 33.5 % |
| 0.521 (diag) | 1.008 / 1.050 / 1.113 | 0.889 / 0.965 | 36.7 (29.7) | 9.20 (8.09) | 75.41 (59.36) | 76.55 | 27.7 % |
| 0.602 | 1.012 / 1.044 / 1.088 | 0.952 / 0.967 | 35.3 (30.4) | 9.05 (8.21) | 74.51 (60.87) | 75.91 | 23.5 % |
| 0.905 | 1.008 / 1.020 / 1.033 | 0.994 / 0.923 | 37.5 (34.6) | 9.23 (8.82) | 77.42 (69.12) | 78.32 | 12.4 % |
| 1.047 (diag) | 1.008 / 1.023 / 1.039 | 0.992 / 1.005 | 41.1 (37.3) | 9.81 (9.23) | 81.03 (74.65) | 81.65 | 8.5 % |
| 1.211 | 1.004 / 1.010 / 1.019 | 0.983 / 1.026 | 43.0 (41.0) | 10.06 (9.74) | 85.88 (81.95) | 86.32 | 4.6 % |
| 1.521 | 1.000 / 1.002 / 1.006 | 0.987 / 1.010 | 52.0 (50.5) | 11.17 (11.02) | 101.23 (101.04) | (after 140 in t) | 0.2 % |
| 2.125 (diag) | 1.000 / 0.999 / 0.998 | 1.005 / 0.993 | 82.7 (84.2) | 14.86 (15.01) | - | - | turnaround 1.7 % early |
(Felt mass from a Savitzky-Golay second derivative over ~2.3 time units; noisy to ~5 per cent, worse after tau ~ 45
and near the passage, figures/fig_p0l_centre.png right.) [VERIFIED]
- Q4's clause "within 5 per cent up to tau ~ 30" is refuted for the two innermost shells (6 per cent at tau = 20 for
  r0 = 0.30, 14 per cent at 30); the departure starts in the expansion phase (felt mass 0.78 near tau = 12 for
  r0 = 0.30). Not refuted: within 1.2 per cent at tau = 10 for every shell (the code starts from the slice B
  describes, to that accuracy); at the LTB crunch of the r0 = 0.30 shell the code's shell is at R ~ 7 R0, far above
  0.1 R0; the code's central E at t = 0 is 0.032 rho_m below the continuum target.
- The inner shells r0 <= 0.6 pass the centre together (75.87-76.55): in the code the inner core collapses as one
  softened body; in LTB they crunch in order (56.8, 59.9, 61.5).

### 2.5 The Newtonian control (part 2 of the same run, the lead's; read here with my own reader)

N-P0 (equal masses, Zel'dovich momenta, 128^3 Fourier mesh): the central cell's forward Jacobian first non-positive
between eta = 6.3 and 6.4 (conformal time, a = (1 + eta/2)^2), t_c = 47.65-49.39, i.e. (4.863, 5.041] t_H - the same
bracket as the lead's a2_crossing.py (a2.log). The continuum central element of the Newtonian data: 35.74 from the
slice (analytic; 36.62 with lattice finite differences), t_c = 36.41 (3.716 t_H). The Newtonian code is late by
31-36 per cent (28-32 per cent against the finite-difference value). The lead's prediction for N-P0, [3.4, 4.2]
t_H, is REFUTED by this reading (the lead's journal had not read N-P0 by its last entry, 05:14 PST).
GR/Newton pair of the code (spherical, first crossing of the central cell on both sides; zeta_max 0.29636):
c_sph,code = (2/3) ln(t_c,GR / t_c,N) / zeta_max = 0.985-1.067. [VERIFIED] Inside the lead's predicted [0.4, 1.1];
outside its refutation clause (>= 1.25).
Decomposition [arithmetic on the numbers above, VERIFIED; the reading is JUDGEMENT]:
| piece | c-units |
|---|---|
| continuum data map (both theories exact), 49.09 / 36.41 | 0.672 |
| GR initial-data metric (B, r0 = 0.30) against the continuum centre, 57.50 / 49.09 | 0.356 |
| GR code against B, 76.54 / 57.50 | 0.643 |
| minus Newtonian code against its continuum, 47.65-49.39 / 36.41 | -(0.605-0.686) |
| sum = measured code pair | 0.985-1.066 |
So the P0X addendum's "0.67 + 0.53-0.65 = 1.2-1.3, inside S1L's measured range" does not hold: it adds the GR code's
lateness but omits that the Newtonian reference run by the same pipeline is late by about as much, and it uses the
continuum 0.67 where B's metric is already 0.36 further. The code's spherical lag is c ~ 1.0 at zeta 0.296, of which
0.67 is the continuum data map and ~0.36 the deposit smoothing inside the GR initial-data solve.

### 2.6 Verdict on the statement and what would distinguish its causes

Statement: "P0L crosses at proper time 72 to 76 while the exact (LTB) evolution of its own initial slice crunches at
56.8 to 61.5, so the code would be 27 to 34 per cent late." Verdict: HOLDS WITH ANOTHER NUMBER - 33.5 per cent for
the first-crossing shell (75.87 against 56.83 on that shell's own clock); 23.5 per cent for the r0 = 0.60 shell; the
lower end 27 per cent is an artefact of the 10-unit snapshot spacing and of reading the coordinate Jacobian's
magnitude as compression. Being late is not specific to GR: the Newtonian control is late by 31-36 per cent against
its own exact central collapse.

Box (physical) against code (error or resolution) [JUDGEMENT, each with the cheapest processor test that refutes it]:
- Image masses of the periodic box: by cubic symmetry the shear vanishes on the central worldline and the central
  element obeys the closed Friedmann equation whatever the images do; for a shell at r the box enters through
  l >= 4 tidal fields growing with r. In the data the resolved shells r0 = 1.2-1.5 follow LTB (0.2-5 per cent) and the
  outer shells (r0 >= 2.1) turn around EARLIER than LTB - the opposite sign. The images cannot produce the inner
  lateness. Cheapest refutation: the Newtonian control in a box of 2L with the same lattice spacing (128^3
  particles, 256^3 FFT mesh, nrpic_newton, threaded processor build; ~8-10x N-P0's 1.3 core-hours): prediction, the
  central cell's crossing stays in eta (6.3, 6.4]; a box effect moves it.
- Box-average lapse: a gauge quantity; every time compared here is a proper time (tau_probe = int alpha dt to 4e-8).
  Nothing to test.
- Resolution of the peak by the particle lattice and the deposit (code representation, both codes): signatures
  above (lateness confined to r0 < 1.2, felt-mass deficit 5-11 per cent there, Newtonian control late by the same
  fraction). Cheapest refutations, both processors: (i) Newton: N-P0 with 2x particles per direction (P0's data
  rebuilt at n = 128, Newtonian control at 256^3; ~10 core-hours) - prediction: the lateness against the continuum
  falls from 31-36 to below ~10 per cent; if it stays, resolution is not the cause; (ii) GR initial data only:
  make_peak_ic.py at n = 128 and p0l_check.py's slice part - prediction: B's inner-shell crunch falls from 56.8
  toward 49-52 (minutes to an hour; no evolution); if it stays, the ID-deposit attribution of section 2.2 is wrong.
- A GR-specific error of the code: would show as GR lateness against B that does not fall with resolution while
  the Newtonian one does, or as a GR excess over the Newtonian lateness at equal resolution. At 64^3 the two are
  33.5 against 31-36 per cent: no excess visible. The GR evolution at 2x particles is a card run (P0L at n = 128,
  ~8x particles), not a processor test; that is for core's gate (request below).

## 3. What was not done

- No new simulation: the box-size and resolution tests of 2.6 are named, not run (scope: 0 card-hours, ~90 min).
- The LTB reference here is built from the metric of the slice (as B); a continuum LTB of each shell (mass from the
  target density, not from psi) was not computed - only the central element's continuum limit.
- The Newtonian crossing was read with my own reader from N-P0's snapshots; the N-P0 run (its deck, time conversion
  in the code) was not re-checked beyond t_c = (2/3)(1 + eta/2)^3, which reproduces the reader's t/t_H column.
- The anisotropic part (DERIVATION_C.md section 6 (A), (B)) is untouched.
