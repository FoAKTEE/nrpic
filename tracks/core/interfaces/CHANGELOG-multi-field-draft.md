# Draft of the changelog section of branch `core/multi-field` (batch 49)

For core's lead and the release clerk: to be merged into `tracks/core/CHANGELOG.md` when
the branch is merged (after `core/noise-tensor`, on which it is built). Interface:
`tracks/core/interfaces/multi_field.md`; journal: `tracks/core/JOURNAL-multi-field.md`.

## core-v0.12 (proposed): several scalar fields with their stochastic sources; lean dump

New capability, off when absent: n = 2 to 4 minimally coupled scalar fields with a
common potential, their stochastic sources of `<scalar_field> noise = mukhanov_sasaki`
(one n x n mode matrix per shell, one draw per wave vector and quantum mode) and the
initial slice of `<problem> id = stochastic` for n fields; the tensor sources run beside
them. Uniform periodic mesh, one rank, cards and processors. Decision 0058 items F7 and
F12 (first part), decision 0061 item 4.

Options (all under `<scalar_field>` unless a block is named; each read only with
`nfields > 1`, `dump_vars` only if present):

| Option | Default | Effect |
|---|---|---|
| `nfields` | absent = 1 | number of fields (1 to 4); 1 or absent: the code path and the bytes of the release |
| `potential_<I>`, `mass_<I>`, `lambda_<I>`, `v0_<I>`, `mu_<I>`, `vev_<I>`, `v_offset_<I>`, `table_file_<I>` | defaults of field 1 | potential V_I of field I >= 2 (any existing kind) |
| `v_int`, `v_int_g<I><J>` | `none`, 0 | interaction: `bilinear` sum g_IJ phi_I phi_J, `biquadratic` sum (g_IJ/2) phi_I^2 phi_J^2 |
| `noise_mode_scale_<alpha>` | 1 | factor on the mode functions of quantum mode alpha |
| `<problem> phi0_<I>`, `pi0_<I>`, `amp_<I>`, `omega_<I>` | 0, 0, 0, sqrt(k^2 + V_II) | homogeneous values and the wave of field I >= 2 |
| `dump_vars` | absent | lean dump: exactly the named variables, in that order (one or several fields) |

Changes without an option: none. With `nfields` and `dump_vars` absent every output has
the bytes of the tensor candidate (75 items of `analysis/release/regress_v04.py`, the
thirteen scalar decks; run ids in the interface text, section 7).

Formats with `nfields > 1`: the mode file has the rows `n2 I alpha Re_u Im_u Re_du
Im_du`; the record `.modes` has rows per shell, field and quantum mode; dumps are
NRSFDMP2 with `phi2, Pi2, ...` and n + 6 stochastic fields; `.sf.hst` has six more columns
per further field; `<rst>.sf` has 2n field components and a longer lockstep block.

Random numbers: `utils/rng_mesh.hpp` gains `StochasticFieldDof(row)` (twin
`python/nrpic/rng.py: stochastic_field_dof`): quantum mode 1 on degree of freedom 0,
quantum mode alpha >= 2 on 1 + alpha (3, 4, 5). Proposal for `coord/INTERFACES/rng.md`
section 6.2: new row "3, 4, 5: a_n^alpha of quantum modes 2, 3, 4 of `nfields > 1`".

Python: `python/nrpic/sf_multi.py` (potential of n fields, background, mode matrices from
Bunch-Davies data or from start values, exact de Sitter functions, mode file, reader of
the record, amplitudes, lattice response of a realisation).

Example decks: `problems/scalar/mf_desitter.athinput`, `mf_spectator.athinput`,
`mf_double_quadratic.athinput`, `mf_wave.athinput`, and for three and four fields
`mf_desitter3.athinput`, `mf_desitter4.athinput`, `mf_triple_quadratic.athinput`, with
their mode files.

Not done (state plainly): the initial slice and the sources at `noise_level = 2` (local
coefficients) and `noise_mode_eq = mesh` for several fields; `noise_background_eq =
evolved`; refined meshes; several MPI ranks; a curved field-space metric; mesh outputs
(`<output> variable = sf`) of fields 2..n; more than four fields (`kSfMaxFields`); a run
of four rolling fields (three are tested; four with V_IJ only); an MPI build; E's
tests M4 (turn after the last crossing, E's deck) and M8 as E wrote them; the window in
the form 1/(1 + exp(-2x)) (it changes the bytes of the release).

Lines touched in shared files (for the merge with other scalar-field work):
`scalar_field.hpp` (include `<cstdio>`; block "Several fields" with `kSfMaxFields`,
`SfVintKind`, `SfMultiPotential`, `SfTableRows`, `SfMultiPotentialEval` before `struct
SfOptions`; member `dump_vars` at the end of `SfDiagOptions`; member block "several
fields" before "initial slice"); `scalar_field.cpp` (constructor: `MultiInit(pin)` after
the `MeshModeRequested` line; `CalcRHS_`: four lines after `NoiseStage`;
`AssembleSources`: four lines at its top); `scalar_field_noise.cpp` (`NoiseInit`: four
lines after `nopt.on = true`, one after `nfld = ...`, `ndof`, one after the `deep_copy`
of `fld_dof`, four at the lockstep size; `NoiseSetup`: the branch `if (nfields > 1)`
before `else if (nopt.model == kNoiseMS)`; `NoiseDrawAlpha`: the stream; `NoiseBackground`,
`NoiseModeRHS`, `NoiseSynthesize`, `Kick`, `NoiseWriteState`: a branch of two to five
lines each); `scalar_field_slice.cpp` (`InitialSlice`: seven lines before `NoiseSetup`);
`scalar_field_io.cpp` (`WriteHistory`: the line end of header and record written
separately, two calls of `MultiHistoryColumns`); `scalar_field_diag.cpp` (`DiagInit`:
`dump_vars`; `DumpIsExtended`; `WriteDumpExtended`: the flags `f_con, f_met, f_mag`, the
fields 2..n after `alpha`, the selection, `use_src`); `pgen/nrpic/scalar_field_tests.cpp`
(one line before the Z4c variables); `utils/rng_mesh.hpp` (`StochasticFieldDof`);
`CMakeLists.txt` (one source file). New file: `scalar_field/scalar_field_multi.cpp`.
