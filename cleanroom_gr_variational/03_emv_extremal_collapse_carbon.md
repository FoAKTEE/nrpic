# Relativistic Variational Einstein--Maxwell--Vlasov (EMV) Formulation for Extremal Critical Gravitational Collapse ($|Q|/M \to 1$)

**Clean-Room First-Principles Derivation & Numerical Verification (Pillar 3)**

---

## 1. Unified Covariant Action Principle and $3+1$ Geometry

### 1.1 Conventions and $3+1$ ADM Foliation

We work in geometrized units $G = c = 1$ on a four-dimensional globally hyperbolic spacetime $(\mathcal{M}^4, g_{\mu\nu})$ with metric signature $(-,+,+,+)$. Greek indices $\mu,\nu,\rho,\sigma \in \{0,1,2,3\}$ denote spacetime coordinates $x^\mu = (t, x^i)$, and Latin indices $i,j,k,l \in \{1,2,3\}$ denote spatial coordinates on spacelike $t = \mathrm{const}$ Cauchy hypersurfaces $\Sigma_t$.

In the $3+1$ Arnowitt--Deser--Misner (ADM) decomposition parameterized by lapse $\alpha > 0$, shift vector $\beta^i$, and Riemannian spatial metric $\gamma_{ij}$ (with inverse $\gamma^{ij}$ and determinant $\gamma \equiv \det(\gamma_{ij}) > 0$), the line element and inverse metric read
$$
ds^2 = g_{\mu\nu}\,dx^\mu dx^\nu = -\alpha^2\,dt^2 + \gamma_{ij}(dx^i + \beta^i\,dt)(dx^j + \beta^j\,dt),
$$
$$
g_{00} = -\alpha^2 + \beta_k \beta^k, \quad g_{0i} = \beta_i \equiv \gamma_{ij}\beta^j, \quad g_{ij} = \gamma_{ij},
$$
$$
g^{00} = -\frac{1}{\alpha^2}, \quad g^{0i} = \frac{\beta^i}{\alpha^2}, \quad g^{ij} = \gamma^{ij} - \frac{\beta^i \beta^j}{\alpha^2}, \quad \sqrt{-g} = \alpha\sqrt{\gamma}.
$$
The future-directed timelike unit normal to $\Sigma_t$ is
$$
n_\mu = (-\alpha, 0, 0, 0), \qquad n^\mu = g^{\mu\nu}n_\nu = \left(\frac{1}{\alpha}, -\frac{\beta^i}{\alpha}\right), \qquad n_\mu n^\mu = -1,
$$
so the coordinate time vector decomposes as $(\partial_t)^\mu = \alpha n^\mu + \beta^\mu$ with $\beta^\mu = (0, \beta^i)$. The orthogonal spatial projector is $\gamma_{\mu\nu} = g_{\mu\nu} + n_\mu n_\nu$, with mixed components $\gamma^0{}_0 = 0$, $\gamma^0{}_j = 0$, $\gamma^i{}_0 = \beta^i$, and $\gamma^i{}_j = \delta^i_j$. Importantly, because $n_i = 0$, lowering a spatial index on $\gamma_{\mu\nu}$ gives $\gamma_{i\mu} = g_{i\mu}$ identically, and any purely spatial vector ($n_\mu V^\mu = 0$) satisfies $V^0 = 0$ and $V_0 = \beta^i V_i$. The extrinsic curvature is $K_{ij} = -\gamma_i{}^\mu \gamma_j{}^\nu \nabla_\mu n_\nu = \frac{1}{2\alpha}(\mathcal{L}_\beta \gamma_{ij} - \partial_t \gamma_{ij})$, where $\mathcal{L}_\beta \gamma_{ij} = D_i \beta_j + D_j \beta_i$ and $D_i$ is the Levi-Civita connection of $\gamma_{ij}$.

To prevent metric-density ambiguities in exterior and discrete calculus, we distinguish the metric-independent permutation symbol $\tilde{\epsilon}_{ijk} = \tilde{\epsilon}^{ijk} \in \{0,\pm 1\}$ ($\tilde{\epsilon}_{123} = +1$) from the covariant spatial Levi-Civita tensor $\varepsilon_{\mu\nu\rho} \equiv n^\sigma \eta_{\sigma\mu\nu\rho}$. With $\eta_{0123} = +\sqrt{-g} = +\alpha\sqrt{\gamma}$ and $\eta^{0123} = -1/(\alpha\sqrt{\gamma})$, the spatial components satisfy
$$
\varepsilon_{ijk} = n^0 \eta_{0ijk} = \sqrt{\gamma}\,\tilde{\epsilon}_{ijk}, \qquad \varepsilon^{ijk} = \frac{1}{\sqrt{\gamma}}\,\tilde{\epsilon}^{ijk}, \qquad n_\rho \eta^{\rho ijk} = (-\alpha)\left(-\frac{\tilde{\epsilon}^{ijk}}{\alpha\sqrt{\gamma}}\right) = +\varepsilon^{ijk}.
$$

---

### 1.2 Unified Diffeomorphism- and $U(1)$-Invariant Action

Consider a multi-species relativistic plasma indexed by species $s$ with electric charge $q_s$ and rest mass $m_s \ge 0$ (seamlessly encompassing charged massive species $m_s > 0$ as well as neutral massless/null radiation $m_s = 0, q_s = 0$). Let $\mathcal{Z}_0$ denote the reference Lagrangian phase-space label manifold carrying a fixed, metric-independent reference measure $d\mu_{0,s}(\zeta)$ encoding the initial phase-space distribution. Each phase-space element $\zeta \in \mathcal{Z}_0$ traces a worldline in the extended cotangent bundle $T^*\mathcal{M}^4$, parameterized by worldline parameter $\lambda \in \mathbb{R}$, spacetime position $X_s^\mu(\lambda;\zeta)$, canonical 4-momentum covector $P_{s,\mu}(\lambda;\zeta)$, and a worldline einbein $e_s(\lambda;\zeta) > 0$.

Let $A = A_\mu(x)\,dx^\mu$ be the electromagnetic $U(1)$ gauge connection 1-form with Faraday curvature 2-form $F = dA$, i.e., $F_{\mu\nu} = \partial_\mu A_\nu - \partial_\nu A_\mu$ (automatically satisfying the homogeneous Bianchi identity $dF = 0 \iff \partial_{[\lambda} F_{\mu\nu]} = 0$). Defining the **gauge-invariant kinetic 4-momentum covector**
$$
p_{s,\mu}(\lambda;\zeta) \equiv P_{s,\mu}(\lambda;\zeta) - q_s A_\mu\!\left(X_s(\lambda;\zeta)\right),
$$
the unified Einstein--Maxwell--Vlasov (EMV) action is
$$
S[g_{\mu\nu}, A_\mu, X_s^\mu, P_{s,\mu}, e_s] = S_{\rm EH}[g] + S_{\rm Max}[g, A] + S_{\rm kinetic}[X, P, e; g, A],
$$
where
$$
\begin{aligned}
S_{\rm EH}[g] &= \frac{1}{16\pi} \int_{\mathcal{M}^4} d^4x\,\sqrt{-g}\,R[g] + S_{\rm GHY}[\partial\mathcal{M}^4], \\
S_{\rm Max}[g, A] &= -\frac{1}{16\pi} \int_{\mathcal{M}^4} d^4x\,\sqrt{-g}\,g^{\mu\rho} g^{\nu\sigma} F_{\mu\nu} F_{\rho\sigma}, \\
S_{\rm kinetic}[X, P, e; g, A] &= \sum_s \int_{\mathcal{Z}_0} d\mu_{0,s}(\zeta) \int d\lambda \left[ P_{s,\mu} \frac{dX_s^\mu}{d\lambda} - \frac{e_s}{2}\left( g^{\mu\nu}(X_s)\,p_{s,\mu} p_{s,\nu} + m_s^2 \right) \right].
\end{aligned}
$$

**Key geometric properties of $S_{\rm kinetic}$:**
1. **Einbein regularity across massive and ultrarelativistic/null limits:** Unlike $-m_s\int\sqrt{-g_{\mu\nu}\dot{X}^\mu\dot{X}^\nu}\,d\lambda$, which degenerates as $m_s \to 0$ (or in ultrarelativistic blue-shifted throats where $\hat{E}_s \gg m_s$), the Hamiltonian einbein form remains analytic for all $m_s \ge 0$.
2. **Metric-free electromagnetic minimal coupling:** When written in terms of the canonical covector $P_{s,\mu}$ and worldline $X_s^\mu$, the metric $g^{\mu\nu}$ enters **solely** through the algebraic contraction $g^{\mu\nu}(X_s) p_{s,\mu} p_{s,\nu}$ and **never** inside the symplectic 1-form $P_{s,\mu}\,dX_s^\mu$ or the $U(1)$ coupling $q_s A_\mu\,dX_s^\mu$.
3. **Exact $U(1)$ gauge invariance:** Under $A_\mu(x) \to A_\mu(x) + \partial_\mu \Lambda(x)$ accompanied by the canonical fiber shift $P_{s,\mu}(\lambda;\zeta) \to P_{s,\mu}(\lambda;\zeta) + q_s \partial_\mu \Lambda(X_s)$, $p_{s,\mu}$ is strictly invariant while $P_{s,\mu}\dot{X}_s^\mu \to P_{s,\mu}\dot{X}_s^\mu + q_s \frac{d}{d\lambda}\Lambda(X_s)$, changing $S_{\rm kinetic}$ only by a boundary term.

---

### 1.3 Complete Euler--Lagrange Variations and Covariant Phase-Space Measure

Varying $S$ independently with respect to $(e_s, P_{s,\mu}, X_s^\mu, A_\mu, g^{\mu\nu})$ yields the complete coupled EMV system:

1. **Mass-shell constraint ($\delta e_s$):**
   $$
   \frac{\delta S_{\rm kinetic}}{\delta e_s} = 0 \implies \mathcal{H}_s(X_s, P_s) \equiv \frac{1}{2}\left(g^{\mu\nu}(X_s)\,p_{s,\mu} p_{s,\nu} + m_s^2\right) = 0 \iff g^{\mu\nu} p_{s,\mu} p_{s,\nu} = -m_s^2.
   $$
