# 0075 The family of consistent kicks; a defect of table potentials; rulings after batch 64

Status: ACCEPTED · 2026-12-02 (08:45 PST) · orchestrator (decision 0017)

The allotments stand.

1. The family of kicks consistent at second order (branch `core/kick-family`, source
   on `core/kick-order2`; values `<scalar_field> noise_kick_consistent = true | k |
   pi | flow | time`; executables `scratch/core/exe/core_kick-family/`; with the
   option absent 75 of 75 regression items have the bytes of `core-v0.12`; card
   check q0167 waits). Derived before any code: with kicks of the momenta only, the
   constraints leave one free scalar function, the second-order kick of the field
   momentum; the long-wavelength system both papers start from slaves K to the field
   and its momentum, allows no kick of the conformal factor, and fixes that function
   up to the slicing on which the first-order kick is simultaneous: proper time
   gives the member that existed (k), equal e-folds the new member `time`; the
   members `pi` and `flow` correspond to no slicing. Measured (32 cells, band
   |n| <= 8, Track E's reader, identical random numbers): every member removes the
   same constraint residual, leaves the first order and the transverse-traceless
   field alone, and moves the second-order scalars at order one; the skewness of
   the curvature perturbation moves by 1.3e-4 (k), 4.9e-4 (time), +1.89 per cent
   (pi) and -0.96 per cent (flow) of itself. Rulings: (a) the bracket of decision
   0074 item 2(c) is now quoted as two numbers, 3.6e-4 of the skewness between the
   two members the papers' own system allows and about 2.9 per cent over the whole
   family, each with "32 cells, band |n| <= 8" until the production band is
   measured; (b) the selection argument (section 8.8 of `kick_second_order.md`, its
   equations 8.4 and 8.5, and the leading-order predictor) is checked by a second
   agent before a note states it; (c) released values: `k`, `pi`, `time`; `flow`
   stays a documented scouting value.
2. One release from the branches that are ready. Release `core-v0.13` is made once,
   from `core/kick-order2`, `core/kick-family`, `core/tt-second-order` (merged into
   `core/nrpic` today, Python only) and `core/tracks-acf`, when their card checks
   (q0156, q0167, q0163) have been judged; a branch whose check is late or fails a
   clause is left out and the rule of decision 0063 item 2 holds for each.
3. The second-order transverse-traceless reference. The second agent
   (`tracks/E-stoch-inf/tt2/check/CHECK.md`) derived the equation before reading
   core's (thirteen source terms; no term differs), reached the measured even part
   by another route (first-order fields from the odd part of the dumps) to 6e-5 to
   3e-4 for |n|^2 <= 16, and its controls fail as they must (every term tested with
   its sign). Blocking: nothing, for the scalar sector at noise level 0 on 32 and 64
   cells and for the one pair with both sectors. Points (b), (c) and (d) of decision
   0065 item 3 are met for those runs. The citation carries the check's two changes:
   the reference leaves out the stencil leak of the second-order conformal factor
   (the cause of the 2e-3 floor on the higher shells); the two forms of the gauge
   map agree in the continuum and differ on the mesh (6e-3 of the field on the
   higher shells of 32 cells), which is quoted as the lattice uncertainty of the
   Poisson-gauge field. Core puts both into the reference and its text.
4. Induced gravitational waves from the curvature spectrum
   (`tracks/E-stoch-inf/future/f1_kernel/`). The track's own radiation-era kernel
   reproduces the closed forms of its source (the monochromatic case to 5.6e-13,
   the flat-spectrum constant to 6e-9). Fed with the runs' spectra it gives, inside
   a box's band, the linear result within 5e-4 to 2.8e-3. Two facts set what can be
   claimed: the linear spectrum of paper B's inflection potential peaks at 1.15,
   outside the kernel's perturbative regime, so only ratios mean anything; and a
   256-cell box holds 0.79 to 0.24 of the induced spectrum across its band, the peak
   of the induced spectrum lying outside every box run so far. No induced spectrum
   is published in the corpus for the potentials of the two papers. Track E's lead
   states the cost of a box placed on the peak and proposes it or not; a second
   agent checks the kernel script before a note quotes its numbers.
5. A DEFECT of every release with `potential = table` (found by Track E's F8
   helper, cause verified by core's lead with runs in which it could have failed):
   the compiler contracts the Hermite derivative of the table into multiply-adds, so
   equal node values no longer cancel and the slope of a flat table becomes a
   rounding of a few 1e-9 whose sign changes from stage to stage; with the kicks on,
   the host-side background then divides by a momentum of that size, becomes not a
   number and indexes the table with it (segmentation fault; the guard does not see
   that vector). Affected: Track E's table decks of F4, F8 and F11 (differences of
   the background momentum of 2e-15 to 9e-12 on the decks that ran; the flat start
   of F8 is invalid on every release); the decks of gates G2 and G3 use analytic
   potentials and are not touched. Workaround now: tabulate V - V0 and give V0 as
   `v_offset`. Fix: the next source session (the derivative written in differences,
   a stop of the background on a value that is not finite, the guard extended), as
   a change without an option that alters the bytes of table runs, stated as such.
6. Also to the next source session: the refusal of the linear cloud with the new
   spread (decision 0073 item 2(a)); the source filter, which is not conservative at
   faces between refinement levels (1.4e-4 to 6.5e-4 of the integral with two static
   levels in flat space, 1e-14 on one level; run core-20261202-141944-8243fba): as
   an option that is off when absent, since every refined series in progress would
   otherwise change in the middle; the tracks with refined meshes and a filter say
   which of their statements carry that size.
7. Track E, the constraint residual of F4 at t = 3 is not the second-order residual
   of the kicks (the option lowers it by 1.06, not by three or more); the box-R
   deviation is tested with the table tabulated as V - V0 (processors).
8. Track A. Condition (a) stays as written and not met (0.973 at detection); a
   criterion is not re-normalised after its numbers are known; the other
   normalisations go to the second review as information, and the smooth-profile
   pair of decision 0056 item 3 remains the route. Condition (b): the finder is
   probed offline on the restart files that exist between the crossing and t = 360
   (processors); none before the crossing is needed. The quarter-amplitude member
   is now a gate result on `core-v0.10` alone.
9. Track F. The pair alone at m/12 is not a second mesh for the pair at m/16 (phase
   apart by 96 degrees at 140 M; the bound of 5 degrees crossed at 59 M). Stated in
   advance, before the two short members at the finer finest spacing are read: if
   their bound P61-2 holds, the 80-M member is the next run and the allotment is
   raised by its ten card-hours in the decision that follows the reading; if it
   fails, nothing is added and the clump alone uses what is free.
10. Usage: 48 per cent at 08:10 PST. Batch 64 ran seven sessions and used 13 per
    cent in 2.2 hours, against the pace decision 0074 item 10 had just set: the
    orchestrator's fault. From now on at most three sessions at a time, one of them
    a source session, and nothing is started above 80 per cent but sessions that
    read card results.
