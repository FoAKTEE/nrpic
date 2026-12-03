# Writing guide: Relativistic Accretion Disks Around Extreme-Mass-Ratio Black Hole Binaries

The per-paper layer of the paper-writing principles (Sec. 0). Kept outside `manuscript/` (Sec. 7.1) and loaded automatically by `check_manuscript.py`.

## Journal and tone (2.8)

- Target journal: Physical Review D (with Astrophysical Journal / Physical Review letter-like concision, modeled structurally on Dittmann & Ryan 2024, arXiv:2310.07758).
- Where the methods go: concise physical and numerical setup in Sec. II, full parameter table in Appendix A, convergence tests in Sec. V.
- Tone: concise American English, Physical Review style, zero hype, zero AI filler, physics-first openings.

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Gravitational-wave and EMRI astrophysics | Explain viscous gap opening, Type-I vs Type-II migration torque scaling, and specific angular momentum transfer $l_0$ once in plain physical words. |
| Circumbinary and protoplanetary disk hydrodynamics | Explain moving Kerr–Schild horizon excision, isotropic Schwarzschild secondary metric superposition, and why general-relativistic metric perturbations enter the gas torque. |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | Steps of the physical argument | I. Introduction; II. Relativistic Binary–Disk System and Numerical Methods; III. Disk Morphology and Gap Opening; IV. Gravitational Torques, Accretion, and Migration Regimes; V. Horizon-Scale Structure and Resolution Convergence; VI. Discussion and Conclusions; Appendix A. Simulation Parameters |
| Subsection | Physical mechanism or regime | Shared physical-verdict pattern across sibling sections |

Special cases entered as limits (2.2):
- Single-black-hole viscous disk ($q \to 0$) enters as the axisymmetric baseline inside Sec. II and Sec. III rather than a separate section.
- Nonspinning Schwarzschild limit ($a_1 \to 0$) enters as the baseline configuration of the general spinning Kerr–Schild formulation.
- Newtonian gravity torque enters as the weak-field reference inside Sec. IV.

## Allowed numbers (4.1)

- Exact analytic factors and powers: $1/2$, $3/2$, $2$, $3\pi$, $4$, $5/3$, $r^{-1/2}$, $r^{-3/2}$, $Q^{-2}$, $q^2$, $(q/3)^{1/3}$, $r_+ = 2M$, $r_{\rm ISCO} = 6M$.
- Structural integers: two spatial dimensions, four mass ratios, five refinement levels.
- Labels of cases: $Q = 50, 100, 1000, 10^5$, $q = 0$.
- Defining parameters in figure captions and Appendix A only: $r_{\rm orb} = 10\,M$, $H/R = 0.07$, $\alpha_0 = 0.1$, $r_{\rm cut} = 2.5\,M$, $\beta_{\rm cool} = 0.1$, $M/4$, $M/8$, $M/16$.

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| Numerical methods | pipeline, solver, codebase | any |
| black hole | hole | gravity and astrophysics |
| extreme-mass-ratio binary | EMRI pgen, problem generator | computational astrophysics |
| horizon excision | excision hack, mask trick | numerical relativity |
| circumsecondary minidisk | mini-disk blob, secondary clump | circumbinary disks |
| specific angular momentum transfer | torque-to-accretion ratio | circumbinary disks |
| adaptive mesh refinement | AMR blocks | computational astrophysics |

## Project names (7.7)

- nrpic
- emri_disk_2d
- pilot_8x1gpu
- wt_emri_disk2d
- Stage 5A
- Stage 5B
- prod_500orb
- gb211

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from Appendix A) |
|---|---|---|
| Fig. 1 | Transition from deep eccentric viscous gaps with horizon-crossing accretion streams at $Q = 50, 100$ to partial gaps at $Q = 1000$ and smooth linear spiral wakes at $Q = 10^5$ on a shared surface-density scale. | Appendix A, $200\,T_{\rm orb}$, $M/4$ |
| Fig. 2 | Time evolution of the $Q = 100$ viscous disk from the smooth initial state to a quasi-steady eccentric gap and persistent accretion stream over two hundred orbits. | Appendix A, $Q = 100$, $M/4$ |
| Fig. 3 | Azimuthally averaged density profiles, relative gap depths with and without a secondary accretion sink, thermostat stability around $H/R$, and radial resolution convergence across $M/4$, $M/8$, and $M/16$. | Appendix A, $200\,T_{\rm orb}$ and $20\,T_{\rm orb}$ |
| Fig. 4 | Normalized gravitational torques, transition from $Q^{-2}$ Type-I scaling to gap-opened suppression, inner-versus-outer relativistic torque balance, and primary and secondary accretion rates. | Appendix A, $200\,T_{\rm orb}$ |
| Fig. 5 | Dynamic five-level adaptive mesh refinement hierarchy at $M/16$, zoomed secondary bow shock and circumsecondary minidisk inside the Hill sphere, smooth stream crossing the primary event horizon, and comparison with $M/4$. | Appendix A, $Q = 100$, $M/16$ and $M/4$ |
| Fig. 6 | Global disk mass evolution, resolution convergence of Hill-cut gravitational torque, Lorentz-factor stability, and dynamic mesh-block count across refinement levels. | Appendix A, $M/4$, $M/8$, $M/16$ |