2. **Momentum-velocity relation ($\delta P_{s,\mu}$):**
   $$
   \frac{\delta S_{\rm kinetic}}{\delta P_{s,\mu}} = 0 \implies \frac{dX_s^\mu}{d\lambda} = e_s g^{\mu\nu}(X_s) p_{s,\nu} \equiv e_s p_s^\mu.
   $$
   Fixing the affine worldline gauge $e_s = 1$ sets $dX_s^\mu/d\lambda = p_s^\mu$ (for $m_s > 0$, proper time satisfies $d\tau = m_s\,d\lambda$).
3. **Geodesic--Lorentz equation ($\delta X_s^\mu$):**
   $$
   \frac{dP_{s,\mu}}{d\lambda} = -\frac{e_s}{2}(\partial_\mu g^{\alpha\beta}) p_{s,\alpha} p_{s,\beta} + e_s q_s p_s^\nu \partial_\mu A_\nu.
   $$
   Substituting $\frac{dP_{s,\mu}}{d\lambda} = \frac{dp_{s,\mu}}{d\lambda} + q_s \frac{dX_s^\nu}{d\lambda} \partial_\nu A_\mu = \frac{dp_{s,\mu}}{d\lambda} + e_s q_s p_s^\nu \partial_\nu A_\mu$ and $\partial_\mu g^{\alpha\beta} p_\alpha p_\beta = -(\partial_\mu g_{\alpha\beta}) p^\alpha p^\beta$ gives, in affine gauge $e_s = 1$,
   $$
   \frac{dp_{s,\mu}}{d\lambda} = \frac{1}{2}(\partial_\mu g_{\alpha\beta}) p_s^\alpha p_s^\beta + q_s F_{\mu\nu} p_s^\nu \iff p_s^\nu \nabla_\nu p_{s,\mu} = q_s F_{\mu\nu} p_s^\nu.
   $$
   Crucially, for spatial covariant components $\mu = i$, only **spatial** metric derivatives $\partial_i g_{\alpha\beta}$ appear—never time derivatives $\partial_t g_{\alpha\beta}$.

4. **Invariant cotangent fiber measure and Vlasov PDE:**
   On the 4D cotangent fiber $T_x^*\mathcal{M}^4$, a coordinate transformation $x^\mu \to x'^\mu$ transforms covectors via $p_\mu = \frac{\partial x'^\nu}{\partial x^\mu} p'_\nu$, with Jacobian $\det(\partial p_\mu / \partial p'_\nu) = \det(\partial x'/\partial x) \equiv J$, while $\sqrt{-g} = J\sqrt{-g'}$. Hence the 4-momentum volume element is $d^4p_{\rm cov}/\sqrt{-g}$ (dividing by $\sqrt{-g}$ for covectors $p_\mu$, in contrast to multiplying by $\sqrt{-g}$ for contravariant vectors $p^\mu$). Restricting to the future-directed mass shell $\mathcal{P}_x^+ = \{p_\mu : g^{\mu\nu}p_\mu p_\nu = -m_s^2,\; \hat{E}_s \equiv -n^\mu p_\mu > 0\}$, where
   $$
   \hat{E}_s = -\frac{1}{\alpha}(p_0 - \beta^i p_i) = \sqrt{\gamma^{ij} p_i p_j + m_s^2}, \qquad p_0 = \beta^i p_i - \alpha\hat{E}_s, \qquad p^0 = \frac{\hat{E}_s}{\alpha},
   $$
   integrating over $p_0$ yields the scalar Lorentz- and diffeomorphism-invariant mass-shell measure parameterized by covariant spatial momenta $(p_1, p_2, p_3)$:
   $$
   d\Pi_s \equiv \int_{-\infty}^{\infty} 2\Theta(-n^\mu p_\mu)\,\delta\!\left(g^{\alpha\beta}p_\alpha p_\beta + m_s^2\right) \frac{dp_0\,d^3p}{\sqrt{-g}} = \frac{d^3p}{\sqrt{\gamma}\,\hat{E}_s} = \frac{d^3p}{\sqrt{-g}\,p^0}.
   $$
   Notice the exact cancellation $\sqrt{-g}\,d\Pi_s = \frac{dp_1\,dp_2\,dp_3}{p^0}$, free of all $\sqrt{-g}$ and $\sqrt{\gamma}$ factors.

   On 8D extended phase space $T^*\mathcal{M}^4$ in gauge-invariant coordinates $(x^\mu, p_\mu)$, pulling back the canonical 2-form $dx^\mu \wedge dP_\mu = dx^\mu \wedge d(p_\mu + q_s A_\mu)$ gives the closed twisted symplectic 2-form
   $$
   \Omega_F = dx^\mu \wedge dp_\mu + \frac{1}{2} q_s F_{\mu\nu}\,dx^\mu \wedge dx^\nu, \qquad d\Omega_F = \frac{1}{2} q_s\,dF = 0,
   $$
   whose Hamiltonian flow $i_{X_{\mathcal{H}_s}} \Omega_F = d\mathcal{H}_s$ reproduces $(dX_s^\mu/d\lambda, dp_{s,\mu}/d\lambda)$. Reducing to the 6D hypersurface bundle $T^*\Sigma_t$ with coordinate time $t$ and single-particle kinetic Hamiltonian
   $$
   H_{\rm kin}(t, x^i, p_j) \equiv -p_0 = -\beta^i(t,x) p_i + \alpha(t,x)\sqrt{\gamma^{jk}(t,x) p_j p_k + m_s^2},
   $$
   the pulled-back spatial symplectic 2-form is $\omega_B = dx^i \wedge dp_i + \frac{1}{2} q_s F_{ij}\,dx^i \wedge dx^j$. Because any wedge product containing $dx^i \wedge dx^j$ alongside two factors of $dx^k \wedge dp_k$ contains four spatial 1-forms in 3D and vanishes identically, the induced 6D Liouville volume form is **completely independent of both $g_{\mu\nu}$ and $F_{\mu\nu}$**:
   $$
   \frac{1}{3!}\,\omega_B \wedge \omega_B \wedge \omega_B = \frac{1}{3!}(dx^i \wedge dp_i)^{\wedge 3} = dx^1 \wedge dx^2 \wedge dx^3 \wedge dp_1 \wedge dp_2 \wedge dp_3.
   $$
   Correspondingly, the coordinate-time characteristic equations
   $$
   \dot{x}^i \equiv \frac{dx^i}{dt} = \frac{p^i}{p^0} = \frac{\partial H_{\rm kin}}{\partial p_i} = -\beta^i + \alpha \frac{\gamma^{ij} p_j}{\hat{E}_s}, \qquad \dot{p}_i \equiv \frac{dp_i}{dt} = -\frac{\partial H_{\rm kin}}{\partial x^i} + q_s\left(F_{i0} + F_{ij}\dot{x}^j\right)
   $$
   satisfy **exact 6D phase-space incompressibility**:
   $$
   \left.\frac{\partial \dot{x}^i}{\partial x^i}\right|_p + \left.\frac{\partial \dot{p}_i}{\partial p_i}\right|_x = \frac{\partial^2 H_{\rm kin}}{\partial x^i \partial p_i} - \frac{\partial^2 H_{\rm kin}}{\partial p_i \partial x^i} + q_s \underbrace{F_{ij}}_{\text{antisym.}} \underbrace{\frac{\partial^2 H_{\rm kin}}{\partial p_i \partial p_j}}_{\text{sym.}} \equiv 0.
   $$
   Therefore, the scalar Vlasov distribution $f_s(t, x^i, p_j)$ satisfies a PDE that is **simultaneously advective and in strict metric-free conservation form**:
   $$
   \frac{\partial f_s}{\partial t} + \frac{\partial}{\partial x^i}\!\left(\dot{x}^i f_s\right) + \frac{\partial}{\partial p_i}\!\left(\dot{p}_i f_s\right) = 0.
   $$

5. **Maxwell equations ($\delta A_\mu$):**
   Varying $S_{\rm Max} + S_{\rm kinetic}$ with respect to $A_\mu(x)$ holding $(X_s, P_s, e_s, g)$ fixed yields $\delta_A S_{\rm kinetic} = \int d^4x\,\mathcal{J}^\mu(x)\,\delta A_\mu(x)$ and $\delta_A S_{\rm Max} = \frac{1}{4\pi}\int d^4x\,\partial_\nu(\sqrt{-g}F^{\nu\mu})\,\delta A_\mu$, giving the inhomogeneous Maxwell equations
   $$
   \partial_\nu\!\left(\sqrt{-g}\,F^{\mu\nu}\right) = 4\pi \mathcal{J}^\mu \iff \nabla_\nu F^{\mu\nu} = 4\pi J^\mu,
   $$
   where the 4-current vector density $\mathcal{J}^\mu \equiv \sqrt{-g}\,J^\mu$ is
   $$
   \mathcal{J}^\mu(x) = \sqrt{-g}\, \sum_s q_s \int p^\mu f_s(x,p)\,d\Pi_s = \sum_s q_s \int_{\mathbb{R}^3} \frac{p^\mu}{p^0} f_s(t, x^i, p_j)\,d^3p = \left( \sum_s q_s \int f_s\,d^3p,\; \sum_s q_s \int \dot{x}^i f_s\,d^3p \right).
   $$

6. **Einstein field equations ($\delta g^{\mu\nu}$):**
   Varying $g^{\mu\nu}(x)$ while holding the natural geometric covectors $(A_\mu, P_{s,\mu})$ and $(X_s^\mu, e_s)$ fixed (so $p_{s,\mu} = P_{s,\mu} - q_s A_\mu$ is metric-independent!) immediately yields $G_{\mu\nu} = 8\pi T_{\mu\nu}^{\rm tot} \equiv 8\pi (T_{\mu\nu}^{\rm kin} + T_{\mu\nu}^{\rm Max})$, with
   $$
   T_{\mu\nu}^{\rm kin} = -\frac{2}{\sqrt{-g}}\frac{\delta S_{\rm kinetic}}{\delta g^{\mu\nu}} = \sum_s \int p_\mu p_\nu f_s\,d\Pi_s = \frac{1}{\sqrt{-g}} \sum_s \int \frac{p_\mu p_\nu}{p^0} f_s\,d^3p,
   $$
   $$
   T_{\mu\nu}^{\rm Max} = -\frac{2}{\sqrt{-g}}\frac{\delta S_{\rm Max}}{\delta g^{\mu\nu}} = \frac{1}{4\pi}\left(F_{\mu\sigma} F_\nu{}^\sigma - \frac{1}{4} g_{\mu\nu} F_{\alpha\beta} F^{\alpha\beta}\right).
   $$

