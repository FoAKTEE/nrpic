# Journal of TH-1: the linear rung (R0) in the variables and gauge of the simulation

Worktree `wt/pbh-th1`, branch `delta/pbh-th1` (from `delta/port`, merged again at d8ea530dd with the M1
decks). Every prediction is written here BEFORE its run; outcomes after; failures kept. Labels as in the
program: [VERIFIED] (read or computed in a registered run), [DERIVED] (derivation in this journal or in
`techpaper/sections/04-pt-linear.tex`), [JUDGEMENT], [ESTIMATE].

## Entry 0 (2026-12-04 09:20 CST): what was read, and the derivation that the code implies

Read: AGENT_RULES; techpaper sections 01, 02, 03, 04, 07; DESIGN 2.1, 4, 5, 15; `python/nrpic/sf_inflation.py`,
`sf_lattice.py` (core's linear twin of the code's equations), `scalar_field.py`; headers and the kick lines of
`scalar_field_noise.cpp`, `scalar_field_slice.cpp` (not edited); Track E `spec/SPEC.md` sections 1 to 5;
`tracks/core/interfaces/noise_draws.md`; the M1 journal on `delta/pbh-m1`; Track E's reader copy
`analysis/track_e/g3/zeta_verify/scripts/zv_lib.py`.

Derivation [DERIVED; full text in the section]. Synchronous gauge, scalar sector,
gamma_ij = a^2[(1 - 2 psi) delta_ij + 2 d_i d_j E]. From the longitudinal gauge (Phi = Psi) the change of
coordinates t -> t + T, x^i -> x^i + d^i L with dT/dt = Psi, dL/dt = T/a^2 gives psi_S = Psi + H T,
E_S = -L, dphi_S = (Pi_b/H)(R - psi_S). A constraint-satisfying state of the linear system has four free
functions per mode, (R, dR/dt, T, L): two physical, two gauge. The kicks of the code (Pi += (Pi_b/H) S_R,
K -= eps1 S_R, At_ij += eps1 (delta_ij/3 - k_i k_j/k^2) S_R) leave dphi, chi and gt_ij continuous. In the
coordinates (R, dR/dt, T, L) that is: dR/dt += S_R dt (so R^> = W R exactly, the Mukhanov-Sasaki equation with
its source), R and L continuous, and **T += eps1 a^2 S_R dt / k^2**: the At_ij kick is a kick of the slicing
offset. Hence the closed form

    Psi = -eps1 H a^2 (dR^>/dt)/k^2,   dT/dt = Psi + eps1 a^2 S_R/k^2,   dL/dt = T/a^2,   T(t*) = L(t*) = 0,
    psi_S = Psi + H T,   dphi = (Pi_b/H)(R^> - psi_S),   zeta_S = -psi_S + k^2 L/3,
    dK = -k^2 T/a^2 + 12 pi Pi_b dphi,   zeta_1 := zeta_S - (H/Pi_b) dphi = -R^> + k^2 L/3.

Consequences to be tested numerically (below): (i) the gauge-invariant content of the mesh at first order is
exactly W R; (ii) dphi, zeta_S, dK each contain T, which depends on the window; (iii) zeta_S is not zeta: on
super-Hubble scales zeta_S = -R + H(t) tau_0 + k^2 L_inf/3 with tau_0 = dphi/Pi_b the proper-time offset of the
geodesic slice from the comoving one, constant once dR/dt = 0; zeta_S differs from the uniform-density zeta
at order (k/aH)^0; (iv) the reader's first-order zeta is -R + k^2 L_inf/3: the threading term is a constant
mode of the determinant, of relative size eps1 (k/aH)^2 at injection.

Ensemble [DERIVED from noise_draws.md eq. (1)]: c_n = Re(T_n) A_n + i Im(T_n) B_n with A, B independent unit
complex Gaussians, so c_n is a circular complex Gaussian with <|c_n|^2> = |T_n|^2; modes of the hemisphere are
independent. The estimator Delta^2_hat(bin) = mean over the N_b hemisphere modes of the bin and the M members
of 4 pi |n|^3 |c_n|^2 has mean = mean of 4 pi |n|^3 |T_n|^2 and variance sum_n (4 pi |n|^3 |T_n|^2)^2/(N_b^2 M)
(exponential statistics), relative error 1/sqrt(N_b M) when the bin is narrow.

## Entry 1 (09:30 CST): predictions for the theory-only check (`th1_check.py`, processors, no simulation)

Cases: sr (`sr_stochastic_draws`, 32 cells, tlim 8.44), m0 (`usr_stochastic_draws`, 32 cells, tlim 10.5),
m1 (`pbh_caseI_p1e-3`, band n <= 16 as on a 64-cell mesh).

