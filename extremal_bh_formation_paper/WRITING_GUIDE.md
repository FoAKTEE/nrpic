# Writing Guide — Extremal Black Hole Formation in 3+1 Einstein-Maxwell-Vlasov

The per-paper layer of the paper-writing principles (Sec. 0). Keep this file outside the
manuscript repository (7.1). `check_manuscript.py` loads it automatically.

## Journal and tone (2.8)

- Target journal: Physical Review X (`aps,prx,twocolumn,10pt`, REVTeX 4.2)
- Where the methods go: Main text presents the covariant Einstein--Maxwell--Vlasov formulation, exact discrete conservation methods, horizon-interior causal regularization, and the dynamical collapse results. Numerical convergence and gauge invariance open the results (Sec. III), scenario tables live in Appendix A, electromagnetic horizon integral derivations live in Appendix B, and the full quantitative 27-run ledger lives in the Supplemental Material (`supplement.tex`).
- Tone: Concise American English in Physical Review style; physical objects and active verbs; zero hype, zero AI filler, zero contrastive negations, zero trailing participial commentary.

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Numerical relativity | Brief plain-language explanation of cell-split Esirkepov current deposition, implicit Gauss--Legendre particle pushing, and hyperbolic Maxwell divergence cleaning at first use. |
| Relativistic plasma and kinetic physics | Brief plain-language explanation of Z4c conformal constraint damping, $1+\log$ lapse slicing, Christodoulou--Ruffini mass, and isolated-horizon spin integrals at first use. |
| Mathematical relativity | Clear operational correspondence between continuous Kehle--Unger barrier tuning, weak cosmic censorship shedding, and nonlinear three-dimensional apparent horizons. |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | Steps of the argument | I. Introduction; II. Covariant Formulation and Numerical Methods; III. Convergence, Conservation, and Gauge Invariance; IV. Spherical Approach to Extremality and Majumdar--Papapetrou Balance; V. Dynamical Charging Barriers and Weak Cosmic Censorship; VI. Three-Dimensional Kerr--Newman and Prolate Collapse; VII. Conclusions |
| Subsection | Physical axis per section | Sec. II: Covariant 3+1 Einstein--Maxwell--Vlasov system, Numerical methods; Sec. V: Kehle--Unger two-shell charging across the Coulomb barrier, Kinetic charge shedding in globally overcharged clouds |

Special cases entered as limits (2.2):
- Neutral gravitational collapse enters as the $q/m \to 0$ limit inside Sec. IV.
- Static Majumdar--Papapetrou force balance enters as the $p_{\rm in} \to 0$, $q/m = 1$ limit inside Sec. IV.
- Axisymmetric nonrotating collapse enters as the vanishing angular momentum limit inside Sec. VI.

## Allowed numbers (4.1)

- Exact analytic factors and powers: $1/(4\pi)$, $1/(8\pi)$, $1/(16\pi)$, $4\pi$, $3+1$, $1+\log$, $1/2$, $M_{\rm irr}/M_{\rm CR} \to 1/2$, $2:1$ refinement ratio, two-stage fourth-order, fourth-order, sixth-order.
- Structural integers: four spacetime dimensions, three spatial dimensions, six phase-space dimensions, five simulation families, two regimes (shedding vs dispersal), two-shell geometry.
- Mode and case labels: $(\ell,m) = (2,0)$ quadrupolar gravitational-wave mode, $q/m = 1$ critical charge-to-mass ratio, $\varepsilon_{\rm ext}$, $\chi_Q$, $\chi_S$, $\chi_{\rm KN}$.
- Parameter values defining the displayed curves and captions (detailed run values live strictly in Appendix A and the Supplemental Material): $N_0 \in \{32, 64, 96\}$, $q/m \in \{0, 0.50, 0.75, 0.90, 0.95, 0.98, 0.995, 1.00\}$, $p_{\rm in} = 0.25$ and $0.35$, $p_{{\rm in},2} \in \{0, 0.15, 0.35, 0.55, 0.80, 1.15, 1.60\}$, $Q_{\rm tot}/M_{\rm ADM} \in \{1.032, 1.118, 1.210, 1.202\}$, $r_{\rm ext} = 20 M_0$.

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| Numerical methods | numerical pipeline, solver architecture | any |
| black hole | hole | gravity and astrophysics |
| Esirkepov current deposition | charge deposit trick, current smoothing trick | computational plasma physics |
| Well-Balanced Majumdar--Papapetrou | balanced MP split, static MP trick | numerical relativity |
| apparent horizon | AH surface | numerical relativity |
| charged kinetic plasma | charged particle gas | plasma astrophysics |

## Project names (7.7)

- emv_extremal
- nrpic_emv
- fastflow
- gen_campaign
- harvest_campaign
- gate1
- gate2
- gate3
- cleanroom_gr_variational
- covariant_gr_variational_paper
- Job 241
- Job 242
- b200
- highmem
- gb210
- gb213

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from Appendix A) |
|---|---|---|
| 1 | Resolution refinement reduces Hamiltonian constraint residuals and converges the dimensionless horizon charge ratio while keeping discrete electromagnetic charge conserved to rounding precision and horizon charge invariant under lapse slicing changes. | Appendix A (Convergence and slicing test suite) |
| 2 | Dynamical collapse of charged collisionless dust approaches extremality monotonically across increasing specific charge, whereas an unboosted critical-charge cloud remains suspended in Majumdar--Papapetrou balance and a boosted critical-charge cloud collapses below extremality. | Appendix A (Spherical charge ladder) |
| 3 | Accretion of an overcharged outer kinetic shell onto a neutral Schwarzschild black hole core overcomes the electrostatic Coulomb barrier smoothly as infall momentum increases, peaks in horizon charging fraction near transrelativistic infall, and turns over at ultrarelativistic boost due to kinetic mass inflation. | Appendix A (Two-shell dynamical charging series) |
| 4 | Globally overcharged stratified clouds dynamically expel excess outer charge to leave sub-extremal Reissner--Nordstrom black holes, whereas uniformly overcharged clouds disperse completely by Coulomb repulsion. | Appendix A (Overcharged censorship series) |
| 5 | Rotating initially unmagnetized collapse forms near-extremal Kerr--Newman black holes inside the extremal spin-charge circle while generating strong dipole-quadrupole magnetic fields and quadrupolar gravitational radiation bursts. | Appendix A (Rotating and prolate 3D series) |