---

### 1.4 $3+1$ Decomposition of Maxwell and ADM Source Equations

Define the Eulerian normal electric and magnetic spatial vectors ($n_\mu E^\mu = n_\mu B^\mu = 0$):
$$
E_\mu \equiv F_{\mu\nu} n^\nu, \qquad B^\mu \equiv \frac{1}{2} n_\rho \eta^{\rho\mu\nu\sigma} F_{\nu\sigma} \implies F_{ij} = \varepsilon_{ijk} B^k, \qquad F_{\mu\nu} = n_\mu E_\nu - n_\nu E_\mu + \eta_{\mu\nu\rho\sigma} n^\rho B^\sigma.
$$
Introduce the **densitized electric and magnetic flux vector densities** (spatial twisted/primal 2-forms)
$$
\mathcal{E}^i \equiv \sqrt{\gamma}\,E^i, \qquad \mathcal{B}^i \equiv \sqrt{\gamma}\,B^i = \frac{1}{2}\tilde{\epsilon}^{ijk} F_{jk}.
$$
Contracting $F_{i\mu}$ with $(\partial_t)^\mu = \alpha n^\mu + \beta^\mu$ gives $F_{i0} = \alpha E_i + \varepsilon_{ijk}\beta^j B^k$, while raising indices on $F_{\mu\nu}$ gives $\sqrt{-g} F^{0i} = \mathcal{E}^i$ and $\sqrt{-g} F^{ij} = \tilde{\epsilon}^{ijk} H_k$. Consequently, the **exact $3+1$ curved-spacetime Maxwell system** takes the metric-free exterior-calculus conservation form
$$
\begin{aligned}
\partial_t \mathcal{B}^i + \tilde{\epsilon}^{ijk} \partial_j \mathfrak{E}_k &= 0, \qquad & \partial_i \mathcal{B}^i &= 0 \iff D_i B^i = 0, \\
\partial_t \mathcal{E}^i - \tilde{\epsilon}^{ijk} \partial_j H_k &= -4\pi \mathcal{J}^i, \qquad & \partial_i \mathcal{E}^i &= 4\pi \mathcal{J}^0 \iff D_i E^i = 4\pi \rho_q,
\end{aligned}
$$
closed by the curved-space constitutive (Hodge-star + shift) relations
$$
\mathfrak{E}_k \equiv F_{k0} = \frac{\alpha}{\sqrt{\gamma}}\gamma_{kl}\mathcal{E}^l + \tilde{\epsilon}_{klm}\beta^l \mathcal{B}^m, \qquad H_k = \frac{\alpha}{\sqrt{\gamma}}\gamma_{kl}\mathcal{B}^l - \tilde{\epsilon}_{klm}\beta^l \mathcal{E}^m,
$$
which exhibit manifest electric--magnetic duality $(\mathcal{E}^i, \mathfrak{E}_k) \mapsto (\mathcal{B}^i, H_k)$, $(\mathcal{B}^i, H_k) \mapsto (-\mathcal{E}^i, -\mathfrak{E}_k)$ in vacuum. Here the Eulerian normal charge density $\rho_q \equiv -n_\mu J^\mu = \alpha J^0$ and spatial current $j^i \equiv \gamma^i{}_\mu J^\mu = J^i + \beta^i J^0$ obey the exact metric-free density relations
$$
\tilde{\rho}_q \equiv \sqrt{\gamma}\,\rho_q = \mathcal{J}^0, \qquad \sqrt{\gamma}\left(\alpha j^i - \beta^i \rho_q\right) = \mathcal{J}^i.
$$

Similarly, the $3+1$ ADM projections of $T_{\mu\nu}^{\rm tot}$ sourcing the Hamiltonian constraint, momentum constraint, and $\partial_t K_{ij}$ evolution are $\rho_{\rm tot} = n_\mu n_\nu T^{\mu\nu}_{\rm tot}$, $S_i^{\rm tot} = -\gamma_{i\mu} n_\nu T^{\mu\nu}_{\rm tot}$, and $S_{ij}^{\rm tot} = \gamma_{i\mu}\gamma_{j\nu} T^{\mu\nu}_{\rm tot}$:
$$
\begin{aligned}
\rho_{\rm tot} &= \frac{1}{\sqrt{\gamma}}\sum_s \int \hat{E}_s f_s\,d^3p + \frac{1}{8\pi\gamma}\gamma_{ij}\left(\mathcal{E}^i \mathcal{E}^j + \mathcal{B}^i \mathcal{B}^j\right), \\
\tilde{S}_i^{\rm tot} \equiv \sqrt{\gamma}\,S_i^{\rm tot} &= \underbrace{\sum_s \int p_i f_s\,d^3p}_{\tilde{S}_i^{\rm kin}} + \underbrace{\frac{1}{4\pi}\tilde{\epsilon}_{ijk}\mathcal{E}^j \mathcal{B}^k}_{\tilde{S}_i^{\rm Max}}, \\
S_{ij}^{\rm tot} &= \frac{1}{\sqrt{\gamma}}\sum_s \int \frac{p_i p_j}{\hat{E}_s} f_s\,d^3p + \frac{1}{4\pi}\left[\frac{1}{2}\gamma_{ij}(E^2 + B^2) - E_i E_j - B_i B_j\right].
\end{aligned}
$$
Notably, the total canonical spatial momentum density 1-form density $\tilde{S}_i^{\rm tot} = \sqrt{-g}\,T_i{}^0$ is **completely independent of $(\alpha, \beta^i, \gamma_{ij})$**, reflecting its geometric status as the generator of spatial diffeomorphisms on $\Sigma_t$.

---

## 2. Simultaneous Diffeomorphism and $U(1)$ Gauge Consistency

### 2.1 Noether's Second Theorem and the Gauss-Law Momentum Anomaly

The matter-plus-electromagnetic action $S_{\rm mat+Max} \equiv S_{\rm Max}[g, A] + S_{\rm kinetic}[X, P, e; g, A]$ is invariant under the semidirect product group $\mathrm{Diff}(\mathcal{M}^4) \ltimes C^\infty(\mathcal{M}^4, U(1))$. Under an infinitesimal diffeomorphism generated by a compactly supported vector field $\xi^\mu(x)$,
$$
\delta_\xi g^{\mu\nu} = -(\nabla^\mu \xi^\nu + \nabla^\nu \xi^\mu), \qquad \delta_\xi A_\mu = \mathcal{L}_\xi A_\mu = \xi^\nu F_{\nu\mu} + \partial_\mu(\xi^\nu A_\nu),
$$
while $(X_s^\mu, P_{s,\mu})$ undergoes the canonical point-transformation lift $\delta_\xi X_s^\mu = -\xi^\mu(X_s)$, $\delta_\xi P_{s,\mu} = P_{s,\nu}\partial_\mu \xi^\nu(X_s)$, $\delta_\xi e_s = 0$. Notice that $\mathcal{L}_\xi A_\mu$ splits naturally into a gauge-covariant interior contraction $\xi^\nu F_{\nu\mu}$ plus an infinitesimal $U(1)$ gauge transformation with parameter $\Lambda_\xi = \xi^\nu A_\nu$.

Setting $\delta_\xi S_{\rm mat+Max} \equiv 0$ and integrating by parts yields the **exact off-shell Noether identity**:
$$
\sqrt{-g}\,\nabla_\mu T^{\mu\nu}_{\rm tot} = F^\nu{}_\mu \frac{\delta S_{\rm mat+Max}}{\delta A_\mu} - A^\nu \partial_\mu\!\left(\frac{\delta S_{\rm mat+Max}}{\delta A_\mu}\right) + \mathcal{R}_{\rm Vlasov}^\nu,
$$
where $\frac{\delta S_{\rm mat+Max}}{\delta A_\mu} = \frac{\sqrt{-g}}{4\pi}(\nabla_\alpha F^{\alpha\mu} + 4\pi J^\mu)$ and $\partial_\mu(\frac{\delta S_{\rm mat+Max}}{\delta A_\mu}) = \partial_\mu \mathcal{J}^\mu = \sqrt{-g}\,\nabla_\mu J^\mu$ (since $\partial_\mu \partial_\alpha(\sqrt{-g}F^{\alpha\mu}) \equiv 0$ by antisymmetry). When the Vlasov trajectories $(X_s, P_s, e_s)$ are on-shell ($\mathcal{R}_{\rm Vlasov}^\nu = 0$, which automatically implies $\nabla_\mu J^\mu = 0$), the two sectors transfer four-momentum via the Lorentz force density:
$$
\nabla_\mu T^{\mu\nu}_{\rm kin} = +F^\nu{}_\rho J^\rho, \qquad \nabla_\mu T^{\mu\nu}_{\rm Max} = -\frac{1}{4\pi} F^\nu{}_\rho \nabla_\alpha F^{\rho\alpha} = -F^\nu{}_\rho J^\rho \implies \nabla_\mu T^{\mu\nu}_{\rm tot} \equiv 0.
$$

