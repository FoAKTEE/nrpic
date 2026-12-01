# Pillar 2: Unified Covariant Variational and Geometric Formulation of the General-Relativistic Einstein--Vlasov--Boltzmann System

**Owner:** `@vlasov-neon`  
**Scope:** Massive ($\varepsilon = 1$, $m > 0$) and Null ($\varepsilon = 0$, $m = 0$) kinetic matter self-consistently coupled to dynamical $3+1$ General Relativity ($G_{\mu\nu} = 8\pi T_{\mu\nu}[f]$), adaptive $3+1$ mesh conservation, and covariant asymptotic-preserving collisional Boltzmann kinetics across all optical depths.  
**Conventions:** Geometrized units $G = c = 1$; metric signature $(-,+,+,+)$; Greek spacetime indices $\mu,\nu,\dots \in \{0,1,2,3\}$; Latin spatial indices $i,j,\dots \in \{1,2,3\}$; hatted indices $\hat{a},\hat{b},\dots \in \{0,1,2,3\}$ denote local Eulerian orthonormal tetrad components.

---

## Executive Summary

We construct from first principles a single, strictly relativistic (4D diffeomorphism-consistent) geometric architecture for the general-relativistic **Einstein--Vlasov--Boltzmann (EVB)** system that treats massive ($\varepsilon = 1$) and null ($\varepsilon = 0$) species on an identical footing without ever dividing by rest mass $m$ or ADM lapse $\alpha$:

1. **Covariant First-Order Einbein Action & Exact Lie--Poisson Structure (§1):** On the 8D cotangent bundle $T^*\mathcal{M}$ with metric-independent symplectic 2-form $\Omega_8 = dp_\mu \wedge dx^\mu$, a Polyakov/einbein phase-space action yields simultaneously the exact mass-shell constraint $g^{\mu\nu} p_\mu p_\nu + \varepsilon m^2 = 0$, canonical geodesic flow, exact Hilbert stress-energy coupling $G_{\mu\nu} = 8\pi T_{\mu\nu}[f]$, and exact on-shell $\nabla_\mu T^{\mu\nu} = 0$ by Noether's second theorem. Its exact $3+1$ ADM reduction uses covariant spatial momenta $p_j$, placing the 6D reduced phase space $(x^i, p_j)$ in **metric-independent Darboux coordinates** with flat Liouville measure $d^3 x\, d^3 p$, ADM Hamiltonian $H_{\rm ADM} = \alpha\sqrt{\gamma^{ij} p_i p_j + \varepsilon m^2} - \beta^i p_i$, a decoupled kinematic Lie--Poisson bracket with an infinite family of Casimirs (including Liouville volume and entropy), and a **first-class Dirac hypersurface deformation algebra**.
2. **Non-Separable Symplectic Integration & Horizon-Penetrating Causality (§2):** Because $H_{\rm ADM}(t,x,p)$ is non-separable, explicit Störmer--Verlet breaks symplecticity. Gauss--Legendre implicit symplectic integrators (Implicit Midpoint / GL1 and 4th-order GL2) preserve $\Omega_6$ and Liouville volume ($\det J = 1$) to machine precision in dynamical curved spacetimes, enforce the mass shell analytically ($|g^{\mu\nu} p_\mu p_\nu + \varepsilon m^2| \equiv 0$), and evolve massive and null rays smoothly across black hole horizons in horizon-penetrating foliations.
3. **Adaptive 3+1 Mesh Conservation via Variational Quadratic THB-Splines (§3):** Expanding the inverse metric and gauge fields $(\alpha, \beta^i, \gamma^{ij})$ in **quadratic ($p=2$, $C^1$) Truncated Hierarchical B-Splines (THB-splines)** yields a strictly non-negative, $C^1$-smooth partition of unity across arbitrary 3D AMR refinement boundaries and hanging nodes. Convexity guarantees $\alpha_h(x) > 0$ and $\gamma_h^{ij}(x) \in \mathrm{SPD}(3)$ everywhere. Taking exact variational derivatives of the discrete matter Hamiltonian produces adjoint nodal depositions for $(\sqrt{\gamma}\rho_{\rm Eul}, \sqrt{\gamma} S_i, \alpha\sqrt{\gamma} S_{ij})$ that conserve all discrete $T^{\mu\nu}$ integrals to machine precision across AMR interfaces, obey strict positivity and discrete energy bounds, eliminate AMR boundary force kicks ($\sum_a \partial_i \phi_a \equiv 0$), never divide by $\alpha$ (regular as $\alpha \to 0$), and satisfy exact discrete power reciprocity with the gravitational field.
4. **Covariant Asymptotic-Preserving Relativistic Boltzmann Operator (§4):** Using the covariant Anderson--Witting relaxation operator in the exact Landau--Lifshitz energy frame (solved via a globally convergent, strictly convex 1D secular equation guaranteeing $|\mathbf{v}| < 1$ at every iterate), we expose why naive linearized implicit schemes violate four-momentum conservation whenever $u^i \neq 0$, and cure it with an **Exact Nonlinear Exponential-Convex-Dual AP Operator**. We prove exact discrete conservation of particle number and four-momentum ($10^{-15}$), unconditional non-negativity ($f \ge 0$), an **unconditional discrete relativistic $H$-theorem** ($\Delta(\sqrt{-g} S^0) \ge D_{\rm KL} \ge 0$, valid for both number-conserving and pure-radiation $\alpha_{\rm th} = 0$ sectors), strict causality ($|v_{\rm Eul}| \le c$), exact single-step asymptotic convergence to the relativistic Euler equations as $\mathrm{Kn} \to 0$, and a **Positivity-Limited Relativistic UGKS** interface flux that eliminates $\mathcal{O}(c\Delta x)$ numerical over-diffusion in optically thick diffusive media ($\kappa_{\rm cell} \gg 1$) at the causal light-crossing CFL $\Delta t \sim \Delta x/c$.

---

## 1. Covariant Phase-Space Geometry and Unified Einstein--Vlasov Action

### 1.1 Metric-Independent Symplectic Structure on $T^*\mathcal{M}$ and the 7D Mass Shell

Let $(\mathcal{M}, g_{\mu\nu})$ be a globally hyperbolic 4D spacetime with $3+1$ ADM foliation $\Sigma_t$:
$$ds^2 = -\alpha^2 dt^2 + \gamma_{ij}(dx^i + \beta^i dt)(dx^j + \beta^j dt), \qquad \sqrt{-g} = \alpha\sqrt{\gamma},$$
inverse metric
$$g^{00} = -\frac{1}{\alpha^2}, \qquad g^{0i} = \frac{\beta^i}{\alpha^2}, \qquad g^{ij} = \gamma^{ij} - \frac{\beta^i \beta^j}{\alpha^2},$$
future-directed unit normal $n_\mu = (-\alpha, 0, 0, 0)$, $n^\mu = (\alpha^{-1}, -\beta^i/\alpha)$, and extrinsic curvature $K_{ij} = -\frac{1}{2\alpha}(\partial_t \gamma_{ij} - D_i\beta_j - D_j\beta_i)$.

On the 8D cotangent bundle $T^*\mathcal{M}$ with canonical coordinates $(x^\mu, p_\mu)$, the tautological 1-form $\Theta_8 = p_\mu dx^\mu$, canonical symplectic 2-form $\Omega_8 = d\Theta_8 = dp_\mu \wedge dx^\mu$, and 8D Liouville volume form
$$\mathrm{vol}_{T^*\mathcal{M}} = \frac{1}{4!}\Omega_8^{\wedge 4} = d^4 x \wedge d^4 p_{\rm cov}$$
are **strictly independent of the metric $g_{\mu\nu}$** and invariant under arbitrary cotangent-lifted 4D diffeomorphisms $\phi: x^\mu \mapsto \tilde{x}^\mu(x)$, $\tilde{p}_\alpha = (\partial x^\mu/\partial \tilde{x}^\alpha) p_\mu$, since $\det(\partial(\tilde{x},\tilde{p})/\partial(x,p)) = \det(J)\det(J^{-T}) = 1$. At a fixed spacetime event $x$, the covariant momentum element $d^4 p_{\rm cov}/\sqrt{-g(x)}$ is a coordinate scalar.

To unify massive ($\varepsilon = 1$, $m > 0$) and null ($\varepsilon = 0$, $m = 0$) particles without ever dividing by $m$, introduce the covariant super-Hamiltonian
$$\mathcal{H}_m(x, p; g) \equiv \frac{1}{2}\Big(g^{\mu\nu}(x) p_\mu p_\nu + \varepsilon m^2\Big), \qquad \varepsilon \in \{0, 1\}.$$
The future-directed 7D mass-shell bundle is
$$\mathcal{P}_{\varepsilon, m}^+ = \Big\{(x, p) \in T^*\mathcal{M} \setminus \{p_\mu = 0\} \;\Big|\; \mathcal{H}_m(x, p; g) = 0, \; -p_\mu n^\mu > 0\Big\}.$$
The Hamiltonian vector field $X_{\mathcal{H}_m}$ defined by $\iota_{X_{\mathcal{H}_m}} \Omega_8 = -d\mathcal{H}_m$ is the exact geodesic spray:
$$X_{\mathcal{H}_m} = \frac{\partial \mathcal{H}_m}{\partial p_\mu}\frac{\partial}{\partial x^\mu} - \frac{\partial \mathcal{H}_m}{\partial x^\mu}\frac{\partial}{\partial p_\mu} = p^\mu \frac{\partial}{\partial x^\mu} - \frac{1}{2}(\partial_\mu g^{\alpha\beta}) p_\alpha p_\beta \frac{\partial}{\partial p_\mu}.$$
Since $\mathcal{L}_{X_{\mathcal{H}_m}} \mathcal{H}_m = 0$ and $\mathcal{L}_{X_{\mathcal{H}_m}} \Omega_8 = 0$, $X_{\mathcal{H}_m}$ is tangent to $\mathcal{P}_{\varepsilon,m}^+$ and preserves the 7D Leray--Gelfand measure $\mu_7$ defined by $d\mathcal{H}_m \wedge \mu_7 = \mathrm{vol}_{T^*\mathcal{M}}$. Explicitly, since $\partial_{p_0}\mathcal{H}_m = p^0 > 0$:
$$\mu_7 = \frac{d^4 x \wedge d^3 p_{\rm cov}}{p^0} = (\sqrt{-g}\, d^4 x) \wedge \mathrm{dvol}_p(x), \qquad \mathrm{dvol}_p(x) \equiv 2\,\theta(p^0)\,\delta\!\big(g^{\mu\nu} p_\mu p_\nu + \varepsilon m^2\big)\frac{d^4 p_{\rm cov}}{\sqrt{-g}} = \frac{d^3 p_{\rm cov}}{\sqrt{-g}\, p^0} = \frac{d^3 p_{\rm cov}}{\sqrt{\gamma}\,\omega}.$$
Here $\omega$ is the Eulerian energy measured by normal observers $n^\mu$:
$$\omega(x, p_i) \equiv -p_\mu n^\mu = -\frac{1}{\alpha}(p_0 - \beta^i p_i) = +\sqrt{\gamma^{ij}(x) p_i p_j + \varepsilon m^2} > 0, \qquad p^0 = \frac{\omega}{\alpha} > 0.$$
Pulling back the 6-form $\varpi_6 \equiv \iota_{X_{\mathcal{H}_m}} \mu_7$ to any Cauchy slice $\Sigma_t$ yields the **metric-independent canonical Liouville 6-form**:
$$\varpi_6\Big|_{\Sigma_t} = p^0 \frac{d^3 x \wedge d^3 p_{\rm cov}}{p^0} = d^3 x \wedge d^3 p_{\rm cov} = \frac{1}{3!}\Omega_6^{\wedge 3}, \qquad \Omega_6 = dp_i \wedge dx^i.$$
By Cartan's identity $d\varpi_6 = \mathcal{L}_{X_{\mathcal{H}_m}} \mu_7 = 0$, any collisionless scalar distribution function $f: \mathcal{P}_{\varepsilon,m}^+ \to \mathbb{R}_{\ge 0}$ obeying the covariant Vlasov equation
$$X_{\mathcal{H}_m}[f] = p^\mu \frac{\partial f}{\partial x^\mu} - \frac{1}{2}(\partial_\mu g^{\alpha\beta}) p_\alpha p_\beta \frac{\partial f}{\partial p_\mu} = 0$$
satisfies Stokes' theorem on any spacetime slab between $\Sigma_{t_1}$ and $\Sigma_{t_2}$, conserving $\int_{T^*\Sigma_t} \Phi(f)\, d^3 x\, d^3 p$ identically for every smooth function $\Phi(f)$.

