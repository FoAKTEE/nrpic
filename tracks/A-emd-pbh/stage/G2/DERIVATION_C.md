# Condition (c): why the triaxial first crossing lags its Newtonian control by exp(c zeta), and what that names

Written by the lead of batch 46 (A-emd-pbh), 2026-12-01, for a reader with no memory who checks it next round
(decision 0056 item 1: the track's own derivation gets a fresh-context check before it enters a package).
Labels: [VERIFIED] = checked by arithmetic or a registered run named here; [BACKGROUND] = textbook result; [JUDGEMENT]
= reasoning not yet tested; [TO VERIFY] = open.

Corrected 2026-12-01 (lead of batch 49) after the fresh-context check stage/G2/derivation_check/CHECK.md (decision
0061 item 7): the derivation of sections 2-5 holds step by step (CHECK.md section 1); the two table entries of section
1 are corrected as the check says; the measured Newtonian quarter control N-q128 replaces the scaled one; the P0X
statement of section 7 is replaced by the check's numbers (33.5 per cent late for the first-crossing shell, 23.5 for
the next) and the code's own spherical pair (c_sph,code = 0.99-1.07) replaces the sum 1.2-1.3, which is withdrawn.

## 0. Result in five lines

1. At first order in the amplitude a GR and a Newtonian run of the same linear growing mode of dust in an
   Einstein-de Sitter background cross at the same time; the lag starts at second order and, because the crossing
   happens when the density contrast is of order one, appears as ln(lag_a) = c zeta_max + O(zeta^2) with c fixed by
   the profile shape and by eps_i = k/(a_i H_i), both the same in the three members (section 2). [BACKGROUND + derivation]
2. In SPHERICAL symmetry the GR and the Newtonian central shell obey the same closed Friedmann equation in the dust's
   proper time, so their lag is a property of the initial data alone (section 3). [derivation, exact]
3. For the data this pipeline builds, c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5 = 1.02 at eps_i = 1; at the
   finite amplitudes of the members, 0.93 / 0.85 / 0.67 (same-amplitude control) or 0.69 / 0.77 / 0.67 (against the
   scaled Newtonian member, as the track measured) (sections 4-5; run A-20261201-124915-6a23d9b). [VERIFIED as
   arithmetic: analytic 1.020 against finite differences 1.0199]
4. The measured triaxial c is 1.14-1.57, 1.38-1.54, 1.37-1.68 at zeta_max 0.296, 0.148, 0.074 (section 1, corrected).
   The continuum data map alone (0.67 at 0.296) is not the comparison to make: the code's OWN spherical pair (P0L
   against its Newtonian control N-P0, same pipeline) gives c_sph,code = 0.99-1.07 at 0.296 (CHECK.md 2.5), so against
   S1L's 1.14-1.57 the part without a named cause is 0.1-0.5 in c, not half [arithmetic VERIFIED by the check; the
   reading JUDGEMENT]. Both spherical members are late against their own exact central collapse by about a third
   (section 7), so the spherical c of the code carries a resolution question of its own (section 7, tests running).
5. Condition (c) is therefore not met by this text. It names a cause for a part (the initial-data map, first order
   in zeta) and the runs that can refute it, two of which run now (section 7).

## 1. What was measured

Data (scripts/make_peak_ic.py, periodic_threshold; units G = c = 1, a_i = 1, H_i = 1, t_i = 2/3):
- curvature profile zeta(x) = mu exp(-k^2 r^2/6) [1 + (k^2/6)(3 e (Y^2 - Z^2))], k = eps_i = 1, e = 0.2, box 20/k
  (make_peak_ic.py lines 87-93, profile of MDPBH.tex:839 of arXiv:2609.14218);
- linear Newtonian-gauge dictionary of the matter-era growing mode: psi_N = -(3/5) zeta, delta_N = -(2/5) lap zeta
  at a = H = 1 (lines 119-121). zeta enters ONLY through these two (a constant shift of zeta is a no-op);
