# Equatorial Eccentric Kerr Geodesic EMRI Formalism & Campaign (`agndisk_sks_ecc01_lr200`)

## 1. Motivation & Scope

This document records the relativistic formalism, ingoing Kerr–Schild geodesic integration, covariant Killing power and zero-offset excess accretion power diagnostics, exact $2\times 2$ secular $(\langle\dot{p}\rangle, \langle\dot{e}\rangle)$ evolution law, independent CLI audit findings, CPU/GPU verification suite, and matched 4-GPU $e = 0.1$ production campaign (`agndisk_sks_ecc01_lr200`) on branch `feat/emri-disk-2d`.

---

## 2. Exact Equatorial Bound Eccentric Kerr Geodesics in Ingoing Kerr–Schild Coordinates

### 2.1 Orbital Parameterization & Constants of Motion
Work in geometric units ($G = c = 1$), equatorial plane $z = 0$, mass scale $M = M_{\mathrm{tot}} = M_1 + M_2$ (exact test-body limit $M \to M_1$ as $q \to 0$), dimensionless spin $a_1 \in (-1, 1)$, and dimensional spin $a = a_1 M$. A bound equatorial Kerr geodesic is parameterized by dimensionless semi-latus rectum $p = p_{\mathrm{orb}}/M$ and eccentricity $e \in [0, 1)$, with radial turning points and Darwin anomaly $\chi$:
$$\tilde{r}(\chi) = \frac{p}{1 + e\cos\chi}, \qquad r_p = \frac{p_{\mathrm{orb}}}{1+e}, \qquad r_a = \frac{p_{\mathrm{orb}}}{1-e}, \qquad a_{\mathrm{orb}} = \frac{p_{\mathrm{orb}}}{1-e^2}.$$

Let $x_{\mathrm{kerr}} \equiv \tilde{L} - a_1\mathcal{E}$ and $X \equiv x_{\mathrm{kerr}}^2$, where $\mathcal{E} = -U_{2t}$ is the specific Killing energy and $\tilde{L} = U_{2\phi}/M$ is the dimensionless specific angular momentum. Matching the cubic radial potential $P_3(u) = 2 X(u - u_a)(u_p - u)(u_3 - u)$ ($u = 1/\tilde{r}$) gives the exact quadratic (Glampedakis & Kennefick 2002):
$$A_X X^2 - 2 B_X X + C_X = 0,$$
$$A_X = \frac{p(p - 3 - e^2)^2 - 4a_1^2(1-e^2)^2}{p^3}, \quad B_X = \frac{p(p - 3 - e^2) + a_1^2(p + 1 + 3e^2)}{p}, \quad C_X = (p - a_1^2)^2.$$
For disk-prograde orbits ($\tilde{L} > 0$):
$$X = \begin{cases} \dfrac{C_X}{B_X + \sqrt{B_X^2 - A_X C_X}}, & a_1 \ge 0, \\[8pt] \dfrac{B_X + \sqrt{B_X^2 - A_X C_X}}{A_X}, & a_1 < 0, \end{cases}$$
$$\mathcal{E} = \sqrt{1 - \frac{1-e^2}{p}\left(1 - \frac{1-e^2}{p^2} X\right)}, \qquad \tilde{L} = \sqrt{X} + a_1 \mathcal{E}.$$
In the nonrotating limit ($a_1 = 0$):
$$\tilde{L}^2 = \frac{p^2}{p - 3 - e^2}, \qquad \mathcal{E}^2 = \frac{(p - 2)^2 - 4e^2}{p(p - 3 - e^2)}.$$
Exact stability outside the Kerr plunge separatrix ($u_3 > u_p$) is:
$$\mathcal{J}(\chi) \equiv p - \frac{X}{p}\left(3 - e^2 + 2e\cos\chi\right) > 0 \quad \forall\chi \iff \mathcal{J}(0) > 0,$$
which reduces to $p > 6 + 2e$ at $a_1 = 0$.

