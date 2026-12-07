# Notation: General-relativistic Lagrangian-basis kinetic theory from collisional shocks to collisionless transport

The notation dictionary of the paper (3.6, 3.7). Kept outside `paper/` (7.1). Every differential uses `\dd`; no symbol carries conflicting definitions within an equation or subsection.

Units: geometrized $G = c = 1$, signature $(-,+,+,+)$. Greek indices $\mu,\nu,\rho,\sigma$ label spacetime coordinates; Latin indices $i,j,k,l$ label spatial coordinates; parenthesized indices $(m),(n),(k)$ label orthonormal normal-observer or face-aligned triad components; element indices $a,b,c$ label moving meshless elements and $\alpha,\beta$ label velocity bases (never juxtaposed with lapse $\alpha$ without subscript or clear context; lapse uses $\alpha$ while velocity-basis slots use $\nu,\lambda$ in formulas containing lapse).

## Symbols

| Symbol | Macro | Definition | First defined |
|---|---|---|---|
| $g_{\mu\nu}, g^{\mu\nu}$ | | spacetime metric and inverse | Sec. II |
| $\alpha, \beta^i$ | | ADM lapse function and shift vector | Sec. II |
| $\gamma_{ij}, \gamma^{ij}, \gamma$ | | spatial three-metric, inverse, and determinant $\det(\gamma_{ij})$ | Sec. II |
| $n^\mu, n_\mu$ | | future-directed unit normal to constant-$t$ hypersurfaces | Sec. II |
| $K_{ij}, K$ | | extrinsic curvature and trace $\gamma^{ij}K_{ij}$ | Sec. II |
| $\chi, \tilde{\gamma}_{ij}, \tilde{A}_{ij}, \hat{K}, \tilde{\Gamma}^i, \Theta$ | | Z4c conformal variables and constraint scalar | Sec. II |
| $\mathcal{H}, \mathcal{M}_i$ | `\Ham`, `\Mom` | ADM Hamiltonian and momentum constraint residuals | Sec. II |
| $u_\mu, u^i$ | | covariant four-velocity on the unit massive shell | Sec. II |
| $W$ | | normal-observer Lorentz factor $\sqrt{1 + \gamma^{ij}u_i u_j}$ | Sec. II |
| $H(t,\bm{x},\bm{u})$ | | canonical Darboux Hamiltonian $-u_0 = \alpha W - \beta^i u_i$ | Sec. II |
| $\mathcal{F}, f$ | | invariant phase-space distribution and Darboux density $\sqrt{\gamma}W\mathcal{F}$ | Sec. II |
| $D, E, S_i, S_{ij}$ | | densitized rest-mass density $\sqrt{\gamma}\rho_0$ and normal-observer stress-energy projections | Sec. II |
| $\mu_p, m_p, \sigma/\mu_p$ | | microscopic constituent mass, packet rest mass, and reduced cross section | Sec. II |
| $\theta, h_{\rm rel}, \bar{W}_{\rm com}, \Gamma_{\rm ad}, c_s, v_{\rm mol}$ | | dimensionless temperature, Synge enthalpy, mean comoving Lorentz factor, adiabatic index, sound speed, M\o ller speed | Sec. II |
| $\mathcal{K}, \mathcal{A}, \mathcal{C}$ | | Strang-split geodesic kick, spatial advection, and intra-cell collision operators | Sec. III |
| $W_{\rm ker}(\bm{r}, h_a), V_a, \bm{E}_a, A_{ab,i}$ | | cubic-spline smoothing kernel, effective volume, kernel-moment tensor, and antisymmetric face area covector | Sec. III |
| $\tilde{g}_{a,\nu}, \varpi_{a,\nu}, m_{a,\nu}, \bar{u}_{a,\nu,i}, \Sigma_{a,\nu,ij}$ | | normalized momentum basis, mass fraction, basis mass, mean covector momentum, and covariance tensor | Sec. III |
| $\hat{e}_{(m)}^i, \|A_{ab}\|_f, \beta_F, \Gamma_F, m_\perp, u_{(1)}^\star$ | | face-aligned orthonormal triad, proper face area, causal face speed, face Lorentz factor, transverse mass, cutoff momentum | Sec. III |
| $I_k, \Phi(\beta_F)$ | | exact 1D-sliced relativistic flux moments and net face mass-flux function | Sec. III |
| $C_{\nu\lambda}^{\rm eb}, w_c, \kappa_{\rm Noh}$ | | covariant empty-basis pairing cost, optical-depth blend weight, harmonic Noh conduction parameter | Sec. III |
| $Q_{\rm SCP}, \bm{R}_{a,\nu}, (\bm{\xi}_q, w_q)$ | | Stroud cubature packet count, Halton-quaternion rotation, and unit-covariance cubature rule | Sec. III |
| $M_{\rm inv}, U_{\rm cm}^{\hat{\mu}}, \tau_{\rm coll}, h_{\rm maj}(x)$ | | cell invariant mass, center-of-momentum four-velocity, relaxation optical depth, Gamma-mixture majorant | Sec. III |
| $\Egeo, L_z, r_+$ | `\Egeo` | Kerr Killing energy, axial angular momentum, and outer event-horizon radius | Sec. V |
| $M_{\rm AH}, \alpha_c, \tau_c, \aexc$ | `\aexc` | apparent-horizon irreducible mass, central lapse, central proper time, lapse excision cutoff | Sec. V |