To expose what happens **discretely** when Maxwell constraints suffer numerical error, evaluate $\partial_t \tilde{S}_i^{\rm tot} = \partial_t(\tilde{S}_i^{\rm kin} + \tilde{S}_i^{\rm Max})$ directly from the $3+1$ Vlasov and Maxwell evolution equations without assuming the spatial constraints $\partial_j \mathcal{E}^j = 4\pi \mathcal{J}^0$ or $\partial_k \mathcal{B}^k = 0$:
$$
\partial_t \tilde{S}_i^{\rm tot} + \partial_j \tilde{\Pi}_i{}^j = \sqrt{\gamma}\left(-\rho_{\rm tot}\partial_i\alpha + S_j^{\rm tot}\partial_i\beta^j + \frac{1}{2}\alpha S^{jk}_{\rm tot}\partial_i\gamma_{jk}\right) + \underbrace{\mathfrak{E}_i \left(\mathcal{J}^0 - \frac{1}{4\pi}\partial_j \mathcal{E}^j\right)}_{\mathcal{A}_i^{\rm Gauss}} - \underbrace{\frac{1}{4\pi} H_i \left(\partial_k \mathcal{B}^k\right)}_{\mathcal{A}_i^{\rm divB}},
$$
where $\tilde{\Pi}_i{}^j \equiv \sqrt{\gamma}(\alpha S_i{}^j{}_{\rm tot} - \beta^j S_i^{\rm tot})$ is the total canonical momentum flux density and $\frac{1}{2}\sqrt{-g}\,T^{\alpha\beta}_{\rm tot}\partial_i g_{\alpha\beta} = \sqrt{\gamma}(-\rho_{\rm tot}\partial_i\alpha + S_j^{\rm tot}\partial_i\beta^j + \frac{1}{2}\alpha S^{jk}_{\rm tot}\partial_i\gamma_{jk})$. This exact identity demonstrates a critical coupling mechanism for Pillar 3: **any discrete violation of curved-space Gauss's law $\Delta \mathcal{C}_E \equiv \partial_j \mathcal{E}^j - 4\pi \mathcal{J}^0 \ne 0$ injects a spurious non-conservative force $-\frac{1}{4\pi}\mathfrak{E}_i \Delta\mathcal{C}_E$ directly into $\nabla_\mu T^{\mu\nu}_{\rm tot} \ne 0$**, corrupting the ADM momentum constraint $D_j(K^j{}_i - \delta^j_i K) = 8\pi S_i^{\rm tot}$. Near extremal collapse ($|Q|/M \to 1$), where physical gravitational attraction $-\rho_{\rm tot}\partial_i \alpha$ and electrostatic repulsion $\mathfrak{E}_i \mathcal{J}^0$ cancel to $\mathcal{O}(1 - Q^2/M^2) \ll 1$, an uncompensated Gauss-law error produces an $\mathcal{O}(1)$ relative error in the net collapse force, artificially shifting or destroying the critical threshold.

---

### 2.2 Metric-Independent Curved-Space Poisson Bracket (GR-GEMPIC Structure)

A remarkable structural property emerges when we cast the $3+1$ Vlasov--Maxwell subsystem on $(\Sigma_t, \alpha, \beta^i, \gamma_{ij})$ in Hamiltonian form using the state variables $\mathcal{U} = (f_s(x,p), \mathcal{E}^i(x), \mathcal{B}^i(x))$. Define the curved-spacetime matter-plus-EM Hamiltonian functional
$$
H_{\rm VM}[f_s, \mathcal{E}, \mathcal{B}; \alpha, \beta, \gamma] = \sum_s \int d^3x\,d^3p \left(\alpha\sqrt{\gamma^{jk}p_j p_k + m_s^2} - \beta^i p_i\right) f_s + \int d^3x \left[\frac{\alpha}{8\pi\sqrt{\gamma}}\gamma_{ij}\left(\mathcal{E}^i\mathcal{E}^j + \mathcal{B}^i\mathcal{B}^j\right) - \frac{1}{4\pi}\tilde{\epsilon}_{ijk}\beta^i \mathcal{E}^j \mathcal{B}^k\right],
$$
which equals $\int_{\Sigma_t} d^3x\,\sqrt{\gamma}(\alpha\rho_{\rm tot} - \beta^i S_i^{\rm tot})$. Its variational derivatives reproduce the exact curved-space constitutive fields:
$$
\frac{\delta H_{\rm VM}}{\delta f_s} = H_{\rm kin}, \qquad 4\pi \frac{\delta H_{\rm VM}}{\delta \mathcal{E}^k} = \frac{\alpha}{\sqrt{\gamma}}\gamma_{kl}\mathcal{E}^l + \tilde{\epsilon}_{klm}\beta^l \mathcal{B}^m = \mathfrak{E}_k, \qquad 4\pi \frac{\delta H_{\rm VM}}{\delta \mathcal{B}^k} = \frac{\alpha}{\sqrt{\gamma}}\gamma_{kl}\mathcal{B}^l - \tilde{\epsilon}_{klm}\beta^l \mathcal{E}^m = H_k.
$$
Paired with $H_{\rm VM}$, the **curved-spacetime Vlasov--Maxwell non-canonical Poisson bracket** is
$$
\begin{aligned}
\{\mathcal{F}, \mathcal{G}\}_{\rm GR-VM} &= \sum_s \int d^3x\,d^3p\, f_s \left[ \left\{\frac{\delta \mathcal{F}}{\delta f_s}, \frac{\delta \mathcal{G}}{\delta f_s}\right\}_{xp} + q_s \tilde{\epsilon}_{ijk}\mathcal{B}^k \frac{\partial}{\partial p_i}\!\left(\frac{\delta \mathcal{F}}{\delta f_s}\right) \frac{\partial}{\partial p_j}\!\left(\frac{\delta \mathcal{G}}{\delta f_s}\right) \right] \\
&\quad + 4\pi \sum_s q_s \int d^3x\,d^3p\, f_s \left[ \frac{\partial}{\partial p_i}\!\left(\frac{\delta \mathcal{F}}{\delta f_s}\right) \frac{\delta \mathcal{G}}{\delta \mathcal{E}^i} - \frac{\partial}{\partial p_i}\!\left(\frac{\delta \mathcal{G}}{\delta f_s}\right) \frac{\delta \mathcal{F}}{\delta \mathcal{E}^i} \right] \\
&\quad + 4\pi \int d^3x \left[ \frac{\delta \mathcal{F}}{\delta \mathcal{E}^i} \tilde{\epsilon}^{ijk}\partial_j\!\left(\frac{\delta \mathcal{G}}{\delta \mathcal{B}^k}\right) - \frac{\delta \mathcal{G}}{\delta \mathcal{E}^i} \tilde{\epsilon}^{ijk}\partial_j\!\left(\frac{\delta \mathcal{F}}{\delta \mathcal{B}^k}\right) \right].
\end{aligned}
$$
**Theorem (Metric-Independence of the Curved-Space EMV Bracket & Casimirs):**
1. $\{\mathcal{F}, \mathcal{G}\}_{\rm GR-VM}$ contains **zero dependence on $(\alpha, \beta^i, \gamma_{ij})$**; all $3+1$ gravitational geometry is isolated strictly inside $H_{\rm VM}$.
2. Skew-symmetry and the Jacobi identity hold identically on the magnetic-monopole-free submanifold $\partial_k \mathcal{B}^k = 0$, even when $(\alpha(t,x), \beta^i(t,x), \gamma_{ij}(t,x))$ evolves dynamically under Einstein's equations.
3. $\partial_t \mathcal{F} = \{\mathcal{F}, H_{\rm VM}\}_{\rm GR-VM}$ (plus explicit metric time-dependence via $H_{\rm VM}$) generates the exact curved-space $3+1$ Vlasov--Maxwell system.
4. For every test function $\Lambda(x)$, the curved-space Gauss functional
   $$
   \mathcal{C}_{\rm Gauss}[\Lambda] \equiv \int d^3x\,\Lambda(x)\left(\frac{1}{4\pi}\partial_i \mathcal{E}^i - \sum_s q_s \int f_s\,d^3p\right) = \int d^3x\,\sqrt{\gamma}\,\Lambda(x)\left(\frac{1}{4\pi} D_i E^i - \rho_q\right)
   $$
   satisfies $\{\mathcal{C}_{\rm Gauss}[\Lambda], \mathcal{G}\}_{\rm GR-VM} \equiv 0$ for **every** functional $\mathcal{G}$, making curved-space Gauss's law $D_i E^i = 4\pi \rho_q$ (as well as $D_i B^i = 0$ and phase-space Casimirs $\int \Phi(f_s)\,d^3x\,d^3p$) an **exact metric-independent Casimir invariant**.

---

### 2.3 Discrete Exterior Calculus (DEC / FEEC) on Curved Adaptive Meshes

To preserve these Casimirs to machine precision on dynamically curved, adaptive $3+1$ meshes, we discretize the spatial de Rham complex $(V^0 \xrightarrow{d_0} V^1 \xrightarrow{d_1} V^2 \xrightarrow{d_2} V^3)$ and its twisted dual $(\tilde{V}^0 \xleftarrow{\tilde{d}_2} \tilde{V}^1 \xleftarrow{\tilde{d}_1} \tilde{V}^2 \xleftarrow{\tilde{d}_0} \tilde{V}^3)$ using compatible Whitney / Finite-Element Exterior Calculus (FEEC) cochains:

- **Primal cochains:** Scalar gauge potential $\Phi_I$ on primal 0-vertices $V^0$; coordinate electric 1-form integrals $\mathfrak{E}_e = \int_e \mathfrak{E}_i\,dx^i$ (and $A_e$) on primal 1-edges $V^1$; magnetic flux $\mathcal{B}_f = \int_f \frac{1}{2} F_{jk}\,dx^j \wedge dx^k$ on primal 2-faces $V^2$.
- **Twisted dual cochains:** Integrated charge $Q_I = \int_{V^*_I} \mathcal{J}^0\,d^3x$ on dual 3-volumes $\tilde{V}^3$ (dual to primal vertices $I$); integrated electric displacement flux $\mathcal{E}_{f^*} = \int_{f^*} \frac{1}{2}\tilde{\epsilon}_{ijk}\mathcal{E}^i\,dx^j \wedge dx^k$ and integrated current $\mathcal{J}_{f^*}$ on dual 2-faces $\tilde{V}^2$ (dual to primal edges $e$); magnetizing 1-form integrals $H_{e^*}$ on dual 1-edges $\tilde{V}^1$ (dual to primal faces $f$).

