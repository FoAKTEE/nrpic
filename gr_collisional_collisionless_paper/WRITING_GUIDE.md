# Writing guide: General-relativistic Lagrangian-basis kinetic theory from collisional shocks to collisionless transport

The per-paper layer of the paper-writing principles (Sec. 0). This file and `NOTATION.md` sit one level above the manuscript directory `paper/` (7.1). Where this guide is more specific than the general principles, it governs this paper.

## Journal and tone (2.8)

- Target journal: Physical Review X (REVTeX 4.2, `aps,prx,twocolumn,10pt`).
- Where the methods go: Main text carries the full 3+1 Einstein--Vlasov--Boltzmann formulation, discrete operator splitting, relativistic one-sided Riemann integrals, Synge thermodynamics, and conservative Cell-BGK algorithm; detailed parameter tables and numerical benchmark ledgers reside in Appendices and Supplemental Material (2.8, 2.9, 4.4).
- Tone: Concise, direct Physical Review prose in American English. Zero hype, zero contrastive negation tics, zero meta-discourse, zero trailing participial commentary.

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Computational astrophysicists (meshless methods) | how 3+1 ADM foliations, Z4c constraint damping, moving-puncture gauges, and canonical Darboux covector momenta generalize Newtonian 6+1D Lagrangian-basis transport to curved dynamical spacetime |
| Numerical relativists | how Lagrangian velocity-basis finite volumes, boosted face-rest-frame pairing, Valencia Synge inversions, and asymptotic-preserving HLLC/Cell-BGK closures bridge collisionless Vlasov matter and relativistic hydrodynamics |
| Relativistic plasma and kinetic theorists | how exact 1D-sliced relativistic antiderivatives, Stroud symplectic cubature packets, and a globally dominating Gamma-mixture Maxwell--J\"uttner sampler preserve positivity, subluminality, and four-momentum across all optical depths |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | Argument steps | Introduction; General-relativistic kinetic system in 3+1 form; Relativistic Lagrangian-basis and hybrid collisional-to-collisionless algorithm; Special-relativistic verification and four-decade optical-depth crossover; Strong-field Kerr shearing and dynamical 3+1 collapse; Conclusions |
| Method subsection | Operator-splitting stage and closure branch | Dual-Lagrangian Strang splitting and meshless partition; Relativistic one-sided vacuum Riemann solver and face velocity; Covariant face-rest-frame pairing and realizability repair; Asymptotic-preserving Synge HLLC blend and Noh thermal conduction; Deterministic Stroud cubature packets and conservative Cell-BGK relaxation; Adaptive curvature coupling and diagnostics |

Special cases entered as limits (2.2): The Newtonian Lagrangian-basis flux enters as the weak-field nonrelativistic limit of the relativistic one-sided Riemann integral; collisionless geodesic transport enters as the zero-cross-section limit of the Darboux Boltzmann law; flat special relativity enters as the Minkowski limit of the 3+1 Z4c system.

## Allowed numbers (4.1)

- Exact analytic factors and powers: $8\pi$, $4\pi$, $1/2$, $1/3$, $1/4$, $2/3$, $\sqrt{3}$, $4/3$, $5/3$, $4\sqrt{2} - 5$, $3/2$, $5/2$, $3$, $h^2$, $\mathcal{O}(1)$, $\Nppc^{-1/2}$.
- Structural integers: $3+1$ dimensions, $6+1$D phase space, ten conserved basis moments, three Strang operators, three-component Gamma mixture, five-degree $14$-point Stroud rules, $8$-point and $27$-point Gauss--Legendre cubature, four decades of optical depth, seven-level adaptive mesh, fifty scaling cycles.
- Labels of modes, states, or cases: $\sigma/\mu_p \in \{0, 2, 15, 10^4\}$, $N_{\rm basis} = 2$, $Q_{\rm SCP} \in \{1, 8, 14\}$.
- Parameter values that define the figures: Kerr spin $a = 0.9\,M$, cloud center $(6.0, 0.0, 1.5)\,M$ and grazing radius, dust sphere radius $R_0 = 5\,M$, bulk boost $|\bar{\bm{u}}| = 3$, wave grids $8^3$--$24^3$, and scaling lattices $N_{\rm lat} \in \{10, 14, 18, 24, 30\}$.

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| black hole | hole (bare) | gravity and astrophysics |
| macroparticle; phase-space packet | superparticle; test weight | kinetic theory |
| graphics accelerator | B200; A100; H100; GPU model name | computing |
| device memory | VRAM | computing |
| moving-puncture gauge | puncture gauge without first naming $1+\log$ slicing and Gamma-driver shift | numerical relativity |
| apparent horizon | horizon alone when the finder surface is meant | numerical relativity |
| continuum MFM solver | baseline MFM; Tier-1 MFM; Opt MFM | computational astrophysics |
| hybrid cubature-packet solver | SCP-AP; vlasov_hybrid | kinetic theory |
| conservative Cell-BGK operator | pBGK; particle BGK debug | kinetic theory |

## Project names (7.7)

- Tier-1
- Opt MFM
- Stage 1
- Stage 2
- Stage 3
- Stage 4a
- Suite 1
- Suite 1D
- Suite 2
- Suite 3
- vlasov_mfm
- vlasov_hybrid
- nrpic_vlasov
- pbgk_diag
- B200
- A100
- H100
- VRAM
- gb204
- gb211
- login05
- build_gpu
- Iter 3
- Iter 4
- Iter 5
- Iteration 3
- Iteration 4
- Iteration 5
- Iteration 6
- Bug 6
- Bug 13

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from the setup table) |
|---|---|---|
| 1 (`fig_grlbv_architecture`) | Dual-Lagrangian Strang cycle, face-aligned relativistic Riemann/HLLC blend, and packet-BGK branch | Sec. III |
| 2 (`fig_sr_validation`) | Second-order warm-wave convergence, covariant vs naive boosted interpenetration, empty-slot filling and collisionless beam accuracy, and exact Taub shock plateau | Appendix B |
| 3 (`fig_optical_depth_crossover`) | Four-decade optical-depth transition in density and energy, constant step cost vs diverging Monte Carlo, and machine-precision energy conservation | Appendix B |
| 4 (`fig_kerr_cloud_pareto`) | Sheared Kerr tidal arc, smooth azimuthal density profile, Killing-invariant drift, and compute-accuracy Pareto frontier | Appendix B |
| 5 (`fig_os_dynamical_collapse`) | Oppenheimer--Snyder central lapse tracking Staley bound, matching horizon mass and excision, Z4c constraint norms, and fifty-cycle strong scaling | Appendix B |
