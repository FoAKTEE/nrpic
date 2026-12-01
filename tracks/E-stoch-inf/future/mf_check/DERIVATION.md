# Linearised constraints of n scalar fields on the initial slice (mf_check, item 1)

Helper `future/mf_check` of E-stoch-inf, 2026-12-01. Written before reading core's journal
entry 1.5 or Track E's section 4 closely (only core's interface formulas, section 3, were seen,
as the statement of the disagreement). Labels as in CLAUDE.md. G = c = 1, K = -3H, background
a(t), H, Pi_I = phi_I' (lapse 1), P2 = sum_I Pi_I^2, eps1 = 4 pi P2/H^2, V_I = dV/dphi_I.

## 1. Slice data and the two constraints

Scalar perturbations of one slice (no time derivative enters a constraint):

    gamma_ij = a^2 [(1 - 2 psi) delta_ij + 2 d_i d_j E],   K_ij = gamma_ij K/3 + A_ij,
    K = -3H + dK,   A_ij (trace-free part of K_ij) = (d_i d_j - delta_ij lap/3) sigma,
    phi_I = phi_I,b + dphi_I,   Pi_I = n^mu d_mu phi_I = Pi_I,b + dPi_I.

Matter (minimal coupling, the code's signs): E = sum_I (Pi_I^2 + |D phi_I|^2)/2 + V,
S_i = -sum_I Pi_I d_i phi_I. Linear: dE = sum_I (Pi_I dPi_I + V_I dphi_I) (gradients are second
order), dS_i = -sum_I Pi_I d_i dphi_I.

Hamiltonian constraint R + K^2 - K_ij K^ij = 16 pi E. With K_ij = gamma_ij K/3 + A_ij,
K^2 - K_ij K^ij = (2/3) K^2 - A_ij A^ij, so the linear part is (4/3) K dK = -4 H dK. The
three-curvature of a^2[(1 - 2 psi) delta + 2 dd E] is R = (4/a^2) lap psi (E is a coordinate
choice and drops out). Per Fourier mode (lap -> -k^2):

    (H1)   -(4 k^2/a^2) psi - 4 H dK - 16 pi sum_I (Pi_I dPi_I + V_I dphi_I) = 0.

Momentum constraint D_j (K^j_i - delta^j_i K) = 8 pi S_i. The background part 2H delta^j_i has
zero covariant divergence; the linear part is d_j A^j_i - (2/3) d_i dK, and the scalar part of
d_j A^j_i is (2/3) d_i lap sigma / a^2. Hence (zero mode aside)

    (M1)   (2/3)(lap sigma/a^2 - dK) = -8 pi sum_I Pi_I dphi_I.

[JUDGEMENT: derived here; the n = 1 forms agree with the release's slice, scalar_field_2.md
section 2, and with the linearised constraints of the textbook longitudinal/flat gauges,
BACKGROUND.]

## 2. Slices with conformally flat metric and A_ij = 0 (what the code writes)

The code writes gt_ij = delta_ij and At_ij = 0, i.e. E = 0 and sigma = 0. Then (M1) fixes
dK = 12 pi sum_I Pi_I dphi_I, and (H1) becomes, with -4 H dK = -48 pi H sum Pi dphi,

    -(k^2/a^2) psi = 4 pi [sum_I (Pi_I dPi_I + V_I dphi_I) + 3 H sum_I Pi_I dphi_I]
                   = 4 pi rho_m,

the comoving density perturbation rho_m = dE + 3 H sum_I Pi_I dphi_I, which is gauge invariant
(section 3). So on such a slice psi is the Bardeen potential, fixed by the Poisson equation,
for any number of fields and any trajectory in field space. This is the zero-shear
(longitudinal) slice.

## 3. From the flat-gauge mode functions to the slice

Flat gauge (psi = 0, lapse 1 + A_f): Q_I = dphi_I, the momentum constraint in its usual
spacetime form gives H A_f = 4 pi sum_I Pi_I Q_I, and dPi_I = Q_I' - Pi_I A_f. Move to the slice
t~ = t + T (no change of the spatial coordinates at this order): psi -> psi + H T,
dphi_I -> dphi_I - Pi_I T, dPi_I -> dPi_I - Pi_I' T (the tilt of the normal changes Pi only at
second order). With T = Psi/H:

    dphi_I = Q_I - (Pi_I/H) Psi,
    dPi_I  = Q_I' - (4 pi Pi_I/H) sum_J Pi_J Q_J - (Pi_I'/H) Psi.

