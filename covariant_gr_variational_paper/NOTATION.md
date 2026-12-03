# Notation: Covariant Variational Formulation of Compact Bodies, Relativistic Kinetics, and Extremal Charged Collapse in General Relativity

The notation dictionary of the paper (3.6, 3.7). Keep this file outside the manuscript
repository (7.1). Use only macros already defined in the manuscript preamble, and add no
new packages. `check_manuscript.py` loads `Renames` from this file automatically when
concrete symbols or macros are listed.

Units: Geometrized units $G = c = 1$, spacetime metric signature $(-,+,+,+)$. Greek indices
$\mu,\nu,\dots \in \{0,1,2,3\}$ denote spacetime coordinates; Latin indices
$i,j,\dots \in \{1,2,3\}$ denote spatial coordinates on $t = \mathrm{const}$ slices
$\Sigma_t$; uppercase Latin indices $A,B \in \{1,2,3\}$ denote material coordinates on the
reference body $\mathcal{B}_3$; hatted indices $\hat{a},\hat{b} \in \{1,2,3\}$ denote
spatial orthonormal tetrad components.

## Symbols

| Symbol | Macro | Definition | First defined |
|---|---|---|---|
| $g_{\mu\nu}$ | `g_{\mu\nu}` | Four-dimensional Lorentzian spacetime metric | Sec. II.A |
| $G_{\mu\nu}$ | `G_{\mu\nu}` | Einstein tensor of $g_{\mu\nu}$ | Sec. II.A |
| $\alpha, \beta^i, \gamma_{ij}$ | `\alpha, \beta^i, \gamma_{ij}` | $3+1$ ADM lapse, shift vector, and spatial metric | Sec. II.A |
| $n_\mu, n^\mu$ | `n_\mu, n^\mu` | Future-directed unit normal to $\Sigma_t$ | Sec. II.A |
| $K_{ij}, K$ | `K_{ij}, K` | Extrinsic curvature of $\Sigma_t$ and its trace | Sec. II.A |
| $\pi^{ij}$ | `\pi^{ij}` | ADM gravitational canonical momentum density | Sec. II.B |
| $D_i$ | `D_i` | Spatial Levi-Civita covariant derivative of $\gamma_{ij}$ | Sec. II.A |
| $\chi_c, \tilde{\gamma}_{ij}, \tilde{A}_{ij}, \tilde{\Gamma}^i$ | `\chi_c, \tilde{\gamma}_{ij}, \tilde{A}_{ij}, \tilde{\Gamma}^i` | Conformal BSSN/Z4c metric, traceless extrinsic curvature, and connection | Sec. II.B |
| $\Theta, Z_i, \kappa_1$ | `\Theta, Z_i, \kappa_1` | Z4c constraint-damping fields and damping rate | Sec. II.B |
| $E^\mu, \sigma_{\rm ent}$ | `E^\mu, \sigma_{\rm ent}` | Gavassino thermodynamic information 4-current and entropy production rate | Sec. II.A |
| $M^\mu{}_{AB}, \Xi_{AB}$ | `M^\mu{}_{AB}, \Xi_{AB}` | Geroch--Lindblom symmetric-hyperbolic matrices and Onsager--Casimir dissipation | Sec. II.A |
| $\theta_{\rm sub}, s_{\max,a}, \eta_{\rm sub}$ | `\theta_{\rm sub}, s_{\max,a}, \eta_{\rm sub}` | A posteriori subcell halo blending weight, max Z4c speed, and Rusanov weight | Sec. II.C |
| $f_L, \mu_S$ | `f_L, \mu_S` | Bona--Massó lapse speed factor and conformal $\Gamma$-driver shift stiffness | App. B.3 |
| $q_{\min}^{(0)}, q_{\max}^{(0)}, \delta_q$ | `q_{\min}^{(0)}, q_{\max}^{(0)}, \delta_q` | Local $3^3$ neighborhood extrema and relaxed discrete-maximum-principle tolerance | Sec. II.C |
| $\tilde{\epsilon}_{ijk}, \varepsilon_{ijk}$ | `\tilde{\epsilon}_{ijk}, \varepsilon_{ijk}` | Metric-independent Levi-Civita symbol and spatial Levi-Civita tensor | Sec. II.A |
| $A_\mu, F_{\mu\nu}$ | `A_\mu, F_{\mu\nu}` | Electromagnetic $U(1)$ connection 1-form and Faraday 2-form | Sec. II.A |
| $J^\mu, \mathcal{J}^\mu$ | `J^\mu, \mathcal{J}^\mu` | Electric 4-current and densitized 4-current $\sqrt{-g}J^\mu$ | Sec. II.A |
| $\rho_q, \rho_{\mathcal{Q}}$ | `\rho_q, \rho_{\mathcal{Q}}` | Eulerian electric charge density and densitized charge $\sqrt{\gamma}\rho_q$ | Sec. II.A |
| $E_i, B^i$ | `E_i, B^i` | Eulerian electric covector and magnetic vector fields | Sec. II.B |
| $\mathcal{E}^i, \mathcal{B}^i$ | `\mathcal{E}^i, \mathcal{B}^i` | Densitized electric and magnetic flux vector densities ($\sqrt{\gamma}E^i, \sqrt{\gamma}B^i$) | Sec. II.B |
| $\mathfrak{E}_k, H_k$ | `\mathfrak{E}_k, H_k` | Shift-covariant electric ($F_{k0}$) and magnetizing 1-forms | Sec. II.B |
| $\Psi, \kappa_\Psi$ | `\Psi, \kappa_\Psi` | Hyperbolic Maxwell divergence-cleaning scalar and damping rate | Sec. V.A |
| $T^{\mu\nu}_{\rm matter}, T^{\mu\nu}_{\rm EM}, T^{\mu\nu}_{\rm tot}$ | `T^{\mu\nu}_{\rm matter}` | Matter, electromagnetic, and total Hilbert stress-energy tensors | Sec. II.A |
| $\rho_H, S_i, S_{ij}$ | `\rho_H, S_i, S_{ij}` | $3+1$ ADM Eulerian energy density, momentum density, and spatial stress | Sec. II.B |
| $\tilde{\rho}_H, \tilde{S}_i, \mathfrak{S}_{ij}$ | `\tilde{\rho}_H, \tilde{S}_i, \mathfrak{S}_{ij}` | Densitized ADM sources $\sqrt{\gamma}\rho_H$, $\sqrt{\gamma}S_i$, $\alpha\sqrt{\gamma}S_{ij}$ | Sec. II.B |
| $e_s$ | `e_s` | Worldline einbein (reparametrization multiplier) for species $s$ | Sec. II.A |
| $\varepsilon \in \{0,1\}$ | `\varepsilon` | Mass-shell sector indicator ($\varepsilon=1$ massive, $\varepsilon=0$ null) | Sec. II.A |
| $m_s, q_s$ | `m_s, q_s` | Species rest mass and electric charge | Sec. II.A |
| $P_\mu, p_\mu$ | `P_\mu, p_\mu` | Canonical 4-momentum and gauge-invariant kinetic 4-momentum $P_\mu - q_s A_\mu$ | Sec. II.A |
| $W_s(x, p_i)$ | `W_s` | Eulerian single-particle energy $\alpha p^0 = \sqrt{\gamma^{ij}p_i p_j + \varepsilon m_s^2}$ | Sec. II.B |
| $H_s(x, p_i)$ | `H_s` | Single-particle $3+1$ ADM Hamiltonian $\alpha W_s - \beta^i p_i$ | Sec. II.B |
| $v_n^i$ | `v_n^i` | Eulerian kinetic 3-velocity $\gamma^{ij}p_j / W_s$ | Sec. II.B |
| $f_s(t, x^i, p_j)$ | `f_s` | Relativistic phase-space distribution function in Darboux coordinates | Sec. II.B |
| $\dd\Pi_s$ | `\dd\Pi_s` | Lorentz-invariant mass-shell momentum measure $\dd^3 p / (\sqrt{\gamma}W_s)$ | Sec. II.A |
| $M_0, m_p, q$ | `M_0, m_p, q` | Primary black hole mass, compact-body rest mass, and mass ratio $m_p/M_0$ | Sec. III.A |
| $z^\mu(\lambda), u^\mu, \Gamma_n$ | `z^\mu, u^\mu, \Gamma_n` | Compact-body worldline, 4-velocity, and Eulerian Lorentz factor $\alpha u^0$ | Sec. III.A |
| $\mathcal{W}_\sigma(\mathbf{x}-\mathbf{z})$ | `\mathcal{W}_\sigma` | Coordinate-space smearing kernel of width $\sigma$ | Sec. III.A |
| $g^{\mathcal{R}}_{\mu\nu}, h^{\mathcal{S},\mathrm{NL}}_{\mu\nu}$ | `g^{\mathcal{R}}_{\mu\nu}, h^{\mathcal{S},\mathrm{NL}}_{\mu\nu}` | Smooth regular metric and nonlinear Detweiler--Whiting singular field | Sec. III.B |
| $\chi_W, R_{\rm in}, R_{\rm out}, R_W$ | `\chi_W, R_{\rm in}, R_{\rm out}, R_W` | Compact $C^4$ puncture window function and transition radii | Sec. III.B |
| $s_{\rm pos}, M_{ij}$ | `s_{\rm pos}, M_{ij}` | Factored positive-definite proper orthogonal distance and metric $M_{ij}=\gamma^{\mathcal{R}}_{ij}+u_i u_j$ | Sec. III.B |
| $E^{\rm W}_{ij}, B^{\rm W}_{ij}$ | `E^{\rm W}_{ij}, B^{\rm W}_{ij}` | Eulerian electric and magnetic Weyl tidal tensors | Sec. III.B |
| $\mathcal{B}_3, w(\boldsymbol{\xi}), X^\mu(\lambda,\xi^A)$ | `\mathcal{B}_3, w(\boldsymbol{\xi}), X^\mu` | Reference unit ball, $C^4$ Wendland weight, and 4D worldtube embedding | Sec. III.B |
| $G_{ab}, C_{AB}, J_\perp, I_1$ | `G_{ab}, C_{AB}, J_\perp, I_1` | Pulled-back worldtube metric, radar-orthogonal strain, and unimodular invariants | Sec. III.B |
| $\mathcal{U}, \kappa_B, \kappa_S, \Sigma^{AB}$ | `\mathcal{U}, \kappa_B, \kappa_S, \Sigma^{AB}` | Hyperelastic stored energy, bulk/shear moduli, and Piola--Kirchhoff stress | Sec. III.B |
| $\delta\epsilon_{ij}, c_B^2, c_S^2, c_T^2, c_L^2$ | `\delta\epsilon_{ij}, c_B^2, c_S^2, c_T^2, c_L^2` | Symmetric worldtube strain perturbation and prestressed bulk, shear, transverse, and longitudinal squared sound speeds | Sec. III.B |
| $\hat{\rho}, \hat{P}, Q(\hat{\bm{n}})$ | `\hat{\rho}, \hat{P}, Q(\hat{\bm{n}})` | Normalized comoving worldtube energy density, isotropic pressure, and acoustic tensor | Sec. III.B |
| $\lambda_{\rm tid}, \mathcal{N}, \mathcal{M}, \mathcal{Q}$ | `\lambda_{\rm tid}, \mathcal{N}, \mathcal{M}, \mathcal{Q}` | Tidal EFT coupling scale, 2nd-order Einstein operator, 4th-order tidal operator, and Gauss--Codazzi order-reduction operator | Sec. III.B |
| $\tilde{g}_{\mu\nu}, h^{\rm loc}_{\mu\nu}, \chi_{\rm cut}$ | `\tilde{g}_{\mu\nu}, h^{\rm loc}_{\mu\nu}, \chi_{\rm cut}` | Split-metric grid variable, comoving equilibrium self-field, and cutoff | Sec. III.B |
| $\omega_{\ell m n}$ | `\omega_{\ell m n}` | Black hole quasinormal mode complex frequency | Sec. III.C |
| $\phi_a^{\rm THB}, V_a, P_{\rm AMR}, R_{\rm AMR}$ | `\phi_a^{\rm THB}, V_a, P_{\rm AMR}, R_{\rm AMR}` | Quadratic THB-spline basis, dual nodal volume, prolongation, and adjoint restriction | Sec. IV.A |
| $C_{\rm AW}, \tau_R, \nu_{\rm eff}$ | `C_{\rm AW}, \tau_R, \nu_{\rm eff}` | Anderson--Witting collision operator, rest-frame relaxation time, and coordinate rate | Sec. IV.B |
| $u_{\rm LRF}^\mu, \rho_{\rm LRF}, T, \alpha_{\rm th}$ | `u_{\rm LRF}^\mu, \rho_{\rm LRF}, T, \alpha_{\rm th}` | Landau--Lifshitz 4-velocity, rest-frame energy density, temperature, chemical potential ratio | Sec. IV.B |
| $f_{\rm eq}, \boldsymbol{\Lambda}^*, \mathcal{J}_{\Delta t}$ | `f_{\rm eq}, \boldsymbol{\Lambda}^*, \mathcal{J}_{\Delta t}` | Relativistic Maxwell--Jüttner equilibrium, dual multipliers, and convex dual potential | Sec. IV.B |
| $s^\mu, \mathcal{S}_H$ | `s^\mu, \mathcal{S}_H` | Relativistic entropy 4-current and slice entropy functional | Sec. IV.B |
| $\mathrm{Kn}, \kappa_{\rm cell}, \theta^{\rm FCT}$ | `\mathrm{Kn}, \kappa_{\rm cell}, \theta^{\rm FCT}` | Knudsen number, cell optical thickness, and FCT cell-budget limiter | Sec. IV.B |
| $\mathcal{E}^\mu_h[f]$ | `\mathcal{E}^\mu_h[f]` | Discrete non-perturbative kinetic Bregman information 4-current density | Sec. IV.B |
| $\sigma_{\rm sc}/m$ | `\sigma_{\rm sc}/m` | Self-interacting dark matter elastic cross section per unit mass | Sec. IV.B |
| $\mathcal{K}, \tau_c, \mathcal{I}, y_c, E_{\min}$ | `\mathcal{K}, \tau_c, \mathcal{I}, y_c, E_{\min}` | Carter's fourth invariant, central proper time, Kretschmann scalar, cluster central lapse parameter, and global minimum Eulerian energy density | Sec. VI.A |
| $\lambda_{\rm mfp}, t_{\rm BH}, M_{\rm CR}, a_*, b/a, c/a$ | `\lambda_{\rm mfp}, t_{\rm BH}, M_{\rm CR}, a_*, b/a, c/a` | Mean free path, horizon formation time, Christodoulou--Ruffini mass, Kerr spin, and halo axis ratios | Sec. VI.B |
| $r_{\rm iso}, R_\Omega, e_\Omega, \Psi_4^{(2,2)}, F_E, \Delta\phi_{22}$ | `r_{\rm iso}, R_\Omega, e_\Omega, \Psi_4^{(2,2)}, F_E, \Delta\phi_{22}` | Isotropic orbital radius, frequency-inferred areal radius, orbital eccentricity, $(2,2)$ Weyl scalar, radiated energy flux, and phase residual | Sec. VI.C |
| $d_k, \tilde{d}_k, \lambda_I, w_e^{(1)}$ | `d_k, \tilde{d}_k, \lambda_I, w_e^{(1)}` | Primal/dual DEC coboundaries and Whitney 0-form/1-form basis functions | Sec. V.A |
| $\bm{\Phi}^{(s)}, \bm{\Phi}_1^{(s)}, b_s$ | `\bm{\Phi}^{(s)}, \bm{\Phi}_1^{(s)}, b_s` | Cumulative Whitney ray flux, two-register accumulator, and RK quadrature weights | Sec. V.A |
| $M, Q, \epsilon_{\rm ext}, R_\pm, \kappa_+$ | `M, Q, \epsilon_{\rm ext}, R_\pm, \kappa_+` | Charged spacetime ADM mass, total charge, extremality parameter $\sqrt{1-Q^2/M^2}$, horizons, surface gravity | Sec. V.B |
| $R_c, \alpha_c, C_{\rm tr}$ | `R_c, \alpha_c, C_{\rm tr}` | Critical radius, critical lapse, and first-integral constant of stationary $1+\log$ trumpets | Sec. V.B |
| $m_{\rm MS}, \mu_{\rm c}, a, \sigma_{\rm PG}$ | `m_{\rm MS}, \mu_{\rm c}, a, \sigma_{\rm PG}` | Misner--Sharp mass, compactness $2m_{\rm MS}/r$, radial metric, and GPG shift velocity | Sec. V.B |
| $\mathfrak{e}_{\hat{a}}{}^i, \hat{p}_{\hat{a}}$ | `\mathfrak{e}_{\hat{a}}{}^i, \hat{p}_{\hat{a}}` | Orthonormal spatial triad and tetrad momentum components | Sec. V.B |
| $\chi_{\rm th}, \lambda_1, \tau_{\rm hold}$ | `\chi_{\rm th}, \lambda_1, \tau_{\rm hold}` | Peak throat compactness $\max_r(Q_{\rm enc}/r)$, unstable Lyapunov exponent, and critical holding time | Sec. V.B |
| $\chi_Q, \chi_S, \chi_{\rm KN}, \eta_{\rm cap}, p_{\rm in,2}$ | `\chi_Q, \chi_S, \chi_{\rm KN}, \eta_{\rm cap}, p_{\rm in,2}` | Horizon charge/spin/Kerr--Newman extremality ratios, shell capture fraction, and outer-shell inward momentum | Sec. VI.D |
| $N_{\rm rank}, N_p, S, \eta_{\rm weak}, \mathcal{R}/\mathcal{R}_0$ | `N_{\rm rank}, N_p, S, \eta_{\rm weak}, \mathcal{R}/\mathcal{R}_0` | Subdomain count, particle count, strong speedup, weak efficiency, and normalized advance rate | Sec. VI.E |