### 2.2 Boyer–Lindquist to Ingoing Kerr–Schild Transformation
Because AthenaK evolves fluid on the ingoing Cartesian Kerr–Schild background $g^{(1)}_{\mu\nu} = \eta_{\mu\nu} + \frac{2M}{r} l_\mu l_\nu$ with $l_\mu \mathrm{d}x^\mu = \mathrm{d}t_{\mathrm{KS}} + \mathrm{d}r - a\,\mathrm{d}\phi_{\mathrm{KS}}$, an eccentric worldline ($\dot{r} \neq 0$) MUST use ingoing Kerr–Schild coordinate time $t_{\mathrm{KS}}$ and azimuth $\phi_{\mathrm{KS}}$:
$$\mathrm{d}t_{\mathrm{KS}} = \mathrm{d}t_{\mathrm{BL}} + \frac{2 M r}{\Delta}\,\mathrm{d}r, \qquad \mathrm{d}\phi_{\mathrm{KS}} = \mathrm{d}\phi_{\mathrm{BL}} + \frac{a}{\Delta}\,\mathrm{d}r, \qquad \Delta = r^2 - 2Mr + a^2.$$
Using $\tilde{\Delta} = \tilde{r}^2 - 2\tilde{r} + a_1^2$ and $\frac{\mathrm{d}\tilde{r}}{\mathrm{d}\chi} = \frac{p e \sin\chi}{(1+e\cos\chi)^2}$:
$$\frac{\mathrm{d}\chi}{\mathrm{d}\tilde{\tau}} = \frac{(1+e\cos\chi)^2}{p^2}\sqrt{\mathcal{J}(\chi)} > 0,$$
$$\frac{\mathrm{d}\tilde{t}_{\mathrm{BL}}}{\mathrm{d}\tilde{\tau}} = \frac{1}{\tilde{\Delta}}\left[\left(\tilde{r}^2 + a_1^2 + \frac{2a_1^2}{\tilde{r}}\right)\mathcal{E} - \frac{2a_1}{\tilde{r}}\tilde{L}\right], \qquad \frac{\mathrm{d}\phi_{\mathrm{BL}}}{\mathrm{d}\tilde{\tau}} = \frac{1}{\tilde{\Delta}}\left[\left(1 - \frac{2}{\tilde{r}}\right)\tilde{L} + \frac{2a_1}{\tilde{r}}\mathcal{E}\right],$$
$$\frac{\mathrm{d}t_{\mathrm{KS}}}{\mathrm{d}\chi} = M\left(\frac{\mathrm{d}\tilde{t}_{\mathrm{BL}}/\mathrm{d}\tilde{\tau}}{\mathrm{d}\chi/\mathrm{d}\tilde{\tau}} + \frac{2\tilde{r}}{\tilde{\Delta}}\frac{\mathrm{d}\tilde{r}}{\mathrm{d}\chi}\right) > 0, \qquad \frac{\mathrm{d}\phi_{\mathrm{KS}}}{\mathrm{d}\chi} = \frac{\mathrm{d}\phi_{\mathrm{BL}}/\mathrm{d}\tilde{\tau}}{\mathrm{d}\chi/\mathrm{d}\tilde{\tau}} + \frac{a_1}{\tilde{\Delta}}\frac{\mathrm{d}\tilde{r}}{\mathrm{d}\chi}.$$
Both derivatives are $C^\infty$ and $2\pi$-periodic. Integrating via a 256-point trapezoidal DFT yields machine-precision radial period $T_r$, azimuthal advance $\Delta\Phi_r$, frequencies $\Omega_r = 2\pi/T_r$, $\Omega_\phi = \Delta\Phi_r/T_r$, azimuthal period $T_\phi = 2\pi/\Omega_\phi$, precession frequency $\Omega_{\mathrm{prec}} = \Omega_\phi - \Omega_r$, and 48-mode spectral Fourier tables for $\delta t_{\mathrm{KS}}(\chi)$ and $\delta\phi_{\mathrm{KS}}(\chi)$.

The equatorial Cartesian Kerr–Schild map is:
$$x_{\mathrm{rel}} = r\cos\phi_{\mathrm{KS}} - a\sin\phi_{\mathrm{KS}}, \qquad y_{\mathrm{rel}} = r\sin\phi_{\mathrm{KS}} + a\cos\phi_{\mathrm{KS}},$$
satisfying $x_{\mathrm{rel}}^2 + y_{\mathrm{rel}}^2 = r^2 + a^2 \implies r_{\mathrm{KS}} = r$. Barycentric COM embedding with the $C^4$ mass-ratio ramp $q(t) = q_0 f_{\mathrm{ramp}}(t)$ sets $\mathbf{x}_1 = -\frac{q}{1+q}\mathbf{x}_{\mathrm{rel}}$ and $\mathbf{x}_2 = +\frac{1}{1+q}\mathbf{x}_{\mathrm{rel}}$, with exact first and second coordinate-time derivatives computed analytically via `EccDual1` chain rule for exact `Dual4` extrinsic curvature $K_{ij}$.

