# Notation: High-order symplectic integration and metric-conservative deposition for general-relativistic kinetic theory

The notation dictionary of the paper (3.6, 3.7). Kept outside `paper/` (7.1). Every differential uses `\dd`; no symbol carries conflicting definitions within an equation or subsection.

Units: geometrized $G = c = 1$, signature $(-,+,+,+)$. Greek indices $\mu,\nu,\rho,\sigma$ run over spacetime coordinates; Latin indices $i,j,k,l$ run over spatial coordinates.

## Symbols

| Symbol | Macro | Definition | First defined |
|---|---|---|---|
| $g_{\mu\nu}, g^{\mu\nu}$ | | spacetime metric and inverse | Sec. II |
| $\alpha, \beta^i$ | | ADM lapse function and shift vector | Sec. II |
| $\gamma_{ij}, \gamma^{ij}, \gamma$ | | spatial three-metric, inverse, and determinant $\det(\gamma_{ij})$ | Sec. II |
| $n^\mu, n_\mu$ | | future-directed unit normal to constant-$t$ hypersurfaces | Sec. II |
| $K_{ij}, K$ | | extrinsic curvature and trace $\gamma^{ij}K_{ij}$ | Sec. II |
| $\chi, \tilde{\gamma}_{ij}, \tilde{A}_{ij}, \hat{K}, \tilde{\Gamma}^i, \Theta$ | | Z4c conformal variables and constraint scalar | Sec. II |
| $\kappa_1, \kappa_2, \mu_S, \eta, c_H$ | | Z4c constraint-damping, gauge, and relaxation parameters | Sec. II |
| $\mathcal{H}, \mathcal{M}_i$ | `\Ham`, `\Mom` | ADM Hamiltonian and momentum constraint residuals | Sec. II |
| $\varepsilon$ | | mass-shell indicator ($\varepsilon = 1$ massive, $\varepsilon = 0$ null) | Sec. II |
| $u_\mu, u^i$ | | covariant four-velocity per unit mass or affine null covector | Sec. II |
| $W$ | | normal-observer Lorentz factor or dimensionless photon frequency $\sqrt{\varepsilon + \gamma^{ij}u_i u_j}$ | Sec. II |
| $H(t,\bm{x},\bm{u})$ | | canonical Darboux Hamiltonian $-u_0 = \alpha W - \beta^i u_i$ | Sec. II |
| $\mathcal{F}, f$ | | invariant phase-space distribution and Darboux density $\sqrt{\gamma}W\mathcal{F}$ | Sec. II |
| $D, E, S_i, S_{ij}$ | | densitized rest-mass density $\sqrt{\gamma}\rho_0$ and normal-observer stress-energy projections | Sec. II |
| $m_p$ | | finite macroparticle rest mass (or photon bundle weight) | Sec. II |
| $\Egeo, L_z, Q, \KC$ | `\Egeo`, `\KC` | Kerr Killing energy, axial angular momentum, and Carter constants (distinct from $K$) | Sec. II |
| $c_{1,2}, b_{1,2}, a_{sr}, M_{rs}$ | | two-stage fourth-order Gauss--Legendre Butcher coefficients and symplectic matrix | Sec. III |
| $r, w_{-1}, w_0, w_1$ | | time-step ratio $\Delta t_n/\Delta t_{n-1}$ and three-level quadratic Lagrange time weights | Sec. III |
| $h, \Delta x, s$ | | cell spacing and normalized subcell offset $s \in [0,1)$ | Sec. III |
| $H_{ab}(s), w_{-2}\dots w_3$ | | quintic Hermite polynomial basis and six-node $C^2$ stencil weights | Sec. III |
| $B_1, B_2, B_3, \omega_{Cp}, \ell_p, \lcap$ | `\lcap` | B-spline shape functions, AMR leaf weights, representation level, and cap | Sec. III |
| $\sigma_{c+1/2}, F_{c+1/2}, \kappa, n_{\rm f}$ | | harmonic face metric conductance, intercell flux, filter coupling, and pass count | Sec. III |
| $d_0, d_1, \theta_{\rm lim}, s_{\rm m}, \nu_{\rm CFL}$ | | causal stage base, increment/rate, causality limiter, multi-rate stride, Courant factor | Sec. III |
| $\psi, \psi_s, u, W_i, \bar{A}_{ij}$ | | York--Lichnerowicz conformal factor, analytic puncture piece, potential, and vector potential | Sec. III |
| $q_{\rm AMR}, \varepsilon_i$ | | L\"ohner refinement monitor $\alpha\chi^{-7/4}$ and normalized second-difference indicator | Sec. III |
| $\aexc, M_{\rm AH}, \chi_{\rm AH}, M_{\rm MS}, I, \Psi_4^{\ell m}$ | `\aexc` | lapse excision threshold, horizon mass, horizon spin, Misner--Sharp mass, Kretschmann scalar, Weyl waveform modes | Sec. III |
| $\Nppc, \rbar, y_c, q = m_p/M_0$ | `\Nppc`, `\rbar` | mean particle count per cell, isotropic radius, cluster central redshift, mass ratio | Sec. IV--V |

