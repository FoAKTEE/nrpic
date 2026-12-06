# G2 plan of F-hills (lead, batch 42, 2026-11-28), written before any G2 run of this plan

Gate G2 is "verified capability" (CLAUDE.md). Its criteria for this track are the scope text as it
stands (decision 0053 item 2): `novelty/scope/SCOPE.md` l. 132-136, from the brief's track sheet
(brief l. 818). Allotment: 60 card-hours toward G2 (decisions 0048, 0053). Order of the items below:
what could end the plan first (decision 0053 item 2). Labels: [VERIFIED] with a run id or file,
[JUDGEMENT] for estimates.

## 1. What G2 asks (SCOPE.md l. 132-136)

- (G2-a) At D >= 2 the NR binary survives as both references predict (Newtonian three-body and
  HRNA, the geodesic model), and its change of internal energy agrees with HRNA within the
  difference between two resolutions. (Written for q = 10, a_b = 30, r_p >= 13 r_g.)
- (G2-b) Convergence at three resolutions for one r_p.
- (G2-c) For the clump binary (object b): the numerical relaxation time of an isolated clump at
  least ten times the passage time (223 GM/c^3 at q = 10), measured on the clump alone.
- Added by decision 0053 item 2, in its order: the passage at a second resolution past the capture;
  a gauge leg; the finder with its diagnostics, the shear flow where it applies and polishing in
  every run, horizon numbers with their residual; then the first clump passage of decision 0013.

## 2. What exists

| item | runs | state |
|---|---|---|
| passage P1b (q = 4, a_b = 5, r_p = 9.8, so r_t = a_b q^(1/3) = 7.94 and D = 1.23 [arithmetic from the deck `binary_conv/inputs/p1b_R16n.athinput` l. 8]) at m/16 | A F-20261121-203144-b2cf16b + A2 F-20261124-210400-902c650, 0-200 M, 11.77 + 22.39 card-hours | complete (G1): m1 captured (common horizon from 137.5 M), m2 recedes (21.07 M at 200 M) |
| same at m/12 | C F-20261121-203247-961801d + C2 F-20261126-131751-89eaff8, 0-106.69 M, C2 9.37 card-hours | stopped by a Slurm I/O error; continuation queued q0113 (prediction C42); already off the m/16 track at 107 M (fig_b11_passage of F-20261127-232940-3f652bf: m1 lags, m2 closer to M) |
| same at m/8 | P1 F-20261119-150017-b45ec5f, 0-280 M | the binary merges at 48.8 M, a resolution effect (binary_conv README; JOURNAL BC-4): not a usable mesh member |
| pair alone | R8, R12, R16n (F-20261121-130358-6cf186a, -153707-1eaa5d4, -130351-04074e1); B2 at m/16 to 140 M (F-20261126-052133-10f9a5f, 3.52 card-hours) | m/12 = m/16 within 2.1e-3 M to 21 M, m/8 off by 0.06-0.38 M (verifier run F-20261125-175931-32701e4); B2 not analysed |
| Newtonian and HRNA references | `newton3/`, `geodesic_binary/`, `eih/` | complete for G1 (reverse fates of NR from the same deck) |
| finder diagnostics | status files of A2 from 133 M (`-i fastflow_diag.athinput` on core-v0.5) | 'found' is not converged (R25); offline polished searches on restart files work (F42, batch 42): heavy hole 1.0042858, 1.0042781, 1.0042733 at 90, 110, 128 M |
| clump (object b) | none of this track; core's moving clumps and boosted clusters (core-v0.4, core-v0.7) | not started |
| gauge leg | S2g (F-20261119-143443-f11ebb9, a gauge test of the m/8 era, 90 M) | no gauge variation of P1b |

## 3. Criteria that cannot be met as written (said before the runs, decision 0053 item 2)

