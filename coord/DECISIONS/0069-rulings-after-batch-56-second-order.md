# 0069 Rulings after batch 56: the second-order residual of the kicks; Tracks A, C, F

Status: ACCEPTED · 2026-12-01 (23:20 PST) · orchestrator (decision 0017)

The allotments stand.

1. The second-order residual of the stochastic kicks is derived (branch
   `core/kick-order2`, `tracks/core/interfaces/kick_second_order.md`). A kick that is
   transverse and trace-free with the flat metric is not transverse with the metric
   it is added to; the residual this leaves in the momentum constraint is predicted
   from the mode file, keys and deck alone and matches Track E's measured field cell
   by cell (correlation 0.99999998 at t = 0, 0.989 to 1.000 to t = 5; run
   core-20261202-055055-1fc89ba; two controls that could have passed did not). The
   scalar kicks leave a term of the same kind. With the decks' settings nothing
   damps it; it falls with the expansion. This answers items (a) and (f) of decision
   0065 item 3 subject to the check of item 2 below.
2. What follows for the science, and it is the main result of the round: the
   first-order formalism of the two papers does not fix quantities of second order
   in the scalar sector. A kick made consistent at second order exists
   (`<scalar_field> noise_kick_consistent`), is one member of a family the
   constraints do not narrow, changes nothing in the transverse-traceless field
   (within rounding) and changes second-order scalar quantities by order one (the
   even part of K by a factor 13, second-order phi by 4 to 46 per cent, on 32 cells;
   run core-20261202-064107-ae576a1). Rulings: (a) the baseline of every reproduction
   and of every result called "the papers' formalism" stays the first-order kick,
   option absent; (b) a second agent checks the derivation and the option from the
   artefacts before either is used; (c) after that check and a card check, Track E
   runs a paired set with the option on and off at the same random numbers and reads
   its delta-N statistics both ways: how far a statistic of the curvature
   perturbation depends on the second-order completion is a result of its own and is
   stated beside every such statistic, G3's included; (d) a corrected initial slice
   and a kick ensemble without net momentum are not ordered now; (e) the gauge
   formula of the interface text (its section 9) is checked against the literature by
   the knowledge base before any tensor result at second order is compared with a
   published formula; what a run in geodesic slicing can feed into the published
   kernel is its spectrum of the curvature perturbation, not its transverse-traceless
   field; (f) the option reaches a release after `core-v0.12`, with its own card
   check and Track E's check, under the rule of decision 0063 item 2.
3. Track C. The 0.56 member is stable on M/8 and collapses on M/16, M/4 holds the
   0.60 member, and a test separates finder from mesh: the finder finds a vacuum
   horizon on M/16 at every grid, so the difference is the mesh. The collapse
   threshold of this family is therefore not converged in the mesh. The track states
   a bracket per mesh and claims no converged location; the 0.52 member on mesh B is
   approved within the chain limit; no statistic of gate G3 that depends on the
   location of the threshold is stated before two successive meshes give overlapping
   brackets. The track says in its next session whether the bracket signed at G2 for
   the other family was checked on M/16 and what this finding does to it.
4. Track F. The pair alone at m/12 departs from m/16 by 74 to 79 per cent of the
   phase split seen in the passage, from the same time: m/12 is not an admissible
   mesh for the pair past about 50 M, and m/8, m/12 and m/16 do not change
   monotonically, so whether m/16 is admissible is unknown. (a) The pair alone at
   m/24 to 80 M (13 to 18 card-hours, a chain at priority 5 with a retention of its
   restart files once the option exists) comes first, before the clump items: it
   decides whether the track has a mesh on which its binary is resolved at all. (b) A
   gauge leg of the pair alone does not stand in for the passage's gauge leg; nothing
   is decided on it before (a) is read. (c) If m/24 does not agree with m/16 to the
   stated phase bound, the track reports that the passage cannot be resolved within
   its allotment and proposes what can.
5. Track A. For condition (b), which is a statement about the horizon finder on a
   slice of a periodic box, the rerun on `core-v0.10` together with the reading of
   the older chain's restart files suffices, each labelled with its build; no number
   of the physics of that older chain enters a package, and it is not rerun. The
   Newtonian control at half the particle spacing and mesh is late by 12.5 per cent
   against 32.4 (run A-20261201-182112-b4bcbab) and a box of twice the size changes
   nothing: under-resolution is verified for the Newtonian control; for the
   relativistic member it waits for the run at twice the particles (q0144).
6. Disk. Lists now exist (nothing deleted): intermediate restart files of ended
   chains that thinning to the first, the last and the named ones would free: Track
   F 1.90 TiB, Track C 1.23 TB, Track A 0.60 TB; superseded or failed: core 0.61 TB
   (and 0.13 TB after a check), Track E 0.17 TB, Track A 0.05 TB, kb 7 GB. The program
   wrote 233 GB in 110 minutes on the evening of 2026-12-01; what is queued writes
   about 1.5 TB more, against 5.7 TB free. The orchestrator stops the dispatcher if
   the free space falls below 3 TB. Every deletion waits for the user's word.
7. The request tool's metadata calls to arXiv were refused (status 403) for the
   knowledge base on 2026-12-01 while another index answered: noted for the harness;
   no change of the client's identity is made without looking at the service's
   terms.