- **P-TH1-1 (closed form against core's twin, continuum symbols).** Largest relative difference of the
  transfer functions of dphi, zeta_S, dK and R (floor 1e-3 of the largest value on the shell) over all shells
  on the axes and diagonals and 40 times: below 1e-6 in all three cases. Refuted above 1e-4 (then the
  derivation of the T kick is wrong).
- **P-TH1-2 (zeta_S is not zeta).** |zeta_S|/|R| at N_f: sr 0.03 to 0.2 (H falls by eps1 x 8 = 8 per cent);
  m0 0.02 to 0.1 (H falls to 0.952); m1 below 0.02 (eps1 <= 1.5e-3). tau_0 = dphi/Pi_b changes by less than
  1e-2 over the last e-fold for |n| <= 4 in every case. Refuted if |zeta_S|/|R| > 0.5 anywhere at N_f.
- **P-TH1-3 (threading term).** |k^2 L/3|/|R| at N_f: sr 1e-3 to 1e-2 (eps1 = 0.01 at injection); m0 below
  1e-2 for the first shell (eps1 = 1.3e-2 at N*) and far smaller for shells that enter during USR; m1 below
  1e-3. Refuted if above 0.05 anywhere.
- **P-TH1-4 (uniform density against comoving).** |zeta_ud + R|/|R| falls as (k/aH)^p with p = 2.0 +- 0.2
  for k/aH < 0.1 in sr; in m0 and m1 the slope is 2 outside the USR stage [ESTIMATE; during USR the ratio of
  the decaying to the constant mode changes the count]. Reported per shell; refuted in sr outside 1.8 to 2.2.
- **P-TH1-5 (first-order reader).** At N_f: N_phi/(-H/Pi_b) = 1 within 1e-3 in sr and m1; the momentum part
  (N_Pi dPi + N_K dK) below 1e-3 of zeta in sr and m1; reader power over the power of R within 2e-2 of 1 in sr
  (the threading term) and 2e-3 in m1. m0 at N_f = N* + 10: within 5 per cent (Track E: the slice N_f = 13 was
  too early by 3.8 per cent in variance for a one-patch reference; here the end surface is two e-folds later).
- **P-TH1-6 (window).** Changing the sharpness 5 -> 10 or sigma 1 -> 2 changes R and zeta_1 at N_f by less
  than 1e-6 (sr) but dphi and zeta_S by more than 1e-3 for some shell (the T offset is window dependent).
  Refuted if dphi and zeta_S are window independent to 1e-6 (then T is not what I think it is).
- **P-TH1-1b (an exact identity found while waiting for the lane, before any run).** From the closed form,
  d(dphi/Pi_b)/dt = (dR^>/dt)/H exactly (the source drops out), and therefore

      zeta_S(t) = -H(t) int_{t*}^{t} eps1 R^> dt' - (H(t)/H*) Psi(t*) + k^2 L(t)/3      (all k, first order).

  zeta_S is the accumulated -int eps1 R dN, not a curvature perturbation of interest: in a USR stage (eps1 -> 0)
  it stops growing while R grows. Prediction: the quadrature of the right-hand side agrees with zeta_S of the
  closed form to 1e-7 (floor as in P-TH1-1); for m1, |zeta_S|/|R| at N_f is below 1e-3 at the peak shell
  (sharpening P-TH1-2's "below 0.02"). Refuted above 1e-5.

## Entry 2 (09:50 CST): predictions for the NR comparisons (before any member runs)

Members are plain NR members of the release source (core-v0.13). The card lane and the card queue have no
running holder at this hour (both pending), so the ensembles at 32 and 64 cells run on the processor lane with
the serial release build `.work/build_cpu_v13/src/athena` (same source, one rank; 8 members at a time, 8
cores); the existing 128-cell card members of the M1 agent (`orch-20261204-135738-3535433`) are read as they
are. Each member is reduced at once to the Fourier coefficients of its source modes (`th1_reduce.py`) and its
dumps are deleted (output budget). Quantities: `ens` = binned ensemble power against the theory mean in units
of the theory's standard error (z); `paired` = with the member's own draws, sum|c_NR - c_lin|^2/sum|c_lin|^2
(resid^2) and sum|c_NR|^2/sum|c_lin|^2 (ratio), free of sample variance.

**Run A, slow roll** (`sr_stochastic_draws`, 32 cells, n^2 <= 64, tlim = 8.44, dump_dt = 0.25, seeds
20270001 to 20270016). Amplitude: R of order 6e-5 L^(-3/2) per mode.
- **P-TH1-7.** All exit 0. Paired resid of dphi, dPi and zeta_1 below 1e-3 in every |n| bin at every dump
  (expected 1e-5 to 1e-4: time step and second order). zeta_S and dK are O(eps1) quantities; resid below 1e-2.
  Ensemble: chi^2 per bin-dump within 1 +- 0.5 for each field (dumps are correlated), max |z| < 4.5.
  Full reader against the first-order reader transfer at N_f: resid below 1e-3.
  Refuted: any paired resid above 1e-2 for dphi or zeta_1 (a wrong term in the linear system or a wrong
  convention shows as order one).

**Run B, M1 at P_max = 1e-3** (`pbh_caseI_p1e-3_n128` with 64 cells, one 64^3 MeshBlock, noise_nmax2 = 256,
30 dumps, seeds 20270001 to 20270016): the band is 0.25 to 4 k_p. sigma_zeta about 0.04.
- **P-TH1-8.** All exit 0. Ensemble spectra of dphi and zeta_1 agree with theory at every dump: chi^2 per
  bin-dump 1 +- 0.5, max |z| < 4.5 (second-order shifts of the power are of order sigma^2 = 2e-3, below the
  estimator's error of 1.2 to 20 per cent per bin).
  Paired resid of zeta_1 and dphi at N_f: 0.005 to 0.08 for 3 <= |n| <= 8 (second order, f_NL sigma), larger at
  |n| = 1, 2 where the linear power is 4e-3 of the peak (0.05 to 1: mode coupling of the peak into weak modes).
  zeta_S: the linear value is of order 1e-3 R; I expect its paired resid to be at least ten times that of
  dphi, possibly of order one (second-order terms of the determinant are not suppressed by eps1): the variable
  where linear theory fails first.
  Reader at N_f: skewness of the full reader 0.05 to 0.08 (map of the M1 journal: 1.5 sigma = 0.064), of the
  first-order zeta_1 |skew| < 0.02 (16 members of 64^3 with few peak modes: error about 0.01 to 0.02); paired
  resid of the full reader against the first-order transfer 0.01 to 0.05.
  Refuted: chi^2 per bin-dump above 2 for dphi or zeta_1, or paired resid above 0.2 at the peak bins.

**Run C, amplitude sweep** (paired; deck of run B, seeds 20270001 to 20270004, noise_mode_scale = 0.01, 0.1,
0.3, 1, 2, 3.162, 5; scale^2 x 1e-3 = peak power 1e-7 ... 2.5e-2 in the SAME background as P_max = 1e-3; and
M0 `usr_stochastic_draws` at 32 cells, scale 0.01, 0.1, 0.3, 1).
- **P-TH1-9.** M1: paired resid of zeta_1 and dphi at fixed N proportional to the scale: log-log slope
  1 +- 0.15 between 0.1 and 3.16 for 3 <= |n| <= 8; at scale 0.01 below 2e-3; (ratio - 1) proportional to
  scale^2. The 10 per cent departure (resid = 0.1 at the peak bin, N_f) is reached between scale 2 and 5
  (peak power 4e-3 to 2.5e-2). The departure appears first at the end of USR and in the bins far from the peak.
  M0: at scale 0.01 resid below 1e-2 through USR; at scale 1 (power of order one after USR) resid of order
  one after N = 6 or a guard stop. Refuted: slope outside 0.7 to 1.3, or resid at scale 0.01 above 1e-2.

**Existing 128-cell members** (M1 agent; seed 20261204 at four amplitudes, seeds 20261205-7 at 1e-2; 8 dumps).
- **P-TH1-10.** At P_max = 1e-3: paired ratio of zeta_1 over |n| <= 16 at N_f within 3e-3 of 1 (the M1 agent
  measured 0.9989 for |c|^2/|X_q|^2 with the continuum shell factor; with the mesh symbols and the member's
  draws it must be closer to 1 than the sample scatter); paired resid 0.01 to 0.08. Amplitude scaling across
  1e-3 ... 1e-2 at the same seed: resid proportional to sqrt(P_max) within 30 per cent (the backgrounds differ).

## Entry 3 (10:15 CST): first outcomes (two failures of mine), and a change of plan for run B before it runs

- **The first registered theory check FAILED to finish** (`orch-20261204-152829-d38ea83`, stopped by me after
  10 min with no case done). Cause, found in an unregistered debug pass (`scratch/orch/tmp/pbh-th1`, not a
  result): core's twin with Theta evolved (`z4c = True`) and continuum symbols has Theta = 0 up to rounding, and
  its integrator's relative tolerance on that noise stalls the step (190 s for 93 modes to t = 2; 0.3 s without
  Theta). Repair: an absolute tolerance 1e-9 of the smallest mode amplitude in `mesh_transfer`, and the
  continuum comparison of the check runs the twin without Theta (identical in the continuum, where the
  constraints hold). The same debug pass printed, before the registered run, closed form against twin at
  t = 2 for four shells of sr: 4e-15 to 3e-11. P-TH1-1 was written before it and stays as written.
- **A debug member showed the processor build is too slow for run B as planned**: 1.47e4 zone-cycles/s at 32
  cells with 1054 source modes (2.2 s per cycle: the mode synthesis without a Fourier library dominates). Run A
  (32 cells, 172 cycles) costs 6.5 min per member and stays on processors. A 64-cell member with 8.5e3 modes
  would take hours. Also the reducer first failed on the system Python (no scipy): it now uses the worktree
  environment. **Run B and the M1 part of run C therefore go to the card queue at the deck's own 128 cells**
  (band n <= 32, 30 dumps, 0.022 card-hours per member measured by the M1 agent, plus the reduction on the
  card's processor): B = 16 seeds at P_max = 1e-3; C = scales 0.01, 0.1, 0.3, 2, 3.162, 5 on seeds 20270001-4;
  D = the decks of P_max = 2e-3, 5e-3, 1e-2 on seeds 20270001-4. Coefficients are kept for |n|^2 <= 256
  (bins |n| <= 16; 8.5e3 modes); predictions P-TH1-8 and P-TH1-9 stand as written with those bins (the
  estimator's error per bin is unchanged: it depends on the mode count of the bin and on M). Budget: 52 members,
  about 3 card-hours with the reduction, 0.2 GB kept per ten members (dumps deleted after reduction).
  The M0 sweep (32 cells) stays on processors.
- **P-TH1-11 (decks of the other amplitudes, D).** Paired resid of zeta_1 at N_f in the peak bins grows as
  sqrt(P_max) within 30 per cent from 1e-3 to 1e-2, and agrees within 30 per cent with the same peak power
  reached by noise_mode_scale on the 1e-3 background (scale 3.162 against the 1e-2 deck): the departure from
  linear theory is set by the amplitude, not by the small change of the background.

## Entry 4 (09:50 CST): outcome of the theory-only check (run `orch-20261204-154327-14358ec`, exit 0)

Third registered try. The second (`orch-20261204-153903-21be9f8`) also stalled and was stopped: my closed form
used an absolute tolerance of 1e-30 on quadratures that start at zero; now 1e-13 of the smallest mode
amplitude. (Clock note: the times of entries 0 to 3 above were my guesses and run about 25 min fast; the
order of the entries and of the runs is as written. Times from here on are read from the machine.)
Numbers in `results/th1_check.json`; figures `fig/fig_gauge_{sr,m0,m1}.png` (m1 seen: the orange
(H/Pi) dphi line lies on the black R line; zeta_S and psi are flat at 1e-13 for |n| = 1 and off the bottom
of the axes for |n| = 4, 16 until dK rises at the end; the legend covers part of the first panel).

- **P-TH1-1**: sr PASSED (2e-7 to 6e-7). m0 and m1 FAILED the stated 1e-6 (largest 1.2e-5, in zeta_S and dK,
  which are 1e-5 of R there, so the absolute tolerances of the two integrations show); the refutation level
  1e-4 is not reached. The derivation of the T kick stands.
- **P-TH1-1b**: PASSED: identity to 1.4e-9 (sr), 6e-10 (m0), 9e-7 (m1); |zeta_S|/|R| at the m1 peak shell
  8.2e-6 (< 1e-3).
- **P-TH1-2**: sr PASSED (0.067 to 0.084). m1 PASSED (2.4e-5 at |n| = 1, 8e-6 above). **m0 FAILED**: I
  predicted 0.02 to 0.1 from the fall of H (to 0.952); measured 5.4e-5 (|n| = 1) down to 1e-7 (|n| = 8). My
  estimate ignored that zeta_S is int eps1 R dN (P-TH1-1b, written later): eps1 falls to 1e-12 while R grows,
  so the weight is at early times where R is small. tau_0 drift: 2e-5, 5e-4, 2e-4: PASSED.
- **P-TH1-3**: PASSED: threading term 3.9e-3 to 5.2e-3 (sr), 1.4e-5 to 4e-7 (m0), 3.7e-6 to 3e-8 (m1).
- **P-TH1-4**: sr PASSED (slopes 2.001). m1: 2.83 at |n| = 1, 1.87 at |n| = 2, 3, 1.96 to 2.00 above. m0:
  -1.2 to 1.6: not gradient suppressed. Reason found after the run [DERIVED]: zeta_ud + R = (dR/dt)/(3H)
  exactly; the second mode of R, alive through USR, is k independent (m0 at N_f: 2.5e-5 for every n).
- **P-TH1-5**: the statement "N_phi/(-H/Pi) = 1 within 1e-3" FAILED: 0.9955 (sr), 0.9954 (m0), **0.875 (m1)**;
  the momentum part is 0.4 per cent (sr, m0) and 12.5 per cent (m1) of zeta, not below 1e-3. The sum is what
  I should have predicted: reader + R over R = 5.2e-3 in sr (equal to the threading term to 3e-6), 2e-5 (m1),
  3e-5 (m0) at N_f; 2e-4 and 5e-4 one e-fold earlier. Reader power over R power: 0.990 to 1.007 (sr; passed
  the 2e-2), 0.99996 to 1.0 (m1; passed), 1.00002 to 1.00006 (m0; passed).
- **P-TH1-6**: the part on dphi and zeta_S PASSED (they are window dependent: dphi 3.7 per cent, zeta_S 42 per
  cent in sr for s = 10; order one for zeta_S in m0, m1). The part "zeta_1 changes by less than 1e-6" FAILED:
  6.4e-3 (s = 10) and 9.2e-3 (sigma = 2) in sr; it is the threading term k^2 L/3, which is window dependent.
  R itself: below 2e-12 (sr), 2e-8 (m1, tolerance).
- Mesh against continuum (amplitude of zeta_1 at N_f): 32 cells: 2e-8 (|n| = 1) to 4.0e-3 (|n| = 8); 64 cells:
  1e-9 to 2.7e-3 (|n| = 16), 5.7e-5 at |n| = 8.

## Entry 5 (09:52 CST): processor fallback for M1 while the card queue has no worker (before these runs)

The 13 card tasks (`30-th1-B1..4`, `31-th1-C-sc*`, `32-th1-D-p*`) are in the queue; no card worker is running
(the three node jobs and the A100 lane are pending). So that the comparison through USR does not wait for
them, the same comparisons run on the processor lane at 32 cells (band n <= 8: the peak n_p = 4 has 8 cells
per wavelength; 146 cycles; about 10 min per member), from the same M1 deck with
`mesh/nx*=32 meshblock/nx*=32 scalar_field/noise_nmax2=64 scalar_field/dump_dt=0.2386993423114`:
- **B32**: P_max = 1e-3, seeds 20270001-16. Prediction P-TH1-8 as written (bins |n| <= 8; at 32 cells the mesh
  twin differs from the continuum by 0.8 per cent in power at |n| = 8, which the twin includes).
- **C32**: noise_mode_scale 0.01, 0.3, 3.162, 10 on seeds 20270001-4. Prediction P-TH1-9 as written; in
  addition at scale 10 (peak power 0.1, sigma_zeta 0.43): paired resid of zeta_1 above 0.3 at the peak, or a
  guard stop.
- **M0-32** (`usr_stochastic_draws`, 32 cells, tlim 10.5): scale 0.01 on seeds 20270001-8 (the ensemble through
  the long USR stage of M0 at an amplitude where R0 must hold: chi^2 per bin-dump 1 +- 0.5, paired resid of
  zeta_1 and dphi below 1e-2), and scales 0.1 and 1 on seeds 20270001-4 (P-TH1-9, M0 part).

## Entry 6 (10:08 CST): first NR outcomes: the existing 128-cell M1 members (run `orch-20261204-155032-0e2bc64`)

Reduction of the M1 agent's seven card members (dumps read only; coefficients for |n|^2 <= 256, 8538 modes, 8
dumps) and comparison with the mesh transfer functions and the members' own draws. All numbers at N_f
(N - N* = 7.16), all bins |n| <= 16 together unless stated:

| deck | members | paired resid dphi | paired resid zeta_1 | ratio - 1 (zeta_1, max over bins and dumps) | full reader against first-order transfer: resid | zeta_S resid | dK resid |
|---|---|---|---|---|---|---|---|
| 1e-3 | 1 | 1.48e-4 | 1.48e-4 | 1.3e-4 | 1.32e-2 | 1.27e-2 | 1.33e-2 |
| 2e-3 | 1 | 1.76e-4 | 1.77e-4 | 1.6e-4 | 1.87e-2 | 1.69e-2 | 1.88e-2 |
| 5e-3 | 1 | 2.18e-4 | 2.19e-4 | 2.0e-4 | 2.98e-2 | 2.27e-2 | 2.97e-2 |
| 1e-2 | 4 | 3.48e-4 | 3.50e-4 | 1.3e-4 | 4.60e-2 | 3.03e-2 | 4.55e-2 |

- **P-TH1-10**: the ratio part PASSED (within 3e-3 of 1: it is within 2e-4 in every bin at every dump, ten
  times closer than the 0.9989 the M1 agent got against the continuum shell factor without the draws).
  **The resid part FAILED, in the direction I did not expect**: I predicted 0.01 to 0.08 (second order,
  f_NL sigma); measured 1.5e-4 to 3.5e-4, and it does not scale as sqrt(P_max) (2.4 for a factor 3.16 in
  amplitude; a floor near 1.3e-4 that does not depend on the amplitude, to be identified with the scale
  0.01 members). On the NR slice the field is linear through USR to a few 1e-4 even at P_max = 1e-2.
  Reason [JUDGEMENT, after the fact]: the M1 potential is quadratic through USR and after (Wands dual,
  V''/H^2 constant: M1 journal P-M1-7), so the field equation is linear, and gravity feeds back at order
  eps1 (1e-3 to 1e-8). The non-linearity of zeta is in the reader's map, not in the state: the full reader
  differs from the first-order transfer by 1.3e-2 to 4.6e-2, and THAT scales as sqrt(P_max) (3.5 for 3.16).
- zeta_S and dK: resid 1e-2 to 5e-2 over all bins and up to 0.67 in single bins; ensemble z of zeta_S up to
  11 (1e-3) and 17 (1e-2): as predicted in P-TH1-8, the linear value (8e-6 of R) is swamped by second order
  at these amplitudes.
- Ensemble z of dphi, zeta_1 (one member, 16 bins, 7 dumps): chi^2 per bin-dump 0.77, max |z| 2.2.

Incident (mine): at 10:02 I edited `th1_ensemble.sh` in place while two registered runs were executing it
(bash reads a script incrementally). Restored byte for byte from git within a minute, before either run
left its loop; the edited version is `th1_ens.sh`. Their member logs are checked below for damage.

## Entry 7 (10:26 CST): outcome of run A and of B32 part 1 (analysis run `orch-20261204-161950-760a171`); a prediction added before C32

Run A (`orch-20261204-153909-3ead31a`, slow roll, 16 members at 32 cells, all exit 0, 34 dumps) and B32 part 1
(`orch-20261204-155415-af1bf3b`, M1 P_max = 1e-3 at 32 cells, seeds 20270001-4, all exit 0, 31 dumps).

**P-TH1-7 (run A): FAILED as written, in one corner; passed elsewhere.**
- Paired resid of dphi and zeta_1 from N = 2 to N_f: 3e-6 (|n| = 1, 2, 3), 1.2e-5 (4), 1.07e-4 (6), 2.35e-4
  (8); constant in time after the window has passed; all bins together 5.4e-5; power ratio - 1 = 2.5e-5.
- The first dump (N = 0.29): 4e-5, 1.7e-4, 3.1e-4, 3.5e-4, 1.1e-3, **1.9e-2** for |n| = 1 ... 8. The last two
  are above my 1e-3, the last above my refutation line of 1e-2. There the mode is under the leading edge of
  the window: its linear amplitude is 3e-5 of its final one (W = 2e-8 for |n| = 8). I do not count this as a
  wrong term in the linear system (a wrong term shows in every bin and stays), but the prediction as written
  is refuted and I did not foresee it. Candidates: the code's time step on a source that grows as e^{10 N}
  (0.49 per step) against the twin's adaptive integration, or second order from the modes already open.
  The scale-0.01 members of C32 decide between them for M1 (below).
- zeta_S and dK: resid equal to that of dphi within a factor 3 (7e-6 to 2.3e-4 at N_f): PASSED (< 1e-2).
- Ensemble: chi^2 per bin-dump 2.06 (dphi), 2.05 (zeta_1), 1.76 (zeta_S), 2.04 (dK), max |z| 2.7. The
  chi^2 part FAILED my 1 +- 0.5. With 12 members it was 1.23. The 34 dumps of one bin are one number after
  the window (the spectrum freezes), so the effective count is 6 bins: z at N_f = +1.9, +1.0, -0.3, -1.3,
  -2.1, +0.3, chi^2 = 11.7 for 6, p = 0.07. I should have predicted per bin at one dump. Not evidence against
  the variance formula; B32 (16 members) and the card ensemble test it again.
- Full reader against the first-order transfer at N_f: resid 3e-6 to 2.35e-4 per bin, 5.4e-5 together:
  PASSED (< 1e-3). At this amplitude (sigma_zeta = 2e-5) the reader is its first-order part.
- One point at N_f: skew +0.003 +- 0.031, excess kurtosis -0.096 +- 0.035 (32768 cells, 16 members; the
  kurtosis of a field with 578 modes in a box is not that of an infinite ensemble: 2.7 sigma, noted).

**B32 part 1 (4 members; P-TH1-8 is judged when all 16 are in):** paired resid of dphi, zeta_1 at N_f 2.3e-4 to
2.8e-4 for |n| <= 6 and 3.9e-4 to 4.5e-4 at |n| = 8, reached at the end of USR (1.0e-4 at N = 0.25, 1.7e-4 at
N = 1.7, 2.5e-4 from N = 3.6 on); the full reader 7.2e-3 to 1.5e-2 (together 1.12e-2); zeta_S 4e-3 to 1.6e-2;
dK 7.7e-3 to 1.6e-2. The same picture as the 128-cell members (entry 6). My P-TH1-8 expectation "paired resid
of zeta_1 0.005 to 0.08" has already failed in the same way as P-TH1-10.

**P-TH1-9b (added before C32 and the card sweep run; P-TH1-9 stays as written and is expected to fail).**
From entries 6 and 7: resid^2 of zeta_1 at N_f = floor^2 + (c x scale)^2 with floor about 2.4e-4 at 32 cells
(1.4e-4 at 128) independent of the amplitude and c about 1e-4.
- scale 0.01 and 0.3: resid of zeta_1 and dphi at N_f within a factor 1.5 of the scale-1 value, bin by bin
  (the floor is numerical: time step, table). If instead it falls in proportion to the scale, the 2.4e-4 is
  second order and my reading of entry 6 is wrong.
- The resid at the first dumps under the window edge (|n| = 8: 2e-3) is the same at scale 0.01 within a
  factor 1.5 (time step) - or falls by 100 (second order).
- scale 3.162 and 10: zeta_1 resid 3e-4 to 6e-4 and 6e-4 to 3e-3 at the peak bins: the state stays linear to
  better than 1 per cent at peak power 0.1 (sigma_zeta = 0.36). All members complete (no guard stop).
- Full reader against the first-order transfer, all bins together: 1.1e-2 x scale within 30 per cent for
  scale >= 0.3 (3.5e-3, 3.5e-2, 0.11); at scale 0.01 it is the floor (2e-4 to 4e-4). Its power ratio - 1
  grows as scale^2: 5.6e-4 x scale^2 within a factor 2 (5.6e-3 at 3.162, 5.6e-2 at 10).
- zeta_S and dK: resid proportional to the scale (7e-5 to 2e-4 at scale 0.01 unless the floor is higher).
Refuted: zeta_1 resid above 2e-2 at scale 10, or a reader resid that does not grow with the scale.

## Entry 8 (11:50 CST): M0-32 launched (prediction of entry 5 stands, with one addition)

B32 part 2 (`orch-20261204-172228-0419988`, seeds 20270005-12), C32 part 1 (`orch-20261204-173135-82282a9`,
scales 3.162 and 10) and part 2 (`orch-20261204-174033-d419491`, scales 0.01 and 0.3): all 24 members exit 0.
Not yet analysed. B32 stops at 12 members (seeds 1-12), not 16: the lane hour is spent on the sweep instead.
M0-32 now: scales 0.01 and 1, seeds 20270001-4 (scale 0.1 dropped for time). Entry 5's prediction stands
(scale 0.01: resid of zeta_1, dphi below 1e-2; scale 1: order one after N = 6 or a guard stop). Addition after
entries 6, 7 [before the run]: M0's potential is an inflection point, not quadratic, so unlike M1 I still
expect the STATE to leave R0 at scale 1 (power of order one): zeta_1 resid above 0.1 at N_f. If it stays
below 1e-2 there too, the "quadratic potential" reason of entry 6 is not the reason.
Incident (mine): stopping my own waiting driver with a pattern match also killed the shell issuing it; only
my own processes were affected, no run was in progress.

## Entry 9 (12:20 CST): outcomes of B32, C32, M0-32 (analysis run `orch-20261204-180615-8868063`); rule changes

Rule changes received 12:00 and 12:05 (delta/port 67c865014, 92938caf9): no registered run output is deleted;
`ulimit -c 0` before every run. Done: `th1_reduce.py` no longer deletes dumps (changed before the M0 members
reached their reduction, so the M0 dumps are on disk; the dumps of run A, B32 and C32 had already been deleted
by my own reducer before the rule); `th1_ensemble.sh` (used by my 13 queued card tasks) sets `ulimit -c 0` and,
because kept 128-cell dumps would be about 105 GB against my 50 GB limit, keeps the 30-dump cadence only for
the first card ensemble (8 GB) and writes 8 dumps for the other twelve (2.3 GB each; 36 GB in all).
`th1_ens.sh` (processor batches) gets `ulimit -c 0` for any later run; the batches already run did not have it
(no core file was written: checked below).

All numbers at N_f, 32 cells, bins |n| = 1, 2, 3, 4, 6, 8 (unit shells, the last two are the shells 5-6, 7-8).

**P-TH1-8 (B32, 12 members, runs `orch-20261204-155415-af1bf3b` + `orch-20261204-172228-0419988`):**
- All exit 0: PASSED. Ensemble dphi, zeta_1: chi^2 per bin-dump 0.97, max |z| 1.9; z at N_f = -0.1, +1.8,
  +0.6, -0.8, -1.5, +0.2: PASSED (and not refuted).
- Paired resid of zeta_1: 3.2e-4, 2.8e-4, 2.8e-4, 2.7e-4, 1.7e-4, 3.9e-4 (all bins 2.67e-4). **FAILED**: I
  predicted 5e-3 to 8e-2, and more at |n| = 1, 2. No enhancement in the weak bins.
- zeta_S: resid 1.1e-2 over all bins, 40 times that of dphi; ensemble max |z| = 8.3: PASSED ("at least ten
  times", "the variable where linear theory fails first").
- Skewness: full reader +0.062 +- 0.019 (predicted 0.05 to 0.08: PASSED), zeta_1 +0.007 +- 0.019 (PASSED).
  Full reader against first-order transfer: 7.4e-3 to 1.6e-2 per bin, 1.18e-2 together (predicted 0.01 to
  0.05: PASSED for the total and the bins above |n| = 3, just below at |n| <= 3). Power ratio - 1 = +9.2e-4.

**P-TH1-9 (written before any run): FAILED** for the state: the resid of zeta_1 is not proportional to the
scale and never reaches 0.1 (2.7e-3 at scale 10). The M0 part FAILED: no order-one resid at scale 1 (I had the
M0 amplitude wrong: sigma_zeta = 0.066 at scale 1, not order one).

**P-TH1-9b (C32, 4 seeds per scale; runs `orch-20261204-174033-d419491`, `-173135-82282a9`, scale 1 = seeds
1-4 of B32):**

| scale | sigma_zeta (lin) | zeta_1 resid, all bins | zeta_1 per bin (1, 2, 4, 8) | full reader resid | reader power ratio - 1 | reader skew | zeta_S resid | dK resid |
|---|---|---|---|---|---|---|---|---|
| 0.01 | 3.6e-4 | 9.9e-5 | 7.8e-5, 2.5e-5, 2.5e-5, 3.7e-4 | 1.49e-4 | -5e-5 | -0.007 +- 0.045 | 2.1e-4 | 2.2e-4 |
| 0.3 | 0.0108 | 1.18e-4 | 1.1e-4, 7.3e-5, 7.5e-5, 3.7e-4 | 3.35e-3 | -2e-5 | +0.008 +- 0.045 | 3.3e-3 | 3.5e-3 |
| 1 | 0.0360 | 2.40e-4 | 2.8e-4, 2.3e-4, 2.4e-4, 3.9e-4 | 1.12e-2 | +5.6e-4 | +0.044 +- 0.045 | 1.09e-2 | 1.15e-2 |
| 3.162 | 0.1139 | 7.10e-4 | 8.5e-4, 7.3e-4, 7.6e-4, 5.1e-4 | 3.58e-2 | +7.0e-3 | +0.157 +- 0.048 | 3.44e-2 | 3.63e-2 |
| 10 | 0.360 | 2.73e-3 | 3.0e-3, 2.7e-3, 2.9e-3, 1.9e-3 | 0.130 | +8.3e-2 | +0.58 +- 0.07 | 0.109 | 0.115 |

- "scale 0.01 and 0.3 within a factor 1.5 of the scale-1 value": **FAILED** (factor 2.4 and 2.0 below; per
  bin |n| = 2, 4 a factor 9). So the 2.4e-4 at scale 1 is NOT all floor: the state has a second-order part,
  resid^2 = floor^2 + (c scale)^2 with floor 1.0e-4 (2.5e-5 at |n| = 2 to 4, 3.7e-4 at |n| = 8: the time
  step and the mesh) and c = 2.2e-4 (2.2e-4, 6.9e-4, 2.2e-3 predicted at scales 1, 3.162, 10 against 2.2e-4,
  7.0e-4, 2.7e-3 after removing the floor). The alternative I wrote down ("falls in proportion to the scale:
  my reading of entry 6 is wrong") is half right: entry 6's "floor near 1.3e-4" was second order plus floor.
  The state's second order is c/sigma = 6e-3 sigma_zeta, fifty times below the reader's 0.31 sigma_zeta.
- First dump, under the window edge, |n| = 8: 0.154, 7.0e-3, 2.0e-3, 1.1e-3, 1.0e-3 at scales 0.01 ... 10.
  **Neither of my two candidates**: the resid FALLS as the amplitude rises, about as 1/scale: an absolute
  error (rounding of phi of order one in double precision against a mode amplitude 1e-5 of the final one),
  with a time-step part of 1e-3 under it. The same explains the 1.9e-2 of run A (smallest amplitude of all).
- scale 3.162: zeta_1 at the peak bins 7.3e-4 to 8.5e-4, predicted 3e-4 to 6e-4: FAILED by 30 per cent.
  scale 10: 1.9e-3 to 3.0e-3, predicted 6e-4 to 3e-3: PASSED. All 16 members complete: PASSED. Not refuted
  (zeta_1 resid at scale 10 is 2.7e-3 < 2e-2).
- Full reader, all bins: 3.35e-3, 1.12e-2, 3.58e-2, 0.130 against 1.1e-2 x scale = 3.4e-3, 1.1e-2, 3.5e-2,
  0.11: PASSED (within 30 per cent; 16 per cent above at scale 10). At scale 0.01: 1.5e-4, the floor: PASSED.
  Power ratio - 1: 7.0e-3 and 8.3e-2 at scales 3.162 and 10 against 5.6e-3 and 5.6e-2: PASSED (factor 2).
- zeta_S and dK proportional to the scale: PASSED (3.3e-3 ... 0.11; 2.1e-4 at scale 0.01).
- Estimate from the M1 map zeta = -2 ln(1 - zeta_G/2) on a Gaussian field [ESTIMATE, mine, after the fact]:
  resid = sigma/(2 sqrt 2) = 3.8e-3, 1.27e-2, 4.03e-2, 0.127; power shift 0.625 sigma^2 = 7e-5, 8.1e-4, 8.1e-3,
  8.1e-2; skew 1.5 sigma = 0.016, 0.054, 0.171, 0.54. Measured resid is 0.88 to 1.02 of it.

**M0-32 (run `orch-20261204-174919-978c8ef`; scales 0.01 and 1, 4 seeds; tlim 10.5, USR from N = 3.0 to 6.5):**
- scale 0.01: resid of zeta_1 3.9e-4 (|n| <= 4) to 5.2e-4, all bins 4.76e-4; dphi 1.35e-4: PASSED (< 1e-2).
  Ensemble chi^2 0.88, max |z| 1.9.
- scale 1 (sigma_zeta = 0.066): resid of zeta_1 3.9e-4 to 5.2e-4, all bins 4.76e-4: THE SAME as at scale 0.01
  to three digits. My addition of entry 8 ("above 0.1") FAILED. By the rule I wrote there this does not
  support the quadratic-potential reason, but the test did not discriminate: with M1's c the second order at
  sigma = 0.066 would be 4e-4 times (0.066/0.036) = 4e-4, and M0 shows less than 1e-4 of amplitude-dependent
  part. So the state of M0 is linear to better than 1e-4 at sigma_zeta = 0.066, through 3.5 e-folds of USR.
- The 4.76e-4 is amplitude independent and coherent (power ratio - 1 = +9.2e-4 = twice the resid, the same in
  every bin, built between N = 5 and 7.7): a 4.6e-4 difference of the growth through USR between the code's
  time step and the twin. A floor, to be confirmed by a member at half the time step (not run).
- Full reader against first order: 4.8e-4 (scale 0.01), 6.4e-4 (scale 1): the reader's own second order at
  sigma = 0.066 is 4.3e-4 = 6.5e-3 sigma, against 0.31 sigma in M1. Skew of the reader +0.024 +- 0.014, of
  zeta_1 +0.022. M0 at this amplitude is Gaussian in state and reader.
- zeta_S and dK at scale 0.01 in both models: the ensemble z is up to 146 (M1) and 33 (M0) at early dumps,
  where their linear values are below the rounding of chi and K; not a physical departure.

**P-TH1-11 (card decks D at 128 cells)**: not run (no card worker since 09:40); the existing single members
(entry 6) are the only data: zeta_1 resid 1.5e-4, 1.8e-4, 2.2e-4, 3.5e-4 at P_max = 1, 2, 5, 10 e-3.

Card-hours used by TH-1: 0. Processor: about 4.5 core-hours of lane time in 6 member runs.
