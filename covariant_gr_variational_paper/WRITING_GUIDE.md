# Writing guide: Covariant Variational Formulation of Compact Bodies, Relativistic Kinetics, and Extremal Charged Collapse in General Relativity

The per-paper layer of the paper-writing principles (Sec. 0). Keep this file outside the
manuscript repository (7.1). Where this guide is more specific than the general principles,
it governs this paper. `check_manuscript.py` loads this file automatically from the
manuscript directory or one directory up.

## Journal and tone (2.8)

- Target journal: Physical Review X (`aps,prx,twocolumn,10pt`, REVTeX 4.2)
- Where the methods go: The main text carries the physical questions, unifying variational principles, theorems, failure mechanisms, and verification outcomes; a concise "Numerical methods" subsection closes Sec. II. Simulation scenario parameter tables live in Appendix A, extended algebraic proofs live in Appendices B--D, and the complete quantitative numerical ledger (all convergence tables, residual audits, and parameter sweeps) lives in the Supplemental Material (`supplement.tex`).
- Tone: Concise American English with Physical Review Letters economy even at PRX scope; physical subjects and active verbs; zero hype, zero LLM filler, zero contrastive negation clichés, zero trailing participial commentary.

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Numerical relativity | Brief plain-language explanation of discrete exterior calculus cochains, truncated hierarchical B-splines, Anderson--Witting relaxation, and flux-corrected transport at first use. |
| Relativistic plasma and kinetic physics | Brief plain-language explanation of the $3+1$ Arnowitt--Deser--Misner lapse and shift, the contracted Bianchi identity, Detweiler--Whiting puncture splitting, and Bona--Massó $1+\log$ slicing at first use. |
| Gravitational-wave and mathematical relativity | Brief plain-language explanation of symplectic Gauss--Legendre splitting, the Landau--Lifshitz energy frame, and Majumdar--Papapetrou extremal equilibrium at first use. |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | Steps of the logical argument | I. Introduction; II. Master Action and Cotangent Phase-Space Geometry; III. Compact Bodies: Noether Obstruction, Covariant Regularizations, and Self-Torque Elimination; IV. Relativistic Kinetics: Massive and Null Einstein--Vlasov--Boltzmann Systems; V. Charged Plasmas and Extremal Gravitational Collapse; VI. Discussion: Architectural Unification and Regime Selection; VII. Conclusions |
| Subsection | One physical axis per section | Sec. II: Action/Noether identities, Darboux cotangent space, Numerical methods; Sec. III: Noether obstruction, Complementary regularizations, Spurious self-torque mechanisms and discrete reciprocity; Sec. IV: Symplectic transport and AMR conservation, Asymptotic-preserving Boltzmann kinetics; Sec. V: Twisted DEC on curved meshes, Extremal throat degeneracy and critical collapse |

Special cases entered as limits (2.2):
- Affine 12-DOF Cosserat worldtube reduction enters as the small-body ($\sigma \ll \mathcal{R}$) limit inside Sec. III.B.
- Flat-space constant-velocity motion enters as the Minkowski limit inside Sec. III.C.
- Massless null radiation ($\varepsilon = 0$) enters as the $m_s \to 0$ limit inside Sec. IV.A and IV.B.
- Ultrarelativistic self-similar Type II critical collapse enters as the kinetic-dominated limit inside Sec. V.B.

## Allowed numbers (4.1)

- Exact analytic factors and powers: $1/(4\pi)$, $1/(8\pi)$, $1/(16\pi)$, $3+1$, $4/3$ adiabatic index, $c_B^2 \le 1/3$, $1/2$ extremal $1+\log$ lapse coefficient ($\alpha_c \simeq \frac{1}{2}\epsilon_{\rm ext}^2$), $2\epsilon_{\rm ext}^2$ critical-radius shift, $3\sqrt{3}M$ photon-sphere impact parameter, $1/\sqrt{3}$ ultrarelativistic sound speed, $\mathcal{O}(\sigma\nabla g)$, $\mathcal{O}((q/\sigma)^2)$, $\mathcal{O}(q(M_0/R_0)^{5/2})$, $\mathcal{O}((\sigma/R_0)^5)$, $2:1$ refinement ratio, $1+\log$ slicing, $C^1$/$C^2$/$C^4$ regularity orders, $p=2$/$p=3$ spline degrees.
- Structural integers: four spacetime dimensions, three spatial dimensions, six phase-space dimensions, five self-torque mechanisms, two complementary compact-body regimes, twelve Cosserat degrees of freedom, one- and two-stage Gauss--Legendre methods.
- Labels of modes, states, or cases: $\varepsilon = 1$ (massive), $\varepsilon = 0$ (null), $(\ell,m) = (2,2)$ and $(3,3)$ multipoles, $\omega_{220}$ and $\omega_{330}$ fundamental quasinormal modes, Type I and Type II criticality, $U(1)$ gauge symmetry, $\mathrm{AdS}_2 \times S^2$ throat geometry, $2.5\mathrm{PN}$ radiation reaction.
- Parameter values that define the figures: mass ratios $q = 10^{-2}$ and $q = 10^{-3}$, weak-field orbital radius $R_0 = 20 M_0$, extremal charge-to-mass ratio $|Q|/M \to 1$ (up to $0.99999$ in captions/appendix table), cell optical thickness $\kappa_{\rm cell} = 20$ in figure caption/appendix table. All residuals, tolerances, error percentages, sample counts, and raw benchmark metrics live strictly in the Supplemental Material.

