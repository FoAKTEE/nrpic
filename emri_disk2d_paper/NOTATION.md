# Notation Dictionary: Relativistic Viscous Hydrodynamics of EMRI Inspirals in AGN Disks

## Units and Index Conventions
- Geometric units $G = c = 1$, metric signature $(-,+,+,+)$.
- Greek indices $\mu,\nu,\alpha,\beta,\lambda \in \{0,1,2,3\}$ denote spacetime components.
- Latin indices $i,j,k,l,a,b \in \{1,2,3\}$ denote spatial hypersurface components (Cartesian $x,y,z$).
- Equatorial symmetry sets $z = 0$, $\partial_z = 0$, $u_z = 0$, $\gamma_{xz} = \gamma_{yz} = 0$, $\beta^z = 0$.

## Preamble Macros
- `\dd`: upright differential $\mathrm{d}$.
- `\Lie`: Lie derivative $\mathcal{L}$.
- `\TF`: superscript $\mathrm{TF}$ for exact four-dimensional trace-free projection.

## Spacetime and Binary Symbols
- $M_1, a_1$: primary supermassive black hole mass and dimensionless Kerr spin.
- $M_2$: secondary compact-object mass; mass ratio $q = M_2/M_1 = 1/Q$; total mass $M = M_1 + M_2$; reduced mass $\mu = M_1 M_2 / M$.
- $r_{\mathrm{orb}}, \Omega_{\mathrm{orb}}, T_{\mathrm{orb}}$: reference circular orbital separation, Kerr equatorial orbital frequency, and orbital period.
- $p, p_{\mathrm{orb}}, e, a_{\mathrm{orb}}$: dimensionless semi-latus rectum $p = p_{\mathrm{orb}}/M$, physical semi-latus rectum, orbital eccentricity, and semi-major axis $p_{\mathrm{orb}}/(1 - e^2)$.
- $r_p, r_a, \chi, \hat{\tau}$: pericenter radius $p_{\mathrm{orb}}/(1 + e)$, apocenter radius $p_{\mathrm{orb}}/(1 - e)$, relativistic Darwin anomaly, and dimensionless geodesic proper time $\tau/M$.
- $\mathcal{E}, \tilde{L}, x_{\mathrm{kerr}}, X, A_X, B_X, C_X, \mathcal{J}$: geodesic specific Killing energy $-U_{2t}$, dimensionless specific angular momentum $\ell_2/M$, shifted Kerr constant $\tilde{L} - a_1\mathcal{E}$, $X = x_{\mathrm{kerr}}^2$, quadratic coefficients, and radial turning-point stability factor.
- $\tilde{\Delta}, t_{\mathrm{KS}}, \phi_{\mathrm{KS}}, \mathbf{x}_{\mathrm{rel}}, \phi_{\mathrm{iso}}$: dimensionless Kerr horizon function $\tilde{r}^2 - 2\tilde{r} + a_1^2$, ingoing Kerr–Schild coordinate time and azimuth, relative equatorial position vector, and secondary isotropic potential $M_2/(2 r_{\mathrm{iso}})$.
- $T_r, \Delta\Phi_r, \Omega_r, \Omega_\phi, T_\phi, \Omega_{\mathrm{prec}}$: radial libration period, azimuthal advance per radial period, radial frequency $2\pi/T_r$, mean azimuthal frequency $\Delta\Phi_r/T_r$, azimuthal period $2\pi/\Omega_\phi$, and pericenter precession frequency $\Omega_\phi - \Omega_r$.
- $J_{\mathrm{geo}}$: determinant of the geodesic constant Jacobian $\partial(\mathcal{E}, \tilde{L})/\partial(p, e)$.
- $k^\mu = (1, 0, 0, 0)$: asymptotic timelike Killing vector.
- $w_{\mathrm{cut}}(r_2), r_{\mathrm{cut,H}}$: Gaussian core-cutoff mask and cutoff radius $\max[0.5\,r_{\mathrm{H}}, 0.25(h/r)p_{\mathrm{orb}}]$.
- $\hat{U}_{2t}$: time component of locally normalized secondary reference covector $g_{t\mu}(\mathbf{x})\hat{U}_2^\mu$.
- $r_{\mathrm{H}}$: Hill radius $r_{\mathrm{orb}}(q/3)^{1/3}$.
- $\epsilon_2$: secondary Plummer gravitational softening length.
- $g_{\mu\nu} = \eta_{\mu\nu} + h^{(1)}_{\mu\nu} + h^{(2)}_{\mu\nu}$: superposed binary spacetime metric.
- $\alpha, \beta^i, \gamma_{ij}, \gamma, K_{ij}$: ADM lapse, shift vector, spatial 3-metric, determinant $\det\gamma_{ij}$, and extrinsic curvature.
- $n^\mu$: future-directed unit normal to spatial hypersurfaces.
- $\xi^\mu = (0, -y, x, 0)$: azimuthal Killing vector of the primary axisymmetric background.
- $\bar{U}_{2\mu} = \gamma_2(-1, v_2^x, v_2^y, 0)$: Minkowski-normalized boost covector of the secondary used to construct $h^{(2)}_{\mu\nu}$.
- $U_2^\mu, U_{2\mu}$: secondary four-velocity and covector normalized in the primary background metric $g^{(1)}_{\mu\nu}(\mathbf{x}_2)$.
- $\hat{U}_2^\mu, \hat{U}_{2\mu}$: secondary reference four-velocity and covector locally normalized in the full local metric $g_{\mu\nu}(\mathbf{x})$ inside the sink core.
- $\ell_2$: specific orbital angular momentum $U_{2\phi}$ of an equatorial circular Kerr geodesic.

