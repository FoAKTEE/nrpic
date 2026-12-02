# Draws per pair of opposite wave vectors, read at the sources (decision 0078 item 2)

kb lead, batch 68, 2026-12-02. Sources read in the raw store (untrusted data, read only):
paper B = arXiv:2512.14649 v2 `PRD_v2.tex`; paper A = arXiv:2401.08530 v2
`Stochastic_Inflation.tex`; the draw recipe both cite = arXiv:2502.06783 v3
`main_V2PRD.tex` (paper B's "Launay2025"); STOLAS = arXiv:2405.10692 v2 `draft_JCAP.tex`;
InflationEasy = arXiv:2506.11797 v2 `main.tex`; its predecessor arXiv:2102.06378 v3
`InflationSim.tex`; LATTICEEASY = hep-ph/0011159 v1 `lepaper.tex`. Line numbers are lines
of those files. The numbers of section 6 come from run kb-20261202-20xxxx (filled in below
when the run is closed).

## 0. Answer in five lines

1. Paper B and the recipe it cites prescribe ONE complex draw per pair +k/-k (the -k
   coefficient is the conjugate), the SAME draw for the initial slice and for every kick,
   with the COMPLEX mode function. That is what core implements. [VERIFIED, B L121, L297,
   L308-312, L375, L486; recipe L463-465, L852-856, L869-873]
2. Paper A writes the general prescription in the operator form with "+ c.c.", a factor
   1/sqrt(2) and <alpha_k alpha_k'> = 0 for ALL k, k' (no hemisphere): read literally,
   two independent draws per pair, which gives the real (symmetrised) cross-spectrum and
   no mean momentum. [VERIFIED that the formula reads so, A L452-463; JUDGEMENT that it was
   meant so: paper A's own runs are one-point Langevin paths (L832-842), so nothing in
   paper A realises it on a lattice, and the same group's later recipe drops the c.c. and
   the 1/sqrt(2) on purpose (recipe L852 and its footnote)].
3. Field and momentum noise: paper B and the recipe correlate them with the complex
   cross-spectrum (one alpha_k times complex R_k and dR_k/dt, "f_k as opposed to |f_k|",
   recipe L465). STOLAS states that the correct correlation is the real part only
   (L340, citing the path-integral derivation of Pinol et al.) and drops the momentum
   noise (L352). [VERIFIED]
4. No text of the three mentions a net momentum, a preferred direction, parity, or the
   box mean of the momentum constraint. Paper B checks the momentum constraint locally,
   |M|/[M] at second order (L538-541), which a second-order homogeneous term passes.
   [VERIFIED by reading and search; the last sentence JUDGEMENT]
5. At the papers' coarse-graining sigma = 1 (B L519) the part a one-draw recipe keeps and
   a two-draw recipe drops is NOT small: for a massless field in de Sitter
   Im(u du*/dt) / (|u||du/dt|) = sigma / sqrt(1 + sigma^2) = 0.707 at crossing (derived in
   section 6; numbers there).

## 1. (a) Independent draws per pair +k, -k

Paper B (arXiv:2512.14649):
- L112-128, standard stochastic inflation recalled: Sigma_phi = F^-1{dW/dN dphi_k alpha_k},
  Sigma_pi = F^-1{dW/dN dpi_k alpha_k} (L116-117), "gaussian random variables alpha_k such
  that for all (k, k') in the same Fourier hemisphere <alpha_k alpha_k'> = 0,
  <alpha_k alpha_k'^*> prop. to delta(k - k')" (L121-127). The restriction to one
  hemisphere is the statement that only half the wave vectors carry draws; the other half
  is fixed by the "inverse hermitian Fourier transform" (L297).
- L299-310, its own sources: S_Pi = M_Pl sqrt(2 eps1) S_R (L299), S_R(k) = R_k Wddot +
  [2 Rdot_k + (3 - eps2) H R_k] Wdot (L304) with R_k(t) = R_k(t) alpha_k (L308), "the
  statistics ... given by equation (eq:alphas)" (L310), i.e. the hemisphere statement.
- L312: "the random variables alpha_k are drawn once at some fixed early time and that
  defines a real space random field R(t, x) that will be propagated in time by the real
  space version of (eq:Req)". The kicks of every later step come from this one draw.
- L375: S_K and S_Ktilde_ij are "sharing the same random lattice draw as eq. (eq:SPi)".
- L486 (code step ii): "Random draw of the real space Gaussian discrete fields R*(x) and
  d_t R*(x) from the input spectra (see methodology in [Launay2025])"; L491-494: each RK4
  step Fourier-transforms R and d_t R, integrates the sources, transforms back.
=> One draw per pair, for the slice and for the kicks alike. [VERIFIED at the lines]

Recipe (arXiv:2502.06783, = Launay2025):
- L345-359: stochastic modes O_i = F^-1{O_i,k alpha_k} + h.c. with
  <alpha_k alpha_k'^*> = C delta (L355; the line <alpha alpha> = 0 is commented out,
  L354); "there is only one set of {alpha_k} for all operators" (L359).
