# Revised Story Outline (~1000 words)

## Title & Framing
**3+1 Einstein--Maxwell--Vlasov Simulations of Dynamical Extremal Black Hole Formation, Coulomb-Barrier Criticality, and Weak Cosmic Censorship**

## Abstract Story (Plain Prose, Zero Equations or Symbols)
Extremal and near-extremal black holes stand at the boundary between regular event horizons and naked singularities.
Analytic constructions establish that collisionless charged matter can saturate the extremal limit or shed excess charge outside a trapping horizon, yet dynamical three-dimensional evolutions of relativistic charged plasmas from weak fields through horizon formation have remained out of reach.
We present a covariant three-plus-one Einstein--Maxwell--Vlasov particle-in-cell solver built on block-structured adaptive mesh refinement and use it across twenty-seven GPU-accelerated simulations to explore extremal black hole formation and cosmic censorship in full general relativity.
By pairing Z4c moving-puncture metric evolution with hyperbolic divergence-cleaned Maxwell fields, exact charge-conserving Esirkepov current deposition across fourth-order implicit Gauss--Legendre particle substeps, and a causal horizon-interior freezing scheme, the method preserves global electric charge to near floating-point precision across gravitational collapse.
Across a radial charge-to-mass sequence, the formed apparent horizons approach the extremal Reissner--Nordström bound monotonically up to an extremality ratio near ninety-nine percent, with irreducible-to-Christodoulou mass ratios dropping toward one half.
Equilibrium Majumdar--Papapetrou clouds remain near static force balance throughout the evolved window, whereas an inward momentum boost drives an otherwise balanced cloud directly across the trapping threshold to form a near-extremal horizon.
When an overcharged outer shell surrounds a neutral collapsing core, electrostatic self-repulsion creates a steep transmission barrier that blocks slow infall; increasing inward momentum pushes capture through a sharp transition before relativistic kinetic energy growth lowers the final charge-to-mass ratio.
Globally overcharged clouds avoid naked singularities through two distinct routes: uniformly overcharged clouds disperse before trapping occurs, while radially stratified overcharged clouds selectively capture their sub-extremal cores and eject their overcharged mantles to infinity.
Three-dimensional rotating and prolate evolutions starting from unmagnetized clouds amplify dipole-quadrupole magnetic fields via collapse currents, remain strictly inside the Kerr--Newman extremal bound, and radiate quadrupolar gravitational wave bursts.

## I. Introduction
Near-extremal black holes anchor tests of weak cosmic censorship, the third law of black hole thermodynamics, and kinetic astrophysics in strong gravity.
Foundational arguments by Penrose, Christodoulou and Ruffini, Wald, and Israel established why adiabatic particle accretion fails to overspin or overcharge an existing black hole.
Kehle and Unger recently proved rigorously in spherical symmetry that dynamical gravitational collapse of charged collisionless matter or charged scalar fields can form exactly extremal Reissner--Nordström black holes, circumventing the quasi-static third-law obstruction while preserving weak cosmic censorship.
Extending these insights beyond spherical symmetry and test-matter approximations requires solving the full coupled three-plus-one Einstein--Maxwell--Vlasov system dynamically from regular initial data through apparent horizon formation.

## II. Formulation and Numerical Methods
We evolve the spacetime metric in the conformal Z4c formulation using moving-puncture $1+\log$ lapse slicing ($\alpha$) and Gamma-driver shift ($\beta^i$), where $\gamma_{ij} = \chi_{\rm conf}^{-1}\tilde{\gamma}_{ij}$ splits the spatial metric via conformal factor $\chi_{\rm conf}$ and $\mathcal{H}, \mathcal{M}_i$ denote the Hamiltonian and momentum constraints.
Electromagnetic fields $(E^i, B^i)$ obey Maxwell's equations coupled to scalar divergence-cleaning variables $(\Psi, \Phi)$ that damp constraint drift across mesh interfaces at speed $c$.
The collisionless charged plasma obeys the relativistic Vlasov equation sampled by Lagrangian macroparticles carrying invariant mass $m_p$ and charge $q_p$.
Each time step advances metric and electromagnetic fields via fourth-order Runge--Kutta while integrating particle trajectories $(x_p^i, u_{p,i})$ with a fourth-order implicit two-stage Gauss--Legendre symplectic scheme.

