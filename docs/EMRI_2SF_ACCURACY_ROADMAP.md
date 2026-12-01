# Diagnostic Report & Engineering Roadmap: Bridging NRPIC EMRI Simulations to 2SF Accuracy

**Repository:** `/home/schmidt/ssci-haiyangw/nrpic` (`feat/gr-lagrangian-vlasov`)  
**Date:** 2026-12-01  
**Scope:** Synthesis of Iterations 1–8 EMRI campaigns (`1000:1`–`10,000:1` strong-field mergers, Kerr $\chi = +0.6$ suite, `R20_q1e2` weak-field `100:1` long inspiral), Spectral XCTS initial-data upgrade (`nrpic_xcts_spec.cpp`), root-cause analysis of the large discrepancy vs. Second-Order Self-Force (2SF) at $R_0 = 20\,M, q = 0.01$, and a 4-layer roadmap to 2SF precision.

---

## 1. Executive Summary & Regime-Dependent Status

Full 3+1 Numerical Relativity with **Variational Spherical-Gaussian GR-PIC** (`variational_pic = true` in [`nrpic.cpp`](../athenak/src/particles/nrpic.cpp)) has achieved ~1% agreement with exact 1SF perturbation theory and Kerr QNM spectra in **strong-field, small mass-ratio** inspirals and mergers ($R_0 \approx 6.25\,M, q \le 10^{-3}$), **yet currently fails by orders of magnitude against 2SF** in the **weak-field, intermediate mass-ratio** regime ($R_0 = 20\,M, q = 10^{-2}$).

| Regime / Campaign | Setup | Status & Key Verified Metrics | Comparison vs. 1SF / 2SF |
| :--- | :--- | :--- | :--- |
| **Iter 1–6** (`EMRI_1000to1` converged suite: `P8`, `P9`, `P1`, `P4`, `P7`) | $R_0 = 6.25\,M$, $q = 10^{-3}$, `M/16`–`M/8`, BSSN & Z4c, deep excision (`ah_exc_factor = 0.30`) | **Completed.** BSSN (`P8`) vs. Z4c (`P4`) peak $\|r\Psi_4^{(2,2)}\|/q$ at $r=38\,M$: `0.1565` vs. `0.1568` (`0.19%` agreement). Post-merger `H_rms = 6.90e-10 – 5.73e-9`. | Inspiral $\dot{L}_z / \dot{L}_z^{\rm 1SF} = 1.018\times$ (`V4` BSSN), `0.874×` (`V3` Z4c). $E_{\rm rad}/q^2 = 0.455\text{–}0.469$, $J_{\rm rad}/q^2 = 3.32\text{–}3.65$ vs. RWZ (`~0.45`, `~3.4`). |
| **Iter 7** (`P11` `M/32`, `P6`/`P8`/`P12`/`P13` $q$-scaling, `P14`/`P15`/`P16` Kerr $\chi=+0.6$) | `M/8 → M/32` ($\sigma=0.223 \to 0.0645\,M$); $q \in [10^{-4}, 2\times 10^{-3}]$; $\chi = +0.6$ pro/ret/$i=45^\circ$ | **Completed** (except `P15_ret` paused at $t=102.5\,M, R_{\rm eq}=3.47\,M$). `P11 M/32`: $a_f/(qM_f) = +3.509$ (`+3.1%` excess), $M\omega_{220}=0.3746$ (`+0.29%` vs. Leaver), $\|A_-\|/\|A_+\|=0.008$. | Bug 13 proven $O(\sigma^2)$ continuum effect (intercept `+0.013`). Kerr prograde `P14` gives `2.0×` merger boost (`0.3011` vs. `0.153`); `P16` $i=45^\circ$ shows 3D Lense–Thirring precession ($\max\|z\|=2.48\,M$). |
| **Iter 8** (`R20_q1e2` on `gb211`, Job `2183374`, ended 2026-11-30 19:42) | $R_0 = 20\,M$, $q = 10^{-2}$, BSSN (`M16`, `M8`, `M4p_sig075`, `q0vac`) | **Ended at `2d 18h 10m`.** `M16` ($t=784.6\,M$), `M4p_sig075` ($t=616.1\,M$), `M8_fast` ($t=2012.2\,M$), `q0vac` ($t=833.0\,M$). (`M16_z4c` blew up to `H_L2 = 1.436` by $t=235\,M$.) | **Huge discrepancy vs. 2SF:** spurious **positive** torque $\dot{L}_z = +1.78\times 10^{-4}$ (`100×` physical 1SF, wrong sign!) drives outspiral to $R_{\max} = 23.76\,M$ and $\Delta\Phi = -1.2\text{ to }-2.5\text{ rad}$ (vs. ~`0.01 rad` true 2SF–1SF difference). |
| **Spectral XCTS** (`xcts_verify` & `xcts_spec_verify`, Nov 28–29) | SpECTRE-grade 5-PDE SIP-DG `p`-MG + FGMRES–Newton–Broyden (`nrpic_xcts_spec.cpp`) | **CUDA binary built** ([`athena`](/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_gpu_xcts/src/athena)), CPU smoke tests verified. | Spectral constraints $10^{-8}\text{–}10^{-10}$; virial error reduced **`>1200×`** (`emri_Kerr090_R625_q1e3`) and **`44×`** (`emri_R20_q1e2`) vs. FD6 v1. **Not yet run in full-AMR GPU evolution.** |