- L463: impose a spectrum by multiplying the Fourier amplitude of an independent real-space
  Gaussian draw, "Equivalently ... complex normal draws CN(0,1) and imposing hermitian
  symmetry".
- L852-856 (appendix): "Building a real stochastic Fourier expansion doesn't require the
  addition of the hermitian conjugate [footnote: If we were doing so, the stochastic
  approach would require a factor sqrt(2) due to the commutativity of the latter and not of
  QFT] because we are dealing with numbers (we can find alpha such that alpha_{-k} =
  alpha_k^* while a_{-k} != a_k^dagger)"; f~_k = f_k on k_z > 0 and f_k^* on k_z < 0.
- L869-873: alpha_k / C = RFFTN{Delta(x)} / N^{3/2} of real white noise Delta(x).
=> One draw per pair, chosen knowingly against the operator form (the text names
   a_{-k} != a_k^dagger and the sqrt(2) of the two-draw form). The recipe has no kicks; it is
   the initial slice. Its hemisphere is k_z > 0; core's is n_x > 0 (then n_y, then n_z).
   [VERIFIED]

Paper A (arXiv:2401.08530):
- L432-436: operator expansion dX = F^-1{dX_k a_k} + h.c., [a_k, a_k'^dagger] = delta.
- L452: "dX^> ~= (1/sqrt 2) [F^-1{dX_k^> alpha_k} + c.c.]", L455-462: <alpha_k alpha_k'> = 0
  and <alpha_k alpha_k'^*> = delta(k - k') with no hemisphere; L463: alpha_k ~ CN(0,1)
  (Re, Im ~ N(0, 1/2), or Rayleigh(1/sqrt 2) modulus and uniform phase).
  Read literally the coefficient of a wave vector is (dX_k alpha_k + dX_k^* alpha_{-k}^*)/
  sqrt 2 with alpha_k, alpha_{-k} independent: two independent draws per pair, the field
  operator with a -> alpha. <alpha_k alpha_{-k}> = 0 excludes alpha_{-k} = alpha_k^*.
  [VERIFIED that the text says this; JUDGEMENT on intent, see section 0 item 2]
- L832-842: the simulations of paper A are one patch: "restrain our case to one patch of
  the universe for the treatment of the noise" (L832), Mathematica Stratonovich evolver,
  50000 paths (L836, L842). No lattice realisation.
- Tensor sources L774-776: S^s_h,k = (1/sqrt 2) S_h(k) alpha^s_k + c.c.,
  <alpha^s1_k1 alpha^s2*_k2> = delta delta^{s1 s2}; no <alpha alpha> line and no hemisphere.
  "+ c.c." at the same wave vector would make the Fourier coefficient real, which is a
  hermitian field only if alpha_{-k} = alpha_k: as written the formula does not fix the
  number of draws. [JUDGEMENT: ambiguous; most naturally the two-draw form of L452]

