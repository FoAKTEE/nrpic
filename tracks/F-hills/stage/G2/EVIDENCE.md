# EVIDENCE: F-hills G2 (verified capability), as the package stands on 2026-12-06 14:30 UTC (batch 78)

Written by the lead of batch 78 after the readings of q0177 (the 80-M member) and q0178 (the clump alone).
Not a gate claim: G2 is NOT complete (OPEN.md). Criteria: the scope text as it stands
(`novelty/scope/SCOPE.md` l. 132-136, decision 0053 item 2), amended by decision 0054 item 1 ((G2-b) two
meshes of one passage, difference reported, no order; (G2-a) at D >= 2 moved to G3), rulings 0059 item 3,
0069 item 4, 0072 item 5, 0075 item 9 and 0088 item 4 (allotment 70 card-hours). Item ids are those of
`CHECKLIST.md`. Every number below carries a run id; the readers are registered; figures are in the
reading's run directory under `scratch/F-hills/<run id>/` and were read by the lead of the batch named.
Labels: [VERIFIED] (from the run named), [BACKGROUND], [JUDGEMENT].

## What is met or measured

| item | state | evidence |
|---|---|---|
| C2 mesh leg, passage | MEASURED, no convergence of the fate | P1b at m/12 (C + C2, F-20261121-203247-961801d + F-20261126-131751-89eaff8) and m/16 (A + A2, F-20261121-203144-b2cf16b + F-20261124-210400-902c650) to 200 M give different fates: m/12's pair merges with itself at 137.75 M, m/16's m1 merges with M at 137.5 M (reader F-20261201-124822-9949682, fig_b46_two_res.png) [VERIFIED]. They agree in pair phase within 1.35 deg and separation within 0.08 M to 40 M, within 5 deg and 0.45 M to 60 M (b46, b56 readers) [VERIFIED]. |
| C2 mesh leg, pair alone: m/12 not admissible | MET (as a negative) | m/12 departs from m/16 by 95.6 deg and 3.4 M over 0-140 M; the P61-1 bound (5 deg, 0.15 M) is crossed at 42.1 M (separation) and 58.7 M (phase) (q0129 F-20261201-132855-a0e2e04, reader F-20261202-141448-22e24f6, fig_b64_pair_close.png; repeated by F-20261206-140219-ac12539) [VERIFIED]. |
| C2 mesh leg, pair alone: m/24 against m/16 to 30 M | MET (decision 0072 item 5 test PASSED, decision 0088 item 4) | 1.2-m finest region: |da| 0.0097 M at 27.75 M (bound 0.022 M), max |dphi| 0.064 deg, max |ds| 0.0023 M to 30 M; region 1.2 m against 1.8 m at m/16: |da| 0.0004 M (q0162 F-20261202-152136-83588e1, q0166 F-20261202-225041-da61d34; reader F-20261204-114833-4a5537b, fig_b75_pair12.png) [VERIFIED]. |
| C2 mesh leg, pair alone: m/24 against m/16 to 80 M (P76-1 = P60-1 as written) | MET in all four clauses (batch 78) | m/24 at 1.2 m (q0162 + q0177 F-20261204-133539-46cbefe, joined) against bin_m16 (R16n + B + B2): max |dphi| 4.144 deg at 80.0 M (bound 5), max |ds| 0.0822 M at 73.5 M (bound 0.15); first separation minimum 3.0377 M at 73.863 M against 3.1199 M at 73.906 M: dt -0.043 M (bound 2), depth -0.082 M (bound 0.15) (reader b76_pair80.py, F-20261206-140219-ac12539, fig_b76_pair80.png; the reader reproduces the 30-M reading to 0.0 in 169 numbers, F-20261206-135735-cd775d3) [VERIFIED]. The lead's expectation (each value 2.5 times or more inside its bound) is refuted: 1.2x on phase, 1.8x on separation and depth. No order is claimed. |
| C7 judged on the m/16 family (0072 item 5, 0059 item 3(b)) | STATED to 80 M; NOT MET for the encounter | m/16 is admissible for the pair to 80 M, through the pair's own first pericentre (3.12 M), error at most 4.14 deg and 0.082 M (row above) [VERIFIED]. In the passage the pair's pericentre is deeper, 2.110 M at 76.37 M (A2, JOURNAL batch 25), and the encounter with M comes after 80 M (pair centre of mass 13.06 M from M at 96.25 M; m1 enters M at 137.5 M; m2 closest approach 8.733 M at 134.3 M) [VERIFIED]. No second admissible mesh covers the encounter or the fate, which stay unverified (0059 item 3(a)). Whether the 80-M statement is a sufficient capability for G3 is for the gate review. |
| C3 constraints | MEASURED | volume rms of H on the 0.5-M schedule: m/16 at most 6.2e-5, m/12 at most 1.445e-4 (to 134.5 M), one off-schedule row of m/12 at 1.0e-2 (123.281 M) unexplained (asked of core, outbox b46) (F-20261201-124822-9949682, fig_b46_two_res.png panel 4); m/24 at 1.2 m at most 2.51e-5 to 80 M against bin_m16's 6.21e-5 (F-20261206-140219-ac12539) [VERIFIED]. |
| C4 first minimal full-GR kinetic run | MET (as a run; its criterion C8 fails) | the clump alone, y_c 0.819 cluster of mass 1, 1e4 particles, cells M/2, 0-1600 M on release core-v0.13 (q0178 F-20261204-135740-5868ebb, 0.727 card-hours): 10000 particles kept, none excised or escaped, every history value finite, H-norm2 from 0.035 at t = 0 to below 1.2e-2 after 10 M and 9.6e-4 at 1600 M (readers F-20261206-135821-3a00e1e, F-20261206-140026-c8fccae; fig_clump.png, fig_b78_clump.png) [VERIFIED]. |
| C8 relaxation of an isolated clump | FAILED by the rule fixed before the run (P76-3d) | r10 drift over 200-1600 M: slope -7.94e-5 +- 2.28e-5 per M, t_relax 1259 M, 2-sigma range 800-2954 M, below 16000 M (ten P1b passage times) (F-20261206-140026-c8fccae) [VERIFIED]. The profile changes within one passage time: r50 to 0.877 and r90 to 1.095 of their t = 0 values at 1600 M; the central lapse swings by up to 0.023 (half-swing per 100 M), leaving 0.80-0.82 from 277 M on [VERIFIED]. The same core oscillation of this model is on record for the original build, independent of seed, sampler, particle number (1e3, 1e4), time step and cell size, cause not determined; the least compact model y_c 0.900 oscillates three to four times less (`docs/TESTLOG.md`, "Stable cluster to 1200 M", "Stable cluster at half the cell size", "Least compact cluster model") [BACKGROUND]. No cause is named by this track. |
| finder (0053 item 2, 0057 item 3, 0059 item 1) | MET for the passage at 110 M and for the 1.2-m members | offline polished searches on A2's restart files at 90, 110, 128 M; finer grid +1.7e-4 to +1.9e-4 relative at 110 M (F-20261128-183230-662ac2d, F-20261128-190120-b4f091c, F-20261201-124133-a982379); 1.2-m decks carry ntheta 17, lmax 16; the 80-M member found both member horizons in all 2561 searches to 79.97 M, masses 0.12721-0.12744 and 0.12730-0.12769 (F-20261206-140219-ac12539) [VERIFIED]. The 200-M cases on the finer grid (G46-2) are not done. |
| Newtonian references | MET for G1, extended | fate map of P1b: fate constant within +-15 deg of the deck's phase (F-20261201-124414-d5e5447); a 1PN reference cannot decide the meshes (F-20261202-054247-1cf066a); state-continued Newtonian fates withdrawn (F-20261202-055400-1b90d16, P56-5 refuted) [VERIFIED]. |
| card memory (decisions 0087, 0088 item 2) | MEASURED | 24.4 MiB per slot for pair decks, 26.2-26.3 for passage decks (F-20261204-114833-4a5537b); the 80-M member 73033-73125 MiB on 3000 slots in every segment (F-20261206-140219-ac12539); the clump deck 12281 MiB on 1024 slots, 12.0 MiB per slot (F-20261206-140026-c8fccae) [VERIFIED]. |
| C19 null results and failed runs | MET | failed predictions listed in CHECKLIST C19 and JOURNAL batches 42-78; every run has a manifest under `runs/`. |

## What is not met (details and costs in OPEN.md)

- C7: the encounter pericentre of the passage on two admissible meshes (stated to 80 M only).
- C8: failed by its rule on the first clump member; cause not determined.
- C2 gauge and particle-number legs, C9 (first clump passage), C10-C13 figures in the note, C17 note v3,
  C18 fresh verifier, C5/C14 STAGE_REPORT, C6 full checksum pass.

## Card-hours toward G2

70 allotted (decision 0088 item 4). Used 62.94 (`nrpic-run budget`, 2026-12-06 14:05 UTC: q0177 9.20,
q0178 0.73), reserved 0; free 7.06.