---

## 3. Covariant Killing Power, Excess Accretion Power & Secular $(\dot{p}, \dot{e})$ Evolution

1. **Exact Killing Gravitational Power Density**:
   $$\frac{\mathrm{d}P^{\mathrm{GR}}_{\mathrm{grav,gas}}}{\mathrm{d}A} = +\frac{1}{2}\alpha\sqrt{\gamma}\,T^{\mu\nu}\partial_t\!\left(h^{(1)}_{\mu\nu} + h^{(2)}_{\mu\nu}\right),$$
   evaluated directly from the `Dual4` time derivatives `h1[mu][nu].dt` and `h2[mu][nu].dt`. Satisfies the exact helical Killing identity $P^{\mathrm{GR}}_{\mathrm{grav}} = \Omega_{\mathrm{orb}} T^{\mathrm{GR}}_{\mathrm{grav}}$ on circular orbits ($e = 0$, constant $q$). The Hill-cut mask $w_{\mathrm{cut}}(r_2) = 1 - \exp(-r_2^2/r_{\mathrm{cut,H}}^2)$ multiplies the combined $(h^{(1)} + h^{(2)})$ density consistently; $\epsilon_2$ and $r_s$ remain strictly constant in time so zero spurious $\dot{\epsilon}_2$ work enters $\partial_t h^{(2)}_{\mu\nu}$.
2. **Exact Zero-Offset Relativistic Excess Accretion Power**:
   $$P^{\mathrm{GR}}_{\mathrm{acc,orb}} = \int (-\dot{D}_s h u_t)\,\mathrm{d}A, \qquad \delta P^{\mathrm{GR}}_{\mathrm{acc}} = \int \left(-\dot{D}_s h u_t + \dot{m}_{2,s}\hat{U}_{2t}\right)\mathrm{d}A,$$
   vanishing identically for locally comoving gas ($u^\mu = \hat{U}_2^\mu$) and reducing to $\int \dot{D}_s \mathbf{v}_2\cdot(\mathbf{v} - \mathbf{v}_2)\,\mathrm{d}A$ in the Newtonian limit.
3. **Secular $(\langle\dot{p}\rangle, \langle\dot{e}\rangle, \langle\dot{a}_{\mathrm{orb}}\rangle)$ Law** (averaged over integer radial periods $T_r$, using reduced mass $\mu = M_1 M_2 / M$ and total mass $M$ consistently for relative-orbit Killing rates $E_{\mathrm{rel}} = \mu\mathcal{E}$, $J_{\mathrm{rel}} = \mu M \tilde{L}$):
   $$\langle\dot{\mathcal{E}}\rangle = \frac{\langle P^{\mathrm{GR}}_{\mathrm{grav}} + \delta P^{\mathrm{GR}}_{\mathrm{acc}}\rangle}{\mu}, \qquad \langle\dot{\tilde{L}}\rangle = \frac{\langle T^{\mathrm{GR}}_{\mathrm{grav}} + \delta T^{\mathrm{GR}}_{\mathrm{acc}}\rangle}{\mu M},$$
   $$\begin{pmatrix} \langle\dot{p}\rangle \\ \langle\dot{e}\rangle \end{pmatrix} = \frac{1}{J_{\mathrm{geo}}}\begin{pmatrix} \partial\tilde{L}/\partial e & -\partial\mathcal{E}/\partial e \\ -\partial\tilde{L}/\partial p & \partial\mathcal{E}/\partial p \end{pmatrix}\begin{pmatrix} \langle\dot{\mathcal{E}}\rangle \\ \langle\dot{\tilde{L}}\rangle \end{pmatrix}, \qquad J_{\mathrm{geo}}\Big|_{a_1=0} = -\frac{e(p-6-2e)(p-6+2e)}{2\mathcal{E}p(p-3-e^2)^{5/2}},$$
   $$\langle\dot{a}_{\mathrm{orb}}\rangle = M\left[\frac{\langle\dot{p}\rangle}{1-e^2} + \frac{2pe\,\langle\dot{e}\rangle}{(1-e^2)^2}\right].$$

---

## 4. Implementation Files & `emri_disk.sink_diag.hst` Schema Extension

