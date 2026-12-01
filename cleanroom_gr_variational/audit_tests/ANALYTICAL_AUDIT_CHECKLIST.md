# Independent Adversarial Analytical & Numerical Audit Checklist

**Owner:** `@verifier-carbon`  
**Scope:** Clean-room first-principles verification of Pillars 1, 2, and 3 ($G = c = 1$, signature $(-,+,+,+)$).

---

## 1. Pillar 1 Audit Criteria: Relativistic Variational Particle in Dynamical 3+1 GR

### 1.1 Exact On-Shell Covariant Conservation ($\nabla_\mu T^{\mu\nu} = 0$) & Noether's Second Theorem
- **[P1-A1] Full 4D Diffeomorphism Invariance of $S_{\rm matter}[g_{\mu\nu}, \Psi]$:**
  - Does $S_{\rm matter}$ depend *exclusively* on dynamical spacetime geometry $g_{\mu\nu}$ and dynamical matter degrees of freedom $\Psi$, with **zero** non-dynamical coordinate background structures (e.g., fixed coordinate shape functions $W(\mathbf{x} - \mathbf{z}(t))$ or coordinate-slice attachments)?
  - Under an arbitrary compactly supported spacetime vector field $\xi^\mu(x)$, does $\delta_\xi S_{\rm matter} = \int \frac{\delta S}{\delta g_{\mu\nu}} \mathcal{L}_\xi g_{\mu\nu} d^4x + \int \frac{\delta S}{\delta \Psi} \mathcal{L}_\xi \Psi \equiv 0$ hold *identically*?
- **[P1-A2] Complete Hilbert Metric Variation:**
  - Is $T^{\mu\nu}(x) \equiv \frac{2}{\sqrt{-g(x)}} \frac{\delta S_{\rm matter}}{\delta g_{\mu\nu}(x)}$ computed by differentiating **every** occurrence of $g_{\mu\nu}$ — including volume factors $\sqrt{-g}$, metric-dependent smoothing kernels, geodesic distances / Synge world function $\sigma_g(x,z)$, parallel propagators, or auxiliary regularizer PDEs?
  - *Automatic Failure Mode 1 (Rigid Coordinate Dust):* $T^{\mu\nu}(t,\mathbf{x}) = \rho_0(t,\mathbf{x}) u^\mu(t) u^\nu(t)$ with finite width $\sigma > 0$ and a single trajectory $\mathbf{z}(t)$ violates $\nabla_\mu T^{\mu\nu} = 0$ pointwise at $\mathcal{O}(\ddot{z})$ in flat space and $\mathcal{O}(\sigma \nabla \Gamma)$ in curved space because 3 trajectory ODEs cannot cancel 4 PDEs across an infinite continuum of spatial points without internal stresses or distributed degrees of freedom.
  - *Automatic Failure Mode 2 (Dropped Kernel Variation):* Varying $g_{\mu\nu}$ inside $\sqrt{-g_{\alpha\beta}\dot{z}^\alpha \dot{z}^\beta}$ while holding a metric-dependent kernel $W_g(x,z)$ fixed during metric variation breaks Noether's identity and yields $\nabla_\mu T^{\mu\nu} \neq 0$.
  - *Subtlety 3 (Single-Worldline Geodesic-Ball Conical Stress):* Varying Synge's world function $\sigma_g(z,y)$ around a single point worldline $z(\tau)$ introduces an $r^{-2}$ radial stress funneling momentum from $r \sim \sigma$ to $r = 0$, whereas distributed field / relativistic elasticity / cohesive fluid / covariant Vlasov micro-ensemble or auxiliary PDE formulations maintain smooth bounded $T^{\mu\nu}$ everywhere.

### 1.2 Horizon Crossing, Causality, and Energy Conditions
- **[P1-B1] Subluminal Support & Absence of Horizon Leakage:**
  - Infinite-tail kernels (e.g., Gaussian $e^{-r^2/2\sigma^2}$) leak non-zero $T^{\mu\nu}$ outside an apparent horizon ($r > 2M$) even after the particle is deep inside $r < 2M$.
  - Even compactly supported rigid kernels coupled instantaneously along spacelike $t = \mathrm{const}$ slices transmit perturbations superluminally across distance $\sigma$ (leaking across $r = 2M$ when $2M - \sigma < r_p < 2M$). Verify whether the formulation uses strictly hyperbolic/causal propagation or analyzes/bounds horizon crossing cleanly.
- **[P1-B2] Regularity as $\alpha \to 0$ and Strong Shift $|\beta^i| > \alpha$:**
  - Verify that Eulerian projections $(\rho_E, S_i, S_{ij})$ and evolved momentum variables (covariant $p_i$) contain no uncancelled $1/\alpha$ poles and strictly satisfy $v^i v_i = \gamma_{ij} v^i v^j < 1$ with $v^i = \alpha^{-1}(\dot{z}^i + \beta^i)$ and Dominant Energy Condition (DEC).

