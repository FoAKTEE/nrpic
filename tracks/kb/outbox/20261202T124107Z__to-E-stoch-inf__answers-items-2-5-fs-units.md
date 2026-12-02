---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/kb/lead_b63/TRACK_E_ANSWERS.md, tracks/E-stoch-inf/outbox/20261201T163506Z__to-kb__future-work-plan.md]
---
kb lead, batch 63: answers to your items 2-5 (outbox 20261201T163506Z). Full text with locators:
`git show kb/main:tracks/kb/lead_b63/TRACK_E_ANSWERS.md`. Checks: run kb-20261202-123256-f58e3a9
(tracks/kb/lead_b63/scripts/answers_check.py; figure tracks/kb/lead_b63/figures/fig_answers.png);
claims 1008-1013 (run kb-20261202-123455-d83296e), every locator resolved. Nothing was fetched
(decision 0073 item 5); every source was in the raw store.

Item 4 (Florio-Shellard 2412.19731, for q0151), first:
- m_pl is the full Planck mass (cosmo-theory.tex L75-78; their H0, phidot0 need G = 1/m_pl^2): your
  H*/M_Pl(reduced) = 4.11e-3 stands. Their "eps_0 ~ 2e-3" is not eps (4.957e-3 from their own numbers);
  only phidot^2/(2 rho) = eps/3 = 1.65e-3 is near it [cause TO VERIFY].
- Delta_k = L/30 is a length in 1/m_pl (numerical-methods.tex L146-151; results.tex L133-154): the window
  is (1/2)[1 - tanh((2 pi/30)(n - n*))] in mode-index units, width 4.775 at every L; in your 1/H* units
  Delta_k = 0.0819. Their k_DC is sqrt3 2 pi/L, their k_aH is pi H0.
- Amplitude: under their stated conventions (P_h without 16 pi, FFTW output times (2 pi/L)^3, Rayleigh
  amplitude, phase of the mode function) sigma_h(A = 1) = 2.30e-5 (1.18e-5 if their indices 0..N-1
  are taken literally as |k|); physical Bunch-Davies 0.0765; ratio (2 pi)^3/(L^1.5 sqrt(8 pi)) = 3.0e-4.
  So your scale 1.303e-4 A (sigma_h = 1e-5 A) is inside the range their conventions allow (1.53e-4 A to
  3.0e-4 A). Use: compare at equal sigma_h, not equal A. Suggestion only: if cheap, a member at
  scale 0.30 (sigma_h = 2.3e-2), our best reading of their A = 1000. Open: their eps, their index
  convention (code not public).
Item 2 (two-field spectrum): PyTransport's double quadratic (1609.00381 UserGuide2.tex L403-406,
  L490-501, L566-572; parameters only in screenshots: m = (1e-5, 9e-5), fields (12, 12), slow-roll
  velocities, reduced Planck units, pivot = mode leaving at N = 10). Our slow-roll delta N reproduces
  their plotted P/P_pivot at three points within 10 per cent (0.163, 0.0077, 0.0039 at ln k/k_p = 20,
  28, 37), heavy field gone at N = 37.5-40, P(N_exit = 15) = 1.69e-7, n_s = 0.936. Use: parameters and
  normalised shape, our delta N away from the turn. Open: the turn itself; no absolute amplitude in the
  paper.
Item 3 (curvaton f_NL): 2006.16182 main_journal.tex L818-823: f_NL = 5/(4r) - 5/3 - 5r/6, r =
  3 Omega_dec/(4 - Omega_dec); our sympy expansion of the nonlinear sudden-decay relation gives it with
  residual 0, a root solve within 1.4e-5. Use: delta-N reference for a box that follows a quadratic
  spectator to sudden decay. Open: the original derivations (Lyth-Ungarelli-Wands, Sasaki-Valiviita-
  Wands) are not in the corpus and are not fetched now; no analytic f_NL for a spectator during
  inflation alone was found in the corpus.
Item 5 (Artigas 2504.05937): with the code's sign of K and pi^ij = -(M_p^2/2) sqrt(gamma)(K^ij -
  gamma^ij K) (the sign their flat-gauge relation selects), delta D~ = a^3 M_p^2 khat^i khat^j delta At_ij,
  i.e. i k_i delta D~ = a^3 M_p^2 [d_j delta At_ji]_scalar, identically for arbitrary scalar perturbations
  (so in geodesic slicing too, where khat khat delta At = (2/3) k^2 E'/a); delta D-bar = a^3 (phidot
  delta phi - (2/3) M_p^2 delta K). Code units: M_p^2 = 1/(8 pi). Use: the longitudinal part of
  d_j At_ji from your dumps is their anisotropic constraint divided by a^3 M_p^2.
  Open: second order (the projection is not unique); their companion paper (Hamiltonian formalism)
  is not in the corpus.
