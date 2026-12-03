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

- Exact analytic factors and powers: $1/(4\pi)$, $1/(8\pi)$, $1/(16\pi)$, $4\pi$, $3+1$, $1+\log$, $1/2$, $M_{\rm irr}/M_{\rm CR} \to 1/2$, $2:1$ refinement ratio, two-stage fourth-order, fourth-order, sixth-order, eighth-order.
- Structural integers: four spacetime dimensions, three spatial dimensions, six phase-space dimensions, five simulation families, two regimes (shedding vs dispersal), two-shell geometry.
- Mode and case labels: $(\ell,m) = (2,0)$ quadrupolar gravitational-wave mode, $q/m = 1$ critical charge-to-mass ratio, $\varepsilon_{\rm ext}$, $\chi_Q$, $\chi_S$, $\chi_{\rm KN}$.
- Parameter values defining the displayed curves and captions (detailed run values live strictly in Appendix A and the Supplemental Material): $N_0 \in \{32, 64, 96\}$, $q/m \in \{0, 0.50, 0.75, 0.90, 0.95, 0.98, 0.995, 0.999, 0.9995, 1.00\}$, $p_{\rm in} = 0.25$ and $0.35$, $p_{{\rm in},2} \in \{0, 0.55, 0.85, 1.15, 1.45, 1.75\}$, $Q_{\rm tot}/M_{\rm ADM} \in \{1.057, 1.178, 1.202\}$, $r_{\rm ext} = 20 M_0$.

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| Numerical methods | numerical pipeline, solver architecture | any |
| black hole | hole | gravity and astrophysics |
| Esirkepov current deposition | charge deposit trick, current smoothing trick | computational plasma physics |
| well-balanced Majumdar--Papapetrou | balanced MP split, static MP trick | numerical relativity |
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
- gb211
- gb213
- Job 245
- var_benchmarks
- lit-theory
- emv-core
- var-kinetics
- gpu-runs
- viz-notes
- paper-editor

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from Appendix A) |
|---|---|---|
| 1 | Staggered DEC cochains and stage-consistent Esirkepov currents slash local Gauss and magnetic divergence residuals without Dedner cleaning while horizon-penetrating GPG slicing prevents $1+\log$ Hamiltonian constraint spikes and lapse freeze-out at $q/m = 0.999$. | Appendix A (Ablation and convergence suites) |
| 2 | Staggered DEC and GPG collapse of charged collisionless dust reaches $\chi_Q = 0.99873$ ($\epsilon_{\rm ext} = 0.0504$) with smooth horizon lapse $\langle\alpha\rangle_{\rm AH} = 0.201$, whereas an unboosted $q/m = 1$ cloud stays in three-dimensional Majumdar--Papapetrou equilibrium and a boosted $q/m = 1$ cloud collapses below extremality. | Appendix A (DEC+GPG extremal ladder) |
| 3 | Two-shell Kehle--Unger charging ($Q_{\rm shell} = 0.992\,M_0$) overcomes the outer shell's Coulomb self-repulsion smoothly as infall momentum rises, achieves full shell capture ($\eta_{\rm cap} = 1$) and peak $\chi_Q = 0.874$ at $p_{{\rm in},2} = 1.45$, and turns over to $0.823$ at $1.75$ due to kinetic mass inflation. | Appendix A (DEC+GPG two-shell charging series) |
| 4 | Globally overcharged stratified clouds ($Q_0/M_{\rm ADM} = 1.057, 1.178$) expel excess outer electric flux $r^2|\bm{\mathcal{E}}|$ to leave sub-extremal Reissner--Nordstr\"om black holes ($\chi_Q = 0.743, 0.688$), whereas uniform $q/m = 1.40$ disperses completely. | Appendix A (DEC+GPG overcharged censorship series) |
| 5 | Rotating and prolate initially unmagnetized three-dimensional clouds amplify dipole-quadrupole magnetic energy with zero Dedner scalars, reach peak $\chi_{\rm KN} = 0.968$ (settling at $0.918$) inside the extremal unit circle, damp prolate horizon quadrupoles, and radiate quadrupolar gravitational wave bursts. | Appendix A (DEC+GPG 3D Kerr--Newman and prolate series) |