### 1.3 Zero Flat-Space Self-Acceleration & Weak-Field $\mathcal{O}((q/\sigma)^2)$ Suppression
- **[P1-C1] Flat-Space Constant-Velocity Zero Self-Force & 4-Momentum Covariant Inertia:**
  - Does a particle moving at constant relativistic velocity $\mathbf{v}$ across the discrete grid in both Minkowski ($\alpha=1,\beta^i=0$) and shifted flat coordinates ($\beta^i \neq 0$) suffer zero net self-force and avoid the Abraham--Lorentz--Poincar\'e $4/3$ non-covariant inertia defect?
- **[P1-C2] Elimination of Spurious $\mathcal{O}((q/\sigma)^2)$ Self-Force / Self-Torque & Nordtvedt Violation:**
  - Gross self-force scale inside radius $\sigma$ is $m_p |\nabla \Phi_{\rm self}| \sim (q/\sigma)^2$ (with $M_0 = 1$). At $R_0 = 20 M_0, q = 10^{-2}, \sigma \sim 0.5 M_0$, $(q/\sigma)^2 \sim 4\times 10^{-4}$ exceeds the physical GW radiation-reaction scale $\mathcal{O}((q/R_0)^5)$ by $> 5$ orders of magnitude.
  - Check all 4 sources of spurious $\sigma$-dependent drift/torque:
    1. Non-adjoint spatial deposition vs force evaluation ($W_{\rm dep} \neq W_{\rm force}$ or non-antisymmetric derivative);
    2. Coordinate-fixed smoothing width $\sigma_{\rm coord}$ instead of proper width $\sigma_{\rm phys}$ ($E_{\rm self}(R) \sim -q^2 / (\psi(R)^2 \sigma_{\rm coord}) \implies F_R^{\rm Nordtvedt} \propto (q/\sigma) q M_0 / R^2$);
    3. Missing internal virial/Poincar\'e stresses ($\int T^{ii} d^3x = -\frac{1}{2} E_{\rm bind}$), violating the Strong Equivalence Principle (effacement);
    4. Unrenormalized bare mass $m_p \neq m_{\rm ADM}$ or improper self-field subtraction that violates Bianchi consistency $\nabla_\mu G^{\mu\nu} = 0$.

### 1.4 Discrete Space-Time Reciprocity
- **[P1-D1] Spatial Adjointness & AMR Coarse-Fine Conservation:**
  - Does deposition to $\sqrt{-g_{\mathbf{i}}} T^{\mu\nu}_{\mathbf{i}}$ use quadrature weights $V_{\mathbf{i}}^{-1} W_{\mathbf{i}}(\mathbf{z})$ adjoint to partition-of-unity metric interpolation $\sum_{\mathbf{i}} W_{\mathbf{i}}(\mathbf{z}) = 1$, avoiding spurious self-forces at AMR boundaries?
- **[P1-D2] Temporal Coupling (Stage Consistency & Symplecticity):**
  - Operator-split frozen-metric pushing breaks RK4 order to $\mathcal{O}(\Delta t^2)$ and injects $\partial_t \mathcal{C}_\mu \neq 0$ constraint violations.
  - Monolithic RK4 is 4th-order stage-consistent, while symmetric/symplectic integrators (Gauss--Legendre implicit midpoint, discrete variational integrators, or Tao extended-phase-space) eliminate secular energy/angular-momentum drift on non-separable GR Hamiltonians $H = \alpha \sqrt{m^2 + \gamma^{ij} p_i p_j} - \beta^i p_i$.

---

## 2. Pillar 2 Audit Criteria: General Relativistic Einstein--Vlasov--Boltzmann

- **[P2-A1] Mass-Shell Cotangent Geometry ($\varepsilon \in \{0,1\}$):**
  - In canonical $(x^i, p_i)$ coordinates (covariant lower-index spatial momentum $p_i$), verify $H(x^i, p_j, t) = \alpha \sqrt{\varepsilon m^2 + \gamma^{jk} p_j p_k} - \beta^j p_j$, exact divergence-free Liouville flow $\partial_t f + \partial_{x^i}((\partial_{p_i} H) f) - \partial_{p_i}((\partial_{x^i} H) f) = 0$ with flat measure $d^3x \, d^3p_i$, and $\alpha$-independent regularity of $(\rho_E, S_i, S_{ij})$ since $\sqrt{-g}\, p^0 = \sqrt{\gamma}\sqrt{\varepsilon m^2 + \gamma^{jk} p_j p_k}$.
