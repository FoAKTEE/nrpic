# Shared Mathematical Notation

Geometric units $G = c = 4\pi\varepsilon_0 = 1$ throughout. Spatial indices $i,j,k \in \{1,2,3\}$.

## Symbols

- $g_{\mu\nu}$, $\gamma_{ij}$, $\gamma = \det\gamma_{ij}$, $K_{ij}$, $K = \gamma^{ij}K_{ij}$, $\alpha$, $\beta^i$: spacetime metric, induced spatial metric, spatial determinant, extrinsic curvature ($\partial_t\gamma_{ij} = -2\alpha K_{ij} + \Lie_\beta\gamma_{ij}$), lapse, and shift.
- $\psi$, $\chi = \psi^{-4}$, $\tilde{\gamma}_{ij} = \chi \gamma_{ij}$, $\tilde{A}_{ij}$, $\hat{\Gamma}^i$, $\Theta$: Z4c conformal factor, trace-free extrinsic curvature density, conformal connection functions, and constraint damping scalar.
- $\mathcal{E}^i = \sqrt{\gamma} E^i$, $\mathcal{B}^i = \sqrt{\gamma} B^i$, $\Psi, \Phi$: densitized Eulerian electric and magnetic field densities and hyperbolic divergence-cleaning scalars.
- $\mathcal{B}_f, \mathcal{E}_{f^*}, \overline{\mathcal{J}}_e$: primal-face magnetic flux, dual-face electric flux, and telescoping stage-consistent ray-integrated Esirkepov current in the staggered discrete-exterior-calculus (DEC) formulation.
- $\tilde{\rho}_Q = \sqrt{\gamma}\rho_Q$, $\mathcal{J}^i$: densitized electric charge density and three-current density satisfying $\partial_t\tilde{\rho}_Q + \partial_i\mathcal{J}^i = 0$ and $\partial_i\mathcal{E}^i = 4\pi\tilde{\rho}_Q$.
- $(m_p, q_p, x^i, u_i)$, $W = \sqrt{1 + \gamma^{ij} u_i u_j}$, $\hat{u}_{\hat{a}} = \mathfrak{e}_{\hat{a}}{}^i u_i$: macroparticle rest mass, electric charge, coordinate position, covariant spatial four-velocity, Eulerian Lorentz factor, and comoving orthonormal tetrad momentum components.
- $(E, S_i, S_{ij})$: Eulerian stress-energy projections $E = n_\mu n_\nu T^{\mu\nu}$, $S_i = -\gamma_{i\mu} n_\nu T^{\mu\nu}$, $S_{ij} = \gamma_{i\mu}\gamma_{j\nu} T^{\mu\nu}$.
- $M_{\rm ADM}$, $J_{\rm ADM}$, $M_0$, $Q_{\rm tot}$: initial ADM mass, ADM angular momentum, total rest mass, and total conserved electric charge.
- $A_{\rm AH}$, $R_{\rm areal} = \sqrt{A_{\rm AH}/(4\pi)}$, $M_{\rm irr} = \sqrt{A_{\rm AH}/(16\pi)}$, $Q_{\rm AH}$, $S_{\rm AH}$: apparent-horizon area, areal radius, irreducible mass, Gauss electric charge, and isolated-horizon spin.
- $M_{\rm CR}$: Christodoulou--Ruffini mass including horizon charge and spin.
- $\chi_Q = |Q_{\rm AH}|/M_{\rm CR}$, $\chi_S = |S_{\rm AH}|/M_{\rm CR}^2$, $\chi_{\rm KN} = \sqrt{\chi_Q^2 + \chi_S^2}$, $\varepsilon_{\rm ext} = \sqrt{1 - \chi_{\rm KN}^2}$: dimensionless charge ratio, dimensionless spin, Kerr--Newman extremality parameter, and sub-extremality distance.
- $p_{\rm in}$, $\eta_{\rm cap} = Q_{\rm AH}/Q_{\rm shell}$: radial infall four-momentum parameter and captured outer-shell charge fraction.
- $\Psi_4^{(2,0)}$: $(\ell,m) = (2,0)$ spin-weighted spherical harmonic mode of the outgoing Weyl scalar $\Psi_4$.

## Named equations (used instead of equation numbers, Principle 3.4)

- the **ADM line element**
- the **moving-puncture gauge system**
- the **ADM constraint equations**
- the **shift-covariant constitutive relations**
- the **densitized cleaned Maxwell system**
- the **staggered DEC Maxwell system**
- the **covariant Darboux particle equations**
- the **stage-consistent Esirkepov continuity identity**
- the **GPG horizon-penetrating gauge**
- the **well-balanced Majumdar--Papapetrou split**
- the **causal horizon-interior freeze rule**
- the **Christodoulou--Ruffini horizon mass relation**
- the **extremal irreducible-mass relation**
- the **Kerr--Newman extremality bound**

## Preamble macros

`\dd` (`\,\mathrm{d}`), `\ii` (`\mathrm{i}`), `\ee` (`\mathrm{e}`), `\order` (`\mathcal{O}`), `\Lie` (`\mathcal{L}`).
