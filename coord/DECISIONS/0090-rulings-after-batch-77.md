# 0090 Rulings after batch 77: the premise of the vacuum-slice item is refuted; the band rule; the solved slice; Tracks A, C, D

Status: ACCEPTED · 2026-12-05 (09:33 PST) · orchestrator (decision 0017)

The allotments stand.

1. Source item S2 was run (Fable, branch `core/vacuum-slice`, worktree `wt/core-s2`,
   source commit 2085a7a59; journal `tracks/core/JOURNAL-vacuum-slice.md`, text
   `tracks/core/interfaces/vacuum_slice.md` on that branch) and its PREMISE IS REFUTED.
   Decisions 0077 item 4 and 0078 item 3 took the first-order violation of the momentum
   constraint of Track E's vacuum-slice form for a defect of the initial slice. Measured
   before any design, predictions first (members core-20261205-161446-db7e198, reading
   core-20261205-163438-06d3631): at the start the part of M odd in the amplitude is
   rounding (2e-11 of its largest term); during the run it carries 0.989 to 0.9997 of M^2,
   doubles exactly with the amplitude, and 0.996 of it lies above |n| = 8; at a FIXED band
   (|n| <= 6) the largest <|M|/[M]> is 0.170, 8.12e-3, 1.88e-4 at 16, 32, 64 cells. It is
   the truncation error of the evolution for modes close to the Nyquist wave number (the
   second differences of the Laplacians against the products of first differences in the
   mixed derivatives and in the constraint differ by 60 per cent at 3/4 of Nyquist), and no
   slice removes it. Today's slice already is the linear slice (its linear constraints
   vanish on the mesh for every mode). Decision 0078 item 3's sentence "it is not a
   production form" is restated: the FORM is sound, the BAND to 3/4 of Nyquist is not
   resolved.

