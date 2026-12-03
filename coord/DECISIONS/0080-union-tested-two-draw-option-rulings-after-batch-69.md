# 0080 The union of the ready branches is tested; the two-draw ensemble exists as an option; rulings after batch 69

Status: ACCEPTED · 2026-12-02 (14:10 PST) · orchestrator (decision 0017)

The allotments stand.

1. The trial merge (branch `core/union-v13`: `core/nrpic` with `core/tracks-acf`,
   `core/defects`, `core/kick-order2`, `core/kick-family`, `core/tt2-ensemble`)
   merged without a conflict in source; its processor build writes the bytes of
   release `core-v0.12` on 75 of 75 regression items and the bytes of each branch's
   published executable on that branch's example deck (runs
   core-20261202-203127-5ed136f, -203149-fe00c42, -203759-1ed70e6). The release
   session uses it (`tracks/core/UNION-v13.md` lists what it still owes: the card
   checks q0156, q0163, q0167, q0168, the threaded and MPI builds, the Python unit
   tests, the scalar-field regression, restart, MPI smoke and chain tests).
2. The two-draw ensemble (branch `core/noise-draws` on the union; `<scalar_field>
   noise_draws = pair | independent`, absent: pair, the bytes of the union;
   executables `scratch/core/exe/core_noise-draws/`; card check q0171 waits).
   Derived before code: the operator form with two independent draws equals the
   real part of the mode function times the existing draw plus the imaginary part
   times a second draw, so the power per mode and every one-point moment are
   unchanged and the cross-spectrum is real. Measured on two decks at 32 cells,
   eight seeds per ensemble: the box mean of the momentum density is 23 of its
   scatter away from zero with one draw (formula 23.8 and 23.0) and 0.06 and 0.03
   with two; every run sits on the formula with its own draws to 1e-5. The box mean
   of the momentum-constraint record equals 8 pi times that momentum to one per
   cent: a homogeneous residual in every one-draw run, about zero with two; the
   LOCAL norm of the momentum constraint is the same in both ensembles, so the
   residuals Track E has been reading locally are not explained by it. The mean
   second-order tensor power is isotropic within a lattice orbit to rounding with
   two draws (0.6 to 1 per cent with one); shell means move by 0.3 per cent on the
   first shell and less than 0.1 above. The formulae reproduce the knowledge base's
   independent numbers (0.5947, 0.4901). Rulings: (a) the option goes into the
   release that follows its card check (with `core-v0.13` if q0171 is judged by
   then, else the next); (b) not built and stated: noise level 2 and the mesh mode
   equation with two draws; (c) a second agent checks the source file and the
   derivation after the reset; (d) Track E runs its pairs that differ in the
   ensemble alone on processors now (scouting, decision 0013).
3. The published data package of arXiv:2604.03628 (licence CC-BY-4.0; read, not
   committed): it holds the background of every model as tables, the box of every
   run and the curvature spectra. The model with large non-Gaussianity has joins of
   width 0.200 and its anchor seven e-folds before the start; Track E rebuilds its
   table from these. Comparison values at tree-level peak 1e-3: the published
   lattice peak is 0.95e-3 at 4.23 reference wave numbers for the mild model and
   1.66e-3 at 5.27 for the other (tree level 1.00e-3 at 4.25 and 0.99e-3 at 4.22):
   the non-linear shift of the second is the number a run of ours can be tested
   against. The normalisation of the inflation-era tensor arrays is not established
   (a factor 1e7 from the appendix figure): not used for amplitudes.
4. Cards. Four chains and one batch job hold the five places; the short entries
   (the four card checks of core, Track A's pair, Track E's sign pair) pass through
   one place. Nothing in Slurm is touched. From now on a fifth chain is not entered
   while four are in Slurm or waiting ahead of short entries: one place stays for
   entries of one job.
5. Usage: 70 per cent at 13:52 PST, 24 hours to the reset. No further source session
   before the reset. What still runs: Track E's lead now; the release session and
   its clerk when the card checks are judged; the leads of the tracks whose cards
   end. Above 85 per cent nothing is started.