1. (G2-b) "Convergence at three resolutions for one r_p" cannot be met within 60 card-hours on one
   card. The coarse member m/8 is not usable (its binary merges by resolution at 48.8 M); a third
   member finer than m/16 (m/24) needs more MeshBlocks than one card holds (m/16 already reaches
   2584-2864 MeshBlocks against about 3000 slots: g2mesh G2M-1 items 4-6) and would cost about
   34 x (24/16)^2.5 = 94 card-hours [JUDGEMENT: cost scaling of A + A2]. What the track can give:
   two members (m/12, m/16) of the passage with their difference and no order, beside the
   three-resolution set of the pair alone (R8, R12, R16n, of which m/8 is outside the asymptotic
   regime). Request to orch: amend (G2-b) to "two resolutions of one passage, the difference
   reported, no order" or allot about 100 more card-hours and two-card runs (MPI on two cards is
   untested by core).
2. (G2-a) at D >= 2 needs a new passage at two resolutions: about 20 (m/12) + 34 (m/16) = 54
   card-hours [JUDGEMENT: costs of C/C2 and A/A2 scaled to 200 M], which with items 4.1-4.3 below
   exceeds 60. Written for q = 10, a_b = 30; the track's passages are at q = 4, a_b = 5 (decision
   0021, P1/P1b). As written it cannot be met within the allotment together with the second
   resolution, the gauge leg and the clump items. Proposal: one passage at D = 2 (r_p = 15.9 for
   q = 4, a_b = 5) at m/12 only, with the m/12-m/16 difference of P1b's approach (0-120 M) as the
   resolution error, about 20 card-hours; or (G2-a) moved to G3.
3. (G2-c) is met as written if the clump relaxation run is affordable (item 4.4); the passage time
   at q = 4 is about 200 M, not 223 M.

## 4. Remaining items, in the order of what could end the plan, with card-hours