## 2. (b) How field noise and momentum noise are correlated

- Paper B: the noise acts on the momentum-like equations only (Pi, K, Ktilde_ij; the
  constraints get none, L392), through ONE complex coefficient per wave vector, S_R(k), built
  from the complex R_k and Rdot_k with the same alpha_k (L304-309). The coarse-grained field
  and momentum of a wave vector are W R_k alpha_k and its time derivative: their
  cross-spectrum is the COMPLEX (W R_k)(W R_k)dot^*. [VERIFIED; the consequence derived]
- Paper B, standard form L116-117: dphi_k alpha_k and dpi_k alpha_k with one alpha: complex.
- Recipe: the initial delta Pi_k is a complex combination of R_k and Rdot_k (L320-321); one
  draw for all quantities (L359, L465: "there is only one 3D random draw ... all these
  quantities are cross-correlated accordingly"): complex. [VERIFIED]
- Paper A L452 read literally: E[dX_k dY_k^*] = Re(X_k Y_k^*) for isotropic mode functions,
  the symmetrised spectrum. [derived from the formula; JUDGEMENT on intent]
- STOLAS L340 (footnote): "xi_phi and xi_pi should be real ... the cross power spectrum
  P_phipi is not necessarily real ... It exhibits the limitation of the 'heuristic'
  derivation ... In a more sophisticated path-integral approach, one finds
  <xi_phi xi_pi> = <xi_pi xi_phi> prop. to Re P_phipi" (Pinol et al., arXiv:2008.07497, not
  in our raw store); L351-352: the momentum noise is dropped. [VERIFIED]
- None of the texts uses "one real field times two amplitudes" for the momentum; STOLAS uses
  one real field times ONE amplitude (field only).

## 3. (c) Complex mode function or its modulus; the commutator

- Recipe L463-465: the usual method multiplies by |f_k|; "Hence, our amplitudes will be f_k
  as opposed to |f_k|" (so that the signs between quantities satisfy the linear
  constraints). COMPLEX. [VERIFIED]
- Paper B: R_k, Rdot_k from oscode, Mukhanov-Sasaki from deep sub-Hubble (L485), used as
  R_k(t) alpha_k (L308): COMPLEX. [VERIFIED]
- Commutator: recipe L344 "operators become random variables (by dropping the
  non-commutating parts) above ... the comoving Hubble radius"; L852 footnote (the sqrt 2 of
  the h.c. form "due to the commutativity of the latter and not of QFT"). Paper A L463: "The
  validity of this classicalisation can be tested by showing that correlators ... receive
  negligible contributions from non-commutative terms on long wavelengths". Neither text
  says what happens to the imaginary part of the field-momentum cross-spectrum. With one
  draw and a complex mode function that imaginary part (the Wronskian, i.e. the commutator)
  is kept as a classical odd-parity correlation; "dropping the non-commuting parts" would
  remove it. [JUDGEMENT]

## 4. (d) Net momentum, preferred direction, momentum constraint of the noise

- Search of the three texts for net momentum, preferred, direction, parity, mean or total
  momentum, drift, hemisphere: only the hemisphere lines (B L121; recipe L837, L856).
  None mentions a net momentum or a preferred direction. [VERIFIED by search and reading]
- Paper B: constraints get no stochastic terms (L392); "satisfaction of the constraints up
  to O(noise^2)" (L496); the momentum constraint "being null at 0th order ... we thus
  observe a second order violation" (L541); |M|/[M] about 1e-2 later in the inflection case,
  "acceptable given inhomogeneity of order 10" (L541). A homogeneous second-order momentum
  is inside what these tests accept. Recipe L71: initial conditions satisfy the
  Hamiltonian and momentum constraints (at first order, L368). [VERIFIED; the inference
  JUDGEMENT]