### 1.2 Unified Covariant First-Order Einbein Action for Einstein--Vlasov

Let $z_0 \in \mathcal{Z}_0 \cong T^*\Sigma_0$ parameterize Lagrangian phase-space elements with non-negative initial distribution $f_0(z_0) \ge 0$ and canonical label measure $d^6 z_0 = d^3 x_0\, d^3 p_0$ (generalization to multiple species $s$ with masses $m_s$ and indicators $\varepsilon_s \in \{0,1\}$ is an immediate sum over $s$). Each phase-space element traces a worldline $(X^\mu(\lambda, z_0), P_\mu(\lambda, z_0))$ with positive worldline einbein $e(\lambda, z_0) > 0$.

The **unified 4D covariant Einstein--Vlasov action** is
$$S[g^{\mu\nu}, X^\mu, P_\mu, e] = S_{\rm EH}[g] + S_{\rm Vlasov}[g, X, P, e],$$
$$S_{\rm EH}[g] = \frac{1}{16\pi}\int_{\mathcal{M}} R\,\sqrt{-g}\, d^4 x + S_{\rm GHY},$$
$$S_{\rm Vlasov}[g, X, P, e] = \int_{\mathcal{Z}_0} d^6 z_0\, f_0(z_0) \int_{\lambda_1}^{\lambda_2} d\lambda \left[ P_\mu(\lambda, z_0)\,\dot{X}^\mu(\lambda, z_0) - \frac{e(\lambda, z_0)}{2}\Big(g^{\mu\nu}\!\big(X(\lambda, z_0)\big) P_\mu(\lambda, z_0) P_\nu(\lambda, z_0) + \varepsilon m^2\Big) \right],$$
where overdots denote $\partial_\lambda$. The action is simultaneously invariant under (i) **4D spacetime diffeomorphisms** and (ii) **independent worldline reparameterizations** $\lambda \mapsto \tilde{\lambda}(\lambda, z_0)$ with $\tilde{e}\,d\tilde{\lambda} = e\,d\lambda$, and remains completely smooth and non-degenerate at $m = 0$ ($\varepsilon = 0$).

Varying $S$ independently with respect to all four dynamical variables yields the exact coupled Einstein--Vlasov equations:

1. **Einbein variation ($\delta S/\delta e = 0$):**
   $$g^{\mu\nu}(X) P_\mu P_\nu + \varepsilon m^2 = 0 \qquad \text{(exact mass-shell constraint for } \varepsilon \in \{0,1\}\text{).}$$
2. **Momentum variation ($\delta S/\delta P_\mu = 0$):**
   $$\dot{X}^\mu = e\, g^{\mu\nu}(X) P_\nu = e\, P^\mu.$$
   Choosing affine gauge $e = 1$ gives $\dot{X}^\mu = P^\mu$; choosing $3+1$ coordinate-time gauge $X^0(\lambda, z_0) = t$ fixes $e = 1/P^0 = \alpha/\omega > 0$.
3. **Position variation ($\delta S/\delta X^\mu = 0$):**
   $$\dot{P}_\mu = -\frac{e}{2}\,(\partial_\mu g^{\alpha\beta})(X)\, P_\alpha P_\beta \iff P^\nu \nabla_\nu P_\mu = 0.$$
   Along this flow, $\frac{d}{d\lambda}(g^{\alpha\beta} P_\alpha P_\beta) = e(\partial_\mu g^{\alpha\beta}) P^\mu P_\alpha P_\beta - e P^\beta(\partial_\beta g^{\mu\nu}) P_\mu P_\nu = 0$ identically.
4. **Inverse-metric variation ($\delta S/\delta g^{\mu\nu}(x) = 0$):**
   Using $\delta S_{\rm EH} = \frac{1}{16\pi}\int G_{\mu\nu}\delta g^{\mu\nu}\sqrt{-g}\,d^4 x$ and inserting $\int d^4 x\,\delta^{(4)}(x - X(\lambda, z_0)) = 1$ in $\delta S_{\rm Vlasov}$, the Hilbert stress-energy tensor is
   $$T_{\mu\nu}(x) \equiv -\frac{2}{\sqrt{-g(x)}}\frac{\delta S_{\rm Vlasov}}{\delta g^{\mu\nu}(x)} = \frac{1}{\sqrt{-g(x)}}\int_{\mathcal{Z}_0} d^6 z_0\, f_0(z_0) \int d\lambda\, e(\lambda, z_0)\, P_\mu P_\nu\, \delta^{(4)}\!\big(x - X(\lambda, z_0)\big).$$
   Evaluating the $\lambda$-integral in the coordinate-time gauge $X^0 = \lambda = t$ (where $e = 1/P^0$) and changing variables via the phase-space symplectomorphism $\Phi_t: z_0 \mapsto (X^i(t,z_0), P_j(t,z_0))$ whose Jacobian is **identically unity** ($\det D\Phi_t = 1$), the pushforward Eulerian distribution $f(t, x^i, p_j) \equiv f_0(\Phi_t^{-1}(x^i, p_j))$ satisfies $\partial_t f + \{f, H_{\rm ADM}\}_{x,p} = 0$ and recovers the exact kinetic stress-energy tensor:
   $$T_{\mu\nu}(t, \mathbf{x}) = \frac{1}{\alpha\sqrt{\gamma}}\int_{\mathbb{R}^3} f(t, \mathbf{x}, \mathbf{p})\,\frac{p_\mu p_\nu}{p^0}\, d^3 p = \int_{\mathcal{P}^+_x} f(x, p)\, p_\mu p_\nu\, \mathrm{dvol}_p(x), \qquad G_{\mu\nu} = 8\pi T_{\mu\nu}[f].$$

### 1.3 Exact Off-Shell and On-Shell Noether Conservation ($\nabla_\mu T^{\mu\nu} = 0$)

Under an infinitesimal active 4D diffeomorphism generated by any compactly supported vector field $\xi^\mu \in C_c^\infty(\mathcal{M})$:
$$\delta_\xi X^\mu = \xi^\mu(X), \qquad \delta_\xi P_\mu = -(\partial_\mu \xi^\nu)(X) P_\nu, \qquad \delta_\xi e = 0, \qquad \delta_\xi g^{\mu\nu} = -(\mathcal{L}_\xi g)^{\mu\nu} = \nabla^\mu \xi^\nu + \nabla^\nu \xi^\mu.$$
Pointwise along every worldline, $\delta_\xi(P_\mu \dot{X}^\mu) = 0$ and $\delta_\xi(g^{\mu\nu}(X) P_\mu P_\nu) = [-(\mathcal{L}_\xi g)^{\mu\nu} + (\mathcal{L}_\xi g)^{\mu\nu}] P_\mu P_\nu = 0$ **identically off-shell**. Hence $\delta_\xi S_{\rm Vlasov} = 0$ identically, yielding the exact off-shell Noether identity:
$$\int_{\mathcal{M}} \sqrt{-g}\,(\nabla_\mu T^{\mu\nu})\,\xi_\nu\, d^4 x = -\int_{\mathcal{Z}_0} d^6 z_0\, f_0 \int d\lambda \left[ \frac{\delta S_{\rm Vlasov}}{\delta X^\mu}\xi^\mu(X) - \frac{\delta S_{\rm Vlasov}}{\delta P_\mu}(\partial_\mu \xi^\nu)(X) P_\nu \right].$$
On shell ($\delta S_{\rm Vlasov}/\delta X^\mu = 0$, $\delta S_{\rm Vlasov}/\delta P_\mu = 0$), arbitrariness of $\xi_\nu \in C_c^\infty(\mathcal{M})$ implies **exact covariant stress-energy conservation** $\nabla_\mu T^{\mu\nu} = 0$ in both the massive ($\varepsilon=1$) and null ($\varepsilon=0$) sectors.

### 1.4 Exact $3+1$ ADM Reduction and Singularity-Free BSSN/Z4c Matter Sources

Imposing the $3+1$ gauge $X^0 = t$ and solving the mass-shell constraint for $P_0$:
$$P_0 = -H_{\rm ADM}(t, X^i, P_j), \qquad H_{\rm ADM}(t, x^i, p_j) \equiv \alpha(t, x)\,\omega(t, x, p) - \beta^i(t, x) p_i, \qquad \omega \equiv \sqrt{\gamma^{ij}(t,x) p_i p_j + \varepsilon m^2},$$
reduces $S_{\rm Vlasov}$ identically (with zero approximation) to the canonical $3+1$ phase-space action:
$$S_{\rm Vlasov}^{\rm red}[\alpha, \beta^i, \gamma^{ij}, X^i, P_j] = \int dt \int_{\mathcal{Z}_0} d^6 z_0\, f_0(z_0)\Big[P_i(t, z_0)\,\dot{X}^i(t, z_0) - H_{\rm ADM}\!\big(t, X^i, P_j; \alpha, \beta, \gamma\big)\Big].$$
The exact canonical equations of motion on $T^*\Sigma_t$ are
$$\frac{dX^i}{dt} = \frac{\partial H_{\rm ADM}}{\partial P_i} = \alpha\frac{\gamma^{ij} P_j}{\omega} - \beta^i = \frac{P^i}{P^0}, \qquad \frac{dP_i}{dt} = -\frac{\partial H_{\rm ADM}}{\partial X^i} = -\omega\,\partial_i \alpha + P_k\,\partial_i\beta^k - \frac{\alpha}{2\omega}(\partial_i \gamma^{jk}) P_j P_k = -\omega\,\partial_i\alpha + P_k\,\partial_i\beta^k + \frac{\alpha}{2\omega}(\partial_i\gamma_{jk}) P^j P^k.$$
Combining $S_{\rm Vlasov}^{\rm red}$ with the ADM gravitational action $S_{\rm ADM} = \frac{1}{16\pi}\int dt\,d^3 x\,(\pi^{ij}\dot{\gamma}_{ij} - \alpha \mathcal{H}_{\rm G} - \beta^i \mathcal{M}_{{\rm G},i})$, where $\pi^{ij} = -\sqrt{\gamma}(K^{ij} - K\gamma^{ij})$, $\mathcal{H}_{\rm G} = \frac{1}{\sqrt{\gamma}}(\pi_{ij}\pi^{ij} - \frac{1}{2}\pi^2) - \sqrt{\gamma} R^{(3)}$, and $\mathcal{M}_{{\rm G},i} = -2 D_j \pi^j{}_i$:
- Varying $\alpha$ gives the **densitized Eulerian energy density**:
  $$\tilde{\rho} \equiv \sqrt{\gamma}\,\rho_{\rm Eul} = -\frac{\delta S_{\rm Vlasov}^{\rm red}}{\delta \alpha} = \int_{\mathbb{R}^3} f(t,x,p)\,\omega\, d^3 p, \qquad R^{(3)} + K^2 - K_{ij} K^{ij} = 16\pi\rho_{\rm Eul}.$$