Because the discrete coboundary matrices $d_0, d_1, d_2$ and $\tilde{d}_1 = d_1^T, \tilde{d}_2 = -d_0^T$ consist solely of topological incidence integers $\{0, \pm 1\}$, they satisfy $d_2 d_1 \equiv 0$ and $\tilde{d}_2 \tilde{d}_1 \equiv 0$ **independently of coordinate curvature and mesh motion**. The curved $3+1$ metric $(\alpha, \beta^i, \gamma_{ij})$ enters solely through the discrete constitutive mass/Hodge operators mapping $(\mathcal{E}, \mathcal{B}) \mapsto (\mathfrak{E}, H)$.

#### Exact Whitney Cochain Current Deposition and AMR Coarse--Fine Refluxing

Let $\{\lambda_I(x)\}$ be the nodal 0-form partition of unity ($\sum_I \lambda_I(x) \equiv 1$, $\lambda_I \ge 0$) and $\{w_e^{(1)}(x)\}$ the compatible 1-form edge basis satisfying the exact cochain identity
$$
\nabla \lambda_I(x) = -\sum_{e} (\tilde{d}_2)_{I,e}\, w_e^{(1)}(x).
$$
For macro-particles (or Vlasov characteristic markers) with charge $q_p$ moving along continuous piecewise-smooth trajectories $X_p(t)$ from $X_p^n$ to $X_p^{n+1}$, define the dual-cell charge at $t^n$ and the time-averaged dual-face current over $[t^n, t^{n+1}]$ by
$$
Q_I^n \equiv \sum_p q_p \lambda_I\!\left(X_p^n\right), \qquad \overline{\mathcal{J}}_e^{n+1/2} \equiv \frac{1}{\Delta t} \sum_p q_p \int_{t^n}^{t^{n+1}} \frac{dX_p^i(t)}{dt}\,\big(w_e^{(1)}(X_p(t))\big)_i\,dt.
$$
By the Fundamental Theorem of Line Integrals along each segment $X_p(t)$,
$$
Q_I^{n+1} - Q_I^n = \sum_p q_p \int_{t^n}^{t^{n+1}} \frac{dX_p^i}{dt}\,\partial_i \lambda_I(X_p(t))\,dt = -\Delta t \sum_e (\tilde{d}_2)_{I,e}\,\overline{\mathcal{J}}_e^{n+1/2} \iff \frac{Q_I^{n+1} - Q_I^n}{\Delta t} + (\tilde{d}_2 \overline{\mathcal{J}}^{n+1/2})_I \equiv 0.
$$
On hexahedral 3D cells where $\lambda_I$ is trilinear, $(w_e^{(1)})_d$ is bilinear in the two transverse coordinates; splitting each straight trajectory $X_p(s) = X_p^n + s(X_p^{n+1} - X_p^n)$ at cell-face intersections $0 = s_0 < s_1 < \dots < s_m = 1$ renders the integrand quadratic in $s$ on every sub-segment, so the Villasenor--Buneman / Simpson rule $\bar{A}\bar{B} + \frac{1}{12}\Delta A \Delta B$ evaluates the line integral **with zero quadrature error**. Advancing $\mathcal{E}^{n+1} = \mathcal{E}^n + \Delta t(\tilde{d}_1 H^{n+1/2} - 4\pi \overline{\mathcal{J}}^{n+1/2})$ and $\mathcal{B}^{n+1/2} = \mathcal{B}^{n-1/2} - \Delta t\,d_1 \mathfrak{E}^n$ then preserves
$$
(\tilde{d}_2 \mathcal{E}^{n+1})_I - 4\pi Q_I^{n+1} = (\tilde{d}_2 \mathcal{E}^n)_I - 4\pi Q_I^n = 0, \qquad (d_2 \mathcal{B}^{n+1/2})_c = (d_2 \mathcal{B}^{n-1/2})_c = 0
$$
identically to floating-point roundoff ($\sim 10^{-15}$) on arbitrary dynamical curved spacetimes.

**Adaptive Mesh Refinement (AMR) Interfaces:** Across a coarse--fine refinement interface, hanging fine vertices/edges are constrained to the conforming FEEC subspace via the prolongation operator $\mathcal{P}_{\rm AMR}$ ($\lambda^{\rm AMR} = \mathcal{P}_{\rm AMR}^T \lambda^{\rm fine}$, preserving $\sum_I \lambda_I^{\rm AMR}(x) \equiv 1$ everywhere across the coarse--fine jump). Restricting fine dual charges and dual-face currents/curl fluxes via the exact transpose $\mathcal{R}_{\rm AMR} = \mathcal{P}_{\rm AMR}^T$ (equivalent to Berger--Colella dual-face flux refluxing) preserves $d^{\rm AMR} = \mathcal{P}_{\rm AMR}^{-1} d \mathcal{P}_{\rm AMR}$ and $\tilde{d}_2^{\rm AMR} = -(d_0^{\rm AMR})^T$, guaranteeing machine-precision charge continuity and Gauss's law as relativistic particles cross coarse--fine boundaries.

---

### 2.4 Finite-Size Macro-Particles, Covariant Regularization, Constraint Damping, and Temporal Reciprocity

1. **Finite-width macro-particles vs. pointwise diffeomorphism covariance:**
   If a single point worldline $X_p^i(t)$ is smeared rigidly in spatial coordinates via $W(x^i - X_p^i(t))$, the $U(1)$ current $\mathcal{J}^0 = \sum_p q_p W(x - X_p)$, $\mathcal{J}^i = \sum_p q_p \dot{X}_p^i W(x - X_p)$ **still satisfies $\partial_t \mathcal{J}^0 + \partial_i \mathcal{J}^i \equiv 0$ identically** on uniform charts (or via multi-ray cloud quadrature on AMR FEEC spaces) because $U(1)$ charge conservation is topological. However, under a spatially inhomogeneous diffeomorphism $\xi^i(x)$, $\delta_\xi W(x - X_p) = -[\xi^i(x) - \xi^i(X_p)]\partial_i W = \mathcal{O}(\sigma \partial_j \xi^i) \ne 0$: forcing a cloud of finite width $\sigma$ to move rigidly with a single momentum $p_{p,i}$ omits tidal shear stresses across $\sigma$, introducing an $\mathcal{O}(\sigma^2 \nabla\nabla g)$ defect in pointwise $\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$ while preserving exact global momentum on translation-invariant backgrounds. In EMV, exact pointwise diffeomorphism conservation is recovered cleanly by **FEEC Galerkin field projection**—evaluating the smooth finite-element fields $(g_h(X_p), A_h(X_p))$ locally at deformable Vlasov phase-space markers $(X_p, P_p)$ whose cloud deforms self-consistently under local geodesic + Lorentz shear, with $\sigma \sim \Delta x \to 0$ (or continuous Eulerian/semi-Lagrangian $f_s(t,x,p)$). Because $\gamma_{ij,h}(X_p)$ is strictly positive-definite and basis weights $\Lambda_I(x) \ge 0$ are non-negative, every marker satisfies $g_{\mu\nu,h}\dot{X}_p^\mu \dot{X}_p^\nu \le 0$ and the deposited $T^{\mu\nu}_I$ satisfies the Dominant Energy Condition without superluminal tails.

2. **Covariant Maxwell--Z4c hyperbolic divergence cleaning (collocated grids):**
   When EMV is coupled to collocated finite-difference or discontinuous-Galerkin BSSN/Z4c Einstein solvers instead of staggered DEC grids, numerical truncation errors in $\mathcal{C}_E \equiv D_i E^i - 4\pi\rho_q$ and $\mathcal{C}_B \equiv D_i B^i$ are damped and advected off the grid at characteristic speed $c_h \sim 1$ via the covariant augmented Maxwell equations $\nabla_\mu(F^{\mu\nu} + g^{\mu\nu}\Psi) = -4\pi J^\nu - \kappa_E n^\nu \Psi$ and $\nabla_\mu(\star F^{\mu\nu} + g^{\mu\nu}\Phi) = -\kappa_B n^\nu \Phi$. In $3+1$ densitized form,
   $$
   \begin{aligned}
   \partial_t \mathcal{E}^i - \mathcal{L}_\beta \mathcal{E}^i &= \tilde{\epsilon}^{ijk}\partial_j(\alpha B_k) - \alpha\sqrt{\gamma}\gamma^{ij}\partial_j \Psi - 4\pi\alpha\sqrt{\gamma} j^i, \\
   \partial_t \Psi - \beta^i \partial_i \Psi &= -\alpha \left(\frac{1}{\sqrt{\gamma}}\partial_i \mathcal{E}^i - 4\pi\rho_q\right) - \alpha \kappa_E \Psi,
   \end{aligned}
   $$
   (equivalently $\partial_t \mathcal{E}^i - \beta^i \partial_j \mathcal{E}^j = \tilde{\epsilon}^{ijk}\partial_j H_k - \alpha\sqrt{\gamma}\gamma^{ij}\partial_j \Psi - 4\pi\alpha\sqrt{\gamma} j^i$, and analogously for $(\mathcal{B}^i, \Phi)$), driving constraint violations to decay exponentially as $e^{-\frac{1}{2}\alpha\kappa_E t}$ along normal congruences.

3. **Discrete temporal reciprocity:**
   In explicit Runge--Kutta (RK4) coupling of Einstein + Maxwell + Vlasov, spatial variational adjointness ($\mathcal{I} = \mathcal{D}^*$) guarantees exact spatial momentum reciprocity at every stage, while energy and Einstein constraint drift scale at $\mathcal{O}(\Delta t^4)$. On stationary or slowly varying backgrounds, **Hamiltonian splitting** $H_{\rm VM} = H_f + H_{\mathcal{E}} + H_{\mathcal{B}}$ (or midpoint **discrete-gradient Crank--Nicolson** time integration, which evaluates $\overline{\mathfrak{E}}^{n+1/2} = \frac{1}{2}(\mathfrak{E}^n + \mathfrak{E}^{n+1})$ along exact midpoint particle currents) preserves discrete Gauss's law at every sub-step and eliminates secular energy drift over long metastable critical-collapse holding times.

---