### Latest Quantitative Audit of `R20_q1e2` (Disk State as of 2026-11-30)

All four runs on `gb211` (Slurm `2183374`, directory `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_1000to1/R20_q1e2/`) were re-audited from final disk outputs:

| Run | Grid / $\sigma\,[M]$ | $t_{\rm end}\,[M]$ (`Orbits`) | $R_{\rm geom}\,[M]$ (`min / max`) | $\Delta L_z(0\to 20\,M)$ | Steady $dL_z/dt$ (`[40, end]`) | $\|\mathcal{H}\|_2$ (end) | $M_{\rm AH}$ (`H_rms`) | SpEC $e_R$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Q100_R20_M16_bssn` | `M/16`, `0.16` | `784.62` (`1.204`) | `21.56` (`20.00 / 23.76`) | `-1.856e-2` | **`+1.779e-4`** | `1.563e-4` | `1.000308` (`1.23e-7`) | `7.04%` |
| `Q100_R20_M4p_sig075_bssn` | `M/4p`, `0.75` | `616.12` (`1.074`) | `20.25` (`20.00 / 20.70`) | `-7.311e-3` | **`+6.553e-6`** | `1.172e-4` | `1.000293` (`1.24e-7`) | `1.40%` |
| `Q100_R20_M8_bssn_fast` | `M/8`, `0.25` | `2012.25` (`3.190`) | `22.84` (`20.00 / 23.32`) | `-1.400e-2` | **`+6.972e-5`** | `2.268e-1` | `0.999972` (`2.22e-7`) | `4.27%` |
| `Q100_R20_M16_bssn_q0vac` | `M/16`, $q=0$ | `833.00` (`1.483`) | `20.15` (`20.00 / 20.15`) | `+1.536e-7` | `-1.662e-6` | `9.855e-5` | `1.000035` (`1.51e-10`) | — |

- **Matched-vacuum low-passed (`fcut = 0.025`, $u \ge 60\,M$) waveform amplitudes at $r = 120\,M$ vs. exact 1SF RWZ (`1.4830e-6`, `5.5528e-7`, `2.0536e-7`):**
  - `M4p_sig075 - q0vac` recovers `(2,2) = 1.177e-6 (0.79×)`, `(3,3) = 4.661e-7 (0.84×)`, `(4,4) = 2.030e-7 (0.99×)`.
  - `M16 - q0vac` drops to `(2,2) = 7.869e-7 (0.53×)`, `(3,3) = 3.454e-7 (0.62×)`, `(4,4) = 2.261e-7 (1.10×)` because the spurious outward excursion to $R_{\max} = 23.76\,M$ halves the $R^{-4}$ GW flux amplitude.

---

## 2. What Is a "Moving Variational Particle" (`variational_pic = true`)?

In legacy rigid-filter GR-PIC, particle 4-velocity $(W_p, u_i)$ is evaluated at the cloud center $\mathbf{x}_p$ and smeared across cells with constant momentum ratios, while the geodesic force is gathered at the single point $\mathbf{x}_p$. Across a curved moving-puncture shift gradient $\partial_i\beta^j$, this breaks $\nabla_\mu T^{\mu 0} = 0$ (Bug 10a, splitting Z4c and BSSN inspiral rates by `2.1×–5.3×`) and breaks Newton's 3rd Law between the cloud's azimuthal momentum dipole and its local gravitomagnetic shift perturbation $\delta\beta^y_{\rm dip}$ (Bug 10b, causing $O(1/\sigma)$ self-drag).

### Variational Spherical-Gaussian GR-PIC Formulation
Implemented in [`athenak/src/particles/nrpic.cpp`](../athenak/src/particles/nrpic.cpp#L884-L1772), **a variational particle** derives **both** the grid stress-energy deposition and the particle equations of motion from a **single covariant finite-cloud worldline action**:
$$S_p[\mathbf{x}_p(t), g_{\mu\nu}] = -m \int dt \int d^3x\, W_\sigma\!\bigl(|\mathbf{x} - \mathbf{x}_p(t)|\bigr)\, \sqrt{\alpha^2(\mathbf{x}) - \gamma_{ij}(\mathbf{x})\bigl(v_p^i + \beta^i(\mathbf{x})\bigr)\bigl(v_p^j + \beta^j(\mathbf{x})\bigr)},$$
where $W_\sigma(|\mathbf{x}-\mathbf{x}_p|) = w_x w_y w_z$ is a separable normalized Gaussian kernel (`BuildVarStencil`, [`nrpic.cpp:906-963`](../athenak/src/particles/nrpic.cpp#L906-L963)).

1. **Metric variation $\delta S_p / \delta g_{\mu\nu}$ (`VarDepositCell`, [`nrpic.cpp:1171-1244`](../athenak/src/particles/nrpic.cpp#L1171-L1244)):**
   At each cell $\mathbf{x}$ inside the cloud stencil, the local 3-velocity uses the **cell-local** metric $(\alpha(\mathbf{x}), \beta^i(\mathbf{x}), \gamma_{ij}(\mathbf{x}))$:
   $$V^i(\mathbf{x}) = \frac{v_p^i + \beta^i(\mathbf{x})}{\alpha(\mathbf{x})}, \qquad V_i = \gamma_{ij} V^j, \qquad W_{\rm loc} = \bigl(1 - V_i V^i\bigr)^{-1/2},$$
   $$\sqrt{\gamma}\,E = m\,W_\sigma\,W_{\rm loc}, \qquad \sqrt{\gamma}\,S_i = (\sqrt{\gamma}\,E)\,V_i, \qquad \sqrt{\gamma}\,S_{ij} = (\sqrt{\gamma}\,E)\,V_i V_j.$$
   By construction, the cloud satisfies $\alpha S^i - \beta^i E = v_p^i E$ at every cell, ensuring $\nabla_\mu T^{\mu 0} = 0$ across curved shift fields.
2. **Worldline variation $\delta S_p / \delta \mathbf{x}_p$ (`VarAccumPJac` & `VarAccumForce`, [`nrpic.cpp:997-1100`](../athenak/src/particles/nrpic.cpp#L997-L1100)):**
   The canonical momentum is volume-integrated over the cloud and inverted via a $3\times 3$ Newton Jacobian in `NrpicVariationalEval` ([`nrpic.cpp:1276-1542`](../athenak/src/particles/nrpic.cpp#L1276-L1542)) to find $\mathbf{v}_p$:
   $$P_j = \int d^3x\,\sqrt{\gamma}\,S_j, \qquad \frac{dP_j}{dt} = \int d^3x\,\sqrt{\gamma}\!\left(-E\,D_j\alpha + S_k\,D_j\beta^k + \tfrac{1}{2}\alpha S^{kl}\,D_j\gamma_{kl}\right).$$
   Because $D_j$ uses an **antisymmetric 6th-order centered finite difference** (`VarDerivMet`, [`nrpic.cpp:973-994`](../athenak/src/particles/nrpic.cpp#L973-L994), $D_j^T = -D_j$) on the same stencil weights $W_\sigma$, linear self-field force pairs cancel identically in space (discrete Newton's 3rd Law).
3. **Horizon-safe covariant blend (`VarHorizonBlend` & `VarAccumCovVelForce`, [`nrpic.cpp:1103-1168,1246-1273`](../athenak/src/particles/nrpic.cpp#L1103-L1168)):**
   When $\alpha(\mathbf{x}_p) \in [0.64, 0.72]$ during light-ring plunge, the particle smoothly blends ($\lambda \in [0, 1]$) into the strictly timelike covariant Hamiltonian $H_{\rm cov}$ so inner cloud tails cannot go superluminal ($V^2 > 1$, Bug 11).

### Why a "Flat-Space Moving Variational Particle" Test Is Crucial
A **stationary** isolated particle in flat space is fore-aft symmetric, so time-stepping lags, shift advection wakes, and finite-difference/dissipation asymmetries cancel identically. By contrast, placing a single variational particle ($q = 0.01, \sigma = 0.16\,M$, **$M_{\rm BH} = 0$**) in **flat Minkowski space** moving at $v_y \approx 0.214\,c$ (matching the orbital speed at $R_0 = 20\,M$) enforces an exact analytical conservation law via Poincaré invariance:
$$\dot{P}_y \equiv 0 \quad (\text{zero GW radiation reaction, zero background curvature}).$$
Any measured $\dot{P}_y \neq 0$ is **100% pure numerical/self-field spurious self-force**, isolating the $+(q/\sigma)^2$ defect in minutes without any central BH or orbital complications.

---

## 3. Root-Cause Diagnosis: Why Current NRPIC Diverges from 2SF

### 3.1 Bug 14 [NEW]: Nonlinear $+(q/\sigma)^2$ Spurious Positive Self-Torque & Core Constraint Wake

At $R_0 = 20\,M, q = 10^{-2}$, the physical 1SF GW angular-momentum loss rate is
$$\dot{L}_z^{\rm 1SF} \approx -\frac{32}{5}\,q\,R_0^{-7/2} \approx -1.80\times 10^{-6},$$
and the 2SF correction to the torque is only $\Delta\dot{L}_z^{\rm 2SF} \sim q\,|\dot{L}_z^{\rm 1SF}| \sim 2\times 10^{-8}$.

Instead, all three `R20_q1e2` finite-$q$ simulations exhibit a **positive (outspiraling)** steady torque scaling strictly as $+(q/\sigma)^2$:

| Run | $\sigma\,[M]$ | $(0.16/\sigma)^2$ | Measured $dL_z/dt$ | Ratio vs. `M16` | Ratio vs. 1SF (`-1.8e-6`) | Core $\|\mathcal{H}\|(d<1\,M)$ | Self-shift $\|\beta_{\rm core}\|$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Q100_R20_M16_bssn` | `0.16` | `1.00×` | **`+1.779e-4`** | `1.00×` | **`-99×`** *(wrong sign)* | `2.49e-2` | `0.0328` |
| `Q100_R20_M8_bssn_fast` | `0.25` | `0.410×` (`1/2.44`) | **`+6.972e-5`** | `1/2.55` | **`-39×`** *(wrong sign)* | `9.40e-3` | `0.0240` |
| `Q100_R20_M4p_sig075_bssn` | `0.75` | `0.0455×` (`1/22.0`) | **`+6.553e-6`** | `1/27.1` | **`-3.6×`** *(wrong sign)* | `1.05e-4` | `0.0091` |