- `athenak/src/pgen/dyn_grmhd/kerr_ecc_geodesic.hpp`: Self-contained Kokkos host+device Kerr eccentric geodesic engine (`KerrEccTable`, `InitKerrEccTable`, `EvalKerrEccDerivDual`, `EvalKerrEccState`, `ComputeKerrEccJacobian`).
- `athenak/src/pgen/dyn_grmhd/emri_disk_2d.cpp`: Integrates eccentric orbit into `EvalOrbitDual`, adds `dP_bh2, dP_gas_extract, dP_newt` to `EvalGRGravForce2`, adds `u0_cov, u2hat_d0` to `EvalSink2Rates`, uses local 28-slot `EmriSinkDiagSum` reducer (leaving `athena.hpp` untouched), and appends backward-compatible columns `[23]..[36]` to `emri_disk.sink_diag.hst`:
  - `[1]..[22]`: Identical to circular `agndisk_sks_lr200` schema.
  - `[23]=T_grav_gas_tot`, `[24]=T_grav_gas_cut`, `[25]=P_grav_gas_tot`, `[26]=P_grav_gas_cut`, `[27]=P_grav_cut`, `[28]=P_newt_tot`, `[29]=P_newt_cut`, `[30]=P_acc_orb_gr`, `[31]=P_acc_exc_gr`, `[32]=P_acc_exc_newt`, `[33]=r_rel`, `[34]=chi_orb`, `[35]=vr_rel`, `[36]=phi_ks`.
- `emri_disk2d/kerr_ecc_geodesic.py`: Exact Python mirror + secular $(\dot{p}, \dot{e}, \dot{a}_{\mathrm{orb}})$ and Newtonian comparison helpers.
- `emri_disk2d/gen_emri_disk2d.py`: Adds `ecc`, `chi0` support and `--agndisk-ecc01` generator for the matched 4-GPU $e = 0.1$ campaign.
- `emri_disk2d/verify_ecc_geodesic.py`: Automated verification suite (`E1`–`E4`).

---

## 5. Independent Audit, Verification & Campaign Ledger