## 3. Near-Extremal Critical Collapse ($|Q|/M \to 1$): Gauge, Slicing, and Phase-Space Regularization

### 3.1 Extremal Throat Geometry and the $1+\log$ Trumpet Degeneracy Theorem

Outside a spherically symmetric charged matter configuration of ADM mass $M$ and total charge $Q$ ($|Q| \le M$), the electrovacuum exterior is uniquely Reissner--Nordström (RN),
$$
ds^2 = -f_{\rm RN}(R)\,dT^2 + f_{\rm RN}(R)^{-1}\,dR^2 + R^2\,d\Omega^2, \qquad f_{\rm RN}(R) = 1 - \frac{2M}{R} + \frac{Q^2}{R^2} = \frac{(R - R_+)(R - R_-)}{R^2},
$$
with horizons $R_\pm = M(1 \pm \epsilon_{\rm ext})$, extremality parameter $\epsilon_{\rm ext} \equiv \sqrt{1 - Q^2/M^2}$, and outer surface gravity $\kappa_+ = \frac{\epsilon_{\rm ext}}{M(1 + \epsilon_{\rm ext})^2}$. As $|Q|/M \to 1^-$ ($\epsilon_{\rm ext} \to 0^+$):
- $\kappa_+ \to 0$ (degenerate zero-temperature horizon $R_+ = R_- = M$),
- Proper spatial throat length on static slices diverges logarithmically, $\ell(R) = \int dR/\sqrt{f_{\rm RN}(R)} \sim M \ln[(R - M)/(M\epsilon_{\rm ext})] \to \infty$, forming an asymptotic $\mathrm{AdS}_2 \times S^2$ Bertotti--Robinson cylinder of areal radius $R \approx M$,
- Polar-areal radial metric $a(R) = f_{\rm RN}(R)^{-1/2} \sim M/(R - M) \to \infty$ blows up while $\alpha_{\rm PA}(R) \sim (R - M)/M \to 0$.

Even standard dynamical puncture gauges develop a severe pathology at $|Q|/M \to 1$, which we prove analytically:

**Theorem (Degeneracy of Stationary Bona--Massó $1+\log$ Trumpets at $|Q| \to M$):**
*Consider stationary spherical $1+\log$ slicing ($\beta^R \partial_R \alpha = 2\alpha K$) on Reissner--Nordström spacetime. Every stationary slice satisfies the exact closed-form first integral*
$$
R^4\left[\alpha(R)^2 - f_{\rm RN}(R)\right] = C^2 e^{\alpha(R)},
$$
*where $\beta^R = \alpha\sqrt{\alpha^2 - f_{\rm RN}(R)}$ and $K = \frac{1}{R^2}\partial_R(R^2\sqrt{\alpha^2 - f_{\rm RN}(R)})$. A smooth horizon-penetrating trumpet slice passes through a critical point $(R_c, \alpha_c)$ obeying $\alpha_c = \frac{1}{8} R_c f'_{\rm RN}(R_c)$ and $f_{\rm RN}(R_c) = \alpha_c^2 - 2\alpha_c \le 0$. As $\epsilon_{\rm ext} = \sqrt{1 - Q^2/M^2} \to 0^+$, the critical parameters vanish according to the exact asymptotic laws*
$$
\frac{R_c}{M} = 1 + 2\epsilon_{\rm ext}^2 + \mathcal{O}(\epsilon_{\rm ext}^4), \qquad \alpha_c = \frac{1}{2}\epsilon_{\rm ext}^2 + \mathcal{O}(\epsilon_{\rm ext}^4) \to 0, \qquad \frac{C}{M^2} = \epsilon_{\rm ext} + \mathcal{O}(\epsilon_{\rm ext}^3) \to 0.
$$
*Proof:* Defining $W(R) \equiv R^2\sqrt{\alpha^2 - f_{\rm RN}(R)}$, stationary $1+\log$ slicing reads $\frac{W}{R^2}\frac{d\alpha}{dR} = \frac{2}{R^2}\frac{dW}{dR} \implies \frac{1}{2}\,d\alpha = d\ln W$, integrating immediately to $W(R) = C e^{\alpha/2}$. Vanishing of both partial derivatives of $\Phi(R,\alpha) \equiv \alpha^2 - f_{\rm RN}(R) - C^2 R^{-4} e^\alpha = 0$ yields $C^2 R_c^{-4} e^{\alpha_c} = 2\alpha_c$, $f_{\rm RN}(R_c) = \alpha_c^2 - 2\alpha_c$, and $\alpha_c = \frac{1}{8} R_c f'_{\rm RN}(R_c)$. At $|Q| = M$, $f_{\rm RN}(R) = (1 - M/R)^2 \ge 0$ everywhere while $\alpha_c^2 - 2\alpha_c \le 0$ for $\alpha_c \in [0,2]$, forcing $\alpha_c = 0$, $R_c = M$, and $C = 0$. Expanding $R_c = M(1 + c_1 \epsilon_{\rm ext}^2)$ gives $f'_{\rm RN}(R_c) \simeq \frac{2 c_1}{M}\epsilon_{\rm ext}^2 \implies \alpha_c \simeq \frac{c_1}{4}\epsilon_{\rm ext}^2$, and matching $f_{\rm RN}(R_c) \simeq -\epsilon_{\rm ext}^2 = -2\alpha_c = -\frac{c_1}{2}\epsilon_{\rm ext}^2$ yields $c_1 = 2$, $\alpha_c \simeq \frac{1}{2}\epsilon_{\rm ext}^2$, and $C \simeq M^2\sqrt{2\alpha_c} = M^2\epsilon_{\rm ext}$. $\square$

Thus, standard $1+\log$ trumpets lose extrinsic curvature ($K \propto \epsilon_{\rm ext} \to 0$) and collapse back onto the static non-penetrating slice $\alpha = |1 - M/R|$ as $|Q|/M \to 1$. Furthermore, on **any** slice (even horizon-penetrating Kerr--Schild or Painlevé--Gullstrand!), the Misner--Sharp identity
$$
g^{\mu\nu}(\partial_\mu R)(\partial_\nu R) = -\frac{R^2}{4}\Theta_{\rm out}\Theta_{\rm in} = 1 - \frac{2 m_{\rm MS}}{R}
$$
evaluates in extremal RN ($m_{\rm MS}(R) = M - \frac{M^2}{2R}$) to $(1 - M/R)^2 \ge 0$. Consequently, the outgoing null expansion $\Theta_{\rm out}(R)$ develops a **tangential double root** $\Theta_{\rm out}(R) \propto (R - M)^2 \ge 0$ at $R = M$ without ever changing sign ($\Theta_{\rm out} < 0$ trapped surfaces do not exist for strictly extremal RN!), causing standard root-bracketing apparent-horizon finders to miss extremal horizon formation.

---

### 3.2 Three Regularization Strategies for Near-Extremal Throats

#### Strategy 1: Horizon-Penetrating Generalized Painlevé--Gullstrand (GPG) & Extremal-Safe Regularized Shift Gauge

In spherical ADM coordinates with areal radius $r$, $ds^2 = -\alpha^2 dt^2 + a^2(dr + \beta^r dt)^2 + r^2 d\Omega^2$, defining the physical shift-to-lapse velocity $v_{\rm shift} \equiv a\beta^r/\alpha$ and compactness $\mu(t,r) \equiv 2 m_{\rm MS}(t,r)/r$ yields the exact geometric identity
$$
\frac{1}{a(t,r)^2} = 1 - \mu(t,r) + v_{\rm shift}(t,r)^2.
$$
- **Generalized Painlevé--Gullstrand (GPG) gauge** sets $a \equiv 1$ ($v_{\rm shift} = \sigma_{\rm PG} \equiv \sqrt{\mu}$). Remarkably, in GPG gauge the ADM momentum and Hamiltonian constraints simplify exactly to
  $$
  \sigma_{\rm PG} \frac{\partial_r \alpha}{\alpha} = 4\pi r S_r^{\rm tot}, \qquad \partial_r m_{\rm MS} = 4\pi r^2\left(\rho_{\rm tot} - \sigma_{\rm PG} S_r^{\rm tot}\right),
  $$
  while the $G_{0r}$ evolution equation gives $\partial_t m_{\rm MS} = 4\pi r^2 \alpha[\sigma_{\rm PG}(\rho_{\rm tot} + P_r^{\rm tot}) - (1 + \sigma_{\rm PG}^2) S_r^{\rm tot}]$. At an extremal RN horizon ($|Q| = M$, $r = M$), $\mu(M) = \frac{2M}{M} - \frac{M^2}{M^2} = +1 > 0$, so $\alpha(M) = 1$, $\beta^r(M) = 1$, $a(M) = 1$, and $K(M) = 2/M$ are **completely smooth, non-degenerate, and horizon-penetrating** down to $r > M/2$.
- **Extremal-Safe Regularized Shift Gauge (for arbitrary $m_{\rm MS} \in \mathbb{R}$, including repulsive over-charged cores $\mu < 0$):** Setting
  $$
  v_{\rm shift}(\mu)^2 = \frac{1}{2}\left(\mu + \sqrt{\mu^2 + \delta_v^2}\right) \implies \frac{1}{a^2} = 1 + \frac{1}{2}\left(\sqrt{\mu^2 + \delta_v^2} - \mu\right) > 1
  $$
  guarantees $0 < a(t,r) < 1$ smoothly across **both** trapped horizons ($\mu \ge 1$, smoothly recovering GPG) and negative-$m_{\rm MS}$ electrostatic bounce cores ($\mu < 0$, smoothly recovering Polar-Areal gauge). In general $3+1$ BSSN/Z4c without symmetry, the equivalent horizon-penetrating behavior at $\kappa_+ \to 0$ is achieved by damped $1+\log$ / Kerr--Schild-anchored slicing $\partial_t \alpha - \beta^i \partial_i \alpha = -2\alpha(K - K_{\rm KS}) - \eta_\alpha(\alpha - \alpha_{\rm KS})$, paired with extremality-safe horizon detection tracking local minima of $\Upsilon \equiv 1 - 2m_{\rm MS}/R \to 0^+$ alongside $\Theta_{\rm out} \to 0^+$.