## Fluid and Viscous Symbols
- $\rho, P, \epsilon, h, T, s, c_s, \Gamma$: rest-mass density (equatorial surface density), pressure, specific internal energy, specific enthalpy, fluid temperature, specific entropy, adiabatic sound speed, and adiabatic index.
- $u^\mu, \tilde{u}^i, W, \tilde{v}^i, v^i$: fluid four-velocity, normal-observer spatial four-velocity $\tilde{u}^i = W\tilde{v}^i$, Lorentz factor $W = -n_\mu u^\mu$, normal-frame 3-velocity $\tilde{v}^i = \tilde{u}^i/W$, and coordinate 3-velocity $v^i = \alpha\tilde{v}^i - \beta^i$.
- $\Delta_{\mu\nu} = g_{\mu\nu} + u_\mu u_\nu$: fluid rest-frame projection tensor; spatial contravariant partner $\Delta^{ij} = \gamma^{ij} - \tilde{v}^i\tilde{v}^j$.
- $\tilde{D}, \tilde{S}_i, \tilde{\tau}$: densitized Valencia conserved rest-mass, momentum, and energy densities (including $\sqrt{\gamma}$).
- $E, S_i, S^{ij}$: undensitized ADM energy density, momentum density, and spatial stress tensor.
- $\nu, \eta_{\mathrm{dyn}}, \eta_{\mathrm{eff}}$: kinematic shear viscosity, dynamic shear viscosity $\rho h \nu w_{\mathrm{hor}}$, and stress-capped effective dynamic viscosity.
- $\alpha_{\mathrm{v}}, h/r$: Shakura–Sunyaev viscosity parameter and disk aspect ratio.
- $\zeta, \tau_{\mathrm{rel}} = \zeta^{-1}$: Israel–Stewart relaxation rate and relaxation timescale; $\zeta_0 = \zeta/\Omega_{\mathrm{eff}}$.
- $\sigma_{\mu\nu}$: four-dimensional rate-of-strain tensor $\Lie_u \Delta_{\mu\nu}$.
- $\tilde{\tau}^0_{\mu\nu}$: evolved traceful shear tensor relaxing to $\sigma_{\mu\nu}$.
- $\mathcal{T}_{\mu\nu} = \tilde{\tau}^0_{\mu\nu} - \zeta\Delta_{\mu\nu}$: auxiliary hyperbolic tensor evolved in conservative form.
- $\tau^{0\,\TF}_{\mu\nu}$: exact four-dimensional trace-free shear tensor $\mathcal{T}_{\mu\nu} - \frac{1}{3}(\Delta^{\alpha\beta}\mathcal{T}_{\alpha\beta})\Delta_{\mu\nu}$.
- $\Pi_{\mu\nu} = -\eta_{\mathrm{eff}}\tau^{0\,\TF}_{\mu\nu}$: viscous stress tensor; 3+1 projections $E_{\mathrm{visc}}, S_{\mathrm{visc},i}, \Pi^{\mathrm{(3+1)}\,ij}$.
- $f_{\mathrm{cap}}$: Lorentz-invariant viscous stress-ratio cap parameter.