- cosmo/ic/make_field.py build() (lines 106-131 at this commit): particles on a lattice q displaced by the Zel'dovich
  field xi (x = q + xi, coordinate velocity v = H f xi, f = 1); proper density at each particle rho = rho_m (1 +
  delta_N(x) - 2 psi_N(x)) (line 119: the Newtonian-gauge density, delta_N interpolated LINEARLY at the particle);
  K = -3 H (1 - psi_N) (line 108, f = 1); alpha = sqrt(1 + 2 psi_N) (line 109); conformal factor solved from the
  Hamiltonian constraint with these E, K, starting at (1 - 2 psi_N)^(1/4); masses m = rho W psi^6 J h^3 (line 126),
  re-set after every outer iteration so that the deposited proper density stays rho.
- Newtonian control (scripts/a2_newton_ic.py): the same positions, EQUAL masses, Zel'dovich momenta: rho_N = rho_m / J
  with J = det(dx/dq).

Event and clock (periodic_threshold JOURNAL 2026-11-25 18:21 PST, A2X): the first snapshot in which some lattice cell
has det(dx/dq) <= 0 (unchanged by any spatial coordinate change); time read as t_c = t_i + t on the coordinate clock
(cross-checked with the central particle's proper time: A2Q, 34.78 t_H against the bracket (34.77, 35.28]);
t/t_H = t_c / ((2/3) 6^(3/2)) at eps_i = 1. lag_t = t_GR/t_N, lag_a = lag_t^(2/3), c = ln(lag_a)/zeta_max.

Measurements (Newtonian reference N-z128 = 3.62 t_H (3.59-3.73), A-20261125-160633-e38d321 read by
A-20261126-022631-dafbb4f; the half and quarter Newtonian crossings are that number scaled by (0.296/zeta)^(3/2), a
premise, not a run):
| member | zeta_max | GR bracket (t_H) | run | Newton (t_H) | c |
|---|---|---|---|---|---|
| S1L | 0.296 | (6.19, 7.21] | A-20261123-025907-97bab8d (continued chain: rerun RR3 = q0125) | 3.59-3.73 (3.62) | 1.14-1.57 (1.21-1.55 with 3.62) |
| S1L-h | 0.148 | (13.85, 14.36] | A-20261126-125306-0653547 (crossing before its only continuation) | 10.2 (scaled) | 1.38-1.54 |
| S1L-q | 0.0741 | (34.77, 35.28] | A-20261128-011607-3e2d530 (continued chain: rerun RR2 = q0139) | (29.28, 29.87] measured, N-q128 | 1.37-1.68 (1.58 interpolated) |
Corrections of 2026-12-01 (CHECK.md section 1): the S1L entry read 1.06-1.57; 1.06 follows from no number of the
table, and the printed bracket with the Newtonian 3.59-3.73 gives 1.14-1.57. The S1L-q entry read 1.45-1.78: that
range used the INTERPOLATED GR crossing 34.99 (periodic_threshold JOURNAL 2026-11-28 08:14) with the scaled Newtonian
28.7-29.8; the printed bracket gives 1.39-1.86. Both are now superseded by the measured Newtonian quarter control
N-q128 (A-20261201-124942-504bda2; first crossing along z, bracket (29.28, 29.87] t_H, interpolated 29.35): 1.37-1.68
from the two brackets, 1.58 from the interpolated pair 34.99/29.35. [arithmetic VERIFIED; periodic_threshold JOURNAL
2026-12-01 09:22 PST]. The GR brackets of S1L and S1L-q rest on chains continued under v0.6/v0.8 and are being
repeated on v0.10 (RR3 q0125, RR2 q0139).
RR3 (2026-12-01 09:57 PST; A-20261201-154523-15ee648 read by A-20261201-175652-9864136, release core-v0.10, never
continued, snapshots every 2.5): S1L's first crossing is (6.19, 6.45] t_H on the coordinate clock ((5.99, 6.20] on
the probe's proper time), so S1L's c becomes 1.14-1.32 (1.21-1.30 with 3.62), and against the code's spherical pair
(0.99-1.07) the triaxial excess is 0.07-0.33. [VERIFIED by the run; arithmetic]

## 2. Step 1: no lag at linear order; first order in zeta at crossing

(a) [BACKGROUND] For pressureless matter in an Einstein-de Sitter background the linear growing mode in the
longitudinal gauge has Phi = Psi = const, the comoving density contrast delta_c = (2/3) lap Phi / (a H)^2 grows as a,
and delta_c obeys delta_c'' + (a'/a) delta_c' - (3/2)(a'/a)^2 delta_c = 0 on ALL scales (dust: no sound horizon; the
comoving density of dust has no horizon-scale term in matter domination). This is the Newtonian growth equation.
The displacement of the dust in these coordinates is xi(q, a) = a xi_1(q) in both theories.
(b) Therefore a GR run and a Newtonian run of the same linear growing mode cross at the same a to first order in the
amplitude. Every difference comes from terms of second order in perturbation theory: products Phi delta, Phi^2,
delta^2 with different coefficients in the two constructions or theories.
(c) Scaling: Phi ~ zeta and delta(t_i) ~ zeta eps_i^2. At crossing delta = O(1), so a second-order term of the form
Phi x delta changes the crossing amplitude by a RELATIVE amount of order Phi ~ zeta. Hence ln(lag_a) = c zeta_max +
O(zeta^2), with c a pure number fixed by the profile shape and by eps_i (terms like Phi^2 relative to delta(t_i) carry
1/eps_i^2). The three members share shape (e = 0.2, p = 0) and eps_i = 1; only mu differs. This is why c comes out
nearly the same at three amplitudes. It does not fix c.

## 3. Step 2: in spherical symmetry the lag is a property of the initial data

(a) [BACKGROUND] Lemaitre-Tolman-Bondi: for spherical dust before shell crossing each shell r keeps its Misner-Sharp
mass M(r) and obeys (dR/dtau)^2 = 2M/R + 2E(r) in the dust's proper time tau (R the areal radius). For the central
shell, r -> 0: M = (4 pi/3) rho0 R^3 and 2E/R^2 = H0^2 - (8 pi/3) rho0, with rho0 the proper density and H0 =
theta/3 the expansion rate of the dust per unit of its proper time on the initial slice. This is the closed
Friedmann equation.
(b) Newton: the central shell of a spherical dust distribution obeys d^2R/dt^2 = -M/R^2 with the same M and initial
rate: the same equation.
(c) So the proper time from the slice to the crunch of the central shell is, in both theories,
    Omega = (8 pi rho0/3)/H0^2,  B = Omega / (2 H0 (Omega - 1)^(3/2)),  cos theta0 = 1 - 2 (Omega - 1)/Omega,
    Delta tau = B (2 pi - theta0 + sin theta0)
(parametric cycloid R = A(1 - cos theta), tau = B(theta - sin theta); theta0 < pi on the expanding slice). The GR
evolution enters nowhere else: in spherical symmetry the lag of the central collapse is fixed by (rho0, H0) of the
two data sets. In units rho_m = 3/(8 pi) (H_i = 1) the code uses Omega = rho0/H0^2 (c_sph.py collapse_dtau).

## 4. Step 3: (rho0, H0) at the peak in the two data sets

Notation: d = delta_N(0) = (2/5) mu eps_i^2 (lap of exp(-k^2 r^2/6) at 0 is -k^2; the e-term has zero Laplacian at
0), Phi = psi_N(0) = -(3/5) mu. (The spectral psi_N has zero box mean: psi_N(0) = -(3/5)(mu - <zeta>), <zeta> =
mu (6 pi)^(3/2)/20^3 = 0.010 mu; neglected, 1 per cent of Phi.) Isotropic part of the Zel'dovich map at the centre:
xi = -(d/3) q, J = (1 - d/3)^3, Eulerian divergence of v = H xi: div v = -H d/(1 - d/3).
- GR. rho0 = rho_m (1 + d - 2 Phi) (make_field line 119; masses re-set so the deposit reproduces it). The dust at the
  centre is at rest relative to the normal observers (v = 0 by symmetry, zero shift), so its expansion is theta =
  -K + D_i V^i with V^i = v^i/alpha; at a point where V = 0, D_i V^i = d_i V^i = (1/alpha) div v (no metric factor).
  Hence H0 = theta/3 = H (1 - Phi) - (H/alpha) (d/3)/(1 - d/3), alpha = sqrt(1 + 2 Phi).
- Newton. rho0 = rho_m/J = rho_m (1 - d/3)^(-3), H0 = H [1 - (d/3)/(1 - d/3)].

## 5. Step 4: the coefficient at first order

Write eps = Omega - 1 (eps_GR, eps_N). To second order in (d, Phi):
- Newton: rho0 = 1 + d + (2/3) d^2; H0 = 1 - d/3 - d^2/9, so H0^(-2) = 1 + (2/3) d + (5/9) d^2; eps_N = (5/3) d + (17/9) d^2.
- GR: (1 + d - 2 Phi)(1 - Phi)^(-2) = (1 + d - 2 Phi)(1 + 2 Phi + 3 Phi^2) = 1 + d + 2 Phi d - Phi^2 + O(3);
  the velocity factor (1 + Phi + ...)(d/3 + d^2/9) makes H0 = (1 - Phi)(1 - d/3 - d^2/9) + O(Phi^2 d), so
  eps_GR = (5/3) d + (11/9) d^2 + 2 Phi d - Phi^2.
- eps_GR/eps_N = 1 + [2 Phi d - Phi^2 - (2/3) d^2] / ((5/3) d) = 1 + (6/5) Phi - (3/5) Phi^2/d - (2/5) d
             = 1 - mu [18/25 + 27/(50 eps_i^2) + (4/25) eps_i^2]       (= 1 - 1.42 mu at eps_i = 1).
- Delta tau ~ 2 pi B = pi Omega/(H0 eps^(3/2)) up to the age term, which is O(eps^(3/2)) relative and is kept exactly
  in the script. Omega_GR/Omega_N = 1 + O(mu^2); H0_N/H0_GR = 1/(1 - Phi) + O(mu^2) = 1 + Phi. Hence
  ln(Delta tau_GR/Delta tau_N) = Phi + (3/2) mu [18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25] + O(mu^2), and since
  t_i/Delta tau = O(mu^(3/2)), ln lag_t is the same to this order; ln lag_a = (2/3) ln lag_t gives
      c1 = 18/25 + 27/(50 eps_i^2) + 4 eps_i^2/25 - 2/5   (= 0.72 + 0.54 + 0.16 - 0.40 = 1.02 at eps_i = 1).
What each term is:
- 18/25: the cross term 2 Phi d. In the Newtonian gauge the density carries -2 Phi and the normal observers'
  expansion -Phi; at linear order they cancel in eps, at second order their product with d is left and lowers the
  binding energy of the GR peak (Phi < 0).
- 27/(50 eps_i^2): the remainder -Phi^2. The linear dictionary (rho with -2 Phi, K with 1 - Phi) leaves an open
  curvature Phi^2 in the normal frame at second order; relative to the growing-mode curvature (5/3) d it scales as
  (a_i H_i/k)^2: a horizon-scale term, largest when the peak starts at the horizon scale (eps_i = 1).
- 4 eps_i^2/25: the second-order Zel'dovich density (2/3) d^2 that the Newtonian control has (rho = 1/J) and the GR
  data lack (rho from the linear delta_N at the particle). A difference of the two CONSTRUCTIONS, not of the theories.
- -2/5: the GR dust at the peak expands faster per unit of its own proper time by (1 - Phi) (its clock is slow,
  alpha = 1 + Phi), which shortens its proper time to the crunch.
Registered evaluation (c_sph.py, A-20261201-124915-6a23d9b; fig_c_sph.png looked at): first order 1.0199 by finite
differences at mu = 1e-4 against 1.020 analytic. Finite amplitude (exact cycloid with the age term):
| zeta | lag_a, GR vs Newton at the same amplitude | c | lag_a against Newton at 0.296 scaled | c (as measured) |
|---|---|---|---|---|
| 0.0741 | 1.071 | 0.93 | 1.053 | 0.69 |
| 0.148 | 1.133 | 0.85 | 1.120 | 0.77 |
| 0.296 | 1.220 | 0.67 | 1.220 | 0.67 |
The scaled premise fails by -0.018 in ln a at the quarter amplitude in this proxy (Zel'dovich data at finite
amplitude are not self-similar): that is 0.24 in c at the quarter, and is what N-q128 measures (section 7).

## 6. Step 5: comparison and what is named

- [VERIFIED as arithmetic] The spherical proxy, read the way the track read its measurements (against the scaled
  Newtonian member), gives c = 0.67-0.77; measured c = 1.14-1.57, 1.38-1.54, 1.37-1.68 (section 1, corrected).
  Corrected reading (2026-12-01, CHECK.md section 1 last row): comparing the continuum proxy with code measurements
  mixes two things. The code's own spherical pair (P0L against N-P0, both through the same pipeline) gives
  c_sph,code = 0.99-1.07 at zeta 0.296; against S1L's 1.14-1.57 the part of the triaxial lag without a named cause is
  0.1-0.5 in c. The earlier sentence "about half of the measured lag is left over at every amplitude" is withdrawn.
- [JUDGEMENT] Whether the spherical number applies to the triaxial crossing at all: the S1L family crosses first
  along z (shortest axis), set by the largest eigenvalue of the deformation, not by the isotropic part alone. The
  isotropic part of the GR/Newton difference is the one computed here; the anisotropic part is not.
- Not named (each is first order in zeta and each could be most of the remainder):
  (A) the anisotropic part of the same data map: the Phi-corrections of the tidal part and the traceless extrinsic
      curvature that the momentum-constraint solve adds at second order;
  (B) GR dynamics of a non-spherical collapse: without spherical symmetry the GR evolution of the dust differs from
      the Newtonian one at order Phi (no Birkhoff theorem; gravitomagnetic and Phi x tidal terms);
  (C) numerics: the Newtonian reference is not shown converged (64^3 -> 128^3 moved it from 4.55 to 3.62 t_H, 20 per
      cent; periodic_threshold JOURNAL lines 1060-1067), and the GR runs' effective resolution of the peak differs.
      That c is nearly amplitude-independent does not exclude (C): the three members have the same profile, so they
      need the same resolution in comoving units.
- Earlier candidates and where they stand: the orchestrator's exp(3 zeta/2) in time (c = 1 in a) refuted by A2H
  (decision 0056 item 1); the gradient-expansion version exp(-2 zeta) in delta (c = 2) refuted by A2Q (bracket below
  36.2 t_H); the data's psi^4 version (c ~ 1.15) disfavoured by A2Q without a refutation written before. The present
  c1 = 1.02 is the derived version of a data-map cause; at the members' amplitudes it gives 0.67-0.93, below every
  measured bracket.
Reading [JUDGEMENT]: the lag is first order in zeta because GR and Newton differ only at second order (derived); for
spherical data in this pipeline its coefficient is the initial-data map (derived, exact in spherical symmetry); the
measured triaxial coefficient is about twice that, and the excess has no named cause. Condition (c) as written
("cause named within the class") is NOT met by this derivation.
Corrected reading (2026-12-01): against the code's own spherical pair (0.99-1.07) the triaxial excess is 0.1-0.5 in
c, not a doubling; and since the spherical member is itself a third late against the exact evolution of its own data
(section 7), condition (c) is not judged on any member until that lateness is explained (decision 0061 item 7).

## 7. Runs that can refute it (and which run now)

- Spherical pair (refutes sections 3-5 for the code's spherical collapse): P0X = P0L's shift-invariant first crossing
  from its existing snapshots (A-20261122-235305-4ea0aa5, spherical, mu = 0.3, never continued) and N-P0 = the
  Newtonian control of P0's own particles at 128^3; script p0_pair.sh, run A-20261201-125233-f505653 (processors,
  started 04:52 PST, running). Predictions (periodic_threshold JOURNAL 2026-12-01 04:52 PST): P0X in (50, 60]; N-P0
  in [3.4, 4.2] t_H; c_sph,meas in [0.4, 1.1]; refuted toward an isotropic remainder if c_sph,meas >= 1.25 over the
  whole bracket. If the spherical pair shows the spherical coefficient, the triaxial remainder is anisotropic ((A) or
  (B)); if it shows the triaxial one, the spherical derivation does not describe the code and the remainder is
  isotropic (then (C) is first suspect).
  OUTCOME of part (1), P0X (04:55 PST, same run): REFUTED (P0L first crosses at the centre in (80, 90] coordinate
  time, not (50, 60]). Corrected statement of the lateness (CHECK.md 2.3-2.6, runs A-20261201-142506-b190f2d and
  A-20261201-142716-8307a10, each shell on its own proper time from the trajectory file): the first-crossing shell
  (r0 = 0.30) passes the centre at tau = 75.87 against its LTB crunch 56.83 from the slice, 33.5 per cent late; the
  next shell on the axis (r0 = 0.60) 23.5 per cent (75.91 against 61.45); then 12.4, 4.6 and 0.2 per cent at r0 =
  0.91, 1.21, 1.52: the lateness is confined to the inner three lattice spacings. The earlier "27-34 per cent" took
  its lower end from the snapshot at t = 80 and is withdrawn, and so is the reading of the small coordinate Jacobian
  as compression (the Gamma-driver coordinates contract around the peak; the shell's areal radius was still 2.5 R0).
  Part (2), N-P0 (finished): the Newtonian control's central crossing is (4.863, 5.041] t_H, against my prediction
  [3.4, 4.2] (refuted outside [3.0, 4.6]): REFUTED. N-P0 is late against its own continuum central collapse (3.716
  t_H) by 31-36 per cent, as late as the GR member. The code's spherical pair therefore gives c_sph,code =
  (2/3) ln(t_GR/t_N)/0.296 = 0.99-1.07 (inside the predicted [0.4, 1.1]); the sum "0.67 + 0.53-0.65 = 1.2-1.3" of
  the P0X addendum omitted the Newtonian control's own lateness and is withdrawn. Cause of the lateness common to
  both codes [JUDGEMENT of the check, not yet tested]: under-resolution of the peak by the particle lattice and its
  deposit. The tests that can refute it run now (decision 0061 item 7; predictions periodic_threshold JOURNAL
  2026-12-01 09:22 PST): ID2 (GR data at twice the mesh, no evolution), N2 (Newton at twice the particles per
  direction), NB (Newton in a box of twice the side) on processors, P2p (GR at twice the particles per direction) on
  a card.
- The deposited density of the code at t = 0 lies below the ID solve's deposit at the peak (1.4442 against 1.4512
  rho_m) with steps of 2-3 per cent at root-cell faces (CHECK.md 2.2, figures/fig_p0l_centre.png): asked of core
  (decision 0061 item 7) whether this is the level cap with prolongation under deposit_adaptive and whether
  core-v0.10 still has it.
- N-q128 (refutes the scaled premise of every c): the Newtonian quarter control from S1L-q's particles at 128^3,
  a2_newton_q.sh, run A-20261201-124942-504bda2 (processors, finished). Predictions: [28.7, 29.8] t_H (2026-11-28) and
  [29.0, 30.6] t_H (2026-12-01, from the proxy's -0.018 in ln a). OUTCOME: first crossing along z, (29.28, 29.87] t_H,
  interpolated 29.35: both predictions hold; the quarter c becomes 1.37-1.68 (section 1).
- RR2, RR3 (q0139, q0125; release core-v0.10): the quarter and full-amplitude GR crossings repeated on a build that
  continues deposit_adaptive exactly (predictions periodic_threshold JOURNAL 2026-12-01 04:35 PST).
- Not yet designed, needed for (A)-(C): a third Newtonian resolution (N-z at 256^3, processors, threaded build) for
  (C); a GR member with e = 0 at the S1L amplitude and mesh (the spherical member of the same deck: P0L is it, on the
  v0.6 build) for the spherical/triaxial split; an anisotropic data-map calculation (Zel'dovich ellipsoid with the
  dictionary's Phi-terms per axis) for (A).

## 8. What a checker should redo

1. Section 4: the GR dust expansion at the centre, theta = -K + (1/alpha) div v, from make_field.py lines 108-126
   (is the deposited proper density rho, and is v the coordinate velocity dx/dt with zero shift?).
2. Section 5: the expansion of eps_GR and eps_N to second order, and c1 (one page of algebra; c_sph.py checks it by
   finite differences).
3. Section 6: the measured c from the brackets and the Newtonian numbers (the table of section 1).
4. Whether the central-shell argument of section 3 applies to P0L's first crossing (the innermost shell's crunch is
   the first J <= 0 at the centre only if no outer shell crosses first: reference B of ltb_reference.py reports no
   shell crossing before the crunch: B/first_shell_crossing = None, A-20261121-125808-7366ccd).