rho_m of these fields: the Psi terms cancel (sum_I Pi_I Pi_I' Psi/H from dPi against
-(sum_I (V_I + 3 H Pi_I) Pi_I/H) Psi = +sum Pi_I Pi_I' Psi/H from dphi), so rho_m does not
depend on T [checked by hand], and

    rho_m = sum_I [Pi_I Q_I' - (Pi_I' + eps1 H Pi_I) Q_I]           (using 4 pi P2/H = eps1 H).

Hence the slice that satisfies (H1) and (M1) is

    Psi = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I],   A_I = W Q_I, B_I = (W Q_I)',
    dK  = 12 pi sum_I Pi_I dphi_I,

which is core's `MultiInitialSlice` (interface section 3). I also checked core's dPi_I formula,
B_I - (Pi_I'/H + eps1 Pi_I) Psi - (4 pi Pi_I/H) sum_J Pi_J dphi_J: substituting dphi_J gives
B_I - (Pi_I'/H) Psi - (4 pi Pi_I/H) sum_J Pi_J A_J, the time shift above exactly. [JUDGEMENT,
derived here independently; tested by the run of item 1, CHECK.md.]

## 4. What the adiabatic combination gives

R = H sum_I Pi_I Q_I/P2 (comoving curvature). Differentiating (H' = -4 pi P2, P2' = 2 sum Pi Pi'):

    R' = (H/P2) rho_m + (2 H/P2) sum_I (Pi'_perp)_I Q_I,
    Pi'_perp = Pi' - Pi (Pi . Pi')/P2 = -(grad V)_perp      (component normal to the velocity).

[derived here; agrees with core's interface sentence.] The release's single-field slice takes
Psi = -eps1 H a^2 B/k^2 with B = (W R)' (scalar_field_2.md section 2). Its n-field reading with
R the adiabatic combination ("the adiabatic combination R for the metric", SPEC section 4) is

    Psi_spec = -eps1 H (a^2/k^2) (W R)' = Psi - (8 pi a^2/k^2) W sum_I (Pi'_perp)_I Q_I

(the W' terms agree because sum_I Pi_I A_I = (P2/H) W R). With every other line of the slice
built from Psi_spec (or from Psi: rho_m does not depend on the shift), (M1) still holds and (H1)
is violated at FIRST order by

    dH_spec = -(4 k^2/a^2)(Psi_spec - Psi) = 32 pi W sum_I (Pi'_perp)_I Q_I
            = -32 pi W |grad V_perp| Q_s       (Q_s the entropy perturbation along e_s),

independent of k (no stencil in it), proportional to the turn (|Pi'_perp| = |Pi| x turn rate)
and to the entropy perturbation. It vanishes for one field and on a straight trajectory. If
instead dK were chosen to satisfy (H1) with Psi_spec, (M1) would carry the same first-order
error. Outside the horizon rho_m is O(k^2/(aH)^2) while Q_s is not, so Psi_spec - Psi grows
like (aH/k)^2 relative to Psi: the spec's metric potential is wrong by a large factor for the
modes that matter most at the slice.

Verdict of the derivation: core's slice (Psi from the comoving density) is the one that
satisfies the linearised constraints for n fields on a turning trajectory; the specification's
section 4 reading leaves the residual above. The test with a run in which either could fail:
JOURNAL entry 2 (prediction) and CHECK.md item 1 (outcome).