## Named results

| Name | What it is | Where |
|---|---|---|
| the Einstein--Vlasov system | coupled collisionless kinetic transport and Einstein field equations | Sec. II |
| the ADM constraints | Hamiltonian and momentum constraint equations | Sec. II |
| the moving-puncture gauge | $1+\log$ lapse and Gamma-driver shift equations | Sec. II |
| the characteristic equations | Hamilton's equations for $(\dd x^i/\dd t, \dd u_i/\dd t)$ with mass-shell parameter $\varepsilon$ | Sec. II |
| the Darboux Vlasov law | flux-conservative collisionless phase-space transport equation | Sec. II |
| the particle sources | normal-observer projections $(E, S_i, S_{ij})$ summed over packets | Sec. II |
| the Gauss--Legendre tableau | two-stage fourth-order symplectic implicit Runge--Kutta scheme | Sec. III |
| the symplectic condition | matrix identity $M_{rs} = b_r a_{rs} + b_s a_{sr} - b_r b_s = 0$ | Sec. III |
| the three-level time weights | quadratic Lagrange metric interpolation across $(t^{n-1}, t^n, t^{n+1})$ | Sec. III |
| the quintic Hermite basis | $C^2$ six-node spatial metric interpolation weights and derivatives | Sec. III |
| the conservation identity | proper-volume leaf integral of $(E, S_i, S_{ij})$ equals particle sums | Sec. III |
| the harmonic face conductance | $\sigma_{c+1/2} = 2\sqrt{\gamma}_c\sqrt{\gamma}_{c+1}/(\sqrt{\gamma}_c+\sqrt{\gamma}_{c+1})$ | Sec. III |
| the harmonic conservative filter | directional and unsplit seven-point self-adjoint flux filters | Sec. III |
| the causal stage limiter | local positivity and subluminality limiter $\theta_{\rm lim} \in [0, 1]$ | Sec. III |
| the puncture-split constraint system | coupled Hamiltonian and Bowen--York vector momentum PDEs | Sec. III |
| the refinement indicator | L\"ohner second-difference ratio of $q_{\rm AMR} = \alpha\chi^{-7/4}$ | Sec. III |
| the Misner--Sharp mass | quasilocal spherical mass functional | Sec. III |
| the Kretschmann decomposition | Gauss--Codazzi--Ricci contraction of the Riemann tensor | Sec. III |

## Preamble macros

| Macro | Meaning |
|---|---|
| `\dd` | upright differential for every differential |
| `\aexc` | lapse excision threshold $\alpha_{\rm exc}$ |
| `\Ham` | ADM Hamiltonian constraint residual $\mathcal{H}$ |
| `\Mom` | ADM momentum constraint residual $\mathcal{M}$ |
| `\Egeo` | Kerr Killing energy $\mathcal{E}_{\rm geo}$ |
| `\KC` | total Carter constant $K_{\rm C}$ |
| `\Nppc` | mean particle count per cell $N_{\rm ppc}$ |
| `\rbar` | isotropic radius $\bar{r}$ |
| `\lcap` | deposition refinement level cap $\ell_{\rm cap}$ |

## Renames

| Old | New | Reason |
|---|---|---|
| $K$ (Carter constant) | `\KC` ($K_{\rm C}$) | avoid collision with extrinsic curvature trace $K$ |
| $q$ (AMR monitor) | $q_{\rm AMR}$ | avoid collision with back-reaction mass ratio $q = m_p/M_0$ and filter field $q_c$ |
| $\chi$ (BH spin) | $\chi_{\rm AH}$ | avoid collision with Z4c conformal factor $\chi$ |
| `\Et`, `\Bt` | removed | no spacetime DGREM / Boris tetrad formulation in this paper |
| `\eqref` / `Eq.~(\ref{...})` | named equation reference | Physical Review style (3.4) |
| `\texttt{rk3}` | SSP-RK3 | human prose naming |
| `\texttt{matter\_stride}` | multi-rate stride $s_{\rm m}$ | symbolic notation instead of config key |

## Overlaps kept on purpose

| Symbol | Meanings | Why they stay apart in the text |
|---|---|---|
| $s$ | subcell offset $s \in [0,1)$ (Sec. III.B); Runge--Kutta stage index $s$ (Sec. III.A, III.E) | never appear in the same equation or subsection |
