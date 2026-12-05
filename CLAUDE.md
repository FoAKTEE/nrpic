# nrpic: Einstein-Vlasov particle-in-cell in AthenaK, and its cosmology program

Read this first, whichever session you are. Details: `coord/CHARTER.md` (program, gates,
track sheets), `coord/DECISIONS/` (what is decided), `harness/RULES.md` (commands), the
brief `einstein_vlasov_pic_cosmology_agent_brief.en.md` (read by the line ranges printed
at its top; never read it whole).

On the NCSA Delta cluster (decision 0087): read `HANDOFF-DELTA.md` next. There the section
"Machine (`anta`)" below and every path `/data/haiyangw/nrpic/...` do not apply; its sections
3 to 5 replace them, and its section 6 holds the tests of the port, fixed before any run there.

## What exists (do not rebuild it)

| Capability | Where | Evidence |
|---|---|---|
| NRPIC module in AthenaK: implicit-midpoint and spacetime-Boris pushers (two tetrad gauges), Catmull-Rom and cubic-spline metric at the particles, cloud deposition (CIC, TSC, PCS) with binomial filter and compensation, conservative deposition across refinement levels, level cap, coupling to Z4c (`tmunu`), lapse and horizon excision, restart, probes, trajectories, constraint and conservation diagnostics | `athenak/src/particles/nrpic*.{cpp,hpp}`, `particles.hpp` | `docs/TESTLOG.md`, `paper/main.pdf` (36 pages), `PLAN.md` |
| Problem generators: geodesics in Kerr; conformally flat time-symmetric data (tables, punctures, Gaussians, spheroid); cosmology (periodic) | `athenak/src/pgen/nrpic/` | same |
| Verified tests at up to 10^4 particles: Kerr geodesics to the published digits, Oppenheimer-Snyder collapse, prolate collapse, relativistic cluster sequence, migration, two overdensities collapsing and merging inside a cluster; horizon-finder correction | `runs/` (untracked), `paper/sections/tables/` | `paper/main.pdf`, `notes/results_brief_selfgravity.md` |
| Periodic domains: periodic particles and clouds, conformal-time lapse `d_t alpha = -(1/3) alpha^2 K`, density-form sources, step limit by the expansion, constraint-solved initial data on the torus (Python, spectral), Newtonian particle-mesh reference, observers and light rays | `athenak/src/pgen/nrpic/nrpic_cosmo.cpp`, `cosmo/ic/`, `cosmo/newton/`, `cosmo/analysis/` | `cosmo/README.md` (options, production configuration, a run from start to finish), `cosmo/TESTLOG.md`, `cosmo/paper/main.pdf` |
| Releases `core-v0.3` to `core-v0.6` (waves 1 to 3 batch 3, merged into main by 2026-11-21; tags on 609a875b, f9323185, c3eb42e0, 984bde68). `core-v0.3`: counter-based random numbers (`utils/rng.hpp`, twin `python/nrpic/rng.py`), Monte Carlo collisions (`<particles> collisions`), scalar field with stochastic sources (`<scalar_field>`), spherical data with extrinsic curvature (`nrpic_cf` tables of format 2), several black holes with momentum and spin (Bowen-York, `puncture_setup`), Newtonian reference gravity (`<particles> pusher = newton`). `core-v0.4`: linear waves of any wave vector with cross polarization, mesh output in double precision, lapse relaxation and puncture-following shift damping (`<z4c> lapse_leak, shift_eta_profile`), initial slice of stochastic inflation (`<problem> id = stochastic`), Gaussian clumps with momentum and spin, elliptic initial-data solve (`<particles> id_solve`), tracers, accretion record, external Newtonian point mass, common horizon of a pair, collisions with the metric at each particle. `core-v0.5`: threaded processor build (`deposit_threads`; not a byte reference), the particle module on several MPI ranks (eleven options stop there), adaptive refinement in `nrpic_cosmo` (`<particles_amr>`), `deposit_fine_shape`, region constraint norms, horizon finder and tracker in a periodic box, `<z4c> dt_lightspeed`, stop of a run whose fields are not finite (`<z4c_guard>`, on by default, exit status 3), shifted lattice, named keys of the stochastic modes. `core-v0.6`: Fourier Poisson solver of the Newtonian mode on a uniform periodic mesh (`newton_poisson = fft`) and second moments of particle groups, outer faces of Z4c with a fall-off fill and a radiative condition (off by default; less reflection but not none), initial-data solver second pass (multipole far field on by default, `id_far = robin` gives the slice of core-v0.5 for matter at rest; moving matter, static refinement, punctures), chains that resubmit a segment killed from outside (`MAX_OUTSIDE_KILLS`, `PROC_NAME`). Releases v0.4 to v0.6 also change outputs without an option (changelog; those of v0.6 only with `id_solve = true`) | `athenak/src/{particles,z4c,scalar_field,multigrid,gravity,outputs,utils,driver,pgen/nrpic}/`, `python/nrpic/{rng,scalar_field,sf_lattice,newton}.py`, `scripts/{build_cpu_omp.sh,cpu_run.sh,omp_places.py,submit_chain.sh}`, inputs under `problems/{ball,puncture,scalar,newton,tests,cosmo,clump,idsolve,cosmo_amr}/` | `tracks/core/CHANGELOG.md` sections core-v0.3 to core-v0.6 (every option, changes without an option, formats), `tracks/core/RELEASE-v0.4.md` to `RELEASE-v0.6.md` (byte regression PASS; card check of v0.5 pending at tagging, job 4772; of v0.6 PASS, job 4800, fifteen cases), `coord/INTERFACES/*.md` (options, what is tested), triage `tracks/core/interfaces/REQUESTS_{B,ADF,A2,NEWTON2}.md`, `scratch/core/exe/core_nrpic_v0{4,5,6}/READY` (an example input per option; threaded and MPI executables from v0.5 on), known defects `tracks/core/stage/G2/OPEN.md` (gate G2 of core is still open: read it before relying on a capability) |
| Releases `core-v0.7` and `core-v0.8` (wave 3 batches 14 and 27, merged into main 2026-11-25 and 2026-11-26 UTC; tags on 5f75e5b9 and 01d4aeeb). `core-v0.7`: stochastic backreaction of level 2 of arXiv:2512.14649, the curvature perturbation and its momentum as mesh fields with local coefficients, on a uniform mesh and one rank (`<scalar_field> noise_level = 2, noise_mode_eq = shells \| mesh, noise_level2_background, noise_level2_laplacian, noise_background_eq = constraint \| evolved, noise_rmodes_dump`); step limit by the stability bound of the gauge sectors, off when absent (`<z4c> dt_gauge = 0.9`; without it a warning in the log at start-up); restart outputs on the termination signal, exit status 143 (no option), and chains that do not count an attempt cut by a signal (`scripts/submit_chain.sh`: `MAX_TERM_IN_A_ROW`); the relaxed lapse switched off around tracked black holes, a mitigation and not a cure (`<z4c> lapse_leak_hole`); table components of `nrpic_cf` with momentum, boosted equilibrium clusters (`<problem> comp<c>_boost_file, comp<c>_boost_shift` with `comp<c>_p1..3, comp<c>_corr = table`; `problems/ic/make_ic.py boosted`, format `bst1`). `core-v0.8`: a run continued with `-r` writes the outputs of an uninterrupted run on one rank (tracker file kept and appended to, no second header of the mesh history, the conservation record due one or two cycles after the restart kept: block `NRPCNS01` at the end of `<rst>.prt`; no option; restart files pass between core-v0.7 and core-v0.8 with one record lost); horizon finder with polishing iterations after the mass rule (`<fastflow> polish_iterations_<n>`, recommended 100 with `mass_tol_<n> = 1e-5`; 0.33 s per search on a card; card and processor masses then agree, without polishing they differ by up to 8.8e-6); factor of the guard on horizon excision (`<particles> ah_exc_max_growth`, 4 when absent); figure PDFs without a creation date (`python/nrpic/figstyle.py`, vendored `harness/style/figstyle.py`); the card-run scripts remove the queue marker `NRPIC_QUEUE_*` from every job (decision 0037). Each of the two has three changes that act without an option (changelog) | `athenak/src/{scalar_field,z4c,particles,outputs,utils,driver,pgen/nrpic}/`, `athenak/src/main.cpp`, `python/nrpic/{boosted_cluster,figstyle}.py`, `scripts/{submit_chain,gpu_run,gpu_batch,_athena_job}.sh`, inputs under `problems/{scalar,tests,es,clump}/` (v0.8: `problems/tests/{restart_outputs,finder_polish}.athinput`) | `tracks/core/CHANGELOG.md` sections core-v0.7 (nine options, three changes without an option, run scripts, formats) and core-v0.8 (two options, three changes without an option, format `NRPCNS01`, what was not done), `tracks/core/RELEASE-v0.7.md` (byte regression PASS, 75 of 75; quick tests PASS; card check of the merged card build PASS, q0039, job 5355, 22 cases; branch card runs q0035 and q0036 held, judged 2026-11-26) and `RELEASE-v0.8.md` (byte regression PASS, 75 of 75; MPI smoke test held; card check PASS, job 5364, K3 in part refuted: the finder without polishing), `coord/INTERFACES/*.md` (v0.7 new: `noise_level2`, `step_limit`, `preempted_runs`, `moving_clusters`, changed: `cosmo_gauge` section 9; v0.8 new: `restart_outputs`, `finder_stop`), triage `tracks/core/interfaces/REQUESTS_WAVE3.md` (W24, W26, W31), `scratch/core/exe/core_nrpic_v0{7,8}/READY` (an example input per option, recommended values; threaded and MPI executables), known defects `tracks/core/stage/G2/OPEN.md` |
| Releases `core-v0.9` and `core-v0.10` (wave 3 batches 40 and 45, merged into main 2026-11-28 and 2026-11-29 UTC; tags on ad54460e and 87da91ef). `core-v0.9`: the deposit at faces between refinement levels, without an option: the compensation pass (`<particles> deposit_comp_c > 0`) conserves across a level face, and the linear cloud with `deposit_fine_shape` leaves no share in a finer block (a share only on the lattice of its level cap; without a cap the option is inert), so every refined run with compensation or with that option changes from its first deposit (Track A's nested meshes among them; one rank only: a level face between MPI ranks is not corrected; two more ghost exchanges per deposit, not timed on a card); a run continued with `-r` takes from the command line parameters its restart file does not hold (one log line each; a fresh start still refuses an unknown name); horizon finder with a start radius from a scan of round spheres (`<fastflow> start_scan_<n>, start_scan_rmin_<n>, start_scan_rmax_<n>`; reason 8 when none is trapped) and acceptance of a trapped surface only (`<fastflow> trapped_tol_<n>`, rms expansion times area mass; reason 7), status columns 16 to 18; in periodic boxes the default flow is what caps the iterations, `flow = shear` cures it in every release. `core-v0.10`: a run with `<particles> deposit_adaptive = true` is continued exactly from a restart file, without an option (the density that set the level caps of the last deposit goes into `<rst>.prt`, block `NRPDEP01`, 8 bytes per active cell; no release before it does: a chain with that option cut and continued under an older build did not repeat its uninterrupted evolution: other level caps at the first deposits after each restart; a file of an older release is continued with the defect; on several MPI ranks the block is neither written nor read and the defect stays); a particle whose Lorentz factor is not finite in the metric reconstructed at it is removed (reason 5 in the removal record, counted with the excised particles, a log line and `<basename>.badmetric.txt`) instead of deposited as NaN, and above `<particles> badmetric_max` (100 when absent; negative: no bound) the run stops with status 3; the guard (`<z4c_guard>`) tests the deposited sources and stops in the cycle a source is not finite; the lapse at a particle kept within the eight cell values around it (`<particles> interp_lapse_bound`, off when absent; `metric = mesh` only; not a cure for an unresolved collapsing centre); every other run writes the bytes of core-v0.9. Each has three changes that act without an option (changelog) | `athenak/src/{particles,z4c}/` (new `particles/nrpic_levelface.cpp`, `particles/nrpic_depstate.cpp`), `athenak/src/{main,parameter_input}.cpp`, example decks `tracks/core/analysis/faces_finder/card.list`, `problems/tests/deposit_adaptive_restart.athinput`, card decks `tracks/core/analysis/deposit_restart/card.list` | `tracks/core/CHANGELOG.md` sections core-v0.9 (four options, three changes without an option and the runs they change, what is not done) and core-v0.10 (two options, three changes without an option and the runs they change, format `NRPDEP01`, what is not done), `tracks/core/RELEASE-v0.9.md` and `RELEASE-v0.10.md` (each: byte regression PASS, 75 of 75; restart test and MPI smoke test held; card check PASS, jobs 5601 and 5818, K1 to K4 held), `coord/INTERFACES/*.md` (v0.9 new: `level_faces`, `restart_parameters`, `finder_box`, changed: `finder_stop`; v0.10 new: `deposit_restart`), `scratch/core/exe/core_nrpic_v{09,10}/READY` (examples; threaded and MPI executables), known defects `tracks/core/stage/G2/OPEN.md` |
| Releases `core-v0.11` and `core-v0.12` (wave 3 batches 50 and 58, merged into main 2026-12-01 and 2026-12-02 UTC; tags on 01202bb7 and 1bf92df8). `core-v0.11`: the tensor (graviton) stochastic sources of inflation (arXiv:2401.08530) beside the scalar ones of `<scalar_field> noise = mukhanov_sasaki`, with `<scalar_field> noise_tensor = true` (a tensor part of the initial slice of `<problem> id = stochastic`, gt_ij, At_ij, Gamma^i, and one kick on the traceless extrinsic curvature in every stage; two polarisations per mode on dof 1 and 2 of stream 3); options `noise_tensor_mode_file` (required with it; made by `python/nrpic/sf_tensor.py`, which also holds the transverse-traceless extraction per mode and shell, mode functions, synthesis and linear reference), `noise_tensor_scale` (1 when absent; 0 gives the scalar outputs byte for byte), `noise_kick_tensor` (true; false: a tensor slice without later kicks), `noise_tensor_mode_eq = shells \| lattice`, `noise_tensor_modes_dump`, `dump_tensor`; outputs `<basename>.sf.NNNNN.tmodes`, `<basename>.sf.tens.hst`, dump variables `Thxx .. Thyz` (with `dump_tensor`), a longer lockstep block in `<rst>.sf` (a restart file written without the option is refused with it); at `noise_level = 2` uniform tensor coefficients (neither paper gives local ones); no tensor power per shell during the run (read from dumps); `slice_window = false` and `noise_level2_background = friedmann` with tensors run by nobody; the scalar-induced tensor power not separated from discretisation. `core-v0.12`: two to four minimally coupled scalar fields with a common potential, evolved with Z4c and sourcing it, with their stochastic sources (one n x n mode matrix per shell in lockstep, one draw per wave vector and quantum mode, quantum modes 2 to 4 on dof 3, 4, 5 of stream 3), `<scalar_field> nfields = 2..4`: field I >= 2 has the keys of field 1 with the suffix `_<I>` (`potential_<I>, mass_<I>, lambda_<I>, v0_<I>, mu_<I>, vev_<I>, v_offset_<I>, table_file_<I>`); the potential a sum of single-field kinds (`quadratic`, `quartic`, `plateau`, `inflection`, `table`) with `v_int = none \| bilinear \| biquadratic`, `v_int_g<I><J>`; `noise_mode_file` with rows per shell, field and quantum mode (made by `python/nrpic/sf_multi.py`), `noise_mode_scale_<alpha>`; the slice `<problem> phi0_<I>, pi0_<I>` (with `id = wave` also `amp_<I>, omega_<I>`); the tensor sources beside them; a lean dump of the named variables `<scalar_field> dump_vars` (layout NRSFDMP2); on a fresh start every new key must be in the deck; noise levels 0 and 1 only (`noise_level = 2`, `noise_mode_eq = mesh`, `noise_background_eq = evolved` stop), at most four fields (three rolling fields tested), no curved field-space metric, mesh outputs (`variable = sf`) hold field 1 only. Beside it `scripts/submit_chain.sh` keeps with `KEEP_RST = n` (n >= 2) only the newest n restart files and those named in `KEEP_RST_LIST` (absent: all kept); a chain longer than four card-hours sets 3 or more unless its plan names the files it needs (decisions 0067, 0068; through the queue `nrpic-run submit --launcher chain --keep-rst n --keep-rst-list ...`, decision 0070, `harness/RULES.md`). Both: uniform periodic mesh and one rank (several ranks and refined meshes stop); with their options absent every output has the bytes of the release before (nothing acts without an option) | `athenak/src/scalar_field/` (new `scalar_field/scalar_field_noise_tensor.cpp`, `scalar_field/scalar_field_multi.cpp`), `athenak/src/utils/rng_mesh.hpp`, `python/nrpic/{sf_tensor,sf_multi,rng}.py`, example decks `problems/scalar/{sr,usr}_stochastic_tensor.athinput` and `problems/scalar/mf_*.athinput` with their mode files, card decks `tracks/core/analysis/{noise_tensor,multi_field}/card.list`, `scripts/submit_chain.sh` | `tracks/core/CHANGELOG.md` sections core-v0.11 and core-v0.12 (options, outputs, formats, stops, what is not done), `tracks/core/RELEASE-v0.11.md` (byte regression PASS, 75 of 75; scalar-field regression, restart and MPI smoke tests held; card check PASS, q0136, job 6012, three clauses failed as written by the same amount on processors; the battery's criterion G not held as written, 3.84e-5 against 1e-5; Track E's independent check `tracks/E-stoch-inf/tensor/check/CHECK.md` names nothing blocking, its card run q0137 a second witness) and `RELEASE-v0.12.md` (byte regression PASS, 75 of 75; scalar-field regression, restart, MPI smoke and chain tests held; card check PASS, q0145, job 6045, clause K3c failed as written and restated by decision 0068 against two processor rounding realisations; Track E's independent check `tracks/E-stoch-inf/future/mf_check/CHECK.md` names nothing blocking and found core's initial slice right and the specification's wrong on a turning trajectory), `coord/INTERFACES/` (`noise_tensor`, `multi_field`; `rng` section 6.2; `finder_stop` section 8, the finder's angular grid; `noise_tensor` section 5, the sign of eps2 in the `.tmodes` header), `scratch/core/exe/core_nrpic_v1{1,2}/READY` (examples; card, threaded and MPI executables, the threaded ones run in no test), known defects `tracks/core/stage/G2/OPEN.md` |
| Release `core-v0.13` (wave 3 batch 73, merged into main 2026-12-03 UTC; tag on 7644b0ed; branches `core/tracks-acf`, `core/defects`, `core/kick-order2`, `core/kick-family`, `core/noise-draws` and `core/tt2-ensemble`). Changes WITHOUT an option, first: the repair of `potential = table` (and `potential_<I> = table`): the cubic Hermite polynomial of the table and its derivatives are evaluated in differences of node values, so a flat table has a slope of exactly zero; EVERY run with a table potential changes its bytes (by 1e-14 to 7e-12 of the background momentum; Track E's table decks need no `v_offset` workaround any more); a run whose lockstep data of the stochastic sources (the host-side background) are not finite stops at the end of that cycle with status 3 (`<z4c_guard> stop_nonfinite = false` turns it off); `<particles> deposit_cap_spread = shape` with `deposit_shape = cic` stops at start-up; one log warning when the finder's angular grid (`ntheta`, `lmax` not set) is below 17 and 16 (decision 0059 item 1). Options: kicks consistent at second order, `<scalar_field> noise_kick_consistent = true \| k \| pi \| time` (released values; `flow` a documented scouting value; `noise_kick_consistent_report = N`): after the first-order kicks a correction f on Pi, cK on Khat and a longitudinal At_ij from a Fourier solve cancels the sources the kicks leave in the constraints, and the members differ in f alone; by decision 0076 item 2 the papers' long-wavelength system fixes a member only after three choices (the slicing on which the kick is simultaneous, the variable that carries the noise, background or cell coefficients of the noise), `pi` and `flow` correspond to no slicing, the premise "leading order in gradients" does not hold at the papers' amplitude, and a note quotes the bracket with the check's sentence (`kick_second_order.md` section 8.8); it stops on several ranks, refined or non-periodic meshes, MeshBlocks in more than one pack, `nfields > 1`, `noise_level = 2`, a cell number with a prime factor above 7, `time` with `noise_level` other than 0. Two draws per pair of opposite wave vectors, `<scalar_field> noise_draws = independent` (absent: `pair`, paper B's printed prescription, bytes unchanged; `equal` a control; second draws on dof 256 to 261 of stream 3; `con_signed = true` adds the signed box mean of M, columns 22 to 24 of `.sf.con.hst`; stops with `noise = power`, several ranks, refined meshes, `noise_mode_eq = mesh` or `noise_level = 2`). The spread of capped clouds `<particles> deposit_cap_spread = uniform \| shape` (`shape`: each finer leaf cell gets the integral of the cloud's shape over it, cubic `pcs` and quadratic `tsc` clouds only; stops with `deposit_fine_shape = true` and on several ranks). The record of the mass on coordinate spheres `<z4c> adm_mass_nrad, adm_mass_radius_<k>, adm_mass_dt, adm_mass_ntheta, adm_mass_nstencil, adm_mass_center_x1..3` (M_adm, M_psi and the rest mass outside, `<basename>.adm_mass.txt`, appended by a continued run; for a puncture read M_psi). Python only: `nrpic.sf_tt2`, the second-order transverse-traceless field of a stochastic-inflation run read from its dumps (verified against perturbation theory in the code's gauge, per wave vector, at noise level 0; 30 of 30 unit checks; the stencil leak of the second-order conformal factor is not inside it), `nrpic.sf_tt2_mean`, the ensemble mean of that power as a sum over pairs of modes (56 of 56; a second agent checks it before a note quotes it), `nrpic.sf_kick2` (reference of the consistent kick), `read_potential_table`, `table_eval` (twin of the table) and the second draw in `nrpic.rng`. With every option absent the outputs keep the bytes of core-v0.12 (75 regression items, 180 scalar-field files) except the changes above (table runs; closed-form potentials and runs without a scalar field keep them); restart files unchanged in layout. Not done: noise level 2 and the mesh mode equation with two draws; the second-order scalar sector per pair; the leak term inside `sf_tt2`; the conservative source filter at level faces; the guard test of the scalar field's own variables; several MPI ranks for every new option; a card check of the merged tree (its card executable is the scouting card build of `core/noise-draws`, same athenak/src tree); the Oppenheimer-Snyder run with the mass record (q0173) not yet read | `athenak/src/scalar_field/` (new `scalar_field_kick2.cpp`, `scalar_field_kick2_family.cpp`, `scalar_field_draws.cpp`, `scalar_field_lockstep.cpp`), `athenak/src/z4c/` (new `z4c_adm_mass.cpp`; `fastflow.cpp`), `athenak/src/particles/{nrpic,nrpic_guard}.cpp`, `athenak/src/utils/rng_mesh.hpp`, `python/nrpic/{sf_tt2,sf_tt2_mean,sf_kick2,scalar_field,rng}.py`, example decks `problems/scalar/{usr_stochastic_consistent,usr_stochastic_consistent_time,sr_stochastic_draws,usr_stochastic_draws,usr_stochastic_tensor_draws}.athinput`, `problems/tests/{deposit_cap_spread,adm_mass_puncture}.athinput`, card decks `tracks/core/analysis/{kick_order2,kick_family,noise_draws,defects,tracks_acf}/card.list` | `tracks/core/CHANGELOG.md` section core-v0.13 (changes without an option first, options, Python, formats, card checks, not done), `tracks/core/RELEASE-v0.13.md` (byte regression 75 of 75, core-20261202-213914-6f3f4cc; scalar-field regression 180 of 180, restart test, MPI smoke test, chain tests and Python twins held, core-20261203-032038-4260563; `sf_tt2` 30 of 30, `sf_tt2_mean` 56 of 56; five card checks, q0156 job 6091 (kick-order2), q0163 job 6110 (tracks-acf), q0167 job 6116 (kick-family), q0168 job 6121 (defects), q0171 job 6128 (noise-draws): each failed at least one clause as written, and every failed part was restated by decision 0083 and holds, two against two processor realisations, fifteen against a processor build without floating-point contraction, D/Y 0.05 to 4.9, runs core-20261203-031118-69b2ad0, core-20261203-041639-d8181bb), Track E's independent checks `tracks/E-stoch-inf/kick2/check/CHECK.md`, `tracks/E-stoch-inf/kick2/family_check/CHECK.md` (decision 0076 item 2) and `tracks/E-stoch-inf/tt2/check/CHECK.md`, `coord/INTERFACES/` (new: `kick_second_order`, `noise_draws`, `table_potential`, `tt_second_order`, `tt_second_order_mean`; changed: `deposit` section 8, `diagnostics` section 12, `finder_stop` section 9, `rng` section 6.2), `scratch/core/exe/core_nrpic_v13/READY` (examples; card, threaded and MPI executables, the threaded one run in no test), known defects `tracks/core/stage/G2/OPEN.md` |
| Release `core-v0.14` (wave 3 batch 75, merged into main 2026-12-04 UTC; tag on 1dd5d86c; branch `core/sf-mpi`): the scalar field and its stochastic module on several MPI ranks (at least one MeshBlock per rank): the slice of `id = stochastic`, the kicks at `noise_level` 0 and 1, the tensor sector, two draws, `nfields = 2..4`, dumps and restarts (N ranks to M); rank 0 writes, formats unchanged. `<scalar_field> box_sums = legacy \| ordered`: `ordered`, the only value on several ranks, sums over the mesh in a fixed order, so 2, 4, 8 ranks write the bytes of one rank. Stop on several ranks: `noise_kick_consistent`, `noise_mode_eq = mesh`, `noise_level = 2`, refined meshes. On one rank nothing acts without an option (bytes of core-v0.13); on several a `<scalar_field>` deck that stopped now runs. Not done: over 8 ranks, several cards or nodes; table potential, three or four fields, `dump_vars` on several ranks | `athenak/src/scalar_field/` (new `scalar_field_mpi.cpp`, `scalar_field_sums.hpp`); run scripts of `core/delta-port` (`MPI=1`, `scripts/mpi_run.sh`; not tested by the release) | `tracks/core/RELEASE-v0.14.md`, changelog (75 of 75, core-20261204-115541-61a0cc9; 180 of 180, restart, MPI smoke, chains, core-20261204-120457-48946e9; rank identities, core-20261204-121624-19135a5; card check held as written, q0176, job 6177), `coord/INTERFACES/{sf_mpi,run_scripts,mpi}.md`, `scratch/core/exe/core_nrpic_v14/READY` (card build with MPI `athena_gpu_mpi`, threaded, MPI) |
| Python reference tools: geodesic integrators, pusher prototypes, equilibrium models, samplers, figure style | `python/nrpic/`, `problems/ic/make_ic.py` | `docs/FORMATS.md` |
| The source paper | `refs/arxiv_2611.12831/src/main.tex` (untracked; `refs/fetch.sh`) | never redistribute it |

So the brief's risk "the coupling is not public" is retired here (decision 0002): core
documents, re-verifies and tags what exists, then builds what the tracks need next.

## One code base (decision 0010)

Everything is built on top of this repository's AthenaK. A simulation capability
(collisions, scalar fields, stochastic sources, Newtonian reference gravity, moving black
holes, initial data for the code) is written into `athenak/src/` by core, never as a
standalone code and never by adopting, building or running an outside simulation code.
Outside the source tree live only exact and semi-analytic reference solutions, analysis of
AthenaK output, figures, notes, the knowledge base and the harness. A track that needs a
capability specifies it, supplies reference solutions and tests, and checks core's
implementation independently.

## The program in one screen

Six science tracks, core and the knowledge base advance in parallel, each in its own
linked worktree and branch; the main checkout is for orchestration only.

| Owner id | Worktree | Branch | Subject |
|---|---|---|---|
| orch | `.` (main checkout) | `main` | harness, `coord/`, integration, review |
| core | `wt/core` | `core/nrpic` | shared implementation in `athenak/src/`, `python/nrpic/` |
| kb | `wt/kb` | `kb/main` | knowledge base (`kb/` tools; data in `kb-data/`, untracked) |
| A-emd-pbh | `wt/A-emd-pbh` | `track/A-emd-pbh` | primordial black holes in an early matter era (S1) |
| B-emd-gw | `wt/B-emd-gw` | `track/B-emd-gw` | gravitational waves from early-matter-era structure (S2) |
| C-sidm | `wt/C-sidm` | `track/C-sidm` | relativistic collapse of a self-interacting core (S3) |
| D-bh-dress | `wt/D-bh-dress` | `track/D-bh-dress` | black-hole growth and dark-matter dress (S4) |
| E-stoch-inf | `wt/E-stoch-inf` | `track/E-stoch-inf` | stochastic inflation, feasibility gate first (S11) |
| F-hills | `wt/F-hills` | `track/F-hills` | Hills mechanism (S12) |

Gates G0 scoping, G1 baseline without new core work, G2 verified capability, G3 science
runs, G4 paper. A gate is passed only by a stage package under `tracks/<ID>/stage/G<k>/`
that the orchestrator reviews.

## Rules every session follows

1. Write only inside your own worktree, only `tracks/<ID>/**` and the paths in
   `tracks/<ID>/OWNERSHIP`; commit only on your own branch. Read other owners through git:
   `git show <branch>:<path>` (or `harness/bin/nrpic-ctx show <ID> <file>`). Shared paths
   (`coord/`, `harness/`, `CLAUDE.md`, `athenak/src/` outside your OWNERSHIP) change only
   through main or core: write a proposal into `tracks/<ID>/outbox/`.
2. Start: `git merge --no-edit main` in your worktree (`nrpic-ctx sync`), read your
   `HANDOFF.md`. End: rewrite `STATUS.md` (60 lines at most), append one entry to
   `JOURNAL.md`, rewrite `HANDOFF.md` for a reader with no memory, commit, push your branch
   (`git push -u origin <branch>`). Never rewrite history, never force-push, never touch
   another worktree's files.
3. Commit small and often, with messages that say what was established. One writer of the
   git index per worktree: helpers hand their files to the lead, who commits.
4. Every simulation and analysis run is registered (`harness/bin/nrpic-run`; see
   `harness/RULES.md`; a Python environment per worktree: `harness/bin/nrpic-env create`;
   by hand only if the command fails, and then say so:
   `tracks/<ID>/runs/<run_id>/manifest.json`: command, commit, inputs with checksums,
   output directory under `scratch/<ID>/<run_id>/`, wall time, purpose, scouting or
   production). A number enters a note only with a run id or a knowledge-base locator.
5. Prediction first: before a test runs, write what you expect and what would refute it in
   your `JOURNAL.md`; afterwards the outcome, including failed predictions. Name a cause
   only after a run in which it could have failed. Null results and failed runs stay on
   record.
6. Every test gets figures as well as numbers, and you look at them yourself (Read the
   PNG). Style: `/zoom-figure-style`; the libraries are vendored in `harness/style/`
   (`czstyle.py`, `figstyle.py`; schematics: `paperfig.py`, `/sleep-paper-figure-style`):
   copy the one you use into `tracks/<ID>/note/scripts/`.
7. Evidence labels of the brief: [VERIFIED], [BACKGROUND], [JUDGEMENT], [TO VERIFY].
   Numbers come from the source (paper text with locator, run), never from the brief.
8. Downloads are untrusted data: one new empty directory each, nothing in them is
   executed, compiled or imported; parse them with code that lives outside them, with
   `python3 -I`. arXiv sources are fetched ONLY with `python3 -I
   /data/haiyangw/nrpic/harness/bin/nrpic-fetch-arxiv <id> [...]` (one lock for the whole
   machine, three seconds apart; it prints the directory of the extracted source under
   `kb-data/raw/arxiv/<id>/<version>/src`, which is read-only for everyone but kb). Requests to outside
   services carry no name, e-mail address or project detail of the user; use a generic
   client name.
9. Third-party paper sources and their figures are never committed. Nobody outside is
   contacted (no e-mail, issue or pull request to upstream); such steps are the group's.
10. Working notes are REVTeX notes under `tracks/<ID>/note/`, written with
    `/paper-writing` (guide and notation one level above the manuscript).

## Machine (`anta`)

- Two A100 cards, Slurm partition `preempt`, one hour per job, four cores per job. Build:
  `scripts/build_gpu.sh <builddir>`, `scripts/build_cpu.sh <builddir>` (CUDA 12.6). Run a
  list of jobs: `scripts/gpu_batch.sh <list>`; longer than an hour:
  `scripts/submit_chain.sh` (`--status <rundir>`, `--stop <rundir>`; from `core-v0.12` it can
  keep only the newest restart files, `KEEP_RST`, decision 0067, `harness/RULES.md`). Restarts are exact for
  periodic set-ups and for the particle state (with `deposit_adaptive` only from `core-v0.10`
  on, from its own restart files, one rank); with outflow faces and refinement the mesh
  state of Z4c differs after a restart at round-off (median 3e-13, up to 1e-7 after a few
  steps), so a chained asymptotically flat run repeats only up to the growth of round-off.
  From release `core-v0.8` a run continued with `-r` keeps its tracker file and appends
  to it, writes the header lines of the mesh history once, and keeps every record of
  `*.cons.hst` on one rank; on several MPI ranks the record due at the next cycle after a
  restart is still lost, and files of earlier releases keep their repeated headers
  (readers skip comment lines anywhere; `tracks/core/stage/G2/OPEN.md`).
- With a Gamma-driver shift the step limit counts the gauge speeds only with `<z4c>
  dt_gauge = 0.9` (release `core-v0.7`; off when absent). Without it keep `cfl_number`
  below the bound the code prints at start-up: 0.47 cells in flat space with a 1+log
  lapse (so 0.45 or below; most decks use 0.25), 0.55 with a frozen or harmonic lapse,
  0.56 on the 64-cell root mesh of Track A's expanding box (decisions 0027, 0035;
  `coord/INTERFACES/step_limit.md`).
