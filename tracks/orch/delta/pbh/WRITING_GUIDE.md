# Writing guide: Primordial black holes from inflation in full general relativity

The per-paper layer of the paper-writing principles (Sec. 0 of the paper-writing skill, supplied by the
user on 2026-12-04 as `/u/hwang57/paper-writing-emri.skill`). This file stays outside the manuscript
directory `note/` (7.1). Where it is more specific than the general principles, it governs this paper.
The skill's `check_manuscript.py` loads it automatically (the manuscript directory or one directory up).

## Journal and tone (2.8)

- Target journal: Physical Review X (`\documentclass[aps,prx,...]{revtex4-2}`; the user's decision of
  2026-12-04).
- Where the methods go: appendices and the Supplemental Material. The main text carries the physics
  picture of the method in a few sentences (2.9) and the results.
- Tone: letter-like concision, Physical Review style, American English.
- The technical record (`techpaper/`) is the project's internal record, outside these rules; it may cite
  run identifiers. The PRX manuscript never does (7.5).

## Readers (1.2)

| Community | Minimum background the paper supplies |
|---|---|
| Inflationary cosmology (stochastic inflation, separate-universe methods) | what numerical relativity adds: gradients, shear and constraints after a mode is injected |
| Numerical relativity | the curvature perturbation, the separate-universe approach and the compaction function, each in one plain sentence |
| Primordial-black-hole and gravitational-wave phenomenology | why the abundance depends exponentially on the tail and on the collapse threshold; how the amplitude for all dark matter in black holes follows |
| Field theory (perturbative expansions against exact answers) | the analogy with post-Minkowskian orders against numerical relativity for binary scattering |

## Outline (2.1)

| Level | Axis it splits along | Headings |
|---|---|---|
| Section | the steps of the argument | Introduction; the object (black holes from a transient ultra-slow-roll phase, and the two approximations in the standard chain); the general law (the separate-universe map is exact after the transition, and full GR keeps the field linear); the regimes in amplitude (where each order of field theory leaves the tail); the collapse of realistic peaks; the abundance; Discussion; Conclusions |
| Subsection (regimes) | the amplitude of the peak power | near-Gaussian; mildly non-Gaussian; the strong tail (one shared pattern: power and bispectrum, the tail, where the expansion fails) |
| Appendix | one method each | Numerical methods (stochastic sources in the Einstein equations, gauge, mesh, parameters table); rare-event sampling and its exact weight; the separate-universe map of the model; the compaction function on a lattice |

Special cases entered as limits (2.2): the Gaussian curvature perturbation is the small-amplitude limit of
the general map (no section of its own); the spherical mean profile is the symmetric limit of the
three-dimensional peaks; slow roll is the limit before the transition.

## Allowed numbers (4.1)

- Exact analytic factors and powers: the local non-Gaussianity parameters $f_{\rm NL}=5/12$,
  $g_{\rm NL}=25/108$, $\tau_{\rm NL}=1/4$; the curvature of the potential after the transition,
  $V''/H^2=-7/4$; the pole of the map at $\zeta_{\rm g}=2$; the factor $1/2$ in the map's argument; the
  compaction bounds $2/3$ (type I and type II) and the averaged threshold $2/5$ of the literature; the
  one-loop shift $\sigma_\zeta^2/2$.
- Structural integers: three spatial dimensions; two independent draws per wave vector; the peak at the
  fourth harmonic of the box; the six amplitudes.
- Labels of cases: Case I (the literature's name of the model); type I and type II collapse.
- Parameter values that define the figures: the Hubble-flow parameter $\eta_H = 0 \to 3.5 \to -0.5$ of the
  model; the peak amplitudes $P_{\max}=10^{-3}, 2\times10^{-3}, 5\times10^{-3}, 10^{-2},
  1.5\times10^{-2}, 2\times10^{-2}$ (captions and the parameters table only).
- Everything else (costs, mesh sizes, sample counts, residuals, thresholds measured by us, the amplitude
  for all dark matter) goes to the appendix tables and the Supplemental Material (4.4).

## Expert dictionary (Sec. 6)

| Use | Instead of | Field |
|---|---|---|
| curvature perturbation | zeta field | cosmology |
| separate-universe approach | one-patch delta N | cosmology |
| realization | member | numerical relativity, statistics |
| ensemble | member set | statistics |
| order of the approximation | rung | field theory |
| collapse threshold | threshold line | primordial black holes |
| compaction function | compactness | primordial black holes |
| numerical relativity | full NR code | numerical relativity |
| rare-event sampling | screening | statistics |
| ultra-slow roll | USR phase of the deck | inflation |
| black hole | hole | gravity |
| Numerical methods | pipeline | any |

## Project names (7.7)

The project's intermediate products, which the paper never names (comments and scripts included).

- nrpic
- nrpic_cosmo
- NRCOSMO2
- Track A
- Track E
- techpaper
- DESIGN
- orch-2026
- delta/port
- wt/prod
- core-v0.1
- M1 agent
- TH-1
- TH-2
- S6
- noise_draws
- run_member
- NCSA
- Delta cluster
- A100
- H200

## Figures (Sec. 9)

| Figure | What the reader should see | Defining parameters (cited from the setup table) |
|---|---|---|
| 1 | the ladder: the tail of the compaction function from each order of field theory against numerical relativity; perturbative orders leave the exact answer before the collapse threshold | the six amplitudes |
| 2 | the abundance against the peak amplitude, order by order and from numerical relativity | the six amplitudes |
| 3 | a realistic peak collapsing (or dispersing) in full general relativity, with its spherical mean for comparison | the peak's amplitude and scale |
