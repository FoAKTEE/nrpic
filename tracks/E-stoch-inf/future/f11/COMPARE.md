# F11: what is compared, how it is read, and what a difference would mean

Track E, package `future/f11` (decision 0058 item F11; PLAN.md F11 and its amendment A-B4). Paper A =
arXiv:2401.08530v2 (`Stochastic_Inflation.tex`, cited `A L<line>`), paper B = arXiv:2512.14649v2 (`B L<line>`);
both read in `kb-data/raw/arxiv/`, nothing of them committed. Labels: [VERIFIED] read at the locator or computed
in a named run; [BACKGROUND] standard result; [JUDGEMENT] our choice; [TO VERIFY] open. Every number has a run
id of `tracks/E-stoch-inf/runs/` or a locator.

Plainly: F11 does NOT solve a Langevin system with gradient terms. It reads the full lattice (all constraints,
all gradients, geodesic slicing) on uniform-field slices, and compares it with paper A's Langevin equations
driven by the same noise, so that the long-wavelength approximation is the only modelling difference that is
not itself measured (section 5).

## 1. Paper A's quantity

Paper A (section V, A L782-875) sets the uniform-field gauge, phi(t, x) = phi_b(t) with the background clock
(alpha_b = 1, A L798), zero shift, and evolves two stochastic variables per patch, the e-folds and the lapse
[VERIFIED, A L798-830]:

- N with d_0 N = -(1/3) alpha K = (1/6) d_0 ln det gamma and N(t0, x) = 0 (definition A L365-366); with the
  long-wavelength Hamiltonian constraint dN/dN_b = sqrt(1 + (alpha^2 - 1)(1 - eps1/3)) (A L806);
- alpha, the lapse of that gauge, d alpha/dN_b = 3 alpha (sqrt(..) - 1) + (-3 + eps1 + eps2/2) alpha (alpha^2 - 1)
  + alpha^3 S (+ alpha^3 <S^2>, an Ito term) (A L825-826), S = S_Pi/(H phidot_b) with the Fourier amplitude of
  S_R/H^2 (A L1035-1037).

The published numbers are the one-point statistics of N - N_b and alpha - 1 over 50 000 independent paths at
N_b = 3, 4, 5, 6 (Figs. 1-4, A L842-869): widths, skewness, excess kurtosis, PDFs with exponential tails. Track E
reproduced them (`repro/langevin/README.md` L82-164, runs E-20261123-021043-d00a314 and -021843-813759b): with
the Ito reading of the printed equations at step 0.01 and the Euler-0.01 background; the Stratonovich reading the
paper names is 8-20 per cent wider. Both are the white-noise, Heaviside-window, sigma << 1 system of A L1040-1076
on the band N_b in [2, 6].

The variable whose statistics are compared is therefore

    dN(x; N_b) = N(x) - N_b on the surface phi = phi_b(N_b), with N = (1/6) ln det gamma,

and alpha(x; N_b) on the same surface. The gradient form R^NL_i/6 = d_i N - (d_0 N/d_0 phi) d_i phi (A L789-790)
equals d_i dN on that surface (section 2.4); the factor 1/6 there does not enter the one-point statistics, which
are paper A's figures.

## 2. The lattice's quantity (the reader, `scripts/ufslice.py`)

### 2.1 Slices from geodesic dumps

A run of this program evolves geodesic slicing with zero shift (lapse 1, `<z4c>` lapse and shift drivers 0;
decks `inputs/pa_*.athinput`): the worldlines x = const are geodesic normals and the coordinate time of a cell is
its proper time [BACKGROUND]. Then d_t phi = Pi and d_t N = -K/3 exactly (scalar_field.md section 2; N = -(1/2)
ln chi since det gt = 1). For a slice phi* = phi_b(t*) of the deck's own homogeneous background (integrated in
`read_run.py` from the deck's phi0, pi0), per cell:

- t_x: the FIRST time at which phi(t, x) = phi*, from the cubic Hermite interpolant through the dumps (nodes phi_k,
  tangents Pi_k), bisection inside the first interval with a sign change;
