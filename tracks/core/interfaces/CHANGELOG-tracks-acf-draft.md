# Draft changelog section of branch core/tracks-acf (batch 62, 2026-12-02; for the release that takes it)

## core-v0.13 or later (proposed): spread of capped clouds by the cloud shape; ADM mass on spheres; finder grid warning

Source: branch `core/tracks-acf` on release core-v0.12. With the two options absent every
output has the bytes of core-v0.12 (regression run core-20261202-121135-156e029 on the final build, 75 of 75 items identical with release core-v0.12 (before the rewording of the warning: core-20261202-112132-473b42e, the same)); one line of the log is new.

Options (each read only if present):
- `<particles> deposit_cap_spread = uniform | shape` (absent: uniform). `shape`: a cloud
  whose lattice is coarser than the leaf cells gives each leaf cell the integral of its
  shape (B-spline of degree nb - 2 of the cap's cell size) over it; sums per lattice cell
  unchanged, fewer leaf cells visited. Meant for `deposit_shape = pcs`; with `cic` it puts
  sheets of order one at the cube faces when there are one or two particles per cap cell
  (a note is printed). Stops with `deposit_fine_shape = true` and on several MPI ranks.
  `interfaces/deposit.md` section 8.
- `<z4c> adm_mass_nrad, adm_mass_radius_<k>, adm_mass_dt, adm_mass_ntheta,
  adm_mass_nstencil, adm_mass_center_x1..3`: surface integrals M_adm and M_psi and the rest
  mass of the particles outside, per coordinate sphere, in the new file
  `<basename>.adm_mass.txt`; a continued run appends. `interfaces/diagnostics.md` section 12.

Change without an option (log only): one line `### WARNING fastflow: the angular grid of
the horizon finder is not the deck's ...` at start-up when `ntheta` or `lmax` is not set in
the deck and the grid is below 17 and 16 (decision 0059 item 1). `interfaces/finder_stop.md`
section 9.

New files: `athenak/src/z4c/z4c_adm_mass.cpp`; decks `problems/tests/deposit_cap_spread.athinput`,
`problems/tests/adm_mass_puncture.athinput`. Lines of shared files: `particles/particles.hpp`
(one field), `particles/nrpic.cpp` (option read; `NrpicShapeCdf`; in the deposit kernel one
flag, one array, one branch), `particles/nrpic_mpi.cpp` (one stop), `z4c/fastflow.cpp`
(constructor), `z4c/z4c.hpp` (one block of members), `z4c/z4c.cpp`, `z4c/z4c_tasks.cpp`,
`driver/driver.cpp` (one call each), `CMakeLists.txt` (one line).

Not done: see the three interface sections; the card check (queue entry q0163) has not run.