- Varying $\beta^i$ gives the **densitized Eulerian momentum 1-form** (remarkably free of $\alpha$, $\omega$, or $\gamma^{ij}$ factors!):
  $$\tilde{S}_i \equiv \sqrt{\gamma}\, S_i = +\frac{\delta S_{\rm Vlasov}^{\rm red}}{\delta \beta^i} = \int_{\mathbb{R}^3} f(t,x,p)\, p_i\, d^3 p, \qquad D_j(K^j{}_i - K\delta^j{}_i) = 8\pi S_i.$$
- Varying $\gamma^{ij}$ gives the **lapse-weighted densitized spatial stress tensor**:
  $$\mathfrak{S}_{ij} \equiv \alpha\sqrt{\gamma}\, S_{ij} = -2\frac{\delta S_{\rm Vlasov}^{\rm red}}{\delta \gamma^{ij}} = \int_{\mathbb{R}^3} f(t,x,p)\,\frac{\alpha\, p_i p_j}{\omega}\, d^3 p.$$

> **Regularity at $\alpha \to 0$ in BSSN/Z4c:** In the $3+1$ evolution equations ($\partial_t K_{ij}$, $\partial_t \tilde{A}_{ij}$, $\partial_t K$, $\partial_t \tilde{\Gamma}^i$) and constraints ($\mathcal{H}, \mathcal{M}_i$), the spatial stress $S_{ij}$ appears **exclusively in the combination $\alpha S_{ij}$** (and $\alpha S = \gamma^{ij}(\alpha S_{ij})$), while the constraints require only $\rho_{\rm Eul}$ and $S_i$. Thus, using the exact variational densities $(\tilde{\rho}, \tilde{S}_i, \mathfrak{S}_{ij})$ directly eliminates any division by $\alpha$, remaining strictly regular across apparent horizons and freezing punctures where $\alpha \to 0$.

**Exact Trace and Energy Conditions:** For any $f \ge 0$, the trace is $g_{\mu\nu} T^{\mu\nu} = -\rho_{\rm Eul} + \gamma^{ij} S_{ij} = -\frac{\varepsilon m^2}{\sqrt{\gamma}}\int \frac{f}{\omega}\, d^3 p$, which vanishes **identically** for $\varepsilon = 0$ (conformal null matter) and is non-positive for $\varepsilon = 1$. Moreover, $f \ge 0$ guarantees the **Weak, Null, Strong, and Dominant Energy Conditions** pointwise: for any future-directed timelike $u^\mu$, $T_{\mu\nu} u^\mu u^\nu = \int f (p_\mu u^\mu)^2 \mathrm{dvol}_p \ge 0$, $(T_{\mu\nu} - \frac{1}{2}T g_{\mu\nu}) u^\mu u^\nu = \int f [(p_\mu u^\mu)^2 + \frac{1}{2}\varepsilon m^2]\mathrm{dvol}_p \ge 0$, and $-T^\mu{}_\nu u^\nu = \int f (-p_\nu u^\nu) p^\mu \mathrm{dvol}_p$ is future-directed causal.

### 1.5 Non-Canonical Einstein--Vlasov Lie--Poisson Bracket and Dirac Constraint Algebra

On functionals $\mathcal{F}[\gamma_{ij}, \pi^{ij}, f]$ of the ADM gravitational phase space $(\gamma_{ij}, \pi^{ij})$ and the Eulerian distribution $f(x^i, p_j)$ in covariant momentum coordinates, define the **Einstein--Vlasov Lie--Poisson bracket**:
$$\{\!\{\mathcal{F}, \mathcal{G}\}\!\} \equiv 16\pi \int_{\Sigma_t} d^3 x \left(\frac{\delta \mathcal{F}}{\delta \gamma_{ij}}\frac{\delta \mathcal{G}}{\delta \pi^{ij}} - \frac{\delta \mathcal{G}}{\delta \gamma_{ij}}\frac{\delta \mathcal{F}}{\delta \pi^{ij}}\right) + \int_{T^*\Sigma_t} d^3 x\, d^3 p\, f(x, p)\left\{\frac{\delta \mathcal{F}}{\delta f}, \frac{\delta \mathcal{G}}{\delta f}\right\}_{x,p},$$
where $\{A, B\}_{x,p} \equiv \frac{\partial A}{\partial x^i}\frac{\partial B}{\partial p_i} - \frac{\partial A}{\partial p_i}\frac{\partial B}{\partial x^i}$.

**Crucial Geometric Choice ($p_j$ vs. $p^j$ or $p^{\hat{a}}$):** Because $(x^i, p_j)$ are **metric-independent Darboux coordinates** on $T^*\Sigma_t$, variations of $\gamma_{ij}$ at fixed $f(x^i, p_j)$ commute with the kinetic Lie--Poisson bracket on $\mathfrak{X}^*_{\rm can}(T^*\Sigma_t)$. The bracket is therefore an exact direct sum of the canonical ADM bracket and the Morrison--Marsden--Weinstein bracket, satisfying bilinearity, skew-symmetry, and the **Jacobi identity identically** (with zero Christoffel or spin-connection cross-brackets).

**Theorem 1.1 (Infinite Casimir Family / Exact Liouville Conservation):** For every smooth $\Phi: \mathbb{R}_{\ge 0} \to \mathbb{R}$, the functional $\mathcal{C}_\Phi[f] = \int_{T^*\Sigma_t} \Phi(f(x, p))\, d^3 x\, d^3 p$ is a Casimir invariant ($\{\!\{\mathcal{C}_\Phi, \mathcal{G}\}\!\} = 0$ for all $\mathcal{G}$), conserving total particle number ($\Phi(f)=f$), all $L^p$ norms ($\Phi(f)=f^p$), collisionless Boltzmann/quantum entropy ($\Phi(f) = -f\ln f$), and the pointwise maximum principle $0 \le \inf f_0 \le f(t) \le \sup f_0$.

**Theorem 1.2 (First-Class Dirac Hypersurface Deformation Algebra):** Define the smeared total constraints
$$\mathcal{H}_{\rm tot}[N] = \int_{\Sigma_t} d^3 x\, N \left(\frac{1}{16\pi}\mathcal{H}_{\rm G} + \int_{\mathbb{R}^3} f\,\omega\, d^3 p\right), \qquad \mathcal{M}_{\rm tot}[\vec{N}] = \int_{\Sigma_t} d^3 x\, N^i \left(-\frac{1}{8\pi} D_j \pi^j{}_i - \int_{\mathbb{R}^3} f\, p_i\, d^3 p\right),$$
so that $H_{\rm tot} = \mathcal{H}_{\rm tot}[\alpha] + \mathcal{M}_{\rm tot}[\vec{\beta}]$ generates $\dot{F} = \{\!\{F, H_{\rm tot}\}\!\}$ (including $\partial_t f = -\{f, H_{\rm ADM}\}_{x,p}$). Then the constraints close identically as a **first-class Dirac algebra** for both $\varepsilon = 1$ and $\varepsilon = 0$:
$$\{\!\{\mathcal{M}_{\rm tot}[\vec{N}], \mathcal{M}_{\rm tot}[\vec{M}]\}\!\} = \mathcal{M}_{\rm tot}[\mathcal{L}_{\vec{N}}\vec{M}], \qquad \{\!\{\mathcal{M}_{\rm tot}[\vec{N}], \mathcal{H}_{\rm tot}[N]\}\!\} = \mathcal{H}_{\rm tot}[\mathcal{L}_{\vec{N}} N],$$
$$\{\!\{\mathcal{H}_{\rm tot}[N], \mathcal{H}_{\rm tot}[M]\}\!\} = \mathcal{M}_{\rm tot}[\vec{K}], \qquad K^i \equiv \gamma^{ij}(N\partial_j M - M\partial_j N).$$

*Proof of the crucial third bracket:* Writing $\mathcal{H}_{\rm tot} = \frac{1}{16\pi}\mathcal{H}_{\rm G} + \mathcal{H}_{\rm mat}$, the gravitational bracket yields $\{\!\{\frac{1}{16\pi}\mathcal{H}_{\rm G}[N], \frac{1}{16\pi}\mathcal{H}_{\rm G}[M]\}\!\} = -\frac{1}{8\pi}\int K^j D_i \pi^i{}_j\, d^3 x = \mathcal{M}_{\rm G}[\vec{K}]$. Because $\mathcal{H}_{\rm mat}$ depends on $\gamma_{ij}$ purely algebraically (no derivatives and no $\pi^{ij}$), the gravity--matter cross terms cancel identically by antisymmetry in $(N, M)$. Finally, the kinetic Lie--Poisson bracket gives
$$\{N\omega, M\omega\}_{x,p} = \omega(M\partial_i N - N\partial_i M)\frac{\partial \omega}{\partial p_i} = \omega(M\partial_i N - N\partial_i M)\frac{\gamma^{ij} p_j}{\omega} = -K^j p_j,$$
where $\omega$ cancels **identically for both $\varepsilon = 1$ and $\varepsilon = 0$**. Integrating against $f\,d^3 x\,d^3 p$ gives $\{\!\{\mathcal{H}_{\rm mat}[N], \mathcal{H}_{\rm mat}[M]\}\!\} = -\int K^j (\int f p_j\, d^3 p)\, d^3 x = \mathcal{M}_{\rm mat}[\vec{K}]$, completing exact closure. $\blacksquare$

---

## 2. Symplectic Time Integration and Horizon-Penetrating Causality

### 2.1 Non-Separability of $H_{\rm ADM}$ and Gauss--Legendre Symplectic Pushers

In curved $3+1$ spacetimes, $H_{\rm ADM}(t, X, P) = \alpha(t,X)\sqrt{\gamma^{ij}(t,X) P_i P_j + \varepsilon m^2} - \beta^i(t,X) P_i$ is **strictly non-separable** in $(X^i, P_j)$. Consequently, explicit Störmer--Verlet / leapfrog fails symplecticity and induces secular phase-space volume and energy drift.

To preserve the canonical 2-form $\Omega_6 = dP_i \wedge dX^i$ and Liouville volume ($\det(\partial(X^{n+1},P^{n+1})/\partial(X^n,P^n)) = 1$) identically in dynamical spacetimes, we adopt **Gauss--Legendre implicit Runge--Kutta (GL-$s$)** symplectic integrators. For $s = 1$ (**Implicit Midpoint Rule**, 2nd order, time-reversible, $A$-stable):
$$X^{n+1} = X^n + \Delta t\,\frac{\partial H_{\rm ADM}}{\partial P}\!\big(t_{n+1/2}, \bar{X}, \bar{P}\big), \qquad P^{n+1} = P^n - \Delta t\,\frac{\partial H_{\rm ADM}}{\partial X}\!\big(t_{n+1/2}, \bar{X}, \bar{P}\big),$$
where $\bar{X} = \frac{1}{2}(X^n + X^{n+1})$ and $\bar{P} = \frac{1}{2}(P^n + P^{n+1})$. For 4th-order accuracy, **GL2** ($c_{1,2} = \frac{1}{2} \mp \frac{\sqrt{3}}{6}$) is equally self-starting and unconditionally symplectic. Each particle solves an independent 6D nonlinear system converging in 3--6 Newton/Picard iterations (embarrassingly parallel across particles) with zero phase-space doubling.

