# Next source session of core (one Fable session of about two hours)

Written 2026-11-25T12:20Z by the core lead (batch 17); rewritten 2026-11-26T02:55Z (batch 23);
rewritten 2026-11-28T18:50Z (batch 42) after release core-v0.9 (tag on ad54460e, merged into
main at 226e8ab4). Items 0, 0b and 1 of batch 23 are DONE in core-v0.9 (`deposit_fine_shape`
inert at a level face, the compensation pass conservative across a level face, parameters
added on a restart; `CHANGELOG.md` section core-v0.9). Order below: defects first, then what a
gate waits for, small and default-off items before large ones. Every item leaves runs without
its option byte-identical (byte regression `analysis/release/regress_v04.py` against the
release then current, 75 items) and goes onto its own branch from `core/nrpic` with a READY
and a new directory under `scratch/core/exe/` (never replacing a published one:
`EXE_PROVENANCE.md`). Source facts below were read at ad54460e [VERIFIED by reading]; numbers
of tracks are theirs unless a core run id is given.

Update 2026-11-29T08:57Z (batch 45, core lead): items 1 and 2 below are DONE in the candidate
core-v0.10 (branch `core/deposit-restart`, source 87da91ef, merged into `core/nrpic` at
37eeb029; card check PASS, run core-20261129-084920-c430b8c; `RELEASE-v0.10.md`). What they
left open is item 2b. New item 0 (Track C's review, decision 0056 item 4) goes first: a gate
review waits for it.

## For the Fable session, in this order

0. **ADM mass on coordinate spheres in a history file** (Track C's G3 scope review S9,
   `track/C-sidm:tracks/C-sidm/g3/scope_review/SCOPE_REVIEW.md` lines 190-195; decision 0056
   item 4; earlier W6 of `interfaces/REQUESTS_WAVE3.md`, deferred). The question behind it:
   C's collapsing member G3A-60 has a horizon of area mass 0.886 of the total while 99.8 per
   cent of the rest mass is excised; without an evolution-time mass nobody can say whether
   the rest left through the outer faces, is in matter outside the horizon, or is a defect
   of the horizon (C's numbers, same file lines 32-33, 67-70). Today no history of this code
   holds a mass integral: `outputs/history.cpp` `LoadZ4cHistoryData` (lines 176-) writes nine
   constraint norms and the volume, and only the initial-data code computes an ADM mass.
   - What: `<z4c> adm_mass_nrad = 0` (off when absent), `adm_mass_radius_<k>` (C asks for
     50, 100, 200 M), written every `adm_mass_dt` to a separate file `<basename>.adm_mass.txt`
     (time, then one column per radius; a separate file so that every `z4c.user.hst` stays
     byte-identical). Quantity: M(r) = (1/16 pi) oint_{S_r} (d_j gamma_ij - d_i gamma_jj) n^i
     r^2 dOmega, Cartesian components, flat unit normal [BACKGROUND: the ADM surface integral
     at finite radius; it equals the total mass only as r grows and in a slice that is
     asymptotically flat there: at finite r it carries O(M^2/r) and gauge terms]. Add the
     rest mass of particles outside each sphere (sum m over |x| > r, one reduction in the
     particle module) as a second column per radius, so that matter that crosses a sphere is
     not mistaken for a mass loss.
   - Where: the spheres exist for wave extraction: `z4c/z4c.cpp` 231-244 builds
     `spherical_grids` (`nrad_wave_extraction`, `extraction_radius_<n>`) of class
     `SphericalGrid` (`geodesic-grid/spherical_grid.hpp` 20-45: `InterpolateToSphere`,
     `interp_coord`, `interp_vals`; solid angles in `geodesic_grid.hpp` line 25). New file
     `z4c/z4c_adm_mass.cpp`: the vector f_i = d_j gamma_ij - d_i gamma_jj from `adm.g_dd` with
     the stencils `Dx<NGHOST>` already used in `z4c_calculate_weyl_scalars.cpp` line 145, into
     a three-component scratch array; interpolate to a second vector of spheres with their own
     radii; sum f_i n^i r^2 dOmega; global sum over ranks; write on rank 0. Called from the
     task list at the cadence of the waveform output (`z4c_wave_extr.cpp`).
   - Tests: (T1) one puncture in isotropic coordinates at t = 0 (psi = 1 + M/2r): M(r) = M at
     r = 10, 20, 40 M up to the interpolation and stencil error, which falls with the cell
     size at the order of the stencil on two meshes; (T2) a table cluster of `nrpic_cf` at
     t = 0 (C's b = 0.1 equilibrium): M(r) outside the matter equals the ADM mass the
     initial-data code prints, and the particle column equals the rest mass outside r from
     the particle file; (T3) the Oppenheimer-Snyder collapse `problems/os/os_amr.athinput`
     (M = 1) to 25 M: M(20) within 1e-3 of 1 after the gauge pulse has passed r = 20; (T4)
     byte regression 75 of 75 (off by default); a card run of T1 and T3. About 1.5 hours.
   - What Track C can use today, without new source [JUDGEMENT on the route; each piece
     exists]: the metric at any time of a run with a restart file, by continuing that file
     one cycle with dump outputs added on the command line (core-v0.9, parameters added on a
     restart), e.g. `athena -r <rst> time/nlim=<restart cycle + 1> output9/file_type=bin
     output9/variable=adm output9/dcycle=1 output9/double_precision=true` (the same blocks
     were added on a restart in run core-20261128-183043-e270622, script
     `analysis/guard_a/ga_diag.sh` lines 18-21) [VERIFIED that such a continuation writes the
     dumps; the one-cycle form is TO VERIFY]; the dumps are read by `python/nrpic/athena_bin.py`
     `read_bin`; the particle snapshot of the same time gives the rest mass outside r. Missing
     is the offline integral itself (no script in `python/` or in any track's analysis
     computes a surface integral of the ADM mass; searched for adm_mass, ADM mass, madm): a
     short analysis script (finite differences of g_dd on the dump, trilinear interpolation to
     a sphere, quadrature) that must first pass T1 on a t = 0 dump of a puncture. C's restart
     files at t = 0, t_H and 600 M are what S9 names. Either C or core writes it; it is
     analysis of AthenaK output and needs no release.

1. **[DONE in core-v0.10] Defect: a particle whose reconstructed metric gives a non-finite Lorentz factor writes
   NaN into E and S_ij without a word, and the guard does not see the sources** (found by
   core's diagnosis of Track A's guard stop, batch 42: runs core-20261128-183043-e270622,
   reader core-20261128-184203-896492d; `JOURNAL.md` entries from 2026-11-28T18:45Z).
   - What happens: in A's coarse member RT2a-A (A-20261128-081045-1e001cd) the deposit of
     cycle 3080 holds non-finite E and S_ij in the 8^3 cells around the origin (one cubic
     cloud widened by the compensation pass) while S_i is finite there; the guard passes
     cycle 3080 because it tests only the evolved Z4c fields, and stops at cycle 3081 after
     the RK4 stages have carried the NaN into Khat, A_ij, Theta and 47 MeshBlocks, naming a
     cell at r = 1.56, outside the horizon, which is not where it began.
   - Where: `athenak/src/particles/nrpic.cpp` `NrpicDepositSources` lines 866-883: W =
     `nrpic::LorentzFactor(gi, up, uup)` = sqrt(1 + gamma^ij u_i u_j) from the metric
     reconstructed at the particle (`nrpic_kernels.hpp` 324-331, no check), E = m W, S_ij =
     m u_i u_j / W, S_i = m u_i. The same amounts in `nrpic_mpi.cpp` 600-614 (several ranks),
     W also in `nrpic_collide.cpp` 210 and `nrpic_accretion.cpp` 111. The guard:
     `particles/nrpic_guard.cpp` `GuardCheck` (105-150) loops over `pz4c->u0` only.
   - Fix (proposal): (a) in the deposit, a particle whose 1 + gamma^ij u_i u_j is not > 0 or
     whose W is not finite deposits nothing and is flagged for removal (counted like an
     excision, a history column `n_badmetric`, one log line per cycle with the first such
     particle's position, level and the value under the root); (b) the guard also tests
     `ptmunu->u_tmunu` (and `u_tmunu_step` when `step_density`), so that a non-finite source
     stops the run in the cycle it appears and names the source cell.
   - Smallest test: A's processor reproducer, 9 cycles, 48 s on 4 threads: `athena_cpu_omp
     -r scratch/A-emd-pbh/A-20261128-081045-1e001cd/rst/ball.00015.rst time/tlim=48.5`
     (A's `threshold_ball/scripts/ga_repro.sh`, or core's `analysis/guard_a/ga_diag.sh` D1
     with dumps). Today: guard stop at cycle 3081, 317832 non-finite values, first cell
     MeshBlock 31. With (b) alone: stop at cycle 3080 naming tmunu_E in one of the level-5
     blocks at the origin (gid 42, 79, 116, 153, 190, 227, 264, 301). With (a): no
     non-finite source at 3080 (`ga_read.py` on dumps: zero non-finite tmunu values), one
     particle counted; whether the run then passes 48.14 depends on the growth at the
     centre (item 5), not on this fix. Byte regression 75 of 75 (no regression set-up has
     such a particle) [TO VERIFY by the run].
2. **[DONE in core-v0.10] Defect: with `deposit_adaptive = true` a run continued from a restart file is not the
   uninterrupted run** (test RS, run core-20261128-184151-393d854, reader
   core-20261128-185441-e0bfaae: from S1L's file at t = 50 the continued run has E_max 22 per
   cent off at the first row and alpha_min 1.2e-8 off at the second, on core-v0.6 and core-v0.9
   alike; with `deposit_adaptive = false` every column repeats within 1e-13). Track A's S1L (box deck, CIC, `deposit_adaptive`) continued on a card from
   `rst/peak.00001.rst` at t = 50 differs from its own uninterrupted evolution by ~1e-3 in
   alpha_min from the first row (A's inbox 34).
   - Where: the level cap of each particle comes from the density of the previous deposit,
     `e_prev` (`nrpic.cpp` 775-791, 890-912); the restart file holds the step densities
     (`nrpic_io.cpp` 1290-1313, `u_tmunu_step`) but neither that density nor `tm_prev`, and
     the initialization after a restart deposits twice, the first time at the lowest
     allowed level (`nrpic.cpp` 1658-1666), so the caps of the first deposits after a
     restart are taken from a smeared density.
   - Fix (proposal): write `e_prev` (or the last deposit's sqrt(gamma) E) and `tm_prev` into
     the restart file (a block after the step densities, new version tag; older files keep
     today's fallback) and skip the two initialization deposits' cap estimate when they are
     read. Test: `analysis/restart_s1l/rs_run.sh` pair a9 with the new build (continued =
     straight to 1e-13 in every compared column of `nrpic.hst`); pair n6 unchanged;
     `restart_test.py`; byte regression 75 of 75.
2b. **What core-v0.10 left open of items 1 and 2** (`interfaces/deposit_restart.md`; branch
   journal `JOURNAL-deposit-restart.md` entry 4): the restart block `NRPDEP01` is neither
   written nor read on several MPI ranks, so a continued run with `deposit_adaptive` on
   several ranks keeps the defect of item 2 (test: the small deck of `dr_small.sh` group R on
   2 ranks of the MPI build); no bound on the reconstructed metric gamma_ij at a particle
   (determinant -20 at the centre of Track A's member; the removal of item 1 stands in for
   it); a particle whose Lorentz factor is finite but below one is still deposited; the
   lapse option `interp_lapse_bound` was tested only on Track A's file, not on a deck with a
   known lapse profile.
3. **Level faces between MPI ranks** (core-v0.9, not done): the compensation pass and the
   fine-shape rule correct a level face only when both blocks are on one rank
   (`particles/nrpic_levelface.cpp`); on several ranks a level face between blocks of
   different ranks keeps two fluxes. Test: `analysis/faces_finder/comp_cons.py` on 1, 2, 4
   ranks of the MPI build (E integral against the particle sum to 1e-13 on each).
4. **The conservation record on several ranks** (core-v0.8, not done): the `cons.hst` record
   due at the next cycle after a restart is lost on several MPI ranks (one rank fixed in
   core-v0.8, block `NRPCNS01`). Test: `restart_test.py` with the MPI build on 2 ranks.
5. **Guard relative to the last radius** (core-v0.8, not done): `ah_exc_max_growth` compares
   a found surface with the starting radius of the search, not with the last accepted
   radius; a slow false growth passes. Test: Track D's ES-FL deck (their run) and a
   processor case with a horizon grown in steps.

## Not for the Fable session of two hours, in order

6. **The lapse inside a collapsed region and around a hole** (W30; gates: Track D G2/G3 with
   `lapse_leak`; now also Track A's coarse member): the relaxed lapse is pulled back towards
   one inside a horizon (A's RT2a-A: the smallest lapse on the mesh 0.27-0.34 at the origin
   at t = 48, and |A_ij| at the origin grows 2-3 times per cycle before the stop; reader
   core-20261128-184203-896492d). Linked to item 1: the lapse excision (`alpha_exc` 0.1)
   removed 55984 particles at cycle 3074 although no mesh value of the lapse was below 0.34
   (RT2a-A's history and D1 agree), so the metric reconstructed at the particles undershoots
   the mesh values near the steep centre (`interp = bspline`) [JUDGEMENT; not isolated by a
   run]; the same reconstruction gives the non-finite W of item 1. `lapse_leak_hole` needs
   a tracked puncture and does not act here. Design work (candidates a-c in
   `interfaces/REQUESTS_WAVE3.md` W30, plus switching the leak off inside a found horizon);
   larger than two hours.
7. **core/oblate into a release** (core G2 ladder row 3). Lead work, not Fable: the branch
   (tip 4f01a81f, 2026-11-20, not merged) merges main, reruns T1 (conformal factor equal to
   the potential of a homogeneous oblate spheroid to float32 rounding) and T2 (byte-identical
   without the component), publishes with READY; its card run core-20261119-144923-1a7c274
   (M/4 and M/8 to 55 M, 0.557 card-hours) is rerun on the merged build.
8. **Cost of the compensated deposit on a card and inside a coupled run** (core-v0.9, not
   measured): a timing run, no source.
9. Later, no gate waits now: W18 in-situ Fourier modes (Track B); W25 sub-steps of E's
   lockstep record; W22 collisions on several ranks (C); (W6 is now item 0); W1 an
   hrms criterion of the finder (F); F's wave extraction beyond l = 8; W31 ii, a step limit
   for `lapse_leak` x dt; Track A's false acceptance of P0L6 at t = 118.12 (no restart file
   between 110 and 120 to retest).

## Already served without new source

- Parameters added on a restart (core-v0.9): `-r <file> <block>/<name>=<value>` adds a
  parameter the file does not hold, with one log line (used in batch 42 for four dump outputs,
  run core-20261128-183043-e270622).
- Restart on SIGTERM (core-v0.7; `coord/INTERFACES/preempted_runs.md`).
- Setting for Track A's coarse member: `ah_exc_factor = 1.0` set before the first horizon find
  took the run to t = 49 without a stop (run core-20261128-184550-5ced205, figure
  core-20261128-193939-1cedc20); set at t = 48 it is too late (core-20261128-185419-02805a3).

## Added in batch 46 (2026-12-01): the area of the finder's surface at small ntheta

Run core-20261201-125949-0be431b (`interfaces/finder_stop.md` section 8): on a settled
vacuum puncture the same converged surface (mean radius equal to 1e-7) has area 49.789 at
`ntheta` 5 and 50.368 at 17 (mass 0.58 per cent low at the default). Read `integrals[iarea]`
in `z4c/fastflow.cpp` (near line 1696) and the Gauss-Legendre weights: is the area element
integrated with the right measure at small ntheta, or is the sum truncated with the
spectral representation (lmax)? If it is a quadrature defect, a fix with the default grid
changes every horizon mass of decks without `ntheta`; if it is the expected quadrature error
of an interpolated metric, change only the defaults (to 17 and 16) and the READY text. A
check without source: the area of the same surface for (ntheta, lmax) = (5, 16) is not
allowed (lmax < ntheta is required?) [TO VERIFY]; (17, 4) against (5, 4) separates the two.