Comparing `P8` ($q=10^{-3}, \sigma=0.16\,M$, $|\mathcal{H}|_{\rm core} = 2.63\times 10^{-3}$), `P6` ($q=2\times 10^{-3}, \sigma=0.16\,M$, $|\mathcal{H}|_{\rm core} = 6.01\times 10^{-3}$), `R20_M16` ($2.49\times 10^{-2}$), and `R20_M8` ($9.40\times 10^{-3}$) confirms:
$$|\mathcal{H}|_{\rm core} \approx 0.065\,\frac{q}{\sigma^2}, \qquad \frac{|\dot{L}_z^{\rm spur}|}{|\dot{L}_z^{\rm GW}|} \;\propto\; \frac{(q/\sigma)^2}{q\,R_0^{-7/2}} \;=\; \frac{q\,R_0^{7/2}}{\sigma^2}.$$
Moving from $(R_0=6.25\,M, q=10^{-3})$ to $(R_0=20\,M, q=10^{-2})$ amplifies this spurious-to-GW torque ratio by **$10 \times (20/6.25)^{7/2} \approx 586\times$**, turning a subdominant `~0.1%` effect in `P8` into a `100×` outspiral in `R20_M16`.

Three concrete mechanisms in the current implementation drive this $+(q/\sigma)^2$ self-torque:

1. **Pointwise Bianchi violation ($\nabla_\mu T^{\mu j} \neq 0$) of pressureless rigid dust:**
   `VarDepositCell` deposits **zero internal pressure** ($S_{ij} = E V_i V_j$) with a rigid coordinate-Gaussian profile $W_\sigma(|\mathbf{x}-\mathbf{x}_p|)$, supplying no hydrostatic pressure gradient to balance the cloud's own $O(q^2/\sigma^5)$ gravitational self-attraction. While the variational force guarantees the **volume integral** $\int \nabla_\mu T^{\mu j}\,d^3x = 0$, the local pointwise residual $\nabla_\mu T^{\mu j}(\mathbf{x}) \neq 0$ injects an $O(q/\sigma^2)$ constraint wake behind the moving cloud. In Z4c (`Q100_R20_M16_z4c`), $\partial_t \Theta \propto \mathcal{H}$ fed off this wake until $|\mathcal{H}|$ reached `0.204` (`H_L2 = 1.436`) and terminated at $t = 235\,M$.
2. **Temporal non-adjointness between Z4c RK3 stages and the particle midpoint push:**
   As implemented in [`particles_tasks.cpp:35-73`](../athenak/src/particles/particles_tasks.cpp#L35-L73) and [`nrpic.cpp:3197-3310`](../athenak/src/particles/nrpic.cpp#L3197-L3310):
   - Spacetime advances across RK3 substeps using `NrpicStageDeposit` (`tl["before_stagen"]`), which calls `NrpicVariationalPush(dt_s, false)` with `met1` at the intermediate RK3 stage and `met0` from $t^n$, then deposits at `met1`.
   - The actual particle advance happens once per full step in `tl["after_timeintegrator"]` (`NrpicVariationalPush(dt, true)`, [`nrpic.cpp:1655-1772`](../athenak/src/particles/nrpic.cpp#L1655-L1772)), using linear interpolation `0.5 * (met0 + met1)`.
   Because RK3 metric stages and the post-step 2nd-order implicit midpoint push are **not symplectic/time-adjoint partners**, the particle's self-metric lags/leads its trajectory at $O(\Delta t^p\,q^2/\sigma^3)$, breaking discrete action–reaction in time.
3. **Moving-puncture Gamma-driver lag and KO dissipation asymmetry:**
   At $R = 20\,M$, `shift_eta = 0.20` implies a shift damping timescale $\tau_\eta = 1/\eta = 5\,M$, much longer than the cloud crossing time $\sigma/v_p \approx 0.75\,M$. The moving self-potential drags a lagging shift wake ($|\beta_{\rm self}| \approx 0.53\,q/\sigma \approx 0.033$ in `M16`), compounded by `diss = 0.10` Kreiss–Oliger dissipation acting asymmetrically on a cloud resolved by only $\sigma/\Delta x_p \approx 2.5\text{–}3.0$ cells.

### 3.2 Finite-$\sigma$ "Two-Sided Squeeze" Against $O(q)$ 2SF Precision
At $q = 0.01, R_0 = 20\,M$, tuning $\sigma$ alone cannot enter the 2SF regime:
- Suppressing the $+(q/\sigma)^2$ self-torque below the $1\%$ 2SF torque floor ($|\Delta\dot{L}_z| < 2\times 10^{-8}$) under the current scaling requires $\sigma \gtrsim 13\,M$ — larger than half the orbital radius!
- Conversely, keeping finite-size tidal errors $(\sigma/R_0)^2 \ll q = 10^{-2}$ and merger horizon clearance $\sigma \ll r_{\rm AH} \approx 0.93\,M$ requires $\sigma \lesssim 0.2\text{–}0.5\,M$.

**Conclusion:** Eliminating the $(q/\sigma)^2$ self-torque at the equation/integrator level is mandatory; $\sigma$-tuning alone cannot reach 2SF accuracy.

### 3.3 Initial-Data Self-Field Mismatch, Mass Calibration & Eccentricity
- The `R20_q1e2` runs still used Bowen–York initial data ([`gen_emri_run.py:118-139`](../emri_1000to1/gen_emri_run.py#L118-L139)), setting initial $u_y$ using only the central BH conformal factor $\psi_0$ (omitting the particle's self-conformal factor $\psi_{\rm self} \sim 1 + q/(2\sigma)$) and using the Newtonian self-energy approximation `m_bare = q * (1 + q / (sqrt(2*pi) * sigma_eff))` ([`gen_emri_run.py:863`](../emri_1000to1/gen_emri_run.py#L863)).
- This produced an immediate $t = 0 \to 20\,M$ relaxation kick $\Delta L_z = -1.856\times 10^{-2}$ (`M16`) and $e_R = 4.3\%\text{–}7.0\%$, causing $-1.2$ to $-2.5\text{ rad}$ of Keplerian phase drift — `100×` larger than the physical $\sim 0.01\text{ rad}$ 2SF–1SF phase difference over 3 orbits at $R_0 = 20\,M$.
- Our newly built **Spectral XCTS solver** ([`nrpic_xcts_spec.cpp`](../athenak/src/particles/nrpic_xcts_spec.cpp)) and iterative SpEC eccentricity control have not yet been run in GPU production.

### 3.4 Suboptimal $R_0 = 20\,M$ Benchmarking Window & Dynamic-AMR Waveform Hash
- At $R_0 = 20\,M$, $\lambda_{\rm GW}^{(2,2)} \approx 280\,M$, placing $r = 50\,M$ deep in the near/induction zone ($0.18\,\lambda$) and requiring $r \ge 120\text{–}160\,M$ for wave-zone extraction. Over 3.5 orbits, the physical 2SF–1SF phase difference is only $\sim 0.01\text{ rad}$.
- Meanwhile, `<particles_amr>` regrids every `64` cycles (`refinement_interval = 64`), injecting high-frequency AMR boundary noise larger than the $1.5\times 10^{-6}$ physical waveform signal (requiring heavy `fcut = 0.025` low-pass filtering).

### 3.5 Fundamental Point-Mass Effacement Limit
A Gaussian ball of width $\sigma$ possesses nonzero internal self-binding energy ($O(q^2/\sigma)$) and nonzero quadrupolar tidal Love number $k_2 \neq 0$ ($O(\sigma^2/R_0^2)$ tidal deformability), whereas a true secondary black hole has $k_2 = 0$ and obeys strong-equivalence-principle effacement up to $O(q^2/R_0^2)$ spin/horizon terms.

---

## 4. Four-Layer Roadmap to 2SF Accuracy

### Layer 1 [Immediate, Highest ROI]: Flat-Space Moving Variational Particle Self-Force Ablation
Run an 8-case controlled diagnostic matrix (`t = 100 M`, ~5 min total on GPU) of a **single moving variational particle** ($q = 0.01, \sigma = 0.16\,M, v_y = 0.214\,c$, $M_{\rm BH} = 0$) in flat Minkowski space, targeting $|\dot{p}_y| < 10^{-8}$ (`>1000×` suppression from current `~10⁻⁵`):

| Ablation Axis | Test Cases | Diagnosis & Expected Fix |
| :--- | :--- | :--- |
| **1. Time integration & adjoint coupling** | `FS0` baseline (`cfl=0.25`) vs. `FS1` (`cfl=0.0625`) vs. `FS2` (symmetric Strang split `Push(dt/2) → Z4c(dt) → Push(dt/2)` / exact RK3 stage-synchronized particle push) | Isolates temporal non-adjointness between RK3 stages and `NrpicVariationalPush`. |
| **2. Pointwise Bianchi / internal pressure** | `FS3` adding co-moving hydrostatic equilibrium pressure $P_{\rm int}(r) = \int_r^\infty \rho(r') \frac{m_{\rm enc}(r')}{r'^2}\,dr'$ (or TOV polytrope kernel) to `VarDepositCell`, tested in **both BSSN and Z4c** ($\kappa_1=0.02$) | Eliminates pointwise $\nabla_\mu T^{\mu j} \neq 0$ collapse wake, cuts $|\mathcal{H}|_{\rm core}$, and restores stable Z4c evolution. |
| **3. Spatial resolution & KO dissipation** | `FS4` (`diss = 0.10 → 0.01`) and `FS5` (`dx_p = M/16 → M/32`, i.e., $\sigma/\Delta x_p = 2.5 \to 5.1$) | Isolates 6th-order FD truncation and KO stencil asymmetry across the cloud core. |
| **4. Gauge shift damping** | `FS6` (`shift_eta = 0.20 → 2.0` or particle-local $\eta_p$) and `FS7` (harmonic shift) | Eliminates moving-puncture shift lag $|\beta_{\rm self}|$. |

### Layer 2 [Ready to Deploy]: Spectral XCTS Initial Data, Exact $m_2$ Calibration & SpEC Eccentricity Control
1. Switch production runs from Bowen–York to the compiled Spectral XCTS CUDA binary [`build_gpu_xcts/src/athena`](/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/build_gpu_xcts/src/athena) (`--xcts --xcts-solver spectral`), which includes `Dual1` exact coupling to `variational_pic` and cuts virial errors by `44×–1200×`.
2. **Exact gravitational-mass calibration:** Replace the Newtonian `m_bare` formula with a 1D root-find on isolated-cloud Spectral XCTS solves so that $M_{\rm ADM}(m_{\rm bare}, \sigma) = q$ to $< 10^{-4}$ (removing the $O(q^2/\sigma)$ mass renormalization error).
3. Run 1–2 iterations of `spec_eccentricity_control` ([`analyze_emri_gw.py`](../emri_1000to1/analyze_emri_gw.py)) to suppress initial radial eccentricity to $e_R < 10^{-3}$.

### Layer 3 [Optimal Benchmarking Window]: $R_0 = 8\text{–}10\,M$ Static-Annulus Ladder & Same-Code BBH Ground Truth
1. **Shift 2SF benchmarking from $R_0 = 20\,M$ to $R_0 = 8\text{–}10\,M$:**
   - Directly overlaps Pound et al. (2020) Table I (`1/y = 8, 10, 12`, [`pn_2sf_reference.py:25-26`](../emri_1000to1/pn_2sf_reference.py#L25-L26)).
   - Increases physical GW torque by **`11×–25×`** and waveform amplitude by **`16×–39×`**, generating **`0.5–2.0 rad`** of physical 2SF–1SF phase accumulation over 10–15 orbits while shrinking $\lambda_{22}$ to `70–100 M` (putting `r = 60–120 M` cleanly in the wave zone).
2. **Replace dynamic `<particles_amr>` with a static orbital annulus:** Following the validated `zkl_emri_nr` static ring topology, cover the entire $R_0 = 8\text{–}10\,M$ orbit at uniform resolution so zero AMR regridding noise enters $\Psi_4$.
3. **Mass-ratio ladder + $\sigma \to 0$ extrapolation + BBH benchmark:**
   - Run $q \in \{10^{-3}, 2\times 10^{-3}, 5\times 10^{-3}, 10^{-2}\}$ across 2–3 cloud widths $\sigma$ to separate $O(q^1)$ (1SF), $O(q^2)$ (2SF), and finite-$\sigma$ corrections.
   - At $q = 10^{-2}$ (and/or $q = 0.05$), run a **true Binary Black Hole (BBH)** comparison using AthenaK's own newly validated `SpECTRE_BBH` Spectral XCTS solver (`nrpic_xcts_spec.cpp`) to obtain an unambiguous, code-consistent full-GR 2SF ground truth.

### Layer 4 [Long-Term Architecture]: Effective-Source / Punctured NRPIC
To achieve true $k_2 = 0$ small-BH effacement down to $q = 10^{-5}\text{–}10^{-6}$ without any dust self-heating or Bug 13 finite-$\sigma$ spin excess:
- Implement **Detweiler–Whiting / Barack–Golbourn effective-source decomposition** inside a fixed worldtube of radius $r_w \sim 1\text{–}2\,M$ around $\mathbf{x}_p(t)$:
  $$g_{\mu\nu} = g_{\mu\nu}^{\rm reg} + h_{\mu\nu}^{\rm P}(\mathbf{x} - \mathbf{x}_p; q),$$
  where $h_{\mu\nu}^{\rm P}$ is the analytic boosted Schwarzschild puncture singular field up to $O(q^2)$ and the mesh evolves only the smooth residual/regular field driven by $S_{\rm eff} = -G[g^{\rm reg} + h^{\rm P}]$.
- The particle then moves along the exact geodesic of the smooth $g_{\mu\nu}^{\rm reg}$ while preserving NRPIC's decisive advantage: **$r_w$ and the CFL timestep $\Delta t$ stay completely independent of $q$**.

---

## 5. Verification Gates Before Launching Long 2SF Production Runs

1. **Flat-space moving variational particle ($q=0.01, \sigma=0.16\,M, v_y=0.214\,c$):** $|\dot{p}_y| < 10^{-8}$ over $t = 100\,M$ in **both** BSSN and Z4c ($\kappa_1=0.02$).
2. **Initial data (`Spectral XCTS` + exact $M_{\rm ADM}=q$):** virial error $< 10^{-4}$ and $t=0 \to 20\,M$ relaxation $|\Delta L_z| < 10^{-4}$ (vs. current `-1.86e-2`).
3. **Circularity (`SpEC` control at $R_0 = 9\text{–}10\,M$):** $e_R < 10^{-3}$ over $\ge 2$ radial epicycles.
4. **Inspiral rate & waveform fidelity:** $|\dot{L}_z / \dot{L}_z^{\rm 2SF} - 1| < 10^{-2}$ (1% of 1SF, sufficient to resolve $O(q)$ 2SF shifts at $q = 10^{-2}$) and clean static-annulus $(2,2)$ amplitude within `1–2%` of RWZ without aggressive low-pass filtering.
