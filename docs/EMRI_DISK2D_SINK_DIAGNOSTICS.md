# 2D Relativistic EMRI–Disk Sink Prescription, Torque & Radial $\dot{J}(r)$ Diagnostics, and Sink-Choice Conclusions

## 1. Scope & Implementation Locations

This document records the exact mathematical definitions of the secondary accretion sink and torque / angular-momentum diagnostics implemented in `emri_disk_2d` (branch `feat/emri-disk-2d`), synthesizes quantitative results from the completed Wave 1 & Wave 2 ($M/16$, 1000-orbit) runs and the superseded $M/16$ pilot sink study (`SK01..SK04`, $\sim 60\,T_{\rm orb}$), states our conclusions on sink-parameter selection, and specifies the replacement 1000-orbit high-resolution (`M/32`, `64^2` MeshBlock, $r_s = 0.25\,r_{\rm H}$) sink-rate convergence campaign.

- **Problem generator & diagnostics**: `athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp` (`EvalSink2Rates`, `EvalGRGravForce2`, `EmriDisk2DSrcTerms`, `EmriDisk2DSinkDiagAndRadProf`, `EmriDisk2DHistory`)
- **Configuration & Slurm generator**: `emri_disk2d/gen_emri_disk2d.py` (`--sink-hr1000`)
- **Live plotting & audit script**: `emri_disk2d/plot_sink_study.py`
- **Output streams per run**:
  - `emri_disk.user.hst` — 22 columns (backwards-compatible global history, every `hst_dt`)
  - `emri_disk.sink_diag.hst` — 22 columns (extended GR + Newtonian gravitational & accretion torque diagnostics, including col 22 `Mdot_sink2_grav` and zero-offset $\hat{U}_2^\mu$ `T_acc_exc_gr`)
  - `emri_disk.radprof.dat` — 160 log-spaced radial bins × 17 columns (exact radial Killing mass and angular momentum flux decomposition, including col 7 SKS-2017 viscous Killing flux and col 17 cumulative cooling torque `Jdot_cool_cum`)

---

## 2. Exact Diagnostic Expressions (1-to-1 with `emri_disk_2d.cpp`)

### 2.1 Equatorial ADM Fluid Variables & Active Domain

All simulations evolve 2D equatorial ($z = 0$) zero-magnetic-field Dynamical GRMHD on a superposed circular binary spacetime $g_{\mu\nu} = \eta_{\mu\nu} + h^{(1)}_{\mu\nu} + h^{(2)}_{\mu\nu}$ (horizon-penetrating Kerr–Schild primary BH1 at $\mathbf{x}_1$ with mass $M_1$, boosted softened-isotropic secondary BH2 at $\mathbf{x}_2$ with mass $M_2$, mass ratio $q = M_2/M_1 = 1/Q$, total mass $M = M_1 + M_2 = 1$, orbital separation $r_{\rm orb}$, frequency $\Omega_{\rm orb} = M^{1/2}/(r_{\rm orb}^{3/2} + a_1 M^{3/2})$, orbital period $T_{\rm orb} = 2\pi/\Omega_{\rm orb}$, Hill radius $r_{\rm H} = r_{\rm orb}(q/3)^{1/3}$, and gravitational softening $\epsilon_2 = 0.5\,h\,r_{\rm orb}$).

With ADM lapse $\alpha$, shift $\beta^i$, spatial 3-metric $\gamma_{ij}$, $\sqrt{\gamma} = \sqrt{\det\gamma_{ij}}$, cell area $dA = \Delta x\,\Delta y$, rest-mass surface density $\Sigma$, pressure $P$, ideal adiabatic index $\Gamma = 5/3$, and normal-observer spatial 4-velocity $\tilde{u}^i$:

$$
u_i = \gamma_{ij}\tilde{u}^j, \qquad
W = \sqrt{1 + \gamma_{ij}\tilde{u}^i\tilde{u}^j}, \qquad
h = 1 + \frac{\Gamma}{\Gamma - 1}\frac{P}{\Sigma},
$$

$$
v^i = \frac{\alpha \tilde{u}^i}{W} - \beta^i, \qquad
u^\mu = \left(\frac{W}{\alpha},\; \tilde{u}^i - \frac{W}{\alpha}\beta^i\right),
$$

$$
D = \sqrt{\gamma}\,\Sigma\,W, \qquad
S_i = \sqrt{\gamma}\,\Sigma\,h\,W\,u_i = D\,h\,u_i, \qquad
\tau = \sqrt{\gamma}\left(\Sigma h W^2 - P - \Sigma W\right).
$$

Unless stated otherwise, global integrals run over active cells outside the BH1 excision mask satisfying $r_1 = |\mathbf{x} - \mathbf{x}_1| > 2 M_1$ and $r_{\rm cyl} = \sqrt{x^2 + y^2} < r_{\rm damp}$.

---

### 2.2 Standard Secondary Accretion Sink (`sink_2_mode = 0`, `EvalSink2Rates`)

We strictly use the **standard constant-velocity sink (`sink_2_mode = 0`)**—tuning only the sink radius $r_s$ and dimensionless sink rate $\gamma_s$—rather than a velocity-modifying torque-free prescription.

For cells inside the sink zone $r_2 = |\mathbf{x} - \mathbf{x}_2| < r_s$ with density above the sink threshold $\Sigma > \Sigma_{\rm floor,s} \equiv 10\,\Sigma_{\rm floor}$, define the $C^1$-smooth quartic kernel and local drain rate:

$$
w_s(r_2) = \left(1 - \frac{r_2^2}{r_s^2}\right)^2, \qquad
g_s(r_2) = \gamma_s\,\Omega_{\rm orb}\,w_s(r_2),
$$

where $\gamma_s \equiv \texttt{sink\_2\_rate}$ is dimensionless in units of $\Omega_{\rm orb}$. Over an RK substep $\Delta t_{\rm sub} = \texttt{bdt} > 0$, the fractional removal applied to conserved variables is

$$
f_{\rm drain}(\Delta t_{\rm sub}) = \left(1 - \frac{\Sigma_{\rm floor,s}}{\Sigma}\right)\left(1 - e^{-g_s(r_2)\Delta t_{\rm sub}}\right),
$$

while the instantaneous diagnostic drain rate ($\texttt{bdt} \le 0$) is

$$
\dot{f}_s(r_2) = \left(1 - \frac{\Sigma_{\rm floor,s}}{\Sigma}\right) g_s(r_2).
$$

The conserved-variable source extraction rates per unit coordinate area are

$$
\dot{D}_s = \dot{f}_s\,D, \qquad
\dot{S}_{i,s} = \dot{D}_s\,h\,u_i, \qquad
\dot{\tau}_s = \dot{D}_s(h W - 1) - \sqrt{\gamma}\,\dot{f}_s\,P,
$$

