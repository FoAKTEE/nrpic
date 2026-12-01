# Journal of stage/G2/derivation_check (independent check, decision 0059 item 4, 0056 item 1)

Helper of A-emd-pbh, batch 48b, 2026-12-01. I wrote neither DERIVATION_C.md nor the P0X statement. Order of reading
before this entry: CLAUDE.md, CHARTER (to "Owners"), decisions 0059 and 0056 item 1, DERIVATION_C.md (whole; the task
names it as the starting point, so its result was known to me before my own algebra), stage/G2/OPEN.md,
periodic_threshold/JOURNAL.md 2026-11-28 08:14 to the end (P0X outcome and addendum), the scripts
p0_pair.sh, a2_invariant.py, make_peak_ic.py, build_p0l.sh, cosmo/ic/make_field.py, cosmo/ic/cosmo_id.py (deposit,
filter, conventions), the deck of P0L (chain/input.athinput), the header of peak.nrpic.hst. I have NOT read
c_sph.py, ltbref.py or ltb_reference.py and will not before my own numbers exist.

## 2026-12-01 06:20 PST - predictions before any registered run

### Part 1: the derivation (DERIVATION_C.md sections 2-5)

Hand work done before this entry (no code): (i) along the central worldline of a cubically symmetric dust
configuration the shear and vorticity vanish and the flow is geodesic, so Raychaudhuri (d theta/d tau = -theta^2/3 -
4 pi rho) and continuity (d rho/d tau = -theta rho) close; their first integral is the closed Friedmann equation with
k fixed by (rho0, theta0). This holds in the periodic box too (octahedral symmetry kills the shear at the centre), so
neither the image masses nor the lapse can change the central element's proper time to the crunch in the continuum.
(ii) theta = -K + d_i V^i at a point where V = 0, W = 1, d W = 0, with V^i = v^i/alpha at zero shift: agrees with
section 4. (iii) The second-order expansions of eps_GR and eps_N of section 5 redone by hand: same coefficients.
(iv) A hand evaluation at the P0 data (mu = 0.3, <zeta> = 0.00173, d = 0.12): rho0/rho_m = 1.4779, alpha = 0.8013,
H0 = 1.1270, Omega = 1.1637, Delta tau_GR = 48.4 from the slice; Newton 35.7; lag_a 1.220, c 0.670.
Predictions for the registered check (c1_check.py), each can fail:
- D1: sympy series of ln[(t_i + Dtau_GR)/(t_i + Dtau_N)]^(2/3)/mu to first order equals 18/25 + 27/(50 eps_i^2) +
  4 eps_i^2/25 - 2/5 (1.02 at eps_i = 1). Refuted by any other rational coefficient.
- D2: a direct numerical integration of Raychaudhuri + continuity from (rho0, theta0) reproduces the cycloid crunch
  time to 1e-6 relative. Refuted if it differs by more than 1e-4 (then the cycloid formula of section 3(c) is wrong).
- D3: finite-amplitude c (same-amplitude Newton) at zeta = 0.0741, 0.148, 0.296 within 0.01 of the document's 0.93,
  0.85, 0.67; with the scaled Newtonian premise 0.69, 0.77, 0.67. Refuted by a difference above 0.02.
- D4: the measured c of section 1 recomputed from the table's brackets: I expect to reproduce 1.38-1.54 and 1.45-1.78
  only where the document's inputs are the table's; I could not reproduce S1L's lower end 1.06 by hand (3.62 and
  (6.19, 7.21] give 1.21-1.55; 3.59-3.73 give 1.14-1.57): prediction "differs" for that cell.

### Part 2: the late collapse of P0L (run A-20261201-125233-f505653 part 1; P0L = A-20261122-235305-4ea0aa5)

