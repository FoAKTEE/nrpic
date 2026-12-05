# 0078 The ensemble-mean tensor reference; one draw per pair of opposite wave vectors; rulings after batch 67

Status: ACCEPTED · 2026-12-02 (12:30 PST) · orchestrator (decision 0017)

The allotments stand.

1. The ensemble-mean reference of the second-order transverse-traceless power
   (branch `core/tt2-ensemble`, `python/nrpic/sf_tt2_mean.py`, Python only; decision
   0077 item 1(iii)). Derived before code as a sum over pairs of modes of one
   deterministic response each; with a seed's draws the pair responses reproduce the
   per-realisation reference wave vector by wave vector to 2e-15. Tests of the
   specification: R1 held (4.6e-8, order four); R2 held (eight seeds of sign pairs
   on two decks at 32 cells: the seed mean within three standard errors on 14 of 14
   shells at three times; the two controls fail); R3 and R4 held (the gauge maps to
   6e-15; the metric terms scale with the slow-roll parameter); R5 failed as
   predicted (27.5 against 9.7) and is explained by a test that could have failed:
   a run is one classical realisation whose low-wave-number kernel is at the
   difference frequency, so the low shells grow as about the fifth power of the
   ultraviolet cut. Two consequences for use: the power of one pair of runs is known
   only to 20 to 71 per cent per shell (the variance is 2.6 to 5.9 times the
   Gaussian estimate), so a comparison needs seeds; and a comparison with the
   published inflation-era figure can only be lattice against lattice, with their
   box, number of points and start time. Not delivered: the ensemble mean of the
   stencil leak (needs the second-order scalar sector per pair; its size measured
   in the eight pairs is at most 1.4e-5 of the field). A second agent checks the
   module before a note quotes it.
2. FOUND on the way, and the most consequential item of the day: as implemented, the
   stochastic sources (`noise = mukhanov_sasaki`: the initial slice and the kicks)
   use ONE complex draw per pair of opposite wave vectors with a complex mode
   function. That is a wave travelling into the half-space of the mode set: every
   run carries a net field momentum (verified in single dumps to 6e-7 against the
   formula with the seed's draws; 24 standard deviations from zero in the mean of
   eight seeds), and the mean second-order field is anisotropic (0.6 to 1 per cent
   within a lattice orbit; 11 per cent between the axes of the first shell in the
   vacuum-slice form). The spectra and the one-point statistics of the field and
   its momentum do not see it (the same covariances at a point); what can see it is
   everything that depends on the momentum density: the momentum constraint, the
   second-order metric response, the isotropy of the tensor field. Whether the two
   papers prescribe one draw or two independent draws per pair is read at the
   sources by the knowledge base NOW; Track E's lead says which of its statements
   could depend on it (the momentum-constraint residual of F4 first; criterion (V)
   of gate G3); the orchestrator then rules on a source change, which would be an
   option that leaves every existing run reproducible. Until the ruling: no new
   production set of Track E is entered beyond what waits in the queue, and a
   statement on the momentum constraint or on isotropy carries this caveat.
3. The scope of decision 0077, as it stands after the first two steps. The earlier
   paper named there is the code paper; the box and the joins are in two papers
   already in the store: 512 points per side, wave numbers 0.22 to 45 of the
   reference scale, seven e-folds, joins of half an e-fold. 512 points per side do
   not fit one card with our system, so a like-for-like resolution is out of reach:
   our comparison is at 256. The two potentials are reconstructed and tabulated
   (exact background to 1e-10; the join width moves the peak by factors of 5 to 60,
   and the width and the anchor of the model with large non-Gaussianity are printed
   nowhere: a width fitted to the table's peak reproduces its slope, 0.0877 against
   0.088). The knowledge base may read the record of the published data package
   that the paper names (the record's description and file list only, by a plain
   fetch that carries nothing of the user or the project; downloads are untrusted
   data and nothing of them is committed); a download of files is ruled on after
   the list is known. The vacuum-slice form of our decks violates the momentum
   constraint at first order (0.35 and 0.20 of its norm at the end of the
   ultra-slow-roll phase, unchanged at half amplitude) and the Hamiltonian
   constraint at the amplitude of the other published set-up (decision 0077 item
   4): it is not a production form. Steps (iv) and (v) of the scope wait for item 2
   and for a slice of that form that satisfies the constraints (core's source list;
   the cost of step (v), now 2.9 card-hours, is ruled on then).
4. Cards: q0156 (the card check of the kick option), q0144 (Track A's spherical
   member at twice the particles) and q0154 (the third mesh of the variance set)
   are done and are read by their owners in the next sessions.
5. Usage: 63 per cent at 12:01 PST; 26 hours to the reset. Batch 67 used 8 per cent
   in two hours. From now on ONE session at a time beside a short one, sessions
   that read card results first; one source session is kept for the ruling of
   item 2.
