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
  - evidence: mesh: two members of P1b (m/12 C + C2, m/16 A + A2) to 200 M give DIFFERENT fates (F-20261201-124822-9949682; decision 0054 item 1(a): difference reported, no order); is m/12 admissible: q0129 (P46). Pair phase (F-20261201-130203-a828483): the meshes agree to 1 deg until 40 M, then diverge through the pair's pericentre. Gauge: held (PLAN 6). Particle number: no particles in the vacuum passage (NA there; clump items 4.4-4.5 not started). | batch 56: the pair alone at m/12 departs from m/16 by 74-79 per cent of the passage's split at 80-105 M (F-20261202-053757-ad526bd, q0129 read to 105 M): m/12 NOT admissible for the pair past about 50 M (0059 item 3(c)); 1PN cannot decide the meshes (F-20261202-054247-1cf066a); next: m/24 pair alone (stage/G2/PHASE_PLAN.md option (d)) | batch 60: the m/24 pair alone does NOT fit one card (4248 MeshBlocks at t = 0, F-20261202-092437-2f2e1f5; no member finer than m/16 of the deck's family fits, F-20261202-092828-b92eb14); per 0069 item 4(c) the D = 1.23 passage cannot be resolved within the allotment on that family; the split is not in the initial data and grows from 5-10 M (F-20261202-093453-5ee7ea6); phase bound fixed (JOURNAL P60-1); options asked of orch (outbox b60-m24-does-not-fit); nothing entered | batch 61 (decision 0072 item 5): accepted under 0069 item 4(c): the passage at D = 1.23 is NOT resolved on the mesh family it was run on (finest region 1.8 m), and the passage item of G2 is NOT MET on that family; approved as the one test of whether a resolvable family exists: bin_m16r12 and bin_m24r12 (1.2-m region) to 30 M, priority 2, retention, judged against P60-1 (restated P61-1); the 80-M member only if |da(m/24r12 - m/16r12)| at 30 M < 0.022 M (P61-2) with the region reading P61-3; else the passage ends as an item of this track's gates and the track proposes what its allotment delivers (PHASE_PLAN section 7) | batch 64: q0129 closed (F-20261201-132855-a0e2e04, read F-20261202-141448-22e24f6): over 0-140 M the pair alone at m/12 departs from m/16 by 95.6 deg and 3.4 M; the P61-1 bound is crossed at 42.1 M (separation) and 58.7 M (phase); the m/12 orbit does not close (e_x 0.109 then at least 0.359) while m/16's does (e_x 0.219 both halves); both 1.2-m members entered (q0162, q0166), waiting; what G2 lacks with card-hours: PLAN section 9 | batch 75: mesh leg, pair alone 0-30 M at the 1.2-m finest region: m/24 - m/16 da 0.0097 M at 27.75 M, dphi 0.064 deg, ds 0.0023 M (0.07-0.10 of m/12 - m/16); region 1.2 m against 1.8 m at m/16: da 0.0004 M (F-20261204-114833-4a5537b; runs F-20261202-152136-83588e1, F-20261202-225041-da61d34); decision 0072 item 5 test PASSES; the 80-M member (first minimum) asked of orch (outbox b75-80m-member-allotment) | batch 76: decision 0088 item 4 raised the allotment to 70 and called for the member; entered q0177 F-m24r12-to80 (run F-20261204-133539-46cbefe, chain of 12 segments, keep-rst 3, priority 5) after P76-1 (P60-1 as written, four clauses) and P76-2 were committed (46cbefe1e); clump-alone particle leg: first member q0178 entered (below, C8) | batch 78: the 80-M member read (q0177 F-20261204-133539-46cbefe joined with q0162; reader F-20261206-140219-ac12539, tested by F-20261206-135735-cd775d3): P76-1 HOLDS in all four clauses, m/24 against bin_m16 to 80 M: max |dphi| 4.144 deg, max |ds| 0.0822 M, first minimum dt -0.043 M and depth -0.082 M; m/16 admissible for the pair to 80 M; particle-number leg: the clump alone at 1e4 only (C8 failed; 1e5 not entered, asked of orch)
- [ ] **C3** Constraints behave
  - status: OPEN
  - evidence: volume rms of H on the 0.5-M schedule: m/16 at most 6.2e-5, m/12 at most 1.445e-4 (134.5 M), one off-schedule row of m/12 at 1.0e-2 (123.281 M, not explained; asked of core) (F-20261201-124822-9949682, fig_b46_two_res.png panel 4) | batch 78: m/24 at 1.2 m at most 2.51e-5 to 80 M, bin_m16 6.21e-5 over the same time (F-20261206-140219-ac12539)
- [x] **C4** A first minimal full-GR kinetic run
  - status: PASS
  - evidence: no kinetic run of this track at G2 yet (clump alone, PLAN 4.4, not designed) | batch 76: deck clump_alone/inputs/clump_alone_m2.athinput (y_c 0.819 cluster, mass 1, 1e4 particles, cells M/2, 1600 M, core-v0.13); processor smoke test F-20261204-133725-31ae175 (P76-3a MET: 400 MeshBlocks, dt 0.125, lapse 0.8094, 10000 particles kept; reading F-20261204-134113-c816cb0, fig_clump.png read); card member q0178 F-clump-alone-m2 entered (cap 2 card-hours), prediction P76-3 | batch 78: q0178 read (F-20261204-135740-5868ebb, 0.727 card-hours; readers F-20261206-135821-3a00e1e, F-20261206-140026-c8fccae, figures read): the run is a first minimal full-GR kinetic run to 1600 M (10000 particles kept, every value finite, H-norm2 9.6e-4 at the end); P76-3b failed in its lapse clause (0.7824-0.8281 against 0.80-0.82), P76-3c failed (r50 0.877, r90 1.095 of t = 0 at 1600 M), P76-3e held

## Main products of G2 (charter 9.2)

- [ ] **C5** Verification report (decision 0012: STAGE_REPORT.md with EVIDENCE.md and OPEN.md; no REPORT.md)
  - status: OPEN
  - evidence: batch 76: EVIDENCE.md and OPEN.md written as the package stands (not complete: the passage item waits for q0177, the clump items for q0178); STAGE_REPORT.md not generated (the package is not ready for a gate review) | batch 78: EVIDENCE.md and OPEN.md rewritten after q0177 and q0178 were read; STAGE_REPORT.md not generated (not ready for a gate review)
- [ ] **C6** Reproducibility package
  - status: OPEN
  - evidence: 

## Track-specific criteria of F-hills for G2 (9.9 Track F: Hills mechanism (S12))

- [ ] **C7** At large pericentre distance the vacuum case returns to the results of the Newtonian and geodesic models and converges with resolution
  - status: FAIL
  - evidence: as amended (0054 item 1: the large-D passage moved to G3; G2 keeps one pericentre on two meshes): the passage at D = 1.23 does not converge in its fate between m/12 and m/16; the Newtonian reference from the deck gives a third fate (m1 ejected, m2 bound); Newtonian fate map F-20261201-124414-d5e5447. Request to orch, outbox batch 46 | batch 61: decision 0072 item 5: the passage item is not met on the 1.8-m family; whether any family resolves it is the 1.2-m pair's test (PHASE_PLAN section 7); C7 stays FAIL | batch 64: unchanged; the 80-M member that a pass of P61-2 would call for (about 10 card-hours) does not fit the about 4 free card-hours after the 1.2-m pair (PLAN section 9) | batch 75: P61-2 PASSES (0.0097 against 0.022 M) with P61-1 and P61-3: a resolvable family exists to 30 M (m/16 and m/24 agree to 7-10 per cent of the m/12 - m/16 split); C7 stays FAIL until the 80-M member (decision 0075 item 9; outbox b75-80m-member-allotment) tests the first minimum; if it holds, C7 is judged on the existing m/16 passage (A + A2) | batch 76: q0177 (the 80-M member) entered with P76-1 written first (JOURNAL batch 76); C7 stays FAIL until it is read (decision 0088 item 4) | batch 78: P76-1 HELD, so C7 is judged on the m/16 family (0072 item 5) by what the meshes agree on (0059 item 3(b)): m/16 admissible for the pair to 80 M (error at most 4.14 deg, 0.082 M; F-20261206-140219-ac12539); the passage's pair pericentre (2.110 M at 76.37 M) is deeper than the 3.12 M tested and the encounter with M (after 96 M; m1 enters M at 137.5 M) is covered by no second admissible mesh: NOT MET as worded for the passage's pericentre about M; stated to 80 M; sufficiency for G3 is the gate review's question; options asked of orch (outbox b78-c7-c8-read)
- [ ] **C8** The numerical relaxation time of an isolated collisionless clump is far longer than the encounter time
  - status: FAIL
  - evidence: clump alone not designed (PLAN 4.4; 2-4 card-hours) | batch 76: first member entered (q0178; deck, IC and smoke test as C4); criterion fixed in P76-3d before the run: t_relax from the drift of r10 over 200-1600 M; MET only if its 2-sigma lower bound is at least 16000 cluster masses (ten P1b passage times for a clump of 0.125 M_BH), FAILED only if its 2-sigma upper bound is below, else UNDECIDED and the 1e5-particle member follows | batch 78: FAILED by the rule (P76-3d): r10 slope over 200-1600 M -7.94e-5 +- 2.28e-5 per M, t_relax 1259 M, 2-sigma 800-2954 M < 16000 M (F-20261206-140026-c8fccae, fig_b78_clump.png); the profile changes within one passage time (r50 -12 per cent, r90 +9.5 per cent at 1600 M); the core oscillation of this model is on record [BACKGROUND docs/TESTLOG.md]; no cause named; the 1e5 member is not called for by the rule (FAILED, not UNDECIDED) and is proposed to orch with a y_c 0.900 alternative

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
  - evidence: failed predictions on record: C42-1, C42-2, C42-3, N46-1 (+-15-deg clause), N46-3 (second band), F42-2 (batch 42); runs registered with manifests (JOURNAL batches 42, 46); batch 56: P56-1, P56-2, P56-4, D56-3 first clause; batch 60: P60-0a-c, P60-0e1, P60-2a (m/8), P60-2b first clause; batch 64: P46-2 second clause, P64-2; first-pass reader F-20261202-141355-94d7541 on record; batch 78: P76-3b (lapse clause), P76-3c, C8 by P76-3d, the expectation bands of P76-1 (all four) and P76-3d, the card-hour and tree bands of P76-2
- [ ] **C20** STATUS.md, JOURNAL.md and HANDOFF.md are current
  - status: PASS
  - evidence: rewritten at the end of batch 78 (commit of this session)
