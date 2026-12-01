# Scope of core at gate G2

Written 2026-11-28 (batch 42, session core-lead-42) for item C12 of `CHECKLIST.md`. Core has
no scoping note of its own: its scope is the core sheet of the brief and the charter, quoted
here by locator and not restated beyond what the gate needs.

## Sources

- Brief section 9.3, "core: the shared NRPIC implementation" (lines 688-706 of
  `einstein_vlasov_pic_cosmology_agent_brief.en.md`), copied into `coord/CHARTER.md`
  section 9.3: goal, work packages C0 to C4, track-specific criteria ("G2: all of C3 passed,
  core-v0.1 released"), main risks.
- Brief section 9.2 / charter 9.2, the G2 row for every track (line 682): the code paths
  used pass their tests of section 10; three-way convergence in particle number, mesh
  spacing, and gauge or boundary; constraints behave; a first minimal full-GR kinetic run;
  products: verification report, reproducibility package.
- Brief section 10 (lines 834-860): the rows marked CORE form the verification ladder C3:
  geodesics on a fixed background; Oppenheimer-Snyder collapse; oblate and prolate
  collapse; spherically symmetric Einstein-Vlasov steady states and their stability
  threshold.
- Charter, "What differs from the brief", items 1 and 5: the implementation exists in this
  repository (decision 0002); core documents, re-verifies and tags it; one code base
  (decision 0010).
- Budget: 40 card-hours to the next gate (decision 0006 and the later ones listed by
  `nrpic-run budget`); state in `OPEN.md`, first section.

## The G2 criteria of core, and where each is judged

| Criterion | Where it is judged | Exit condition used |
|---|---|---|
| Ladder row 1, geodesics | `verify/LADDER.md` row 1; CHECKLIST C1 | order and conserved quantities on Kerr to the published digits (regression G) |
| Ladder row 2, Oppenheimer-Snyder | row 2; C1 | horizon-mass error of the same order as the paper's (regression O: 3.5e-4 at formation) |
| Ladder row 3, oblate and prolate collapse | row 3; C1, C7 | horizon of the prolate model at the paper's time at two resolutions with the mass deficit falling; an oblate model from a released component at two resolutions |
| Ladder row 4, cluster stability threshold | row 4; C1, C7 | the fates of the paper's models, and a threshold bracketed on one mesh by the rule written before the runs (JOURNAL 2026-11-21T20:26Z); still open: a criterion that does not depend on the 300-M window |
| core-v0.1 released | tags core-v0.1 (7daed195) to core-v0.9 (ad54460e) | tag on main |
| Three-way convergence | C2 | one coupled set-up converged in particle number, mesh spacing and gauge or boundary (chosen in batch 42: the Oppenheimer-Snyder collapse) |
| Constraints behave | C3 | constraint norms bounded and converging where measured |
| Minimal full-GR kinetic run | C4 | the dust collapse with Z4c and particles |
| Verification report | C5 | `STAGE_REPORT.md` with `EVIDENCE.md` and `OPEN.md` (decision 0012) |
| Reproducibility package | C6 | `nrpic-stage verify` with the rerun on a clean export |

## Out of scope at G2

Science runs of the tracks; the method directions of brief section 6 except where a track
gate needs one (they are served as releases, `CHANGELOG.md`); performance work beyond what a
gate run needs.
