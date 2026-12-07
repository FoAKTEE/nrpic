# Writing guide: High-order symplectic integration and metric-conservative deposition for general-relativistic kinetic theory

The per-paper layer of the paper-writing principles (Sec. 0). This file and `NOTATION.md` sit one level above the manuscript directory `paper/` (7.1). Where this guide is more specific than the general principles, it governs this paper.

## Journal and tone (2.8)

- Target journal: Physical Review X (REVTeX 4.2, `aps,prx,twocolumn,10pt`).
- Where the methods go: Main text carries the full 3+1 Einstein--Vlasov formulation, fourth-order symplectic pusher, zero-overhead $C^2$ quintic metric reconstruction, conservative AMR deposition, self-adjoint harmonic flux-conservative filter with proofs, causal multi-rate coupling, symmetry-exact QMC sampling, and puncture-split constraint solver; detailed initial-data formulas and quantitative benchmark ledgers live in Appendices and Supplemental Material (2.8, 2.9, 4.4).
- Scope boundary: Strictly collisionless general-relativistic particle-in-cell integration and deposition in canonical Darboux coordinates. Contains zero spacetime DGREM or orthonormal-tetrad Boris pushers and zero collisional/MFM/Cell-BGK closures.
- Tone: Concise, direct Physical Review prose in American English. Zero hype, zero contrastive negation tics, zero meta-discourse, zero trailing participial commentary.

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Numerical relativists | how canonical fourth-order Darboux particle tracking, $C^2$ quintic Hermite metric reconstruction, harmonic metric-weighted refluxing, and causal Runge--Kutta source coupling remove orbit dephasing and curved-metric energy leakage on Z4c adaptive meshes |
| Plasma and kinetic theorists | how 3+1 ADM foliations, Z4c constraint damping, moving-puncture gauges, and harmonic face metric conductances generalize flat-space symplectic pushers and binomial PIC filters to strongly curved black-hole spacetimes |
| Relativistic astrophysicists | how unified massive and null symplectic integration, symmetry-exact QMC sampling, and puncture-split initial data resolve near-extremal zoom-whirl geodesics, unstable light rings, star-cluster collapse, binary black hole formation, and massive-particle recoil |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | Argument steps | Introduction; Collisionless Einstein--Vlasov system in 3+1 form; High-order symplectic tracking and metric-conservative deposition; Strong-field Kerr orbits, null light rings, and static-mesh clusters; Dynamical 3+1 collapse, massive-particle back-reaction, and end-to-end validation; Conclusions |
| Method subsection | Cycle stage | Canonical fourth-order symplectic pusher and metric time interpolation; Zero-overhead $C^2$ quintic Hermite spatial metric reconstruction; Conservative adaptive-mesh stress-energy deposition; Self-adjoint harmonic metric-weighted flux-conservative filtering; Causal stage-accurate spacetime coupling and multi-rate subcycling; Symmetry-exact quasi-Monte Carlo sampling; Initial-data constraint solver, adaptive mesh refinement, and diagnostics |

Special cases entered as limits (2.2): Null photon rays enter as the massless limit ($\varepsilon = 0$) of the unified Darboux Hamiltonian; non-adaptive uniform-mesh conservation enters as the single-level limit of adaptive leaf refluxing; test-particle dynamics enter as the vanishing-mass-ratio limit ($q = 0$) of massive-particle black hole back-reaction.

## Allowed numbers (4.1)