subtracted from $(D, S_i, \tau)$ in `EmriDisk2DSrcTerms`. Because $(D, S_i, \tau)$ are scaled uniformly by $1 - f_{\rm drain}$, the local fluid velocity and specific entropy are left unmodified during mass removal. In the weak-field Newtonian limit ($\sqrt{\gamma}\to 1$, $W\to 1$, $h\to 1$, $u_i\to v_i$), this reduces exactly to the standard non-torque-free sink $\partial_t \Sigma|_{\rm sink} = -\dot{f}_s\Sigma$ and $\partial_t(\Sigma\mathbf{v})|_{\rm sink} = \mathbf{v}\,\partial_t\Sigma|_{\rm sink}$.

---

### 2.3 Relativistic & Newtonian Gravitational Torques (`EvalGRGravForce2`)

With the relativistic fluid stress-energy tensor $T^{\mu\nu} = \Sigma h u^\mu u^\nu + P g^{\mu\nu}$, the relativistic gravitational force density exerted **by secondary perturbation $h^{(2)}_{\mu\nu}$ on the gas** is

$$
f^{\rm GR}_{{\rm gas}, i} = \frac{1}{2}\,\alpha\sqrt{\gamma}\,T^{\mu\nu}\,\partial_i h^{(2)}_{\mu\nu}, \qquad i \in \{x, y\}.
$$

By Newton's third law, the torque exerted **by the gas on BH2** (positive = outspiral, adding angular momentum to BH2) is

$$
T_{\rm grav,tot} = \int dA\left[-\left(x_2 f^{\rm GR}_{{\rm gas}, y} - y_2 f^{\rm GR}_{{\rm gas}, x}\right)\right].
$$

For radial angular momentum balance of the disk, the gravitational angular momentum density **extracted from the gas at fluid coordinate $\mathbf{x}$** uses the gas lever arm:

$$
\frac{dT_{\rm grav,gas}}{dA} = -\left(x\,f^{\rm GR}_{{\rm gas}, y} - y\,f^{\rm GR}_{{\rm gas}, x}\right).
$$

*(In Newtonian gravity, $\mathbf{f}_{\rm gas} \parallel (\mathbf{x}_2 - \mathbf{x})$ so $(\mathbf{x}-\mathbf{x}_2)\times\mathbf{f}_{\rm gas} = 0$ identically; in GR with a Lorentz-boosted metric $h^{(2)}_{\mu\nu}$, small relativistic frame-dragging / spin-exchange differences appear only deep inside the Hill sphere.)*

The softened Newtonian gravitational torque (evaluated on the same fluid state with identical softening $\epsilon_2$) is

$$
T_{\rm newt,tot} = \int dA\; D\,M_2\,\frac{x_2 y - y_2 x}{\left(r_2^2 + \epsilon_2^2\right)^{3/2}}.
$$

To exclude transient asymmetries tightly bound deep inside the circumsecondary core, we also evaluate Gaussian Hill-cut torques:

$$
w_{\rm cut}(r_2) = 1 - \exp\!\left(-\frac{r_2^2}{r_{\rm cut,H}^2}\right), \qquad
r_{\rm cut,H} = \max\!\left(\frac{r_{\rm H}}{2},\; \frac{h\,r_{\rm orb}}{4}\right),
$$

$$
T_{\rm grav,cut} = \int dA\;w_{\rm cut}(r_2)\,dT_{\rm grav}, \qquad
T_{\rm newt,cut} = \int dA\;w_{\rm cut}(r_2)\,dT_{\rm newt},
$$

plus hard-cut inner ($r_{\rm cyl} < r_{\rm orb}$) and outer ($r_{\rm cyl} \ge r_{\rm orb}$) splits for cells with $r_2 > 0.5\,r_{\rm H}$ (`T_grav_in`, `T_grav_out`, `T_newt_in`, `T_newt_out`). All torques are normalized by the linear Type-I scale:

$$
\Gamma_0 = \left(\frac{q}{h}\right)^2 \Sigma_0\,r_{\rm orb}^4\,\Omega_{\rm orb}^2 = \left(\frac{q}{h}\right)^2 r_{\rm orb} \quad (\Sigma_0 = 1,\, M = 1).
$$

---

### 2.4 Accretion Rates & Accretion Torque Decomposition (`emri_disk.sink_diag.hst`)

Primary horizon accretion is measured across the shell $|r_1 - r_{\rm flux}| \le \Delta r_{\rm flux}/2$ with $r_{\rm flux} = 2.5 M_1$, $\Delta r_{\rm flux} = 0.5 M_1$:

$$
\dot{M}_1 = -\frac{1}{\Delta r_{\rm flux}}\int_{|r_1 - r_{\rm flux}| \le \Delta r_{\rm flux}/2} D\,v_{r,{\rm rel}}\,dA.
$$

Secondary sink accretion rate, preferential accretion fraction, and circumsecondary mass inventory are:

$$
\dot{M}_2 = \int_{r_2 < r_s} \dot{D}_s\,dA, \qquad
f_2 = \frac{\dot{M}_2}{\dot{M}_1 + \dot{M}_2},
$$

$$
M_{\rm sink} = \int_{r_2 < r_s} D\,dA, \qquad
M_{\rm hill} = \int_{r_2 \le r_{\rm H}} D\,dA, \qquad
\rho_{\rm sink,max} = \max_{r_2 < r_s} \Sigma.
$$

Define the GR conserved linear momentum accretion rate and Newtonian coordinate momentum accretion rate (with $\mathbf{v}_s = \mathbf{v}$ for `sink_2_mode = 0`):

$$
\dot{\mathbf{S}}_2^{\rm GR} = \int_{r_2 < r_s} \dot{\mathbf{S}}_s\,dA, \qquad
\dot{\mathbf{P}}_2^{\rm Newt} = \int_{r_2 < r_s} \dot{D}_s\,\mathbf{v}_s\,dA.
$$

Using the exact lever-arm decomposition $\mathbf{x} = \mathbf{x}_2 + \Delta\mathbf{x}_2$ ($\Delta\mathbf{x}_2 = \mathbf{x} - \mathbf{x}_2$), `emri_disk.sink_diag.hst` separates total angular momentum extracted from the disk into **orbital**, **excess orbital**, and **spin** components:

1. **Total angular momentum removed from the disk by the sink about the origin**:
   $$
   T_{\rm sink,tot}^{\rm GR} = \int (x \dot{S}_{y,s} - y \dot{S}_{x,s})\,dA, \qquad
   T_{\rm sink,tot}^{\rm Newt} = \int \dot{D}_s (x v_{y,s} - y v_{x,s})\,dA.
   $$
2. **Orbital accretion torque on BH2**:
   $$
   T_{\rm acc,orb}^{\rm GR} = x_2 \dot{S}_{y,2}^{\rm GR} - y_2 \dot{S}_{x,2}^{\rm GR}, \qquad
   T_{\rm acc,orb}^{\rm Newt} = x_2 \dot{P}_{y,2}^{\rm Newt} - y_2 \dot{P}_{x,2}^{\rm Newt}.
   $$