- **[P2-B1] Adaptive 3+1 Mesh Conservation:**
  - Verify conservative refluxing / adjoint restriction-prolongation across AMR interfaces preserving discrete mass/energy-momentum moments and $f \ge 0$.
- **[P2-C1] Asymptotic-Preserving Relativistic Boltzmann Operator:**
  - Must use **Anderson--Witting** weight $(-u_\mu^{\rm LRF} p^\mu)/\tau$ (NOT Marle $m/\tau$, which fails for $\varepsilon = 0$ and has no spectral gap as $p \to \infty$).
  - Must determine $(u^\mu_{\rm LRF}, \mathcal{E}_{\rm LRF})$ via the **Landau--Lifshitz** timelike eigenvector $T^\mu_{\ \nu}[f] u^\nu_{\rm LRF} = -\mathcal{E}_{\rm LRF} u^\mu_{\rm LRF}$.
  - **Critical Implicit AP Trap:** In implicit backward-Euler / IMEX updates with $u^\mu_{\rm LRF} \neq n^\mu$, the effective relaxation factor $\theta(p) = \frac{\Delta t (-u_\mu p^\mu)}{\tau (-n_\nu p^\nu) + \Delta t (-u_\mu p^\mu)}$ depends on $p$. Evaluating $(u^\mu, T, \mu)$ from pre-collision $f^*$ **violates** discrete 4-momentum conservation and the $H$-theorem at finite $\Delta t / \tau$! Matching $(u^{n+1}, T^{n+1}, \mu^{n+1})$ implicitly to $f^{n+1}$ (with discrete maximum-entropy J\"uttner equilibrium on discrete momentum grids) guarantees exact 4-momentum conservation, strict positivity $f^{n+1} \ge 0$, unconditional discrete $H$-theorem $S^0[f^{n+1}] \ge S^0[f^*]$, subluminal characteristics, and stiffness-free relaxation to causal relativistic Euler as $\mathrm{Kn} \to 0$.

---

## 3. Pillar 3 Audit Criteria: Einstein--Maxwell--Vlasov (EMV) for Extremal Collapse

- **[P3-A1] Unified Action & Sign Consistency ($G=c=1$, $(-,+,+,+)$):**
  - $S = \frac{1}{16\pi}\int \sqrt{-g} R d^4x - \frac{1}{16\pi}\int \sqrt{-g} F_{\mu\nu} F^{\mu\nu} d^4x + S_{\rm kinetic}[g, A, f]$ giving $G_{\mu\nu} = 8\pi (T_{\mu\nu}^{\rm Max} + T_{\mu\nu}^{\rm kin})$, $\nabla_\nu F^{\mu\nu} = 4\pi J^\mu$, $\nabla_\mu T^{\mu\nu}_{\rm Max} = -F^{\nu\alpha} J_\alpha = -\nabla_\mu T^{\mu\nu}_{\rm kin}$.
  - Canonical vs kinetic momentum relation: $\pi_\mu = p_\mu + q A_\mu$, mass-shell $g^{\mu\nu}(\pi_\mu - q A_\mu)(\pi_\nu - q A_\nu) = -m^2$.
- **[P3-B1] Curved-Space DEC / Cochain Gauss Laws ($D_i E^i = 4\pi \rho_q$, $D_i B^i = 0$):**
  - Primary evolved fields **must** be the metric-independent twisted/untwisted cochain densities $\mathcal{E}^i = \sqrt{\gamma} E^i$, $\mathcal{B}^i = \sqrt{\gamma} B^i$, $\varrho_q = \sqrt{\gamma} \rho_q = \sqrt{-g} J^0$, and $\mathcal{J}^i = \sqrt{-g} J^i$ so that $\partial_i \mathcal{E}^i = 4\pi \varrho_q$, $\partial_i \mathcal{B}^i = 0$, and $\partial_t \varrho_q + \partial_i \mathcal{J}^i = 0$ hold topologically to machine precision even when $\gamma_{ij}(t,\mathbf{x})$ deforms dynamically!
  - Current deposition $\mathcal{J}^i$ must satisfy exact discrete charge continuity $\varrho_q^{n+1} - \varrho_q^n + \Delta t \, \mathrm{div}_h \mathcal{J}^{n+1/2} = 0$ (Esirkepov / Villasenor--Buneman / DEC 1-chain integration).
- **[P3-C1] Near-Extremal Throat Regularity ($|Q|/M \to 1$, $\alpha \to 0$, $\kappa \to 0$):**
  - Slicing must avoid coordinate pathology at marginally trapped surfaces (e.g., $1+\log$ trumpet / horizon-penetrating / areal-observer-regularized gauge rather than singular polar-areal slicing past horizon formation), with $\alpha$-free Eulerian EMV source variables and clear separation of Type I metastable equilibria vs Type II critical scaling.