#### Strategy 2: Gauge-Free Kinetic Momentum vs. Damped Covariant Lorenz Gauge

In temporal gauge $A_0 = 0$, a stationary extremal throat with $E_r \sim Q/r^2$ suffers unbounded secular drift $\partial_t A_r = -\alpha E_r \propto -t$, corrupting canonical momenta $P_r = p_r + q_s A_r$. Our primary formulation evolves $(x^i, p_i, \mathcal{E}^i, \mathcal{B}^i)$ directly in **gauge-free covariant kinetic momentum**, eliminating $A_\mu$ from the Vlasov--Maxwell cycle altogether. When $A_\mu$ is needed (e.g., diagnostics or vector-potential AMR), **damped covariant Lorenz gauge** $\nabla_\mu A^\mu = \zeta_{\rm L}(-n^\mu A_\mu)$ ($A_0 = \beta^i A_i - \alpha \Phi_n$, $\partial_t \Phi_n - \beta^i \partial_i \Phi_n = -\alpha D_i A^i + \alpha(\Phi_n K - \zeta_{\rm L}\Phi_n)$) exponentially damps gauge modes at rate $\zeta_{\rm L} \sim 1/M$ and settles cleanly onto stationary $\Phi_n = Q/R, A_i = 0$.

#### Strategy 3: Orthonormal Tetrad Momentum, Throat Coordinates, and Well-Balanced Majumdar--Papapetrou Force Splitting

1. **Phase-space coordinate regularization & strict $1/\alpha$-freeness:** Notably, in our $(x^i, p_i, \mathcal{E}^i, \mathcal{B}^i)$ formulation, every Vlasov characteristic $(\dot{x}^i, \dot{p}_i)$, Maxwell constitutive law $(\mathfrak{E}_k, H_k)$, and ADM source $(\tilde{\rho}_{\rm tot}, \tilde{S}_i^{\rm tot}, S_{ij}^{\rm tot})$ is **linear/polynomial in $\alpha$ and completely free of $1/\alpha$ divisions**, remaining non-singular even when lapse collapses ($\alpha \to 0$). In gauges where $\gamma_{rr} = a^2 \gg 1$ in deep throats, bounded physical energy $\hat{E}_s = \mathcal{O}(m_s)$ maps to diverging covariant momentum $p_r = a\,\hat{p}_{\hat{r}} \propto \epsilon_{\rm ext}^{-1}$. Parameterizing momentum fibers by **orthonormal spatial tetrad components** $\hat{p}_{\hat{a}} = e_{\hat{a}}{}^i p_i$ ($\gamma^{ij} = \delta^{\hat{a}\hat{b}} e_{\hat{a}}{}^i e_{\hat{b}}{}^j$, $d^3p = \sqrt{\gamma}\,d^3\hat{p}$) keeps $|\hat{p}_{\hat{a}}| \le \hat{E}_s$ uniformly bounded across arbitrarily deep throats, while radial $\sinh$-logarithmic meshes $r(\xi) = r_0 \sinh\xi$ concentrate resolution across the $\mathrm{AdS}_2 \times S^2$ cylinder and angular momentum $L^2 = p_\theta^2 + p_\phi^2/\sin^2\theta$ is preserved analytically as an exact Casimir ($\dot{L}^2 \equiv 0$).
2. **Exact Well-Balanced Bonnor--Majumdar--Papapetrou Force Splitting:**
   For extremal dust ($q_s = m_s$, $p_r = L = 0$) of **arbitrary** radial charge profile $Q_{\rm enc}(r)$ with $Q_{\rm enc}(r)/r < 1$, we prove from the nonlinear spherical EMV equations that $m_{\rm MS}(r) = Q_{\rm enc}(r) - \frac{Q_{\rm enc}(r)^2}{2r}$, $a(r) = (1 - Q_{\rm enc}(r)/r)^{-1}$, and $\frac{\partial_r \alpha}{\alpha} = a(r)\frac{Q_{\rm enc}(r)}{r^2} = E_r(r)$ form an **exact nonlinear static equilibrium** at any throat compactness $a_{\max} \gg 1$. Naively differencing $-m_s \partial_r \alpha_h + q_s \alpha_h E_{r,h}$ subtracts two $\mathcal{O}(a_{\max})$ quantities and suffers $\mathcal{O}(a_{\max}^3 \Delta r^2)$ truncation blowup. Substituting the exact polar lapse identity yields the **Well-Balanced Extremal Splitting**:
   $$
   -m_s \partial_r \alpha + q_s \alpha E_r \equiv \alpha \left[ (q_s - m_s) a \frac{Q_{\rm enc}}{r^2} - m_s \left\{ \frac{a^2}{2r}\left[1 - \left(\frac{1}{a} + \frac{Q_{\rm enc}}{r}\right)^2\right] + 4\pi r a^2 S^r{}_{r,{\rm kin}} \right\} \right].
   $$
   Here the bracket $1 - (1/a + Q_{\rm enc}/r)^2$ vanishes identically on the Majumdar--Papapetrou manifold, eliminating catastrophic force cancellation and preserving static extremal throats to machine epsilon ($\sim 10^{-16}$) at arbitrary compactness.

---

### 3.3 Type I vs. Type II Criticality as $|Q|/M \to 1$

Near black hole threshold $p \to p_*$ in spherical EMV, two distinct universality regimes compete:

1. **Type I Criticality (Metastable Charged Einstein--Vlasov Equilibria & Critical Slowing Down):**
   For massive plasma ($m_s > 0$) with non-zero angular momentum ($L > 0$) or near-extremal electrostatic support ($|q_s|/m_s \to 1$), scale invariance is broken by $(m_s, L, Q)$. Threshold trajectories $p \approx p_*$ approach an unstable stationary spherical charged Einstein--Vlasov star (or near-extremal throat configuration) possessing a single unstable radial mode $e^{+\lambda_1 t}$ ($\lambda_1 > 0$), producing a finite black hole mass gap $M_{\rm BH}(p_*^+) > 0$ and logarithmic lifetime scaling
   $$
   \tau_{\rm hold}(p) = -\frac{1}{\lambda_1} \ln|p - p_*| + C_0.
   $$
   As $|Q|/M \to 1^-$ ($\epsilon_{\rm ext} = \sqrt{1 - Q^2/M^2} \to 0$), threshold trajectories trapped near the $\mathrm{AdS}_2 \times S^2$ throat (for instance, $\hat{q} \equiv q_s/m_s > 1$ modes facing the throat effective potential $E_{\rm eff}(r) = m_s\sqrt{f_{\rm RN}(r)} + q_s Q/r$, whose barrier peak sits at $r_b = M[1 + \frac{\hat{q}}{\sqrt{\hat{q}^2 - 1}}\epsilon_{\rm ext} + \mathcal{O}(\epsilon_{\rm ext}^2)]$) satisfy $f_{\rm RN}(r_b)^{3/2} \propto \epsilon_{\rm ext}^3$ and $-E''_{\rm eff}(r_b) \propto \epsilon_{\rm ext}^{-1}$, yielding **exact critical slowing down**:
   $$
   \lambda_1 = \sqrt{-f_{\rm RN}(r_b)^{3/2} m_s^{-1} E''_{\rm eff}(r_b)} \propto \epsilon_{\rm ext} = \sqrt{1 - \frac{Q^2}{M^2}} \propto \kappa_+ \to 0^+,
   $$
   approaching the neutrally stable $\lambda_1 = 0$ Bonnor--Majumdar--Papapetrou continuum at $|q_s| = m_s, L = 0$.
2. **Kinetic Charge-Shedding Core Fission for Globally Over-Charged Clouds ($|Q_{\rm tot}|/M_{\rm ADM} > 1$):**
   Unlike a single thin shell (which is strictly forbidden by cosmic censorship from forming a horizon when $|Q| > M$), a continuous finite-thickness Vlasov distribution with $q_s/m_s > 1$ and $|Q_{\rm tot}|/M_{\rm ADM} > 1$ can still undergo supercritical black hole formation: the outer plasma layers experience the full Coulomb repulsion $Q_{\rm enc} \simeq Q_{\rm tot}$ and are expelled to $r \to \infty$, shedding excess charge-to-mass ratio, while inward momentum compresses the inner core (where $Q_{\rm enc}(r) \ll Q_{\rm tot}$) across a sub-extremal apparent horizon ($\sigma_{\rm PG} \ge 1$).
3. **Type II Criticality (Ultrarelativistic Kinetic-Dominated Limit):**
   In the kinetic-energy-dominated / massless radial regime ($\hat{E}_s \gg m_s$, $L/(R_{\rm core}\hat{E}_s) \ll 1$, $|q_s Q|/(R_{\rm core}\hat{E}_s) \ll 1$), rest mass, centrifugal barrier, and Lorentz force become subdominant on small scales, allowing discrete/continuous self-similar Type II scaling $M_{\rm BH}(p) \propto (p - p_*)^\gamma$. However, for fixed species charge $q_s \ne 0$, $|Q_{\rm core}|/M_{\rm core} \sim |q_s|/\langle \hat{E}_s \rangle$ blue-shifts toward zero during self-similar echoing; thus **forming a genuinely extremal black hole ($|Q_{\rm BH}|/M_{\rm BH} \to 1$) at threshold inherently selects the finite-gap Type I / barrier-penetration transition**.

---

## 4. Clean-Room Slurm Numerical Verification (`proto_emv/`)

All numerical prototypes reside in [proto_emv/](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/) ([dec_3d_curved_emv.py](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/dec_3d_curved_emv.py), [spherical_1p1_emv_collapse.py](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/spherical_1p1_emv_collapse.py), [run_all_verifications.py](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/run_all_verifications.py), and [verification_results.json](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/verification_results.json)) and were executed strictly on Slurm compute nodes (`interactive_cpu` / `agentic` partitions).

### 4.1 3D Curved-Spacetime DEC, 2-Level AMR Refluxing, Divergence Cleaning, and Horizon Crossing