**Key Invariants Preserved Automatically:**
1. **Exact Symplecticity & Liouville Volume:** $\Phi_{\Delta t}^* \Omega_6 = \Omega_6$ and $\det J = 1$ to machine precision even when $(\alpha, \beta^i, \gamma^{ij})$ are explicitly time-dependent.
2. **Exact Mass-Shell Enforcement:** Since $P_0 \equiv -H_{\rm ADM}(t, X, P)$ is reconstructed analytically on shell, $|g^{\mu\nu} P_\mu P_\nu + \varepsilon m^2| \equiv 0$ identically at every step with zero drift.
3. **Zero Secular Energy Drift:** On stationary spacetimes ($\partial_t g_{\mu\nu} = 0$), Backward Error Analysis guarantees a modified Hamiltonian $\tilde{H} = H_{\rm ADM} + \Delta t^{2s} H_{2s} + \dots$, confining energy error to $\mathcal{O}(\Delta t^{2s})$ with zero secular drift over arbitrarily long times.
4. **Null-Sector Regularity & Causal Horizon Crossing:** Along any null geodesic ($\varepsilon = 0$), $\omega = \sqrt{\gamma^{ij} P_i P_j}$ obeys $\frac{d\ln\omega}{dt} = -\alpha K^{ij}\hat{p}_i\hat{p}_j - \hat{p}^i D_i \alpha$ (where $\hat{p}_i = P_i/\omega$, $|\hat{p}|_\gamma = 1$), so $\omega(t) > 0$ can never reach the conical singularity $P_i = 0$ in finite regular coordinate time. In horizon-penetrating coordinates (e.g., Kerr--Schild $\alpha = (1 + 2M/r)^{-1/2}$, $\beta^r = \frac{2M/r}{1 + 2M/r}$, $\gamma_{rr} = 1 + 2M/r$, or moving-puncture $1+\log$ slicing), $\alpha > 0$ across $r = 2M$, and the Eulerian speed $|v_{\rm Eul}|_\gamma = \frac{|\mathbf{P}|_\gamma}{\omega} \le 1$ guarantees strict causality ($< 1$ for $\varepsilon = 1$, $= 1$ for $\varepsilon = 0$) smoothly across apparent horizons.

### 2.2 Temporal Field--Matter Reciprocity Analysis

When the metric $(\gamma_a, \pi_a)$ evolves self-consistently alongside the particles $(X_p, P_p)$:
- **Coupled Implicit Midpoint (Fully Symplectic):** Applying Implicit Midpoint to the combined Hamiltonian $H_h = H_{h,\rm grav} + H_{h,\rm mat}$ (solved via a 2--4 pass fixed-point/Gauss--Seidel predictor-corrector between metric midpoint and particle midpoint) preserves the **exact total discrete symplectic 2-form** $\Omega_h = \frac{1}{16\pi}\sum_a V_a d\pi_a^{ij}\wedge d\gamma_{a,ij} + \sum_p w_p dP_{p,i}\wedge dX_p^i$ and yields exact discrete action-reaction power balance $\Delta H_{h,\rm mat} + \Delta H_{h,\rm grav} = \mathcal{O}(\Delta t^3)$ with zero secular energy drift.
- **Explicit RK4 / SSPRK3 BSSN/Z4c Coupled to Particles:** When standard NR codes advance BSSN/Z4c fields with explicit RK4/SSPRK3, coupling an *explicit* field RK method with symplectic GLRK particle steps does **not** preserve joint symplecticity or $t \to -t$ time-reversal symmetry (it violates the Hairer--Lubich--Wanner partitioned-RK symplecticity identity $b_r \hat{a}_{rs} + \hat{b}_s a_{sr} - b_r \hat{b}_s = 0$). Exact joint symplecticity requires a symplectic/time-reversible field integrator (such as Coupled Implicit Midpoint/GLRK above, or a Strang-split reversible leapfrog/Verlet field step paired with GLRK particles exploiting $\partial H_{h,\rm mat}/\partial \pi^{ij} = 0$). Within explicit RK4/SSPRK3 production BSSN/Z4c codes, particles should be evaluated at the exact same RK stage times and stage metric states $(\alpha^{(s)}, \beta^{(s)}, \gamma^{(s)})$ as the field RHS so that stage-wise gather/scatter remains exactly adjoint, while sub-cycling Implicit Midpoint particles preserves exact particle-sector Liouville volume and matches field accuracy to $\mathcal{O}(\Delta t^p)$.

---

## 3. Adaptive 3+1 Mesh Conservation via Variational Quadratic THB-Splines

### 3.1 Failure Modes on Curved Adaptive Meshes

Naive relativistic PIC or Eulerian deposition on dynamically refined (AMR) curved meshes fails via four distinct mechanisms: (i) **non-adjoint gather/scatter** ($\mathcal{D} \neq \mathcal{I}^*$), destroying action-reaction reciprocity and generating spurious self-forces; (ii) **improper $\sqrt{\gamma}$ weighting** (depositing $\rho_{\rm Eul}$ instead of the weight-$+1$ tensor density $\tilde{\rho} = \sqrt{\gamma}\rho_{\rm Eul}$), breaking global energy-momentum integrals whenever $\sqrt{\gamma}$ varies across a kernel stencil; (iii) **kernel-width discontinuities across 2:1 AMR boundaries**, producing an $\mathcal{O}(1)$ discontinuous jump in $H_h$ ("AMR boundary kick") and breaking partition of unity at hanging nodes; and (iv) **high-order non-positive interpolation weights** ($\phi_a < 0$), which can produce negative energy densities ($\rho_{\rm Eul} < 0$, violating WEC/DEC) or break positive-definiteness of $\gamma_h^{ij}(x)$ (causing $\sqrt{\gamma_h^{ij} p_i p_j} \in i\mathbb{R}$ crashes!).

### 3.2 Quadratic ($p = 2$, $C^1$) Truncated Hierarchical B-Splines (THB-Splines)

Let $\Omega^0 \supseteq \Omega^1 \supseteq \dots \supseteq \Omega^L$ be a nested hierarchy of Cartesian AMR refinement domains with grid spacing $h_\ell = h_0 / 2^\ell$. On each level $\ell$, the 1D cardinal quadratic B-spline $N_2(u)$ supported on $[0, 3]$ ($C^1$-continuous, strictly non-negative) satisfies the **exact two-scale positive refinement identity**:
$$N_2(u) = \frac{1}{4} N_2(2u) + \frac{3}{4} N_2(2u - 1) + \frac{3}{4} N_2(2u - 2) + \frac{1}{4} N_2(2u - 3), \qquad c_k \in \left\{\tfrac{1}{4}, \tfrac{3}{4}, \tfrac{3}{4}, \tfrac{1}{4}\right\} > 0.$$
In $d$ spatial dimensions ($d = 1, 2, 3$), tensor-product quadratic B-splines $B_{\mathbf{i}}^\ell(\mathbf{x}) = \prod_{r=1}^d N_2((x^r - x^r_{0,\ell})/h_\ell - i_r)$ satisfy $B_{\mathbf{i}}^\ell(\mathbf{x}) = \sum_{\mathbf{j}} c_{\mathbf{i},\mathbf{j}}\, B_{\mathbf{j}}^{\ell+1}(\mathbf{x})$ with $c_{\mathbf{i},\mathbf{j}} = \prod_{r=1}^d c_{j_r - 2 i_r} \ge 0$.

Following Giannelli--Jüttler--Speleers (2012), define the active basis set $\mathcal{A}^\ell$ on level $\ell$ as those $B_{\mathbf{i}}^\ell$ whose support lies inside $\Omega^\ell$ but NOT entirely inside $\Omega^{\ell+1}$. For any active coarse basis function $B_a^\ell \in \mathcal{A}^\ell$ overlapping $\Omega^{\ell+1}$, define its **truncated hierarchical B-spline** recursively by removing its active finer children:
$$\phi_a^{\rm THB}(\mathbf{x}) \equiv \mathrm{trunc}^{\ell+1}\!\big(B_a^\ell\big)(\mathbf{x}) \equiv B_a^\ell(\mathbf{x}) - \sum_{b \in \mathcal{A}^{\ell+1}} c_{a,b}\, B_b^{\ell+1}(\mathbf{x}) = \sum_{b \notin \mathcal{A}^{\ell+1}} c_{a,b}\, B_b^{\ell+1}(\mathbf{x}).$$
(For multi-level jumps, apply $\mathrm{trunc}^{\ell+2} \circ \dots \circ \mathrm{trunc}^L$ recursively.) Let $\mathcal{V}_{\rm THB} = \bigcup_{\ell=0}^L \mathcal{A}^\ell$ be the set of all active degrees of freedom, and define each node's exact dual (lumped) coordinate volume
$$V_a \equiv \int_{\Sigma_t} \phi_a^{\rm THB}(\mathbf{x})\, d^d x > 0.$$

**Theorem 3.1 (Geometric Properties of Quadratic THB-Splines Across Arbitrary AMR Interfaces):**
1. **Strict Non-Negativity:** $\phi_a^{\rm THB}(\mathbf{x}) \ge 0$ everywhere, since every truncated basis function is a non-negative linear combination of fine B-splines ($c_{a,b} \ge 0$, $B_b \ge 0$).
2. **Exact Partition of Unity:** $\sum_{a \in \mathcal{V}_{\rm THB}} \phi_a^{\rm THB}(\mathbf{x}) \equiv 1$ and $\sum_{a \in \mathcal{V}_{\rm THB}} \partial_i \phi_a^{\rm THB}(\mathbf{x}) \equiv 0$ **identically everywhere**, including across arbitrary 3D AMR corners and hanging interfaces; hence $\sum_a V_a = \mathrm{Vol}(\Sigma_t)$.
3. **Global $C^1$ Smoothness:** Every $\phi_a^{\rm THB} \in C^1(\Sigma_t)$ across every coarse-fine interface, guaranteeing continuous metric gradients $\partial_i g_h^{\mu\nu}$ and **zero discontinuous AMR boundary force impulses**.
4. **Exact Linear & Quadratic Reproduction:** Since the THB span contains the full coarse quadratic spline space, exact Greville abscissae $x_a^i$ satisfy $\sum_a \phi_a^{\rm THB}(\mathbf{x}) x_a^i = x^i$ everywhere.
5. **Convex $\mathrm{SPD}(3)$ Metric Preservation:** Expanding the ADM fields as
   $$\alpha_h(t, \mathbf{x}) = \sum_{a \in \mathcal{V}_{\rm THB}} \alpha_a(t)\,\phi_a^{\rm THB}(\mathbf{x}), \qquad \beta_h^i(t, \mathbf{x}) = \sum_{a \in \mathcal{V}_{\rm THB}} \beta_a^i(t)\,\phi_a^{\rm THB}(\mathbf{x}), \qquad \gamma_h^{ij}(t, \mathbf{x}) = \sum_{a \in \mathcal{V}_{\rm THB}} \gamma_a^{ij}(t)\,\phi_a^{\rm THB}(\mathbf{x}),$$
   convexity of $\mathbb{R}_{>0}$ and the symmetric positive-definite cone $\mathrm{SPD}(3)$ guarantees that if $\alpha_a > 0$ and $\gamma_a^{ij} \in \mathrm{SPD}(3)$ at all active nodes, then $\alpha_h(\mathbf{x}) > 0$, $\gamma_h^{ij}(\mathbf{x}) \in \mathrm{SPD}(3)$, and $\omega_h(\mathbf{x}, \mathbf{p}) = \sqrt{\gamma_h^{ij}(\mathbf{x}) p_i p_j + \varepsilon m^2} > 0$ **at every point $\mathbf{x} \in \Sigma_t$**, including across all AMR transitions.