### 5.1 Independent CLI Audit (`claude-fable-5-2 --effort xhigh`)
Full report archived in [claude_eccentric_audit.md](file:///weka/scratch/schmidt/ssci-anima/ssci-haiyangw/nrpic_grlbv/wt_emri_disk2d/emri_disk2d_paper/claude_eccentric_audit.md). Every mathematical component (Glampedakis–Kennefick quadratic, BL→KS transformation, Fourier signs, Newton inversion, chain rule, barycentric embedding, Killing torque/power signs, helical identity $P = \Omega T$, zero-offset $\delta P$, and nonrotating $J_{\mathrm{geo}}$ factorization) was re-derived by hand and verified correct. All critical/major/minor audit items were resolved before verification:
- **C1 (Binary isolation)**: Compiled dedicated eccentric binaries `build_emri_disk2d_{cpu,b200}/src/athena.ecc01` so active circular `S05..S08` (`JOB2 = 2579828`) remain on their untouched 22-column `athena` binary; runner asserts `Eccentric Kerr geodesic: p=` in binary and `stdout.log`.
- **M1 (Consistent reduced-mass normalization)**: Fixed secular $(\langle\dot{p}\rangle, \langle\dot{e}\rangle, \langle\dot{a}_{\mathrm{orb}}\rangle)$ and circular inspiral laws in paper, docs, and `kerr_ecc_geodesic.py` to use reduced mass $\mu = M_1 M_2 / M$ and total mass $M$ consistently for relative-orbit Killing rates ($E_{\mathrm{rel}} = \mu\mathcal{E}$, $J_{\mathrm{rel}} = \mu M \tilde{L}$), eliminating an $\mathcal{O}(q/e^2)$ bias in $\dot{e}$.
- **M2 & M3 (Discriminant & high-spin near-ISCO robustness)**: Replaced $B_X^2 - A_X C_X$ with the cancellation-free factorization $\frac{4a_1^2}{p^3}[p^2(p-3-e^2)(p-1+e^2) + 2pa_1^2(1+e^2)(p-1+e^2) + (1-e^2)^2(p-a_1^2)^2]$ (exact zero at $a_1 = 0$) and restricted the $A_X > 0$ requirement to $a_1 < 0$ so near-ISCO prograde Kerr orbits ($A_X \le 0$) succeed cleanly.
- **M4, M5 & Minors**: Fixed `sink_2_mode = 1` power/momentum consistency, moved `g_ecc_tbl` to a host-only global (avoiding 1.7 kB device capture per kernel), set inner/outer torque split to barycentric $|\mathbf{x}_2|$, added `kSinkDiagSlots = 28` + `static_assert`, and resolved manuscript notation collisions ($\hat{\tau}$ vs $\tilde{\tau}$, $\phi_{\mathrm{iso}}$ vs $\phi$).

### 5.2 Verification Suite (`verify_ecc_geodesic.py` — ALL PASSED)

| Test | Setup | Key Metrics |
|---|---|---|
| **E1** Exact Geodesic & Jacobian (C++ & Python) | 5 orbits: $(p,e,a_1) \in \{(10,0.1,0),(10,0.3,0),(10,0.2,+0.7),(12,0.2,-0.5),(3.0,0.1,+0.9)\}$ | `norm <= 1.11e-15`, `E <= 6.66e-16`, `L <= 3.55e-15`, **geodesic residual `1.16e-17 .. 6.97e-17`**, `J_schw = 6.72e-16`, `J_fd <= 7.34e-09`, `cpp_py <= 1.03e-13` |
| **E2** Circular Regression & Helical Identity | $Q=200, e=0, M/4$, `tlim=10 M`, midpoint `.rst` at `5 M` | Helical identity `final = 1.494e-13` (`all = 1.265e-11`), bit-for-bit `.rst` restart `sink_diag = 0.000e+00`, `bin_max = 0.000e+00` |
| **E3** Eccentric Restart & Float64 GPU Parity | $Q=200, p=10\,M, e=0.1, M/4$, `plm`, `double_precision=true`, CPU vs B200 GPU 0 | Orbit cols `[33..36]` vs Python `2.498e-16`; bit-for-bit `.rst` restart `0.000e+00`; **float64 CPU-vs-GPU parity `bin_max = 5.196e-14`**, `sink_diag = 3.997e-15` (`s_00..s_03 <= 4.62e-14`); `P_acc_exc_gr = -7.21e-5` vs `P_acc_exc_newt = -4.73e-5` |
| **E4** 2-Orbit B200 GPU 0 Smoke Test | `E01_Q200_a010_p10_e01_M16`, `M/16`, `64^2` MB, `t_ramp=1 T_phi` | `1.74 T_phi = 1.10 T_r` at `22.6 orb/hr`; `c2p=0, pic=0, nan=0, flr=0, cold_disk=0`, `W_max=2.179`; observed `r_rel` `[9.0909, 11.1108] M` vs exact `[9.0909, 11.1111] M` |

### 5.3 Matched 4-GPU $e = 0.1$ Campaign (`agndisk_sks_ecc01_lr200`)
Launched on idle GPUs `0–3` of `gb211` inside Slurm job `2579827` (alongside circular `S05..S08` on GPUs `4–7`, using isolated binary `build_emri_disk2d_b200/src/athena.ecc01`):
- **Orbit**: $p_{\mathrm{orb}} = 10\,M, e = 0.1, a_1 = 0 \implies r_p = 9.0909\,M, r_a = 11.1111\,M, a_{\mathrm{orb}} = 10.1010\,M$, $T_r = 317.587\,M$, $T_\phi = 200.765\,M$, $\Delta\Phi_r = 9.9393\text{ rad}$ ($209.5^\circ$ pericenter advance per radial period), $\mathcal{E} = 0.956568$, $\tilde{L} = 3.78235$.
- **Matrix** (`200 T_phi = 40,153 M = 126.43 T_r`, `M/16`, `64^2` MB, ideal EOS $\Gamma = 5/3$, $h/r = 0.07$, $\beta_{\mathrm{cool}} = 0.1$, SKS-2017 $\zeta_0 = 5, f_{\mathrm{cap}} = 0.1$, covariant isentropic sink $r_s = 0.25\,r_{\mathrm{H}}(p_{\mathrm{orb}}), \gamma_s = 1.0$, $\epsilon_2 = 0.35\,M$):
  - GPU 0: `E01_Q200_a010_p10_e01_M16` ($Q=200, \alpha_{\mathrm{v}}=0.10$, matched twin of `S01`)
  - GPU 1: `E02_Q200_a003_p10_e01_M16` ($Q=200, \alpha_{\mathrm{v}}=0.03$, matched twin of `S02`)
  - GPU 2: `E03_Q1000_a010_p10_e01_M16` ($Q=1000, \alpha_{\mathrm{v}}=0.10$, matched twin of `S03`)
  - GPU 3: `E04_Q1000_a003_p10_e01_M16` ($Q=1000, \alpha_{\mathrm{v}}=0.03$, matched twin of `S04`)