- N_x = N(t_x) (Hermite, tangents -K_k/3); dN = N_x - N_b(phi*), N_b = ln a_b(t*);
- alpha_x = phidot_b(t*)/Pi(t_x): Z = phidot_b/alpha is the speed of the field along the normals of the slice in
  paper A's gauge (A L814); Pi from a Hermite with tangents d_t Pi = K Pi - V' + D^i D_i phi taken from the dump
  (`pi_dot`); the tilt of the slice adds 1/sqrt(1 - gamma^ij d_i phi d_j phi/Pi^2) (returned separately,
  `alpha_grad`, second order and gradient-suppressed);
- psi_x = dN - (1/4) Lap^-1 d_i d_j (gt_ij - delta_ij) at t_x: the curvature of the slice without the trace of the
  scalar shear, (1/3) Lap E (section 2.3);
- flags: `none` (phi never reaches phi* before the last dump: censored), `backward` (Pi <= 0 at a dump before the
  crossing, or the Hermite slope changes sign inside the crossing interval: the slice is not single-valued),
  `recross` (phi falls below phi* again later).

Also: the separate-universe map from the last dump before t* (`su_map`, the G3 table map written for any
potential) and the gradient form on the dump nearest t* (section 2.4) as diagnostics.

### 2.2 First order

At first order dN on the uniform-field slice is the comoving curvature plus the scalar shear trace:
dN = R + (1/3) Lap E, psi = R exactly [BACKGROUND: R is the curvature perturbation of comoving = uniform-field
slices for one scalar field]. With R^NR of the track (ladder/scripts/ladder_lib.py `curvature`: c[chi]/(2<chi>)
+ (1/4) n n c[gt] + (H_b/Pi_b) c[phi]) one has psi = -R^NR at linear order; this is the lattice test of the reader
(review S8, JOURNAL entry 3, member P32L). In the lattice R^> = W R per mode with gradients and constraints kept
(the window-forcing identity of PLAN.md F9, runs E-20261201-145013-421cae9, -145207-75c14e8).

### 2.3 Threading: the only gauge difference in the quantity itself