- Exact analytic factors and powers: $8\pi$, $4\pi$, $1/2$, $1/3$, $1/4$, $1/6$, $1/12$, $3/4$, $6/7$, $\sqrt{3}/6$, $\psi^4$, $\psi^6$, $\chi^{-7/4}$, $\Nppc^{-1/2}$, $\mathcal{O}(h^5)$, $\mathcal{O}(h^4)$, $\mathcal{O}(h^3)$, $\mathcal{O}(\Delta t^4)$, $\mathcal{O}(\Delta t^3)$, $\mathcal{O}(\Delta t^2)$, $\mathcal{O}(\Delta t)$.
- Structural integers: $3+1$ dimensions, two-stage Gauss--Legendre, three-stage SSP-RK3, four-stage RK4, three time levels, four ghost cells, six-node quintic stencil, seven-point unsplit filter, four-tuple antipodal pairing, $16$-fold and $24$-fold reflections, Lebedev $6/12/14/26$-point shells, $6$-to-$9$-level adaptive meshes.
- Labels of modes, states, or cases: mass-shell parameter $\varepsilon \in \{0, 1\}$, multi-rate stride $s_{\rm m} \in \{1, 2, 4\}$, filter passes $n_{\rm f}$, quadrupole mode $(2, 2)$.
- Parameter values that define the figures: Kerr spins $a = 0.90\,M$ and $a = 0.999\,M$, photon shell $r_{\rm sph} = 2.20\,M$, dust radius $R_0 = 5\,M$, prolate eccentricity $e = 0.9$ and polar semi-axis $b = 10\,M$, cluster central redshifts $y_c \in [0.28, 0.91]$, mass ratios $q \in \{0, 0.02, 0.05, 0.10\}$, and particle budgets $N \sim 10^4$--$10^5$.

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| black hole | hole (bare) | gravity and astrophysics |
| macroparticle; phase-space packet | superparticle; test weight | kinetic theory |
| graphics accelerator | B200; A100; H100; GPU model name | computing |
| device memory | VRAM | computing |
| baseline second-order NRPIC method | NRPIC Original; baseline code | numerical relativity |
| high-order metric-conservative solver | Our Best; Iter 3; Iter 4; Iter 5; Iteration 3/4/5 | numerical relativity |
| SSP-RK3; three-stage strong-stability-preserving Runge--Kutta | `\texttt{rk3}` | numerical analysis |
| multi-rate stride $s_{\rm m}$ | `\texttt{matter\_stride}` | numerical analysis |
| eighth-order Dormand--Prince reference | `\texttt{DOP853}` | numerical analysis |
| causal stage-accurate source reconstruction | `\texttt{Scheme A}` | numerical relativity |
| apparent horizon | horizon alone when the finder surface is meant | numerical relativity |
| moving-puncture gauge | puncture gauge without first naming $1+\log$ slicing and Gamma-driver shift | numerical relativity |
| monoenergetic cluster | ST model | relativistic astrophysics |
| binary black hole formation in a relativistic cluster | Jeans run | numerical relativity |

## Project names (7.7)

- Boris
- DGREM
- gravito-electric
- gravito-magnetic
- Iter 3
- Iter 4
- Iter 5
- Iteration 3
- Iteration 4
- Iteration 5
- Iteration 6
- B200
- A100
- H100
- VRAM
- build_gpu
- nrpic_cf
- nrpic_geodesic
- nrpic_grlbv
- kernel_test
- gb204
- gb211
- login05
- DOP853
- matter_stride
- filter_mcons
- Bug 6
- Bug 13
- Cell-BGK
- AP-MFM
- MFM

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from the setup table) |
|---|---|---|
| 1 (`fig_cycle`) | Coupled multi-rate collisionless GR-PIC cycle with AMR side branch | Sec. III |
| 2 (`fig_method_pusher_interp`) | Darboux GL4 vs implicit midpoint architecture, three-level time weights, six-node $C^2$ quintic stencil and second-derivative continuity | Sec. III |
| 3 (`fig_method_backreaction`) | Conservative AMR deposition, unsplit harmonic refluxing, causal multi-rate SSP-RK3 timeline, and puncture-split back-reaction loop | Sec. III |
| 4 (`fig_kerr_strong_orbits`) | Near-extremal Kerr 3D rosette, coarse-step zoom-whirl GL4 vs midpoint, and four-whirl position and invariant errors | Appendix B |
| 5 (`fig_kerr_lightring`) | Kerr null spherical photon shell, critical separatrix ray, eight-decade Lyapunov winding slope, and perched light-ring dwell | Appendix B |
| 6 (`fig_kerr_quintic_mesh`) | Six-level Kerr SMR exceedance CDF, radial band across refinement jump, median/p99 drifts with memory ratios, and near-extremal torus comparison | Appendix B |
| 7 (`fig_filter_coupling_verify`) | Constant-state filter error, seven-level AMR filter conservation, causal vs frozen Courant convergence, and Staley lapse bound | Appendix B |
| 8 (`fig_multirate_speedup`) | Kerr unsplit speedup, OS Courant cost scaling, particle-budget Pareto frontier, and critical cluster compensation test | Appendix B |
| 9 (`fig_prolate_spindle`) | Meridional Kretschmann curvature slices and horizon/curvature histories in prolate spindle collapse | Appendix B |
| 10 (`fig_st_clusters`) | Phase-space portraits across four cluster fates, lapse bifurcations, momentum drift, and collapse timing | Appendix B |
| 11 (`fig_binary_cluster`) | Binary black hole equatorial spiral, meridional drift reduction, separation and vertical kick, and horizon growth | Appendix B |
| 12 (`fig_bh_backreaction`) | Massive-particle plunge and puncture recoil on lapse slice, separation/recoil histories, quadrupolar waveforms, and horizon mass/spin | Appendix B |
| 13 (`fig_baseline_vs_highorder`) | End-to-end plunge ladder, puncture filter drift, six-suite error reduction bars, and multi-suite dimensionless speedups | Appendix B |