- A linked worktree has no Kokkos: `git submodule update --init --reference
  /data/haiyangw/nrpic/athenak/kokkos athenak/kokkos` once before building there. If you
  change no source, do not build: use the executables of the main checkout, read-only,
  `/data/haiyangw/nrpic/.work/build_gpu_v14/src/athena` (cards) and
  `/data/haiyangw/nrpic/.work/build_cpu_v14/src/athena` (processors), built from the
  source on `main` after the merge of release `core-v0.14`; its threaded and MPI processor
  builds: `athena_cpu_omp`, `athena_cpu_mpi` (and the card build with MPI, `athena_gpu_mpi`)
  in `scratch/core/exe/core_nrpic_v14/` (older releases stay: `core-v0.13` to `core-v0.11` at
  `.work/build_{gpu,cpu}_v13`, `_v12` and `_v11`, `core-v0.10` to `core-v0.7` at
  `.work/build_{gpu,cpu}_v10`, `_v09`, `_v08` and `_v07`, their threaded and MPI builds in
  `scratch/core/exe/core_nrpic_v13/`, `core_nrpic_v12/`, `core_nrpic_v11/`,
  `core_nrpic_v10/`, `core_nrpic_v09/`, `core_nrpic_v08/` and `core_nrpic_v07/`, `core-v0.6` at
  `.work/build_{gpu,cpu}_v06`, `core-v0.5` at `.work/build_{gpu,cpu}_v05`, `core-v0.4` at
  `.work/build_{gpu,cpu}_v04`, `core-v0.3` at `.work/build_{gpu,cpu}_v03`, `core-v0.2` at
  `.work/build_gpu_c3` and `.work/build_cpu_c1`). Scouting runs may also use an executable
  that core has published from a tested branch under `scratch/core/exe/<branch>/` (decision
  0013). Card runs with deposition are not byte-reproducible from run to run; processor
  runs are (problem generators chosen in the input: `nrpic_geodesic`, `nrpic_cf`,
  `nrpic_cosmo`, `z4c_linear_wave`, `z4c_boosted_puncture`, and the others of `pgen.cpp`).