| # | item | why it could end the plan | card-hours [JUDGEMENT] | state |
|---|---|---|---|---|
| 4.1 | C2 to 200 M (m/12 past the capture), finder diagnostics on, core-v0.5 card build | if m/12 gives other fates (C42-1 refuted), the passage's outcome is resolution-dependent at affordable meshes and G2's "verified" passage at D = 1.23 is not available | 10-14 (C42-4; cap 16) | queued q0113, priority 2 |
| 4.2 | finder: polished and tight searches on the restart files of A2 (and of C2 after 4.1); shear flow only after a processor test on a member (core: untested on punctures) | if the cross-build check fails, polished numbers need the core-v0.5 build with the tight rule (slower) | 0 (processors) | done for A2 at 90, 110, 128 M (F-20261128-183230-662ac2d, judged F-20261128-190120-b4f091c): core-v0.9 reads the core-v0.5 files the same way; polished = tight to 5e-9; the in-run branches are 6.5e-5 to 1.3e-3 low. Next: A2 after the merger, C2's files |
| 4.3 | gauge leg: P1b at m/12 with another shift damping (shift_eta 1 against 2), 0-150 M, core-v0.9 card build with polishing and diagnostics in the deck | if the capture moves by more than the m/12-m/16 difference, the outcome is gauge-dependent | 15-17 (C's 8.7 M per 50-min segment) | deck and prediction after 4.1 |
| 4.4 | clump alone (object b): one clump of the passage on its own mesh for one passage time (200 M), relaxation from central density and Lagrangian radii | if the relaxation time is below ten passage times, the clump passage needs more particles or cells (scope R9) | 2-4 (SCOPE section 7, 1.84 per passage at R_c/16) | design with Track C's stability sequence |
| 4.5 | first clump passage (decision 0013), q = 4 | none of the above; needs 4.4 | 2-9 (SCOPE section 7) | after 4.4 |
| | sum | | 29-44 of 60; reserve 16-31 for preemption losses and one retry | |

(G2-a) at D = 2, m/12 only (section 3 item 2), about 20 card-hours, fits only if 4.3 or 4.5 is
dropped or the reserve is spent on it; the lead asks orch before choosing.

## 5. Not changed by this plan

Note v3 with the passage to 200 M waits for the second resolution (batch-42 task item 4); only the
wording "mean expansion" (status column 10 is the surface integral of H) is corrected now.

## 6. State after batch 46 (2026-12-01, lead), written after the runs it reports

Decision 0054 item 1 amended the criteria before the runs: (G2-b) is two meshes of one passage
(m/12, m/16), their difference reported, no order claimed; (G2-a) at D >= 2 moved to G3. Ruling
0057 item 3: every horizon mass states the finder's angular grid and is repeated once offline on
a finer grid. Every horizon number of this track's runs comes from the grid that `puncture_setup`
sets, `<fastflow> ntheta = 16, lmax = 8` (athenak/src/pgen/nrpic/nrpic_puncture_setup.hpp l.
167-168); the decks of the signed runs are not edited (their checksums are in the G1 manifests);
the grid is named in `binary_conv/README.md` and every new deck names it.

| # | item | state | evidence | card-hours left to spend [JUDGEMENT] |
|---|---|---|---|---|
| 4.1 | passage at a second mesh past the capture | DONE; the fates DIFFER | C + C2 to 200 M (F-20261126-131751-89eaff8; jobs 5811-5878, 8.10 card-hours); reader F-20261201-124822-9949682: m/12 pair merges with itself at 137.75 M, M captures nothing; m/16 m1 merges with M at 137.5 M | 0 |
| 4.1b | is m/12 admissible (pair alone to 140 M) | QUEUED q0129 (F-B12-to140, prediction P46) | R12 continued from 21.06 M on the same build as C, R12, B, B2 | 8-11 |
| 4.2 | finder: polished, finer grid | DONE at 110 M for M, m1, m2 (finer grid +1.7e-4 to +1.9e-4 relative); 200-M files of A2 and C2 in F-20261201-124133-a982379 | prediction G46 | 0 |
| 4.3 | gauge leg (m/12, shift_eta 1 against 2) | HELD: its criterion ("capture moves by more than the m/12-m/16 difference") lost its object when the fates differed; asked of orch | - | 11 (to 110 M) to 17 (to 150 M) |
| 4.4 | clump alone (object b) | NOT STARTED: no deck; needs the design with Track C's stability sequence (R9) | - | 2-4 |
| 4.5 | first clump passage | after 4.4 | - | 2-9 |
| N | Newtonian phase map of P1b | DONE (processors): fate constant within +-15 deg of the deck's phase; the NR meshes differ in pair phase by 47-94 deg at 80-120 M | F-20261201-124414-d5e5447 | 0 |

G2 card-hours: 26.49 used before this batch by the budget command plus C2's continuation 8.10 =
34.6 of 60; q0129 would bring it to about 44; the gauge leg and both clump items do not all fit in
the 16 that remain.

What G2 still lacks, item by item (card-hours [JUDGEMENT] from the costs of C, C2, B2, R12):
1. A ruling on what the passage item is judged on (orch; 0 card-hours). Without it no run of the
   passage can close C7.
2. q0129, the m/12 pair alone to 140 M (queued): 8-11 card-hours.
3. The gauge leg (held): 11 card-hours to 110 M (before the fate-deciding encounter) or 17 to
   150 M, on the build of C (bc-ak05-gpu) so that the partner is of the same release.
4. Clump alone (C8): a deck (Track C's stability sequence, core's table or boosted clusters,
   finder grid named), a processor smoke test, then 2-4 card-hours on core-v0.10.
5. First clump passage (C9, decision 0013): 2-9 card-hours on core-v0.10 after item 4.
6. Package items without cards: C10 verification-ladder schematic, C11-C13 figures in the note,
   note v3 (C17), a fresh verifier (C18), EVIDENCE.md, OPEN.md, STAGE_REPORT.md (nrpic-stage
   report), the full checksum pass.
Sum of card items 2-5: 23-41 card-hours against the 25 left; with the D >= 2 passage (about 54) it
does not fit without a new allotment.

## 7. State after batch 56 (2026-12-01, lead), written after the readings it reports

Ruling 0059 item 3: (a) the fate at D = 1.23 is verified on neither mesh; (b) the passage item is
judged on what the meshes agree on, with the time up to which that holds; (c) if the pair alone at
m/12 departs from m/16 by the passage's phase, m/12 is not admissible; (e) the phase plan first.

- 4.1b judged in part (q0129 read to 105.18 M while it runs, F-20261202-053757-ad526bd): the pair
  alone at m/12 departs from m/16 by -56 deg at 100 M, 74-79 per cent of the passage's split, from
  the same time. m/12 is NOT admissible for the pair beyond about 50 M; no further member on m/12.
  P46-1 (no common surface to 140 M) and P46-2's 130-M clause are judged when the chain ends.
- A 1PN reference cannot decide which mesh holds the pair (F-20261202-054247-1cf066a, P56-4
  refuted). Whether m/16 is admissible is unknown.
- What the two meshes agree on (0059 item 3(b)), the passage: pair phase within 1.4 deg and
  separation within 0.08 M to 40 M, within 5 deg and 0.45 M to 60 M (b46 and b56 readers);
  the members' early area masses within 5e-5, the heavy hole's within 3e-6 (b46). After 60 M the
  m/12 member is outside its admissible range, so the passage item has one admissible member past
  60 M.
- PHASE_PLAN.md written (0059 item 3(e)); the order chosen there: (c) on processors, (d) the pair
  alone at m/24 to 80 M (13-18 card-hours) as the first card entry, no passage before (d)'s outcome.
- 4.3 gauge leg: withdrawn on m/12 (0059 item 3(c)); on m/16 it costs 19 (to 110 M) to 26 (to
  150 M) card-hours [JUDGEMENT: 0.171 per M, A + A2], which does not fit beside (d).

What G2 still lacks, item by item (CHECKLIST ids; card-hours [JUDGEMENT] from section 2 of
PHASE_PLAN.md; about 22 card-hours left after q0129 ends):
1. C2 mesh leg: an admissible second mesh for the pair. Option (d), m/24 pair alone to 80 M:
   13-18 card-hours, deck and processor smoke test first. Then, for the passage itself, a second
   admissible mesh (m/24 passage, 25-33 card-hours per 100 M, may not fit one card): beyond the
   allotment; the orchestrator is asked before.
2. C2 gauge leg: none admissible yet (m/12 withdrawn; m/16 19-26 card-hours): beyond the allotment
   beside item 1. Asked of the orchestrator whether a gauge leg of the pair alone (cheaper: 0.109
   per M at m/16) can stand for it.
3. C2 particle-number leg and C4 (first kinetic run), C8 (clump alone): the clump alone, design
   draft `clump_alone/DESIGN.md`; a deck, a processor smoke test, then 2-4 card-hours on
   core-v0.11.
4. C9 (first clump passage, decision 0013): 2-9 card-hours after item 3.
5. C7 as amended: "returns to the references and converges with resolution" at one pericentre on
   two meshes: FAIL as it stands (fates differ; m/12 not admissible); judged again after item 1.
6. Finder: the 200-M cases of G46-2 (A2 remnant, C2 merged pair) on finer grid 32/16: processors,
   about 85 GB resident per case on a quiet machine; 0 card-hours.
7. Option (c) of PHASE_PLAN (state-continued Newtonian and EIH fates for A + A2 and C + C2): TRIED
   in this session and WITHDRAWN (F-20261202-055400-1b90d16, P56-5 refuted; PHASE_PLAN section 5):
   tracker states are not three-body states at the precision a fate needs.
8. Package items without cards: C10 verification-ladder schematic, C11-C13 figures in the note, note
   v3 (C17), a fresh verifier (C18), EVIDENCE.md, OPEN.md, STAGE_REPORT.md (nrpic-stage report), the
   full checksum pass (C6).
Sum of the card items 1, 3, 4 within the allotment: 17-31 against about 22; the passage's second
mesh and the gauge leg do not fit without a new allotment.

## 8. State after batch 60 (2026-12-02, lead), written after the readings it reports

Ruling 0069 item 4: (a) the pair alone at m/24 to 80 M first, before the clump items; (b) no gauge
leg of the pair alone decided before (a) is read; (c) if m/24 does not agree with m/16 to the stated
phase bound, the track reports that the passage cannot be resolved within its allotment.

- Item 1 of section 7 (option (d)) CANNOT RUN AS APPROVED [VERIFIED]: `bin_m24.athinput` needs 4248
  MeshBlocks at t = 0 (`athena -m`, F-20261202-092437-2f2e1f5) and 4300-4600 along the measured
  track and sweep (F-20261202-092257-718e8f9) against about 3000 slots on one card (78787 MiB at
  3000 slots). With the deck's refined regions (16^3 blocks, finest region 1.8 m about each member)
  no member finer than m/16 fits (m/18 3828, m/20 4304; F-20261202-092828-b92eb14). Had it fitted:
  29-32 card-hours to 80 M, not 13-18.
- So, per 0069 item 4(c): the passage at D = 1.23 cannot be resolved within the allotment on the
  family it was run on. Nothing was entered. The orchestrator is asked (outbox
  b60-m24-does-not-fit) between: (a) two short members on a smaller-region family (puncture_radius
  1.2 m) to 30 M, `bin_m16r12` about 3 and `bin_m24r12` 5.6-6.0 card-hours (decks start-tested:
  1674 and 1966 MeshBlocks, F-20261202-093606-f5a1485), recommended; (b) bin_m24r12 to 80 M, 15-16;
  (c) a two-card member, beyond the allotment; (d) end the D = 1.23 passage as a G2 item now.
- The phase bound is fixed (JOURNAL P60-1): 5 deg in pair phase at every time to 80 M, 0.15 M in
  separation, 2 M and 0.15 M in the time and depth of the first minimum.
- The m/12 - m/16 difference is not in the initial data (same closed form; horizon masses equal to
  5e-6 at t = 0; F-20261202-093453-5ee7ea6); it grows from 5-10 M on as a drift of the pair's
  osculating energy (da 0.16 M and de 0.05 at 30 M), so a finer member read to 30 M already
  measures it.
- 4.1b (q0129, pair alone at m/12 to 140 M): at 125.12 M, job 6067 pending; judged when it ends.

What G2 still lacks, item by item (CHECKLIST ids; card-hours [JUDGEMENT]; about 22 left after q0129):
1. C2 mesh leg: an admissible second mesh for the pair: waits for the orchestrator's choice among
   (a)-(d) above; (a) costs about 9, (a) continued to 80 M about 19-21 in all.
2. C2 gauge leg: nothing decided before item 1 is read (0069 item 4(b)).
3. C2 particle-number leg, C4, C8 (clump alone, `clump_alone/DESIGN.md`): deck, processor smoke test,
   2-4 card-hours on core-v0.12 (or the release of the clump decks); after item 1 by the ruling's
   order unless the orchestrator chooses (d).
4. C9 (first clump passage): 2-9 card-hours after item 3.
5. C7 as amended: FAIL as it stands; judged again after item 1.
6. Finder at 200 M on the finer grid (G46-2): processors, about 85 GB resident per case.
7. Package items without cards: C10, C11-C13, note v3 (C17), a fresh verifier (C18), EVIDENCE.md,
   OPEN.md, STAGE_REPORT.md, the full checksum pass (C6).
Sum of card items 1 (option a), 3, 4: 13-22 against about 22; with (a) continued to 80 M, 23-34.

## 9. State after batch 64 (2026-12-02 14:20 UTC, lead), written after the reading it reports

- 4.1b (q0129, the pair alone at m/12 to 140 M) ENDED and read (F-20261202-141448-22e24f6,
  fig_b64_pair_close.png): over the common 140 M the m/12 pair departs from m/16 by 95.6 deg in phase
  and 3.4 M in separation; the P61-1 bound (5 deg, 0.15 M) is crossed in separation at 42.1 M and in
  phase at 58.7 M; the m/12 orbit does not close (e_x 0.109 before its pericentre, at least 0.359
  after; separation 8.29 M at 140 M and rising) while m/16 closes its orbit (e_x 0.219 on both
  halves, back to 4.87 M at 140 M). No common surface. 9.53 card-hours in 12 segments. This settles
  that m/12 is not a second mesh for the pair (batch 56 said so to 105 M) and adds nothing about
  m/16's own error.
- The test of decision 0072 item 5 is now fully entered: q0162 (bin_m24r12, cap 8) and q0166
  (bin_m16r12, cap 4), both priority 2, retention 3 + hills.00000.rst, both waiting.

What G2 still lacks, item by item (CHECKLIST ids; card-hours from P61-4 and PLAN section 4
[JUDGEMENT]; the allotment: 60 card-hours to G2, used about 44 once q0129 is counted, about 16 left,
12 of them held by the caps of q0162 and q0166, so about 4 free after them):
1. C2 mesh leg and C7 (the passage item): the 1.2-m pair to 30 M, entered (expected 8.2-9.3
   card-hours, capped 12). If P61-2 passes (|da| < 0.022 M at 30 M) with P61-1 and P61-3: the 80-M
   member, about 10 card-hours, which the allotment does not hold after the pair (about 4 free):
   it needs the orchestrator's allotment. If P61-2 fails: by decision 0072 item 5 the passage ends as
   an item of this track's gates (C7 stays FAIL with the reason recorded) and the track proposes what
   the allotment delivers.
2. C2 gauge leg: not decided before item 1 is read (0069 item 4(b)); about 3 card-hours for one
   member of the 1.2-m family to 30 M at m/16 with another lapse or shift parameter [JUDGEMENT].
3. C2 particle-number leg, C4, C8 (clump alone, `clump_alone/DESIGN.md`): deck, processor smoke
   test, 2-4 card-hours on the newest release; fits the about 4 free card-hours.
4. C9 (first clump passage): 2-9 card-hours after item 3; beyond the free allotment unless item 1's
   80-M member is not run.
5. C3: met on the record as measured (volume rms of H to 200 M on both meshes); one off-schedule row
   of m/12 (1.0e-2 at 123.281 M) still unexplained (asked of core in batch 46).
6. Finder at 200 M on the finer grid (G46-2): processors only, about 85 GB resident per case.
7. Package items without cards: C10 (ladder schematic), C11-C13 (convergence, constraint and mosaic
   figures in the note), C17 note v3, C18 a fresh verifier, EVIDENCE.md, OPEN.md, STAGE_REPORT.md,
   the full checksum pass (C6): 0 card-hours, about two sessions.
Sum of card items after the entered pair: 2-4 (item 3) within the allotment; items 1 (80 M), 2 and 4
together 15-22 beyond it. G2 cannot pass on the passage within the allotment unless P61-2 passes and
the orchestrator adds about 10 card-hours; on the clump items alone (with the passage ended under
0072 item 5) it needs items 3, 7 and a decision on what replaces C7.

## 10. State after batch 75 (2026-12-04 11:50 UTC, lead), written after the reading it reports

- Answer to outbox b64-allotment-if-p61-2-passes, recorded as asked: decision 0075 item 9 said in
  advance that on a pass of P61-2 the 80-M member is the next run and the allotment is raised by its ten
  card-hours in the decision that follows the reading; on a fail nothing is added.
- The test of decision 0072 item 5 is read (F-20261204-114833-4a5537b, fig_b75_pair12.png; JOURNAL
  "Outcome P61 and P75-M"). Both members closed: q0162 bin_m24r12 F-20261202-152136-83588e1 (5.91
  card-hours), q0166 bin_m16r12 F-20261202-225041-da61d34 (2.98). P61-1 met (0.064 deg, 0.0023 M to 30
  M); **P61-2 passes** (|da| 0.0097 M at 27.75 M against 0.022 M; my expectation of a fail refuted);
  P61-3: the region does not matter at m/16 (da 0.0004 M), so the result carries to the deck's family;
  P61-4 met. m/16 and m/24 agree to 7-10 per cent of the m/12 - m/16 split at 28-30 M; no order is
  claimed (an apparent order of 8-10 would put m/12 outside the regime of the other two).
- G2 allotment: 53.02 of 60 card-hours used, 6.98 free (`nrpic-run budget`).

What G2 still lacks, item by item (CHECKLIST ids; card-hours [JUDGEMENT] from the measured rates):
1. C2 mesh leg and C7: the 80-M member, bin_m24r12 continued from hills.00012.rst (t = 30 M) of
   F-20261202-152136-83588e1 to tlim 80, wrapper athena_resume_bc.sh, build bc-ak05-gpu; 9.6-10.5
   card-hours (0.192 per M measured), cap 12, keep-rst 3, below 0.03 TB; on this machine, not on
   Delta (same build as every partner; 58-71 GiB on the card). NOT entered: asked of the orchestrator
   (outbox b75-80m-member-allotment) under 0075 item 9, with its priority. Judged against P60-1 as
   written (m/24 1.2 m against bin_m16 to 80 M: 5 deg, 0.15 M, the first minimum within 2 M and 0.15 M).
   On a pass C7 is judged on the existing m/16 passage (A + A2, 0-200 M).
2. C2 gauge leg: about 3 card-hours, decided after item 1 (0069 item 4(b)).
3. C2 particle-number leg, C4, C8 (clump alone): 2-4 card-hours, fits the 6.98 free; deck and smoke
   test not yet written (clump_alone/DESIGN.md).
4. C9 (first clump passage): 2-9 card-hours after item 3.
5-7. As section 9 items 5-7 (C3 off-schedule row; finder at 200 M on the finer grid; package items
   without cards: C10-C13 figures, note v3, a fresh verifier, EVIDENCE, OPEN, STAGE_REPORT, full
   checksum pass).
Delta (decision 0087): every pair and passage deck of this track needs more than 38 GB on the card
(24.4 MiB per slot for pair decks, 26.3 for passage decks; trees of 1422-4612 MeshBlocks); the clump
alone fits one 40-GB card. What several cards need from core: outbox b75-delta-mpi-needs.

## 11. State after batch 76 (2026-12-04 13:50 UTC, lead), written after the entries it reports

- Decision 0088 item 4: the allotment toward G2 is 70 card-hours; the 80-M member is entered on this
  machine. Entered: q0177 `F-m24r12-to80` (run F-20261204-133539-46cbefe), bin_m24r12 from hills.00012.rst
  (t = 30 M) of F-20261202-152136-83588e1 to tlim 80, bc-ak05-gpu, chain of 12 segments (reserve 11.8),
  keep-rst 3 with no named file, priority 5; P76-1 (P60-1 as written: 5 deg, 0.15 M at every sample to
  80 M; first separation minimum within 2 M and 0.15 M of bin_m16's 73.9 M, 3.120 M) and P76-2 (cost,
  disk) committed first (46cbefe1e).
- Clump alone (4.4; C4, C8): deck `clump_alone/inputs/clump_alone_m2.athinput`, IC and processor smoke
  test F-20261204-133725-31ae175 (P76-3a met, 400 MeshBlocks), reader `clump_alone/scripts/read_clump.py`
  (F-20261204-134113-c816cb0). First member entered: q0178 `F-clump-alone-m2` (core-v0.13 card build, 1e4
  particles, M/2, 0-1600 M, cap 2 card-hours, keep-rst 3), prediction P76-3 with the rule for C8 fixed
  before the run. Two chains of this owner in Slurm and the queue: the rule's limit.
- Budget: 53.02 used, 13.8 reserved (11.8 + 2.0), 3.18 free of 70.
- `stage/G2/EVIDENCE.md` and `OPEN.md` written as the package stands; OPEN lists what a fresh verifier
  must be given.

What G2 still lacks, item by item: OPEN.md sections 1-3. In order: (1) read q0177 against P76-1 (decides
C7 and the shape of G2); (2) read q0178 against P76-3; then the 1e5-particle member (about 1-2 card-hours,
fits the 3.18 free if q0177 ends below its cap) if C8 is undecided; (3) C9 first clump passage, the gauge
leg and the M/4 clump member do not fit the allotment beside them; (4) the package items without cards.

## 12. State after batch 78 (2026-12-06 14:30 UTC, lead), written after the readings it reports

- q0177 (the 80-M member, F-20261204-133539-46cbefe, 9.20 card-hours) read by b76_pair80.py
  (F-20261206-140219-ac12539; the reader reproduces the 30-M reading exactly, F-20261206-135735-cd775d3):
  **P76-1 holds in all four clauses** (4.144 deg, 0.0822 M, dt -0.043 M, depth -0.082 M against 5 deg,
  0.15 M, 2 M, 0.15 M); P76-2 held. m/16 is admissible for the pair to 80 M; C7 is judged on the m/16
  family and is stated to 80 M; the passage's pericentre about M lies beyond it (EVIDENCE, C7 row).
- q0178 (the clump alone, F-20261204-135740-5868ebb, 0.73 card-hours) read by read_clump.py and
  b78_clump.py (F-20261206-135821-3a00e1e, F-20261206-140026-c8fccae): **C8 FAILED by its rule** (t_relax
  1259 M, 2-sigma 800-2954 M against 16000 M); C4 met as a run; the profile changes within one passage
  time (the core oscillation of this model, on record in docs/TESTLOG.md).
- Budget: 62.94 used, 0 reserved, 7.06 free of 70. Nothing entered: the rule calls for the 1e5 member
  only when C8 is UNDECIDED. What could follow, and the rulings asked: OPEN.md section 1.