Implemented in [dec_3d_curved_emv.py](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/dec_3d_curved_emv.py) (Slurm Job `2413127` on `csr048`, 166.84 s, exit code 0):
1. **3D Curved-Space DEC Vlasov--Maxwell (`run_3d_dec_curved_emv_test`):** Evolves 240 relativistic charged Vlasov particles over 80 steps on a $12^3$ staggered Yee/DEC cochain complex coupled to a strongly dynamical, non-diagonal $3+1$ metric $(\alpha(t,\mathbf{x}), \beta^i(t,\mathbf{x}), \gamma_{ij}(t,\mathbf{x}))$ with exact 3D Whitney 1-cochain ray-splitting current deposition.
2. **2-Level AMR Coarse--Fine DEC Refluxing (`run_amr_coarse_fine_dec_test`):** Pushes 120 relativistic particles across a $2:1$ coarse--fine AMR interface ($\Delta x_f = \Delta x_c / 2$) with curved shift modulation, verifying exact charge continuity and discrete Gauss's law across coarse, hanging-interface, and fine dual cells.
3. **Covariant Maxwell--Z4c Hyperbolic Divergence Cleaning (`run_hyperbolic_divergence_cleaning_test`):** Injects an initial curved-space Gauss-law violation $\|\mathcal{C}_E(0)\|_{L^2} = 0.2008$ on a collocated curved grid ($\alpha(x), \beta(x), \gamma_{xx}(x)$) and evolves the telegraph-damped $(\mathcal{E}, \Psi)$ system ($\kappa_E = 1.5$).
4. **Stationary Near-Extremal RN Horizon Crossing (`run_near_extremal_horizon_crossing_test`):** Integrates a relativistic charged particle plunging across the outer horizon $R_+ = 1.04471\,M$ of a near-extremal Reissner--Nordström black hole ($|Q|/M = 0.999$) down to $r_{\min} = 0.7185\,M < R_+$ in Painlevé--Gullstrand coordinates.

| Verification Benchmark | Metric | Measured Slurm Value |
| :--- | :--- | :--- |
| 3D Curved DEC Continuity | $\max_{n,\mathbf{x}} \|(\tilde{\rho}_q^{n+1}-\tilde{\rho}_q^n)/\Delta t + (\tilde{d}_2\overline{\mathcal{J}})\|_\infty$ | $2.52 \times 10^{-14}$ |
| 3D Curved Gauss's Law | $\max_{n,\mathbf{x}} \|D_i E^i - 4\pi\rho_q\|_\infty$ | $1.23 \times 10^{-14}$ |
| 3D Curved Magnetic Divergence | $\max_{n,\mathbf{x}} \|D_i B^i\|_\infty$ | $1.20 \times 10^{-15}$ |
| 6D Phase-Space Liouville Incompressibility | $\max \|\partial_{x^i}\dot{x}^i + \partial_{p_i}\dot{p}_i\|_\infty$ | $2.67 \times 10^{-11}$ |
| 2-Level AMR Coarse--Fine Continuity | $\max_{n,I} \|(Q_I^{n+1}-Q_I^n)/\Delta t + (\tilde{d}_2\overline{\mathcal{J}})_I\|_\infty$ | $2.66 \times 10^{-15}$ |
| 2-Level AMR Coarse--Fine Gauss's Law | $\max_{n,I} \|(\tilde{d}_2 \mathcal{E})_I - 4\pi Q_I\|_\infty$ | $1.77 \times 10^{-14}$ |
| Maxwell--Z4c Divergence Cleaning ($T=10$) | $\|\mathcal{C}_E(T)\|_{L^2} / \|\mathcal{C}_E(0)\|_{L^2}$ | $4.67 \times 10^{-3}$ ($214\times$ damping) |
| Near-Extremal RN ($|Q|/M=0.999$) Plunge | $r_{\min}/M < R_+/M$ | $0.7185 < 1.0447$ (smooth crossing) |
| Near-Extremal RN Killing Energy & Mass Shell | $\max |\Delta\mathcal{E}_\infty|/|\mathcal{E}_\infty|$, $\max |g_{\mu\nu}u^\mu u^\nu + 1|$ | $5.84 \times 10^{-11}$, $4.44 \times 10^{-16}$ |

---

### 4.2 Exact Bonnor--Majumdar--Papapetrou Extremal Throat Equilibrium & $1+\log$ Trumpet Degeneracy

Implemented in [spherical_1p1_emv_collapse.py](file:///home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/proto_emv/spherical_1p1_emv_collapse.py):
- **Well-Balanced Extremal Splitting (`run_majumdar_papapetrou_extremal_test`):** Tests exact nonlinear static EMV equilibria ($|Q_{\rm tot}|/M_{\rm ADM} = 1$, $q_s = m_s = 1$) with smooth radial profile $Q_{\rm enc}(r) = M r^3/(r^2 + b^2)^{3/2}$ up to peak throat compactness $\chi_{\rm throat} \equiv \max_r(Q_{\rm enc}/r) = 0.99$ ($a_{\max} = 98.04$, $\alpha_{\min} = 1.93 \times 10^{-16}$):

| Throat Compactness $\chi_{\rm throat}$ | Peak $a_{\max}$ | Minimum Lapse $\alpha_{\min}$ | Naive FD Force Error $\max|\dot{p}_r^{\rm naive}|$ | Well-Balanced Force $\max|\dot{p}_r^{\rm WB}|$ |
| :---: | :---: | :---: | :---: | :---: |
| $0.80$ | $5.00$ | $3.65 \times 10^{-3}$ | $2.60 \times 10^{-4}$ | $5.43 \times 10^{-16}$ |
| $0.95$ | $19.96$ | $4.35 \times 10^{-7}$ | $1.14 \times 10^{-3}$ | $1.67 \times 10^{-15}$ |
| $0.99$ | $98.04$ | $1.93 \times 10^{-16}$ | $2.32 \times 10^{-3}$ | $3.90 \times 10^{-15}$ |

- **Bona--Massó $1+\log$ Extremal Trumpet Degeneracy (`run_1plog_trumpet_degeneracy_test`):** Numerically solves the critical-point equations from $|Q|/M = 0$ to $0.9999$ ($\epsilon_{\rm ext} = 0.014142$), confirming the exact analytical limits $\alpha_c / \epsilon_{\rm ext}^2 = 0.49973 \to \frac{1}{2}$, $C / (M^2 \epsilon_{\rm ext}) = 1.00007 \to 1$, and $R_c / M = 1.0001999 \simeq 1 + 2\epsilon_{\rm ext}^2 \to 1$.

---

### 4.3 Self-Consistent $1+1$ Spherical GPG EMV Convergence ($\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$) & Critical Collapse

1. **Dynamical $\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$ Constraint Convergence (`run_gpg_self_consistent_convergence_test`):**
   Evolves a self-gravitating, strongly charged relativistic Vlasov shell ($M_{\rm ADM} = 0.8620$, $|Q_{\rm tot}|/M_{\rm ADM} = 0.7959$) in Generalized Painlevé--Gullstrand gauge across $N_r \in \{200, 400, 800\}$ ($N_{\rm sh} = 4 N_r$ deterministic cubic B-spline phase-space shells with exact reflecting $r=0$ half-cell trapezoid quadrature: partition-of-unity residual $1.11 \times 10^{-16}$ and origin charge-integral residual $1.11 \times 10^{-16}$). Comparing the independent $G_{0r}$ time-integrated mass $m_{\rm MS}^{\rm evol}(T,r)$ against the spatial Hamiltonian--Momentum constraint mass $m_{\rm MS}^{\rm Ham}(T,r)$ directly measures discrete $\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$:
   - $\|m_{\rm MS}^{\rm evol} - m_{\rm MS}^{\rm Ham}\|_\infty$: $8.224 \times 10^{-4}$ ($N_r=200$) $\to$ $2.118 \times 10^{-4}$ ($N_r=400$, order **$1.957$**) $\to$ $5.317 \times 10^{-5}$ ($N_r=800$, order **$1.994$**),
   - Relative ADM mass drift at $N_r = 800$: $|\Delta M_{\rm ADM}|/M_{\rm ADM} = 5.44 \times 10^{-7}$,
   - Total $U(1)$ charge drift at $N_r = 800$: $|\Delta Q_{\rm tot}| = 2.22 \times 10^{-16}$.

2. **Near-Extremal Critical Collapse Bisection & Critical Slowing Down (`run_near_extremal_critical_collapse_suite`):**
   - **Controlled Type I Bisection ($L_{\rm ang} = 1.25$ fixed):** Increasing $q_s/m_s$ from $0.30$ ($|Q|/M_{\rm ADM} = 0.2675$) to $0.92$ ($|Q|/M_{\rm ADM} = 0.7278$) shifts the critical implosion momentum upward from $p_* = 0.238822$ to $p_* = 0.425308$ due to electrostatic repulsion, with clean logarithmic horizon-formation scaling $t_{\rm AH}(p) = -\lambda_1^{-1}\ln(p - p_*) + C_+$ on both families ($R^2 = 0.9970$ and $R^2 = 0.9970$).
   - **Globally Over-Charged Radial Charge-Shedding Threshold ($q_s/m_s = 1.05, L_{\rm ang} = 0$):** Bisecting across rain-frame rest/expansion velocities locates a sharp threshold $p_* = -0.218248$ at $|Q_{\rm tot}|/M_{\rm ADM} = 1.0408$, cleanly separating subcritical electrostatic bounce ($\max_{t,r}\sigma_{\rm PG} = 0.3878 < 1$) from supercritical charge-shedding inner-core horizon capture ($\max_{t,r}\sigma_{\rm PG} = 1.00075 \ge 1$, where outer shells carry away excess charge).
   - **Near-Extremal Throat Critical Slowing Down ($\kappa_+ \to 0$):** Tracking threshold Vlasov barrier modes inside the RN throat from $|Q|/M = 0.98$ to $0.999$ and $0.99999$ verifies $r_b/M = 1.4370 \to 1.0784 \to 1.00749 \to 1^+$ and monotonic decay of the unstable Lyapunov exponent $\lambda_1 M = 0.09637 \to 0.03845 \to 0.004406 \propto \sqrt{1 - Q^2/M^2} \to 0$.

