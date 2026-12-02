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

(Filled in from run kb-20261202-..., see JOURNAL b68-2 for the prediction.)
