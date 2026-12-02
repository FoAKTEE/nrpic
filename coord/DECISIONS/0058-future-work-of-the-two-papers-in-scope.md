# 0058 The future work of the two stochastic-inflation papers is in scope (amends 0006)

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

To the next gate: E 120. The other allotments stand.

The user, 2026-12-01, after decision 0057 item 5: the future work has to be done as
well. Reading [the orchestrator's]: what arXiv:2512.14649 (paper B) and
arXiv:2401.08530 (paper A) leave to future work is part of the program, not only the
tensor sources. The list below is taken from the sources (locators are line numbers
of `kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex` and
`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`; nothing of either is
committed).

| Item | What the paper leaves open | Locator | Needs |
|---|---|---|---|
| F1 | the transverse projector applied to the anisotropic sector: extraction of scalar-induced gravitational-wave power from a Bunch-Davies vacuum evolved in stochastic numerical relativity; primordial gravitational waves | B 562 | extraction tool (in work, slot 7), runs |
| F2 | the tensor (graviton) stochastic sources | B 693, A 734-781 | source (in work, slot 7) |
| F3 | quantitative comparison of the isotropic and anisotropic parts of the extrinsic curvature, and the anisotropic sector in the momentum constraint during ultra slow roll | B 572 | analysis of existing and new runs |
| F4 | other inflationary histories than the two scenarios | B 520 | decks, references, runs |
| F5 | non-perturbative, non-linear experiments without analytical results; ultra slow roll and the related production of primordial black holes; the debates that rest on the approximations removed | B 543, 587 | runs, statistics (Track E's G3 is its first part) |
| F6 | fully non-linear primordial gravitational waves, scalar-induced ones included | B 587 | F1, F2, runs |
| F7 | non-Gaussianity of a new kind: from additional scalars or from the tensor sector | B 587 | F2, estimators; several fields: source |
| F8 | regimes in which quantum diffusion dominates | B 587 | decks, references, runs |
| F9 | a stochastic integration scheme of proper order in place of the Runge-Kutta step applied to the kicks | B 711 | source |
| F10 | tensor degrees of freedom in a non-perturbative framework, numerically | A 780 | F2, runs |
| F11 | the complete numerical study of the Langevin equations in the uniform-field gauge without the long-wavelength approximation of the Hamiltonian constraint | A 800 | reference code outside the source tree, comparison with the mesh runs |
| F12 | several fields with their anisotropic sources; modified gravity and the effective theory of inflation; spacetimes far from de Sitter | A 895 | several fields: source. The other two: a well-posed formulation first |
| F13 | derivation from a path integral, quantum loops | A 896 | theory, not a run |

1. Order. (a) Capability: F2 and the extraction of F1 are being written (slot 7,
   branch `core/noise-tensor`, decision 0057); F9 and several scalar fields (F12,
   first part) follow as source items of their own, one source session at a time.
   (b) Science, Track E: F1, F3, F6 and F10 on the two scenarios of paper B as soon as
   the tensor capability is checked; F4, F5 and F8 with scenarios chosen from the
   literature for which a published result or an exact limit exists to compare with;
   F7 after an estimator is verified on a field with a known answer; F11 as a
   reference solution. (c) F12's modified gravity and effective theory, and F13: the
   knowledge base collects what a well-posed formulation would be; no implementation
   starts before one is identified, and the working note says so plainly.
2. Rules that stay. Decision 0010 (everything in this AthenaK; the track specifies,
   supplies references and checks). Prediction before every run; each new capability
   is verified against a known answer before a result without one is stated (the
   addendum to gate G2 of decision 0057 item 5(c) covers F2 and F1; F9 and several
   fields get the same). A result of this list for which no reference exists is
   stated as new, with its convergence in mesh, box, step and realisations, never as
   a reproduction.
3. Track E writes the plan (`tracks/E-stoch-inf/future/PLAN.md`): per item the
   scenarios, the reference or exact limit, the criteria, the runs with their cost,
   and which item waits for which capability. An independent reader reviews it
   before production, as for the scope of G3.
4. The working note of the reproduction grows a part for these results; the
   knowledge base surveys, per item, what is published since the two papers.
