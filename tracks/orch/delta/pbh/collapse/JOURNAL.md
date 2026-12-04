# Journal of the collapse-leg scoping

Worktree `wt/pbh-collapse`, branch `delta/pbh-collapse` (from `delta/port` bb3ec3b9c). Owner id of the
runs: orch. Predictions are written here BEFORE a test runs; outcomes follow, failed ones included.
Labels as in DESIGN.md: [VERIFIED] read in this tree at the locator given; [DERIVED] in README.md;
[ESTIMATE]; [JUDGEMENT]; literature from memory is marked \verify{} in the section and listed in
README.md section 8. Nothing was fetched from the web; nothing was computed on the login node.

## 2026-12-04 09:20 CST, entry 0: what was read

- `AGENT_RULES.md`, `DESIGN.md` 0, 1.1, 1.2, 2, 4, 5, 15, `analysis/threshold.py`, `techpaper/sections/09-collapse.tex`.
- Source tree `athenak/src/` at bb3ec3b9c (release core-v0.13), read only: `dyn_grmhd/`, `eos/primitive-solver/`,
  `eos/primitive_solver_hyd.hpp`, `coordinates/{coordinates,excision}.cpp`, `z4c/{z4c,z4c_calcrhs,z4c_amr,
  z4c_tasks,fastflow}.cpp`, `mesh/{meshblock_pack,mesh_refinement}.cpp`, `pgen/pgen.cpp`,
  `pgen/nrpic/nrpic_cosmo.cpp`, `pgen/tests/{shock_tube,linear_wave}.cpp`, both `CMakeLists.txt`.
- Builds `.work/build_*_v13/CMakeCache.txt` (eight): every one has `PROBLEM=built_in_pgens`.
- Decks: `problems/tests/fluid_tov_z4c.athinput`, `athenak/inputs/dyn_grmhd/*.athinput`,
  `problems/cosmo_amr/peak_amr.athinput`, `problems/scalar/flrw_dust_field.athinput` (a scalar field, not a
  fluid), `python/nrpic/expanding_ball.py` (dust ball for particles).
- Track A through git (`origin/track/A-emd-pbh`, never edited): `tracks/A-emd-pbh/STATUS.md`,
  `gauge/GAUGE.md`, `periodic_threshold/{README.md,scripts/make_peak_ic.py}`; `cosmo/ic/make_field.py`.

Finding that decides test 6 of the brief: the module `dyn_grmhd` is compiled into every existing build and
Z4c with it, but no problem generator of those builds initialises a fluid together with a Z4c spacetime.
`dyngr_tov` (the star of `fluid_tov_z4c.athinput`) needs a build with `PROBLEM=dyn_grmhd/dyngr_tov`, which
does not exist under `.work/`; the built-in `shock_tube` and `linear_wave` fill the ADM variables of a FIXED
flat spacetime (`<adm>` block; `shock_tube.cpp:297-308`) and never call `ADMToZ4c`. So the test "an existing
deck with hydro and Z4c together" cannot be run without a new build, and I do not build. What the existing
build CAN answer is the other open point of the inventory, the equation of state: tests C1 and C2 below
(processors, one core each, seconds).

## 2026-12-04 09:25 CST, entry 1: predictions for C1 and C2 (written before the run)

Executable `.work/build_cpu_v13/src/athena`. Runner `scripts/radtube.sh`, check `scripts/radtube_check.py`.

**C1 (smoke).** The stock deck `athenak/inputs/dyn_grmhd/sod.athinput` (dyn_grmhd, flat fixed spacetime,
magnetised Sod tube, gamma = 2) runs to t = 0.5 and exits 0. Refuted by any other exit status or a
non-finite table. (Says only that the module of this tree runs in this build.)

**C2 (radiation limit of the ideal gas).** `decks/radtube.athinput`: gamma = 4/3, p_L = 1, p_R = 0.1, at
rest, B = 0, tracer rest-mass density s on both sides, 400 cells, rk3, ppm4, hlle, t = 0.4. The ideal gas of
the primitive solver has e = n(m_b + T/(gamma-1)), p = nT (`idealgas.hpp:58-66`), so p/e = (1/3)(1 - s/e):
radiation up to s/e. Exact solution for p = e/3 (README 3.6), by hand before the run: p* about 0.314,
v* about 0.463, shock speed about 0.752 (shock at x about 0.801), rarefaction head at
x = 0.5 - 0.4/sqrt3 = 0.269, tail at about 0.438. Predictions:
- P-C2a: s = 1e-4 and s = 1e-8 run to the end with finite fields; the plateau between tail and shock has
  p and v within 0.5 per cent of the exact p*, v*; the shock sits within 2 cells (0.005) of the exact place;
  inside the fan |artanh v - (sqrt3/4) ln(p_L/p)| < 5e-3.
- P-C2b: the pressure of s = 1e-8 differs from that of s = 1e-4 by less than 1e-3 relative on the smooth
  parts (the difference is of order s/e = 1e-4).
- P-C2c: s = 1 (rest mass comparable to the pressure, NOT a radiation fluid) differs from the exact p = e/3
  plateau by more than 2 per cent. This is the control: if it agreed, the test would not see the equation of
  state.
- P-C2d: s = 1e-12 (enthalpy per rest mass 4e12) still runs and still holds P-C2a. I give this 70 per cent;
  a failure here bounds the tracer density from below and is recorded as such.
Refuted: a clause above not holding. Consequence if P-C2a fails: the ideal gas cannot stand in for the
radiation fluid and an equation-of-state policy for p = e/3 becomes a required source item, not an optional one.