The slice phi = phi* is a geometric surface; the lattice and paper A read it identically. N, however, is
integrated along a threading: the lattice's along x = const (geodesic normals), paper A's along the normals of
the uniform-field slices (beta = 0 in that gauge). At first order the difference is (1/3) k^2 (E_phi - E_geo) =
(1/3) int (k^2/a^2) delta t_phi dt per mode, delta t_phi = -delta phi_geo/Pi_b the time shift between the slices:
suppressed by (k/aH)^2 after injection, i.e. a gradient term of the same order as those the long-wavelength
approximation drops, and part of that approximation. The lattice's own (1/3) Lap E_geo is suppressed by eps1 in
geodesic slicing (the trace-free kick is eps1 I_R, scalar_field.md 7.3; eps1 = 3.8e-5 at N_b = 2 and 4e-10 at
N_b = 4, `inputs/deck_info.json`, JOURNAL entry 2); `psi` removes it anyway. At second order the tilt of the
slice enters N through (Dphi)^2/Pi^2 = (k/aH)^2 (delta phi/phi')^2, again gradient-suppressed.

### 2.4 The gradient form (A L789-790)

zeta_i = d_i N - (d_0 N/d_0 phi) d_i phi is a covector field whose value at a spacetime point does not depend on
the slice through that point (only on the threading): on the uniform-field slice it is d_i N exactly
[derivation: change the time function T(x) -> T(x) + dt(x); d_i N and d_i phi change by d_0 N d_i dt and
d_0 phi d_i dt; the combination cancels]. Evaluated on a geodesic dump at time t it is the gradient of dN on the
uniform-field slice only if zeta_i is conserved between t and t_x, which holds for adiabatic (single-clock)
patches and fails in ultra-slow roll. Test TB of the reader (run E-20261202-091726-4fc4af7): for time-shifted
copies of one background R_zeta = Lap^-1 d_i zeta_i equals the uniform-field dN to 3.6e-6; for independent delta
phi, delta Pi in paper A's USR it misses by 0.5-1.0 (relative rms) when the slice is 1-3 e-folds after the dump.
F11 therefore reads the slice; the gradient form is a diagnostic.

### 2.5 Decision 0069

Every statistic of dN or alpha beyond the variance (skewness, kurtosis, tails) is second order in the sources and
depends on the second-order completion of the kicks, which the first-order formalism of both papers does not fix
(decision 0069 item 2). The lattice baseline is the first-order kick (option `noise_kick_consistent` absent);
paper A's own completion is the multiplier alpha^3 of S (A L814 says it is "left undecided"). Section 5 says how
this enters the comparison; every F11 statement of skewness or kurtosis carries this qualifier.

## 3. Error terms of the reader

| Term | Size | Where measured |
|---|---|---|
| Dump cadence (dN): cubic Hermite of phi(t); in USR phi - phi_inf ~ e^{-3Ht}, so the crossing time is off by (Dt^4/384) phi''''/phidot and dN by (27/384) (H Dt)^4 | 1.8e-3, 1.1e-4, 7.0e-6 at dump steps 0.4, 0.2, 0.1 e-fold; order 4.0 | TA, run E-20261202-091726-4fc4af7 (max error within 1.04x of the bound) |
| Dump cadence (alpha): Hermite of Pi ~ e^{-3Ht} with exact tangents: (3 H Dt)^4/384 relative | 1.6e-3 at 0.4, 6.8e-6 at 0.1 | TA; 3.0e-5 where the kink of V'' at phi_c lies in the interval |
| Kink of V'' at phi_c (paper A's potential is C^1 there, A L847): Hermite loses one order in the interval holding it | within the bounds above at 0.1 | TA slice t* = 1 |
| Threading (geodesic vs uniform-field normals) | first order: (1/3) int (k/a)^2 delta t dt, gradient-suppressed; lattice's own Lap E/3 eps1-suppressed | section 2.3; `E3_rms` per slice in read_run.py |
| Tilt in alpha: 1/sqrt(1 - (Dphi)^2/Pi^2) - 1 | second order, gradient-suppressed | `alpha_grad_max` per slice |
| Non-monotonic phi (Pi changes sign): the slice is multi-valued; reader takes the first passage and flags | count reported per slice | TC (exact on hand-made series) |
| Censoring: cells that reach phi* after the last dump | count reported; dN of those cells > t_end - t* (in e-folds) | TA (flag equals the late set exactly); in paper A's tuned scenario cells that lose 1-2 per cent of their speed at N_b = 2 lag by several e-folds (TA, slices 2 and 3: 19-32 per cent of cells with delta Pi/Pi = 0.8 per cent rms) |
| Background label: N_b(phi*) from the deck's homogeneous solution, not the box mean | the box mean of dN (backreaction) reported; central moments compared | read_run.py `dN.mean` |

The censoring is the lattice's counterpart of paper A's capped paths (|alpha| > 50 stopped, A L842 and
`repro/langevin` choice 6): a statistic is compared only after the same censoring (dN beyond t_end - t*) is
applied to the Langevin paths.

## 4. Paper A's scenario on the lattice (`inputs/`, `scripts/make_deck.py`, `scripts/paperA.py`)

- Potential [VERIFIED, A L847]: V = V0 for phi > phi_c = 9.056, V0 [3 (phi/phi_c)^2 - 2 (phi/phi_c)^3] below,
  phi* = 10 at N_b = 0, V0 from the Friedmann constraint with H* = 1e-5, M_Pl = 1 (reduced: judgement of
  repro/langevin README L48-55). As the code's table potential (`potential = table`, cubic Hermite between equally
  spaced rows, athenak/src/scalar_field/scalar_field.hpp L95-115) it is exact: phi_c is a node and V is a cubic or
  a constant on every interval.
- Background [JUDGEMENT]: the tuned one of repro/langevin (dphi/dN* = -2.00817706, crossing of phi_c at N_b =
  3.045; the printed -2.0001 crosses only with Euler steps of 0.01 and stops on the plateau otherwise, README
  L56-61). Our integration: crossing at 3.04496, eps1 = 3.7786e-5, 9.3666e-8, 4.169e-10 at N_b = 2, 3, 4 (JOURNAL
  entry 2).
- Units: G = c = 1, time unit 1/H(N_b = 2), a = 1 at N_b = 2 (t = 0), field flipped (phi_code = -phi_A/sqrt(8 pi))
  so that Pi > 0 as in every tested deck; H_u/M_Pl = 5.726e-6 sets the noise amplitude through the mode file.
- Mode functions at t = 0 [JUDGEMENT]: the exact USR mode with the background's H and eps1 at N_b = 2 (paper A's
  own form, A L1057-1059), since paper A has no state before N_b = 0.
- Box and band: L = 2 pi/sigma, k_min = sigma a H at t = 0, k_max = N k_min/4: modes are injected over
  [2, 2 + ln(N/4)] in N_b (2.08, 2.77, 3.47, 4.16 e-folds at 32, 64, 128, 256 cells: [2, 4.1], [2, 4.8], [2, 5.5],
  [2, 6.2]). Paper A's band is [2, 6]. Window W = (1 + tanh[s ln(sigma a H/k)])/2, s = 5 (B L509-512), sigma = 1
  (paper B) and sigma = 0.1 (paper A's sigma << 1, A L1044).

## 5. Like for like: the references and what each difference means

| Reference | What it is | Same as the lattice | Different |
|---|---|---|---|
| R1 published | paper A's Langevin as printed, white noise of amplitude (3/2pi) H/sqrt(2 eps1) on [2, 6], Heaviside window, sigma << 1; `repro/langevin` | the equations' left-hand side | band, window, sigma, white noise (Ito/Stratonovich), printed background |
| R2 box band, unpaired (`scripts/langevin_r2.py`) | the same equations (A L806, L825-826) without the Ito term, driven by the noise of the box's band and window (coloured: frozen draws, smooth W), 50 000 independent paths with the box's shell covariance | band, window, sigma, background, initial slice | the realisation (sampling) |
| R3 paired (`scripts/langevin_box.py`) | R2 at every cell of the box, driven by the box's own mode amplitudes alpha_n (Philox, the run's seed, dof 0, epoch 0) and started from the box's own initial slice; four variants below | everything but the physics in the last column | gradients, the full Hamiltonian and momentum constraints, the anisotropic sector, threading (2.3) |

Variants of R3 (the same noise field in every one):
- `a3tau`: the separate-universe limit of the lattice in paper A's variables. In geodesic slicing a cell is
  kicked at its proper time tau with the background coefficients at tau, d_tau Pi += (Pi_b/H)(tau) I_R(x, tau);
  mapped to the uniform-field label T (phi = phi_b(T), alpha = d tau/dT) this is paper A's lapse equation with
  m(alpha) = alpha^3 and the noise S_tau = [Pi_b(tau)/Pi_b(T)] xi(x, tau)/(H(tau) H(T)) instead of xi(x, T)/H(T)^2.
- `a3`: paper A's equations as printed, m = alpha^3, noise at the uniform-field clock T.
- `m1`: m = 1 (A L875 leaves the multiplier undecided).
- `lin`: the linearised system (first order).

The chain of differences, each a computation of ours except the first:

| Difference | Is |
|---|---|
| lattice - a3tau | the long-wavelength approximation (gradients, constraints, threading) + numerical error of the lattice and of the reader |
| a3tau - a3 | the clock of the noise: a second-order completion term (decision 0069) |
| a3 - m1 | the multiplier of the noise: a second-order completion term |
| R3 - R2 | sampling (one realisation) |
| R2 - R1 | window, band, sigma, colour of the noise, Ito reading, background |

Sign: the code's mode R (scalar_field.md 7.3, kick d_t Pi += (Pi_b/H) I_R) is +H delta phi/Pi_b in flat gauge, so
the uniform-field e-folds are dN = -R at first order; the lattice confirms it per cell (P32L: corr(psi, W R) =
-0.99999999, JOURNAL entry 3). R3 multiplies every synthesised field by -1 so that it is the same box, not its
mirror (the first R3 run, E-20261202-094046-5df468c, used +1; its ensemble moments are unaffected, its odd
moments flip; JOURNAL entry 8).

Separating the long-wavelength part inside lattice - R3:
1. First order, exactly: the linearised R3 is W R + D_k per mode with D'' + (3 - eps2) H D' = (k/a)^2 W R (proper
   time), D(0) = D'(0) = 0 (`scripts/linear_lw.py`). Run E-20261202-092017-987f334: the long-wavelength
   approximation raises the variance of dN by +18, +28, +34..41, +37..45 per cent at N_b = 3, 4, 5, 6 for sigma = 1
   (32-256 cells), and by +0.15, +0.23, +0.27..0.31, +0.28..0.33 per cent for sigma = 0.1; per shell the excess
   falls from +45 per cent (first modes) to +4 per cent (modes still in the window). Measured paired on the linear
   member P32L (run E-20261202-094824-87ce5fd): R3 `lin` against the lattice, var ratio 1.18, 1.28, 1.41, 1.45 at
   N_b = 3..6 (linear_lw for 32^3: 1.18, 1.28, 1.41, 1.445).
2. Second order: (a) the gradient part scales with sigma^2 (sigma = 1, 0.5, 0.1); (b) the noise completion does
   not scale with sigma, and is bracketed by the variants a3tau, a3, m1 on the Langevin side and, on the lattice
   side, by the release's first-order kick against `noise_kick_consistent` once that option is released and
   checked (decision 0069 items 2(b), 2(c)). A skewness difference lattice - a3tau that changes with sigma like
   sigma^2 is attributed to the long-wavelength approximation; anything else is stated as the sum.
3. Window and band: removed by construction (R2, R3 use the box's window and band). Gauge of the noise at first
   order: none (paper A's sources coincide in all gauges at first order, A L684; the lattice's first-order kicks
   reproduce W R to 2-4e-4 per cell, P32L).

### 5.1 Smallest detectable difference (review item B4)

Three ways to compare, with their floors measured on 32^3 boxes (N_b = 6 unless said):
- Unpaired (lattice boxes against R2 or R1), raw one-box moments: one-box sd of the variance 14, 11, 8.7, 7.5-7.9
  per cent at 32, 64, 128, 256 cells (sigma = 1), of the skewness 0.11, 0.07, 0.05, 0.03-0.055, of the excess
  kurtosis 0.15, 0.09, 0.07, 0.04 (runs E-20261202-092017-987f334 analytic, E-20261202-092429-2dc065f Monte
  Carlo; JOURNAL entry 4). The USR spectrum is flat over the band and the few lowest modes dominate the scatter;
  the sample kurtosis is biased by -6/n_eff (n_eff = 2 var^2/sd(var)^2: -0.05 at 32^3, -0.02 at 128^3). For 16 x
  128^3 the standard errors are 2.2 per cent, 0.013, 0.017; for 2 x 256^3 5.3 per cent, 0.039, 0.031. The sigma = 1
  variance excess (+40 per cent) is visible unpaired; the sigma = 0.1 excess (+0.3 per cent) is not.
- Control variate (one lattice box against R2's ensemble): skew(dN) - skew(W R) of the same box, W R the
  first-order field of the box's draws, which the lattice gives exactly (P32L). Over 40 R3 boxes
  (E-20261202-095654-b761307) its sd is 0.041, 0.014, 0.006 at N_b = 4, 5, 6 for sigma = 0.1 (raw skewness: 0.146,
  0.114, 0.113), and its mean equals R2's ensemble skewness to 0.006 at sigma = 0.1; at sigma = 1 it lies 0.03-0.045
  below R2 (cause open, JOURNAL entry 12). Any multiple of skew(W R) may be subtracted without bias, since the
  first-order field is Gaussian.
- Paired (lattice against R3 on the same box, cell by cell): the realisation cancels. The skewness difference
  lattice - a3tau has sd 0.013, 0.0005, 0.003 at N_b = 4, 5, 6 over three sigma = 1 seeds (section 7.5).

## 6. Criteria fixed now (restating PLAN.md F11 under A-B4 with the numbers above)

- F11-a (first order, gate-capable): on a linear member (noise_mode_scale = 1e-3) psi = -R^NR per cell within 1e-3
  (rms over the rms); the lattice equals the first-order field W R of its own draws per cell within 1e-3; R3 `lin`
  minus the lattice reproduces linear_lw's excess for that box within 0.01 in the variance ratio. Fails: the reader
  is wrong or the lattice is not W R; stop. Held at 32^3 (P32L, section 7).
- F11-a' (where the long-wavelength approximation holds): sigma = 0.1, full amplitude, paired: lattice against
  `a3tau` per cell, rel rms <= 5e-3 and |var ratio - 1| <= 0.01 at N_b = 4, 5, 6 (first-order excess 0.3 per
  cent). A larger difference is reported with its sigma scaling (5.2) and is not attributed to paper A.
- F11-b (new): skewness and excess kurtosis histories of dN and alpha - 1 on the slices N_b = 3 .. 6, lattice and
  R3 (variants a3tau, a3, m1), sigma = 1, 0.5, 0.1, with mesh (32, 64, 128, 256 at the band of each), box (band)
  and realisation dependence (paired seeds); stated as new, with the 0069 qualifier and the attribution rule of
  5.2: lattice - a3tau scaling with sigma^2 is the gradient expansion, a3tau - a3 and a3 - m1 are completions.
- F11-c (against the published system): the control-variate skewness of the lattice boxes (5.1) against R2 of the
  same band, then R2 against R1 (published) for the band [2, 6]: only at 256^3 (band [2, 6.16]), sigma = 0.1.
- Censoring: every statistic is computed on cells and paths with dN <= t_end - t*, and the censored fractions of
  lattice and R3 are reported side by side.

## 7. Results on processors (release core-v0.12 `athena_cpu`, one core per member)

Paper A's tuned scenario, decks of section 4, 32^3 boxes (band [2, 4.08]); every number below has its run in
`JOURNAL.md` and the README table. Second order throughout carries decision 0069: the lattice uses the release's
first-order kick.

### 7.1 Reader and first order (member P32L, noise amplitude x 1e-3)

psi = -R^NR per cell to 1e-4 at the dump times (E-20261202-094141-276887a); the lattice equals the first-order
field W R of its own draws per cell (corr 1.0000, rel rms 2-4e-4 at N_b = 3..6; E-20261202-094824-87ce5fd);
R3 `lin` against the lattice: variance ratio 1.18, 1.28, 1.41, 1.45, linear_lw's 1.177, 1.282, 1.412, 1.445 for
32^3. F11-a holds at 32^3.

### 7.2 sigma = 0.1: the lattice is paper A's system with the proper-time clock, cell by cell (member P32b)

Against `a3tau`: corr 1.00000, rel rms 7e-4, 1.0e-3, 1.4e-3, 1.5e-3 at N_b = 3..6; std of dN 0.1566 against
0.1568 at N_b = 6; skewness 0.552, 0.296, 0.198 on both sides at N_b = 4, 5, 6; the lapse on the slice to rel
rms 0.2-2 per cent. The 64^3 member P64b (band [2, 4.77]; E-20261202-104900-58222bd) repeats it: rel rms 7e-4 to
1.5e-3, skewness 0.569, 0.306, 0.151 on both sides at N_b = 4, 5, 6. F11-a' holds at 32^3 and 64^3 with a margin
of 3 (rel rms) and 10 (variance).

### 7.3 The gradient part: sigma = 1 (three seeds), 0.5, 0.1 (E-20261202-102004-0145499, `fig_attribution.png`)

| sigma | N_b | var(a3tau)/var(lattice) - 1 | first order (linear_lw) | skew lattice - a3tau | skew a3tau - a3 | skew a3 - m1 |
|---|---|---|---|---|---|---|
| 1 | 4 | 0.291 | 0.282 | -0.076 +- 0.013 | -0.108 | +0.266 |
| 1 | 5 | 0.408 | 0.412 | -0.0485 +- 0.0005 | -0.077 | +0.175 |
| 1 | 6 | 0.449 | 0.445 | -0.011 +- 0.003 | -0.066 | +0.167 |
| 0.5 | 4 | 0.068 | - | -0.019 | -0.073 | +0.200 |
| 0.5 | 6 | 0.092 | - | -0.003 | -0.059 | +0.157 |
| 0.1 | 4 | 0.0019 | 0.0023 | -0.0002 | -0.061 | +0.182 |
| 0.1 | 6 | 0.0030 | 0.0033 | +0.0003 | -0.060 | +0.163 |

(+- is the sd over the three sigma = 1 seeds.) At 64^3 (band to N_b = 4.77; P64a, P64b, E-20261202-113208-f406dbc)
the sigma = 1 member gives var excess 0.307, 0.357, 0.438 (first order 0.281, 0.356, 0.437) and skewness lattice -
a3tau -0.090, -0.079, -0.023 at N_b = 4, 5, 6; the sigma = 0.1 member 0.0019-0.0030 and below 4e-4. The variance excess scales as sigma^2.1-2.3 and is first order
to 3 per cent; the skewness difference lattice - a3tau scales as sigma^2.0 (1 to 0.5) and vanishes at 0.1: it is
the long-wavelength approximation (gradients, constraints, threading), and it LOWERS the skewness. The clock
(a3tau - a3) and multiplier (a3 - m1) of the noise do not scale with sigma at N_b = 5, 6 at 32^3; at 64^3 they
are larger and differ between sigma = 1 and 0.1 by 0.15-0.25 (section 7.4).

### 7.4 The completions of the noise (decision 0069; member P32N, level 2)

On the sigma = 0.1 box (P32b's draws) the skewness of dN at N_b = 6 is 0.095 (m1), 0.198 (level-0 lattice =
a3tau), 0.257 (a3, paper A as printed), 0.315 (level-2 lattice, local coefficients; E-20261202-102339-64b934b). The
spread, 0.22, is twenty times the gradient part at sigma = 1 (0.011) and the box-to-box spread of such paired
differences is 0.005-0.016 (seed study). The skewness of dN on uniform-field slices in this scenario is set by
the second-order completion of the noise, not by the long-wavelength approximation; a lattice run decides between
completions only once the completion itself is fixed (decision 0069 items 2(b), 2(c)).
The spread grows with the band: at 64^3 (P64b, band to N_b = 4.77) the skewness at N_b = 6 is -0.44 (m1), 0.151
(lattice = a3tau), 0.446 (a3), and var(a3)/var(lattice) = 1.07-1.10 at N_b = 5, 6: modes that cross the window
after the end of ultra-slow roll meet cells with alpha - 1 of order 0.1 [JUDGEMENT on the mechanism].

### 7.5 What a difference must exceed (B4), measured

| Comparison | Statistic | One 32^3 box | Measured in |
|---|---|---|---|
| unpaired (box against an ensemble) | skewness, N_b = 6 | sd 0.11 (0.05 at 128^3, 0.03-0.055 at 256^3) | E-20261202-092429-2dc065f |
| unpaired | variance | sd 14 per cent (8.7 at 128^3, 7.5-7.9 at 256^3) | E-20261202-092017-987f334, -092429-2dc065f |
| control variate skew(dN) - skew(W R) against R2 | skewness, N_b = 4, 5, 6 | sd 0.041, 0.014, 0.006 (sigma = 0.1); 0.060, 0.018, 0.010 (sigma = 1) | E-20261202-095654-b761307 |
| paired (lattice against R3 of the same box) | skew difference, N_b = 4, 5, 6 | sd 0.013, 0.0005, 0.003 over three seeds (sigma = 1) | E-20261202-102004-0145499 |
| paired, two Langevin variants in one box | a3 - a3tau, N_b = 4, 5, 6 | sd 0.008-0.016, 0.006-0.007, 0.005-0.006 over 40 seeds | E-20261202-095654-b761307 |

Smallest detectable difference (three standard errors of a set of n boxes): unpaired skewness 0.33/sqrt(n) at
32^3 (0.04 for the plan's 16 x 128^3); control variate 0.02-0.18/sqrt(n); paired 0.002-0.04/sqrt(n). The
long-wavelength part (-0.076 at N_b = 4, sigma = 1) is visible paired in one 32^3 box, and so is the level-2
shift (+0.12); unpaired against R1 or R2 neither the sigma = 0.1 variance excess (+0.3 per cent) nor a
gradient skewness of sigma^2 x 0.076 below sigma = 0.3 is visible at any planned size. At sigma = 1 the
control-variate comparison with R2 carries an unexplained offset of -0.03 to -0.045 (JOURNAL entry 12): F11-c is
therefore fixed for sigma = 0.1 only.

### 7.6 Not done

No card run (budget 0). One seed per window at 64^3.
No 128^3 or 256^3 box, so no mesh convergence of the paired differences and no comparison over paper A's full
band [2, 6] (needs 256^3: CARDS.md). The sigma = 1 control-variate offset against R2 is not explained. Excess
kurtosis and the lapse are read and stored (json) but not analysed beyond section 7.2. The level-2 member is one
box at sigma = 0.1 only.