Two algorithmic choices guarantee exact charge accounting across gravitational collapse.
First, particle current density $\mathcal{J}^i$ is deposited along each implicit substep via cell-split Esirkepov zig-zag weighting so active mesh cells satisfy discrete charge continuity $\partial_t \tilde{\rho}_Q + \partial_i \mathcal{J}^i = 0$ identically, while hyperbolic cleaning $(\Psi,\Phi)$ damps residual divergence violations introduced at coarse--fine mesh-refinement prolongation interfaces and initial data.
Second, standard moving-puncture particle excision deletes neutral particles near the central trumpet, because removing charged particles breaks Gauss's law $\partial_i\mathcal{E}^i = 4\pi\tilde{\rho}_Q$ and launches spurious $\Psi$ waves that erode exterior flux.
For charged plasmas we retain every macroparticle globally and apply causal horizon-interior freezing once a particle sinks deep inside the apparent horizon ($\alpha < \alpha_{\rm fz}$ or $\chi_{\rm conf} < \chi_{\rm fz}$, far below the horizon lapse $\alpha_{\rm AH}$).
Setting the frozen velocity to zero enforces $\mathcal{J}^i = 0$ identically under Esirkepov deposition, and skipping degenerate $(E, S_i, S_{ij})$ matter accumulation at those interior points leaves the exterior and horizon causally untouched while static $\tilde{\rho}_Q$ sustains the exact exterior electric flux.
Initial data solve the extended conformal thin-sandwich constraints on concentric mesh-refined boxes, with horizon finder integrations returning Christodoulou--Ruffini mass $M_{\rm CR}$, irreducible mass $M_{\rm irr}$, electric charge $Q_{\rm AH}$, angular momentum $S_{\rm AH}$, dimensionless load $\chi_Q$, spin $\chi_S$, combined Kerr--Newman parameter $\chi_{\rm KN} = (\chi_Q^2 + \chi_S^2)^{1/2}$, and extremality gap $\epsilon_{\rm ext} = (1 - \chi_{\rm KN}^2)^{1/2}$.

## III. Verification and Gauge Invariance (Figure 1)
To separate spatial discretization error from particle noise and coordinate choice, we run a five-simulation convergence and gauge audit around the fiducial collapse model with $q/m = 0.95$ and initial inward momentum $p_{\rm in} = 0.25$.
Global electric charge conservation holds to relative drift $|Q_{\rm em}(t)-Q_{\rm em}(0)|/Q_{\rm em}(0) \le 2.3 \times 10^{-14}$ across all resolutions.
Horizon observables $(\chi_Q, M_{\rm CR})$ converge monotonically at fourth-order Richardson accuracy across base grid resolutions $N_0 = 32, 64, 96$.
By contrast, the volume-averaged Hamiltonian constraint residual $\mathrm{RMS}(\mathcal{H})$ is governed by macroparticle shot noise rather than grid spacing: refining the finest mesh at fixed total particle count leaves slightly fewer particles per fine cell, whereas raising the macroparticle count drops initial $\mathrm{RMS}(\mathcal{H})$ by more than a factor of four.
Varying the $1+\log$ slicing response shifts the coordinate lapse on the apparent horizon, yet physical dimensionless charge $\chi_Q$ agrees within $0.0013$ and $M_{\rm CR}$ within a fraction of a percent, confirming gauge-invariant horizon physics.

## IV. Dynamical Approach to the Extremal Ladder (Figure 2)
We next construct a radial collapse family spanning neutral collapse to unity charge-to-mass ratio ($q/m \in [0, 1]$) with seven to eight concentric refinement levels and radial infall momentum $p_{\rm in} = 0.25$.
Sub-extremal clouds undergo monotonic gravitational collapse; stronger electrostatic repulsion delays horizon formation from $t_{\rm AH} \approx 7.6\,M_0$ at $q/m=0$ to $t_{\rm AH} \approx 38.6\,M_0$ at $q/m=0.995$.
Measured on the settled apparent horizons, $\chi_Q$ climbs monotonically from zero to $0.990$, narrowing the extremality gap $\epsilon_{\rm ext}$ to $0.142$.
In parallel, the ratio of irreducible mass to Christodoulou--Ruffini mass, $M_{\rm irr}/M_{\rm CR} = (1+\sqrt{1-\chi_Q^2})/2$, drops steadily from unity toward the extremal Reissner--Nordström limit $0.5$, while the coordinate horizon radius and surface lapse plunge.
At exact charge-to-mass balance ($q/m = 1$) with zero initial radial momentum, the Majumdar--Papapetrou cloud remains near static force balance throughout the evolved window without forming an apparent horizon.
Injecting an inward momentum boost ($p_{\rm in} = 0.35$) overcomes electrostatic balance and drives direct collapse to a near-extremal black hole with $\chi_Q = 0.988$, slightly below the $q/m=0.995$ run because stronger initial kinetic energy adds gravitational mass relative to conserved charge.