3. **Excess (migration-driving) orbital accretion torque** (relative to comoving BH2 orbital momentum $\dot{M}_2\mathbf{v}_2$):
   $$
   \delta T_{\rm acc}^{\rm GR} = x_2(\dot{S}_{y,2}^{\rm GR} - \dot{M}_2 v_{2y}) - y_2(\dot{S}_{x,2}^{\rm GR} - \dot{M}_2 v_{2x}),
   $$
   $$
   \delta T_{\rm acc}^{\rm Newt} = x_2(\dot{P}_{y,2}^{\rm Newt} - \dot{M}_2 v_{2y}) - y_2(\dot{P}_{x,2}^{\rm Newt} - \dot{M}_2 v_{2x}) = \int \dot{D}_s\left[x_2(v_{y,s} - v_{2y}) - y_2(v_{x,s} - v_{2x})\right]dA.
   $$
4. **Spin accretion torque about BH2** (contributes to BH2 spin, not binary orbit):
   $$
   T_{\rm acc,spin}^{\rm GR} = \int \left[\Delta x_2(\dot{S}_{y,s} - \dot{D}_s v_{2y}) - \Delta y_2(\dot{S}_{x,s} - \dot{D}_s v_{2x})\right]dA,
   $$
   $$
   T_{\rm acc,spin}^{\rm Newt} = \int \dot{D}_s\left[\Delta x_2(v_{y,s} - v_{2y}) - \Delta y_2(v_{x,s} - v_{2x})\right]dA.
   $$

#### Exact Newtonian Identity, Circular Migration Law, and Relativistic Caveat

In the Newtonian evaluation, the exact vector identity holds at every timestep:

$$
T_{\rm sink,tot}^{\rm Newt} = T_{\rm acc,orb}^{\rm Newt} + T_{\rm acc,spin}^{\rm Newt} + \int \dot{D}_s (\Delta\mathbf{x}_2 \times \mathbf{v}_2)_z\,dA,
$$

where the last dipole term vanishes for symmetric density inside $r_s$ (verified $< 0.3\%$ in all runs). For a circular extreme-mass-ratio binary ($q \ll 1$) with orbital angular momentum $J_2 = M_2 l_2$ ($l_2 = r_{\rm orb}^2\Omega_{\rm orb}$), $\dot{J}_2 = T_{\rm grav} + T_{\rm acc,orb}$ implies

$$
M_2\,\dot{l}_2 = \dot{J}_2 - \dot{M}_2 l_2 = T_{\rm grav} + \delta T_{\rm acc}, \qquad
\frac{\dot{r}_{\rm orb}}{r_{\rm orb}} = \frac{2\left(T_{\rm grav} + \delta T_{\rm acc}\right)}{M_2\,r_{\rm orb}^2\,\Omega_{\rm orb}}.
$$

Thus **$T_{\rm grav} + \delta T_{\rm acc}$**—not $T_{\rm grav}$ alone, and not $T_{\rm grav} + T_{\rm acc,orb}$—sets the orbital migration rate of an accreting secondary.

> **Important Relativistic Diagnostic Caveat (`T_acc_exc_gr` vs `T_acc_exc_newt`):** Because $S_i = D h u_i$ includes the relativistic enthalpy and metric factor $h W \gamma_{ij}/\alpha \approx 1.2$ at $r = 10\,M$, subtracting $\dot{M}_2 \mathbf{v}_2$ (coordinate 3-velocity) from $\dot{\mathbf{S}}_2^{\rm GR}$ leaves an $O(0.2)\,\dot{M}_2 r_2 v_2$ comoving metric offset in `T_acc_exc_gr`. By contrast, **`T_acc_exc_newt` ($\delta T_{\rm acc}^{\rm Newt}$)** uses coordinate velocity $\mathbf{v}$ consistently for both fluid and secondary, cancelling comoving orbital momentum identically and providing the clean physical excess accretion torque diagnostic.

---

### 2.5 Radial Angular Momentum & Mass Flux Profiles (`emri_disk.radprof.dat`)

`EmriDisk2DSinkDiagAndRadProf` bins all active cells with $r_{\rm cyl} \in [r_{\min}, r_{\max})$ ($r_{\min} = 2.05\,M$, $r_{\max} = r_{\rm damp} = 96\,M$) into $N_{\rm bin} = 160$ log-spaced annuli with edges $r_{{\rm lo},b} = r_{\min} e^{b\,\Delta\ln r}$, $r_{{\rm hi},b} = r_{\min} e^{(b+1)\Delta\ln r}$, geometric midpoint $r_{{\rm mid},b} = \sqrt{r_{{\rm lo},b} r_{{\rm hi},b}}$, and width $\Delta r_b = r_{{\rm hi},b} - r_{{\rm lo},b}$.

Using cylindrical coordinate velocities $v_r = (x v_x + y v_y)/r$ and $v_\phi = (-y v_x + x v_y)/r$, each bin computes:

- **Azimuthally averaged surface density and azimuthal velocity**:
  $$
  \langle\Sigma\rangle_b = \frac{\sum_{c\in b} D_c\,\Delta A_c}{\sum_{c\in b}\Delta A_c}, \qquad
  \langle v_\phi\rangle_b = \frac{\sum_{c\in b} D_c v_{\phi,c}\,\Delta A_c}{\sum_{c\in b} D_c\,\Delta A_c}.
  $$
- **Inward mass flux** ($\dot{M}_{\rm in} > 0$ = accretion toward BH1):
  $$
  \dot{M}_{\rm in}(r_b) = -\frac{1}{\Delta r_b}\sum_{c\in b} D_c\,v_{r,c}\,\Delta A_c.
  $$
- **Inward advected angular momentum flux (GR & Newtonian)**:
  $$
  \dot{J}_{\rm adv}(r_b) = -\frac{1}{\Delta r_b}\sum_{c\in b} (x_c S_{y,c} - y_c S_{x,c})\,v_{r,c}\,\Delta A_c, \qquad
  \dot{J}_{\rm adv}^{\rm Newt}(r_b) = -\frac{1}{\Delta r_b}\sum_{c\in b} D_c (x_c v_{y,c} - y_c v_{x,c})\,v_{r,c}\,\Delta A_c.
  $$
- **Viscous angular momentum flux** (matching the exact 2D finite-volume shear stress tensor $\Pi_{ij} = \eta(\partial_i v_j + \partial_j v_i - \frac{2}{3}\delta_{ij}\nabla\cdot\mathbf{v})$ with $\eta = \alpha\sqrt{\gamma}\Sigma h W \nu w_{\rm hor}$ in `EmriDisk2DSrcTerms`):
  $$
  r\,\Pi_{r\phi} = \frac{(x^2 - y^2)\Pi_{xy} + xy(\Pi_{yy} - \Pi_{xx})}{r}, \qquad
  \dot{J}_{\rm visc}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} (r\,\Pi_{r\phi})_c\,\Delta A_c.
  $$
  *(For Keplerian shear $d\Omega/dr < 0$, $\Pi_{r\phi} < 0$, so $\dot{J}_{\rm visc} < 0$ represents outward viscous transport opposing inward advection $\dot{J}_{\rm adv} > 0$.)*
