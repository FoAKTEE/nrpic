# Writing Guide: Relativistic Viscous Hydrodynamics of EMRI Inspirals in AGN Disks

## Journal and Tone
- **Target journal**: *Physical Review D* (REVTeX 4-2, two-column `aps,prd`).
- **Voice**: Letter-like concision in clear American English, physics first, zero hype, zero AI clichés.
- **Methods placement**: Formulation and numerical methods form the core theoretical framework before the simulation campaign results; numerical parameters reside in an appendix table.

## Readers
- Gravitational-wave physicists studying millihertz extreme-mass-ratio inspirals (EMRIs) for LISA and environmental dephasing.
- Computational astrophysicists and numerical relativists modeling active galactic nucleus (AGN) accretion disks and relativistic viscous hydrodynamics.

## Outline
- **Sec. I: Introduction** — AGN-disk EMRIs, strong-field migration near the supermassive black hole (SMBH) innermost stable circular orbit (ISCO), why causal relativistic shear viscosity, covariant accretion sinks, and Killing flux diagnostics are required, and a one-paragraph paper summary.
- **Sec. II: Binary Spacetime, Disk Equilibrium, and Thermal Closure** — Equatorial eccentric and circular Kerr geodesic kinematics in ingoing Kerr–Schild coordinates, superposed Kerr–Schild primary and Lorentz-boosted isotropic secondary metric, exact 3+1 ADM decomposition, relativistic equatorial disk equilibrium, covariant rest-frame cooling, and outer constant-accretion boundary collar.
- **Sec. III: Causal General-Relativistic Shear Viscosity** — Physical motivation for simplified Israel–Stewart relaxation over parabolic Navier–Stokes and BDNK for cold supersonic thin disks; covariant stress-energy tensor, exact Lie-derivative elimination of time derivatives and Christoffel symbols, exact 4D trace-free projection, linear dispersion and causality proof, 3+1 Valencia fluxes and curvature sources, stress-ratio limiter, IMEX relaxation, and fixed-point primitive recovery.
- **Sec. IV: Relativistic Secondary Sink, Covariant Torques, and Angular Momentum Balance** — Four-dimensionally covariant isentropic accretion sink, Killing gravitational torque and power, zero-offset relativistic excess accretion torque and power, relativistic eccentric and circular inspiral laws near the Kerr separatrix and ISCO, and radial Killing angular momentum flux conservation.
- **Sec. V: Numerical Methods** — Finite-volume dynamical GRHD discretization, shock-capturing velocity gradients, horizon excision, and dual-object adaptive mesh refinement.
- **Appendix A: Simulation Parameters** — Physical and grid parameters for the AGN-disk EMRI campaign.

## Allowed Numbers in Main-Text Prose
- Exact analytic factors and powers (`1/2`, `1/3`, `2/3`, `4/3`, `9/4`, `2M`, `3M`, `6M`).
- Structural integers (four evolved spatial tensor components in equatorial symmetry, three spatial dimensions, two black holes, four flux channels).
- Standard regime tags when needed.
- No percentages, no tolerance decimals, no wall times, no GPU counts in prose.

## Expert Dictionary
| Use | Instead of |
|---|---|
| supermassive black hole | central hole / SMBH hole |
| secondary black hole | secondary hole / planet |
| black hole | hole |
| innermost stable circular orbit | inner cutoff orbit |
| nonrotating limit | separate Schwarzschild section |
| Numerical methods | solver / pipeline |
| simplified Israel–Stewart formulation | simplified viscous trick |
| trace-free shear tensor | traceless viscosity |
| radial angular momentum balance | torque sum rule |

## Project names (forbidden in paper)
- `nrpic`
- `NRPIC`
- `wt_emri_disk2d`
- `emri_disk_2d`
- `emri_disk2d`
- `sink_hr1000`
- `agndisk_sks_lr200`
- `gb211`
- `login04`
- `B200`
- `Slurm`
- `sbatch`
- `EvalSink2Rates`
- `EvalGRGravForce2`
- `EmriDisk2DSrcTerms`
- `AddCoordTermsEOS`
- `gen_emri_disk2d`
- `plot_sink_study`
- `flatvisc`
- `agndisk_sks_ecc01_lr200`
- `kerr_ecc_geodesic`
- `KerrEccTable`
- `EvalKerrEccState`
- `EccDual1`
- `Dual4`
- `verify_ecc_geodesic`