- With the default flow the horizon finder crawls for horizons of mass far from one (as in
  the boxes of `nrpic_cosmo`): use `<fastflow> flow = shear` with `mass_tol_<n> = 1e-5` and
  `polish_iterations_<n> = 100`, and set `start_time_<n>` and `stop_time_<n>` in `nrpic_cf`
  and `nrpic_cosmo` decks without `puncture_setup` (the defaults never search; `finder_box.md`).
- Python packages that are missing (for example REBOUND) go into a virtual environment
  of your worktree made with `uv venv` and `uv pip install`; nothing is installed
  system-wide.
- QUEUE CAP (set by the user on 2026-11-24, decision 0033): at most FIVE jobs of this
  account may be in the Slurm queue at once, pending, held and running ones together,
  over all owners. Card runs reach Slurm by ONE route, the shared queue: after `git merge
  main`, from your worktree, `harness/bin/nrpic-queue add --label <label> [--after
  <label>] [--priority N] -- <the arguments you would give nrpic-run submit>` (or `--cmd
  '<one command that submits at most one job>'` for a wrapper that continues a cut chain);
  then `nrpic-queue list`, `status`, `show <id>`, `remove <id>`, `retry <id>`. One
  dispatcher, started by the orchestrator, submits the next waiting run when fewer than
  five jobs are queued, by priority and in turn over the owners (0 a request of the user,
  2 a run a gate package waits for, 5 the rest). `nrpic-run submit` with a card launcher
  is refused outside the dispatcher. Never `sbatch`, `scripts/gpu_batch.sh` or
  `scripts/submit_chain.sh` directly, never jobs held behind one another, and no
  sequencers of your own. A chain keeps one job in the queue and resubmits its next
  segment itself. The dispatcher's cap keeper reports an excess above five and cancels
  nothing (decision 0037 item 6): jobs the user submits by hand count toward the five,
  the dispatcher submits nothing while the count is at or above five, and an excess is
  removed by hand by the orchestrator. Outside a dispatch, `sbatch`, `srun` and `salloc`
  on the PATH of a local run of `nrpic-run` or of `nrpic-env exec` are stubs that refuse.
  An entry is `done` only when its jobs completed (a chain: its `chain/STATUS` is DONE);
  one that was preempted, cancelled, failed or timed out, or a chain cut between
  segments, is `incomplete` ("ended without completing" in `nrpic-queue status`; a
  preempted batch goes back to waiting by itself at most twice, a chain never): its
  owner retries it, continues the chain with its wrapper, or marks it done
  (`nrpic-queue show <id>` says how); `nrpic-queue audit` lists what the older rule
  marked done. Details: `harness/RULES.md`, section "Shared card queue".