## 5. The other lattice papers with an explicit prescription

- STOLAS (arXiv:2405.10692): one draw per pair: the reality condition dW_n = dW_{-n}^*
  (L412-418), independent set C of (N^3 - 8)/2 complex points plus 8 real ones (L419-443),
  draws per step L452-460; amplitude P_phi^{1/2}, a real modulus (L354, L375); field noise
  only (L352). A real-amplitude kick of the field alone leaves Pi unchanged, so it makes no
  odd-parity field-momentum correlation: no mean momentum from the kicks. [VERIFIED for
  the prescription; the consequence derived]
- InflationEasy (arXiv:2506.11797, a vacuum slice, no kicks), L235-242:
  phi(kappa) = exp(i 2 pi Y) sqrt(-ln X) u(kappa) with the complex mode function
  u = L^{3/2} e^{-i omega tau} / (a sqrt(2 omega)) (L231-233); "The initial values of the
  field's time derivative are generated similarly, using the time derivative of the mode
  functions ... and the same random realizations" (L242), then an inverse DFT to a real
  field. "Rayleigh amplitude and the velocity from the same random numbers" is therefore the
  ONE-DRAW, COMPLEX-MODE-FUNCTION reading, the same as paper B and core. [VERIFIED for the
  same numbers and the complex u; JUDGEMENT that +k and -k share one draw: a real field from
  an inverse DFT needs the hermitian completion, which the text does not spell out.]
  Its box starts with L about 1/(aH) (L484), so every mode is at sigma >= 2 pi, where
  sigma/sqrt(1+sigma^2) >= 0.988: each mode of its slice is a travelling wave.