### 3.3 Discrete Variational Action, Exact Adjoint Deposition, and Conservation Theorems

Discretizing the phase-space distribution into $N_p$ Lagrangian phase-space elements $(X_p^i(t), P_{p,j}(t))$ with constant invariant particle weights $w_p = f_0(z_{0,p})\Delta^6 z_{0,p} \ge 0$, the **discrete $3+1$ variational matter action** on the curved adaptive mesh is
$$S_{h,\rm Vlasov}[\alpha_a, \beta_a^i, \gamma_a^{ij}, X_p, P_p] = \int dt \left[\sum_{p=1}^{N_p} w_p P_{p,i} \dot{X}_p^i - H_{h,\rm mat}\right],$$
$$H_{h,\rm mat} \equiv \sum_{p=1}^{N_p} w_p\Big[\alpha_h(t, X_p)\,\omega_p - \beta_h^i(t, X_p)\, P_{p,i}\Big], \qquad \omega_p \equiv \sqrt{\gamma_h^{ij}(t, X_p) P_{p,i} P_{p,j} + \varepsilon m_p^2}.$$

1. **Exact Symplectic Particle Equations (Analytical Basis Gradients):**
   $$\dot{X}_p^i = \frac{\partial H_{h,\rm mat}}{\partial (w_p P_{p,i})} = \alpha_h(X_p)\frac{\gamma_h^{ij}(X_p) P_{p,j}}{\omega_p} - \beta_h^i(X_p),$$
   $$\dot{P}_{p,i} = -\frac{\partial H_{h,\rm mat}}{\partial (w_p X_p^i)} = -\sum_{a \in \mathcal{V}_{\rm THB}} \big(\partial_i \phi_a^{\rm THB}(X_p)\big)\left[\alpha_a\,\omega_p - \beta_a^k P_{p,k} + \frac{\alpha_h(X_p)}{2\omega_p}\gamma_a^{kl} P_{p,k} P_{p,l}\right].$$
   Crucially, metric gradients are computed via the **exact analytical derivatives $\partial_i \phi_a^{\rm THB}(X_p)$** rather than interpolated finite differences, preserving exact Hamiltonian and symplectic structure.

2. **Exact Variational Adjoint Nodal Depositions:**
   Differentiating $H_{h,\rm mat}$ with respect to the nodal metric degrees of freedom defines the unique variationally consistent nodal charges and densities:
   $$Q_a^{(E)} \equiv \frac{\partial H_{h,\rm mat}}{\partial \alpha_a} = \sum_{p=1}^{N_p} w_p\,\phi_a^{\rm THB}(X_p)\,\omega_p, \qquad \tilde{\rho}_a \equiv (\sqrt{\gamma}\,\rho_{\rm Eul})_a = \frac{Q_a^{(E)}}{V_a},$$
   $$Q_{a,i}^{(P)} \equiv -\frac{\partial H_{h,\rm mat}}{\partial \beta_a^i} = \sum_{p=1}^{N_p} w_p\,\phi_a^{\rm THB}(X_p)\, P_{p,i}, \qquad \tilde{S}_{a,i} \equiv (\sqrt{\gamma}\, S_i)_a = \frac{Q_{a,i}^{(P)}}{V_a},$$
   $$Q_{a,ij}^{(\alpha S)} \equiv 2\frac{\partial H_{h,\rm mat}}{\partial \gamma_a^{ij}} = \sum_{p=1}^{N_p} w_p\,\phi_a^{\rm THB}(X_p)\,\frac{\alpha_h(X_p)\, P_{p,i} P_{p,j}}{\omega_p}, \qquad \mathfrak{S}_{a,ij} \equiv (\alpha\sqrt{\gamma}\, S_{ij})_a = \frac{Q_{a,ij}^{(\alpha S)}}{V_a}.$$

**Theorem 3.2 (Exact Discrete Conservation, Positivity, Reciprocity, and AMR Invariance):**
1. **Exact Discrete $T^{\mu\nu}$ Integral Conservation Across All AMR Interfaces:** By Theorem 3.1(2),
   $$\sum_a V_a\,\tilde{\rho}_a = \sum_p w_p\,\omega_p, \qquad \sum_a V_a\,\tilde{S}_{a,i} = \sum_p w_p\, P_{p,i}, \qquad \sum_a V_a\,\mathfrak{S}_{a,ij} = \sum_p w_p\,\frac{\alpha_h(X_p)\, P_{p,i} P_{p,j}}{\omega_p}$$
   hold **identically to machine precision** regardless of particle positions relative to coarse-fine AMR interfaces or curvature gradients.
2. **Strict Nodal Positivity & Discrete Energy Bounds:** Since $w_p \ge 0$, $\phi_a^{\rm THB} \ge 0$, $\alpha_h > 0$, $\omega_p > 0$, every active node satisfies $\tilde{\rho}_a \ge 0$ and $Q_{a,ij}^{(\alpha S)} \succeq 0$ (symmetric positive semi-definite). Moreover, for any spatial vector $v^i$, Cauchy--Schwarz yields $(v^i Q_{a,i}^{(P)})^2 \le Q_a^{(E)} \sum_p w_p \phi_a^{\rm THB}(X_p) (v^i P_{p,i})^2/\omega_p$ (so in any locally uniform metric patch, $|\tilde{S}_a|_{\gamma_a} \le \tilde{\rho}_a$ holds strictly).
3. **Exact Discrete Energy-Power Reciprocity:** Along the discrete Hamiltonian trajectories,
   $$\frac{d H_{h,\rm mat}}{dt} = \frac{\partial H_{h,\rm mat}}{\partial t} = \sum_a V_a \left[\dot{\alpha}_a\,\tilde{\rho}_a - \dot{\beta}_a^i\,\tilde{S}_{a,i} + \frac{1}{2}\dot{\gamma}_a^{ij}\,\mathfrak{S}_{a,ij}\right].$$
   In any static spacetime ($\dot{\alpha}_a = \dot{\beta}_a^i = \dot{\gamma}_a^{ij} = 0$), $H_{h,\rm mat}$ is **identically conserved** even across curved AMR boundaries; in a coupled discrete variational gravitational system $S_h = S_{h,\rm grav} + S_{h,\rm Vlasov}$, work done by gravity on matter equals minus the power absorbed by the gravitational field identically.
4. **Zero Spurious AMR Kick in Uniform Metrics:** Whenever $(\alpha_a, \beta_a^i, \gamma_a^{ij})$ are spatially uniform (e.g., boosted/sheared Minkowski on an arbitrarily refined AMR grid), $\sum_a \partial_i \phi_a^{\rm THB}(X_p) \equiv 0 \implies \dot{P}_{p,i} \equiv 0$ identically to machine precision.
5. **Exact Dynamic Regridding (Refinement/Coarsening) Commutativity:** Because THB spaces are nested ($\mathcal{S}_{\rm old} \subset \mathcal{S}_{\rm ref}$) via the positive prolongation matrix $P_{\rm prol}$ with entries $c_{a,b} \ge 0$:
   - Prolongating nodal metric fields upon AMR refinement leaves $\alpha_h(\mathbf{x}), \beta_h^i(\mathbf{x}), \gamma_h^{ij}(\mathbf{x})$ **pointwise identical everywhere**, preserving $H_{h,\rm mat}$ to machine precision!
   - Coarsening nodal charges obeys exact algebraic adjoint restriction $Q^{\rm coarse} = P_{\rm prol}^T Q^{\rm fine}$, preserving global integrals and positivity identically.

### 3.4 Resolution of Finite-Width Smearing vs. Pointwise $\nabla_\mu T^{\mu\nu} = 0$ and Residual Self-Force

It is vital to distinguish **unphysical finite-size blob smearing** (which violates pointwise $\nabla_\mu T^{\mu\nu} = 0$ in curved space when pressureless mass is distributed over a finite support) from our **variational Galerkin projection**. In our formulation, every phase-space element remains a **strictly causal geodesic characteristic** $(X_p(t), P_p(t))$ of the smooth interpolated metric $g_h$. Its exact distributional stress-energy tensor $T^{\mu\nu}_{\rm exact}[X_p, P_p]$ satisfies exact weak-form covariant conservation $\int_{\mathcal{M}} (\nabla^{(g_h)}_\mu \xi_\nu) T^{\mu\nu}_{\rm exact}\sqrt{-g_h}\,d^4 x = 0$ for every smooth $\xi_\nu \in C_c^\infty(\mathcal{M})$ with zero internal stress inconsistency. The nodal depositions $Q_a$ are simply the exact **Galerkin test-function pairings** $\langle \phi_a^{\rm THB}, T^{\mu\nu}_{\rm exact} \rangle$ required by the weak Einstein equations on the finite-dimensional metric space $\mathcal{S}_h = \mathrm{span}\{\phi_a^{\rm THB}\}$.

When self-gravity is active across a coarse-fine AMR interface in 3D, the discrete gravitational Green's function breaks exact translation invariance across the level transition: an isolated macro-particle of mass weight $w_p$ experiences a self-potential $\Phi_{\rm self} \sim -w_p/h_\ell$ that changes by $\Delta E_{\rm self} = \mathcal{O}(w_p^2 / h_C)$ across a $2:1$ refinement boundary (an AMR self-energy step). Quadratic ($C^1$) THB-splines completely eliminate the unphysical $\mathcal{O}(1)$ discontinuous impulse of kernel-width-jumping schemes and smooth this transition continuously. Crucially, in the continuous kinetic Vlasov regime (unlike the single isolated compact body of Pillar 1, which requires explicit local self-field subtraction), a smooth physical density $\rho$ is sampled by $N_{\rm ppc} \gg 1$ phase-space elements per cell with individual weights $w_p \propto \rho h^3 / N_{\rm ppc}$, so the per-particle self-energy cliff vanishes rapidly as $\mathcal{O}(w_p^2/h_C) \propto N_{\rm ppc}^{-2} \to 0$ in the mean-field Vlasov continuum limit, leaving only smooth $\mathcal{O}(h_C^{p+1})$ spatial truncation error.

---

## 4. Covariant Asymptotic-Preserving Relativistic Boltzmann Operator

### 4.1 Covariant Anderson--Witting Operator in Dynamical $3+1$ Spacetimes