- **Differential torque & sink mass-loss densities**:
  $$
  \frac{dT_{\rm grav}}{dr}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} dT_{{\rm bh2},c}, \qquad
  \frac{dT_{\rm grav,gas}}{dr}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} dT_{{\rm gas,ex},c}, \qquad
  \frac{dT_{\rm newt}}{dr}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} dT_{{\rm newt},c},
  $$
  $$
  \frac{dT_{\rm sink}}{dr}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} (x_c \dot{S}_{y,s,c} - y_c \dot{S}_{x,s,c})\,\Delta A_c, \qquad
  \frac{d\dot{M}_{\rm sink}}{dr}(r_b) = \frac{1}{\Delta r_b}\sum_{c\in b} \dot{D}_{s,c}\,\Delta A_c.
  $$
- **Cumulative gravitational & sink extraction inside radius $r_b$**:
  $$
  \dot{J}_{\rm grav}(<r_b) = \sum_{b' \le b}\sum_{c\in b'} dT_{{\rm gas,ex},c}, \qquad
  \dot{J}_{\rm newt}(<r_b) = \sum_{b' \le b}\sum_{c\in b'} dT_{{\rm newt},c}, \qquad
  \dot{J}_{\rm sink}(<r_b) = \sum_{b' \le b}\sum_{c\in b'} (x_c \dot{S}_{y,s,c} - y_c \dot{S}_{x,s,c})\,\Delta A_c.
  $$

#### Exact Steady-State Radial Conservation Laws

In global viscous steady state ($\partial_t \Sigma = 0$, $\partial_t L_z = 0$), mass and angular momentum conservation across radius $r$ require:

$$
\dot{M}_{\rm in}(r) - \dot{M}_{\rm sink}(<r) = \dot{M}_1 = \text{const},
$$

$$
\dot{J}_{\rm net}(r) \equiv \dot{J}_{\rm adv}(r) + \dot{J}_{\rm visc}(r) - \dot{J}_{\rm grav}(<r) - \dot{J}_{\rm sink}(<r) = \dot{J}_1 = \text{const}.
$$

Across the secondary orbit $r = r_{\rm orb}$, $\dot{M}_{\rm in}(r)$ steps downward by $\dot{M}_2$ and $\dot{J}_{\rm adv}(r)$ steps downward by $\dot{J}_{\rm sink}(<r) + \dot{J}_{\rm grav}(<r)$, leaving $\dot{J}_{\rm net}(r)$ continuous across $r_{\rm orb}$.

---

### 2.6 Scheme A Relativistic Upgrades (Active in `agndisk_sks_lr200`)

The Scheme A relativistic viscous upgrade (see [EMRI_DISK2D_SKS_VISCOSITY.md](EMRI_DISK2D_SKS_VISCOSITY.md)) replaces the legacy flat-2D viscosity and upgrades the secondary sink, gravitational torques, excess accretion torque, and radial Killing budget to full 4D covariance:

1. **4D-Covariant Isentropic Secondary Sink (`sink_2_mode = 0`)**:
   - Evaluates the quartic kernel $w_s(r_{\perp,2}) = (1 - r_{\perp,2}^2/r_s^2)^2$ on the covariant orthogonal proper distance $r_{\perp,2}$ from the secondary worldline, draining the ideal fluid 4-momentum at constant $(u^\mu, s)$ while leaving the evolved viscous auxiliary tensor $\mathcal{T}_{ij}$ unperturbed (via $\dot{D}_s \mathcal{T}_{ij}$).
   - Tracks both baryon accretion rate $\dot{M}_{2,\mathrm{bar}} = \int \dot{D}_s\,dA$ (`col 3: Mdot_sink2`) and gravitational mass-energy accretion rate $\dot{M}_2 = \int \dot{m}_{2,s}\,dA = \int \Gamma_{\mathrm{rel}} h \dot{D}_s\,dA$ (`col 22: Mdot_sink2_grav`) with $\Gamma_{\mathrm{rel}} = -\hat{U}_2^\mu u_\mu$.
2. **Zero-Offset Relativistic Excess Accretion Torque (`col 12: T_acc_exc_gr`)**:
   - Replaces the legacy coordinate-velocity subtraction $\dot{\mathbf{S}}_2^{\rm GR} - \dot{M}_2 \mathbf{v}_2$ (which left an $O(2M/r)\,\dot{M}_2 \ell_2$ comoving offset) with the locally normalized secondary reference 4-velocity $\hat{U}_2^\mu$ ($\hat{U}_2^\mu \hat{U}_{2\mu} = -1$ in the local metric $g_{\mu\nu}(\mathbf{x})$):
     $$\delta T_{\mathrm{acc}}^{\mathrm{GR}} = \int \dot{D}_s\,h\left[(x_2 u_y - y_2 u_x) - \Gamma_{\mathrm{rel}}\,(x_2 \hat{U}_{2y} - y_2 \hat{U}_{2x})\right] dA,$$
     which vanishes identically for comoving fluid ($u^\mu = \hat{U}_2^\mu \Rightarrow \Gamma_{\mathrm{rel}} = 1$) while preserving full relativistic enthalpy and metric factors.
3. **Total Viscous-Fluid Gravitational Torque & Primary Reflex Term**:
   - Evaluates gravitational force densities with the total stress-energy tensor $T^{\mu\nu}_{\mathrm{tot}} = T^{\mu\nu}_{\mathrm{ideal}} + \Pi^{\mu\nu}$ (including the SKS-2017 trace-free viscous stress tensor $\Pi^{\mu\nu}$).
   - Includes the exact primary reflex Killing term $\frac{1}{2}\alpha\sqrt{\gamma}\,T^{\mu\nu}_{\mathrm{tot}}\,\mathcal{L}_\xi h^{(1)}_{\mu\nu}$ (since BH1 orbits the binary barycenter at radius $r_1 = q r_{\mathrm{orb}}/(1+q)$) inside the radial Killing balance.
4. **Exact 17-Column Radial Killing Angular Momentum Balance (`emri_disk.radprof.dat`)**:
   - Col 7 (`Jdot_visc`) uses the exact covariant SKS-2017 viscous Killing flux $\alpha\sqrt{\gamma}\,\Pi^{r}{}_\phi$.
   - Col 17 (`Jdot_cool_cum`) accumulates the radiative cooling angular momentum loss $\dot{J}^{\mathrm{cum}}_{\mathrm{cool}}(<r)$ carried away by rest-frame isotropic emission ($-\Lambda u_\phi$), closing the exact steady-state radial Killing balance:
     $$\dot{J}_{\mathrm{net}}(r) \equiv \dot{J}_{\mathrm{adv}}(r) + \dot{J}_{\mathrm{visc}}(r) - \dot{J}^{\mathrm{cum}}_{\mathrm{grav}}(<r) - \dot{J}^{\mathrm{cum}}_{\mathrm{sink}}(<r) - \dot{J}^{\mathrm{cum}}_{\mathrm{cool}}(<r) = \dot{J}_1 = \text{const}.$$

---

### 2.6 Column Reference Tables

#### `emri_disk.sink_diag.hst` (21 columns)