## Named results

| Name | What it is | Where |
|---|---|---|
| the Einstein--Boltzmann system | coupled covariant kinetic transport and Einstein field equations | Sec. II |
| the ADM constraints | Hamiltonian and momentum constraint equations | Sec. II |
| the moving-puncture gauge | $1+\log$ slicing and Gamma-driver shift conditions | Sec. II |
| the characteristic equations | Hamilton's equations for $(\dd x^i/\dd t, \dd u_i/\dd t)$ | Sec. II |
| the Darboux Boltzmann law | strictly flux-conservative phase-space transport equation | Sec. II |
| the stress-energy moments | velocity integrals defining $(D, E, S_i, S_{ij})$ | Sec. II |
| the Synge equation of state | exact modified-Bessel thermodynamic relations | Sec. II |
| the Strang cycle | symmetric kick--advect--collide--kick step | Sec. III |
| the meshless face area | antisymmetric effective area covector $A_{ab,i}$ | Sec. III |
| the causal face cutoff | normal-observer momentum threshold $u_{(1)}^\star(\bm{u}_\perp)$ | Sec. III |
| the one-sided kinetic flux | exact 1D-sliced relativistic vacuum Riemann moment flux | Sec. III |
| the face-velocity condition | zero-net-mass-flux root equation $\Phi(\beta_F) = 0$ | Sec. III |
| the covariant pairing cost | Lorentz-boosted face-rest-frame basis matching metric | Sec. III |
| the Valencia Synge inversion | conserved-to-primitive temperature equation for a Synge gas | Sec. III |
| the optical-depth blend | exponential interpolation between kinetic and HLLC fluxes | Sec. III |
| the harmonic conduction flux | conservative shock-localized thermal energy flux | Sec. III |
| the Stroud cubature map | deterministic fifth-degree velocity-basis packet expansion | Sec. III |
| the Maxwell--J\"uttner majorant | globally dominating three-component Gamma-mixture envelope | Sec. III |
| the convex momentum projection | monotone energy-restoring rescaling for Cell-BGK packets | Sec. III |

## Preamble macros

| Macro | Meaning |
|---|---|
| `\dd` | upright differential for every differential |
| `\Ham` | ADM Hamiltonian constraint residual $\mathcal{H}$ |
| `\Mom` | ADM momentum constraint residual $\mathcal{M}$ |
| `\Egeo` | Kerr geodesic Killing energy $\mathcal{E}_{\rm geo}$ |
| `\aexc` | lapse excision threshold $\alpha_{\rm exc}$ |
| `\Nppc` | mean packet count per cell $N_{\rm ppc}$ |

## Renames

| Old | New | Reason |
|---|---|---|
| $\alpha$ (basis index) | $\nu, \lambda$ | avoid collision with ADM lapse function $\alpha$ |
| $W(\bm{r}, h_a)$ (kernel) | $W_{\rm ker}(\bm{r}, h_a)$ | avoid collision with normal-observer Lorentz factor $W$ |
| $h(x)$ (majorant) | $h_{\rm maj}(x)$ | avoid collision with Synge enthalpy $h_{\rm rel}$ and smoothing length $h_a$ |
| `SCP-AP` | hybrid cubature-packet solver | human prose naming rather than internal code tag |
| `pBGK` | Cell-BGK | consistent naming across text and figures |
| `\eqref` / `Eq.~(\ref{...})` | named equation reference | Physical Review style (3.4) |

## Overlaps kept on purpose

| Symbol | Meanings | Why they stay apart in the text |
|---|---|---|
| $a$ | meshless element index $a$ (Sec. III); Kerr spin parameter $a$ (Sec. V) | element index appears only as subscript in Sec. III; Kerr spin appears only in Sec. V |