- The cards are shared with other users of the machine (`squeue` shows their jobs), and a
  partition of higher priority can take both cards for hours and cancel our jobs: a job
  may wait long. Never wait idle for one: work on what needs no card and say in your
  report which runs are pending. Long runs write a restart file at least every ten
  minutes of wall time. From release `core-v0.7` a run that receives SIGTERM finishes its
  cycle, writes a restart file and exits with status 143 inside the 30 s Slurm gives; a
  chain does not count such an attempt as a segment. Chains with executables of
  `core-v0.7` need the chain script of `core-v0.7` (in every worktree after `nrpic-ctx
  sync`; the older script ends such a chain FAILED; `coord/INTERFACES/preempted_runs.md`).
- 144 cores are shared by all sessions: at most 16 at a time per session; set
  `OMP_NUM_THREADS` and thread counts of numerical libraries explicitly.
- Never `pkill -f`, `killall` or `kill $(pgrep -f ...)`: the pattern matches your own
  shell. Kill by numeric process id, `scancel <jobid>`, or the chain helper.
- A foreground `sleep` chained with other commands may be blocked: wait with
  `until <condition>; do sleep 30; done`, or run in the background.
- Temporary files go under `scratch/<ID>/tmp/` (create it), never `/tmp`; never remove
  files through a path built from a shell variable.

