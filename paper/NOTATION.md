# Notation: Relativistic Accretion Disks Around Extreme-Mass-Ratio Black Hole Binaries

The notation dictionary of the paper (Sec. 3.6, 3.7). Kept outside `manuscript/` (Sec. 7.1) and loaded automatically by `check_manuscript.py`.

## Symbols

| Symbol | Macro | Definition | First defined |
|---|---|---|---|
| $M$ | `M` | Total binary mass $M = M_1 + M_2$ (geometric units $G = c = 1$) | Sec. II.A |
| $M_1, M_2$ | `M_1, M_2` | Primary and secondary black hole masses | Sec. II.A |
| $q$ | `q` | Small mass ratio $q = M_2 / M_1$ | Sec. II.A |
| $Q$ | `Q` | Inverse mass ratio $Q = M_1 / M_2 = 1/q$ | Sec. II.A |
| $a$ | `a` | Binary orbital separation ($a = r_{\rm orb}$ for circular orbits) | Sec. II.A |
| $\Omega_{\rm orb}$ | `\Omega_{\rm orb}` | Binary orbital angular frequency | Sec. II.A |
| $T_{\rm orb}$ | `T_{\rm orb}` | Binary orbital period $2\pi / \Omega_{\rm orb}$ | Sec. II.A |
| $R_{\rm H}$ | `R_{\rm H}` | Secondary Hill radius $a (q/3)^{1/3}$ | Sec. II.A |
| $r_+$ | `r_+` | Primary event horizon radius $2M_1$ | Sec. II.A |
| $r_{\rm ISCO}$ | `r_{\rm ISCO}` | Primary innermost stable circular orbit radius | Sec. II.B |
| $\epsilon_2$ | `\epsilon_2` | Secondary gravitational softening length | Sec. II.A |
| $g_{\mu\nu}$ | `g_{\mu\nu}` | Superposed four-dimensional spacetime metric | Sec. II.A |
| $\alpha_{\rm L}, \beta^i, \gamma_{ij}$ | `\alpha_{\rm L}, \beta^i, \gamma_{ij}` | Lapse function, shift vector, and spatial three-metric (subscript L avoids collision with viscosity $\alpha$) | Sec. II.A |
| $\Sigma$ | `\Sigma` | Vertically integrated rest-mass surface density | Sec. II.B |
| $P$ | `P` | Vertically integrated gas pressure | Sec. II.B |
| $h$ | `h` | Disk aspect ratio $H/R = c_s / v_{\rm K}$ | Sec. II.B |
| $h_{\rm ent}$ | `h_{\rm ent}` | Specific relativistic enthalpy $1 + \Gamma P / [(\Gamma - 1)\Sigma]$ | Sec. II.B |
| $\Gamma$ | `\Gamma` | Adiabatic index ($5/3$) | Sec. II.B |
| $\nu$ | `\nu` | Kinematic shear viscosity | Sec. II.B |
| $\alpha$ | `\alpha` | Shakura–Sunyaev dimensionless viscosity parameter | Sec. II.B |
| $\beta_{\rm cool}$ | `\beta_{\rm cool}` | Dimensionless cooling time parameter | Sec. II.B |
| $r_{\rm cut}$ | `r_{\rm cut}` | Inner exponential surface-density cutoff radius | Sec. II.B |
| $\dot{M}_0$ | `\dot{M}_0` | Steady-state viscous mass accretion rate $3\pi \nu(a)\Sigma_0$ | Sec. II.B |
| $\dot{M}_1, \dot{M}_2$ | `\dot{M}_1, \dot{M}_2` | Accretion rates onto primary black hole and secondary sink | Sec. II.C |
| $f_2$ | `f_2` | Preferential secondary accretion fraction $\dot{M}_2 / (\dot{M}_1 + \dot{M}_2)$ | Sec. II.C |
| $T_{\rm grav}$ | `T_{\rm grav}` | Relativistic gravitational torque exerted by the disk on the secondary | Sec. II.C |
| $T_{\rm grav,cut}$ | `T_{\rm grav,cut}` | Hill-sphere-cut relativistic gravitational torque | Sec. II.C |
| $T_{\rm newt}$ | `T_{\rm newt}` | Newtonian reference gravitational torque | Sec. II.C |
| $\Gamma_0$ | `\Gamma_0` | Linear Type-I torque normalization $(q/h)^2 \Sigma_0 a^4 \Omega_{\rm orb}^2$ | Sec. II.C |
| $l_0$ | `l_0` | Specific angular momentum transfer $\langle \dot{J} \rangle / \langle \dot{M} \rangle$ | Sec. II.C |
| $W$ | `W` | Fluid Lorentz factor measured by Eulerian observers | Sec. II.D |
| $N_{\rm MB}$ | `N_{\rm MB}` | Number of active $32^2$ adaptive mesh blocks | Sec. V.A |

## Named results

| Name | What it is | Where |
|---|---|---|
| the superposed binary metric | linear superposition of boosted Kerr–Schild primary and boosted isotropic Schwarzschild secondary perturbations | Sec. II.A |
| the steady-state feeding relation | constant radial mass-flux balance $\dot{M}_0 = 3\pi\nu(r)\Sigma(r)$ connecting constant-$\nu$ and constant-$\alpha$ profiles | Sec. II.B |
| the relativistic torque integral | volume integral of $T^{\mu\nu}\partial_i h^{(2)}_{\mu\nu}$ giving the gas torque on the secondary | Sec. II.C |
| the orbital migration law | relation linking $\dot{a}/a$ to $l_0$ and preferential accretion $f_2$ | Sec. II.C |
| the linear Type-I torque scale | reference normalization $\Gamma_0 = (q/h)^2 \Sigma_0 a^4 \Omega_{\rm orb}^2$ | Sec. II.C |

## Preamble macros

| Macro | Meaning |
|---|---|
| `\dd` | upright differential operator $\mathrm{d}$ |
| `\Mdot` | mass accretion rate $\dot{M}$ |
| `\Jdot` | angular momentum transfer rate $\dot{J}$ |
| `\Torb` | binary orbital period $T_{\rm orb}$ |
| `\Omorb` | binary orbital angular frequency $\Omega_{\rm orb}$ |
| `\Rhill` | secondary Hill radius $R_{\rm H}$ |
| `\Tgrav` | relativistic gravitational torque $T_{\rm grav}$ |
| `\Tcut` | Hill-cut relativistic gravitational torque $T_{\rm grav,cut}$ |
| `\Gzero` | linear Type-I torque normalization $\Gamma_0$ |

## Renames

| Old | New | Reason |
|---|---|---|
| $\alpha$ (lapse) | $\alpha_{\rm L}$ | Collision with Shakura–Sunyaev viscosity parameter $\alpha$ |
| $h$ (enthalpy) | $h_{\rm ent}$ | Collision with disk aspect ratio $h = H/R$ |
| $a_1$ (primary spin) | $\chi_1$ | Collision with binary orbital separation $a$ |

## Overlaps kept on purpose

| Symbol | Meanings | Why they stay apart in the text |
|---|---|---|
| $\Sigma$ | rest-mass surface density | Unique meaning throughout |
