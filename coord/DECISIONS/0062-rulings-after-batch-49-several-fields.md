# 0062 Rulings after batch 49: several scalar fields are written

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Several scalar fields (two to four) with their stochastic sources exist on branch
   `core/multi-field`, on top of the tensor candidate (source commit 1bf92df8;
   `<scalar_field> nfields` and its options; a lean dump `dump_vars`; executables
   `scratch/core/exe/core_multi-field/`). With the options absent the 75 regression
   items have the bytes of the tensor candidate (run core-20261201-181426-6e72bf2).
   It is the candidate for `core-v0.12`, after `core-v0.11`. Release needs: (a) its
   card check (queue entry q0145, K1 to K5); (b) Track E's independent check naming
   nothing blocking; (c) the one disagreement settled: core's derivation takes the
   metric potential of the initial slice from the comoving density, the
   specification took it from the adiabatic curvature perturbation, and core reports
   that the latter leaves a first-order constraint residual on a turning trajectory.
   Track E's checker derives the linearised constraints for itself and tests the
   slice with a run in which either form could fail. If the two still disagree, a
   third reader decides from the equations.
2. Not done in the candidate, to be said wherever it is used: local coefficients
   (noise level 2) and the evolved background for several fields; refined meshes;
   several ranks; a curved field-space metric; more than four fields.
3. Track E's plan: the independent review blocked the first round as written on
   three items (the fall of the leaked transverse-traceless power with the mesh; a
   criterion of one per cent that sampling alone fails; a diffusion well that is
   crossed classically). The lead confirmed them with numbers of its own and amended
   the plan (section 6, dated). The first round is queued (q0146 to q0149). F4 and
   F8 get card runs only after their processor groundwork.
4. Track E, test T9(c) of the tensor check on a card (run E-20261201-153921-9bc2b1f):
   failed as written (the constraint records of the inflection deck with both
   sectors are 29 and 9.3 times the scalar-only twin's); under the dated amendment
   the Hamiltonian part holds and the momentum part does not, cause open. It is not a
   condition of the release, which adds an option and changes nothing without it; it
   is a question for the addendum G2T and for the science of F10: the size of the
   second-order constraint residual with tensor sources at full amplitude is stated
   with every tensor result.
5. Track A: the tests ran as ruled. The reference's own lateness of 16 to 17 per cent
   comes from building the initial data with one particle per cell (at eight per
   root cell the deposit reaches the continuum value; runs A-20261201-182037-14dd0ae,
   A-20261201-180611-3441b3f). Whether the evolution adds a delay of its own is open
   until the Newtonian runs at twice the particles and the spherical member at twice
   the particles (q0144) have ended; then a reader who produced none of it checks the
   reading. The steps of 1 to 2 per cent in the deposited density at root-cell faces
   are in `core-v0.10` as in `core-v0.6` and persist at eight particles per root
   cell: core answers.
6. Track B: the two choices that differ from the check's wording (the seed pair at
   one particle per cell; the 64/128 pair at eight per cell) are accepted, each
   labelled with its particle number where its error term is used.
7. Cards: two cards shared first-in first-out with another user give about one
   card-hour per hour to this program; fifteen entries wait. Order of what the user
   asked for first: an owner whose entry serves the tensor and future-work program
   or a release check names it to the orchestrator, who may remove a long chain's
   waiting entry of lower urgency from the head of the order and re-enter it behind
   (no job in Slurm is touched).
