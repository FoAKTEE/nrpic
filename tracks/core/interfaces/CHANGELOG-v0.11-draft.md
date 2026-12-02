# Draft of the changelog section core-v0.11 (branch `core/noise-tensor`, batch 47)

For core's lead and the release clerk: to be merged into `tracks/core/CHANGELOG.md` when
the branch is merged. Interface: `tracks/core/interfaces/noise_tensor.md`; journal:
`tracks/core/JOURNAL-noise-tensor.md`.

## core-v0.11 (proposed): tensor stochastic sources of inflation

New capability, off when absent: the stochastic source of the graviton degrees of
freedom of arXiv:2401.08530 (section "Stochastic gravitons"), which arXiv:2512.14649
names and does not implement, beside the scalar sources of `<scalar_field> noise =
mukhanov_sasaki`; uniform periodic mesh, one rank, cards and processors.

Options (all under `<scalar_field>`, each read only if present):

| Option | Default | Effect |
|---|---|---|
| `noise_tensor` | false | tensor part of the initial slice of `id = stochastic` (gt_ij, At_ij, Gam^i) and the source d_t At_ij += -(1/2) alpha_b T^h_ij in every stage; two polarisations per mode with amplitudes of their own streams |
| `noise_tensor_mode_file` | required | start values h, dh/dtau per shell (`python/nrpic/sf_tensor.py`) |
| `noise_tensor_scale` | 1.0 | factor on the tensor mode functions; 0: no tensor field at all |
| `noise_kick_tensor` | true | the kick alone off |
| `noise_tensor_mode_eq` | `shells` | `lattice`: one mode function per wave vector with the k^2 of the second difference of the mesh |
| `noise_tensor_modes_dump` | true (`shells`), false (`lattice`) | record `.tmodes` at every dump |
| `dump_tensor` | false | T^h_ij in the dumps |

Changes without an option: none. With `noise_tensor` absent every output has the bytes
of `core-v0.10` (75 items of `analysis/release/regress_v04.py`; the scalar-field decks of
`analysis/noise_tensor/t_regress.py`).

New outputs with the option: `<basename>.sf.NNNNN.tmodes`, `<basename>.sf.tens.hst`,
dump variables `Thxx .. Thyz`; the lockstep block of `<rst>.sf` grows by four numbers per
tensor mode function (a restart file written without the option is refused with it).

Random numbers: `utils/rng_mesh.hpp` names the degrees of freedom of the mode-keyed
stream 3 (`kDofScalar = 0`, `kDofTensorPlus = 1`, `kDofTensorCross = 2`; twin
`python/nrpic/rng.py`: `STOCHASTIC_DOF_*`). `coord/INTERFACES/rng.md` section 6.2 row
"1, 2 reserved" becomes "1, 2: beta^+_n, beta^x_n of `noise_tensor`".

Python: `python/nrpic/sf_tensor.py` (tensor mode functions from Bunch-Davies data, mode
file, polarisation tensors and amplitudes of the code, synthesis, transverse-traceless
projection per mode and per shell with the remainder, linear reference).

Example decks: `problems/scalar/sr_stochastic_tensor.athinput`,
`problems/scalar/usr_stochastic_tensor.athinput` with their mode files
`{sr,usr}_stochastic_tensor_modes.txt`.

Not done (state plainly): a tensor mode equation with local coefficients at
`noise_level = 2` (the tensor sector uses uniform coefficients there); refined meshes;
several MPI ranks (the scalar field itself stops there); the power per shell on the mesh
during a run (the record holds the box variances and the linear power of four shells;
per shell: `sf_tensor.tt_power` on dumps); a stochastic integrator of proper order (item
F9 of decision 0058).

Lines touched in shared files (for the merge): `scalar_field.hpp` (struct
`SfTensorOptions` before `SfDiagOptions`; member block before "initial slice");
`scalar_field_noise.cpp` (one line each at the end of NoiseInit, in NoiseSetup before
`noise_ready`, at the end of NoiseModeRHS, in NoiseStage after the scalar synthesis, in
Kick before the early return, at the end of NoiseFieldsOfState, in NoiseWriteState);
`scalar_field_slice.cpp` (two lines before the final message); `scalar_field_io.cpp`
(Startup: one line before `Z4cToADM`, one in the history block); `scalar_field.cpp`
(Diagnostics: one line); `scalar_field_diag.cpp` (DumpIsExtended; the variable list, the
mirror and the switch of WriteDumpExtended); `utils/rng_mesh.hpp` (enum
`StochasticModeDof`); `CMakeLists.txt` (one source file); `python/nrpic/rng.py` (three
constants).
