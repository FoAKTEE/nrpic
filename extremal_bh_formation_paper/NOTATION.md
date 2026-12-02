# Shared Mathematical Notation

Geometric units $G = c = 4\pi\varepsilon_0 = 1$ throughout. Spatial indices $i,j,k \in \{1,2,3\}$.

## Symbols

- $g_{\mu\nu}$, $\gamma_{ij}$, $\gamma = \det\gamma_{ij}$, $K_{ij}$, $K = \gamma^{ij}K_{ij}$, $\alpha$, $\beta^i$: spacetime metric, induced spatial metric, spatial determinant, extrinsic curvature ($\partial_t\gamma_{ij} = -2\alpha K_{ij} + \Lie_\beta\gamma_{ij}$), lapse, and shift.
- $\psi$, $\chi = \psi^{-4}$, $\tilde{\gamma}_{ij} = \chi \gamma_{ij}$, $\tilde{A}_{ij}$, $\hat{\Gamma}^i$, $\Theta$: Z4c conformal factor, trace-free extrinsic curvature density, conformal connection functions, and constraint damping scalar.
- $\mathcal{E}^i = \sqrt{\gamma} E^i$, $\mathcal{B}^i = \sqrt{\gamma} B^i$, $\Psi, \Phi$: densitized Eulerian electric and magnetic field densities and hyperbolic divergence-cleaning scalars.
- $\tilde{\rho}_Q = \sum_a q_a \delta^3(x - x_a)$, $\mathcal{J}^i$: coordinate electric charge density and cell-split Esirkepov current density satisfying $\partial_t\tilde{\rho}_Q + \partial_i\mathcal{J}^i = 0$ and $\partial_i\mathcal{E}^i = 4\pi\tilde{\rho}_Q$.
- $(m_a, q_a, x_a^i, u_{a,i})$, $W_a = \sqrt{1 + \gamma^{ij} u_{a,i} u_{a,j}}$: macroparticle rest mass, electric charge, coordinate position, covariant spatial four-velocity, and Eulerian Lorentz factor.
- $(E, S_i, S_{ij})$: Eulerian stress-energy projections $E = n_\mu n_\nu T^{\mu\nu}$, $S_i = -\gamma_{i\mu} n_\nu T^{\mu\nu}$, $S_{ij} = \gamma_{i\mu}\gamma_{j\nu} T^{\mu\nu}$.
- $M_{\rm ADM}$, $J_{\rm ADM}$, $M_0$, $Q_{\rm tot}$: initial ADM mass, ADM angular momentum, total rest mass, and total conserved electric charge.
- $A_{\rm AH}$, $R_{\rm areal} = \sqrt{A_{\rm AH}/(4\pi)}$, $M_{\rm irr} = \sqrt{A_{\rm AH}/(16\pi)}$, $Q_{\rm AH}$, $S_{\rm AH}$: apparent-horizon area, areal radius, irreducible mass, Gauss electric charge, and isolated-horizon spin.
- $M_{\rm CR}$: Christodoulou--Ruffini mass including horizon charge and spin.
- $\chi_Q = |Q_{\rm AH}|/M_{\rm CR}$, $\chi_S = |S_{\rm AH}|/M_{\rm CR}^2$, $\chi_{\rm KN} = \sqrt{\chi_Q^2 + \chi_S^2}$, $\varepsilon_{\rm ext} = \sqrt{1 - \chi_{\rm KN}^2}$: dimensionless charge ratio, dimensionless spin, Kerr--Newman extremality parameter, and sub-extremality distance.
- $p_{\rm in}$, $\eta_{\rm cap} = Q_{\rm AH}/Q_{\rm shell}$: radial infall four-momentum parameter and captured outer-shell charge fraction.
- $\Psi_4^{(2,0)}$: $(\ell,m) = (2,0)$ spin-weighted spherical harmonic mode of the outgoing Weyl scalar $\Psi_4$.

## Named equations (used instead of equation numbers, Principle 3.4)

- the **Z4c evolution system**
- the **densitized cleaned Maxwell equations**
- the **covariant Darboux particle equations**
- the **discrete Esirkepov continuity identity**
- the **Majumdar--Papapetrou perturbation split**
- the **causal horizon-interior freeze rule**
- the **Christodoulou--Ruffini horizon mass relation**
- the **Kerr--Newman extremality bound**

## Preamble macros

`\dd` (`\,\mathrm{d}`), `\ii` (`\mathrm{i}`), `\ee` (`\mathrm{e}`), `\order` (`\mathcal{O}`), `\Lie` (`\mathcal{L}`).