## V. Coulomb-Barrier Criticality and Weak Cosmic Censorship (Figures 3 and 4)
Why does dynamical collapse preserve weak cosmic censorship when matter starts with steep electrostatic repulsion or globally super-extremal charge?
Two dedicated simulation families isolate the governing nonlinear mechanisms.
In the two-shell Kehle--Unger barrier sequence (Figure 3), a neutral inner core collapses toward a black hole beneath an outer charged shell whose own electrostatic self-repulsion ($q_2/m_2 = 2.25$) creates an effective potential barrier despite total mass exceeding total charge.
Without inward shell momentum ($p_{\rm in,2} = 0$), Coulomb self-repulsion holds most of the outer shell outside the core, yielding $\chi_Q \approx 0.255$.
Stepping $p_{\rm in,2}$ upward drives barrier transmission through a sharp transition until full shell capture ($\eta_{\rm cap} \to 1$) occurs above $p_{\rm in,2} \approx 1.15$, lifting $\chi_Q$ to $0.866$ before relativistic kinetic-energy growth at $p_{\rm in,2} = 1.60$ produces a discontinuous upward jump in horizon mass and lapse that lowers $\chi_Q$ to $0.787$.

In the super-extremal censorship suite ($Q_0/M_{\rm ADM} > 1$, Figure 4), uniformly overcharged collisionless clouds ($q/m = 1.40$) disperse completely under electrostatic repulsion without forming any trapped surface.
Across three radially stratified clouds pairing a sub-extremal core ($q_{\rm in} = 0.70$) with an overcharged outer mantle ($q_{\rm out} = 2.10\text{--}2.65$, total $Q_0/M_{\rm ADM}$ up to $1.21$), self-consistent evolution drives mass segregation: the sub-extremal core traps into an apparent horizon at $t_{\rm AH} \approx 12.6\text{--}13.8\,M_0$ while Coulomb repulsion accelerates the overcharged outer mantle outward to infinity, as visible in the equatorial charge density slices from initial particle-in-cell setup through mantle ejection.
Every stratified final state locks tightly onto $\chi_Q \approx 0.804\text{--}0.809$, demonstrating self-regulated charge shedding inside weak cosmic censorship.

## VI. Rotating Kerr--Newman and Prolate Collapse (Figure 5)
Removing spherical symmetry tests magnetic field generation, combined spin-charge extremality, and gravitational wave emission.
Three full three-dimensional runs evolve initially unmagnetized rotating and prolate axisymmetric configurations ($E_B/M_0 < 10^{-7}$ at initialization).
In rotating clouds (`C1`, `C2`), differential collapse and orbital shear drive azimuthal electric currents $J_\phi$ that amplify dipole-quadrupole magnetic energy $E_B$ smoothly before apparent horizon formation; in non-rotating prolate collapse (`C3`), magnetic amplification concentrates sharply during late near-horizon axisymmetric compression around $t \approx 36\,M_0$ and reaches a peak within a factor of two to three of the rotating runs.
All three horizons reside strictly inside the Kerr--Newman extremal unit circle $\chi_{\rm KN} = (\chi_Q^2 + \chi_S^2)^{1/2} < 1$, reaching $\chi_{\rm KN} = 0.939$ in the near-extremal rotating case and $\chi_Q = 0.957$ in the prolate run without forming a spindle singularity.
Extraction of the Weyl scalar quadrupolar mode $r\Psi_4^{2,0}$ at $r_{\rm ext} = 20\,M_0$ reveals clean collapse bursts and ringdown onset whose peak amplitude narrows and weakens as electrostatic pressure opposes rapid quadrupole collapse.

## VII. Conclusions and Outlook
Full three-plus-one Einstein--Maxwell--Vlasov evolutions establish four general physical principles alongside a verified computational methodology:
(1) exact substep Esirkepov current deposition paired with hyperbolic divergence cleaning and causal horizon-interior freezing allows charged particle-in-cell horizons to reach $\chi_Q \approx 0.99$ without violating Gauss's law;
(2) kinetic momentum boosts breach static Majumdar--Papapetrou balance to form dynamical near-extremal Reissner--Nordström horizons, while relativistic kinetic-energy growth caps $\chi_Q$ along boosted over-barrier trajectories;
(3) self-repulsive Coulomb barriers generate sharp transmission thresholds and radially stratified super-extremal matter protects weak cosmic censorship by selective core capture and mantle shedding rather than uniform dispersal; and
(4) non-spherical charged collapse builds magnetic fields from initially unmagnetized matter while remaining bounded strictly inside the Kerr--Newman extremal circle and radiating quadrupolar gravitational bursts.
Future work will apply bisection along the trapping threshold to resolve discrete critical scaling near $p_{\rm in}^*$, extend extractions to asymptotic late-time Kerr--Newman quasi-normal ringing, and couple radiative pair plasma microphysics.

## Appendices
- **Appendix A:** Complete 27-run simulation ledger covering Campaign R (resolution and slicing audit), Campaign A (extremal ladder), Campaign B1 (two-shell barrier), Campaign B2 (censorship shedding vs dispersal), and Campaign C (3D Kerr--Newman and prolate). (Referenced full machine-precision metrics in Supplemental Material.)
- **Appendix B:** Quasi-local electromagnetic horizon surface integral definitions on the pseudospectral apparent horizon mesh (`Q_AH`, `P_AH`, `M_irr`, `M_CR`, `chi_Q`, `chi_S`, `chi_KN`, `eps_ext`).