## Named results

The names that replace equation numbers (3.4). Use each name consistently.

| Name | What it is | Where |
|---|---|---|
| the master four-dimensional action | $S_{\rm master} = S_{\rm EH} + S_{\rm Max} + S_{\rm matter}$ | Sec. II.A |
| the Lorentz--Bianchi balance | $\nabla_\mu(T^{\mu\nu}_{\rm matter} + T^{\mu\nu}_{\rm EM}) = 0$ and $\nabla_\mu J^\mu = 0$ | Sec. II.A |
| the Gauss-law momentum anomaly | spurious force $\mathfrak{E}_i(\mathcal{J}^0 - \frac{1}{4\pi}\partial_j\mathcal{E}^j)$ in $\partial_t\tilde{S}_i^{\rm tot}$ | Sec. II.A |
| the Gavassino information current | $E^\mu = -\delta s^\mu - \alpha^\star_I\delta J^{I\mu}$ with $E^\mu E_\mu \le 0$ and $\nabla_\mu E^\mu = -\sigma_{\rm ent} \le 0$ | Sec. II.A |
| the covariant dispersion bound | $\mathrm{Im}\,\omega_n(k) \le |\mathrm{Im}\,k|$ for all $k \in \mathbb{C}$ | Sec. II.A |
| the subcell-blended Z4c update | $u_{\rm rhs}^{\rm final} = (1 - \theta_{\rm sub})u_{\rm rhs}^{\rm high} + \theta_{\rm sub} u_{\rm rhs}^{\rm low}$ with regular-field KO | Sec. II.C |
| the Darboux dispersion law | $W_s = \sqrt{\varepsilon m_s^2 + \gamma^{ij}p_i p_j}$ and $H_s = \alpha W_s - \beta^i p_i$ | Sec. II.B |
| the conservative Darboux Vlasov equation | metric-free phase-space transport law for $f_s(t,x^i,p_j)$ | Sec. II.B |
| the lapse-free ADM source relations | expressions for $\tilde{\rho}_H$, $\tilde{S}_i$, $\mathfrak{S}_{ij}$, $\rho_{\mathcal{Q}}$, and $\mathcal{J}^i$ | Sec. II.B |
| the curved Morrison--Marsden--Weinstein bracket | metric-free non-canonical Poisson bracket for $(f_s, \mathcal{E}^i, \mathcal{B}^i)$ | Sec. II.B |
| the coordinate-smearing Noether residual | pointwise $\mathcal{O}(\sigma\nabla g)$ divergence residual of single-worldline smearing | Sec. III.A |
| the nonlinear puncture split | $g_{\mu\nu} = g^{\mathcal{R}}_{\mu\nu} + \chi_W(s_{\rm pos}/R_W)h^{\mathcal{S},\mathrm{NL}}_{\mu\nu}$ | Sec. III.B |
| the factored orthogonal distance | globally non-negative $s_{\rm pos}^2 = M_{ij}\Delta\tilde{x}^i\Delta\tilde{x}^j$ | Sec. III.B |
| the Gauss--Codazzi EFT order reduction | $\mathcal{M} + \mathcal{Q}\mathcal{N}$ eliminating $\partial_t^4 g^{\mathcal{R}}$ ultraviolet ghosts | Sec. III.B |
| the hyperelastic worldtube action | 4D diffeomorphism-invariant worldtube action $S_{\rm tube}[g, A, X]$ | Sec. III.B |
| the worldtube elastic information current | $E^\mu_{\rm tube}$ on $\mathbb{R}^9$ with $0 < c_T^2 < 1/5$, $0 < c_L^2 < 1/3 < 1$ across $J_\perp \in (0,\infty)$ | Sec. III.B |
| the covariant split-metric decomposition | algebraic field shift $g_{\mu\nu} = \tilde{g}_{\mu\nu} + \chi_{\rm cut} h^{\rm loc}_{\mu\nu}$ | Sec. III.B |
| the symplectic splitting rule | explicit-field / implicit-matter Gauss--Legendre composition | Sec. III.C |
| the THB-spline truncation rule | hierarchical spline truncation ensuring non-negative partition of unity | Sec. IV.A |
| the adjoint THB deposition law | variational nodal projections for $(\tilde{\rho}_H, \tilde{S}_i, \mathfrak{S}_{ij})$ | Sec. IV.A |
| the Landau--Lifshitz secular equation | strictly convex scalar root equation for $\rho_{\rm LRF}$ | Sec. IV.B |
| the exponential-convex-dual relaxation step | nonlinear maximum-entropy Anderson--Witting update | Sec. IV.B |
| the discrete kinetic information decay law | $\mathcal{E}^0_h[f^{n+1}] - \mathcal{E}^0_h[f^n] \le -D_{\rm KL}(f^n \| f_{\rm eq}^*; W^{\rm exp}) \le 0$ | Sec. IV.B |
| the FCT-limited UGKS interface flux | cell-budget positivity-limited asymptotic-preserving transport flux | Sec. IV.B |
| the metric-free curved Maxwell system | $3+1$ exterior-calculus evolution equations for $(\mathcal{E}^i, \mathcal{B}^i)$ | Sec. V.A |
| the ray-integral current deposition law | exact cell-split Whitney 1-cochain line current conserving discrete charge | Sec. V.A |
| the stage-telescoping Esirkepov current law | two-register RK stage face current enforcing $\tilde{d}_2\mathcal{E}_0^{(s)} = 4\pi Q^{(s)}$ at every stage | Sec. V.A |
| the extremal trumpet degeneracy law | $\alpha_c \simeq \frac{1}{2}\epsilon_{\rm ext}^2$, $C_{\rm tr}/M^2 \simeq \epsilon_{\rm ext}$, $R_c/M \simeq 1 + 2\epsilon_{\rm ext}^2$ | Sec. V.B |
| the GPG constraint system | Generalized Painlevé--Gullstrand $3+1$ spherical equations | Sec. V.B |
| the well-balanced Majumdar--Papapetrou split | cancellation-free extremal radial force decomposition | Sec. V.B |
| the extremal critical slowing-down law | $\lambda_1 \propto \epsilon_{\rm ext} \propto \kappa_+ \to 0$ | Sec. V.B |

