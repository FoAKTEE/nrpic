# Checklist: F-hills G2

Collected by `harness/bin/nrpic-stage collect F-hills G2` on 2026-12-01T12:47:58Z from `coord/CHARTER.md` (last changed in a61186835) and the brief (sections 13.3 and 13.4).
For each item set `status:` to PASS, FAIL or NA (OPEN until judged) and give the evidence: run ids,
figure files, KB locators, commits. `nrpic-stage report` reads this file; the automated checks are
in VERIFY_RESULTS.md (`nrpic-stage verify`), not here.

## Evidence required at every track's G2 (Verified capability; charter 9.2)

- [ ] **C1** The code paths used by the track pass their tests of §10
  - status: OPEN
  - evidence: 
- [ ] **C2** Three-way convergence in particle number, mesh spacing, and gauge or boundary
  - status: OPEN
  - evidence: mesh: two members of P1b (m/12 C + C2, m/16 A + A2) to 200 M give DIFFERENT fates (F-20261201-124822-9949682; decision 0054 item 1(a): difference reported, no order); is m/12 admissible: q0129 (P46). Pair phase (F-20261201-130203-a828483): the meshes agree to 1 deg until 40 M, then diverge through the pair's pericentre. Gauge: held (PLAN 6). Particle number: no particles in the vacuum passage (NA there; clump items 4.4-4.5 not started). | batch 56: the pair alone at m/12 departs from m/16 by 74-79 per cent of the passage's split at 80-105 M (F-20261202-053757-ad526bd, q0129 read to 105 M): m/12 NOT admissible for the pair past about 50 M (0059 item 3(c)); 1PN cannot decide the meshes (F-20261202-054247-1cf066a); next: m/24 pair alone (stage/G2/PHASE_PLAN.md option (d)) | batch 60: the m/24 pair alone does NOT fit one card (4248 MeshBlocks at t = 0, F-20261202-092437-2f2e1f5; no member finer than m/16 of the deck's family fits, F-20261202-092828-b92eb14); per 0069 item 4(c) the D = 1.23 passage cannot be resolved within the allotment on that family; the split is not in the initial data and grows from 5-10 M (F-20261202-093453-5ee7ea6); phase bound fixed (JOURNAL P60-1); options asked of orch (outbox b60-m24-does-not-fit); nothing entered | batch 61 (decision 0072 item 5): accepted under 0069 item 4(c): the passage at D = 1.23 is NOT resolved on the mesh family it was run on (finest region 1.8 m), and the passage item of G2 is NOT MET on that family; approved as the one test of whether a resolvable family exists: bin_m16r12 and bin_m24r12 (1.2-m region) to 30 M, priority 2, retention, judged against P60-1 (restated P61-1); the 80-M member only if |da(m/24r12 - m/16r12)| at 30 M < 0.022 M (P61-2) with the region reading P61-3; else the passage ends as an item of this track's gates and the track proposes what its allotment delivers (PHASE_PLAN section 7) | batch 64: q0129 closed (F-20261201-132855-a0e2e04, read F-20261202-141448-22e24f6): over 0-140 M the pair alone at m/12 departs from m/16 by 95.6 deg and 3.4 M; the P61-1 bound is crossed at 42.1 M (separation) and 58.7 M (phase); the m/12 orbit does not close (e_x 0.109 then at least 0.359) while m/16's does (e_x 0.219 both halves); both 1.2-m members entered (q0162, q0166), waiting; what G2 lacks with card-hours: PLAN section 9 | batch 75: mesh leg, pair alone 0-30 M at the 1.2-m finest region: m/24 - m/16 da 0.0097 M at 27.75 M, dphi 0.064 deg, ds 0.0023 M (0.07-0.10 of m/12 - m/16); region 1.2 m against 1.8 m at m/16: da 0.0004 M (F-20261204-114833-4a5537b; runs F-20261202-152136-83588e1, F-20261202-225041-da61d34); decision 0072 item 5 test PASSES; the 80-M member (first minimum) asked of orch (outbox b75-80m-member-allotment)
- [ ] **C3** Constraints behave
  - status: OPEN
  - evidence: volume rms of H on the 0.5-M schedule: m/16 at most 6.2e-5, m/12 at most 1.445e-4 (134.5 M), one off-schedule row of m/12 at 1.0e-2 (123.281 M, not explained; asked of core) (F-20261201-124822-9949682, fig_b46_two_res.png panel 4)
- [ ] **C4** A first minimal full-GR kinetic run
  - status: OPEN
  - evidence: no kinetic run of this track at G2 yet (clump alone, PLAN 4.4, not designed)

## Main products of G2 (charter 9.2)

- [ ] **C5** Verification report (decision 0012: STAGE_REPORT.md with EVIDENCE.md and OPEN.md; no REPORT.md)
  - status: OPEN
  - evidence: 
- [ ] **C6** Reproducibility package
  - status: OPEN
  - evidence: 

## Track-specific criteria of F-hills for G2 (9.9 Track F: Hills mechanism (S12))

- [ ] **C7** At large pericentre distance the vacuum case returns to the results of the Newtonian and geodesic models and converges with resolution
  - status: FAIL
  - evidence: as amended (0054 item 1: the large-D passage moved to G3; G2 keeps one pericentre on two meshes): the passage at D = 1.23 does not converge in its fate between m/12 and m/16; the Newtonian reference from the deck gives a third fate (m1 ejected, m2 bound); Newtonian fate map F-20261201-124414-d5e5447. Request to orch, outbox batch 46 | batch 61: decision 0072 item 5: the passage item is not met on the 1.8-m family; whether any family resolves it is the 1.2-m pair's test (PHASE_PLAN section 7); C7 stays FAIL | batch 64: unchanged; the 80-M member that a pass of P61-2 would call for (about 10 card-hours) does not fit the about 4 free card-hours after the 1.2-m pair (PLAN section 9) | batch 75: P61-2 PASSES (0.0097 against 0.022 M) with P61-1 and P61-3: a resolvable family exists to 30 M (m/16 and m/24 agree to 7-10 per cent of the m/12 - m/16 split); C7 stays FAIL until the 80-M member (decision 0075 item 9; outbox b75-80m-member-allotment) tests the first minimum; if it holds, C7 is judged on the existing m/16 passage (A + A2)
- [ ] **C8** The numerical relaxation time of an isolated collisionless clump is far longer than the encounter time
  - status: OPEN
  - evidence: clump alone not designed (PLAN 4.4; 2-4 card-hours)

## Rulings of the orchestrator on the criteria (coord/DECISIONS; check that they apply to G2)

- [ ] **C9** Track F (amends 0005). Mass ratio four for the convergence study and the first scan line; the passage at mass ratio ten follows when the mesh fits. The first passage of a clump binary comes right after the first black-hole passage. (0013)
  - status: OPEN
  - evidence: mass ratio four used for the convergence study (P1b); the first clump passage has not followed (needs 4.4)

## Minimum figures at G2 (brief 13.4)

- [ ] **C10** Schematic: Verification ladder
  - status: OPEN
  - evidence: 
- [ ] **C11** Data figure: Convergence figures (one each for particle number, mesh, gauge)
  - status: OPEN
  - evidence: mesh: fig_b46_two_res.png (F-20261201-124822-9949682); gauge and particle number: none
- [ ] **C12** Data figure: Constraint norms against time
  - status: OPEN
  - evidence: fig_b46_two_res.png panel 4 (both meshes to 200 M); not yet in the note
- [ ] **C13** Data figure: At least one multi-scale slice mosaic with zoom boxes
  - status: OPEN
  - evidence: 

## Package (brief 13.3, decision 0012; judged by the session)

- [ ] **C14** Package documents of decision 0012: STAGE_REPORT.md (nrpic-stage report), EVIDENCE.md, OPEN.md and this CHECKLIST.md in the stage directory; REVIEW.md where the lead rechecked helpers; the scoping text in SCOPE.md or SCOPING.md beside them or in the scope directory, named in the report (no REPORT.md needed)
  - status: OPEN
  - evidence: 
- [ ] **C15** Data figures drawn with /zoom-figure-style from registered run outputs, one script per figure, every PNG looked at
  - status: OPEN
  - evidence: 
- [ ] **C16** Schematics drawn with /sleep-paper-figure-style: track architecture (exists / to be ported / new) and the gate timeline
  - status: OPEN
  - evidence: 
- [ ] **C17** Working note written with /paper-writing; its manuscript checker passed with --compile
  - status: OPEN
  - evidence: 
- [ ] **C18** Verifier subagent (fresh context) wrote VERIFIER.md (decision 0016; VERIFIER_REPORT.md accepted too); every number of the Supplemental Material recomputed from the manifests
  - status: OPEN
  - evidence: 
- [ ] **C19** Null results and failed runs are on record (manifests and JOURNAL)
  - status: PASS
  - evidence: failed predictions on record: C42-1, C42-2, C42-3, N46-1 (+-15-deg clause), N46-3 (second band), F42-2 (batch 42); runs registered with manifests (JOURNAL batches 42, 46); batch 56: P56-1, P56-2, P56-4, D56-3 first clause; batch 60: P60-0a-c, P60-0e1, P60-2a (m/8), P60-2b first clause; batch 64: P46-2 second clause, P64-2; first-pass reader F-20261202-141355-94d7541 on record
- [ ] **C20** STATUS.md, JOURNAL.md and HANDOFF.md are current
  - status: PASS
  - evidence: rewritten at the end of batch 64 (commit of this session)