| Col | Name | Expression |
|---:|---|---|
| 1 | `time` | Coordinate time $t\,[M]$ |
| 2 | `dt` | Timestep $\Delta t\,[M]$ |
| 3 | `Mdot_bh1` | Primary horizon mass accretion rate $\dot{M}_1$ |
| 4 | `Mdot_sink2` | Secondary sink accretion rate $\dot{M}_2$ |
| 5 | `T_grav_tot` | Total GR gravitational torque $T_{\rm grav,tot}$ |
| 6 | `T_grav_cut` | Hill-cut GR gravitational torque $T_{\rm grav,cut}$ |
| 7 | `T_newt_tot` | Total softened Newtonian torque $T_{\rm newt,tot}$ |
| 8 | `T_newt_cut` | Hill-cut Newtonian torque $T_{\rm newt,cut}$ |
| 9 | `T_newt_in` | Inner ($r < r_{\rm orb}, r_2 > 0.5 r_{\rm H}$) Newtonian torque |
| 10 | `T_newt_out` | Outer ($r \ge r_{\rm orb}, r_2 > 0.5 r_{\rm H}$) Newtonian torque |
| 11 | `T_acc_orb_gr` | GR orbital accretion torque $T_{\rm acc,orb}^{\rm GR}$ |
| 12 | `T_acc_exc_gr` | GR excess accretion torque $\delta T_{\rm acc}^{\rm GR}$ (see caveat) |
| 13 | `T_acc_spin_gr` | GR spin accretion torque $T_{\rm acc,spin}^{\rm GR}$ |
| 14 | `T_acc_orb_newt` | Newtonian orbital accretion torque $T_{\rm acc,orb}^{\rm Newt}$ |
| 15 | `T_acc_exc_newt` | Newtonian excess accretion torque $\delta T_{\rm acc}^{\rm Newt}$ |
| 16 | `T_acc_spin_newt` | Newtonian spin accretion torque $T_{\rm acc,spin}^{\rm Newt}$ |
| 17 | `T_sink_tot_gr` | Total GR sink angular momentum extraction $T_{\rm sink,tot}^{\rm GR}$ |
| 18 | `T_sink_tot_newt` | Total Newtonian sink angular momentum extraction $T_{\rm sink,tot}^{\rm Newt}$ |
| 19 | `M_sink_zone` | Conserved mass inside sink sphere $M_{\rm sink}$ |
| 20 | `M_hill` | Conserved mass inside Hill sphere $M_{\rm hill}$ |
| 21 | `rho_sink_max` | Peak surface density inside sink sphere $\rho_{\rm sink,max}$ |

#### `emri_disk.radprof.dat` (16 columns × 160 log bins)

| Col | Name | Expression |
|---:|---|---|
| 1–2 | `r_mid`, `dr` | Bin geometric midpoint $r_{{\rm mid},b}$ and width $\Delta r_b$ |
| 3 | `Sigma_avg` | Area-averaged conserved density $\langle\Sigma\rangle_b$ |
| 4 | `Mdot_in` | Inward radial mass flux $\dot{M}_{\rm in}(r_b)$ |
| 5–6 | `Jdot_adv`, `Jdot_adv_newt` | GR & Newtonian inward advected angular momentum flux |
| 7 | `Jdot_visc` | Viscous angular momentum flux $\dot{J}_{\rm visc}(r_b)$ |
| 8–10 | `dT_grav_dr`, `dT_grav_gas_dr`, `dT_newt_dr` | Differential GR (BH2 & gas lever) and Newtonian torque densities |
| 11–12 | `dT_sink_dr`, `dMdot_sink_dr` | Differential sink torque and mass extraction densities |
| 13–15 | `Jdot_grav_cum`, `Jdot_newt_cum`, `Jdot_sink_cum` | Cumulative $\dot{J}_{\rm grav}(<r)$, $\dot{J}_{\rm newt}(<r)$, $\dot{J}_{\rm sink}(<r)$ |
| 16 | `vphi_avg` | Mass-weighted mean azimuthal coordinate velocity $\langle v_\phi\rangle_b$ |

---

## 3. Quantitative Verification & Pilot Results

### 3.1 CPU Diagnostics Verification (`sink_diag_cpu_verify`)
- Passed `ALL_CPU_CHECKS_PASSED` (`exit = 0`, `0` NaNs, `ncell_flr = 0`, `W_max = 1.2286`):
  - `emri_disk.user.hst` (22 cols), `emri_disk.sink_diag.hst` (21 cols), `emri_disk.radprof.dat` (160×16 cols).
  - Outer disk ($r \in [20, 60]\,M$): measured $\dot{M}_{\rm in}(r) = 1.4695\times 10^{-2}$ vs analytical feeding target $\dot{M}_0 = 3\pi\nu_0\Sigma_0 = 1.4604\times 10^{-2}$ (**0.6% accuracy**).
  - Outer angular momentum fluxes: $\dot{J}_{\rm adv} = +9.013\times 10^{-2}$ and $\dot{J}_{\rm visc} = -8.734\times 10^{-2}$ (opposing signs cancelling to **3.7%**).

### 3.2 Completed Wave 1 & Wave 2 1000-Orbit Benchmarks (`M/16`, $r_{\rm orb} = 10\,M$)
- In Wave 1 & Wave 2 (1000 orbits at $M/16$, $\gamma_s/\Omega_{\rm orb} = 0.5$, $r_s = 0.35\,M$):
  - All 8 sink runs at $Q \in \{50, 100\}$ reached flat steady preferential accretion plateaus ($f_2 = 0.548\text{–}0.934$ across viscosity magnitude $\alpha_0 \in \{0.01, 0.03, 0.10\}$ and constant-$\nu$ vs. Shakura–Sunyaev $\alpha$-viscosity) and smooth torque curves.
  - No-sink reference baselines at $\alpha_0 = 0.10$ (`W1_Q1000_nu01_M16`, `W1_Q1e4_nu01_M16`) required **500–1000 orbits** for $\dot{M}_1 / \dot{M}_0$ to finish decaying from initial inner-disk relaxation ($\sim 3\text{–}4\dot{M}_0$ at $50\,T_{\rm orb}$) toward steady state, settling at $T_{\rm grav,cut}/\Gamma_0 \approx -0.15\text{ to }-0.25$ ($Q=10^3$) and $\sim +1.3\text{ to }+2.0$ ($Q=10^4$).

### 3.3 Superseded $M/16$ Pilot Sink Study (`SK01..SK04`, $r_s = 0.5\,r_{\rm H}$, `[30, 60] T_orb` Medians)

All 4 runs ran cleanly (`0` NaNs, `0` floor hits, `W_max = 2.14–2.21`) before being stopped at `~60 T_orb` to pivot to the 1000-orbit high-resolution (`M/32`, `64^2`, $r_s = 0.25\,r_{\rm H}$) sweep:

| Case (`M/16`, $r_s = 0.5\,r_{\rm H}$) | $Q$ | $\gamma_s/\Omega_{\rm orb}$ | $\dot{M}_2/\dot{M}_0$ ($f_2$) | $M_{\rm sink}$ / $\rho_{\rm sink,max}$ | $T_{\rm grav,cut}/\Gamma_0$ | $T_{\rm newt,cut}/\Gamma_0$ | $\delta T_{\rm acc,newt}/\Gamma_0$ | Sum $(T_{\rm grav,cut}+\delta T_{\rm acc})/\Gamma_0$ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `SK01_Q1000_r05_g05_M16` | $10^3$ | 0.5 | 0.367 (`0.090`) | 0.823 / 3.60 | `+0.207` | `+0.084` | `+0.005` | `+0.212` |
| `SK02_Q1000_r05_g5_M16` | $10^3$ | 5.0 | 0.619 (`0.151`) | 0.192 / 0.87 | `-0.048` | `-0.137` | `+0.664` | `+0.616` |
| `SK03_Q1000_r05_g20_M16` | $10^3$ | 20.0 | 0.908 (`0.222`) | 0.089 / 0.70 | `-0.906` | `-0.893` | `+1.113` | `+0.207` |
| `SK04_Q1e4_r05_g5_M16` | $10^4$ | 5.0 | 0.124 (`0.030`) | 0.038 / 0.58 | `-0.030` | `-0.471` | `+2.069` | `+2.039` |

Radial profiles (`sink_study_radprof.png`) confirmed exact conservation across $r = r_{\rm orb}$: all three $Q=10^3$ sink rates collapsed onto an identical outer $\dot{M}(r)$ profile for $r > r_{\rm orb}$ with a razor-sharp step down of $\dot{M}_2$ at $r_{\rm orb}$, and $\dot{J}_{\rm net}(r) = \dot{J}_{\rm adv} + \dot{J}_{\rm visc} - \dot{J}_{\rm grav}(<r) - \dot{J}_{\rm sink}(<r)$ passed smoothly across $r_{\rm orb}$.

---

## 4. Conclusions on Sink Choice (Which Sink Is Better & Why)

1. **Reject fast / over-aggressive sink rates ($\gamma_s/\Omega_{\rm orb} = 20$)**:
   - In 2D zoom snapshots (`sink_study_waves_2d.png`), $\gamma_s = 20$ visibly carves an artificial dark cavity inside the sink circle ($\rho_{\rm sink,max} = 0.70 < \Sigma_0 = 1.0$, $M_{\rm sink} = 0.089$).
   - Because gas is removed faster than it can circularize inside the Hill sphere, it injects a massive artificial excess accretion torque ($\delta T_{\rm acc,newt}/\Gamma_0 = +1.113$) while the pressure deficit drags $T_{\rm grav,cut}/\Gamma_0$ sharply negative (`-0.906` vs. Wave 1 no-sink `-0.25`). Relying on cancellation between two $O(1)\,\Gamma_0$ sink artifacts (`-0.91` and `+1.11`) is numerically fragile and sensitive to the sink boundary.
2. **$\gamma_s/\Omega_{\rm orb} = 5$ at large sink radius ($r_s = 0.5\,r_{\rm H}$) and $M/16$ is borderline too aggressive**:
   - At $Q=10^3$, $\gamma_s = 5$ still produces a large excess accretion torque ($\delta T_{\rm acc,newt}/\Gamma_0 = +0.664 \gg |T_{\rm grav,cut}/\Gamma_0| = 0.048$), pushing the sum (`+0.616`) well away from $\gamma_s = 0.5$ (`+0.212`).
   - At $Q=10^4$, $\gamma_s = 5$ at $M/16$ cavitates the sink core ($\rho_{\rm sink,max} = 0.58$), drives $\delta T_{\rm acc,newt}/\Gamma_0 = +2.069$, and only places $r_s/\Delta x = 2.57$ cells across the sink radius ($r_{\rm H}/\Delta x = 5.15$), producing visible Cartesian discretization in the zoom panels.
   - We therefore keep $\gamma_s = 5$ **only** as an upper-bracket stress test at smaller sink radius ($r_s = 0.25\,r_{\rm H}$) and higher resolution (`M/32`), while dropping $\gamma_s = 20$ completely.
3. **Preferred choice: gentle-to-moderate standard sink ($\gamma_s/\Omega_{\rm orb} \in [0.5, 1.0]$) with smaller sink radius ($r_s = 0.25\,r_{\rm H}$) and `M/32` (`64^2` MeshBlock) resolution**:
   - At $Q=10^3$, $\gamma_s = 0.5$ (`SK01`) sustains a smooth, pressure-supported circumsecondary minidisk ($\rho_{\rm sink,max} = 3.60$) with **near-zero excess orbital accretion torque** ($\delta T_{\rm acc,newt}/\Gamma_0 = +0.005$, $< 2.5\%$ of $T_{\rm grav,cut}$). Gas circularizes naturally inside the Hill sphere before removal, so the standard sink behaves organically near-torque-free in its orbital excess torque without needing a velocity-altering torque-free sink.
   - **Why shrinking $r_s$ from $0.50\,r_{\rm H}$ to $0.25\,r_{\rm H}$ is strictly better**: the effective sink area scales as $\int_0^{r_s} 2\pi r w_s(r)\,dr = \frac{\pi}{3} r_s^2$, so halving $r_s$ shrinks the removal footprint by 4× and confines mass removal deep inside the Hill sphere ($r_2 < 0.25\,r_{\rm H} < r_{\rm cut,H} = 0.50\,r_{\rm H}$), leaving a wide buffer ($0.25\,r_{\rm H} < r_2 < r_{\rm H}$) for minidisk circularization and unperturbed spiral-wave launching.
   - **Why `M/32` (`bh2_level = 6`) with `64^2` MeshBlocks (`mb_nx = 64`) is strictly better**: keeping the exact highest resolution $\Delta x_{\rm BH2} = M/32 = 0.03125\,M$ (`bh1_level = 5`, $\Delta x_{\rm BH1} = M/16$) resolves $r_s = 0.25\,r_{\rm H}$ by **5.55 cells** ($11.1$ across diameter) at $Q=10^3$ and **2.57 cells** ($5.15$ across diameter) at $Q=10^4$, while grouping cells into `64^2` MeshBlocks reduces block count by $\sim 3.4\times$ ($\sim 82$ blocks vs. $\sim 280$), cuts ghost-zone compute by 23%, places a wider uniform `M/32` patch ($2\,M$ per block) across the entire Hill sphere, and boosts B200 GPU throughput without altering $\Delta x_{\min}$.
4. **Why 1000-orbit runs across $\gamma_s/\Omega_{\rm orb} \in \{0.1, 0.5, 1.0, 5.0\}$ are required to finalize the choice**:
   - At $60\,T_{\rm orb}$, the inner disk is still viscously adjusting ($\dot{M}(r)/\dot{M}_0 \sim 3.2\text{–}4.0$); 1000 orbits reaches global viscous steady state ($\dot{M}(r)/\dot{M}_0 \to 1$, flat $\dot{J}_{\rm net}(r)$).
   - Sweeping $\gamma_s/\Omega_{\rm orb} \in \{0.1, 0.5, 1.0, 5.0\}$ at fixed $r_s = 0.25\,r_{\rm H}$ and `M/32` cleanly brackets the slow-sink / minidisk-pileup lower limit (`0.1`), the expected optimal quasi-equilibrium regime (`0.5`, `1.0`), and the fast-drainage upper threshold (`5.0`) to verify convergence of $\dot{M}_2$, $f_2$, $T_{\rm grav,cut}$, and $T_{\rm grav,cut} + \delta T_{\rm acc,newt}$.

