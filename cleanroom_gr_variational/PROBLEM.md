# Clean-Room Theoretical & Numerical Problem Specification

## 0. Clean-Room Firewall & Compute Rules

- **Strict Isolation Firewall:** All work happens strictly inside `/home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/`. You MUST NOT read, list, grep, search, inspect, or reference any files, directories, git history, or source code outside `/home/schmidt/ssci-haiyangw/nrpic/cleanroom_gr_variational/`. Build everything purely from mathematical and physical first principles.
- **Units & Conventions:** Geometrized units $G = c = 1$, spacetime metric signature $(-,+,+,+)$. Greek indices $\mu,\nu,\dots \in \{0,1,2,3\}$ denote spacetime coordinates; Latin indices $i,j,\dots \in \{1,2,3\}$ denote spatial coordinates on $t=\mathrm{const}$ hypersurfaces parameterized by $3+1$ ADM lapse $\alpha$, shift vector $\beta^i$, spatial metric $\gamma_{ij}$, and extrinsic curvature $K_{ij}$.
- **Compute Execution Policy:** NEVER execute Python scripts or numerical computations directly on the login node. Submit all numerical verification scripts to Slurm via:
  `bash /home/schmidt/ssci-haiyangw/.gemini/config/skills/hpc-login-node-guardrail/scripts/run_on_slurm.sh --mode cpu --name <jobname> --time 00:15:00 -- /home/schmidt/ssci-haiyangw/venvs/viz/bin/python3 -u <script.py>`

---

## Pillar 1: Relativistic Variational Particle in Dynamical 3+1 General Relativity

Derive a **strictly relativistic (4D diffeomorphism-consistent, non-GR-violating)** variational formulation for a single compact particle of rest mass $m_p \ll M_0$ coupled self-consistently to the dynamical $3+1$ Einstein equations (ADM / BSSN / Z4c). Your formulation must resolve all of the following requirements:

1. **Exact On-Shell Covariant Conservation:** Both the stress-energy tensor $T^{\mu\nu}$ and particle equations of motion must follow consistently from a covariant action principle so that $\nabla_\mu T^{\mu\nu} = 0$ holds on shell without arbitrary non-covariant pressureless finite-width inconsistencies. Analyze explicitly whether regularized/smeared finite-size sources violate pointwise $\nabla_\mu T^{\mu\nu} = 0$ and how to remedy that cleanly within a fully relativistic framework.
2. **Horizon Crossing & Causality:** Motion and stress-energy support must remain strictly timelike/causal everywhere through the photon sphere and across apparent horizons ($\alpha \to 0$, strong shift $|\beta^i|$), avoiding unphysical superluminal tails.
3. **Zero Spurious Self-Acceleration & Weak-Field Accuracy:**
   - A particle moving at constant velocity in flat Minkowski spacetime must suffer zero net self-force/self-acceleration and conserve total energy-momentum identically under the spatial and temporal discretization.
   - Weak-field, slow-inspiral orbits ($R_0 \sim 20\,M$, $q \equiv m_p/M_0 \sim 10^{-2}$) must remain completely free of spurious finite-size conservative self-torque (e.g., $\mathcal{O}((q/\sigma)^2)$ radial drift) that would overwhelm the physical $\mathcal{O}((q/R_0)^5)$ gravitational radiation-reaction inspiral rate.
   - Strong-field plunges ($q \sim 10^{-4}\text{--}10^{-3}$) must capture self-consistent gravitational radiation, primary black hole recoil, horizon mass/spin absorption, and quasinormal ringdown.
4. **Discrete Space-Time Reciprocity:** Analyze explicitly how spatial discretization (stencils, adaptive mesh boundaries, metric derivatives) AND temporal coupling (explicit Runge--Kutta field integrators vs. symplectic or IMEX matter integrators) affect discrete action-reaction symmetry and long-term energy-momentum conservation.

---

## Pillar 2: General Relativistic Einstein--Vlasov / Boltzmann Equations

Generalize the covariant variational and geometric framework to arbitrary continuous/kinetic particle distributions $f(x^\mu, p_\nu)$ covering both massive ($\varepsilon = 1$) and null ($\varepsilon = 0$) sectors in dynamical $3+1$ spacetimes:

1. **Covariant Phase-Space Structure:** Formulate the Einstein--Vlasov system from an invariant spacetime action / canonical symplectic or non-canonical Poisson-bracket structure preserving phase-space volume (Liouville theorem), mass-shell invariants, and exact coupling $G_{\mu\nu} = 8\pi T_{\mu\nu}[f]$.
2. **Adaptive 3+1 Mesh Conservation:** Design discrete particle/phase-space element deposition and metric-evaluation operators on curved, dynamically adaptive meshes so discrete $T^{\mu\nu}$ integrals, momentum balance, and positivity are preserved across refinement interfaces.
3. **Covariant Asymptotic-Preserving Collisional Boltzmann Operator:** Derive a relativistic collisional operator unifying free streaming ($\mathrm{Kn} \to \infty$) to dense relativistic hydrodynamics ($\mathrm{Kn} \to 0$) without diffusive time-step stiffness, strictly obeying exact four-momentum conservation, causality (subluminal characteristic speeds), non-negativity of $f$, and the relativistic $H$-theorem ($\nabla_\mu S^\mu \ge 0$).

---

## Pillar 3: Relativistic Einstein--Maxwell--Vlasov (EMV) for Extremal Critical Collapse

Derive a strictly covariant variational **Einstein--Maxwell--Vlasov (EMV)** formulation targeting **extremal critical gravitational collapse** ($|Q|/M \to 1$):

1. **Unified Action Principle:** Construct the coupled electromagnetic-gravitational-kinetic action $S = S_{\rm EH} + S_{\rm Max} + S_{\rm kinetic}$ and derive consistent $3+1$ field equations and particle equations of motion.
2. **Simultaneous Exact Diffeomorphism & $U(1)$ Gauge Consistency:** Enforce on-shell $\nabla_\mu T^{\mu\nu}_{\rm tot} = 0$ (total matter + electromagnetic stress-energy) alongside exact discrete continuity $\nabla_\mu J^\mu = 0$, curved-space Gauss's law $D_i E^i = 4\pi \rho_q$, and $D_i B^i = 0$ on dynamically curved adaptive meshes using geometric / discrete-exterior-calculus current-deposition and constraint-preserving evolution.
3. **Near-Extremal Criticality ($|Q|/M \to 1$):** Design gauge/slicing and phase-space regularization strategies suitable when electrostatic repulsion competes closely with gravitational attraction near extremal black hole formation ($\alpha \to 0$, surface gravity $\kappa \to 0$, developing Reissner--Nordstr\"om--like throats, Type I metastable equilibria vs. Type II critical scaling).