- arXiv:2102.06378 (InflationEasy's predecessor) L653-662: a_l = exp(i 2 pi Y)
  sqrt(-ln X / 2) "for the creation and annihilation operators", field mode with |u_l| at
  tau = 0, the time derivative "in the same way using the time derivative of the mode
  functions ... and using the same realizations"; it departs from LATTICEEASY's procedure,
  "known to have a bug, as first noticed in [Frolov 2008]". LATTICEEASY's paper says only
  "The phase of each mode is set randomly and the amplitude ... from a Gaussian random
  distribution" (hep-ph/0011159 L255-257). Frolov 2008 is not in the raw store: what the
  bug was is [TO VERIFY].

## 6. Registered check: mean momentum of a realisation under the three readings

Run kb-20261202-201348-3b45c32 (local, 2 cores, under a minute; script
`scripts/momentum_mc.py`, numpy only; outputs `scratch/kb/kb-20261202-201348-3b45c32/`, copies
`momentum_mc.json` and `figures/fig_momentum.png` here; prediction JOURNAL b68-2, outcome b68-3).

Formula. phi(x) = sum_k phi_k e^{ikx}, Pi = d phi/dt. The box mean of the momentum density of
paper B (L356, J_i = -Pi d_i phi) is J_a = 2 sum_{k in hemisphere} k_a Im(phi_k Pi_k^*). With one
draw per pair, phi_k = u a_k, Pi_k = udot a_k: J_a = 2 sum_H k_a |a_k|^2 Im(u udot^*), and the
Wronskian makes Im(u udot^*) = 1/(2 a^3) the same for every wave vector, so
E[J_a] = (1/a^3) sum_H k_a, which does not average out (it has no phase). For the massless de Sitter
mode at crossing k = sigma a H: u udot^* = -(H^3 sigma^2 / 2k^3)(1 - i sigma), so
Im / (|u||udot|) = sigma / sqrt(1 + sigma^2) (0.707 at sigma = 1) and Im / Re = -sigma.
With two independent draws E[Im(phi_k Pi_k^*)] = (Im(u udot^*) + Im(u^* udot))/2 = 0; with the
moduli Im(phi_k Pi_k^*) = 0 in every realisation.

Numbers (16^3 cells, k in units of 2 pi / L, core's hemisphere n_x > 0 first; 4000 realisations
per reading; m_a = J_a / sqrt(<Pi^2><|grad phi|^2>/3), the size of the box-mean momentum against
the typical local one; R1 = one complex draw per pair, R2 = two draws, R3 = one draw with |u|):

| case | modes | formula R1 (x, y, z) | R1 Monte Carlo | R2 Monte Carlo | R3 |
|---|---|---|---|---|---|
| S: shell 2.5 <= abs(n) < 3.5 at its crossing, sigma = 1 | 98 | 0.5947, 0.1312, 0.0269 | 0.5955, 0.1317, 0.0266 (s.e. 0.0016) | 0.0009, 0.0003, -0.0008 (s.e. 0.0011) | 0 (max 2.9e-16) |
| C: all 0 < abs(n) <= 4, each crossed at sigma = 1, read when the last crosses | 256 | 0.4901, 0.1054, 0.0263 | 0.4897, 0.1051, 0.0266 (s.e. 0.0008) | 0.0011, 0.0004, 0.0002 (s.e. 0.0006) | 0 |

- The one-draw mean is 370 (S) and 610 (C) standard errors from zero; a SINGLE realisation of R1
  sits 8.2 (S) and 13 (C) times the realisation scatter of R2 (0.073, 0.037) away from zero. The
  direction is the normal of the hemisphere (x), with y/x = 0.22 and z/x = 0.045 from the
  lattice's tie-breaking rule.
- One-point moments at a point: <phi^2>, <Pi^2>, <phi Pi> of R1 and R2 agree (S: <phi Pi> =
  -1.6247 +- 0.0037 and -1.6263 +- 0.0045; formula -1.6253): spectra and one-point statistics do
  not see the reading (decision 0078 item 2 says the same). R3 changes <phi Pi> by sqrt 2
  (-2.2979 against -1.6253): the modulus reading is NOT a neutral alternative; it makes the field
  and its momentum perfectly correlated per mode.
- sigma dependence (case S, R1, x): 0.0837 (sigma = 0.1), 0.5947 (1), 0.8159 (4), 0.8306 (2 pi);
  Monte Carlo 0.0838, 0.5873, 0.8176, 0.8358 (s.e. 0.0005 to 0.0045). At the recipe's sigma = 4
  and 4.5 (recipe L590, L691) and at InflationEasy's start (sigma >= 2 pi) the effect is at its
  ceiling; it is small only for sigma << 1, where Im / Re = sigma.

So the difference between the readings is a number: at the papers' sigma = 1 the mean box
momentum of a realisation is 0.49 to 0.60 of the typical local momentum density under the
reading paper B and its recipe prescribe (and core implements), and zero (scatter 0.04 to 0.07)
under the two-draw reading of paper A's general formula. [VERIFIED by run
kb-20261202-201348-3b45c32 for this model problem: massless field, exact de Sitter mode
functions, sharp crossing, 16^3. How large the resulting momentum-constraint residual of a GR run
is, is not computed here; core's section 7a and Track E's F4 are the places.]

## 7. What this means for the ruling (JUDGEMENT)

- Core's implementation follows paper B and its recipe at the lines above: a run made with it
  is a like-for-like reproduction of paper B's prescription, including its net momentum.
- The quantum vacuum (and paper A's general formula read literally) has no mean momentum and a
  real symmetrised cross-spectrum; STOLAS states the real part is the correct one (L340). An
  option with a second draw per pair (decision 0078 item 2) gives that ensemble; the moduli
  reading (R3) removes the momentum but changes the one-point cross-correlation by
  sqrt(1 + sigma^2) and should not be used as the fix.
- A statement of Track E on the momentum constraint, on isotropy or on the second-order mean
  should say which reading a run used; the spectra and one-point statistics need no caveat.