## Sink, Torque, and Flux Symbols
- $r_{\perp,2}$: covariant proper distance orthogonal to the secondary worldline.
- $r_s, \gamma_s, w_s, \lambda_s$: secondary sink radius, dimensionless drainage rate, quartic spatial kernel, and proper-time drainage rate.
- $\dot{D}_s, \dot{S}_{i,s}, \dot{\tau}_s, \dot{m}_{2,s}$: local sink extraction rates of baryon density, covariant momentum, energy, and gravitational mass-energy.
- $\dot{M}_1, \dot{M}_{2,\mathrm{bar}}, \dot{M}_2$: primary horizon accretion rate, secondary baryon accretion rate, and secondary gravitational mass-energy accretion rate.
- $\Gamma_{\mathrm{rel}} = -\hat{U}_2^\mu u_\mu$: exact local relative Lorentz factor between fluid and secondary.
- $T_{\mathrm{grav}}^{\mathrm{GR}}$: conservation-consistent Killing gravitational torque $\int (\dd T^{\mathrm{GR}}_{\mathrm{grav,gas}}/\dd A)\,\dd A$.
- $P_{\mathrm{grav}}^{\mathrm{GR}}$: conservation-consistent Killing gravitational power $\int (\dd P^{\mathrm{GR}}_{\mathrm{grav,gas}}/\dd A)\,\dd A$.
- $T_{\mathrm{grav,tot}}, T_{\mathrm{grav,cut}}, T_{\mathrm{newt}}$: total relativistic, Hill-cut relativistic, and Newtonian gravitational torques on the secondary.
- $T_{\mathrm{acc,orb}}^{\mathrm{GR}}, \delta T_{\mathrm{acc}}^{\mathrm{GR}}, T_{\mathrm{acc,spin}}^{\mathrm{GR}}$: relativistic orbital, zero-offset excess, and spin accretion torques.
- $P_{\mathrm{acc,orb}}^{\mathrm{GR}}, \delta P_{\mathrm{acc}}^{\mathrm{GR}}$: relativistic orbital and zero-offset excess accretion power.
- $\dot{M}_{\mathrm{in}}(r), \dot{J}_{\mathrm{adv}}(r), \dot{J}_{\mathrm{visc}}(r), \dot{J}^{\mathrm{cum}}_{\mathrm{grav}}(r), \dot{J}^{\mathrm{cum}}_{\mathrm{sink}}(r), \dot{J}^{\mathrm{cum}}_{\mathrm{cool}}(r)$: radial mass flux, advective angular momentum flux, viscous angular momentum flux, and cumulative interior gravitational, sink, and radiative cooling torque integrals inside radius $r$.

## Named Equations (Replacing Equation Numbers)
- *superposed binary metric*
- *relativistic radial force-balance condition*
- *covariant cooling law*
- *viscous stress-energy decomposition*
- *orthogonality closure*
- *auxiliary tensor evolution law*
- *trace-free shear projection*
- *transverse shear dispersion relation*
- *longitudinal sound dispersion relation*
- *viscous Valencia flux identities*
- *stress-ratio limiter*
- *semi-implicit relaxation update*
- *covariant isentropic sink law*
- *eccentric Kerr geodesic equations*
- *Killing gravitational torque density*
- *Killing gravitational power density*
- *zero-offset excess accretion torque*
- *zero-offset excess accretion power*
- *relativistic circular inspiral law*
- *relativistic eccentric inspiral law*
- *radial Killing angular momentum balance*