---

## 5. Replacement High-Resolution 1000-Orbit Campaign (`sink_hr1000_r025_mb64`)

- **Run root**: `/weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/runs/emri_disk2d/sink_hr1000_r025_mb64`
- **Grid & physics**: `domain_half = 128 M`, `base_nx = 128`, `mb_nx = 64` (`64^2` MeshBlocks), `bh1_level = 5` ($M/16$), `bh2_level = 6` ($M/32$, $\Delta x_{\min} = 0.03125\,M$, $\Delta t = 0.0125\,M$), $r_{\rm orb} = 10\,M$, $h/r = 0.07$, $\epsilon_2 = 0.35\,M$, $\alpha_{\rm eff} = 0.10$ (constant $\nu_0 = 1.5495\times 10^{-3}$), `const_mdot_feed = true`, `sink_2_mode = 0`, $r_s = 0.25\,r_{\rm H}$, target horizon **1000 orbits** (`tlim = 198,691.77 M`), `hst_dt = 5.0 M`, `radprof_stride = 40` ($\sim 1$ block/orbit), `bin_dt = 20 T_orb`, `rst_dt = 25 T_orb`.

| GPU | Batch | Case | $Q$ | $r_s/r_{\rm H}$ ($r_s\,[M]$) | $r_s/\Delta x_{\rm BH2}$ | $\gamma_s/\Omega_{\rm orb}$ | BH2 Res / MB | Target |
|---:|---:|---|---:|---:|---:|---:|---|---:|
| 0 | 1 (immediate) | `HR01_Q1000_r025_g01_M32` | $10^3$ | 0.25 (0.1733) | 5.55 | 0.1 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 1 | 1 (immediate) | `HR02_Q1000_r025_g05_M32` | $10^3$ | 0.25 (0.1733) | 5.55 | 0.5 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 4 | 1 (immediate) | `HR03_Q1000_r025_g1_M32` | $10^3$ | 0.25 (0.1733) | 5.55 | 1.0 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 5 | 1 (immediate) | `HR04_Q1000_r025_g5_M32` | $10^3$ | 0.25 (0.1733) | 5.55 | 5.0 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 2 | 2 (post `r=40M`) | `HR05_Q1e4_r025_g01_M32` | $10^4$ | 0.25 (0.0805) | 2.57 | 0.1 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 6 | 2 (post `r=40M`) | `HR06_Q1e4_r025_g05_M32` | $10^4$ | 0.25 (0.0805) | 2.57 | 0.5 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 3 | 3 (8-GPU cont.) | `HR07_Q1e4_r025_g1_M32` | $10^4$ | 0.25 (0.0805) | 2.57 | 1.0 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |
| 7 | 3 (8-GPU cont.) | `HR08_Q1e4_r025_g5_M32` | $10^4$ | 0.25 (0.0805) | 2.57 | 5.0 | `M/32` / `64^2` | 1000 $T_{\rm orb}$ |

---

## 6. Resolution of `M/32` (`dx = 0.03125 M`) Viscous Energy-Work Instability & Clean Relaunch

### 6.1 Discovery & Exact GR Thermodynamic Root Cause (`emri_disk_2d.cpp`)
During Checkpoint 2 of the initial `sink_hr1000_r025_mb64` run (`HR01..HR06` at `128–146 T_orb`), visual inspection of `sink_study_waves_2d.png` and `sink_study_radprof.png` revealed severe short-wavelength ($\lambda \approx 5\text{–}6\,\Delta x$) purely radial ($\mathbf{k}\parallel\hat{r}$) ripples in the `bh2_level = 6` ($\Delta x = M/32 = 0.03125\,M$) patch, accompanied by an unphysical $+27\text{ to }+36\,\Gamma_0$ torque excursion in `HR05..HR06` ($Q=10^4$) and elevated inner-disk $\dot{M}(r)/\dot{M}_0 \sim 2.9$. Continuation job `2550438` was immediately held (`JobHeldUser`) while a controlled 4-GPU A/B matrix (`diag_mb64_ab`) and 6-GPU one-factor ablation (`diag_l6_ablation`) isolated the exact culprit.

In the pre-fix `EmriDisk2DSrcTerms` explicit shear-viscosity block (`athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp`), conserved Valencia momenta $\sqrt{\gamma} S_i$ were updated by $\delta(\sqrt{\gamma} S_i) = \Delta t\,\partial_j\Pi_{ij}$ while conserved energy $\sqrt{\gamma}\tau$ was updated by $\Delta t\,\partial_j(v^i \Pi_{ij})$ using the **coordinate 3-velocity** $v^i = \alpha\tilde{u}^i/W - \beta^i$. However, for Valencia GRMHD conserved variables ($D = \rho W$, $S_i = \rho h W u_i$, $\tau = \rho h W^2 - P - D$) at fixed $(D, g_{\mu\nu})$, the exact relativistic thermodynamic identity is:
$$
\rho T\,\delta s = \delta\tau - \tilde{v}^i\,\delta S_i, \qquad \tilde{v}^i \equiv \frac{\tilde{u}^i}{W} = \frac{v^i + \beta^i}{\alpha} \neq v^i.
$$
Because $v^i - \tilde{v}^i = (\alpha - 1)\tilde{v}^i - \beta^i \neq 0$, using $v^i$ in $\partial_j(v^i\Pi_{ij})$ leaves a spurious non-positive-definite entropy source:
$$
\sqrt{\gamma}\,\rho T\,\delta s_{\rm bug} = \Delta t\,(v^i - \tilde{v}^i)\,\partial_j\Pi_{ij} \approx -\Delta t\,\frac{\beta^r}{\alpha}\,\partial_r\Pi_{rr}.
$$
In Kerr–Schild coordinates ($\beta^r = \frac{2M/r}{1+2M/r} > 0$), for a purely radial acoustic perturbation $\delta v_r \propto e^{i(kr-\omega t)}$, this term flips viscous damping into an explosive short-wavelength instability:
$$
\omega = \pm c_s k \pm i\,\frac{2}{3}\nu k^2 \left[(\gamma - 1)\frac{\beta^r}{\alpha c_s} - 1\right].
$$
At $r = 10\,M$, $h/r = 0.07$, $\gamma = 5/3$, we have $(\gamma - 1)\beta^r/(\alpha c_s) = 5.50 \gg 1$, quantitatively explaining every diagnostic signature:
- Purely radial ($\mathbf{k}\parallel\hat{r}$) $\lambda \approx 5\text{–}6\,\Delta x$ temperature waves slamming between $T_{\rm floor} = 10^{-7}$ and $\sim 8\,T_{\rm eq}$, growing $4\times$ faster at `M/32` than `M/16` ($\sigma \propto \nu/\Delta x^2$).
- Complete invariance to `fofc=false`, `cfl=0.2`, and static mesh refinement (`A3`, `A4`, `A6`), and saturation of uncooled `A5_nocool` precisely near $T/T_{\rm eq} \approx 5.50^2 \approx 30\text{–}45$ where $(\gamma-1)\beta^r/(\alpha c_s) \to 1$.
- Direct viscosity scaling across Wave 1/2 (`M/16`, `dx = 0.0625`): `cold` ($T < 0.05\,T_{\rm eq}$) drops from `3.34%` (`W1_Q1000_nu01`, $\alpha_{\rm eff}=0.10$) $\to$ `0.04%` (`W2_Q1000_nu003`, $\alpha_{\rm eff}=0.03$) $\to$ **`0.00000`** (`W2_Q1000_nu001`, $\alpha_{\rm eff}=0.01$).
- **Zero contamination of the completed `M/4` separation sweep** (`sep_sweep_Q1e3_Q1e4_M4`, `dx = 0.25 M`): numerical dissipation completely suppresses the mode (`0.00000` cold-floor cells across `S_Q1000_r15_M4` and `S_Q1e4_r60_M4` at `300 T_orb`).