## Expert dictionary (Sec. 6)

Add a row whenever a co-author corrects a term. Literal phrases in the **Instead of**
column are flagged automatically by `check_manuscript.py`.

| Use | Instead of | Field |
|---|---|---|
| Noether's second theorem | local Noether identity, second Noether law | general relativity |
| 4D hyperelastic worldtube | elastic blob, smeared solid tube | general relativity |
| nonlinear Detweiler--Whiting puncture split | puncture subtraction trick, ad-hoc puncture split | black hole perturbation theory |
| metric-free Darboux cotangent space | flat momentum space, metric-independent cotangent grid | relativistic kinetics |
| THB-spline | hierarchical mesh spline, truncated AMR spline | computational geometry |
| twisted DEC cochain | staggered dual grid variable, curved Yee slot | discrete exterior calculus |
| GPG extremal gauge | extremal PG gauge, modified PG slicing | numerical relativity |
| Well-Balanced Majumdar--Papapetrou | balanced MP split, static MP trick | numerical relativity |
| Numerical methods | numerical pipeline, solver architecture | any |
| black hole | hole | gravity and astrophysics |

## Project names (7.7)

The project's intermediate products, which the paper never names. `check_manuscript.py`
reads every bullet below automatically (and merges them with `--forbid` if passed).

- cleanroom_gr_variational
- proto_particle
- proto_vlasov
- proto_emv
- audit_tests
- Job 241
- Test 1A
- Test 5A
- #7
- #24
- neon
- carbon
- verifier-carbon
- particle-neon
- particle-carbon
- vlasov-neon
- emv-carbon
- Pillar 1A
- Pillar 1B
- Pillar 1
- Pillar 2
- Pillar 3

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from the setup table) |
|---|---|---|
| 1 | Coordinate smearing violates pointwise covariant conservation linearly in width and blows up Dominant Energy Condition ratios as lapse collapses, whereas the 4D hyperelastic worldtube and nonlinear Detweiler--Whiting puncture split maintain conservation, causal horizon crossing, and zero exterior horizon leakage. | Appendix A (Compact-body conservation and horizon plunge scenarios) |
| 2 | Spurious quadratic self-torque and coarse-fine adaptive mesh interface barriers overwhelm gravitational radiation reaction under non-reciprocal or lagged schemes, whereas covariant self-field subtraction with symplectic Gauss--Legendre integration eliminates all five mechanisms and recovers clean Schwarzschild quasinormal ringdown during plunges. | Appendix A (Weak-field circular orbit, $2:1$ AMR wave crossing, and strong-field plunge scenarios) |
| 3 | Metric-free Darboux cotangent integration carries massive and null trajectories smoothly across a Kerr--Schild horizon, quadratic THB-splines conserve stress-energy integrals across $2:1$ refinement interfaces, and exponential-convex-dual Anderson--Witting plus FCT-limited UGKS preserve four-momentum, entropy production, and strict positivity across vacuum diffusion fronts. | Appendix A (Kerr--Schild geodesic, 2D AMR THB-spline, and relativistic Boltzmann scenarios) |
| 4 | Twisted DEC cochains with cell-split ray-integral current deposition hold curved-space Gauss's law and magnetic divergence to roundoff on dynamically warping 3D metrics and across $2:1$ refinement interfaces, while covariant Maxwell--Z4c cleaning damps injected violations exponentially on collocated grids. | Appendix A (3D warped DEC, 2-level AMR refluxing, and Maxwell--Z4c damping scenarios) |
| 5 | Stationary $1+\log$ trumpets degenerate toward zero lapse as charge approaches mass, whereas GPG extremal gauge maintains second-order covariant conservation, Well-Balanced Majumdar--Papapetrou splitting holds deep extremal throats at roundoff equilibrium, and threshold trajectories exhibit critical slowing down toward extremality. | Appendix A (Reissner--Nordström trumpet, spherical GPG collapse, and Majumdar--Papapetrou throat scenarios) |