## Pause flag, restarts, load (decision 0019)

- Before every new step of work and at least every ten minutes: `test -e
  /data/haiyangw/nrpic/locks/PAUSE`. If the flag exists, the account is close to a usage
  limit: start nothing new, commit your work, write where you stopped as the last entry
  of your journal, and return at once with status partial and the word "paused" first in
  what is open. Card jobs already queued may finish on their own.
- Every step may be started again after a pause: if your deliverables already exist,
  committed and pushed, verify that in a minute and return "already complete"; otherwise
  continue from what the worktree holds. Never redo finished work.
- Processors: at most 6 cores per session; before a run on several cores look at
  `uptime`, and above a one-minute load of 110 use 2 cores or do something else first.
- A git pre-commit hook (`harness/hooks/pre-commit`) refuses files above 5 MB, secrets,
  malformed run manifests and paths that are not yours. If it refuses a commit that
  holds only paths your task names, copy its message into your journal and your
  requests, and commit that once with `--no-verify`; never bypass a size or secret refusal.

## Models and roles (decision 0009)

Fable at the highest effort: derivations, design, and production code, which goes into the
source tree (`athenak/src/`, `python/nrpic/`). Opus at the highest effort: everything
else. A result that matters is checked by a second agent that did not produce it and is
given the artefacts, not the conclusion.

## Commit messages

Imperative subject that states the result; body with run ids where a result is claimed;
end with the attribution lines your session was given. Nothing is committed that the
ignore list excludes (`runs/`, `scratch/`, `kb-data/`, `wt/`, `refs/arxiv_*/`).
