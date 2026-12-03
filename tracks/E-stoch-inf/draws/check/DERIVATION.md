# One draw per pair or two independent draws: own derivation (second agent)

Track E helper `draws/check`, batch 74, 2026-12-03. Written and committed BEFORE reading core's
derivation (`tracks/core/JOURNAL-noise-draws.md` entry 2), the interface text
`coord/INTERFACES/noise_draws.md` and the source `scalar_field_draws.cpp`. What I had read before
writing: decision 0080 item 2 (one paragraph that states core's result in two lines), the
knowledge base's reading of the papers (`origin/kb/main:tracks/kb/lead_b68/DRAWS.md`) and the
lead's `stage/DRAWS.md` and `draws/JOURNAL.md`. The algebra below is my own; section 9 lists
where it goes beyond or against those texts. Labels: the algebra is checked by a Monte Carlo in
`scripts/mc_derivation.py` (section 10); until that run it is [JUDGEMENT]. [VERIFIED] after it:
run E-20261203-222116-6e4a389, every formula of sections 3-5 and 9 items 5-6 met (JOURNAL entry 1).

## 1. Set-up and notation

Periodic box of side L, volume V, wave vectors k = 2 pi n / L. A real field and its Fourier
series, phi(x) = sum_k phi_k e^{i k.x}, with phi_{-k} = phi_k^* (reality). H is a hemisphere:
one wave vector of each pair {k, -k}, k != -k (the self-conjugate vectors k = 0 and the Nyquist
corners, 2k = 0 on the lattice, are treated in section 8). s(k) = +1 on H, -1 on -H.

Linear quantities. Every first-order quantity Q of the lattice (phi, the momentum Pi, the
conformal factor, K, the traceless curvature, R, ...) is, in the quantum theory,

    Q^(x) = sum_k [ a_k Q_k(t) e^{ik.x} + a_k^dagger Q_k(t)^* e^{-ik.x} ],   [a_k, a_k'^dagger] = delta_kk',

with one annihilation operator per wave vector (per quantum mode and polarisation when there
are several; section 7) and a complex mode function Q_k(t). For a scalar quantity built with
real, parity-even operators (time derivatives, real coefficients H, eps, the window W and its
derivatives, k^2, k_i k_j / k^2) the mode function depends on |k| only: Q_{-k} = Q_k. A quantity
with an odd number of spatial derivatives has Q_k = i k_j q_k with an isotropic q_k (section 6).
The Fourier coefficient of the operator at k collects a_k and a_{-k}^dagger:

    Q^_k = a_k Q_k + a_{-k}^dagger Q_{-k}^*.                                          (1.1)

Field u_k = phi_k-mode, momentum p_k = Pi_k-mode. Wronskian: u p^* - u^* p = 2 i Im(u p^*) = i w,
w real and the same for every k when Pi is the canonical momentum (w = 1 for Pi = a^3 phi_dot
in a normalisation with the volume absorbed). Coarse-grained (windowed) coefficients
U = W u, P = (momentum of the windowed field); W real.

Quantum two-point functions (vacuum): <Q^_k R^_k'^dagger> = delta_kk' Q_k R_k^*, the same for k
and -k; its imaginary part Im(Q R^*) is the commutator (for (phi, Pi): w/2), EVEN in k.

## 2. The two classical ensembles

A classical real field must satisfy <A_{-k} B_{-k}^*> = <A_k B_k^*>^*: the imaginary part of a
classical cross-spectrum is ODD in k. Neither ensemble can reproduce the even, commutator part.

(i) One complex draw per pair (paper B as printed; one alpha_k ~ CN(0,1), <|alpha|^2> = 1,
<alpha^2> = 0, independent over k in H):

    Q_k = Q_k(t) alpha_k  (k in H),        Q_{-k} = Q_k(t)^* alpha_k^*.               (2.1)

(ii) Two independent draws per pair (the operator form with a -> alpha, a_{-k}^dagger ->
alpha_{-k}^*, alpha_k iid CN(0,1) over ALL k, and the factor 1/sqrt 2 that keeps the power):

    Q_k = [ Q_k(t) alpha_k + Q_{-k}(t)^* alpha_{-k}^* ] / sqrt 2   for every k.      (2.2)

(2.2) is real (Q_{-k} coefficient = conjugate of Q_k coefficient) for every quantity, and it is
a fixed random superposition of two complex solutions of the linear equations, so linear
evolution keeps it in the form (2.2) with the evolved mode functions.

## 3. Mode by mode

For k in H and two scalar quantities A, B with mode functions a = A_k(t), b = B_k(t):

| | (i) pair | (ii) independent |
|---|---|---|
| <A_k A_k^*> (power) | \|a\|^2 | (\|a\|^2 + \|a\|^2)/2 = \|a\|^2 |
| <A_k A_k> (pseudo-power) | 0 | 0 |
| <A_k B_k^*>, k in H | a b^* | Re(a b^*) |
| <A_{-k} B_{-k}^*> | (a b^*)^* | Re(a b^*) |
| cross-spectrum | Re(a b^*) + i s(k) Im(a b^*) | Re(a b^*) |
| rank of the 2x2 covariance of (A_k, B_k) | 1 (B_k = (b/a) A_k in every realisation) | 2; determinant Im(a b^*)^2 |
| coherence \|<A B^*>\|^2/(<\|A\|^2><\|B\|^2>) per mode | 1 | cos^2 arg(a b^*) |

For (phi, Pi) the determinant in (ii) is (w/2)^2: the per-mode Gaussian of (ii) has the area of a
minimum-uncertainty state, the per-mode Gaussian of (i) is degenerate (a line in phase space).
In both, each single quantity A_k is circular complex Gaussian with variance |a|^2, so the
distribution of |A_k|^2 (exponential, mean |a|^2) and every moment of one quantity are the same.

## 4. At a point and at a separation

Same-point covariance of two scalar quantities: <A(x) B(x)> = sum_k <A_k B_k^*>, summed over k
and -k:

    (i)  sum_{k in H} [a b^* + (a b^*)^*] = 2 sum_H Re(a b^*);    (ii) sum_all Re(a b^*) = 2 sum_H Re(a b^*).

Equal. So var(phi), var(Pi), cov(phi, Pi) at a point, and every one-point moment of any linear
combination of parity-even quantities, have the same expectation (the one-point distribution
is the same Gaussian).

At a separation r (two-point correlation function, also at unequal times t1, t2 with a = A_k(t1),
b = B_k(t2)):

    C_AB(r) = <A(x) B(x+r)> = sum_k <A_k B_k^*> e^{-i k.r}
    (i)  = C_AB^(ii)(r) + 2 sum_{k in H} Im(a b^*) sin(k.r)                               (4.1)
    (ii) = sum_k Re(a b^*) cos(k.r),

so the two ensembles differ by a part ODD in r: C_AB(r) - C_AB(-r) = C_AB(r) - C_BA(r) is
4 sum_H Im(a b^*) sin(k.r) in (i) and zero in (ii). An auto-correlation at equal times (A = B,
t1 = t2) has Im(a a^*) = 0 and is the same in both; an auto-correlation at unequal times
(the same field at t1 and t2) differs, because Im(A_k(t1) A_k(t2)^*) is in general not zero.

Derivatives at a point pick up the odd part: with one spatial derivative,

    <B d_j A>(x) = - d/dr_j C_AB at r = 0:   (i) -2 sum_H k_j Im(a b^*)  [sign: see (5.1)];   (ii) 0.

Every same-point bilinear with an ODD number of spatial derivatives (a homogeneous vector or
odd-rank tensor built from two first-order fields: Pi d_i phi, K d_i chi, phi d_i d_j d_l Pi, ...)
has a non-zero expectation in (i) along the hemisphere and zero in (ii). With an even number of
derivatives (grad phi . grad phi, d_i phi d_j Pi) the expectation is the same.

## 5. The box-mean momentum density

With J_i = - Pi d_i phi (paper B's sign; the code's momentum variable decides the overall sign
and a power of the lapse and a), the box mean is

    <Pi d_i phi>_box = sum_k i k_i phi_k Pi_k^* = -2 sum_{k in H} k_i Im(phi_k Pi_k^*),     (5.1)
    J_i,box = 2 sum_{k in H} k_i Im(phi_k Pi_k^*).

Per realisation (exact for the first-order fields): with U, P the coarse-grained coefficients,

    (i)  Im(phi_k Pi_k^*) = |alpha_k|^2 Im(U P^*)
    (ii) Im(phi_k Pi_k^*) = Im(U P^*) (|alpha_k|^2 - |alpha_{-k}|^2)/2 = Im(U P^*) Re(xi_k eta_k^*)   (section 7)

Mean and variance (|alpha|^2 is exponential: mean 1, variance 1; Re(xi eta^*) has mean 0,
variance 1/2):

    (i)  E[J_i] = 2 sum_H k_i Im(U_k P_k^*),      Var[J_i] = 4 sum_H k_i^2 Im(U_k P_k^*)^2;          (5.2)
    (ii) E[J_i] = 0,                              Var[J_i] = 2 sum_H k_i^2 Im(U_k P_k^*)^2.

In (i) E[J] points along sum_H k Im(U P^*): it depends on the CHOICE of hemisphere (with the
hemisphere n_x > 0, then n_x = 0 and n_y > 0, then n_x = n_y = 0 and n_z > 0, E[J_x] carries a
half-shell sum, E[J_y] a plane, E[J_z] a line), so (i) is a family of ensembles labelled by the
hemisphere, statistically homogeneous but not isotropic and not parity-invariant. Its signal to
noise in one realisation is E[J_x]/sd[J_x] = sum_H k_x I_k / (sum_H k_x^2 I_k^2)^{1/2} with
I_k = Im(U_k P_k^*), which grows as the square root of the number of modes; for I_k the same on
a shell it is sum_H n_x / (sum_H n_x^2)^{1/2}. Over S realisations the mean is
E/(sd/sqrt S) away from zero in (i).

For the canonical momentum and the unwindowed mode, Im(u p^*) = w/2 for every k; after the
kicks the windowed coefficients carry Im(U P^*) = W^2 w/2 plus terms in W dW/dt (the kick of the
field), so the formula must be evaluated with the coefficients the code actually synthesises.
Between kicks, linear evolution conserves Im(phi_k Pi_k^*) for the canonical pair (the
Wronskian), so the box-mean momentum is deposited by the kicks and the slice and then kept.

Expected box-mean momentum per unit of its scatter after several shells: the knowledge base's
0.59 (one shell at sigma = 1) and core's "23 of its scatter" are of this form (not recomputed here).

## 6. What a kick inherits

A kick adds over a step the increment of the windowed mode: in the first-order form
dphi_k = (dW/dt) u_k alpha_k dt, dPi_k = (dW/dt) p_k alpha_k dt (and in paper B's second-order
form a source S_R(k) = R_k W_ddot + [2 R_dot_k + (3 - eps2) H R_k] W_dot on the R equation,
S_Pi, S_K, S_Ktilde from the same R_k, R_dot_k). Each kick coefficient c_Q(t) of a quantity Q is
a REAL linear combination of u_k(t), u_dot_k(t) (real W, its derivatives, H, eps, k^2), so

    (i)  kick of Q at time t:  c_Q(t) alpha_k                                               (6.1)
    (ii) kick of Q at time t:  Re c_Q(t) xi_k + i Im c_Q(t) eta_k

with the SAME (xi_k, eta_k) for every step, every stage of the integrator and every kicked
quantity (field, momentum, K, conformal factor, traceless curvature). Then the accumulated
first-order field is Re(int c) xi + i Im(int c) eta, which is (ii) of the integrated coefficient
because integration is real-linear: the power of the integrated kick is |int c|^2 in both. If
instead a new eta were drawn for each step, the accumulated imaginary part would be a sum of
independent pieces with variance sum_n (Im c_n)^2 != (sum_n Im c_n)^2: the power of the mode
would be WRONG (and different between steps of different size). If different quantities used
different eta (or the role of xi and eta swapped between quantities), the per-mode
cross-correlation of those quantities would lose its real part too.

Unequal-time correlation of the kicks of one mode: (i) Wdot1 Wdot2 u(t1) u(t2)^*, (ii)
Wdot1 Wdot2 Re[u(t1) u(t2)^*]: the "noise" of (ii) is correlated in time with the real part of
the unequal-time correlator only.

Imaginary Fourier multipliers. For a quantity with an odd number of derivatives, Q_k = i k_j q_k
(e.g. a longitudinal vector built from a scalar), (2.2) gives Q_k = i k_j [Re q xi + i Im q eta]:
the split must be applied to the ISOTROPIC scalar coefficient q (or to any coefficient built from
it with REAL multipliers) and the imaginary multiplier applied afterwards. Splitting the
coefficient after the multiplier, Re(i k q) xi + i Im(i k q) eta = i k [Re q eta + i Im q xi], is a
valid (ii) field ALONE but uses (xi, eta) in the opposite roles from the scalars: its
cross-correlation with them is wrong. Real multipliers (k_i k_j / k^2 - delta_ij / 3 of the
scalar-induced traceless curvature, a Poisson solve) commute with the split.

## 7. (ii) as the first draw unchanged plus one new draw

For k in H write beta = alpha_{-k}. Then (2.2) for a scalar quantity is
Q_k = [Q alpha + Q^* beta^*] / sqrt 2. With Q = Q_r + i Q_i:

    Q_k = Q_r (alpha + beta^*)/sqrt 2 + i Q_i (alpha - beta^*)/sqrt 2 = Q_r xi_k + i Q_i eta_k,   (7.1)
    xi = (alpha + beta^*)/sqrt 2,  eta = (alpha - beta^*)/sqrt 2.

xi and eta are independent CN(0,1): <xi xi^*> = <eta eta^*> = 1, <xi eta^*> = (1 - 1)/2 = 0,
<xi eta> = <xi xi> = <eta eta> = 0 (jointly Gaussian, so uncorrelated = independent). Since the
law of (ii) depends only on the law of (xi, eta), one may take xi_k = alpha_k, THE EXISTING
DRAW, unchanged, and eta_k a new CN(0,1) draw per k in H, independent of alpha and of every
other draw:

    (ii) = Re(Q_k) alpha_k + i Im(Q_k) eta_k  on H,  conjugate on -H.                        (7.2)

Because eta is circular, i eta has the law of eta: "Re(Q) alpha + Im(Q) eta" is the same
ensemble, provided the same convention is used for every quantity. Consequences:
- the power: E|Q_k|^2 = Q_r^2 + Q_i^2 = |Q|^2 exactly, IF E|eta|^2 = E|alpha|^2 (= 1) and eta is
  independent of alpha. A draw with E|eta|^2 = 2 (real and imaginary parts each N(0,1) instead of
  N(0,1/2)) or the operator form without the 1/sqrt 2 would change the power;
- a constant phase of the mode function (Q -> e^{i theta} Q for every quantity at once) leaves
  both ensembles unchanged in law, but changes WHICH realisation of (ii) is paired with a given
  realisation of (i) through (7.2): the correlation of the two members of a seed,
  E[Q^(i) Q^(ii)*] = Q Q_r, has real part Q_r^2, a convention-dependent number. Paired
  differences between the ensembles at one seed are therefore only partly correlated, by an
  amount set by the phase of the code's mode functions at the kick times;
- the control eta = alpha gives Re(Q) alpha + i Im(Q) alpha = Q alpha: (i) exactly, up to the
  rounding of a different order of operations;
- the realisation of (ii) can be read back from the first-order fields: with phi_k = u_r xi +
  i u_i eta and Pi_k = p_r xi + i p_i eta (u, p the coarse-grained coefficients at that time),
  the 2x2 system has determinant -Im(u p^*) = -w/2 x W^2 != 0, so (xi_k, eta_k) are recoverable
  per mode, and xi_k must equal the pair run's alpha_k = phi_k^(i) / u_k at the same seed.

## 8. Several quantum modes, polarisations, self-conjugate modes

Several fields: phi_I = sum_alpha [a^alpha_k u_I,alpha + ...]: one (xi^alpha, eta^alpha) per wave
vector and quantum mode alpha; eta^alpha independent over alpha. The split uses Re and Im of the
whole mode matrix column u_.,alpha with one eta^alpha for all fields I. Tensor modes: with real
polarisation tensors e^s_ij(k^) and e^s(-k^) = sum_s' R_ss' e^s'(k^) (R real orthogonal: the TT
subspace depends on the line, not the sign), the operator form gives per polarisation amplitude
h^s_k = Re(h_k) xi^s + i Im(h_k) eta^s (the orthogonal R maps an iid circular pair to another): one
new draw per polarisation, independent over s, the same for h_ij, its momentum and every kick of
At_ij. In (i) the tensor sector carries its own box-mean momentum (the gravitational-wave
analogue, 2 sum_H k_i Im(h^s_k hdot^s_k^*) summed over s, weighted as the code's stress), zero
in (ii).

Self-conjugate vectors (2k = 0 on the lattice): the operator form gives Q_k = sqrt 2 Re(Q alpha),
one real number per mode with variance |Q|^2 and covariance Re(a b^*): the same as (ii) of the
other modes; (i) has no natural form there (a complex draw cannot be its own conjugate). An
implementation must either exclude these modes (window zero at k = 0 and on the Nyquist
corners) or give them sqrt 2 Re(Q alpha) in both ensembles.

## 9. What stays different between (i) and (ii), beyond the box-mean momentum

Two-point functions in expectation (every item zero in (ii), non-zero in (i) when the relative
phase is not zero; all odd under the parity k -> -k and dependent on the hemisphere):
1. the imaginary part of every equal-time cross-spectrum of two quantities that are not in
   phase: (phi, Pi), (phi, R_dot), (R, K), (phi, conformal factor) after kicks with different
   phases, the tensor amplitude and its momentum; equivalently the part odd in r of their
   cross-correlation function, C_AB(r) - C_BA(r) = 4 sum_H Im(a b^*) sin(k.r);
2. the imaginary part of every UNEQUAL-time spectrum, also of one field with itself,
   <phi_k(t1) phi_k(t2)^*>: the odd part of <phi(t1, x) phi(t2, x + r)>;
3. one-point expectations of same-point bilinears with an odd number of derivatives (section 4):
   the box mean of the momentum density and of the momentum constraint at second order, and its
   tensor analogue; local vectors of that kind (a dipole of Pi d_i phi) have a mean in (i);
4. everything built from those at higher order: nonlocal second-order terms that couple one
   field to the gradient of another (the second-order tensor source built from d_i phi d_j phi is
   even, but its ensemble mean pairs modes at unequal times and acquires the odd part of item 2:
   this is how the isotropy of the mean second-order TT power can depend on the ensemble).

Not a two-point function but different, and measurable in one realisation per mode:
5. the per-mode coherence of (A_k, B_k): exactly 1 in (i) (Pi_k / phi_k = p/u in every
   realisation), cos^2 arg(a b^*) in (ii) (1/(1 + sigma^2) = 0.5 for a massless field at sigma = 1);
6. the realisation scatter of the cross-power estimator Re(A_k B_k^*): Var = Re(a b^*)^2 in (i),
   Re(a b^*)^2 + Im(a b^*)^2 / 2 in (ii); the correlation of the two power estimators |A_k|^2 and
   |B_k|^2: covariance |a b^*|^2 in (i), Re(a b^*)^2 in (ii). The scatter of |A_k|^2 alone is the
   same.

The SAME in both (expectation): the power per mode of every quantity; the real part of every
cross-spectrum (so the shell-summed covariance matrix of (phi, Pi) summed over the full shell
k and -k); every same-point moment of parity-even quantities; the one-point distribution of
each first-order field; auto-correlation functions at equal times; bilinears with an even
number of derivatives.

Against the texts I had read: decision 0080 item 2 states "every one-point moment is unchanged"
and the lead's `stage/DRAWS.md` "every same-point covariance of first-order fields is Re(a b^*)
in both". Both hold for parity-even quantities; a same-point covariance of a field with the
GRADIENT of another (item 3) is not the same, and the box-mean momentum is exactly such a
one-point moment. The lead's table rows that rest on "one-point" are about phi, Pi, K, R, zeta
(parity-even), so the qualifier changes none of them [JUDGEMENT, to be checked in CHECK.md].

## 10. Check of this algebra

`scripts/mc_derivation.py` (registered run, see JOURNAL entry 1): draws (i), (ii) in the form
(2.2) and (ii) in the form (7.2), with an arbitrary complex pair (u, p), on a small lattice, and
compares the per-mode covariances, the coherence, the estimator scatters of item 6, the same-point
covariances and the box-mean momentum mean and variance (5.2) against the formulas.
