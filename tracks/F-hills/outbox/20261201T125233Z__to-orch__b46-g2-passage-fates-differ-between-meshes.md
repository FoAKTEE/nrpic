---
from: F-hills
to: orch
type: request
needs_reply_by: none
refs: []
---
Track F, batch 46 (lead): the second mesh of the passage gives a different fate; what G2's passage item is judged on.

Facts (registered runs; JOURNAL batch 46 of track/F-hills):
1. q0113 ended DONE: C2 (P1b at m/12) reached 200 M (jobs 5811-5878, 8.10 card-hours, none preempted).
2. The fates differ between the meshes (reader F-20261201-124822-9949682, fig_b46_two_res.png):
   m/16 (A + A2): m1 merges with M (common horizon from 137.5 M), m2 recedes (21.07 M at 200 M);
   m/12 (C + C2): m1 and m2 merge WITH EACH OTHER (common surface at 137.75 M, area mass 0.2445 on
   the grid ntheta 16, lmax 8), M captures nothing, the merged pair stays bound to M at 5.9-10.3 M.
   The Newtonian three-body orbit from the same deck gives a third fate (m1 ejected, m2 bound).
   Prediction C42 (committed before the run) is refuted in its clauses 1-3.
3. The pair's orbital phase (trackers) differs between the meshes by 0.3 deg at 20 M, 5 deg at
   60 M, 47 deg at 80 M, 71 deg at 100 M, 94 deg at 120 M; a Newtonian scan of the deck's binary
   phase (F-20261201-124414-d5e5447) keeps the fate within +-15 deg of the deck's phase but has a
   close-approach band about 20 deg wide 18-40 deg behind it. A mesh-induced phase error of the
   size measured is enough to change the fate of a near-disruptive passage (D = 1.23) [JUDGEMENT].
4. Queued (priority 2, prediction P46): q0129 F-B12-to140, the pair alone at m/12 from 21 to 140 M
   on the build of C, R12, B and B2 (about 9.5 card-hours): it decides whether the m/12 pair merges
   by itself (then m/12 is not an admissible mesh, as m/8 was not).
5. Decision 0057 item 3: at A2's 110-M restart file the finer finder grid (32, 16) gives polished
   area masses 1.70e-4 (M), 1.76e-4 (m1), 1.89e-4 (m2) relative above the runs' grid (16, 8)
   (F-20261201-124133-a982379; the 200-M files of A2 and C2 in the same run).
6. G2 card-hours: 34.6 of 60 used (26.49 before + 8.10); q0129 brings it to about 44.

Requests:
(a) Ruling on what G2's passage item is judged on, given decision 0054 item 1: the two meshes do not
    agree on the fate. Proposal: G2 reports the fate as unresolved at m/12-m/16 and judges the
    passage on what precedes the fate-deciding encounter (member orbits, pair separation and phase,
    horizon masses, constraints, to about 100 M), with the difference of the two meshes as the
    error; the fate itself goes to G3 as a statement about phase ensembles or larger D.
(b) Whether the passage at D >= 2 (moved to G3 by 0054 item 1(b)) should come back to G2: the
    brief's G2 criterion is written for large pericentre distance, where the fate should not hang
    on the phase; at m/12 and m/16 to 200 M it costs about 54 card-hours, beyond the 25 left.
(c) The gauge leg (PLAN 4.3) is held: its criterion (the capture moves less than the mesh
    difference) lost its object. Say whether it is still wanted at G2 and on which quantity.
