## core-v0.12 (release, 2026-12-02): branch core/multi-field (merged into core/nrpic at MERGE7)

Record: `tracks/core/RELEASE-v0.12.md` (first line: source commit 1bf92df8, REGRESSION PASS,
CARD CHECK PASS). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/`. Interface documents for
`coord/INTERFACES/`: new `tracks/core/interfaces/multi_field.md`; changed
`tracks/core/interfaces/rng.md` section 6.2 (dof 3, 4, 5 of stream 3 are in use with
`nfields > 1`). Journals: `tracks/core/JOURNAL-multi-field.md` (branch: derivation, entries
1 to 15, the prediction K of the card check in entry 6), `tracks/core/JOURNAL.md` (batch 52:
the clauses rewritten as card-against-processor statements, trial merge, R12, T12, K3P,
M12; batch 55: card check, merge, release). Specification: Track E's
`tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md`; Track E's independent check
`tracks/E-stoch-inf/future/mf_check/CHECK.md` ("blocking for a release: none").

In short: n = 2 to 4 minimally coupled scalar fields with a common potential, evolved with
Z4c and sourcing it, and the stochastic sources of `<scalar_field> noise = mukhanov_sasaki`
for all of them (one n x n complex mode matrix per shell in lockstep with the fields, one
draw per wave vector and quantum mode, kicks of Pi_I, Khat and At_ij), the initial slice of
`<problem> id = stochastic` for n fields; the tensor sources of core-v0.11 run beside them.
A lean dump (`dump_vars`) for one or several fields. Uniform periodic mesh, one rank, cards
and processors. Off when absent. Decision 0058 items F7 and F12 (first part), decision 0061
item 4.

Options (all under `<scalar_field>` unless a block is named; field I >= 2 has the keys of
field 1 with the suffix `_<I>`; each read only with `nfields > 1`, `dump_vars` only if
present; details `multi_field.md` section 2):

| Option | When absent | What it does |
|---|---|---|
| `nfields` | 1 | number of fields, 1 to 4; 1 or absent: the code path and the bytes of core-v0.11 |
| `potential_<I>`, `mass_<I>`, `lambda_<I>`, `v0_<I>`, `mu_<I>`, `vev_<I>`, `v_offset_<I>`, `table_file_<I>` | field 1's defaults | V_I(phi_I) of field I >= 2 (`quadratic`, `quartic`, `plateau`, `inflection`, `table`) |
| `v_int`, `v_int_g<I><J>` | `none`, 0 | interaction: `bilinear` sum_{I<J} g_IJ phi_I phi_J; `biquadratic` sum_{I<J} (g_IJ/2) phi_I^2 phi_J^2 |
| `noise_mode_scale_<alpha>` | 1 | factor on quantum mode alpha (column alpha of the mode matrix); 0 removes what its draws carry |
| `<problem> phi0_<I>`, `pi0_<I>` | 0, 0 | homogeneous values of field I (`id = flrw`, `stochastic`, `wave`) |
| `<problem> amp_<I>`, `omega_<I>` | 0, sqrt(k^2 + V_II) | `id = wave`: plane wave of field I with the wave vector of field 1 |
| `dump_vars` | absent | lean dump: exactly the named variables in that order, layout NRSFDMP2 (one or several fields) |

A run stops with a message for: `nfields` outside 1 to 4; a refined mesh; a non-periodic
face; `noise = power`; `noise_mode_eq = mesh` or `noise_level = 2`; `noise_background_eq =
evolved`; `<problem> id = plane`; `slice_delta_pi = printed`; a missing row of the mode file;
several MPI ranks (the single field's stop).

Nothing changes without an option: with `nfields` and `dump_vars` absent every output has the
bytes of core-v0.11 (75 items of `analysis/release/regress_v04.py`, R12 run
core-20261201-211748-585fb5d with the trial-merge build; the scalar-field decks of
`analysis/noise_tensor/t_regress.py`, T12 run core-20261201-212314-caf3ac2, 180 files).

Formats with `nfields > 1`: the mode file has rows `n2 I alpha Re_u Im_u Re_du Im_du`; the
record `.modes` has rows per shell, field and quantum mode; dumps are NRSFDMP2 with `phi2,
Pi2, ...` and n + 6 stochastic fields; `.sf.hst` has six more columns per further field;
`<rst>.sf` has 2n field components and a longer lockstep block (a file written with another
`nfields` is refused).

Random numbers: `utils/rng_mesh.hpp` gains `StochasticFieldDof(row)` (twin
`python/nrpic/rng.py: stochastic_field_dof`): quantum mode 1 on degree of freedom 0, quantum
mode alpha >= 2 on 1 + alpha (dof 3, 4, 5 of stream 3); dof 1 and 2 stay the tensor
polarisations, so tensor and several-field draws never share a dof.

Python: `python/nrpic/sf_multi.py` (potential of n fields, background, mode matrices from
Bunch-Davies data or start values, exact de Sitter functions, mode file, reader of the
record, amplitudes, lattice response of a realisation). Example decks
(`problems/scalar/`): `mf_desitter`, `mf_spectator`, `mf_double_quadratic`, `mf_wave`,
`mf_desitter3`, `mf_desitter4`, `mf_triple_quadratic` (`.athinput`) with their mode files.

Card check (q0145, run core-20261202-042915-2bbc068, Slurm job 6045): PASS. CARDLINE

Not done in this release (say so wherever it is used):
- **Local coefficients and the evolved background for several fields**: `noise_level = 2`,
  `noise_mode_eq = mesh` and `noise_background_eq = evolved` stop with a message.
- **Refined meshes and several MPI ranks**: stop with a message (the stop on ranks is not
  exercised by a run: several fields were not run on an MPI build).
- **A curved field-space metric**; more kinds of V_int.
- **More than four fields** (`kSfMaxFields = 4`); four fields are tested with V_IJ only (T15),
  three rolling fields coupled through gravity (T16), not four.
- Mesh outputs (`<output> variable = sf`) of fields 2..n; Track E's decks M4 and M8 as E
  wrote them (E's to run; T13 and card cases K3, K4 are the same kind on core's deck); the
  window as 1/(1 + exp(-2x)) (it changes the bytes of the release).
- Scheme statements of the card prediction's earlier wording (K3: |n| <= 6 at most 2e-5 at
  64^3 and t = 4.5; K4: the ratio 64^3/128^3 and every shell at 128^3; K5: the fall of the
  odd parts with the mesh) have no processor run at those meshes and times; the card's
  numbers are recorded in `RELEASE-v0.12.md`, not judged.
