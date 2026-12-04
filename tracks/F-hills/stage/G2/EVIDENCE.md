# EVIDENCE: F-hills G2 (verified capability), as the package stands on 2026-12-04 14:00 UTC (batch 76)

Written by the lead of batch 76. Not a gate claim: G2 is NOT complete (OPEN.md). Criteria: the scope
text as it stands (`novelty/scope/SCOPE.md` l. 132-136, decision 0053 item 2), amended by decision 0054
item 1 ((G2-b) two meshes of one passage, difference reported, no order; (G2-a) at D >= 2 moved to G3),
rulings 0059 item 3, 0069 item 4, 0072 item 5, 0075 item 9 and 0088 item 4 (allotment 70 card-hours).
Item ids are those of `CHECKLIST.md`. Every number below carries a run id; the readers are registered;
figures are in the reading's run directory under `scratch/F-hills/<run id>/` and were read by the lead of
the batch named. Labels: [VERIFIED] (from the run named), [JUDGEMENT].

## What is met or measured

| item | state | evidence |
|---|---|---|
| C2 mesh leg, passage | MEASURED, no convergence of the fate | P1b at m/12 (C + C2, F-20261121-203247-961801d + F-20261126-131751-89eaff8) and m/16 (A + A2, F-20261121-203144-b2cf16b + F-20261124-210400-902c650) to 200 M give different fates: m/12's pair merges with itself at 137.75 M, m/16's m1 merges with M at 137.5 M (reader F-20261201-124822-9949682, fig_b46_two_res.png) [VERIFIED]. They agree in pair phase within 1.4 deg and separation within 0.08 M to 40 M, within 5 deg and 0.45 M to 60 M (b46, b56 readers) [VERIFIED]. |
| C2 mesh leg, pair alone: m/12 not admissible | MET (as a negative) | m/12 departs from m/16 by 95.6 deg and 3.4 M over 0-140 M; the P61-1 bound (5 deg, 0.15 M) is crossed at 42.1 M (separation) and 58.7 M (phase) (q0129 F-20261201-132855-a0e2e04, reader F-20261202-141448-22e24f6, fig_b64_pair_close.png) [VERIFIED]. |
| C2 mesh leg, pair alone: m/24 against m/16 to 30 M | MET (decision 0072 item 5 test PASSES, decision 0088 item 4) | 1.2-m finest region: |da| 0.0097 M at 27.75 M (bound 0.022 M), max |dphi| 0.064 deg, max |ds| 0.0023 M to 30 M; region 1.2 m against 1.8 m at m/16: |da| 0.0004 M (q0162 F-20261202-152136-83588e1, q0166 F-20261202-225041-da61d34; reader F-20261204-114833-4a5537b, fig_b75_pair12.png) [VERIFIED]. No order is claimed (an apparent order of 8-10 would put m/12 outside the regime of the other two) [JUDGEMENT]. |
| C2 mesh leg, pair alone: m/24 against m/16 to 80 M (first separation minimum) | WAITS | q0177 `F-m24r12-to80`, run F-20261204-133539-46cbefe (job 6202 at entry), predictions P76-1 and P76-2 written and committed before the entry (JOURNAL batch 76, commit 46cbefe1e). |
| C3 constraints | MEASURED | volume rms of H on the 0.5-M schedule: m/16 at most 6.2e-5, m/12 at most 1.445e-4 (to 134.5 M), one off-schedule row of m/12 at 1.0e-2 (123.281 M) unexplained (asked of core, outbox b46) (F-20261201-124822-9949682, fig_b46_two_res.png panel 4) [VERIFIED]. |
| finder (0053 item 2, 0057 item 3, 0059 item 1) | MET for the passage at 110 M and for the 1.2-m members at t = 0 | offline polished searches on A2's restart files at 90, 110, 128 M; finer grid +1.7e-4 to +1.9e-4 relative at 110 M (F-20261128-183230-662ac2d, F-20261128-190120-b4f091c, F-20261201-124133-a982379); 1.2-m decks carry ntheta 17, lmax 16, t = 0 masses within 5.1e-6 of bin_m16's (F-20261204-114833-4a5537b) [VERIFIED]. The 200-M cases on the finer grid (G46-2) are not done. |
| Newtonian references | MET for G1, extended | fate map of P1b: fate constant within +-15 deg of the deck's phase (F-20261201-124414-d5e5447); a 1PN reference cannot decide the meshes (F-20261202-054247-1cf066a); state-continued Newtonian fates withdrawn (F-20261202-055400-1b90d16, P56-5 refuted) [VERIFIED]. |
| card memory (decision 0087, 0088 item 2) | MEASURED | 24.4 MiB per slot for pair decks, 26.2-26.3 for passage decks; blocks in use do not set the peak (F-20261204-114833-4a5537b, fig_b75_memory.png) [VERIFIED]. |
| C19 null results and failed runs | MET | failed predictions listed in CHECKLIST C19 and JOURNAL batches 42-76; every run has a manifest under `runs/`. |

## What is not met (details and costs in OPEN.md)

- C7 (vacuum case returns to the references and converges with resolution, at one pericentre on two
  meshes): FAIL as it stands. It is judged again when q0177 is read: if P76-1 holds in all four clauses,
  m/16 is admissible to 80 M and C7 is judged on the existing m/16 passage (A + A2) by what the meshes agree
  on; if not, the passage at D = 1.23 ends as a gate item (decision 0072 item 5).
- C4, C8 (first kinetic run; relaxation of an isolated clump): deck `clump_alone/inputs/clump_alone_m2.athinput`
  and its processor smoke test (F-20261204-133725-31ae175) exist since batch 76; no card member.
- C2 gauge and particle-number legs, C9 (first clump passage), C10-C13 figures in the note, C17 note v3,
  C18 fresh verifier, C5/C14 STAGE_REPORT, C6 full checksum pass.

## Card-hours toward G2

70 allotted (decision 0088 item 4). Used 53.02 (`nrpic-run budget`, 2026-12-04 13:33 UTC), reserved 12 by
q0177; free 4.98.