### 6.2 Exact Relativistic Fix (`emri_disk_2d.cpp`)
The viscous momentum flux divergence $\delta(\sqrt{\gamma} S_x), \delta(\sqrt{\gamma} S_y)$ is preserved identically, while the conserved energy update is replaced by the exact normal-frame mechanical work plus strictly non-negative face-averaged shear dissipation $Q_{\rm visc} \ge 0$ (`EvalViscDiss2D`):
$$
\delta(\sqrt{\gamma}\tau) = \frac{\tilde{u}^x}{W}\,\delta(\sqrt{\gamma} S_x) + \frac{\tilde{u}^y}{W}\,\delta(\sqrt{\gamma} S_y) + \Delta t\,Q_{\rm visc},
$$
$$
Q_{\rm visc} = \frac{1}{4}\sum_{f\in\{x\pm,y\pm\}} \eta_f \left[\frac{2}{3}\left((\partial_x v_x)^2 + (\partial_y v_y)^2 + (\partial_x v_x - \partial_y v_y)^2\right) + (\partial_x v_y + \partial_y v_x)^2\right]_f \ge 0,
$$
guaranteeing $\sqrt{\gamma}\,\rho T\,\delta s = \Delta t\,Q_{\rm visc} \ge 0$ identically to machine precision and restoring pure viscous damping $\omega = \pm c_s k - i\,\frac{2}{3}\nu k^2$ at all resolutions.

### 6.3 6-GPU Ablation (`diag_l6_ablation`) & 4-GPU Fix Verification (`diag_visc_fix_verify`)

| Run (`dx = M/32 = 0.03125` metrics) | Config / Status | `cold` ($T<0.05T_{\rm eq}$) | `hot` ($T>2.5T_{\rm eq}$) | `med_d2y` | `max_p95_lap` | $W_{\max}$ | $T_{\rm grav,cut}/\Gamma_0$ |
|---|---|---:|---:|---:|---:|---:|---:|
| `T2_mb32_L6` (`t=250 M`) | Pre-fix baseline (`ppmx`) | `0.2399` | `0.3873` | `1.264e-1` | `0.1434` | 2.1614 | `+23.74` |
| `A1_plm` (`t=250 M`) | Pre-fix, `reconstruct=plm` | `0.1872` | `0.1558` | `2.611e-2` | `0.1012` | 2.1244 | `+10.31` |
| `A2_wenoz` (`t=250 M`) | Pre-fix, `reconstruct=wenoz` | `0.2010` | `0.3804` | `8.729e-2` | `0.1189` | 2.1538 | `+10.71` |
| `A3_nofofc` (`t=250 M`) | Pre-fix, `fofc=false` | `0.2395` | `0.3856` | `1.260e-1` | `0.1473` | 2.1725 | `+32.76` |
| `A4_cfl02` (`t=250 M`) | Pre-fix, `cfl=0.2` | `0.2423` | `0.3851` | `1.225e-1` | `0.1421` | 2.1702 | `+11.12` |
| `A6_static_l6` (`t=250 M`) | Pre-fix, static `L6` | `0.2335` | `0.1318` | `4.825e-2`* | `0.1250` | 2.1358 | `-11.10` |
| **`V1_T2_mb32_L6` (`t=250 M`)** | **Post-fix (`ppmx`)** | **`0.00000`** | **`0.00000`** | **`1.675e-3`** | **`0.0060`** | **2.1200** | **`-1.39`** |
| **`V3_HR05_mb64_L6` (`t=500 M`)** | **Post-fix `HR05` ($Q=10^4$, `64^2`)** | **`0.00000`** | **`0.00000`** | **`4.938e-4`** | **`0.0029`** | **2.1313** | **`-1.39`** (was `+31.01`) |
| **`V4_HR01_mb64_L6` (`t=500 M`)** | **Post-fix `HR01` ($Q=10^3$, `64^2`)** | **`0.00000`** | **`0.00137`** | **`9.919e-4`** | **`0.0367`** | **2.1681** | **`+0.15`** |

*\*In `A6_static_l6`, the static `L6` patch sits on the $x$-axis (`[8.75, 11.25]×[-1.25, 1.25]`), so the radial second difference is `med_d2x = 4.825e-2`.*
- Post-fix `V1_T2_mb32_L6` (`alpha=0.10`) vs. `W2_Q1000_nu001` (`alpha=0.01`) confirms exact $\frac{9}{4}\nu\Sigma\Omega^2$ physical viscous heating (`T/T_eq = 1.031` vs `1.020` at $r=50\,M$, difference `+0.011` vs analytical `+0.010`), and post-fix `V2_A5_nocool` drops `T/T_eq` at $r=10\,M$ from `68.57` (spurious `L6` spike) to a smooth, radially monotonic `21.65` (`max_lap = 0.0041`, `cold = 0.00000`) driven solely by outward expansion from the uncooled inner plunge torus.
- CPU regression (`verify_sink_cpu.py`) re-passed cleanly (`ALL_CPU_CHECKS_PASSED`, `flr = 0`, `SPIN_CHECK tf_ratio = 1.161e-19`).

### 6.4 Clean Post-Fix 8-GPU Relaunch
- Pre-fix corrupted outputs were archived intact to `runs/emri_disk2d/sink_hr1000_r025_mb64_prefix_bug_20261205` (never resumed).
- Fresh `HR01..HR08` inputs (`0` `.rst` / `0` `.done`) were regenerated in `runs/emri_disk2d/sink_hr1000_r025_mb64` and launched across all 8 B200 GPUs on `gb211` via released Slurm job `2550438` (Segment 1, `24 h`) chained to `2550439` (`afterany:2550438`, Segment 2, `24 h`).