2. The band rule (the session's ruling A). A run whose constraints or second-order
   quantities are quoted ends its band at 3/8 of the Nyquist wave number or below (largest
   violation 8e-3 of its terms there; 2e-4 at 3/16). At 512 cells that is |n| <= 96: the
   published band of 0.22 to 45 reference wave numbers needs about 1100 cells per side and
   is out of reach; programs P2 and P3 compare over 0.22 to about 21, which contains the
   published peaks (4.2 and 5.3). A band to 3/4 of Nyquist may run only as a labelled
   scouting comparison with the violation stated as a truncation error. One difference
   operator for every second derivative of the evolution and of the diagnostic (a change of
   the right-hand side of Z4c, for every track) is NOT opened as a source item; core writes
   one paragraph on its size in `NEXT_SOURCE.md`. Track E applies the rule to the lists of
   `future/delta/PLAN.md` and says which existing results used a wider band.

3. What S2 delivered, on the branch and not released: `<problem> slice_constraints = none |
   solved` (absent: today's bytes; 75 of 75 regression items and 180 of 180 scalar-field
   files equal core-v0.14), a non-linear solve of both constraints at the start by defect
   correction (chi per wave vector; the homogeneous part of K takes the box mean of the
   Hamiltonian constraint; a longitudinal At_ij takes the momentum constraint). Residuals:
   H 2.12e-6 to 1.2e-13 at 32 cells, 3.38e-5 to 4.9e-13 at 64; the Python twin agrees to
   1.7e-15; restart exact. On the vacuum-slice deck at its amplitude it changes nothing a
   run sees after the first step (peak 0.19479 against 0.19482); it pays where the band is
   resolved and the amplitude larger (|n| <= 4, amplitude 10: 7.7e-4 against 5.8e-3). It
   stops on several ranks, refined meshes and several fields. Its card check waits in the
   queue (q0184). It enters a release only after that check and after Track E's independent
   check of the three points the session named.

4. The net momentum (ruling B). The box mean of the momentum constraint is 8 pi times the
   net momentum of the realisation, a condition on the first-order data that no metric of
   the torus absorbs. With one draw per pair 41 per cent of the rms residual stays after the
   solve; with two draws 1.1 per cent (32 cells) and 0.44 per cent (64). Ruling: the solved
   slice is used with `noise_draws = independent`; the printed remainder is quoted; the
   field content is not changed. This is finding F1 seen from the constraint side.

5. The zero-point energy (consequence C). With every lattice mode in its vacuum state the
   solved slice puts the modes' zero-point energy into the mean expansion: K_0 moves by
   -3.766e-7 at 32 cells and -6.0125e-6 at 64 (the fourth power of the cut-off);
   extrapolated to 512 cells 0.8 per cent, NOT run. Ruling: the option stays as it is (it is
   what the constraints require of the data as given); every deck that uses it states the
   printed shift; the alternative (a counter-term in the potential) is not used before the
   knowledge base has read what the lattice papers do on this point; no member of P2 or P3
   starts before that reading. That the lockstep background does not follow the shift is an
   inconsistency whose size core states in the interface text.

6. The two slicing choices the session made and stated (zero shear at first order, as
   today; all of the second-order momentum constraint into At_ij) are confirmed as the
   scouting default until Track E's check. The session's reading of its stop clause (it
   escalated the one choice the papers do not fix and went on with those it could state)
   is accepted.

7. Several ranks: the solved slice and the consistent kicks both stop there, and a box above
   about 320^3 needs several cards on Delta. Source item S6 is widened to "the Fourier
   solves of the scalar-field module (the consistent kicks and the slice solve) on several
   ranks".

8. Track A. The continuum reference is the density at the PEAK of the analytic profile,
   1.4763 rho_m (the lead's check A-20261205-161711-036e9f1: both values remove the box
   mean; 1.4695 is the value at the nearest cell centre and tends to the peak value as the
   square of the spacing; the fresh reader's explanation was wrong, its number right):
   accepted, no second reader; latenesses are quoted against it, the cell-centre value once
   as such. P0K (the linear cloud on release core-v0.13) equals P0L (core-v0.6) to 3e-13:
   the mid-time lead of the cubic member comes from the cloud, not the build; PK1 failed as
   written. The continuation of the approved test P2C-a (q0183) from its own restart files
   is approved up to 3.2 card-hours at priority 2 (16.7 are free toward G2). The fresh
   reader's report stands as the section "Report" of its README (no session's tool writes a
   file of that name). Condition (c) is not judged.

9. Track C. The 0.52 member on mesh B is stable to 800 M (Q52B held): a stable member stays
   stable on both meshes. Gate G3 (decision 0082) goes to review when q0181 and q0182 are
   read, with the table of the collapse time at N/8, N/4, N/2 and the verdict on the law
   written before the runs; the series N to 4N on Delta
   (`longruns/lists/delta_ppc.list`, now in the handoff) extends it and is not its
   condition.

10. Track D. G3-G4 (particle number) holds as written; the gauge leg at M/12 reads NEITHER
    of the two readings fixed beforehand (the difference changes sign against M/8 in six of
    six windows): recorded, G3-E1 stays failed as written and quoted as a systematic. Claim G
    may go to an independent verifier now as a partial check; a helper writes the
    per-particle reader. The M/16 member (about 142 GB, estimated) fits no single card of
    Delta: the processor check of the default `metric_drvts` setting first; `removal_record`
    and `acc_nsphere` on several ranks go to core's list.

11. Track B: the particle-mesh term is measured (2.5 to 5 times below the mesh error) and
    a = 32 is still not covered (2.35 e, 1.66 with M8's term): no departure is claimed, as
    its scope requires. Track E: the four wordings are in; the two half-amplitude members
    are entered; its lead corrects decision 0089 item 3: the odd part of an exact sign pair
    holds odd orders only, so the alternative to first order is third order (1/64 in power).

12. Disk. 3.30 TB free at 09:30 PST, 0.09 TB less than ninety minutes before; the entries
    in the queue will write about 0.1 TB more. Until the user rules on the deletion lists no
    owner enters a card run above 10 GB except one a gate waits for, and no processor run
    writes more than 5 GB without saying so first. The dispatcher is stopped below 3.0 TB.

13. Pace. Batch 77 (seven sessions) took the usage from 24 to 34 per cent in eighty-five
    minutes: today's amount is used. Sunday: Track E's independent check of the solved slice
    and the band rule applied to its lists; the knowledge base's reading on the zero-point
    energy; Track D's verifier and helper; the leads that read q0177, q0178, q0179 to q0184.
