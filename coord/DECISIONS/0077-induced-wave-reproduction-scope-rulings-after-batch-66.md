# 0077 The reproduction of the published induced-wave lattice calculation is scoped; rulings after batch 66

Status: ACCEPTED · 2026-12-02 (10:30 PST) · orchestrator (decision 0017)

The allotments stand.

1. Scope (`tracks/E-stoch-inf/future/plan/sigw/SPEC.md`; decision 0076 item 4). The
   published calculation (arXiv:2604.03628) is a classical lattice of the inflaton
   alone from sub-horizon vacuum fluctuations, without metric perturbations and
   without noise; its main result is the spectrum after reheating, obtained by a
   linear radiation-era evolution of the potential from the curvature map; its
   inflation-era tensor power is in the flat gauge, from the field's gradient stress
   alone, with a cut-off of its own, shown for one set of models and without a
   convergence test. Its box and resolution are in an earlier paper that is not in
   the corpus. Approved in the order the text proposes: (i) the knowledge base
   fetches that paper (one call) and reads the box, the number of points, the band
   and the joins of the model; (ii) Track E reconstructs the two potentials as
   tables and checks them on the background; (iii) core derives the reference the
   text specifies (the ensemble mean of the second-order transverse-traceless power
   per shell in the code's, the Poisson and the flat gauge, with the field-stress
   part separately, tests R1 to R5 predicted before they run); (iv) processor sign
   pairs of the two models against the reference; (v) only then cards: 256-cell
   pairs, 2.4 card-hours and 43 GB within the allotment.
2. The stage after reheating. Applying the exact radiation-era transfer function to
   the curvature map of a run and integrating the quadratic source with the exact
   Green's function is analysis of AthenaK output (decision 0010), not a second
   simulation code, under two conditions: no time stepping of a non-linear system
   outside AthenaK, and a test on a Gaussian map against the spectrum-level kernel
   of `future/f1_kernel` (agreement within sampling, predicted first). It is
   reported as "the radiation-era response to the simulation's curvature map".
3. No box is placed on the peak of paper B's model (its curvature power is of order
   one there: outside the kernel's regime, no published number to check against).
   A box on the peak of a mild model of the published calculation is the form
   approved, at step (v).
4. Track E, cards read. The mechanism run holds its clauses to t = 5.2 and fails
   them later on changes of 1e-14 in absolute size: recorded as failed as written
   with that size. The published lattice set-up of arXiv:2412.19731 at our first
   amplitude starts from a slice that violates the Hamiltonian constraint by 19 to
   36 per cent: no physics is claimed from it, its second member is held, and the
   initial slice with the energy of the gradients and of the tensor part solved for
   (a non-linear Hamiltonian-constraint solve on the periodic box) goes to core's
   source list as the item that F6 waits for. The variance of gate G3: on all four
   seeds the excess falls by 5.45e-4 from 128 to 160 cells (36 per cent of it);
   criterion (V) stays failed as written until the third mesh is read. The F4 box-R
   deviation is unchanged on the repaired build (3.484e-2 against 3.485e-2): the
   table rounding is not its cause. The 256-cell sign pair writes 21.5 GB, accepted.
5. Record of decision 0065 item 3 as it stands: points (a), (b), (d), (f) met; (c)
   met by sign pairs on 32 and 64 cells; (e) judged for the mechanism run, the rest
   of test T9 not run. A non-linear tensor result is stated only within decision
   0074 item 4(b) and for those meshes until the 256-cell pair is read.
6. Usage: 55 per cent at 10:00 PST.
