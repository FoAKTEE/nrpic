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

## 2026-12-04 09:32 CST, entry 2: outcome of C1 and C2

Run orch-20261204-152922-b95636c (processor lane, 5 runs of one core each, 40 to 76 s of processor time
per run; executable sha256 in `exe.sha256` of the run directory; exit 0). Figure `fig/radtube.png`
(looked at: the three radiation-limit cases lie on the exact curve and on each other; the s = 1 case is
visibly different, lower shock speed and velocity plateau). Numbers `fig/check.txt`.

Exact solution (script): p* = 0.313983, v* = 0.463381, V_s = 0.752115, head 0.2691, tail 0.4378, shock
0.8008. My hand values of entry 1 (0.314, 0.463, 0.752, 0.269, 0.438, 0.801) agree.

| Clause | Outcome |
|---|---|
| P-C1 | HOLDS. `sod.athinput` to t = 0.5, exit 0, 51 tables, none with a non-finite entry. |
| P-C2a | HOLDS for s = 1e-4 and 1e-8: plateau p within 3.4e-4 and 2.9e-4 of p*, v within 1.7e-4 and 2.1e-4 of v* (bound 5e-3); shock cell at 0.80125 against 0.80085 (0.16 cell; bound 2 cells); fan invariant within 6.5e-4 (bound 5e-3); pressure in the fan within 4.0e-3. No message of the primitive solver in the logs. |
| P-C2b | HOLDS: s = 1e-8 against s = 1e-4, pressure within 5.9e-5 on the smooth parts (bound 1e-3; expected order s/e = 1e-4). |
| P-C2c | HOLDS (the control sees the equation of state): s = 1 gives a plateau p = 0.339, v = 0.270 and a shock at 0.709, against 0.314, 0.463, 0.801. |
| P-C2d | HOLDS (I gave it 70 per cent): s = 1e-12 runs, and is equal to s = 1e-8 to six digits in every number of the table. |

What this establishes: on a fixed flat spacetime, in one dimension, the ideal gas of `dyn_grmhd` with
gamma = 4/3 and a tracer rest mass reproduces a strong shock tube of the radiation fluid to the truncation
error of the scheme, down to a tracer density of 1e-12 of the pressure. So an equation-of-state policy
(item C3) is not required. What it does NOT establish: anything with Z4c, with an expanding background,
with refinement, in three dimensions, or on a card. Those need item C1.

Not tested, and it matters for the tracer: in an expanding universe n m_b/e grows as a. Starting at 1e-8
and expanding by 1e3 leaves it at 1e-5, a relative change of the threshold of the same order (the
threshold depends on w at order one), far below the 1 per cent aimed at.

Wall time of the test: under two minutes. No card was used (the card lane was empty for the whole
session, `current.env` had `LANE_a100int=` at every reading).

## 2026-12-04 09:50 CST, entry 3: scoping closed; what is handed over

Verdict (b): feasible after source item C1 (required, about 250 lines) and C2 (conditional, about 80);
README section 0. Written: `README.md` (evidence, derivation, cost, risks, fallback, literature list CK1
to CK9), `../techpaper/sections/09-collapse.tex` in full, the draft request
`../outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md` (not sent; its front matter says so).

A correction made while writing, recorded because it changed a statement: I first wrote the spherical
validation family as an explicit formula in the zeta radial coordinate. The shape parameter of DESIGN 2.4
carries a factor 1 - (3/2)C that I believe comes from the change between the curvature-form radial
coordinate and the zeta one, so the explicit family in the zeta coordinate is not what I wrote. V2 now
names the family by its source and leaves form and coordinate to K5. The three threshold values
(0.457, 0.489, 0.553) are arithmetic of the formula in `analysis/threshold.py` and do not depend on this.

Proposed to the orchestrator (not edited by me, they are not my files):
- DESIGN 7.1, row S9 (b): replace "not specified here" by a pointer to `collapse/README.md` and the draft.
- DESIGN 1.2, stretch: the radiation route needs no reheating model beyond "instant", and takes the
  member's own periodic box as the collapse box.
- Literature list for the knowledge base: README section 8 (CK1 to CK9), extending K5, K6, K13.
- Section 08's sigmoid width w_c is what the leg would measure (offset and scatter of the true threshold
  about the criterion); at nu = 8 a scatter of 2 per cent already multiplies beta by 2.3.

Not done, and why: no run with Z4c and a fluid (no executable has a generator for it; building was
outside the brief); no card used (card lane empty all session); no cost measured (the 2 to 6 card-hours
per run is arithmetic on the scalar-field throughput with an assumed factor for the fluid); the
initial-data formulas (C.1) to (C.5) are derived by hand and have not been checked numerically (the first
task once the leg is approved: the Python writer with a spectral check that the constraints vanish and
that the growing mode of a linear wave is reproduced).

The registered run's manifest was committed on the main checkout (delta/port) by nrpic-run; I did not push
that branch.