Facts read so far (not yet computed by me): P0L uses the relaxed 1+log lapse with a Gamma-driver shift (not the
conformal-time lapse), background lapse -> 1; the central particle (tag 0) sits on the peak; the code's probe is that
particle (nprobe 0, probe_x 0.001); the deposit is CIC, two binomial passes with compensation, deposit_adaptive with
deposit_ppc 2 on a mesh with four static levels (finest dx 0.0195 inside |x| < 0.625); the particle lattice has
h = 0.3125 (64^3); the ID solve used the same CIC + filter on the 64^3 mesh; the ID's E max is 1.4512 rho_m
(id.json) against the continuum target 1 + delta_N - 2 psi_N = 1.4712 at the nearest cell centre and 1.478 at the
peak; the code's history gives E_max 1.4724 rho_m and E_probe 1.4442 rho_m at t = 0.
Mechanism I expect [JUDGEMENT, written before computing]: in the GR data the peak density carries a large -2 Phi
part (0.358 rho_m) that the expansion term -Phi nearly cancels in Omega - 1 = 0.164; the deposit smooths the density
but not K, so a loss of 0.01-0.03 rho_m at the centre lowers Omega - 1 by 6-18 per cent and delays the crunch by
10-30 per cent (Delta tau ~ (Omega - 1)^(-3/2)). If so, reference B (built from psi, which the ID solve made with the
smoothed deposit) is itself later than the continuum centre (48.4), and the code is later still because the
smoothing persists during the collapse.
Predictions (reader p0l_check.py, registered):
- Q1 clock: the probe's proper time (column 15) equals int alpha_probe dt to 0.5 per cent up to t = 90, and is 71.9
  at t = 80 (the lead's number). The proper time of the six r0 = h particles (trajmet column 13) at the crossing
  differs from the central one by less than 5 per cent. Refuted otherwise (then the lead compared the wrong clock).
- Q2 crossing: my own Jacobian of the central cell (tags of the seven central particles, or the snapshot lattice)
  first <= 0 in the snapshot bracket (80, 90] as the lead found; with the trajectory file (every 16 cycles) the shell
  r0 = h reaches R = 0 (areal) between t = 80 and 90. Refuted if the trajectories put it outside (80, 90].
- Q3 exact map, metric version (Misner-Sharp M from psi, K, Ahat of fields.bin; E from the particle momenta; my own
  code): crunch of the r0 = h shell (first-crossing corners) in [54, 64] proper time from the slice, i.e. near the
  lead's 56.8-61.5; the r0 -> 0 limit (closed Friedmann at the centre with the deposited ID density) in [52, 60];
  with the continuum target density 48.4 (+-0.5). Refuted if the metric-version r0 = h crunch is above 66 or below 50.
- Q4 the code against its own exact map: the r0 = h shell's areal radius R(tau) from the trajectories follows the LTB
  cycloid of the same shell within 5 per cent up to tau ~ 30 and falls behind after; at the LTB crunch of that shell
  the code's R/R0 is still above 0.1. The central deposited E at tau = 0 in the code is below the continuum target by
  0.01-0.04 rho_m. Refuted if R(tau) departs already at tau < 10 by more than 5 per cent (then the code does not start
  from the data B describes), or if the code's R reaches 0 within 5 per cent of the LTB crunch (then no lateness).
- Q5 the verdict I expect: the lateness HOLDS against B in the sense stated (27-34 per cent on the central dust
  clock), but its cause is the smoothing of the deposited density at the peak (resolution, the particle lattice h =
  0.3125 against a peak of width sqrt(3)), not the periodic box; and the lead's sum "0.67 + 0.53-0.65 = 1.2-1.3"
  mixes two references (the continuum proxy for 0.67, B for 0.53-0.65), so it undercounts the code's lag against the
  continuum by the proxy-to-B gap.

## 2026-12-01 06:35 PST - record before the registered runs

Both scripts (scripts/c1_check.py, scripts/p0l_check.py) were dry-run in scratch/A-emd-pbh/tmp/dcheck_try to debug
them (a broadcast error when tags have different record counts in the trajectory file; axis limits of the figures;
added after the first look: turnaround and fixed-radius times per shell, the felt mass with a Savitzky-Golay
second derivative, R_code/R_LTB at fixed proper time, and an optional reader of the Newtonian control N-P0's
snapshots). Their numbers are therefore known to me before the registered runs and are NOT predictions; the
predictions above (06:20) were written before any of them. Outcomes are judged in the next entry from the registered
runs only.

## 2026-12-01 06:35 PST - outcomes (runs A-20261201-142451-ca57a5d, A-20261201-142506-b190f2d, A-20261201-142716-8307a10; all figures looked at)

- D1 HOLDS: sympy c1 = 4 eps_i^2/25 + 8/25 + 27/(50 eps_i^2), equal to the document's expression; finite
  differences 1.01988.
- D2 HOLDS: cycloid against Raychaudhuri + continuity, largest relative difference 1.7e-12.
- D3 HOLDS: 0.931/0.846/0.673 (same amplitude), 0.692/0.766/0.673 (scaled), within 0.005 of the document.
- D4 HOLDS as predicted ("differs" for S1L: 1.14-1.57, 1.06 not reproduced); in addition S1L-q's 1.45-1.78 uses the
  interpolated 34.99, the printed bracket gives 1.39-1.86.
- Q1 HOLDS: tau_probe = int alpha_probe dt to 4e-8; 71.949 at t = 80; the trajectory clock of tag 0 within 0.2 per
  cent; the shells' own clocks at the passage within 0.05 of tag 0's.
- Q2 HOLDS, refined: the central cell turns non-positive between t = 90.125 and 90.281 (tau 75.870-75.915), inside
  the lead's (80, 90.008] only through other cells at 90.008; the shell r0 = 0.30 passes x = 0 at t = 90.127.
- Q3 HOLDS except one clause: metric-LTB crunch of the r0 = 0.30 shell 56.83 (in [54, 64]); centre with the ID
  deposit 58.70 (in [52, 60]); continuum target 49.05 with the finite-difference divergence, outside my 48.4 +- 0.5
  by 0.15 (48.42 with the analytic divergence) - FAILED narrowly, cause named: the finite difference of v over +-h.
- Q4 first clause REFUTED: the innermost shell departs from its LTB curve by 6 per cent at tau = 20 (14 at 30), not
  "within 5 per cent up to ~30"; the felt mass of r0 = 0.30 is 0.89 already for tau 2-20 (dip 0.78 near 12). Other
  clauses hold: within 1.2 per cent at tau = 10 for every shell; R ~ 7 R0 at the LTB crunch; code's E(t = 0) at the
  centre 0.032 rho_m below the continuum target.
- Q5 HOLDS in substance with one change of number: lateness 33.5 per cent (first-crossing shell), confined to
  r0 < 1.2; the lead's sum mixes references, and more: the Newtonian control is late by 31-36 per cent against its
  own continuum, so the code's spherical pair gives c = 0.985-1.067 (not 1.2-1.3).
- Not predicted, found: (i) the coordinate Jacobian's magnitude is not compression (gamma_yy 4286 at the shell at
  t = 80, R = 2.5 R0 while the coordinate distance is 0.045 r0); (ii) the code's t = 0 re-deposit has 2-3 per cent
  steps at the root-cell faces and is below the ID solve's deposit at the centre; (iii) the outer shells
  (r0 >= 2.1) turn around 1.7-6 per cent EARLIER than LTB, opposite to the inner lateness (box effect candidate,
  not tested).
Verdict and requests: CHECK.md, README.md "Requests". No local run is left running.