## Preamble macros

| Macro | Meaning |
|---|---|
| `\dd` | Roman differential operator `\,\mathrm{d}` for every differential |
| `\ii` | Roman imaginary unit `\mathrm{i}` |
| `\ee` | Roman exponential base `\mathrm{e}` |
| `\order` | Asymptotic order symbol `\mathcal{O}` |
| `\Lie` | Lie derivative `\mathcal{L}` |
| `\bm` | Bold math vector from `bm` package |

## Renames

| Old | New | Reason |
|---|---|---|
| `\eqref` | *(named equation prose)* | Principle 3.4: replace equation numbers by physical names |

## Overlaps kept on purpose

| Symbol | Meanings | Why they stay apart in the text |
|---|---|---|
| $q$ vs $q_s$ | mass ratio $m_p/M_0$ (Sec. III); electric species charge (Sec. II, V) | Bare $q$ appears only for compact-body mass ratio in Sec. III; electric charge always carries subscript $q_s$ or $q_p$ |
| $p$ vs $p_i$ | spline polynomial degree / convergence order; spatial kinetic covector | Index $i$ or bold $\bm{p}$ always distinguishes momentum covectors from scalar spline degree or control parameter $p$ in Sec. V.B |
| $R_0$ vs $R$ | circular orbital radius (Sec. III); Ricci scalar (Sec. II) or areal radius (Sec. V.B) | Subscript $0$ marks orbital radius; Ricci scalar appears only in the Einstein--Hilbert action of Sec. II.A |
