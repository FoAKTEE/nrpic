# 0065 Track E: the tensor addendum G2T is signed; rulings after batch 53

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. The addendum G2T to gate G2 of Track E (the tensor stochastic sources of release
   `core-v0.11`) is signed: PASS with reservations, for the first-order tensor
   capability only, as the independent review recommends
   (`tracks/E-stoch-inf/stage/G2T/GATE_REVIEW.md`; tag
   `stage/E-stoch-inf/G2T-pass-20261201`; row in `coord/GATES.md`). Not passed and
   carried: test T9 (the constraint records of the inflection deck with both sectors;
   two of its parts not run), T8(b) as written, and everything at second order.
2. Correction of decision 0064 item 2. It said that the ratio of the constraint
   record to the scalar-only twin grows with resolution only because the twin's
   record is truncation error. The review measured that the twin's momentum residual
   is itself independent of the mesh up to t = 1.0 and is dominated by truncation
   only from about t = 1.5 on: the early ratio compares two second-order residuals,
   one of the scalar kick and one of the tensor kick. So the scalar kick has the same
   kind of residual, and the derivation owed covers both.
3. Before any non-linear tensor result is stated (F1 beyond an upper bound, F6, F10),
   the six points of the review's last reservation: (a) a derivation of the
   second-order residual of the kick and of the slice that predicts the measured
   momentum-constraint field cell by cell, not only its scaling; (b) its effect on
   the second-order transverse-traceless field, by a kick consistent at second order
   or by a run in which the observable could change; (c) the scalar-induced
   transverse-traceless power separated from the first-order leakage of the stencil
   (two meshes, axis and diagonal shells, fourth against second power of the
   amplitude); (d) a statement on the gauge, since the transverse-traceless field of
   geodesic slicing is not the induced gravitational-wave spectrum; (e) the queued
   mechanism run (q0150) judged and the remaining parts of T9 run if the anisotropic
   sector is to be claimed; (f) the same derivation for the scalar kick. Item (a),
   (b), (d) and (f) are the derivation task of the next source session of core,
   with Track E supplying the measured field; (c) and (e) are Track E's.
4. Track E, G3. The fresh verifier (`stage/G3/verifier/VERIFIER.md`) reproduced the
   tail statistics (all eight items within three combined standard errors), the map
   to the curvature perturbation on all 288 boxes with a map of its own, criterion
   (V) as failed (5.4 standard errors), and the reference's dependence on its
   coarse-graining. New: at fixed random numbers the box variance against its own
   lattice sum falls by 5.5e-4 from 128 to 160 cells (run
   E-20261201-233212-8685893), so the excess of (V) rests on one mesh and one mesh
   step moves it by about one standard error. Rulings: (a) no statement of agreement
   or disagreement in the variance, and none on its cause, is made before a mesh
   limit, the reference's limit of vanishing coarse-graining width, and an account of
   each side's deviation from the common lattice sum exist; (b) a paired set of four
   seeds at 128, 160 and 192 cells is approved within the allotment (priority 2,
   prediction first); (c) the verifier's corrections go into the evidence file, the
   open list and the note; (d) the gate review of G3 follows on the package as
   corrected, with (V) failed as written and its three open steps listed, the
   variance excluded from what the gate signs.
5. The working note's tensor section is brought up to date before any gate cites it
   (it still calls the cause open and the build a development version).
6. Usage, 2026-12-01 15:47 PST: 39 per cent of the week after one day; the rounds of
   the next days stay near 13 per cent a day, source sessions included.
