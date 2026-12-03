# Wu & Most (arXiv:2611.12831) Complete Benchmark Specification & 3D Randomized-IC Relativistic SIDM Collapse Suite

**Owner:** `@lit-theory`  
**Primary Source Extracted:** Jiaxi Wu & Elias R. Most, *Numerical-Relativity Particle-in-Cell Simulations: Self-Gravitating Collisionless Matter in Dynamical Spacetimes*, [arXiv:2611.12831](file:///home/schmidt/ssci-haiyangw/nrpic/variational-nrpic/refs_db/arxiv_2611.12831/src/main.tex) (2026).  
**Target Consumers:** `@var-kinetics` (problem generators, variational ITD / Picard-GLRK / AP Max-Entropy SIDM implementations, `.athinput` decks) and `@gpu-runs` (8x NVIDIA B200 scaling, Wu & Most reproduction + variational-vs-standard ablations, and 3D randomized-IC SIDM collapse campaigns at $N_p = 10^5\text{--}10^6$).  
**Conventions:** Geometrized units $G = c = 1$, metric signature $(-,+,+,+)$, total initial ADM mass $M = 1$ unless stated otherwise. For manuscript consistency with `NOTATION.md`, the SIDM scattering cross section per unit mass is written $\sigma_{\mathrm{sc}}/m$ (or code parameter `coll_sigma`; reserving bare $\sigma$ for compact-body smoothing width). Source references `main.tex:L...` denote exact line numbers in `refs_db/arxiv_2611.12831/src/main.tex`.

---

## 1. Baseline Wu & Most (2611.12831) NRPIC Algorithmic Specification & Variational Ablation Axes

Every Wu & Most benchmark below runs under the following baseline solver conventions (from `arxiv_2611.12831/src/main.tex`, Sec. II):

1. **Spacetime Evolution (Sec. II.A):** Cell-centered Z4c in `AthenaK` with 4th-order explicit RK4 (`integrator = rk4`), $1+\log$ slicing ($\mu_L = 2/\alpha$, `lapse_oplog = 2.0`, `lapse_advect = 1.0`), $\Gamma$-driver shift ($\mu_S$, `shift_Gamma = 0.75`, `shift_eta = 2.0`, `shift_advect = 1.0`, or auxiliary $B^i$ driver `main.tex:L384–385`), and optional spatially dependent shift/constraint damping for multi-BH setups (`main.tex:L391–395`):
   $$\eta(\mathbf{x}, t) = \eta_0 \left[1 + \sum_A \frac{M_{\mathrm{ref}}/m_A - 1}{1 + |\mathbf{x} - \mathbf{x}_A(t)|^2 / (4 m_{\min}^2)}\right], \qquad \kappa_1(\mathbf{x}, t) = \kappa_{1,0}\,\frac{\eta(\mathbf{x}, t)}{\eta_0}.$$
   Optional parabolic Hamiltonian constraint cleaning adds $+\frac{c_H}{2}\chi^{-1/4}\mathcal{H}$ to $\partial_t\chi$ (`main.tex:L690`).
2. **Particle Pushers & Metric Reconstruction (Sec. II.B):**
   - **Coordinate Implicit Midpoint** (`pusher = midpoint`, default for all coupled runs): fixed-point tolerance $10^{-7}$ in coupled runs ($2\times 10^{-14}$ in Kerr geodesic tests), evaluating $\overline{\alpha}, \overline{\beta}^i, \overline{\gamma}_{ij}$ by averaging the interpolated $t^n$ and $t^{n+1}$ ADM fields at $\overline{x}^i = \frac{1}{2}(x^{i,n} + x^{i,n+1})$.
   - **Centered DGREM Spacetime Boris** (`pusher = boris`): tetrad momentum $u_{\hat i}$ advanced via electric half-kick, Cayley magnetic rotation, and electric half-kick using $\widetilde{E}_{\hat i} = \frac{q}{m}E_{\hat i} + E^{\hat a}{}_{\hat i}u_{\hat a}$, $\widetilde{B}^{\hat k} = \frac{q}{m}B^{\hat k} + B^{\hat a\hat k}u_{\hat a}$ (`main.tex:L524–528`).
   - **Interpolation:** Tensor-product cubic Hermite weights $w_{-1..2}(s)$ (`main.tex:L588–592`) and analytical derivatives $w'_a(s)$ (`main.tex:L601`).
3. **Stress-Energy Deposition & Filtering (Sec. II.C–D):**
   - First-order CIC ($B_1$) shape function $S_{ijk}(\mathbf{x}_p) = \prod_{a=1}^3 B_1((x_i^a - x_p^a)/\Delta x^a)$ deposited to cell centers with local $\sqrt{\gamma}_{ijk}$, followed by $n_f$ passes of 3D binomial filter ($w_0 = 1/2, w_{\pm 1} = 1/4$, `main.tex:L684`).
   - **Mass-Conservative AMR Deposition (Sec. II.E.2):** Evaluate $B_1$ at the finest level $\ell_p$ among the 8 surrounding cells (virtually subdividing adjacent coarse cells) and restrict weights onto leaf cells via $\omega_{Cp}^{\mathrm{AMR}} = \sum_{f\subseteq C}\omega_{fp}^{(\ell_p)}$, preserving $\sum_{C\in\mathcal{L}} (E_C, S_{i,C}, S_{ij,C})\sqrt{\gamma_C}\Delta V_C = \sum_p m_p(W_p, u_{i,p}, u_{i,p}u_{j,p}/W_p)$ identically (`main.tex:L761`).
   - **Critical Non-Variational Coupling in Baseline Wu & Most (Sec. II.D, `main.tex:L676`):** Z4c advances from $t^n \to t^{n+1}$ holding $T_{\mu\nu}(t^n)$ **frozen across all 4 RK4 stages**, and gather (cubic Hermite) is **not adjoint** to scatter (CIC $B_1$ + binomial filter).
4. **AMR Indicator & Excision (Sec. II.D–E):**
   - Löhner second-difference indicator $E_{\mathbf{i}}$ (`main.tex:L718`) on $q = \alpha\psi^7 = \alpha\chi^{-7/4}$ with $\epsilon = 0.01$, $\delta = 10^{-99}$; refine block if $\max_{\mathbf{i}\in B} E_{\mathbf{i}} > 0.2$, derefine if $< 0.02$.
   - Lapse-based particle excision: remove particle $p$ after push if $\alpha(t^n, \mathbf{x}_p^n) < \alpha_{\mathrm{exc}}$ ($0.1$ for OS/ST, $0.05$ for prolate/Jeans).

### Variational vs. Standard Wu & Most Ablation Protocol (for `@gpu-runs`)
For each key coupled benchmark (OS collapse, ST $y_c=0.819$ & $0.605$, ST migration $y_c=0.500$, Prolate collapse, Jeans binary), run paired A/B comparisons at matched $(N_p, \Delta x, \Delta t)$:
- **Baseline (`wu_most_std`):** Cubic Hermite gather + CIC $B_1$ scatter + binomial filter + frozen-stage $T_{\mu\nu}(t^n)$ + implicit midpoint.
- **Variational (`var_nrpic`):** Adjoint quadratic/cubic B-spline ITD ($R = P^\top$, analytical $\partial_i \Psi_A$) + stage-consistent Picard–GLRK / RK4 stage-synchronized $T_{\mu\nu}(t^n + c_s\Delta t)$ (plus optional a-posteriori Z4c subcell fallback where curvature steepens).
- **Primary ablation metrics:** $\|\mathcal{H}\|_{2}$, $\|\mathcal{M}\|_{2}$, total rest-mass and ADM/horizon mass conservation $|\Delta M_{\mathrm{irr}}|/M$, secular energy/angular-momentum drift, and collapse/merger time shift $\Delta t_{\mathrm{BH}}$.

---

## 2. Exact Benchmark Matrix Extracted from Wu & Most (arXiv:2611.12831)

### Master Overview Table (Paper Specs vs. 8x B200 $10^5\text{--}10^6$ Production Tier)

| ID | Benchmark (Paper Sec.) | Paper $N_p$ | Our $10^5\text{--}10^6$ Tier $N_p$ | Domain $[-L,L]^3$ | Root Grid / MB | $\Delta x_{\mathrm{init}} \to \Delta x_{\min}$ | $t_{\mathrm{end}}$ / $\alpha_{\mathrm{exc}}$ | Key Quantitative Target |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **WM-1** | Kerr Geodesics (III.A) | 1 (3 orbits) | 1 (+ $10^5$ ensemble test) | Static KS grid | $\Delta x = 0.025M$ | $0.025M$ uniform | $230M$, $\Delta t=0.01M$ | Analytic: $\|\delta E\|/E = 2.8\times 10^{-8}$; Grid: $2.2\times 10^{-6}$ |
| **WM-2** | OS Dust Collapse (III.B, App. A) | $998{,}592$ (lat); $1.25\times 10^5\text{--}8\times 10^6$ (MC) | $1.25\times 10^5$, $5\times 10^5$, $998{,}592$ (lat), $10^6$ (MC) | $[-128M,128M]^3$ | $64^3$ / $16^3$ or $32^3$ | $M/8 \to M/32$ (7 lvl); SMR $M/4, M/8, M/16$ | $60M$ / $0.1$ | $\alpha_c \ge 1+6\ln(R/R_0)$ (departs $\tau_c\simeq 3.5M$); $\|\Delta M_{\mathrm{irr}}\|/M < 10^{-3}$ |
| **WM-3** | Cold Prolate Spheroid (III.C) | $2\times 10^6$ (conv $5\times 10^5\text{--}8\times 10^6$) | $5\times 10^5$, $10^6$ | $[-128M,128M]^3$ | $128^3$ / $32^3$ | $M/8 \to M/64$ (conv $M/32, M/64$) | $45M$ / $0.05$ | Caustic $t\approx 20.5\text{--}22.25M$; spindle $27.75M$; AH $t_{\mathrm{AH}}\simeq 32.0M$ ($\pm <0.1M$) |
| **WM-4a** | ST 5-Model Stability (III.D.1) | $2\times 10^6$ each (5 models) | $2.5\times 10^5$, $10^6$ each | $[-1024M]^3$ or $[-512M]^3$ | $128^3$ / $32^3$ | $M/2\to M/4$ (weak); $M/4\to M/16$ (compact) | $300M$ / $0.1$ | $y_c=0.900, 0.819$ stable; $0.605$ BH@$109M$; $0.500$ BH@$73M$; $0.283$ expands |
| **WM-4b** | ST Migration $y_c=0.500$ (III.D.2) | $2\times 10^6$ (stratified, no kick) | $5\times 10^5$, $10^6$ | $[-512M,512M]^3$ | $128^3$ / $32^3$ | $M/4$ in $[-16M]^3 \to M/16$ | $2500M$ / $0.1$ | $\alpha_c: 0.56\to 0.91 \to \langle 0.8335\rangle$ ($y_c\to 0.8446$, pred $0.8707$) |
| **WM-4c** | ST Reconfig $y_c=0.756$ (III.D.3) | $10^6$ ($+10\%$ $\delta\rho$) | $5\times 10^5$, $10^6$ | $[-1024M,1024M]^3$ | $128^3$ / $32^3$ | $M/8$ + AMR | $2000M$ / $0.1$ | $\alpha_c: 0.75\to 0.70$; $r_{99}: 7M\to 15M$; Plummer $a_{\mathrm{fit}}\simeq 6.52M, p\simeq 4.17$ |
| **WM-4d** | ST MC Constraint Scaling (App. B) | $1, 2, 4, 8\times 10^6$ ($y_c=0.819$) | $10^5, 2.5\times 10^5, 5\times 10^5, 10^6$ | $[-128M,128M]^3$ | $128^3$ / $32^3$ | SMR $M/2$ in $[-32M]^3$ | $500M$ / $0.1$ | $\epsilon_E, \|\mathcal{H}\|_{2,r<10M}, \|\mathcal{M}\|_{2,r<10M} \propto N_p^{-1/2}$ |
| **WM-5** | Jeans Binary Collapse (IV) | $5\times 10^6$ ($3\times 10^6 + 2\times 10^6$) | $5\times 10^5$ ($3\text{e}5+2\times 1\text{e}5$), $10^6$ ($6\text{e}5+2\times 2\text{e}5$) | $[-512M,512M]^3$ | $256^3$ / $32^3$ | $M/64 \to M/256$ (11 lvl; $M/128$ tier) | $100M$ / $0.05$ | BHs @$8.475M, 8.525M$; merger @$64.16M$ ($M_{\mathrm{AH}}=0.383M, \chi=0.504$); $t=100M$: $0.647M, \chi=0.171$ |

---

### 2.1 WM-1: Kerr Geodesics (`a = 0.9M`, Sec. III.A)

- **Physics & Setup:** Fixed Kerr spacetime with $a = 0.9M$, nonlinear pusher convergence threshold `tolerance = 2.0e-14`, comparing `pusher = midpoint` vs. `pusher = boris` (and our variational `gl4` pusher).
- **Exact Initial Conditions:**
  1. *BL Equatorial-Eccentric:* $(r_0, \theta_0, \phi_0) = (6M, \pi/2, 0)$, $(u_{r,0}, u_{\theta,0}, u_{\phi,0}) = (0, 0, 3.144275M)$, $u^t_0 > 0$ from $u^\mu u_\mu = -1$. Radial span $6.00M \le r \le 11.61M$; evolve 20 radial periods.
  2. *BL Inclined:* $(r_0, \theta_0, \phi_0) = (8M, \pi/2 - 0.35, 0)$, $(u_{r,0}, u_{\theta,0}, u_{\phi,0}) = (0, 0.9M, 2.9M)$. Evolve 18 periods sampling both hemispheres.
  3. *KS Off-Equatorial $e = 0.99$ Passage (`main.tex:L806–809`):* Spherical Kerr–Schild inbound at $(r_0, \theta_0, \phi_0) = (20M, \pi/2, 0)$,
     $$u_{r,0} = -0.20131797516752664, \qquad u_{\theta,0}/M = 1.4049911031746785, \qquad u_{\phi,0}/M = 2.4328,$$
     giving $E = -u_t = 0.99738$, $L_z/M = 2.4328$, $Q/M^2 = 1.974$, pericenter $r_p \simeq 1.8983M$. Transform identically to Cartesian KS on uniform mesh $\Delta x = \Delta y = \Delta z = 0.025M$, $\Delta t = 0.01M$, $t_{\mathrm{end}} = 230M$.
- **Exact Reference Errors (Sec. III.A, lines 825–833):**
  - Analytic KS: DGREM-Boris $\max(|\delta E|/E, |\delta Q|/Q, |\delta L_z|/L_z) = (9.0\times 10^{-8}, 7.8\times 10^{-7}, 1.1\times 10^{-8})$; Midpoint $(2.8\times 10^{-8}, 1.3\times 10^{-7}, \text{roundoff})$.
  - Hermite Grid ($\Delta x = 0.025M$): DGREM-Boris $(2.0\times 10^{-6}, 5.3\times 10^{-5}, 3.8\times 10^{-6})$; Midpoint $(2.2\times 10^{-6}, 5.1\times 10^{-5}, 5.3\times 10^{-6})$.
  - **Variational Target:** Our 4th-order GL4 + cubic/quintic B-spline ITD pusher should beat the analytic temporal error by $\sim 10^4\times$ at $\Delta t = 0.01M$ and reduce Hermite grid interpolation errors via $C^2$ quintic/B-spline reconstruction.

---

### 2.2 WM-2: Oppenheimer–Snyder Spherical Dust Collapse (Sec. III.B & Appendix A)

- **Exact Initial Conditions (`main.tex:L869–916`):**
  - $M = 1$, $R_0 = 5M$, isotropic surface radius $\bar r_0 = \frac{R_0}{2}(1 - M/R_0 + \sqrt{1 - 2M/R_0}) = 3.9364916731M$.
  - Initial rest-mass density $\rho_0 = \frac{3M}{4\pi R_0^3} = \frac{3}{500\pi} \approx 1.9098593\times 10^{-3}\,M^{-2}$.
  - Conformally flat, time-symmetric slice: $\gamma_{ij} = \psi^4\delta_{ij}$, $K_{ij} = 0$, $\alpha = 1$, $\beta^i = 0$, $u_{i,p} = 0$, with
    $$\psi^2(r) = \begin{cases} \dfrac{(1 + \sqrt{1 - 2M/R_0})\bar r_0 R_0^2}{2\bar r_0^3 + M r^2}, & r \le \bar r_0, \\ \left(1 + \dfrac{M}{2r}\right)^2, & r > \bar r_0. \end{cases}$$
  - Total proper rest mass $M_{\mathrm{rest}} = \int_0^{\bar r_0} 4\pi \rho_0 \psi^6(r) r^2 dr \simeq 1.155M$.
  - **Samplers:**
    - *Mass-weighted Cartesian lattice (fiducial):* cell centers of spacing $h = 2\bar r_0 / n_{\mathrm{lat}}$ inside $r \le \bar r_0$, $m_p = \rho_0 \psi^6(r_p) h^3$. Fiducial $n_{\mathrm{lat}} = 124 \implies N_p = 998{,}592$ (2 orders of magnitude lower interior $\epsilon_E$ than MC!).
    - *Monte Carlo rejection (convergence):* draw uniformly in coordinate volume $r \le \bar r_0$, accept with $P_{\mathrm{acc}}(r) = \psi^6(r)/\psi^6(0)$, equal mass $m_p = M_{\mathrm{rest}}/N_p$.
- **Exact Grid & Convergence Matrix (Table II / App. A, $t_{\mathrm{end}} = 60M$, $\alpha_{\mathrm{exc}} = 0.1$, domain $[-128M, 128M]^3$, $64^3$ root):**
  - *Fiducial:* 7 AMR levels, $[-8M, 8M]^3$ initially at level 5 ($\Delta x = M/8$), AMR down to $\Delta x = M/32$, lattice $N_p = 998{,}592$.
  - *MC Convergence Suite (5 seeds each):*

| Case | Mesh | $N_p$ | $\Delta x/M$ | Wu & Most $\epsilon_E$ | Wu & Most $\langle M_{\mathrm{irr}}\rangle/M$ | Wu & Most RMS $\epsilon_M$ |
| :--- | :--- | ---: | :--- | :---: | :---: | :---: |
| **A1** | AMR | $125{,}000$ | $1/8 \to 1/32$ | `0.52643` | `0.997943 ± 0.000140` | `2.061e-3` |
| **A2** | AMR | $1{,}000{,}000$ | $1/8 \to 1/32$ | `0.18617` | `0.999663 ± 0.000976` | `9.362e-4` |
| **A3** | AMR | $8{,}000{,}000$ | $1/8 \to 1/32$ | `0.06607` | `0.999535 ± 0.000636` | `7.347e-4` |
| **S1** | SMR | $1{,}000{,}000$ | $1/4$ | `0.06629` | `1.000019 ± 0.000105` | — |
| **S2** | SMR | $1{,}000{,}000$ | $1/8$ | `0.18617` | `1.000655 ± 0.000090` | — |
| **S3** | SMR | $1{,}000{,}000$ | $1/16$ | `0.52741` | `1.000549 ± 0.000056` | — |
| **D1** | SMR | $125{,}000$ | $1/4$ | `0.18577` | `0.999650 ± 0.000308` | — |
| **D3** | SMR | $8{,}000{,}000$ | $1/16$ | `0.18657` | `1.000889 ± 0.000012` | — |

- **Exact Diagnostics:**
  1. Central proper time $\tau_c(t) = \int_0^t \alpha_c(t') dt'$ vs. cycloid $\frac{R(\eta)}{R_0} = \frac{1+\cos\eta}{2}$, $\tau(\eta) = \sqrt{R_0^3/(8M)}(\eta + \sin\eta)$ ($\tau_{\mathrm{coll}} = \pi\sqrt{125/8} \approx 12.416M$), $\frac{E_c(\tau_c)}{\rho_0} = (2/(1+\cos\eta))^3$.
  2. Staley $1+\log$ central lapse bound $\alpha_c(\tau_c) \ge \alpha_{\mathrm{LL}} = 1 + 6\ln(R(\tau_c)/R_0)$ (saturates until $\tau_c \simeq 3.5M$, then rises above bound).
  3. Radial profiles $\alpha(R)$ and $E(R)/\rho_0$ at $t \in [0, 20M]$; late-time ($t = 60M$) approach of $\alpha(R)$ to the analytic stationary $1+\log$ Schwarzschild trumpet (Hannam et al. 2008).
  4. Initial interior density error $\epsilon_E = \left[\sum_{i\in\mathcal{I}} w_i((E_i - E_0)/E_0)^2 / \sum_{i\in\mathcal{I}} w_i\right]^{1/2}$ with $w_i = \psi_i^6 \Delta V_i$ over $r \le 0.7\bar r_0$ (`main.tex:L1472`).
  5. Apparent horizon irreducible mass $M_{\mathrm{AH}}$ at $t = 60M$ via `Fastflow` (target $|\Delta M_{\mathrm{AH}}|/M \lesssim 10^{-3}$).

---

### 2.3 WM-3: Weak Cosmic Censorship — Cold Prolate Spheroid Collapse (Sec. III.C)

- **Exact Initial Conditions (`main.tex:L961–968`):**
  - $M = 1$, eccentricity $e = 0.9$, polar semiaxis $b = 10M$ (along $z$), equatorial semiaxis $a = b\sqrt{1 - e^2} = 4.3588989435M$, interior $(x^2 + y^2)/a^2 + z^2/b^2 \le 1$.
  - Particles initially at rest ($u_{i,p} = 0$, $W_p = 1$). Conformally flat, time-symmetric slice: solve flat Poisson $\nabla^2\Phi_N = 4\pi \rho_N$ with uniform interior $\rho_N = \frac{3M}{8\pi a^2 b}$ (exact analytic Newtonian spheroid potential inside `nrpic_cf.cpp` `comp0_type = spheroid`); set $\bar\psi = 1 - \Phi_N$, $\bar\rho_{\mathrm{ADM}} = 2\rho_N \bar\psi^{-5}$, $\alpha = 1$, $\beta^i = 0$.
  - Proper rest-mass sampling PDF inside spheroid $\propto \bar\psi(\mathbf{x})$; total rest mass $M_{\mathrm{rest}} \simeq 1.09815M$; equal particle mass $m_p = M_{\mathrm{rest}}/N_p$. Enforce **equatorial reflection** ($z \to -z$) and **$\pi$-rotation about $z$** ($(x,y)\to(-x,-y)$) on particle draws to suppress dipole sampling noise while preserving 3D evolution.
- **Exact Grid & Particles:**
  - Domain $[-128M, 128M]^3$, $128^3$ root, $32^3$ MeshBlocks, $\Delta x_{\mathrm{init}} = M/8$ across the spheroid ($[-5,5]^2\times[-11,11]$), AMR down to $\Delta x_{\min} = M/64$ (convergence: $M/32, M/64, M/128$).
  - Paper fiducial $N_p = 2\times 10^6$ (convergence $5\times 10^5\text{--}8\times 10^6$). Our 8x B200 runs: $N_p = 5\times 10^5$ and $10^6$ (plus $2\times 10^6$ check), $\alpha_{\mathrm{exc}} = 0.05$, $t_{\mathrm{end}} = 45M$.
- **Exact Diagnostics & Reference Milestones:**
  - Full 4D Kretschmann scalar $\mathcal{I} = R_{abcd}R^{abcd}$ on meridional $x\text{--}z$ slice (`curv_dt = 0.25`, `curv_slice = true`) and global $\max \mathcal{I}(t)$: two localized high-curvature lobes near opposite spindle tips at $t = 22.25M$ (peak $\mathcal{I}$ grows with resolution at unresolved caustic).
  - Morphology sequence: early axial focusing caustic ($t = 20.50M$), thin spindle ($t = 27.75M$), axial contraction ($t = 31.00M$), common apparent horizon detection ($t_{\mathrm{AH}} \simeq 32.00M$, varying by $< 0.1M$ across $\Delta x_{\min} \in [M/128, M/32]$ and $N_p \in [5\times 10^5, 8\times 10^6]$).
  - Final $M_{\mathrm{AH}}/M$ after excision + Z4c constraint norms $\|\mathcal{H}\|_2, \|\mathcal{M}\|_2$ (and check if a-posteriori Z4c subcell limiting reduces caustic-stage constraint spikes!).

---

### 2.4 WM-4: Shapiro–Teukolsky Monoenergetic Relativistic Clusters (Sec. III.D & Appendix B)

- **Exact Equilibrium ODE & Stratified Sampler (`main.tex:L1055–1129`):**
  - Distribution function $f(E) = K\delta(E - E_0)$ ($E = -u_t$), parameterized by central potential ratio $y_c \in (0, 1)$, $\zeta = (1 - y_c)/3$:
    $$\frac{dy}{dx} = 2\zeta\frac{y}{x^2}\frac{v + \zeta x^3\bar P}{1 - 2\zeta v/x}, \qquad \frac{dv}{dx} = x^2\bar\rho, \qquad \frac{dv_0}{dx} = x^2\bar\rho_0\left(1 - \frac{2\zeta v}{x}\right)^{-1/2},$$
    with $\bar\rho = (y/y_c)^{-3/2}[(y^{-1}-1)/(y_c^{-1}-1)]^{1/2}$, $\bar\rho_0 = y_c^{1/2}(y/y_c)^{-1}[(y^{-1}-1)/(y_c^{-1}-1)]^{1/2}$, $\bar P = (y/y_c)^{-1/2}[(y^{-1}-1)/(y_c^{-1}-1)]^{3/2}$, integrated from $x=0$ to $y(x_s) = 1$, scaled to ADM mass $M = 1$ via $R/M = x_s/(\zeta v_s)$, $E_b/M_0 = 1 - v_s/v_{0,s}$, $z_c = [y_c(1 - 2M/R)]^{-1/2} - 1$.
  - Isotropic coordinate transformation $d\ln\bar r / d\ln r_s = (1 - 2m/r_s)^{-1/2}$, $A(\bar r) = r_s/\bar r$, giving $\gamma_{ij} = A^2\delta_{ij}$, $\alpha = \sqrt{(1 - 2M/R)y}$, $\beta^i = 0$, $K_{ij} = 0$, matched to exterior isotropic Schwarzschild.
  - **5D Stratified Sampler (`main.tex:L1121–1128`):** $U_{ad} = (\pi_d(a) + \xi_{ad})/N$ with independent random permutations $\pi_d$ ($d=1..5$) and $\xi_{ad} \sim \mathcal{U}[0,1)$, mapping to $\bar r_a = F^{-1}(U_{a1})$, $\cos\theta_a = 2U_{a2}-1$, $\phi_a = 2\pi U_{a3}$, $\cos\vartheta_a = 2U_{a4}-1$, $\varphi_a = 2\pi U_{a5}$, with local orthonormal momentum magnitude $|\mathbf{q}_a| = \sqrt{y(\bar r_a)^{-1} - 1}$ ($W_a = y(\bar r_a)^{-1/2}$).

- **WM-4a: Five-Model Stability Scan (Table I, $128^3$ root, $32^3$ MBs, $\alpha_{\mathrm{exc}} = 0.1$, coherent inward radial velocity perturbation $\lesssim 1\%$ of local speed, $t_{\mathrm{end}} = 300M$):**

| $y_c$ | $z_c$ | $R/M$ | $M_0/M$ | $E_b/M_0$ | $L/M$ | $\Delta x_{\mathrm{init}} \to \Delta x_{\min}$ | Paper $N_p$ | Our Tier $N_p$ | Expected Outcome & Exact $t_{\mathrm{BH}}$ |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `0.900` | `0.125` | `16.4282` | `1.019453` | `+0.01908` | `1024` | $M/2 \to M/4$ | $2\times 10^6$ | $2.5\times 10^5, 10^6$ | Stable through $300M$ |
| `0.819` | `0.236` | `9.9642` | `1.030106` | `+0.02923` | `1024` | $M/2 \to M/4$ | $2\times 10^6$ | $2.5\times 10^5, 10^6$ | Stable through $300M$ |
| `0.605` | `0.592` | `5.7502` | `1.035171` | `+0.03398` | `512` | $M/4 \to M/16$ | $2\times 10^6$ | $2.5\times 10^5, 10^6$ | Collapses, $t_{\mathrm{BH}} \approx 109M$ |
| `0.500` | `0.817` | `5.0758` | `1.023830` | `+0.02328` | `512` | $M/4 \to M/16$ | $2\times 10^6$ | $2.5\times 10^5, 10^6$ | Collapses, $t_{\mathrm{BH}} \approx 73M$ |
| `0.283` | `1.504` | `4.5846` | `0.961732` | `-0.03979` | `512` | $M/4 \to M/16$ | $2\times 10^6$ | $2.5\times 10^5, 10^6$ | Unbound expansion (no BH; $\alpha_c \to 1$) |

- **WM-4b: Unstable Cluster Migration ($y_c = 0.500$, Sec. III.D.2):**
  - **IC:** Exact $y_c = 0.500$ ($M_0 = 1.02383M$, $\alpha_c^{\mathrm{eq}} = 0.550442$, $z_c^{\mathrm{eq}} = 0.816723$, $\epsilon_b = 0.0232758$), stratified sampling, **zero imposed perturbation**.
  - **Grid:** $[-512M, 512M]^3$, $128^3$ root, $32^3$ MBs, 5 nested levels giving $\Delta x_{\mathrm{init}} = M/4$ inside $[-16M, 16M]^3$, AMR to $M/16$, $\alpha_{\mathrm{exc}} = 0.1$, $t_{\mathrm{end}} = 2500M$.
  - **Exact Targets:** Stable-branch prediction $y_c^{(E_b)} = 0.870743, \alpha_c^{(E_b)} = 0.859266, z_c^{(E_b)} = 0.163784$; Wu & Most measured first expansion peak at $t\simeq 250\text{--}300M$ ($\alpha_c: 0.56 \to 0.91$, $\rho_c$ drops $\sim 100\times$), recontraction at $t\simeq 450\text{--}500M$, second expansion $650\text{--}700M$, late-time mean $\langle\alpha_c\rangle = 0.833530$, $z_c = 0.199717$, $y_c = 0.844603$.
- **WM-4c: Cluster Reconfiguration ($y_c = 0.756$, Sec. III.D.3):**
  - **IC:** Near-critical $y_c = 0.756$, $M = 1$, $N_p = 10^6$ (our tier: $5\times 10^5$ and $10^6$), $+10\%$ initial density perturbation, $[-1024M, 1024M]^3$, $128^3$ root, $32^3$ MBs, $\Delta x_{\mathrm{init}} = M/8$ + AMR, $t_{\mathrm{end}} = 2000M$.
  - **Exact Targets:** $\alpha_c: 0.75 \to 0.70$ ($z_c: 0.33 \to 0.43$), $r_{99}: 7M \to 18M \to 15M$, core–halo radial fit $D_{\mathrm{fit}}(R) = D_*[1 + (R/a_{\mathrm{fit}})^2]^{-p}$ with $a_{\mathrm{fit}} \simeq 6.52M$, $p \simeq 4.17$.
- **WM-4d: Monte Carlo Constraint Scaling ($y_c = 0.819$, Appendix B):**
  - **IC:** Unperturbed $y_c = 0.819$ ($M_0 = 1.03010648M$), standard equal-mass MC sampling, fixed SMR mesh $[-128M, 128M]^3$, $128^3$ root, 2 SMR levels ($\Delta x = M/2$ inside $[-32M, 32M]^3$), $t_{\mathrm{end}} = 500M$.
  - **Particle sequence:** Paper $N_p \in \{1, 2, 4, 8\}\times 10^6$; our tier $N_p \in \{10^5, 2.5\times 10^5, 5\times 10^5, 10^6\}$ (plus $2\times 10^6$ overlap).
  - **Diagnostics:** Initial $\epsilon_E$ (full cluster) and time-dependent coordinate-volume RMS norms $\|\mathcal{H}\|_{2, r<10M}$, $\|\mathcal{M}\|_{2, r<10M}$ (`main.tex:L1499–1507`), verifying $N_p^{-1/2}$ scaling at $t = 0$ and on the late-time plateau ($t \in [200M, 500M]$).

---

### 2.5 WM-5: Jeans Collapse & Binary BH Merger Inside a Collisionless Cluster (Sec. IV)

- **Exact Initial Conditions (lines 1335–1338):**
  - Total normalized ADM mass $M = 1$, conformally flat time-symmetric superposition (`nrpic_cf`):
    - **Envelope:** Stable monoenergetic cluster of gravitational mass $M_c = 0.76M$ and areal surface radius $30M$ ($y_c \simeq 0.907$).
    - **Two Gaussian Clumps (A & B):** Conformal mass $0.12M$ each, Gaussian width $\sigma_c = 0.70M$, centers $\mathbf{x}_A = (-3, 0, 0)M$, $\mathbf{x}_B = (+3, 0, 0)M$, initial bulk velocities $v_A^{\hat y} = -0.133215$, $v_B^{\hat y} = +0.133215$ (quasi-circular orbit; use `nrpic_clump_curvature.hpp` Bowen–York smeared extrinsic curvature for momentum constraint!).
- **Grid, Gauge & Particles:**
  - Paper: $N_p = 5\times 10^6$ ($3\times 10^6$ envelope, $10^6$ per clump), $[-512M, 512M]^3$, $256^3$ root, $32^3$ MBs, 11 levels ($\Delta x_{\mathrm{init}} = M/64$, $\Delta x_{\min} = M/256$), $\alpha_{\mathrm{exc}} = 0.05$, spatially dependent $\eta(\mathbf{x}, t)$ and $\kappa_1(\mathbf{x}, t)$ tracking both BHs, $t_{\mathrm{end}} = 100M$, Weyl $\Psi_4$ extracted at $R = 40M$ ($2 \le \ell \le 8$, FFI strain $h_+ - i h_\times$).
  - **Our 8x B200 Production Tier:** $N_p = 5\times 10^5$ ($3\times 10^5$ envelope + $10^5$/clump) and $N_p = 10^6$ ($6\times 10^5$ envelope + $2\times 10^5$/clump) on $[-512M, 512M]^3$ with $128^3$ or $256^3$ root, $\Delta x_{\mathrm{init}} = M/32 \to \Delta x_{\min} = M/128$ (and $M/256$ verification run).
- **Exact Quantitative Reference Values (lines 1340–1362):**
  - Individual AH detections: $t_A = 8.475M$, $t_B = 8.525M$;
  - Individual BH growth: $M_{\mathrm{AH}}(10M) = (0.08802, 0.08772)M \to M_{\mathrm{AH}}(60M) = (0.17421, 0.17605)M$, spins $\chi_{A,B} \sim 10^{-5}$;
  - Dynamical friction / angular-momentum transfer ($t = 20M \to 60M$): binary orbital $L_z$ drops by $27.3\%$, absorbed by the zero-spin envelope;
  - Common AH merger: $t_m = 64.15625M$ (initial common horizon $M_{\mathrm{AH}} = 0.38326M$, $\chi = 0.50355$);
  - Post-merger Bondi–Hoyle growth at $t = 100M$: $M_{\mathrm{AH}} = 0.64740M$, $\chi = 0.17132$, with $J = \chi M_{\mathrm{AH}}^2$ conserved within $2\%$.

---

## 3. New Benchmark Design: 3D Randomized-IC Relativistic SIDM Gravothermal Collapse (`SIDM-3D`)

### 3.1 Scientific Motivation & Physical Regime
In pure collisionless Einstein–Vlasov dynamics, a relativistic cluster on the stable branch below the turning point (e.g., $y_c = 0.819$ or $y_c = 0.780$) conserves every phase-space Casimir $\int \Phi(f)\,d^3x\,d^3p$ and remains dynamically stable indefinitely. Enabling **elastic isotropic self-interactions** with cross-section per unit mass $\sigma/m$ (in geometrized units $[M]$, where $\sigma_{\mathrm{code}} = (\sigma/m)_{\mathrm{cgs}} \cdot M_{\mathrm{unit}} / L_{\mathrm{unit}}^2$, matching `docs/COLLISIONS.md`) breaks Liouville Casimir conservation, drives irreversible entropy growth ($\nabla_\mu S^\mu \ge 0$), thermalizes the initial monoenergetic shell toward a local relativistic Maxwell–Jüttner distribution, and initiates **relativistic gravothermal core collapse** (negative heat capacity transporting kinetic energy outward from core to halo) that pushes the central core across the general-relativistic instability threshold into **dynamical black hole formation** even from an initially *collisionlessly stable* equilibrium!

By breaking spherical symmetry with **explicitly 3D, constraint-consistent randomized initial conditions** (superposed off-center conformal clumps + randomized triaxial/octupolar velocity perturbations) and sweeping $\sigma/m$ across four orders of magnitude from the collisionless Vlasov limit ($\mathrm{Kn} = \infty$) through the gravothermal-optimum transitional regime ($\mathrm{Kn} \sim 1\text{--}3$) into the stiff short-mean-free-path hydrodynamic limit ($\mathrm{Kn} \ll 1$), this benchmark simultaneously stress-tests:
1. Full 3D non-symmetric Z4c + variational B-spline ITD + stage-consistent coupling;
2. Both collision kernels: (i) binary Monte Carlo elastic scattering (`nrpic_collide`, `coll_energy = particle`) and (ii) our new **GPU-native Asymptotic-Preserving (AP) Exponential-Convex-Dual Max-Entropy Jüttner Anderson–Witting / BGK operator** (which stays completely unstiff at $\mathrm{Kn} \ll 1$ while preserving 4-momentum to $10^{-15}$, strict positivity, and exact discrete $H$-theorem);
3. Gavassino's thermodynamic-stability $\implies$ causality theorem and the transition from kinetic phase mixing ($\sigma/m = 0$) to gravothermal collapse ($\mathrm{Kn} \sim 1$) to pressure-supported relativistic Euler oscillations ($\mathrm{Kn} \ll 1$);
4. Non-axisymmetric gravitational-wave emission ($\Psi_4^{2m}$) and remnant black-hole spin $\chi_{\mathrm{AH}}$ vs. collisional isotropization (sphericalization of 3D triaxial perturbations as $\sigma/m$ increases!).

### 3.2 Exact 3D Constraint-Consistent Randomized Initial Data Specification

We define two complementary equilibria (total ADM mass normalized to $M = 1$):
- **Primary (`SIDM-3D-A`, fast collapse on 8x B200):** Base stable relativistic monoenergetic cluster at **$y_c = 0.780$** ($M_{\mathrm{base}} = 0.92M$; solving `main.tex:L1075–1082` gives $z_c \approx 0.296$, $R_{\mathrm{base}} \approx 8.3M$, central 3-speed $v_c = \sqrt{1 - y_c} = 0.4690c$, central density $\rho_c \approx 2.6\times 10^{-3}\,M^{-2}$, central dynamical time $t_{\mathrm{dyn}} = (4\pi\rho_c)^{-1/2} \approx 5.5M$), strictly on the dynamically stable branch ($y_c > y_{c,\mathrm{turn}} \approx 0.73$) so $\sigma_{\mathrm{sc}}/m = 0$ remains strictly stable without collapsing to a BH over $t \in [0, 300M]$.
- **Secondary Cross-Check (`SIDM-3D-B`, exact Wu & Most baseline):** Base stable cluster at **$y_c = 0.819$** ($M_{\mathrm{base}} = 0.92M$, directly matching WM-4a/WM-4d; $z_c = 0.236$, $R_{\mathrm{base}} = 9.96M$, $v_c = 0.4254c$, $\rho_c \approx 1.5\times 10^{-3}\,M^{-2}$, $t_{\mathrm{dyn}} \approx 7.3M$).

#### Constraint-Exact 3D Symmetry Breaking (No Forced Octant/Spherical Symmetry)
To guarantee that the 3D randomized initial data satisfy the **Hamiltonian and momentum constraints** cleanly inside existing `nrpic_cf.cpp` (`pgen_name = nrpic_cf`) without ad-hoc constraint violations:

1. **Exact Conformal Superposition of $K = 4$ Randomized 3D Overdense Clumps (Hamiltonian Constraint Exact):**
   $$\psi(\mathbf{x}) = 1 + u_{\mathrm{cluster}}(|\mathbf{x}|) + \sum_{k=1}^{4} \frac{\delta m_k}{2\,|\mathbf{x} - \mathbf{x}_k|}\,\mathrm{erf}\!\left(\frac{|\mathbf{x} - \mathbf{x}_k|}{\sqrt{2}\,\sigma_k}\right), \qquad \gamma_{ij} = \psi^4\delta_{ij},$$
   where each clump $k \in \{1, 2, 3, 4\}$ has conformal mass $\delta m_k = 0.02M$ (total clump fraction $\sum_k \delta m_k / M = 0.08$, so $M_{\mathrm{tot}} = M_{\mathrm{base}} + \sum_k \delta m_k = 1.00M$).
   Using deterministic PRNG stream seeded by `ic_seed` $\in \{20261202, 20261203, 20261204\}$ (3 independent 3D realizations for ensemble statistics):
   - Draw 4 clump centers $\mathbf{x}_k$ uniformly in spherical shell $r_k \in [1.8M, 4.2M]$ with minimum pairwise separation $|\mathbf{x}_k - \mathbf{x}_l| \ge 2.2M$, then shift $\mathbf{x}_k \leftarrow \mathbf{x}_k - \frac{1}{4}\sum_l \mathbf{x}_l$ so the clump center-of-mass sits exactly at $\mathbf{0}$ (eliminating net dipole drift while keeping nonzero quadrupole/octupole moments $I_{ij}$!).
   - Draw Gaussian widths $\sigma_k \sim \mathcal{U}[0.85M, 1.35M]$.
   - Sample $0.92 N_p$ particles from the base cluster (5D stratified) and $0.02 N_p$ particles per clump from the exact proper-volume PDF $\propto \psi(\mathbf{x})\exp(-|\mathbf{x}-\mathbf{x}_k|^2/(2\sigma_k^2))$, preserving exact Hamiltonian constraint $\nabla^2\psi = -2\pi\psi^5 E_{\mathrm{tot}}$.
2. **Randomized 3D Triaxial Velocity Field & Momentum Constraint Consistency:**
   - Base cluster particles receive their isotropic equilibrium speed $q(\bar r) = \sqrt{y(\bar r)^{-1} - 1}$ in random directions PLUS a divergence-free, zero-net-linear-momentum 3D quadrupole shear + weak net rotation perturbation in the local orthonormal triad:
     $$\delta u_{\hat a}(\mathbf{x}) = \epsilon_{\mathrm{rot}}\,(\hat{\mathbf{n}}_{\mathrm{rot}} \times \mathbf{x})_{\hat a}\,\frac{e^{-r^2/(2 R_s^2)}}{R_s} + \epsilon_{\mathrm{quad}}\,\sum_{m=-2}^{2} c_{2m}\,\big(\mathbf{r}\times\nabla Y_{2m}(\theta,\phi)\big)_{\hat a}\,\frac{r}{R_s} e^{-r^2/(2 R_s^2)},$$
     with $R_s = 4.0M$, $\epsilon_{\mathrm{rot}} = 0.06$ (giving controlled initial dimensionless angular momentum $J_0/M^2 \approx 0.08\text{--}0.12$ so a spinning Kerr BH forms upon collapse!), $\epsilon_{\mathrm{quad}} = 0.05$, and unit-variance Gaussian random coefficients $c_{2m}$ (seed-determined).
   - Clump particles receive isotropic local thermal velocity dispersion $\sigma_{v,k} = 0.70\,v_c$ (so clumps are marginally bound / dynamically mixed rather than immediately collapsing independently before gravothermal evolution!) plus coherent clump velocity $\mathbf{v}_k$ constructed with $\sum_k \delta m_k \mathbf{v}_k = \mathbf{0}$ and solved through `nrpic_clump_curvature.hpp` (Bowen–York smeared extrinsic curvature $K_{ij} = \psi^{-2}\bar{A}_{ij}$) or XCTS (`nrpic_xcts.cpp`) so the initial momentum constraint $\|\mathcal{M}\|_2$ stays at the $\mathcal{O}(N_p^{-1/2})$ sampling floor!
   - Alternatively, for pure time-symmetric momentum-constraint-exact 3D randomized runs (zero initial $K_{ij} = 0$, exact $\mathcal{M}_i = 0$ up to MC noise), enforce pairwise antithetic momentum assignment $(\mathbf{x}_p, +\mathbf{u}_p)$ and $(\mathbf{x}_p + \delta\mathbf{x}, -\mathbf{u}_p)$ on each clump while keeping the 3D randomized clump geometry + anisotropic triaxial velocity dispersion tensor $\sigma_{\hat x}:\sigma_{\hat y}:\sigma_{\hat z} = (1 + \delta_1):(1 + \delta_2):(1 - \delta_1 - \delta_2)$ ($\delta_{1,2} \sim \mathcal{U}[-0.12, 0.12]$)! **Recommendation for `@var-kinetics`:** implement **both** `sidm_ic_mode = time_sym_triaxial` (exact $K_{ij}=0$ time-symmetric 3D randomized clumps + randomized triaxial velocity dispersion — zero momentum constraint error!) and `sidm_ic_mode = rotating_clumps` (with `nrpic_clump_curvature` Bowen–York $K_{ij}$ and controlled $J_0/M^2 \approx 0.10$ for Kerr remnant spin measurement).

### 3.3 Cross-Section ($\sigma/m$) & Knudsen Number Sweep Matrix

Using `SIDM-3D-A` ($y_c = 0.780$, $\rho_c \approx 2.6\times 10^{-3}\,M^{-2}$, $r_{50} \approx 3.8M$, $v_c = 0.469c$), the central Knudsen number is $\mathrm{Kn}_c \equiv (\rho_c (\sigma/m) r_{50})^{-1} \approx \frac{100\,M}{\sigma/m}$ and the central collision relaxation time is $\tau_{R,c} \equiv (\rho_c (\sigma/m) v_c)^{-1} \approx \frac{820\,M}{\sigma/m}$:

| Run ID | $\sigma/m$ $[M]$ | $\mathrm{Kn}_c$ | $\tau_{R,c}$ $[M]$ | Physical Regime | Collision Operator(s) | Particle Counts $N_p$ | Expected Outcome ($t_{\mathrm{end}} = 250M$) |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- | :--- |
| **SIDM-0** | `0` | $\infty$ | $\infty$ | Collisionless Vlasov control | None | $2\times 10^5$, $10^6$ | Dynamically stable; triaxiality persists; $\Delta\mathcal{S} = 0$; no BH |
| **SIDM-1** | `10` | $\sim 10$ | $\sim 82M$ | Weak LMFP SIDM | MC (`particle`) + AP-AW | $2\times 10^5$, $10^6$ | Slow thermalization; mild core contraction; $\Delta\mathcal{S} > 0$; gradual sphericalization |
| **SIDM-2** | `40` | $\sim 2.5$ | $\sim 20M$ | Transitional LMFP/gravothermal | MC (`particle`) + AP-AW | $2\times 10^5$ (3 seeds), $10^6$ | Rapid gravothermal heat outflow; strong core-halo split; relativistic instability & BH collapse |
| **SIDM-3** | `100` | $\sim 1.0$ | $\sim 8.2M$ | **Gravothermal-optimum ($\mathrm{Kn}\sim 1$)** | MC (`particle`) + AP-AW | $2\times 10^5$ (3 seeds), $10^6$ | Fastest core collapse; fastest BH formation ($t_{\mathrm{BH}}$ minimum); rapid isotropization |
| **SIDM-4** | `300` | $\sim 0.33$ | $\sim 2.7M$ | Moderately stiff SMFP | MC (`coll_pmax=0.1`) + **AP-AW** | $2\times 10^5$, $10^6$ | Conduction suppressed ($\kappa \propto \lambda_{\mathrm{mfp}}$); delayed collapse / core bounce; tests MC vs AP-AW parity |
| **SIDM-5** | `1500` | $\sim 0.067$ | $\sim 0.55M$ | Stiff relativistic Euler limit | **AP-AW** (unstiff at $\Delta t \sim \Delta x$) | $2\times 10^5$, $10^6$ | Local Maxwell–Jüttner fluid star; pressure-supported oscillations; tests AP limit without $\Delta t < \tau_R$ |

*(Note: For velocity-dependent dark matter self-interactions, also include one optional run **SIDM-3v** using `coll_sigma_model = cutoff`, $\sigma_0/m = 150M$, $w = 0.35c$ via `CollSigma` in `nrpic_collide.hpp`: as the core heats up to relativistic speeds $v \sim 0.6c$, $\sigma(v) = \sigma_0 / (1 + v^2/w^2)^2$ drops, cleanly separating constant-$\sigma$ vs. velocity-dependent gravothermal tracks!)*

### 3.4 Grid, Collision Cell Sizing, and 8x B200 Runtime Parameters

- **Domain & Mesh:** $[-256M, 256M]^3$, $128^3$ root, $32^3$ MeshBlocks, Löhner AMR on $q = \alpha\chi^{-7/4}$ (`lohner_refine = 0.2`, `lohner_derefine = 0.02`), initial finest spacing $\Delta x_{\mathrm{init}} = M/4$ inside $[-12M, 12M]^3$ (level 4), AMR permitted down to $\Delta x_{\min} = M/32$ (level 7) to resolve core collapse and apparent horizon cleanly.
- **Collision Cell Occupancy (per `docs/COLLISIONS.md`):**
  - At $N_p = 10^6$ and $\Delta x = M/4$ inside the cluster ($r \le 8.3M$, $\sim 1.5\times 10^5$ cells), setting `coll_cell_factor = 2` (collision cell $\Delta x_{\mathrm{coll}} = M/2$) gives $\sim 50\text{--}250$ particles per collision cell in the core (relaxation rate error $\lesssim 1\%$!).
  - At $N_p = 2\times 10^5$, set `coll_cell_factor = 4` ($\Delta x_{\mathrm{coll}} = M$) for $\sim 80\text{--}300$ particles per collision cell.
  - Always enforce `coll_energy = particle`, `coll_budget = true`, `coll_pmax = 0.1`, `alpha_exc = 0.08`, and `tlim = 250.0` (extend to `350.0` for `SIDM-1`/`SIDM-2` if core collapse is still accelerating).
- **AP Max-Entropy Jüttner Anderson–Witting Operator Parameters (for `@var-kinetics`):**
  - Relate local rest-frame relaxation time directly to the same physical cross-section $\sigma/m$ via the relativistic kinetic transport relation:
    $$\tau_R(\mathbf{x}) = \frac{1}{c_{\mathrm{AW}}\, n_{\mathrm{LRF}}(\mathbf{x})\, (\sigma/m)\, \bar{v}_{\mathrm{rel}}(T_{\mathrm{LRF}})},$$
    where $n_{\mathrm{LRF}} = -u_\mu J^\mu$ is the Landau–Lifshitz rest-frame mass density, $\bar{v}_{\mathrm{rel}}(T)$ is the thermal-averaged Møller speed (exact relativistic Israel/Synge formula $\bar{v}_{\mathrm{rel}} \approx \sqrt{16 T/(\pi m)}$ non-relativistically, saturating smoothly toward $\sqrt{2}$ ultrarelativistically), and $c_{\mathrm{AW}} = \frac{2}{3}$ matches the exact shear viscosity / thermal conductivity Chapman–Enskog coefficient of hard-sphere isotropic scattering! This guarantees a **1-to-1 physical calibration between Monte Carlo binary SIDM and deterministic/hybrid AP Max-Entropy Anderson–Witting**!

### 3.5 Mandatory Diagnostics & Acceptance Criteria for `SIDM-3D`

Every `SIDM-3D` run must harvest the following time series into `campaigns/data/sidm_3d_<run_id>.json` / `.csv`:
1. **Gravothermal & Collapse Evolution:** $\alpha_c(t)$, $\rho_c(t)/\rho_c(0)$, core radius $r_c(t)$ (half-central-density radius), mass-quantile radii $r_{10}, r_{25}, r_{50}, r_{75}, r_{90}(t)$, apparent horizon formation time $t_{\mathrm{BH}}(\sigma/m)$ (proving the classic U-shaped gravothermal collapse curve: $t_{\mathrm{BH}} \to \infty$ as $\sigma/m \to 0$ and increases again as $\mathrm{Kn}_c \ll 1$, with minimum near $\mathrm{Kn}_c \sim 1$!), final $M_{\mathrm{AH}}/M$, and dimensionless spin $\chi_{\mathrm{AH}}$.
2. **Thermodynamic & Kinetic Verification (Gavassino / AP Max-Entropy Checks):**
   - Total kinetic entropy $\mathcal{S}(t)$ and per-step collisional entropy production $\Delta\mathcal{S}_{\mathrm{coll}} \ge 0$ (exact discrete $H$-theorem: zero violations across all steps);
   - Per-step 4-momentum & canonical energy conservation defect $|\Delta P_\mu| / P_0 \le 10^{-14}$ (AP Max-Entropy Newton residual and `coll_energy = particle` pair defect);
   - Local relativistic Maxwell–Jüttner departure norm $\delta_{\mathrm{MJ}}(t)$ and radial/tangential velocity anisotropy $\beta_{\mathrm{anis}}(r, t) = 1 - (\sigma_\theta^2 + \sigma_\phi^2)/(2\sigma_r^2)$;
   - Strict positivity ($\min f \ge 0$, $\min W \ge 1$) and causality ($\max |v_{\mathrm{Eul}}|_\gamma < 1$).
3. **3D Non-Axisymmetric Signatures:**
   - Principal axis ratios $b/a(t)$ and $c/a(t)$ of the particle mass quadrupole tensor $I_{ij}$ inside $r_{50}$ (demonstrating collisional sphericalization with increasing $\sigma/m$ vs. persistent triaxiality at $\sigma/m = 0$);
   - Quadrupole gravitational-wave modes $\Psi_4^{2m}(t)$ at $R_{\mathrm{ext}} = 30M, 50M$;
   - Z4c constraint norms $\|\mathcal{H}\|_{2, r<12M}$, $\|\mathcal{M}\|_{2, r<12M}$ and total ADM/rest-mass budget.

---

## 4. 8x B200 GPU Throughput & Scaling Specification (for `@gpu-runs`)

To measure strong and weak scaling of the variational NRPIC + EMV + SIDM solver on `gb211` (8x NVIDIA B200, CUDA-aware MPI):
- **Strong scaling:** Fixed $N_p = 10^6$ particles on ST $y_c = 0.819$ ($128^3$ root + 2 SMR levels, $\Delta x = M/2$ in $[-32M, 32M]^3$, 50 steps) across $N_{\mathrm{GPU}} \in \{1, 2, 4, 8\}$, recording particles/s, zone-updates/s, Kokkos kernel breakdown (push / ITD deposit / AP-AW collide / Z4c RHS / DEC Maxwell / MPI exchange), and single-GPU vs. 8-GPU bit-level/roundoff parity ($\le 10^{-13}$).
- **Particle scaling ($10^5\text{--}10^6+$):** Fixed 8-GPU mesh at $N_p \in \{10^5, 2.5\times 10^5, 5\times 10^5, 10^6, 2\times 10^6\}$ comparing Standard Wu & Most vs. Variational B-spline ITD + Picard-GLRK + AP Max-Entropy SIDM + DEC Maxwell overhead.