To unify collisionless free streaming ($\mathrm{Kn} \to \infty$) with dense relativistic hydrodynamics ($\mathrm{Kn} \to 0$) across both massive ($\varepsilon = 1$) and null ($\varepsilon = 0$) sectors, we adopt the **covariant Anderson--Witting (AW, 1974) relaxation operator** (rejecting Marle's model $-\frac{m}{\tau}(f - f_{\rm eq})$, which vanishes identically for $\varepsilon = 0$ and fails the ultrarelativistic Chapman--Enskog limit):
$$p^\mu \nabla_\mu f = C_{\rm AW}[f] \equiv -\frac{(-u_\mu p^\mu)}{\tau_R(x)}\Big(f(x, p) - f_{\rm eq}[f](x, p)\Big),$$
where $\tau_R(x) > 0$ is the local rest-frame relaxation time ($\tau_R \propto \mathrm{Kn}$), $u^\mu(x)$ is the **Landau--Lifshitz (energy-frame) fluid 4-velocity** ($u_\mu u^\mu = -1$, $u^0 > 0$), and $f_{\rm eq}[f]$ is the relativistic Maxwell--Jüttner equilibrium:
$$f_{\rm eq}(x, p) = \exp\!\big(\alpha_{\rm th}(x) + \beta_\mu(x) p^\mu\big), \qquad \beta^\mu \equiv \frac{u^\mu}{T}, \qquad \alpha_{\rm th} \equiv \frac{\mu}{T}.$$
*(Remark on Species & Statistics:* For number-non-conserving radiative/pair equilibrium, $\alpha_{\rm th} \equiv 0$, reducing the equilibrium parameters from 5 $(\alpha_{\rm th}, \beta_\mu)$ to 4 $(\beta_\mu)$ while preserving all conservation and $H$-theorem proofs below. Quantum Bose--Einstein / Fermi--Dirac statistics follow directly by replacing $\exp(\eta)$ with $[\exp(-\eta) \mp 1]^{-1}$ and $h(f) = f(\ln f - 1)$ with $f\ln f \mp (1 \pm f)\ln(1 \pm f)$.)*

Dividing by $p^0 = \omega/\alpha > 0$ yields the exact $3+1$ ADM relativistic Boltzmann equation in canonical Darboux coordinates $(x^i, p_j)$:
$$\frac{\partial f}{\partial t} + \{f, H_{\rm ADM}\}_{x, p} = -\nu_{\rm eff}(x, p)\Big(f - f_{\rm eq}[f]\Big), \qquad \nu_{\rm eff}(x, p) \equiv \frac{-u_\mu p^\mu}{p^0\,\tau_R} = \frac{\alpha\,(-u_\mu p^\mu)}{\omega\,\tau_R} > 0.$$

**Conservation Conditions (Landau Matching):** Integrating $C_{\rm AW}[f]$ and $p^\nu C_{\rm AW}[f]$ over $\mathrm{dvol}_p$:
$$\int_{\mathcal{P}^+_x} C_{\rm AW}[f]\,\mathrm{dvol}_p = 0 \iff u_\mu N^\mu[f_{\rm eq}] = u_\mu N^\mu[f] = -n,$$
$$\int_{\mathcal{P}^+_x} p^\nu C_{\rm AW}[f]\,\mathrm{dvol}_p = 0 \iff u_\mu T^{\mu\nu}[f_{\rm eq}] = u_\mu T^{\mu\nu}[f] = -e\, u^\nu.$$
Since $T^{\mu\nu}[f_{\rm eq}] = (e + P)u^\mu u^\nu + P g^{\mu\nu}$ obeys $u_\mu T^{\mu\nu}[f_{\rm eq}] = -e\, u^\nu$, four-momentum conservation **requires** $u^\mu$ to be the unique future-directed timelike eigenvector of $T^\mu{}_\nu[f]$ ($T^\mu{}_\nu u^\nu = -e\, u^\mu$).

### 4.2 Exact Existence, Uniqueness, and Monotonically Convergent Landau--Lifshitz Solver

At any event $x$, project $T^{\mu\nu}[f]$ into an Eulerian orthonormal tetrad $\{e_{\hat{a}}{}^\mu\}$ ($e_{\hat{0}}{}^\mu = n^\mu$, $\gamma_{kl} e_{\hat{i}}{}^k e_{\hat{j}}{}^l = \delta_{\hat{i}\hat{j}}$):
$$T^{\hat{a}\hat{b}} = \begin{pmatrix} E & \mathbf{F}^T \\ \mathbf{F} & \mathbf{P} \end{pmatrix}, \qquad E = \rho_{\rm Eul} > 0, \quad \mathbf{P} = \mathbf{P}^T \succeq 0.$$
Writing $u^{\hat{a}} = \Gamma(1, \mathbf{v})$ with $|\mathbf{v}| < 1$, the eigenvalue equation $T^{\hat{a}}{}_{\hat{b}} u^{\hat{b}} = -e\, u^{\hat{a}}$ becomes $\mathbf{v}(e) = (e\,\mathbf{I} + \mathbf{P})^{-1}\mathbf{F}$ and the scalar secular equation:
$$\Phi(e) \equiv e - E + \mathbf{F}^T (e\,\mathbf{I} + \mathbf{P})^{-1} \mathbf{F} = e - E + \sum_{r=1}^3 \frac{f_r^2}{e + \lambda_r} = 0,$$
where $\mathbf{P} = \sum_{r=1}^3 \lambda_r \mathbf{q}_r \mathbf{q}_r^T$ ($\lambda_r \ge 0$) and $f_r = \mathbf{q}_r^T \mathbf{F}$.

**Theorem 4.1 (Global Monotone Convergence & Degenerate Collinear Null Limit):**
1. For $e > 0$, $\Phi'(e) = 1 - |\mathbf{v}(e)|^2$ and $\Phi''(e) = 2\sum_r f_r^2/(e+\lambda_r)^3 \ge 0$ (convex).
2. At the unique critical point $e_c$ where $|\mathbf{v}(e_c)| = 1$ (unit vector $\mathbf{w} = \mathbf{v}(e_c)$ and future null vector $k^{\hat{a}} = (1, \mathbf{w})$), substituting $\mathbf{F}^T\mathbf{w} = e_c + \mathbf{w}^T\mathbf{P}\mathbf{w}$ yields
   $$\Phi(e_c) = -(E - 2\mathbf{F}^T\mathbf{w} + \mathbf{w}^T\mathbf{P}\mathbf{w}) = -T_{\hat{a}\hat{b}} k^{\hat{a}} k^{\hat{b}} = -\int_{\mathcal{P}^+_x} f\,(p_{\hat{a}} k^{\hat{a}})^2\,\mathrm{dvol}_p \le 0.$$
3. For every non-collimated distribution $f \ge 0$, $\Phi(e_c) < 0$ strictly while $\Phi(E) \ge 0$ and $\Phi'(E) > 0$. Therefore, **Newton's method initialized at $e^{(0)} = E$ converges monotonically from above** ($E \ge e^{(1)} \ge e^{(2)} \ge \dots \to e^* > e_c$) with quadratic convergence and **strict subluminality $|\mathbf{v}(e^{(k)})| < 1$ at every iterate**.
4. In the degenerate single-ray collinear null limit ($\varepsilon = 0$, $p^\mu \parallel k^\mu$), $T_{\hat{a}\hat{b}} k^{\hat{a}} k^{\hat{b}} = 0 \implies e^* = 0$ is a double root ($\Phi(e) \sim e^2/E$). Physically, collinear photons have vanishing center-of-mass invariant energy $s = -(p_1+p_2)^2 = 0$ and cannot collide; numerically, IEEE-754 float64 evaluation of $\Phi(e)$ reaches roundoff at $e/E \sim \sqrt{\epsilon_{\rm mach}} \sim 10^{-8}$, so flagging $(e/E \le 10^{-7} \;\land\; 1 - |\mathbf{v}|^2 \le 10^{-7}) \implies C_{\rm AW}[f] \equiv 0$ handles the collinear null beam cleanly without division by zero while remaining exact up to extreme boosts ($v = 0.99c$, $\Gamma \approx 7.1$, where $1 - |\mathbf{v}|^2 \approx 0.02$).

### 4.3 The Relativistic Implicit-BGK Conservation Trap and Exact Nonlinear Exponential-Convex-Dual Cure

**The Trap:** In non-relativistic BGK, the collision frequency $\nu = 1/\tau_R$ is independent of momentum, so a linearized implicit update $f^{n+1} = (f^n + \Delta t\,\nu f_{\rm eq}^n)/(1 + \Delta t\,\nu)$ is a uniform convex combination that automatically conserves moments. In **relativistic** Anderson--Witting kinetics, however, $\nu_{\rm eff}(x, p) = \frac{\alpha(-u_\mu p^\mu)}{\omega\,\tau_R}$ **depends explicitly on momentum $p$** whenever the fluid has nonzero Eulerian velocity $u^i \neq 0$! Consequently, a naive linearized implicit step using $f_{\rm eq}^n$ yields
$$\sum_k d^3 p_k\, p_k^\nu (f_k^{n+1} - f_k^n) = -\sum_k d^3 p_k\, p_k^\nu \frac{\Delta t\,\nu_{{\rm eff}, k}}{1 + \Delta t\,\nu_{{\rm eff}, k}}(f_k^n - f_{{\rm eq}, k}^n) \neq 0,$$
**violating discrete four-momentum conservation by $\mathcal{O}(|\mathbf{v}|)$** (and similarly, plugging analytical continuum Bessel parameters into a finite momentum quadrature breaks discrete conservation by $\mathcal{O}(\Delta p^r)$ and destroys the stiff $\mathrm{Kn} \to 0$ limit!).

**The Exact Cure (Nonlinear Exponential-Convex-Dual Collision Step):** Let $\{(p_{k,\mu}, d^3 p_k)\}_{k=1}^{N_v}$ be any discrete mass-shell momentum quadrature with positive weights $d^3 p_k = \alpha\sqrt{\gamma}\, p_k^0\,\varpi_k > 0$, and let $\psi_k \equiv (1, p_k^0, p_k^1, p_k^2, p_k^3)^T \in \mathbb{R}^5$ (or $\psi_k \equiv (p_k^0, p_k^1, p_k^2, p_k^3)^T \in \mathbb{R}^4$ when $\alpha_{\rm th} \equiv 0$). Advance the local collision step via the **exact integrating-factor exponential relaxation**:
$$f_k^{n+1} = e^{-\Delta t\,\nu_{{\rm eff}, k}}\, f_k^n + \big(1 - e^{-\Delta t\,\nu_{{\rm eff}, k}}\big)\, f_{{\rm eq}, k}^*, \qquad f_{{\rm eq}, k}^* \equiv \exp\!\big(\alpha_{\rm th}^* + \tilde{\beta}_\mu^* p_k^\mu\big) > 0,$$
where the multiplier vector $\boldsymbol{\Lambda}^* = (\alpha_{\rm th}^*, \tilde{\beta}_\mu^*)$ is the **unique global minimizer** of the strictly convex dual potential weighted by the exact step-integrated relaxation factor $W_k^{\rm exp}(\Delta t) \equiv d^3 p_k\big(1 - e^{-\Delta t\,\nu_{{\rm eff}, k}}\big) > 0$:
$$\mathcal{J}_{\Delta t}(\boldsymbol{\Lambda}) \equiv \sum_{k=1}^{N_v} W_k^{\rm exp}(\Delta t)\,\exp\!\big(\boldsymbol{\Lambda} \cdot \psi_k\big) - \boldsymbol{\Lambda} \cdot \sum_{k=1}^{N_v} W_k^{\rm exp}(\Delta t)\,\psi_k\, f_k^n.$$
(Self-consistency of $u_\mu^{n+1}$ in $\nu_{{\rm eff}, k}$ is achieved in 2--4 outer Picard iterations updating $u_\mu \leftarrow \mathrm{LL}(T^{\mu\nu}[f^{n+1}])$; remarkably, every theorem below holds identically at every iterate!)

**Theorem 4.2 (Exact Conservation, Unconditional Positivity, Discrete Relativistic $H$-Theorem, Causality, and AP Limit):**
1. **Existence & Uniqueness:** Since $W_k^{\rm exp} > 0$, $f_k^n \ge 0$ lies in the relative interior of the realizable moment cone, and the Hessian $H_{AB} = \sum_k W_k^{\rm exp} f_{{\rm eq}, k}^* \psi_{k,A}\psi_{k,B} \succ 0$ is strictly positive definite, $\mathcal{J}_{\Delta t}$ is strictly convex and coercive, converging in 4--8 damped Newton iterations to machine precision ($10^{-15}$).
2. **Exact Discrete Number & Four-Momentum Conservation:** At $\nabla\mathcal{J}_{\Delta t}(\boldsymbol{\Lambda}^*) = \mathbf{0}$,
   $$\sum_{k=1}^{N_v} d^3 p_k\,\psi_k\big(f_k^{n+1} - f_k^n\big) = \sum_{k=1}^{N_v} W_k^{\rm exp}(\Delta t)\,\psi_k\big(f_{{\rm eq}, k}^* - f_k^n\big) = \mathbf{0}$$
   **identically to machine precision** for every $\Delta t/\tau_R \in [0, \infty)$, every relativistic velocity $|\mathbf{v}| < 1$, every curved ADM metric, and both $\varepsilon \in \{0, 1\}$.
3. **Unconditional Strict Non-Negativity:** Since $\lambda_k \equiv 1 - e^{-\Delta t\,\nu_{{\rm eff}, k}} \in (0, 1)$, $f_k^{n+1} = (1 - \lambda_k) f_k^n + \lambda_k f_{{\rm eq}, k}^*$ is a pointwise convex combination of non-negative quantities, so $f_k^{n+1} \ge 0$ unconditionally for all $\Delta t > 0$.
4. **Unconditional Exact Discrete Relativistic $H$-Theorem ($\Delta(\sqrt{-g} S^0) \ge 0$):** Let $\mathcal{S}[f] \equiv \sqrt{-g}\, S^0[f] = -\sum_k d^3 p_k\, h(f_k)$ with strictly convex $h(f) = f(\ln f - 1)$. By Jensen's inequality on $f_k^{n+1} = (1 - \lambda_k) f_k^n + \lambda_k f_{{\rm eq}, k}^*$,
   $$\mathcal{S}[f^{n+1}] - \mathcal{S}[f^n] \ge \sum_{k=1}^{N_v} W_k^{\rm exp}(\Delta t)\Big[h(f_k^n) - h(f_{{\rm eq}, k}^*)\Big].$$
   Expanding $h(f_k^n) - h(f_{{\rm eq}, k}^*) = f_k^n \ln(f_k^n/f_{{\rm eq}, k}^*) - (f_k^n - f_{{\rm eq}, k}^*) + (f_k^n - f_{{\rm eq}, k}^*)\ln f_{{\rm eq}, k}^*$ and noting that $\sum_k W_k^{\rm exp}(f_k^n - f_{{\rm eq}, k}^*)\ln f_{{\rm eq}, k}^* = \boldsymbol{\Lambda}^* \cdot \sum_k W_k^{\rm exp}\psi_k(f_k^n - f_{{\rm eq}, k}^*) = 0$ identically (even when $\alpha_{\rm th}^* \equiv 0$!), we obtain:
   $$\mathcal{S}[f^{n+1}] - \mathcal{S}[f^n] \ge \sum_{k=1}^{N_v} W_k^{\rm exp}(\Delta t)\, f_{{\rm eq}, k}^* \left[\frac{f_k^n}{f_{{\rm eq}, k}^*}\ln\!\frac{f_k^n}{f_{{\rm eq}, k}^*} - \frac{f_k^n}{f_{{\rm eq}, k}^*} + 1\right] \equiv D_{\rm KL}\!\big(f^n \,\|\, f_{\rm eq}^*; W^{\rm exp}\big) \ge 0,$$
   with equality if and only if $f_k^n = f_{{\rm eq}, k}^*$ for all $k$. $\blacksquare$
5. **Bypassing the Bolley--Crouzeix Positivity Barrier:** Unlike rational DIRK/IMEX schemes (which cannot exceed 1st-order unconditional positivity as $\Delta t/\tau_R \to \infty$), exponential relaxation integrates homogeneous relaxation exactly in time while maintaining unconditional positivity and $H$-theorem, enabling 2nd-order symmetric Strang splitting $\mathcal{C}_{\Delta t/2}^{\rm exp} \circ \mathcal{T}_{\Delta t}^{\rm SSPRK2} \circ \mathcal{C}_{\Delta t/2}^{\rm exp}$ in non-stiff/moderate regimes and 1st-order globally entropy-increasing AP-IMEX ($\mathcal{C}_{\Delta t}^{\rm exp} \circ \mathcal{T}_{\Delta t}^{\rm upwind}$) across all regimes.
6. **Strict Causality:** Because $C_{\rm AW}[f]$ is purely algebraic in space, the principal symbol of the kinetic PDE is governed exclusively by the microscopic velocities $v_{\rm Eul}^i = \gamma^{ij} p_j/\omega$ satisfying $|v_{\rm Eul}|_\gamma < 1$ ($\varepsilon = 1$) and $|v_{\rm Eul}|_\gamma = 1$ ($\varepsilon = 0$). Unlike parabolic Eckart / Landau--Lifshitz Navier--Stokes, high-$k$ perturbations propagate strictly causally with relaxation-regulated Müller--Israel--Stewart dispersion.
7. **Exact Asymptotic-Preserving Relativistic Euler Limit ($\mathrm{Kn} \to 0$):** Holding $\Delta t = \mathcal{O}(\Delta x/c)$ fixed while $\tau_R \to 0$, $e^{-\Delta t\,\nu_{{\rm eff}, k}} \to 0$ exponentially and $W_k^{\rm exp} \to d^3 p_k$. Thus $f^{n+1} \to f_{\rm eq}^*$ in a single step, where $f_{\rm eq}^*$ is the **unique relativistic Maxwell--Jüttner equilibrium matching the exact $3+1$ conserved densities** $(\sqrt{-g} N^0, \sqrt{-g} T^{0\nu})$—performing exact conservative-to-primitive GRHD inversion and reproducing the exact relativistic Euler fluxes $T^{i\nu}[f_{\rm eq}^*] = (e+P)u^i u^\nu + P g^{i\nu}$ with sound speed $c_s = 1/\sqrt{3}$ ($\varepsilon=0$) and the exact Synge EOS ($\varepsilon=1$).

### 4.4 Optically Thick Diffusive Limit ($\kappa_{\rm cell} \gg 1$): Positivity-Limited Relativistic UGKS

In dynamical $3+1$ Numerical Relativity, the spacetime metric already requires the causal light-crossing CFL $\Delta t \le C_{\rm CFL}\Delta x/c_{\max}$. At this CFL, naive 1st-order upwind IMEX is unconditionally stable as $\kappa_{\rm cell} \equiv \Delta x/(c\tau_R) \gg 1$ (zero $\Delta t \le \tau_R$ stiffness!), **but** suffers from $\mathcal{O}(c\Delta x)$ upwind numerical viscosity overwhelming the physical relativistic diffusion coefficient $D = \frac{1}{3} c^2 \tau_R = \frac{1}{3} c\Delta x/\kappa_{\rm cell}$.

To achieve **simultaneous AP accuracy in both the hyperbolic Euler limit and the optically thick diffusive limit** at $\Delta t \sim \Delta x/c$, we integrate $\partial_t f + v_k \partial_x f = -\nu_k(f - f_{\rm eq})$ analytically along the characteristic across each cell interface $x_{i+1/2}$ over $[0, \Delta t]$ (Relativistic Unified Gas-Kinetic Scheme, UGKS). Setting $z_k \equiv \nu_k \Delta t > 0$, the exact time-averaged interface distribution is:
$$\bar{f}_{k, i+1/2} = c_{\rm free}(z_k)\, f_{k, i+1/2}^{\rm upwind} + c_{\rm eq}(z_k)\, f_{{\rm eq}, k, i+1/2} - \theta_{\rm pos}\, c_{\rm grad}(z_k)\, v_k\,\big(\partial_x f_{{\rm eq}, k}\big)_{i+1/2},$$
with exact closed-form positive blending weights:
$$c_{\rm free}(z) = \frac{1 - e^{-z}}{z}, \qquad c_{\rm eq}(z) = 1 - c_{\rm free}(z), \qquad c_{\rm grad}(z) = \Delta t\,\frac{z - 2 + (2 + z) e^{-z}}{z^2} \ge 0.$$
- **Free streaming ($z \to 0$):** $c_{\rm free} \to 1$, $c_{\rm eq} \to 0$, $c_{\rm grad} \sim \frac{1}{6}\nu_k\Delta t^2 \to 0$ (pure upwind kinetic transport).
- **Optically thick diffusive limit ($z \to \infty$, $\kappa_{\rm cell} \gg 1$):** $c_{\rm free} \sim 1/z \to 0$ suppresses $\mathcal{O}(c\Delta x)$ upwind numerical diffusion by $\kappa_{\rm cell}^{-1}$, while $c_{\rm grad} \to 1/\nu_k = \tau_{\rm eff}$ yields the **exact physical relativistic Fick/Chapman--Enskog diffusion flux** $\bar{F}_E = -\frac{1}{3} c^2 \tau_R \partial_x e$ (with 2nd-order minmod-reconstructed $f_{i+1/2}^{\rm upwind}$ and $f_{{\rm eq}, i+1/2}$ so smooth interface jumps vanish at $\mathcal{O}(\Delta x^2)$ while shocks remain oscillation-free!).
- **Conservative Cell-Budget Positivity Limiter (FCT / Zhang--Shu / Hu--Adams--Shu):** Enforcing only interface positivity $\bar{f}_{k, i+1/2} \ge 0$ is **insufficient** to guarantee cell-average positivity $f_{k, i}^* \ge 0$ at sharp vacuum fronts ($f_{k,i}^n = 0$ adjacent to $e_{i+1} > 0$), because a positive interface equilibrium $f_{{\rm eq}, i+1/2} = \frac{1}{2} e_{i+1} > 0$ drives an outgoing flux $\mathcal{F}_{k, i+1/2}^{\rm UGKS} > 0$ out of the empty cell $i$. We therefore pair the interface-limited UGKS flux $\mathcal{F}_{k, i+1/2}^{\rm UGKS} = v_k \bar{f}_{k, i+1/2}$ with the guaranteed-positive 1st-order upwind flux $\mathcal{F}_{k, i+1/2}^{\rm low} = v_k^+ f_{k,i}^n + v_k^- f_{k,i+1}^n$ (whose update $f_{k,i}^{\rm low} \ge (1 - \mathrm{CFL}) f_{k,i}^n \ge 0$ is unconditionally non-negative under $\mathrm{CFL} \le 1$) via an exact Flux-Corrected Transport (FCT) cell-budget limiter on the anti-diffusive correction $A_{k, i+1/2} \equiv \mathcal{F}_{k, i+1/2}^{\rm UGKS} - \mathcal{F}_{k, i+1/2}^{\rm low}$:
  $$\mathcal{F}_{k, i+1/2}^{\rm lim} \equiv \mathcal{F}_{k, i+1/2}^{\rm low} + \theta_{k, i+1/2}^{\rm FCT}\, A_{k, i+1/2}, \qquad P_{k,i}^- \equiv \frac{\Delta t}{\Delta x}\Big[\max(A_{k,i+1/2}, 0) + \max(-A_{k,i-1/2}, 0)\Big],$$
  $$R_{k,i}^- \equiv \min\!\left(1,\, \frac{f_{k,i}^{\rm low}}{\max(P_{k,i}^-, 0)}\right), \qquad \theta_{k, i+1/2}^{\rm FCT} \equiv \begin{cases} R_{k,i}^-, & A_{k,i+1/2} \ge 0, \\ R_{k,i+1}^-, & A_{k,i+1/2} < 0. \end{cases}$$
  By construction, $\mathcal{F}_{k,i+1/2}^{\rm lim}$ is a single unique interface flux (exact machine-precision conservation), enforces **unconditional cell-average non-negativity** $f_{k,i}^* \ge f_{k,i}^{\rm low} - R_{k,i}^- P_{k,i}^- \ge 0$ even at exact vacuum fronts ($e_{\rm bg} = 0$), and activates identically as $\theta_{k,i+1/2}^{\rm FCT} \equiv 1$ throughout smooth interior diffusive regions (preserving full asymptotic UGKS accuracy with zero degradation).
- **Quasi-Static Slow-Diffusive Extension ($\Delta t \gg \Delta x/c$):** In static/quasi-static optically thick regimes where one additionally wishes to exceed the light-crossing CFL $\Delta t > \Delta x/c$, decomposing $f = f_{\rm eq} + g$ (micro--macro / Jin--Pareschi penalized split) and treating the diffusion flux $-\nabla\cdot(D\nabla e)$ implicitly via a symmetric positive-definite elliptic/tridiagonal solve eliminates even the hyperbolic CFL while smoothly reverting to causal hyperbolic transport at $\mathrm{Kn} \gtrsim 1$.

---

## 5. Unified Einstein--Vlasov--Boltzmann Coupling Architecture

The collisionless and collisional formulations integrate seamlessly into a single dynamical $3+1$ Numerical Relativity solver:

| Component | Representation | Key Geometric / Conservation Guarantee |
|---|---|---|
| **Spacetime Metric** $(\alpha, \beta^i, \gamma^{ij}, K_{ij})$ | Quadratic ($p=2$, $C^1$) THB-splines on adaptive 3D octree / block-AMR (or mapped directly to BSSN/Z4c fields using $\tilde{\rho}, \tilde{S}_i, \mathfrak{S}_{ij}$) | $\alpha_h > 0$, $\gamma_h^{ij} \in \mathrm{SPD}(3)$ everywhere; no $1/\alpha$ division at horizons; exact nested prolongation |
| **Collisionless Vlasov Sector** ($\varepsilon \in \{0,1\}$) | Symplectic Lagrangian phase-space elements $(X_p^i, P_{p,j}, w_p)$ advanced by Implicit Midpoint / GL2 | Exact $\det J = 1$ (Liouville), $|g^{\mu\nu} P_\mu P_\nu + \varepsilon m^2| \equiv 0$, exact AMR integral $T^{\mu\nu}$ conservation, zero uniform-metric AMR kick |
| **Collisional Boltzmann Sector** ($\varepsilon \in \{0,1\}$, all $\mathrm{Kn}$) | Eulerian/discrete-velocity phase space on $(x^i, p_{\hat{a}})$ (or hybrid cell-wise deterministic relaxation) with Exponential-Convex-Dual + Positivity-Limited UGKS | Exact $10^{-15}$ 4-momentum & number conservation, $f \ge 0$, exact discrete relativistic $H$-theorem $\Delta \mathcal{S} \ge 0$, causal $|v| \le 1$, exact Euler & diffusive AP limits |

---

## 6. Slurm Verification Prototype and Quantitative Audit Results

A self-contained Python verification suite in [`proto_vlasov/`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/) directly verifies every theorem and numerical algorithm in §§1--5 across both massive ($\varepsilon = 1$) and null ($\varepsilon = 0$) sectors:
- [`test_01_symplectic_liouville.py`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/test_01_symplectic_liouville.py) — Symplectic geodesics (GL1/GL2 vs RK4), exact complex-step Liouville Jacobian $\det J$, mass-shell preservation, Kerr--Schild horizon crossing ($r = 6M \to 0.59M$), photon sphere ($r = 3M$), and dynamical time-dependent $3+1$ spacetime.
- [`test_02_amr_thb_conservation.py`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/test_02_amr_thb_conservation.py) — 1D/2D quadratic ($p=2$, $C^1$) THB-splines with hanging corners, convex $\mathrm{SPD}$ metric preservation, exact $T^{\mu\nu}$ integral conservation & nodal energy bounds, zero uniform-metric AMR kick, exact dynamic AMR regridding commutativity, and coupled symplectic Field--Vlasov reciprocity on AMR.
- [`test_03_covariant_ap_boltzmann.py`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/test_03_covariant_ap_boltzmann.py) — 3D axisymmetric momentum quadrature $(p,\mu)$ (480 modes), globally monotone 3D Landau--Lifshitz solver, curved-ADM homogeneous relaxation (exposing naive linearized implicit AW failure vs exact Exponential-Convex-Dual across $\Delta t/\tau_R \in [10^{-4}, 10^6]$ for massive, null, and pure-radiation $\alpha_{\rm th}\equiv 0$), 1+1D relativistic Boltzmann across $\mathrm{Kn} \in [10^{-6}, 10^{+4}]$ at fixed causal CFL (with exact KFVS Relativistic Euler AP equivalence and bitwise spacelike causality), and optically thick diffusive Positivity-Limited Relativistic UGKS ($\kappa_{\rm cell} = 20$) vs naive upwind IMEX.
- [`test_04_coupled_einstein_vlasov_spherical.py`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/test_04_coupled_einstein_vlasov_spherical.py) — End-to-end nonlinearly coupled $1+1$D spherical Polar-Areal Einstein--Vlasov implosion and bounce for massive ($\varepsilon=1$) and null ($\varepsilon=0$) shells.

**Execution Provenance:** Executed on Slurm compute node `csr051` (partition `agentic`, Slurm Job `2413070`, total wall time `46.20 s`, **0 failures**; raw structured output in [`proto_vlasov/results.json`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/results.json) and log in [`proto_vlasov/run.log`](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/run.log)).  
**Reproduce Command:**
```bash
bash /home/schmidt/ssci-haiyangw/.gemini/config/skills/hpc-login-node-guardrail/scripts/run_on_slurm.sh \
  --mode cpu --name vlasov_p2_verify --time 00:15:00 -- \
  /home/schmidt/ssci-haiyangw/venvs/viz/bin/python3 -u \
  /home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_vlasov/run_all_checks.py
```

### Summary of Verified Quantitative Metrics

| Module / Test Case | Metric Verified | Measured Result | Reference / Baseline |
|---|---|---:|---|
| **1A-i** KS Bound Massive Orbit (85.5 orbits, $\Delta t=2M$) | GL1 symplectic $\|J^T\Omega J - \Omega\|_\infty$ / Liouville $|\det J - 1|$ | `7.60e-15` / `4.44e-16` | RK4: `7.68e-07` / `3.62e-08` ($10^8\times$ worse) |
| **1A-i** KS Bound Massive Orbit | GL2 max $|\Delta E|$ (zero secular drift) / mass-shell | `3.27e-11` / `8.88e-16` | RK4 secular drift: `2.05e-09` |
| **1A-ii** KS Horizon Crossing ($r=6M \to 0.59M$) | Massive ($\varepsilon=1$): rel $|\Delta E|$, mass-shell, $v_{\rm Eul}$ | `8.20e-11`, `5.33e-15`, `[0.480, 0.958]` | Strictly subluminal across $r=2M$ |
| **1A-ii** KS Horizon Crossing ($r=6M \to 0.59M$) | Null ($\varepsilon=0$): rel $|\Delta E|$, mass-shell, $v_{\rm Eul}$ | `1.08e-10`, `3.55e-15`, `1.000000000000` | Exact luminal propagation across $r=2M$ |
| **1A-iii** Photon Sphere ($r=3M$, $\varepsilon=0$) | Impact param $|b - 3\sqrt{3}M|$ / $\max|r-3M|$ | `0.00e+00` / `0.00e+00` | Exact analytical $b = 3\sqrt{3}M$ |
| **1B** Dynamical Time-Dep. $3+1$ Metric ($\varepsilon=1, 0$) | Liouville $|\det J - 1|$ / GL1 & GL2 energy-rate order | `6.66e-16`, `2.22e-16` / `p=2.00, 4.00` | Exact non-autonomous symplecticity |
| **2A** 2D AMR THB-Splines ($N_{\rm act}=119$, corners) | PoU / $\nabla$PoU / $\min\phi$ / $\min\lambda(\gamma_h^{-1})$ | `8.88e-16` / `1.83e-15` / `0.0` / `0.678` | $C^1$ jump at $10^{-8}$: `2.96e-08` |
| **2B** Curved 2D AMR Deposition ($\varepsilon=1, 0$) | Rel integral err $(E, P, \alpha S)$ / Cauchy--Schwarz viol | `<= 1.25e-15` / `0.00e+00` | Exact across coarse-fine boundaries |
| **2B** Uniform-Metric AMR Kick & Regridding | THB $\max|\dot{P}|$ / refine $|\Delta H|/H$ / coarsen $|P^TQ_f-Q_c|$ | `7.77e-16` / `3.32e-16` / `1.64e-15` | Naive width-jump jump: `1.25e-02` |
| **2C** Coupled Symplectic Field--Vlasov on 1D AMR | Power reciprocity err / rel $|\Delta H_{\rm tot}|/H_0$ | `2.47e-17` / `6.24e-07` | Active exchange $|\Delta H_{\rm mat}|=5.14\times 10^{-3}$ |
| **3A** 3D Monotone Landau--Lifshitz ($v \le 0.99c$) | Max eig residual / monotone & subluminal / null beam | `8.67e-16` / `True` / detected (`e*=0`) | Converges monotonically for all $v<1$ |
| **3B** Curved ADM Homogeneous Relaxation ($\Delta t/\tau_R \in [10^{-4}, 10^6]$) | $\varepsilon=1$, $\varepsilon=0$, $\alpha_{\rm th}\equiv 0$: $|\Delta T^{0\nu}|/T^{00}$, $\Delta S - D_{\rm KL}$ | `<= 1.35e-15`, `>= -6.0e-14` ($\min f > 0$) | Naive linearized AW: `5.6e-3`--`7.0e-3` (broken!) |
| **3C** 1+1D AP Boltzmann ($\mathrm{Kn} \in [10^{-6}, 10^{+4}]$, fixed CFL) | $\mathrm{Kn}=10^{-6}$ ($\Delta t/\mathrm{Kn}=9375$): $|\Delta E|/E$, $\|f-f_{\rm eq}\|_1$, vs KFVS Euler, spacelike edge jump | `<= 5.7e-15`, `0.00e+00`, **`1.11e-14`**, `<= 1.0e-15` | Exact global $\Delta\mathcal{S} > 0$, null $|P/e-1/3|=2.22\times 10^{-16}$ |
| **3D** Optically Thick Diffusion ($\kappa_{\rm cell}=20, \Delta t/\tau_R=8$) | Smooth pulse ($e_{\rm bg}=1$): FCT-UGKS $L^2$ err / $\min\theta$ / $|\Delta E|/E$<br>Vacuum front ($e_{\rm bg}=0$): FCT-UGKS $\min f$ / $|\Delta E|/E$ / $L^2$ err | **`5.74e-03`** / `1.000` / `1.01e-14`<br>**`0.00e+00`** / `7.14e-15` / `9.27e-02` | Naive IMEX: `1.85e-01` ($32.2\times$ worse)<br>Iface-only $\min f = -0.158$ (fails!); Naive IMEX `3.04e-01` |
| **4** Spherical Coupled $3+1$ Einstein--Vlasov ($\varepsilon=1, 0$) | Reflecting $[0,R_{\max}]$ B-spline PoU / $\nabla$PoU / $|\phi_0'(0)|$<br>Implosion/bounce $\max(2m/r)$, $\min\alpha$, rel $|\Delta M_{\rm ADM}|/M$, MS flux err | `3.33e-16` / `3.55e-15` / `0.00e+00`<br>$\varepsilon=1$: `0.394`, `0.724`, `5.86e-04`, `1.46e-03`<br>$\varepsilon=0$: `0.301`, `0.803`, `4.48e-04`, `1.02e-06` | Exact reflecting boundary PoU & strong-field GR coupling |

