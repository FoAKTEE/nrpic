# CHANGELOG of core (the NRPIC implementation in this repository's AthenaK)

Releases are git tags, created by the orchestrator (decision 0003; from wave 3 by its
release clerk once `tracks/core/RELEASE-<version>.md` reports a passing byte regression,
decision 0019 item 4). Tags that exist: core-v0.1 = 7daed19 (asymptotically flat),
core-v0.2 = 52c44eb (periodic particles and cosmological gauge; source of main a1c2237),
core-v0.3 = 609a875 (below).

## core-v0.14 (release, 2026-12-04, batch 75): branch core/sf-mpi, the scalar field and its stochastic module on several MPI ranks (merged into core/nrpic at 1dd5d86ce)

Released by the release session of batch 75 (`RELEASE-v0.14.md`; decisions 0086 item 1, 0087 items 3 and 8(a)).
Source item S1 of `coord/PLAN-cluster-stochastic-inflation.md`. Source tree: athenak/src 69166a4d (that of
core/sf-mpi 3f320f0e); executables `scratch/core/exe/core_nrpic_v14/` (READY, COMMIT, SHA256SUMS; their texts are
also tracked under `tracks/core/analysis/release_v14/`, decision 0087 item 1). Interface text
`interfaces/sf_mpi.md`; journal `JOURNAL-sf-mpi.md`. On ONE rank with every option below absent the release writes
the bytes of core-v0.13: 75 of 75 regression items (run core-20261204-115541-61a0cc9) and 180 of 180 of the scalar-field
files (run core-20261204-120457-48946e9).

### Changes WITHOUT an option (read first)

1. **On several MPI ranks a deck with `<scalar_field>` now runs instead of stopping at start-up.** Before this
   release the whole block stopped on more than one rank. Now the field, its coupling to Z4c, `<problem> id =
   stochastic`, `noise = power`, `noise = mukhanov_sasaki` at `noise_level` 0 and 1 (both `noise_background_eq`),
   `noise_tensor`, `noise_draws`, `nfields = 2..4`, every dump layout and restart run on any number of ranks with
   at least one MeshBlock per rank, and on several ranks every sum over the mesh is formed in the fixed nested
   order of `box_sums = ordered` (below) without a line in the deck. Output: one file per kind, formats unchanged,
   written by rank 0; a restart file written on N ranks is continued on M ranks and by the serial build, and a
   restart file of core-v0.13 is continued on several ranks. The options `noise_tensor` and `noise_draws` lose
   their own stops on several ranks.
2. A deck run on ONE rank is unchanged (bytes of core-v0.13), and so is every run without `<scalar_field>`.

### Option (read only if present; on a fresh start the line must be in the deck)

- `<scalar_field> box_sums = legacy | ordered`. `legacy`: the reductions of core-v0.13 (default on one rank;
  refused on several ranks). `ordered`: every sum over the mesh (the box means alpha_b, and at noise level 1
  phi_b, Pi_b, K, chi; the means of several fields; every history column) in a fixed nested order: cells of a
  row, rows of a plane, planes of a MeshBlock as loops inside kernels, then the MeshBlocks in their global order
  after a gather. It is the default and only value on several ranks; on one rank it makes the run the byte
  reference of the same deck on several ranks (2, 4, 8 ranks write every file of one rank). `ordered` against
  `legacy` differ at rounding wherever a box mean enters (the lapse of geodesic slicing is not exactly 1 after
  the first steps): fields after 50 steps 1.2e-7 to 3.7e-7 of their rms, within the two yardsticks of decision
  0083 item 5 (D/Y at most 1.04); the box means of a `legacy` run carry a common relative offset of the volume
  sum, 6.4e-13 at 32^3 (`interfaces/sf_mpi.md` section 6.1).

### Stops (start-up message)

On several ranks: `noise_kick_consistent` (every member), `noise_mode_eq = mesh`, `noise_level = 2`, refined
meshes with `<scalar_field>`, `box_sums = legacy`. With `box_sums = ordered` on one rank: the first three.

### Formats

None changed. Dumps (`NRSFDMP1`, `NRSFDMP2`, lean) and `<rst>.sf` (`NRSFRST1`) of N ranks have the layout and the
bytes of one rank (header nmb = MeshBlocks of the whole mesh, blocks in global order). `guard.txt` of the
`<z4c_guard>` holds the counts of rank 0.

### Card check: held as written

q0176 (run core-20261204-013510-aa2eb3b, job 6177; judged by `analysis/sf_mpi/card_judge.py`, run
core-20261204-114835-c4949e4), three decks at 32 cells, each on one rank and on two MPI ranks SHARING one card:
K1 two ranks write every file of one rank byte for byte (3 of 3); K2 card against the processor twin within ten
times the larger of the two yardsticks prepared before the card ran (step changed by 1e-12; build without
contraction), every field part and every history column, as written (largest D/Y 1.11 in the fields, 1.75 in the
history columns; the slice of SR1 and US0 equal to the processor's bit for bit); K3 every run status 0. No
standing rule was needed.

### What the card check did and did not cover

Covered: the MPI card build, one and two ranks on ONE card (ranks share the device; device buffers of the ghost
exchange between two ranks of one card), noise levels 0 and 1, the tensor sector and two draws. NOT covered:
several CARDS (one rank per card; the partition here gives one card per job), more than two ranks on a card,
more than one node, 64 cells and above on cards, the card build without MPI (`athena_gpu`, run in no test of this
release on the scalar field on several ranks; it has one rank only).

### Not done

The consistent kicks (`noise_kick_consistent`) on several ranks (a distributed Fourier transform); the mesh mode
equation and noise level 2 on several ranks; refined meshes with `<scalar_field>` on several ranks; more than 8
ranks (the 8-rank runs ran on 4 to 6 cores, no timing); several cards; several nodes (the lockstep check for mixed
processors has never fired); on several ranks run by nobody: `potential = table`, three and four fields,
`noise_tensor_mode_eq = lattice`, `noise_draws = equal`, the lean dump `dump_vars`, `dump_magnitudes`, layout
`NRSFDMP1`, the guard's record, a restart on the signal; the memory of a dump on a rank other than 0 at 512^3.
The Oppenheimer-Snyder run with the mass record (q0173, core-v0.13) is read in batch 75 (`JOURNAL.md`): the record
agrees with the processor at t = 0 to 2e-14 and m_out = 0, but on coordinate spheres at r <= 100 in this gauge
neither surface integral reads the mass to 1e-3 for long (prediction OS-M (b), (c) refuted).

## core-v0.13 (release, 2026-12-02, batch 73): branches core/tracks-acf, core/defects, core/kick-order2, core/kick-family, core/noise-draws (through core/union-v13) and core/tt2-ensemble (merged into core/nrpic at 7644b0ed3)

Released by decision 0083 items 2 to 4 (`RELEASE-v0.13.md`). Source tree: core/noise-draws 9dfa9eadd,
athenak/src tree 08f070fa; executables `scratch/core/exe/core_nrpic_v13/` (READY, COMMIT, SHA256SUMS). With every
option below absent the release writes the bytes of core-v0.12 on the 75 regression items (runs
core-20261202-203127-5ed136f, core-20261202-213914-6f3f4cc) and on the 180 files of the scalar-field decks
(core-20261203-032038-4260563), except the changes without an option below.

### Changes WITHOUT an option (read first)

1. **The repair of `potential = table`: every run with `potential = table` (or `potential_<I> = table`) changes
   its bytes.** The cubic Hermite polynomial of the table and its derivatives are evaluated in differences of
   node values, so a flat table has a slope of exactly zero whatever the compiler contracts (step residual of
   the momentum 1.5e-22 against 1.1e-10 on core-v0.12; decision 0076 item 1). Measured size: table runs move by
   1e-14 to 7e-12 of the background momentum (run core-20261202-164054-2a7f21b); the quartic table wave deck by
   3e-14 over 320 cycles. Closed-form potentials and runs without a scalar field: bytes of core-v0.12. Track E's
   table decks need no `v_offset` workaround from this release on (the workaround still gives the same physics).
   (core/defects; `interfaces/table_potential.md`.)
2. **A run whose lockstep data of the stochastic sources (the host-side background) are not finite stops at the
   end of that cycle with status 3** (guard report with the reason and the entry); before, it went on, stopped a
   cycle later through the fields, or faulted (table). An argument that is not a number no longer indexes the
   table. Off with `<z4c_guard> stop_nonfinite = false`. (core/defects.)
3. **`<particles> deposit_cap_spread = shape` with `deposit_shape = cic` stops at start-up** (status 1, one line
   naming pcs and tsc; decision 0073 item 2(a)). (core/defects on core/tracks-acf.)
4. Log only: one line `### WARNING fastflow: the angular grid of the horizon finder is not the deck's ...` at
   start-up when `ntheta` or `lmax` is not set and the grid is below 17 and 16 (decision 0059 item 1;
   `interfaces/finder_stop.md` section 9). (core/tracks-acf.)

### Options (each read only if present; on a fresh start the key must be in the deck)

- `<scalar_field> noise_kick_consistent = true | k | pi | time` (released values, decision 0075 item 1(c));
  `flow` is a documented scouting value. `false` or absent: off. A second-order correction after the
  first-order kicks that cancels the sources the kicks leave in the constraints: f on Pi, cK on Khat, a
  longitudinal At_ij from a Fourier solve; members differ in f alone (`true`, `k`: f = 0; `pi`: all into the
  field momentum; `flow`: along the cell's Friedmann flow; `time`: the first-order kick of Pi at the cell's own
  e-folds). Which member: `interfaces/kick_second_order.md` section 8.8 (three choices; quote the bracket with
  its sentence). `noise_kick_consistent_report = N`. Stops: several MPI ranks, refined or non-periodic mesh,
  MeshBlocks in more than one pack, `nfields > 1`, `noise_level = 2`, a cell number with a prime factor above
  7; `time` with `noise_level` other than 0; a correction that is not finite. (core/kick-order2,
  core/kick-family.)
- `<scalar_field> noise_draws = pair | independent` (absent: pair, bytes unchanged; `equal` a control, not for
  production). One draw per pair of opposite wave vectors is paper B's printed prescription and stays the
  default (decision 0079 item 2); `independent`: two draws per pair (second draw on dof d + 256 of stream 3: 256
  scalar, 257, 258 tensor, 259 to 261 further quantum modes), same power and one-point statistics, box mean of
  the momentum density of zero mean. `con_signed = true` adds the signed box mean of M (columns 22 to 24 of
  `.sf.con.hst`). Stops: `noise = power`, several ranks, refined mesh, `noise_mode_eq = mesh` / `noise_level =
  2`. (core/noise-draws; `interfaces/noise_draws.md`, `interfaces/rng_6.2_noise_draws.md`.)
- `<particles> deposit_cap_spread = uniform | shape` (absent: uniform). `shape`: a capped cloud gives each finer
  leaf cell the integral of its shape over it; for the cubic (pcs) and quadratic (tsc) clouds; the linear cloud
  (cic) is refused (change 3). Stops with `deposit_fine_shape = true` and on several MPI ranks.
  (core/tracks-acf; `interfaces/deposit.md` section 8.)
- `<z4c> adm_mass_nrad, adm_mass_radius_<k>, adm_mass_dt, adm_mass_ntheta, adm_mass_nstencil,
  adm_mass_center_x1..3`: surface integrals M_adm and M_psi and the rest mass outside, per coordinate sphere, in
  `<basename>.adm_mass.txt` (a continued run appends). For a puncture at finite r the surface integral is
  M (1 + M/2r)^3; read M_psi. (core/tracks-acf; `interfaces/diagnostics.md` section 12.)

### Python

- `nrpic.sf_tt2_mean` (new): the ensemble mean of the second-order transverse-traceless power as a sum over pairs
  of modes (decision 0078 item 1); unit checks 56 of 56 (core-20261203-030824-e30b069). A second agent checks it
  before a note quotes it.
- `nrpic.sf_tt2` (new in this release; branch core/tt-second-order, merged into core/nrpic in batch 64): the
  second-order transverse-traceless field of a stochastic-inflation run read from its dumps
  (`interfaces/tt_second_order.md`); with core/tt2-ensemble a docstring of `poisson_terms` (which form defines the
  Poisson-gauge field; the lattice uncertainty); 30 of 30 (core-20261203-030814-ab5ad9f). The stencil leak of the second-order conformal factor is
  not inside the reference (decision 0075 item 3; NEXT_SOURCE).
- `nrpic.sf_kick2` (new): the reference of the consistent kick; `nrpic.scalar_field` `read_potential_table`,
  `table_eval` (the twin of the table); `nrpic.rng` second draw.

### Formats

`<basename>.adm_mass.txt` (new); `.sf.con.hst` columns 22 to 24 with `con_signed = true`; restart files unchanged
in layout by every option above.

### Card checks: failed as written, restated by decision 0083

Each of the five card checks failed at least one clause as written (q0156 K3, K4; q0163 K1; q0167 K3, K4; q0168
K1; q0171 K2; numbers in `RELEASE-v0.13.md` section 1). Decision 0083 restated them: q0163 K1 and q0168 K1 against
two processor realisations (item 2; run core-20261203-031118-69b2ad0); the other fifteen failed parts against a
processor build of the same source with floating-point contraction switched off, held if the card's difference is
at most ten times that build's difference (item 3; runs core-20261203-035226-e541001, core-20261203-041639-d8181bb):
all hold, D/Y from 0.05 to 4.9. The quantities are constraint residuals near their rounding floor, a sum of 40000
particle masses and a column at 1.6e-15; card and processor differ there by the rounding of the same arithmetic.

### Not done

Noise level 2 and the mesh mode equation with two draws; the second-order scalar sector per pair; the leak term
inside `sf_tt2`; the conservative source filter at level faces; the guard test of the scalar field's own
variables; several MPI ranks for every new option; a new card check of the merged tree (the card executable is
the scouting card build of core/noise-draws, same athenak/src tree); the Oppenheimer-Snyder run with the mass
record was entered at release (q0173) and is not yet read.

## core-v0.12 (release, 2026-12-02): branch core/multi-field (merged into core/nrpic at b1947f42)

Record: `tracks/core/RELEASE-v0.12.md` (first line: source commit 1bf92df8, REGRESSION PASS,
CARD CHECK PASS with clause K3c failed as written and restated under decision 0068 item 3). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v12/`. Interface documents for
`coord/INTERFACES/`: new `tracks/core/interfaces/multi_field.md`; changed
`tracks/core/interfaces/rng.md` section 6.2 (dof 3, 4, 5 of stream 3 are in use with
`nfields > 1`) and `tracks/core/interfaces/noise_tensor.md` section 5 (a sentence for readers:
eps2 of the `.tmodes` header is -d ln eps1/dN; no change of the code). Journals: `tracks/core/JOURNAL-multi-field.md` (branch: derivation, entries
1 to 15, the prediction K of the card check in entry 6), `tracks/core/JOURNAL.md` (batch 52:
the clauses rewritten as card-against-processor statements, trial merge, R12, T12, K3P,
M12; batch 55: card check, K3P2, B12, Q12, MP12; batch 57: the rounding test K3R of
decision 0067; batch 58: the second realisation K3R2 of decision 0068, merge, R12m, KRm,
Q12m, B12m, release). Specification: Track E's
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
present; on a fresh start every new key must be in the deck, the command line refuses an
unknown name there; details `multi_field.md` section 2):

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
core-20261201-211748-585fb5d with the trial-merge build and R12m core-20261202-071342-dd86d31 from the merge
commit; the scalar-field decks of `analysis/noise_tensor/t_regress.py`, T12 run
core-20261201-212314-caf3ac2, 180 files).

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

Card check (q0145, run core-20261202-042915-2bbc068, Slurm job 6045): PASS with one clause
failed as written. K1c, K1r, K2, K4c and the fields of K3c held. The per-shell Q error of K3c,
card against processor at t = 1.5217, reached 2.66e-4 (Q_1) and 6.84e-5 (Q_2) against the
bound 1e-6 (116 and 88 of 214 shells over it, from |n| = 9.5 and 10.8): failed as written. It
also failed under the first rule of decision 0067 (run K3R core-20261202-061856-69947f5, step
x (1 + 1e-12): the processor pair below a third of card minus processor at 27 and 16 shells),
a rule decision 0068 item 2 found ill-posed. Restated on 2026-12-02 by decision 0068 item 3
as four criteria against two processor rounding realisations (K3R and K3R2,
run core-20261202-064958-2a716ac, step x (1 - 1e-12)), all of which hold for both fields
(judged by core-20261202-071225-1ac5d04): (i) median |dC| over median |dR'| 0.70 and 0.74 (at most 3); (ii) max |dC| 2.66e-4 and 6.84e-5 against 3 x 2.11e-3 and 3 x 1.19e-4; (iii) per mode at most 4.6e-9 and 1.1e-9 of the rms (bound 1e-8); (iv) at |n| <= 6 at most 5.7e-9 and 4.1e-9 (bound 1e-7). The card build differs
from the processor build at the top shells by what the processor build differs from itself
when its step changes by one part in 1e12.

Run scripts: `scripts/submit_chain.sh` gains the retention of restart files `KEEP_RST` (n >= 2:
after each segment that ended normally keep the newest n restart files of `rst/` and those
named in `KEEP_RST_LIST`, remove the others with their `.prt`, `.prt.nwt`, `.sf`, `.amr`
companions; absent: every file kept, the script behaves as before) (decision 0067 item 3(a),
accepted by decision 0068 item 4; commits 3b8c07ce and 1d8d8e41, usage text at the top of the
script; tests `scripts/tests/test_keep_rst.py` 29 of 29 and `test_submit_chain.py` 70 of 70,
runs core-20261202-064455-e9bd4bf and, on the merged tree, core-20261202-071345-8b0dc5e).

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

## core-v0.11 (release, 2026-12-01): branch core/noise-tensor (merged into core/nrpic at 794cf797)

Record: `tracks/core/RELEASE-v0.11.md` (first line: source commit 01202bb7, REGRESSION PASS,
CARD CHECK PASS). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/`. Interface documents for
`coord/INTERFACES/`: new `tracks/core/interfaces/noise_tensor.md`; changed
`tracks/core/interfaces/rng.md` section 6.2 (the tensor streams, dof 1 and 2, are in use).
Journals: `tracks/core/JOURNAL-noise-tensor.md` (branch: derivation, entries 1 to 7, the
prediction K of the card check in entry 3), `tracks/core/JOURNAL.md` (batch 48: the
battery's analysis with the corrected criteria; batch 50: card check, merge, release).

In short: the tensor (graviton) stochastic source of arXiv:2401.08530 (section "Stochastic
gravitons"), which arXiv:2512.14649 names and does not implement, beside the scalar sources
of `<scalar_field> noise = mukhanov_sasaki`: a tensor part of the initial slice of `<problem>
id = stochastic` (gt_ij, At_ij, Gamma^i) and one kick on the traceless extrinsic curvature,
d_t At_ij += -(1/2) alpha_b T^h_ij, in every stage; two polarisations per mode with
amplitudes of their own streams. Uniform periodic mesh, one rank, cards and processors.
Off when absent.

Options (all under `<scalar_field>`, each read only if present; details `noise_tensor.md`
section 2):

| Option | When absent | What it does |
|---|---|---|
| `noise_tensor` | false | the tensor sector: tensor part of the initial slice and the source of At_ij |
| `noise_tensor_mode_file` | required with the option | start values h, dh/dtau per shell (`python/nrpic/sf_tensor.py`) |
| `noise_tensor_scale` | 1.0 | factor on the tensor mode functions; 0 gives no tensor field at all (the scalar outputs of the run without the option, byte for byte) |
| `noise_kick_tensor` | true | false: the kick alone off; the tensor part of the initial slice stays and the mode functions are still integrated for the record. This is the way to a tensor initial slice without later kicks, the set-up of lattice work that puts all tensor modes into the initial data (Track E's comparison, decision 0060 item 6) |
| `noise_tensor_mode_eq` | `shells` | `lattice`: one mode function per wave vector with the k^2 of the mesh's second difference (removes the dispersion of the top shells) |
| `noise_tensor_modes_dump` | true with `shells`, false with `lattice` | the record `.tmodes` at every dump |
| `dump_tensor` | false | T^h_ij in the dumps |

Nothing changes without an option: with `noise_tensor` absent every output has the bytes of
core-v0.10 (75 items of `analysis/release/regress_v04.py`, runs core-20261201-134705-01202bb
on the branch and R11 of the merged build in `RELEASE-v0.11.md`; the scalar-field decks of
`analysis/noise_tensor/t_regress.py`).

New outputs with the option: `<basename>.sf.NNNNN.tmodes`, `<basename>.sf.tens.hst`, dump
variables `Thxx .. Thyz` (with `dump_tensor`); the lockstep block of `<rst>.sf` grows by four
numbers per tensor mode function (a restart file written without the option is refused with
it).

Random numbers: `utils/rng_mesh.hpp` names the degrees of freedom of the mode-keyed stream 3
(`kDofScalar = 0`, `kDofTensorPlus = 1`, `kDofTensorCross = 2`; twin `python/nrpic/rng.py`:
`STOCHASTIC_DOF_*`); dof 1 and 2, reserved since core-v0.4, are now in use (step word 0, draw
0, entity `ModeEntity(n)`).

Python: `python/nrpic/sf_tensor.py` (tensor mode functions from Bunch-Davies data, the mode
file, the polarisation tensors and amplitudes of the code, synthesis, transverse-traceless
projection per mode and per shell with the remainder, linear reference). Example decks:
`problems/scalar/{sr,usr}_stochastic_tensor.athinput` with their mode files.

Card check (q0136, run core-20261201-173333-701937c): PASS for what the release changes;
three clauses of the prediction failed as written and stay on record (the bound 1e-5 on the
mesh-against-lockstep difference, equal on card and processor; the bound 1e-6 on the
card/processor difference of the constraint records, which lies inside the processor's own
spread under a 1e-12 change of its step; the factor 1.5 on the constraint records against
the scalar-only twin, failed on processors too). The processor battery's criterion G (e at
most 1e-5 with a lapse that is not geodesic) is not held as written: 3.84e-5 (run
core-20261201-164046-e13653b).

Not done in this release (say so wherever it is used, decision 0060 item 2):
- **Local coefficients in the tensor sector at `noise_level = 2`**: the tensor mode
  equation keeps uniform coefficients there (neither paper gives a tensor equation with
  local ones); the tensor sector with `noise_level = 2` was run only to t = 2.
- **Several MPI ranks and refined meshes**: the option stops (the scalar field's own stop
  on ranks; this module's uniform-mesh stop on refined meshes, not exercised by a run).
- **Tensor power per shell during the run**: the record holds the box variances and the
  linear power of four shells; the power per shell is read from dumps
  (`sf_tensor.tt_power`).
- **Options no run of core exercised**: `noise_kick_tensor = false`, `noise_background_eq =
  evolved` with tensors and `nghost` 2 and 3 (Track E's processor check ran them and held:
  run E-20261201-154640-665bb5f); `<problem> slice_window = false` with tensors and
  `noise_level2_background = friedmann` with tensors (no run at all).
- **A stochastic integrator of proper order** (item F9 of decision 0058; closed without a
  source item by decision 0061 item 3).
- The scalar-induced tensor power: one scalar-only run read; its separation from
  discretisation (amplitude and resolution pairs) not done.

## core-v0.10 (release, 2026-11-29): branch core/deposit-restart (merged into core/nrpic at 37eeb029)

Record: `tracks/core/RELEASE-v0.10.md` (first line: source commit 87da91ef, REGRESSION PASS,
CARD CHECK PASS). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/` (`athena_cpu` serial, `athena_gpu`
one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks). Interface document
for `coord/INTERFACES/`: new `tracks/core/interfaces/deposit_restart.md`. Journals:
`tracks/core/JOURNAL-deposit-restart.md` (branch, entries 1 to 4), `tracks/core/JOURNAL.md`
(card check, merge, release; entries of 2026-11-29 from 08:48Z).

In short: two defects corrected without an option (a run with `deposit_adaptive` continued
from a restart file now repeats the uninterrupted run; a particle at which the reconstructed
metric gives no finite Lorentz factor is no longer deposited as NaN but removed and
counted), the guard tests the deposited sources, and two options, read only if present
(`<particles> badmetric_max`, `interp_lapse_bound`). One format change: the block
`NRPDEP01` at the end of `<rst>.prt` (only for runs with `deposit_adaptive` or with such a
removal; readers of core-v0.9 ignore it).

Options (details: `deposit_restart.md` sections 3 and 5):

| Option | Type, when absent | What it does |
|---|---|---|
| `<particles> badmetric_max` | integer; 100 | the guard stops the run with status 3 when more particles than this have been removed for want of a finite Lorentz factor (reason 5); negative: no bound; 0: stop at the first |
| `<particles> interp_lapse_bound` | boolean; false | the lapse at a particle (pusher, lapse excision, removal record) is kept within the eight cell values around it; with `metric = mesh` only. Not a cure for an unresolved collapsing centre: on Track A's RT2a-A it makes the run fail two cycles sooner (run core-20261128-200005-b7e2a18) |

Both are read only if present: a new start needs them in the deck, a continued run takes
them from the command line (core-v0.9).

Which runs change without an option:

| Change | Runs whose output changes | Runs that keep the bytes of core-v0.9 |
|---|---|---|
| 1. restart with the adaptive level cap | runs CONTINUED with `-r` from a restart file written by this release with `<particles> deposit_adaptive = true`: their first deposits are those of the uninterrupted run (before: E_max 22 per cent off at the first row on Track A's S1L, 33 per cent on the small deck); the `.prt` file of every such run grows by 8 bytes per active cell (block `NRPDEP01`; S1L: 2.8 per cent). A file written by an older release has no block and is continued with the old start-up (the defect cannot be repaired afterwards) | runs without `deposit_adaptive` (their continuation was already exact); straight runs with it (same bytes, larger `.prt`) |
| 2. particles without a finite Lorentz factor | runs in which the metric reconstructed at a particle gives a non-finite or imaginary W = sqrt(1 + gamma^ij u_i u_j): the particle is not deposited and is removed (reason 5 in the removal record, counted with the excised particles, a log line and `<basename>.badmetric.txt` per deposit); above `badmetric_max` (100) the run stops with status 3. Before: NaN in E and S_ij of its cloud and a guard stop one cycle later elsewhere (Track A's RT2a-A: now a stop by the bound at cycle 3080, 288 particles at the centre, instead of the fields at 3081) | runs without such a particle |
| 3. the guard tests the deposited sources | runs whose deposited sources are not finite while the fields still are: stop in the same cycle (status 3, reason "non-finite values in the deposited matter sources", the cell named) instead of one cycle later on the fields | every run with finite sources |

Not done in this release:
- **Several MPI ranks**: the block `NRPDEP01` is neither written nor read there; a run with
  `deposit_adaptive` continued on several ranks keeps the defect of change 1. Two
  conditions were added to the deposit across ranks; several ranks were not run with the
  new options (the MPI smoke test of the release, run core-20261129-085809-e7b9aa6, has
  neither).
- **A deck with a known lapse profile**: `interp_lapse_bound` and the undershoot it guards
  against are shown only on Track A's file (the reconstructed lapse 0.086 to 0.0999 at
  55984 particles while the smallest lapse on the mesh was 0.3265), not against an exact
  lapse.
- **The metric's overshoot at the centre**: no bound on the reconstructed gamma_ij (its
  determinant of -20 at the centre of Track A's member is the same overshoot); the removal
  of change 2 stands in for it. A particle whose Lorentz factor is finite but below one is
  still deposited.
- The cause of the stop of Track A's coarse member (a collapsing centre the mesh does not
  resolve) is untouched; the setting that avoids it is `ah_exc_factor = 1.0` before the
  first horizon find (run core-20261128-184550-5ced205).

Card check (q0115): run core-20261129-060923-04b34f2 (job 5818, eight cases in 20 s),
judged by core-20261129-084920-c430b8c (`analysis/deposit_restart/dr_card_check.py`,
`JOURNAL.md` 2026-11-29T08:50Z): K1 to K4 held. On the card the continued run equals the
straight one to 1.6e-14 in E_max and 4.0e-16 in int_E (two straight runs differ by up to
1.1e-15); the particle with u_x = 1e200 is removed at cycle 0; the bound and the guard on
the sources stop at cycle 0; Track A's reproducer removes 55984 at cycle 3074 and 288 of
reason 5 before its stop at 3080, as on processors, and with the bounded lapse none at
3074-3076 and a stop on the fields at 3078.

## core-v0.9 (release, 2026-11-28): branch core/faces-finder (merged into core/nrpic at 8139c969)

Record: `tracks/core/RELEASE-v0.9.md` (first line: source commit ad54460e, REGRESSION PASS,
CARD CHECK PASS). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v09/` (`athena_cpu` serial, `athena_gpu`
one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks). Interface documents
for `coord/INTERFACES/`: new `tracks/core/interfaces/level_faces.md`,
`restart_parameters.md`, `finder_box.md`; changed `finder_stop.md`.

In short: four options of the horizon finder (`<fastflow> start_scan_<n>,
start_scan_rmin_<n>, start_scan_rmax_<n>, trapped_tol_<n>`, all off when absent, read at
every start), two reasons (7, 8) and three optional columns (16 to 18) of its status
file, and three changes without an option (below, with the runs they change). No file
format changes; restart files are written as by core-v0.8 (a parameter added on restart
adds a line to the stored input).

Options (details: "Options" below and `finder_box.md` section 3):

| Option | Type, when absent | What it does |
|---|---|---|
| `<fastflow> start_scan_<n>` | integer 0 or >= 2; off | start radius from N round spheres (outermost with a negative expansion integral); none trapped: no flow, reason 8 |
| `<fastflow> start_scan_rmax_<n>` | real; `initial_radius_<n>` | largest radius of the scan |
| `<fastflow> start_scan_rmin_<n>` | real; rmax/32 | smallest radius of the scan |
| `<fastflow> trapped_tol_<n>` | real >= 0; off | accept only a surface with smallest radius > 0 and rms(H) times area mass below the value; reason 7 at the cap |

For every deck that uses the finder, in every release (decision 0049 item 3): without
`<problem> puncture_setup = true` the finder searches only if the deck names
`<fastflow> start_time_<n>` and `stop_time_<n>` (the defaults, the largest double and
-1, never search; `finder_box.md` section 0). The defaults are not changed.

Which runs change without an option:

| Change | Runs whose output changes | Runs that keep the bytes of core-v0.8 |
|---|---|---|
| 1. linear cloud with `deposit_fine_shape` | refined mesh, `deposit_shape = cic`, `deposit_fine_shape = true`, clouds not on the lattice of a level cap: the fine cells beside them (the dipole of -+1/8 is gone) | uniform meshes; quadratic and cubic clouds; clouds on the cap lattice |
| 2. compensation across level faces | every run on a refined mesh with `deposit_comp_c > 0`, from its first deposit (coarse cells at level faces, cells near level edges; with the plain pass every cell at rounding level). Track A's nested meshes with the cubic cloud and compensation are of this kind | uniform meshes (also with compensation); refined meshes without `deposit_comp_c`; the source filter `nfilter` is not touched |
| 3. parameters added on restart | runs continued with `-r` and a `block/name=value` (or `-i` file) that the stored input does not hold: they now start (log line per addition) instead of ending with a fatal error | every fresh start (an unknown name is still fatal); every continued run without additions |

Not done in this release (each stated in the interface texts):
- **Level faces between ranks**: on several MPI ranks a face between a coarse block and
  a fine block that sit on different ranks is not corrected by change 2; that face keeps
  the two fluxes and is not conservative. Not tested on several ranks at all.
- **The cost of the compensated deposit**: two more ghost exchanges of the ten source
  components per deposit on a refined mesh with compensation, and for the plain pass
  three directional passes in place of one product. On processors, in a test that
  evolves no metric (indicative, run core-20261127-234843-fa6c2e9): cubic cloud with c2
  11.9 s before and 12.1 s now; linear cloud with the plain pass 5.3 s and 10.7 s. Not
  timed on a card; the share in a run with the spacetime solver is not measured.
- The ripple of the deposit at a level face for a lattice of particles (0.19 to 0.34 of
  the density in the cells at the face) is not removed; conservation is.
- The weighted flow is not tested on punctures; `start_scan` is not applied to a
  horizon tied to a puncture; parameters added on restart are tested on a single
  continued run (processors and card), not inside a chain.
- **The false acceptance of Track A's chain** (P0L6 at t = 118.12, mass 562, smallest
  radius -3.59) is not retested: no restart file lies between t = 110 and 120. The same
  class of event is reproduced and refused on two other files (`finder_box.md` section 4).

Card check (q0094): run core-20261128-052151-e5a2d55 (job 5601, eight cases, 0.0067
card-hours), judged by core-20261128-072820-d5fa2ca (`analysis/faces_finder/card_check.py`,
`JOURNAL.md` after entry 2026-11-28T07:27Z): K1 to K4 held. The planar deposit lines equal
the processors to 2.0e-15, the three compensated cases on three levels conserve to
9.9e-16 at each of 12 records, the six S1L finder members are found with masses equal to
1e-15, and a continued run takes `fastflow/diagnostics=true` from the command line. The
first attempt q0086 (job 5544) was preempted after 5 s.

The branch's own entries follow (written by its session for the maintainer's merge).

### Entries of the branch core/faces-finder

Source commit
ad54460e (the last one that touches `athenak/src`), on release core-v0.8 (main at
f65fafd2). Journal `tracks/core/JOURNAL-faces-finder.md`; interface proposals
`tracks/core/interfaces/level_faces.md`, `restart_parameters.md`, `finder_box.md`;
executables with READY `/data/haiyangw/nrpic/scratch/core/exe/core_faces-finder/`. In one
line: two changes of the deposit at faces between refinement levels without an option,
one change for continued runs without an option (the command line may add parameters),
four options of the horizon finder, off when absent (`<fastflow> start_scan_<n>,
start_scan_rmin_<n>, start_scan_rmax_<n>, trapped_tol_<n>`), two new reasons and three
optional columns of the finder's status file. And one finding without source: the
finder's failure in periodic boxes is the flow function, and `<fastflow> flow = shear`,
which every release has, cures it.

### Behaviour that changes without an option

1. **Linear cloud with `deposit_fine_shape` on a refined mesh** (`particles/nrpic.cpp`,
   `NrpicDepositSources`). A lattice cell beside a linear cloud that lies in a finer
   block got a share that nothing cancelled unless the cloud was held at the level cap:
   -1/8 and +1/8 of the density in the two fine cells next to a level face. Now such a
   cell is visited only when the cloud's lattice is the lattice of its cap. Changes:
   runs with `deposit_shape = cic`, `deposit_fine_shape = true` and refinement, in the
   fine cells next to clouds that are not on the cap lattice (without a cap the option
   is now inert, as documented). Quadratic and cubic clouds, capped clouds on the cap
   lattice: unchanged.
2. **Compensation of the cloud on a refined mesh** (`particles/nrpic.cpp`,
   `NrpicCompensateLimited`; new file `particles/nrpic_levelface.cpp`). The pass of
   `deposit_comp_c > 0` was not conservative across a face between levels (0.02 to 0.1
   per cent of the mass in the tests). Now the flux of the fine side counts for both
   sides, the ghost cells are filled before each of the three directions, and the plain
   pass (no `deposit_comp_c2`, no limiter) is taken in flux form like the other. Changes:
   every run with refinement and `deposit_comp_c > 0`: the coarse cells at level faces
   by c times the jump of the deposit, cells near level edges by prolongation
   differences, and with the plain pass every cell at rounding level. Two more ghost
   exchanges of the ten source components per deposit in such runs.
3. **Parameters on the command line of a continued run** (`parameter_input.cpp`,
   `main.cpp`). With `-r`, a parameter or block that the input stored in the restart
   file does not hold is added instead of ending the run, with a line in the log; `-i`
   next to `-r` logs what it adds. A fresh start is unchanged (fatal error). No output
   of a run that does not use it changes.

Uniform meshes, refined meshes without `deposit_comp_c` and without the linear cloud with
fine shape, and every run that is not continued with new parameters: bytes of core-v0.8.
Of the 75 items of the byte regression none uses the two deposit settings on a refined
mesh (the refined set-ups `dep`, `os`, `c3` use the source filter `nfilter`, which is
not touched), so none may differ: result in the READY file and journal entry 6.

### Options (all off when absent; read only if present)

- `<fastflow> start_scan_<n> = N` with `start_scan_rmin_<n>`, `start_scan_rmax_<n>`: a
  search that would start from `initial_radius_<n>` starts where the expansion integral
  of round spheres changes sign outside the outermost trapped one; no trapped sphere,
  no flow (reason 8).
- `<fastflow> trapped_tol_<n> = x`: a surface is accepted only if its smallest radius is
  positive and the rms of its expansion times its area mass is below x; a search that
  ends at its cap after the mass rule was met on a refused surface has reason 7.
- Status file (`diagnostics = true`): reasons 7 and 8; for a horizon with either option
  the columns `16:rms_expansion_x_area_mass 17:scan_start_radius 18:scan_trapped_spheres`.

### Finding without a source change

The default flow function (`flow = standard`, rho = H |grad F|) moves the surface by a
step that is not invariant under the unit of length: about A/(4 m^2) of the distance to
a horizon of mass m per iteration (0.13 for m = 1, 0.0013 for m = 10). In Track A's
periodic boxes (area masses 6.3 and 10.7, comoving coordinates) that is the cap of
iterations the card runs hit. With `flow = shear` release core-v0.8 finds both horizons
from the decks' start radii in 125 to 144 iterations (a hundred of them polishing), and
ends in under twenty iterations where nothing is trapped (`finder_box.md` sections 1, 2).

### Tests (processors; every number with its run in the interface texts)

Deposit: uniform lattice across a level face (`dep_compare.py`, 16 cases, core-v0.8
against the branch): 14 tables byte-identical, `cic_fs` now equal to `cic`, line sum of
the compensated cubic cloud 32 (was 32.0413), run core-20261127-234848-7d666df; random
particles on a three-level mesh (`comp_cons.py`): integral of E equal to the particle
sum within 3.3e-14 in the four compensated cases (core-v0.8: 2.4e-4 to 9.9e-4), run
core-20261127-234843-fa6c2e9. Restart: `diag_restart.py` F1a to F1e, run
core-20261127-234458-4baaaa4. Finder: nine runs on Track A's restart files, table of run
core-20261128-000846-a3722c7. Not done: the false acceptance at t = 118.12 of P0L6 cannot
be retested (no restart file); several ranks; timing on a card.

## core-v0.8 (release, 2026-11-26): branch core/restart-finder (merged into core/nrpic at b755cdcf)

Record: `tracks/core/RELEASE-v0.8.md` (first line: source commit 01d4aeeb, REGRESSION PASS,
CARD CHECK PASS with K3 in part refuted). Executables with READY, COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v08/` (`athena_cpu` serial,
`athena_gpu` one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks). In one
line: two options (`<fastflow> polish_iterations_<n>`, `<particles> ah_exc_max_growth`),
three changes without an option (all for runs continued with `-r`: tracker file, header of
the mesh history, conservation record), one change of `python/nrpic/figstyle.py`, one
block appended to particle restart files (`NRPCNS01`). Interface documents for
`coord/INTERFACES/`: `tracks/core/interfaces/restart_outputs.md`, `finder_stop.md`.

Entries of the branch, written by its session for the maintainer's merge. Journal
`tracks/core/JOURNAL-restart-finder.md`; interface proposals
`tracks/core/interfaces/restart_outputs.md`, `finder_stop.md`; executables with READY
`/data/haiyangw/nrpic/scratch/core/exe/core_restart-finder/`.

### Behaviour that changes without an option

All three concern a run that is started with `-r <restart file>`. A run that is never
continued is not changed: byte regression against core-v0.7, 75 of 75 items identical
(run core-20261125-134356-4a92c73); the uninterrupted runs of the tests equal the
release byte for byte.

1. **Tracker file of a continued run** (`z4c/compact_object_tracker.cpp`; every deck
   with a compact-object tracker, also through `puncture_setup`). `<base>.co_<n>.txt`
   was opened with truncation at the first record of every start, so a continued run
   kept only the records from its own first cycle on. Now a run started with `-r` keeps
   the file, removes the records of cycles at or after its first cycle (a segment
   killed after its last restart file has written such records), and appends; the two
   header lines are written only when a new file is started. Closes W2 (Track F,
   `tracker-files-on-restart`).
2. **Header of the mesh history** (`outputs/history.cpp`). A run started with `-r`
   writes no header when the history file exists and is not empty; before, every start
   wrote the two header lines again (restart defect 2 of `stage/G2/OPEN.md`).
3. **Conservation record across a restart** (`particles/nrpic_io.cpp`; `<particles>
   cons_dcycle > 0`, uniform mesh). A continued run lost the record of
   `<base>.cons.hst` that was due one or two cycles after the restart (restart defect
   1). Now the fields of the state of the restart are evaluated at start-up, and the
   particle restart file `<rst>.prt` ends with a block `NRPCNS01` (32 bytes per cell)
   when a record is due at the cycle after the dump. One rank; on several ranks only the
   record due two cycles later is recovered. Restart files of core-v0.7 are read, and
   core-v0.7 reads the new ones (it ignores the block); a chain that changes executable
   at a restart loses at most the one record of that restart.

Tests (processors): cuts by SIGTERM at cycles 24, 25, 26, 27 and twice (14, 27) of
`problems/tests/restart_outputs.athinput` give all 17 output files byte-identical to
the uninterrupted run, where core-v0.7 differs in the tracker file, the header and (26,
27) one record (run core-20261125-133539-961dcbd); cases S2 and S1 of
`analysis/preempt/term_test.py` give no differing file (run core-20261125-134353-9f7fdc3).
Limits: `restart_outputs.md` section 6 (only the tracker file is cleaned of records
beyond the restart; the other appended files hold an overlap twice after a kill
without a restart file, as before).

### Input options

Two, both read only if present in the input:

- `<fastflow> polish_iterations_<n>` (integer, 0 when absent, below
  `flow_iterations_<n>`): after the mass rule `mass_tol_<n>` is first met the flow goes
  on for that many iterations, and the surface is accepted at the first iteration
  after them at which the rule holds again. For use with the tolerance of
  `puncture_setup` (1e-5 m) or smaller, with 100: on a puncture in its first 2 M the
  accepted masses are those of the tight rule (`mass_tol` 1e-9) within 6.3e-8, at the
  same ten of sixteen searches, and no unconverged surface is accepted (run
  core-20261125-141832-01d4aee); on Track D's settled puncture a first form of the rule
  gave the tight mass within 6.3e-9 at eleven dumps from 100 to 500 M and within
  4.5e-8 from 2 M outside, where `mass_tol` 1e-5 alone ends 6.0e-5 to 6.8e-5 low (run
  core-20261125-131950-1fb387d). Not for the finder's default tolerance 1e-2 (it then
  accepts unconverged surfaces while a horizon jumps). Closes item 2 of Track D's
  `finder-stopping-rule`.
- `<particles> ah_exc_max_growth` (real > 0, 4 when absent): the factor of the guard on
  horizon excision (a horizon is used while its smallest radius is below this multiple
  of `<fastflow> initial_radius_<n>`). Closes item 1 of Track D's
  `ah-excision-growth-guard`.

Interface lines that Track D asked for (what `mass_tol` means, the angular offset of
`ntheta = 16`, the guard and its consequence, what `<base>.z4c.user.hst` integrates near
a hole), and two facts found on the way (column 1 of the horizon summary is the stage
of the integrator; the summary repeats the last accepted surface when a search fails,
so found or not found is read from the status file): `finder_stop.md` sections 2 to 4.

### Python

`python/nrpic/figstyle.py` `save()`: PDF files without a creation date (with
`SOURCE_DATE_EPOCH` set, that date), so that a figure script run twice gives the same
bytes (Track E, `figstyle-reproducible-pdf`; run core-20261125-135435-e82c50d). The
vendored copy `harness/style/figstyle.py` is the orchestrator's (proposal in the
outbox).

### Files and formats

Block `NRPCNS01` at the end of `rst/<base>.NNNNN.rst.prt` (`docs/FORMATS.md`). Decks
`problems/tests/restart_outputs.athinput`, `problems/tests/finder_polish.athinput`.

### Evidence

Final builds of source 01d4aeeb. Byte regression against core-v0.7, 75 of 75 items
identical (run core-20261125-142602-33f4005; the first builds: core-20261125-134356-4a92c73).
Restart tests with the final serial build: core-20261125-142556-a424739; S2 and S1 with
SIGTERM and restart files across the two executables: core-20261125-134353-9f7fdc3
(builds before the correction of the finder rule, which differ in `z4c/fastflow.cpp`
only). Finder: core-20261125-141832-01d4aee, core-20261125-131950-1fb387d. Figure
style: core-20261125-135435-e82c50d. Open when this was written: the corrected rule on
four of Track D's dumps (core-20261125-144142-5858c3d), the two-puncture deck across a
restart (core-20261125-142953-bf5a228), and the card check (shared-queue entry
`core-rf-card`); their outcomes are in the journal and the READY.

### Card check (q0049)

Run core-20261126-070946-7971fde (job 5364), judged by core-20261126-114747-a6f2385
(`analysis/restart_finder/card_check.py`, journal entry 23): K1 (restart deck), K2 (the card
continues a processor restart file), K4 (cost: 3.3e-3 s per flow iteration, 0.33 s per
search for 100 polishing iterations on 512 points) and K5 (guard) held; K3 held for the
polished and the tight rules (card equal to the processors within 3.3e-16) and FAILED for
`mass_tol` 1e-5 without polishing (masses differ up to 8.8e-6, and the card accepts a
surface at two of sixteen searches where the processors find none). That rule is the one of
core-v0.7, unchanged here; compare finder masses across builds only with polishing on.

### Not done (asked or considered, left out of core-v0.8)

- A stop of the finder on the residual of the flow: rejected with reasons
  (`finder_stop.md` section 2).
- A guard on excision relative to the last accepted horizon radius: not implemented; the
  guard is relative to `<fastflow> initial_radius_<n>`.
- The conservation record across a restart on several ranks: the block is not written
  there; from the source only the record due two cycles after the restart is recovered;
  not tested on several ranks (`restart_outputs.md` section 6).
- Track D's long card test of the guard (a horizon that grows through the guard radius
  during a run, their ES-FL deck to 240 M with `ah_exc_max_growth`): Track D's card run,
  not made by core.

## core-v0.7 (release candidate, 2026-11-24): four source branches (decision 0035 item 4)

Record: `tracks/core/RELEASE-v0.7.md` (first line: source commit and regression
verdict; the regression table; the quick tests; the card checks that are pending).
Source commit **5f75e5b9** (5f75e5b9cd02fee45eead0b4c3445189d8362dde) of `core/nrpic`:
the last commit that changes `athenak/`, `python/`, `problems/`, `scripts/` or `docs/`
(the merge of core/clump-table); later commits add records and release drivers
(`tracks/core/`) only. Executables built from it, with READY (every new option with one
example input), COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v07/` (`athena_cpu` serial,
`athena_gpu` one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks).

### What is merged (in this order, one merge commit per branch)

| Branch (tip merged, source) | Merge | Capability | Switch (absent = off) | Interface document |
|---|---|---|---|---|
| core/noise-level2 (5c98beef, source 64f150ec; reviewed on Fable 2026-11-24, verdict "results unchanged") | da904f55 | stochastic backreaction of level 2 of arXiv:2512.14649: the curvature perturbation R and its momentum as mesh fields with local coefficients, projected onto the mode set at every stage; the same mesh form of the mode equation for levels 0 and 1; a lockstep background evolved with the equations of the mesh; per-mode records | `<scalar_field> noise_level = 2`, `noise_mode_eq = mesh`, `noise_background_eq = evolved` | `noise_level2.md` |
| core/step-limit (3a9a3498, source 5c4b644f) | 76ac67a2 | step limit by the stability bound of the Runge-Kutta scheme for the gauge sectors (Gamma-driver shift, lapse with its relaxation, conformal factor with Theta), evaluated in every cell every cycle; restart outputs on SIGTERM; chain script | `<z4c> dt_gauge = 0.9`; the stop on SIGTERM and the start-up warning have no switch | `step_limit.md`, `preempted_runs.md` |
| core/gauge-2 (61c8fc4d, source 984110c3) | 31ae23e6 | **a mitigation, not a cure** (decision 0025 item 3): the relaxation of the lapse (`lapse_leak`) switched off within a radius of every compact-object tracker, against the shrinking of a horizon in the coordinates that the relaxation causes on a slice with diverging normal observers | `<z4c> lapse_leak_hole = r_h` | `cosmo_gauge.md` section 9 |
| core/clump-table (ff11719d, source 7cc6c7b9) | 5f75e5b9 | table components of `nrpic_cf` with a bulk momentum (boosted equilibrium clusters): extrinsic curvature from tabulated radial moments of the momentum density, second-order correction of psi, comoving shift; generator model `boosted` | `<problem> comp<c>_boost_file` | `moving_clusters.md` |

Left out: core/oblate (oblate collapse; not ready, as the task of the merge says: its
branch holds neither core-v0.5 nor a READY for a merged state). No conflict in any of
the four merges; `CMakeLists.txt` (three new sources of two branches) and
`docs/FORMATS.md` (section `bst1` appended) were merged by git and read afterwards.
core/clump-table held core-v0.5, not core-v0.6: its three source files do not overlap
with the changes of core-v0.6.

Maintainer's decisions at the merge (reasons in `tracks/core/JOURNAL.md`, entry of
2026-11-25T02:12Z): core/clump-table is taken, because its one outstanding check, the
card run M2 of its merged build, had run on 2026-11-21 and holds (judged now, run
core-20261125-021225-382dbc7: lapse within 3.3e-15 of the run of the build before its
merge over 50 M). `dt_gauge` stays an option (off when absent): whether it becomes the
default waits for a survey of the tracks' puncture and horizon decks (`step_limit.md`
section 5).

### Behaviour that changes without an option

1. **Stop on the termination signal** (every run; `utils/term_signal.{hpp,cpp}`, hooks in
   `main.cpp` and `driver/driver.cpp`). A run that receives SIGTERM (preemption,
   `scancel`, the time limit of the batch system) finishes the cycle in progress, writes
   its restart outputs (`file_type = rst`) and no other output, skips the final function
   of the problem generator, prints "Terminating on signal SIGTERM" and exits with
   status 143. Before, it died at once with the same status and wrote nothing. A run
   that receives no signal is not changed: no file of the byte regression differs (75 of
   75 items, serial and MPI build). Under MPI the loop makes one more reduction per
   cycle. SIGKILL still stops a run at once.
2. **Warning at start-up** (runs with Z4c in three dimensions, integrator rk3 or rk4):
   the stability bound of the gauge sectors is evaluated once at the first cycle, and
   the log gets "### WARNING (Z4c step limit) ..." when `cfl_number` times the smallest
   cell exceeds it, and a second line when `lapse_leak` times that step is beyond the
   bound of the relaxed lapse. Log only: no output file changes, the step is not
   touched without `dt_gauge`.
3. `<scalar_field> noise_level = 2` was a fatal error ("not implemented") and now runs.
   No run that worked is changed.
4. A table component of `nrpic_cf` under `id_solve = true`: nothing new in the code, but
   the example of the branch (`clump_table_idsolve.athinput`) now gets the multipole far
   field that core-v0.6 switched on by default; its bytes are not those of the branch
   executable (a core-v0.5 source). It converges as before (25 outer iterations, max|H|
   1.7e-3 to 2.0e-12 at 32 cells, quick test).

### Run scripts

`scripts/submit_chain.sh` (branch core/step-limit; `preempted_runs.md` section 5):
1. An attempt cut by a signal (SIGTERM to the job, a kill of the executable from
   outside) before it has run for `ATHENA_WALL` does not count against `MAX_SEGMENTS`
   (`chain/uncounted`; `--status` prints attempts, uncounted and the cap).
2. On SIGTERM the job resubmits at once and then waits for the executable, which with
   the handler of item 1 above writes its restart file inside the grace period (30 s on
   anta; a 256^3 restart file of 4.2 GB takes 3.2 s, run core-20261124-235925-5ee2c95).
3. No job is queued after the last counted segment; the chain is FAILED "MAX_SEGMENTS=N
   reached" in that job, and the start command on such a chain is refused.
4. `MAX_TERM_IN_A_ROW` (default 20): that many attempts in a row ended by SIGTERM fail
   the chain.
5. An executable with the handler that is signalled from outside the job is resubmitted
   as the outside kill it is. **Use the script of this release with executables of this
   release**: the script of core-v0.6 takes "status 143 with a line Terminating on" for
   a failure (`git show core-v0.6:scripts/submit_chain.sh`, lines 268 and 282) and ends
   the chain FAILED "athena exit status 143". A chain already running keeps the script
   and the executable it was started with.
Test `scripts/tests/test_submit_chain.py` (fake `sbatch`, fake executable): 58 checks
(package run core-20261125-000640-5c4b644; repeated with the merged tree in the quick
test). Not tested: a real preemption by Slurm.

`scripts/cpu_run.sh` (commit e9527413 of `core/nrpic`, between the tags): the footer of
the log is written also when the executable returns a non-zero status.

### Input options (`tracks/core/verify/options_at.py core-v0.6 HEAD`)

Seven options found by the scan, none removed; one value added to an existing option
(`noise_level` accepts 2); two more names are built at run time and added here by
reading the source (nine in all); four existing names of `<problem>` components gain a
meaning for table components. Every one is read only if it is present in the input.

- `<scalar_field>` (with `noise = mukhanov_sasaki`) noise_mode_eq,
  noise_level2_background, noise_level2_laplacian, noise_background_eq,
  noise_rmodes_dump; noise_level = 2
- `<z4c>` dt_gauge, lapse_leak_hole
- `<problem>` (`nrpic_cf`, component of type table, format 1) comp<c>_boost_file,
  comp<c>_boost_shift; and for such a component the names that punctures and Gaussians
  already had: comp<c>_p1..3, comp<c>_corr (= table), comp<c>_corr_file,
  comp<c>_corr_axis1..3. A table of format 2 with a boost file is a fatal error.

Advice that belongs with the options (from the packages): with `dt_gauge` use 0.9
(rk4, nghost 4); a moving table cluster needs `<z4c> shift_eta` of 0.03/M to 0.1/M
(with 2/M it moves at 0.7 v in the coordinates), and `sum m u_i` is a coordinate
component, not a conservation monitor; `lapse_leak_hole` needs a tracker
(`<z4c> co_<n>_type = BH` with its position) and r_h well beyond 6 M with 2 r_h inside
the matter that needs the relaxation (16 M tested).

### Files and formats added (`docs/FORMATS.md`, interface documents)

`<basename>.sf.NNNNN.rmodes` (per-mode record of the mesh field R, with
`noise_rmodes_dump`); with `noise_background_eq = evolved` one more header line in
`<basename>.sf.NNNNN.modes` and two more lockstep values in the restart file; with R on
the mesh the restart file of the scalar field carries two more components. Boost table
`*.bst` (format `bst1`, new section of `docs/FORMATS.md`); generator
`problems/ic/make_ic.py boosted` and `python/nrpic/boosted_cluster.py`. No existing
format changes.

### Evidence

Byte regression against core-v0.6 on the twelve set-ups of wave 1: PASS for the serial
build (run core-20261125-023046-30aba6c, 75 of 75 items identical) and for the MPI build
on one rank (core-20261125-023646-eca713c). Quick tests (one example per branch against
the branch executable, 65 of 65 files identical; combinations; SIGTERM; chain script):
PASS, run core-20261125-023641-7a1c47d. The threaded build and the card check that is
pending: `RELEASE-v0.7.md`. The capability tests were run by the work packages on the
executables of their branches (run ids in each interface document; journals
`tracks/core/JOURNAL-{noise-level2,step-limit,gauge-2,clump2}.md`; READY files copied to
`scratch/core/exe/core_nrpic_v07/branches/`).

### Known limitations carried into core-v0.7

`tracks/core/stage/G2/OPEN.md` (section of core-v0.7) and the READY of the published
executables. The most important: the merged card executable had not run on a card when
this was written (queue entry q0039); level 2 does not support refined meshes or
several ranks and is not tested with a lapse that varies in space or with a shift;
`lapse_leak_hole` delays the defect of the relaxed lapse around a hole by about 100 M
and does not remove it; `dt_gauge` is not tested with punctures, horizons, refinement
that adapts, or several ranks; the stop on SIGTERM is not tested on several ranks, on a
card, or under a real preemption; two older restart defects (a record of
`<basename>.cons.hst` lost at a continuation; the header of the mesh history repeated)
are in this release as in core-v0.6.

## core-v0.6 (release candidate, 2026-11-21): three source branches of waves 3a and 3

Record: `tracks/core/RELEASE-v0.6.md` (first line: source commit and regression
verdict; the regression table; the quick tests; the card checks). Source commit
**984bde68** (984bde68c6201c8f100ced3d6a7effbea9cafd80) of `core/nrpic`: the last commit
that changes `athenak/`, `python/`, `problems/` or `scripts/` (the merge of
core/id-solver-2); later commits add records (`tracks/core/`) only. Executables built
from it, with READY (every new option with one example input), COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v06/` (`athena_cpu` serial,
`athena_gpu` one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks).

### What is merged (in this order, one merge commit per branch)

| Branch (tip merged) | Merge | Capability | Switch (absent = off) | Interface document |
|---|---|---|---|---|
| core/newton-2 (b7c9fc73) | a1fffa58 | Newtonian mode, second pass: Fourier Poisson solver on a periodic uniform mesh (continuum symbol or the symbol of the seven-point Laplacian; transform written with Kokkos kernels, lengths with the factors 2, 3, 5, 7); second moments of particle groups with their time derivatives in comoving and physical coordinates; options `--axes`, `--vgrad`, `--rotate`, `--background` of the ball of `problems/newton/make_ic.py`; `python/nrpic/newton.py scheme_fields(symbol=)` | `<particles> newton_poisson = fft`, `newton_fft_symbol`, `newton_ngroup` with `newton_group<g>_*` | `tracks/core/interfaces/newtonian_mode.md` (sections 6, 7), triage `REQUESTS_NEWTON2.md` |
| core/z4c-faces (5d875275, source f6f9a0df) | 1419f19a | outer faces of Z4c: ghost cells by extrapolation of (f - f_inf) r^q; radiative condition of the outermost cells with the part that is not a wave carried from one cell inside; speeds of that condition from the lapse or the metric with shift advection; variants for Theta | `<z4c> ghost_falloff`, `sbc_variant = nonwave`, `sbc_speed`, `sbc_theta` (with the existing `extrap_order = 4`) | `tracks/core/interfaces/z4c_faces.md` |
| core/id-solver-2 (3087526a, source 395e17d8) | 984bde68 | initial-data solver, second pass: multipole far field under the 1/r fill of the faces; exact Jacobian for moving matter; static refinement (BiCGStab, Robin faces of the multigrid octets); punctures of `nrpic_cf` in the solve (psi = psi_s + u); generators `shift`, `zeldovich`, `shell` of `problems/idsolve/make_ic.py` | within `<particles> id_solve = true`: `id_far`, `id_far_lmax`, `id_far_radius`, `id_lin_solver`, `id_punctures`, `id_puncture_radius` | `tracks/core/interfaces/id_solver2.md` (with `id_solver.md` for what is unchanged) |

Left out, not closed when the candidate was built (2026-11-21T13:00Z): core/clump-table
(equilibrium clumps with momentum from tables; its session was at work) and core/oblate
(oblate collapse; its branch does not hold core-v0.5 yet). No branch that was offered
closed is left out. No conflict in any of the three merges (`CMakeLists.txt`,
`particles.hpp`, `docs/FORMATS.md` merged by git; checked by reading).

Maintainer's decision at the merge: the default `id_far = multipole` stands (item 1 of
the next section; reasons in `tracks/core/JOURNAL.md`, entry of 2026-11-21T12:55Z).

### Behaviour that changes without an option

All five only in runs with `<particles> id_solve = true`; a run without it writes the
bytes of core-v0.5 (regression below; package test M0).
1. **Far field on by default.** On a mesh with no periodic face the faces of psi and
   of W are filled with the multipole far field (`id_far = multipole`). Against
   core-v0.5 at 32 cells psi changes by 9.7e-9 (Gaussian at rest), 3.6e-8 (expanding
   ball), 1.5e-6 (moving Gaussian) and W of the moving Gaussian by 2.7e-3 of its
   maximum; the iteration counts do not change (run core-20261121-131148-6efd1b8).
   `id_far = robin` gives the bytes of core-v0.5 for matter at rest (same run: 8, 9 and
   8 files identical). A torus is not affected.
2. With moving matter the Jacobian of the scalar part holds the trace of the deposited
   stress: psi and W change at rounding (6.0e-15, 5.1e-16), also with `id_far = robin`.
3. Puncture components of `nrpic_cf` enter the solve (`id_punctures = true` is the
   default); core-v0.5 solved for the whole psi on the mesh.
4. A refined mesh no longer stops the solver, and `<gravity> mg_bc = robin` is accepted
   on a refined mesh.
5. `<basename>.idsolve.txt` gets a second header line and a far-field line when the
   far field, a refined mesh, punctures or BiCGStab are in use; on a refined mesh
   `id_dump` writes `<basename>.idsolve.blk.bin` instead of `.idsolve.bin`.

Not changed in this release, stated because it was asked (package newton2): the nine
never-set members of the mesh header of restart files (`Mesh::mesh_indcs.cnx1 .. cke`,
36 bytes) are zero since core-v0.4 (`Mesh::ZeroUnusedMeshIndcs`, also after reading a
restart header). Restart files of core-v0.4, core-v0.5 and core-v0.6 agree in these
bytes; files written by core-v0.3 or by a branch executable whose source is older than
core-v0.4 (the pre-merge build of package newton2) carry noise there. Checked on the
12 restart files of the release tests (run core-20261121-130813-710b3cc).

### Run scripts (`scripts/submit_chain.sh`, commit 9730e2aa, in the source commit)

Not a branch of the merge table: written by the lead of core in batch 2b (decision 0021
item 6), on `core/nrpic` before the three merges, so it is in core-v0.6 and was not in
core-v0.5 (`git tag --contains 9730e2aa` names core-v0.6 only).
1. **A segment killed from outside is resubmitted.** An exit of the executable with
   status 137 or 143 with no line "Terminating on" in its log and no signal to the job
   itself counts as an outside kill: the chain submits the segment again from the last
   restart file, at most `MAX_OUTSIDE_KILLS` times in a row (default 2; the count is
   reset by a segment that ends at the wall clock or the time limit); the next such kill
   ends the chain with FAILED "killed from outside N times in a row". Before, any
   non-zero exit ended the chain (`git show 9730e2aa^:scripts/submit_chain.sh`, line 236).
2. **The executable runs under a name of its own.** The chain starts `chain/<PROC_NAME>`,
   a hard link to `chain/athena`; default `nrc-<8 hex digits of the run directory>`, so
   a kill by process name aimed at another run cannot match it. A `PROC_NAME` that
   contains "athena" is refused at the start; a chain whose configuration has no
   `PROC_NAME` (started by an older script) gets the default at its next segment.
3. Evidence: `scripts/tests/test_submit_chain.py` with a fake `sbatch`, `squeue` and an
   executable that kills itself; seven scenarios (A to E, G, H), every status sequence,
   `sbatch` count and process name as predicted (run core-20261121-080619-6a0793f; the
   first run core-20261121-080555-9730e2a failed by a fault of the fake, journal entry of
   2026-11-21T07:47Z). Not tested with a real Slurm job or a real AthenaK run. A chain
   already running keeps the script it was started with (sbatch spools it).

### Input options (`tracks/core/verify/options_at.py core-v0.5 HEAD`)

19 options found by the scan, none removed, no default of an existing option changed;
seven more names are built or tested at run time and added here by reading the source
(26 in all). Every one is read only if it is present in the input.

- `<particles>` (Newtonian mode) newton_poisson, newton_fft_symbol, newton_ngroup,
  newton_group<g>_species, _tag_min, _tag_max, _x1, _x2, _x3
- `<particles>` (with `id_solve = true`) id_far, id_far_lmax, id_far_radius,
  id_lin_solver, id_punctures, id_puncture_radius
- `<z4c>` ghost_falloff, ghost_power_metric, ghost_power_curv, sbc_variant,
  sbc_power_khat, sbc_power_a, sbc_power_gam, sbc_v_khat, sbc_speed, sbc_theta,
  sbc_power_theta

Two names stop a run if they are set to a non-zero value: `<z4c> sbc_damp_gam`,
`sbc_damp_theta` (options of the package that were removed before the merge: the damping
was unstable in the expanding ball; they were never in a release).

### Files and formats added (`docs/FORMATS.md`)

`<basename>.newton.g<g>.hst` (62 columns per group); second header line and far-field
line of `<basename>.idsolve.txt`; `<basename>.idsolve.blk.bin`. No existing format
changes.

### Evidence

Byte regression against core-v0.5 on the twelve set-ups of wave 1: PASS for the serial
build (run core-20261121-130202-7cf7db8, 75 of 75 items identical). Quick tests, the
regressions of the solver's package repeated with the merged executable, the other
processor builds and the card checks: `RELEASE-v0.6.md`. The capability tests were run
by the work packages on the executables of their branches (run ids in each interface
document; journals `tracks/core/JOURNAL-{newton2,faces,idsolve2}.md`; READY files copied
to `scratch/core/exe/core_nrpic_v06/branches/`).

### Known limitations carried into core-v0.6

`tracks/core/stage/G2/OPEN.md` (section of core-v0.6) and the READY of the published
executables. The most important: the faces options still reflect (the ball's interior
at t = 16 is 8 times below the stock faces and 55 times above a run with distant
faces), no constraint-absorbing treatment of Theta was found, and r in every formula is
the distance from the mesh origin; the vector part of the solver stalls at level
boundaries in mode code; a Bowen-York puncture has an error floor of u set by the
distance of the faces; the Fourier solver needs one pack on a uniform periodic mesh;
a cold lattice with fewer than one particle per cell and direction is pushed as a whole
in the Newtonian mode; none of the three capabilities runs on several ranks (the
Newtonian mode and `id_solve` stop with a message, the faces options are untested
there).


## core-v0.5 (release candidate, 2026-11-21): four wave-3a source branches

Record: `tracks/core/RELEASE-v0.5.md` (first line: source commit and regression
verdict; the regression table; the quick tests; the card check). Source commit
**c3eb42e0** (c3eb42e0bf9b9804e569f7e6dd1603ac805a60eb) of `core/nrpic`: the last commit
that changes `athenak/`, `python/`, `problems/` or `scripts/` (the merge of core/mpi);
later commits add records (`tracks/core/`, `docs/FORMATS.md`) only. Executables built from it, with
READY (every new option with one example input), COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v05/` (`athena_cpu` serial,
`athena_gpu` one A100, `athena_cpu_omp` threaded, `athena_cpu_mpi` several ranks).

### What is merged (in this order, one merge commit per branch)

| Branch (tip merged) | Merge | Capability | Switch (absent = off) | Interface document |
|---|---|---|---|---|
| core/scalar-3 (88544a5b) | 604e9ad8 | entity of a Fourier mode and stream word of the stochastic sources as named functions (`rng::ModeEntity`, `rng::StochasticModeStream`, Python twins `mode_entity`, `stochastic_mode_stream`; the keys are those the noise used before); signed constraint means of the scalar-field record; example of the inflection (ultra-slow-roll) case; linear twin `python/nrpic/sf_lattice.py` | `<scalar_field> con_signed` | `tracks/core/interfaces/scalar_field_3.md`, `rng.md` sections 6 and 6.2 |
| core/build-openmp (983351aa) | 0d0f5ba5 | threaded processor build (Kokkos OpenMP, `scripts/build_cpu_omp.sh`, `scripts/cpu_run.sh`, `scripts/omp_places.py`); deposit into one private copy of the sources per thread, which repeats bit for bit at a fixed thread count | `<particles> deposit_threads = atomic \| private` | `tracks/core/interfaces/threaded_build.md` |
| core/cosmo-amr (bb360ef2, source 1548d49c) | e103b3e3 | adaptive refinement in `nrpic_cosmo` with criteria on particles per cell, lapse and chi; coarse clouds sampled on fine leaf cells with their shape; horizon finder and tracker in a periodic box, status of every search; guard that stops a run whose fields are not finite; step limit from the coordinate speed of light; constraint norms inside and outside spheres; exact restarts of adaptive `nrpic_cosmo` runs | `<amr_criterion0> method = user` with `<particles_amr>`; `<particles> deposit_fine_shape`, `region_dcycle`; `<fastflow> diagnostics`; `<z4c> tracker_walk_tol`, `dt_lightspeed`; `<z4c_guard>`; `<problem> shift_x1..3` | `tracks/core/interfaces/cosmo_amr.md`, triage `REQUESTS_A2.md` |
| core/mpi (f9a2c022, source ca46836a) | c3eb42e0 | the particle module on more than one MPI rank: ownership and hand-over of particles, deposit of clouds across rank boundaries, sums over the ranks, files written by rank 0 in tag order, restart on any rank count | none: `mpirun -np N` with the MPI build | `tracks/core/interfaces/mpi.md` |

Left out, unfinished (for core-v0.6): core/id-solver-2, core/clump-table, core/newton-2,
core/oblate, core/z4c-faces. No branch that was offered for this release is left out.

Conflicts resolved by hand: `tracks/core/interfaces/rng.md` (scalar-3: the stream
registry of core-v0.4 kept, row 3 and its table of degrees of freedom taken),
`particles.hpp` (include list; option structures; members), `CMakeLists.txt`,
`nrpic.cpp` (`NrpicInit`; constants of `NrpicDepositSources`; the lines after the
particle loop). Three resolutions that no conflict marker asked for:
1. the additions of the fine-shape branch of the deposit kernel (cosmo-amr) go through
   the deposit target of build-openmp (`dep.Add`), so that `deposit_threads = private`
   holds them;
2. after the particle loop the private copies are summed into the source array
   (`thread_dep.End`) before the clouds of other ranks are added to it
   (`NrpicMpiDepositRemote`);
3. `NrpicMpiInit` stops a run on more than one rank, with a message, for the options
   whose sums, records or deposit are those of one rank: `removal_record`,
   `acc_nsphere`, `peri_count`, `perturb_gamma`, `id_solve`, `region_dcycle`,
   `deposit_fine_shape` (beside the four of the package: `pusher = newton`,
   `collisions`, `test_kick`, `curv_dt`).

### Behaviour that changes without an option

1. **Guard.** A run with Z4c whose evolved fields are not finite stops: diagnostic on the
   terminal and in `<basename>.guard.txt`, every output written once, exit status 3
   (releases before: the run went on to its limit with status 0). The check runs on the
   initial data and after every cycle. `<z4c_guard> stop_nonfinite = false` gives the
   old behaviour. A script that takes a non-zero status for a crash must know status 3.
2. **Place of two files.** `<basename>.horizon_summary_<n>.txt` (and the finder's
   verbose, grid and Ylm files) and `<basename>.co_<n>.txt` are opened at their first
   record, in the run directory of `-d`; the releases before opened them in the
   directory the executable was started in. Runs started inside their run directory see
   no change. A run without a single search still leaves its summary file.
3. **Periodic meshes.** The points of a trial surface of the horizon finder and the
   position of a tracker are mapped into the box, and `<z4c_amr> method = tracker`
   measures the distance to the nearest image. Results change only where a surface or a
   tracker reaches a face of a periodic box (the releases before left such points out
   of the surface integrals, or lost the tracker).
4. `nrpic_cosmo` enrols a refinement function: `<amr_criterion0> method = user` works
   (it called a null pointer before). Restart output of such a run writes
   `<name>.rst.amr` beside the mesh restart file.
5. More than one MPI rank no longer stops in `NrpicInit`: the particle module runs, or
   stops in `NrpicMpiInit` with the name of the option that is not ported.
None of these changes a byte of the twelve regression set-ups (below).

### Input options (`tracks/core/verify/options_at.py core-v0.4 HEAD`)

25 options added, none removed, no default changed
(`scratch/core/tmp/lead_v05/options_v04_v05.txt`); the scan does not see names that the
source builds at run time, added here by reading the source.

- `<scalar_field>` con_signed
- `<particles>` deposit_threads; deposit_fine_shape; region_dcycle, region_x1..3,
  region_radius1..4, region_horizon, region_horizon_factor
- `<particles_amr>` ppc_refine, ppc_derefine, lapse_ratio_1.., chi_ratio_1..,
  hysteresis, max_level, verbose
- `<z4c>` dt_lightspeed, tracker_walk_tol
- `<z4c_guard>` stop_nonfinite (default true), stop_chi_nonpositive, stop_dt_below,
  stop_no_particles, check_dcycle
- `<fastflow>` diagnostics
- `<problem>` (nrpic_cosmo) shift_x1, shift_x2, shift_x3

### Files and formats added (`docs/FORMATS.md`, last section)

`<basename>.region.hst`; `<basename>.guard.txt`; `<basename>.horizon_status_<n>.txt`;
`rst/<basename>.NNNNN.rst.amr`; `<basename>.mpi.hst`; columns 21 to 27 of
`<basename>.sf.con.hst`. No existing format changes.

### Build scripts

`scripts/build_cpu_omp.sh <dir>` (threaded; `OMP_OPT=debug` for the flags of the serial
build); the MPI build has no script of its own:
`CMAKE_EXTRA="-DAthena_ENABLE_MPI=ON" scripts/build_cpu.sh <dir>` (and `build_gpu.sh`
for cards), with the Open MPI of the machine (`/home/emost/codes/openmpi`).
`scripts/cpu_run.sh` starts a threaded run with a placement that does not collide with
other sessions (`scripts/README.md`, "Threaded processor runs").

### Evidence

Byte regression against core-v0.4 on the twelve set-ups of wave 1: PASS for the serial
build (run core-20261121-063859-e410ee3) and for the MPI build started without mpirun
(run core-20261121-065743-1202666). Quick tests of the four branches, the threaded and
the MPI build, and the card check: `RELEASE-v0.5.md`. The capability tests were run by
the work packages on the executables of their branches (run ids in each interface
document, journals `tracks/core/JOURNAL-{scalar3,omp,cosmo-amr,mpi}.md`, READY files
copied to `scratch/core/exe/core_nrpic_v05/branches/`).

### Known limitations carried into core-v0.5

`tracks/core/stage/G2/OPEN.md` (section of core-v0.5) and the READY of the published
executables. The most important: on several ranks eleven options stop the run, and the
horizon finder at marginal resolution gives rank-dependent surfaces (so excision by a
horizon is not the same on every rank count); `deposit_fine_shape` has no limiter
(negative leaf-cell energy in sparse regions) and quadratic and cubic clouds are not
uniform across a level boundary; refinement levels take one global step; the MPI card
build is not part of the release; MPI with threads, and adaptive refinement under
threads or on several ranks with `<particles_amr>`, are untested.


## core-v0.4 (release candidate, 2026-11-21): the seven wave-2 source branches

Record: `tracks/core/RELEASE-v0.4.md` (first line: source commit and regression
verdict; the regression table; the quick tests; the card check). Source commit
**f9323185** (f93231854cf038db56bd8c37a47c39c2ba6b1f14) of `core/nrpic`: the last commit
that changes `athenak/`, `python/`, `problems/` or `scripts/`; later commits add records
(`tracks/core/`, `docs/COLLISIONS.md`) and merge main. Executables built from it, with
READY (every new option with one example input), COMMIT and SHA256SUMS:
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v04/`.

### What is merged (in this order, one merge commit per branch)

| Branch (tip merged) | Merge | Capability | Switch (absent = off) | Interface document |
|---|---|---|---|---|
| core/requests-b (f134b775) | 3ab47062 | linear-wave generator transverse and traceless for any wave vector, cross polarization, error file; mesh output in double precision; Weyl scalar labelled at the end of the step; restart header bytes zeroed; thin periodic boxes and lattice jitter in the initial-data tool | `<problem> amp_cross, phase_cross`; `<outputN> double_precision`; `<z4c> waveform_at_new_time` | `tracks/core/interfaces/REQUESTS_B.md`, `docs/FORMATS.md`, `docs/UPSTREAM_DEFECTS.md` |
| core/gauge (58d10777) | 120aa7cf | lapse relaxation where matter expands; shift damping that follows the puncture trackers (`z4c/z4c_gauge_ext.hpp`) | `<z4c> lapse_leak`; `<z4c> shift_eta_profile` | `tracks/core/interfaces/cosmo_gauge.md` section 7 |
| core/scalar-2 (207424d2) | 54dc527e | initial slice of a stochastic-inflation run at N*; constraint record `sf.con.hst`; double-precision dumps with the metric; scale of the mode functions | `<problem> id = stochastic`; `<scalar_field> con_dcycle, dump_metric, noise_mode_scale` | `tracks/core/interfaces/scalar_field_2.md` |
| core/clump-curvature (56d7335c) | e2498da4 | Gaussian clumps of `nrpic_cf` with momentum and spin (smeared Bowen-York curvature); generator model `clumps` of `problems/ic/make_ic.py` | `comp<c>_p1..3`, `comp<c>_s1..3` on a component of type gaussian | `tracks/core/interfaces/moving_clumps.md` |
| core/id-solver (d88ff4f9) | de42b294 | elliptic solve of the Hamiltonian constraint (and, optionally, of the momentum constraint) on the mesh of the run before the first step; Robin faces of the multigrid solver | `<particles> id_solve`, `id_vector`; `<gravity> mg_bc = robin` | `tracks/core/interfaces/id_solver.md` |
| core/requests-adf (b6041dbc; records bc38aafc merged later as 148a302e) | 7b0fcf27 | tracers (m = 0) on timelike geodesics on every metric; restart keeps the output schedule; excision on analytic metrics; accretion diagnostics; external gravity of the Newtonian mode; common horizon of one pair | corrections act without a switch (`<particles> zero_mass = null` restores the tracer rule of core-v0.3); `<particles> removal_record, acc_nsphere, peri_count, newton_pm_mass, newton_bg_t0`; `<fastflow> punc_pair_a_<n>` | `tracks/core/interfaces/REQUESTS_ADF.md`, `diagnostics.md`, `multi_puncture.md` |
| core/collisions-2 (8c03bc96; records 4c798e7a merged later as e9644451) | f9323185 | collisions that conserve the pair's canonical energy with the metric at each particle; static conformally flat test metric; perturbing radial force | `<particles> coll_energy`; `<problem> metric_kind = static_conformal`; `<particles> perturb_gamma` | `tracks/core/interfaces/collisions.md` section 11, `rng.md` section 6.1, `docs/COLLISIONS.md` |

No branch is left out. Conflicts resolved by hand in the merges: `z4c.cpp`, `z4c.hpp`
(gauge after requests-b), `CMakeLists.txt`, `nrpic.cpp`, `nrpic_io.cpp`, `particles.hpp`
(the three particle branches), `docs/FORMATS.md`, `tracks/core/interfaces/rng.md`
(both rows of the stream table kept). Each side keeps its behaviour: the quick test of
every branch gives, with the merged executable, the bytes of the branch's own executable.

### Behaviour that changes without an option (corrections)

1. Restart files: the 36 bytes of the nine never-set members of `Mesh::mesh_indcs` are
   zero. Byte comparisons of restart files against core-v0.3 differ in these bytes.
2. `Driver::Finalize` no longer advances `last_time` of an output written off its
   schedule at the end of a run: the parameter dump embedded in such final files differs
   in `last_time` lines, and a run continued after a stop at the wall-clock or cycle limit
   writes every scheduled output (core-v0.3 lost one per stop).
3. A particle with m = 0 on the mesh metric is a tracer on a timelike geodesic
   (core-v0.2 and core-v0.3: null). `<particles> zero_mass = null` gives the old rule;
   light rays (m < 0) are not affected.
4. Analytic metrics honour `<particles> alpha_exc` (default -1: off) and remove flagged
   particles.
5. `z4c_linear_wave`: sign of two tensor components for an oblique wave vector, and the
   error routine compares at the final time: an existing oblique input with kx2 != 0
   changes (the upstream tensor was not transverse there).
6. On a card, collisional runs without the new options differ from the core-v0.3 card
   executable at rounding (momenta 2e-14, the same pairs in every step; run
   core-20261119-141059-f3ccf56 of the package); processors are byte-identical.

### Input options (`tracks/core/verify/options_at.py core-v0.3 HEAD`)

61 options added, none removed, no default changed
(`scratch/core/tmp/lead_v04/options_v03_v04.json`); the scan does not see names that
the source builds at run time, added here by reading the source.

- `<outputN>` double_precision
- `<z4c>` waveform_at_new_time, lapse_leak, lapse_leak_alpha, shift_eta_profile,
  shift_eta_mref, shift_eta_width, shift_eta_width_local
- `<gravity>` `mg_bc = robin`, robin_x1, robin_x2, robin_x3
- `<particles>` id_solve, id_residual, id_psi_init, id_tol, id_maxit, id_lin_tol,
  id_lin_maxit, id_mg_tol, id_dump, id_vector, id_vector_residual, id_vector_tol;
  zero_mass; removal_record, acc_nsphere, acc_radius1..4, acc_x1..3, acc_tracker,
  acc_dcycle, peri_count, peri_rmax; newton_pm_mass, newton_pm_x1..3, newton_pm_soft,
  newton_pm_soft_frame, newton_bg_t0; coll_energy; perturb_gamma, perturb_time,
  perturb_tstart, perturb_x1..3
- `<problem>` (z4c_linear_wave) amp_cross, phase_cross; (scalar_field) `id = stochastic`,
  slice_window, slice_k2, slice_delta_pi; (nrpic_cf, type gaussian) comp<c>_p1..3,
  comp<c>_s1..3; (nrpic_geodesic) `metric_kind = static_conformal`, psi0, alpha_amp,
  psi_amp, shift_amp, mode_n1..3
- `<scalar_field>` noise_mode_scale, con_dcycle, dump_metric, dump_constraints,
  dump_magnitudes, dump_noise
- `<fastflow>` punc_pair_a_<n>, punc_pair_b_<n>

### Files and formats added (`docs/FORMATS.md`)

`<basename>-errs.dat` (linear wave); bin output with 8-byte values; `<basename>.sf.con.hst`
and scalar-field dumps of layout NRSFDMP2; `<basename>.idsolve.txt`, `.idsolve.bin`,
`.idvector.bin`; `<basename>.removed.bin`, `<basename>.acc.hst`, a last block of
pericentre counts in snapshots; history columns 32 to 36 of `<basename>.coll.hst` and
collision dumps of version 2 (NRPCOLD2). The particle restart format keeps three
integers per particle.

### Evidence

Byte regression against core-v0.3 on the twelve set-ups of wave 1: PASS (run
core-20261120-221607-4985804). Quick test of every merged branch and the card check:
`RELEASE-v0.4.md`. The capability tests were run by the work packages on the
executables of their branches (run ids in each interface document, journal
`tracks/core/JOURNAL-{bfix,gauge,scalar2,clump,idsolve,dfix,coll2}.md` and READY file,
copied to `scratch/core/exe/core_nrpic_v04/branches/`).

### Known limitations carried into core-v0.4

`tracks/core/stage/G2/OPEN.md` (section of 2026-11-21) and the READY of the published
executables. The most important: no two new capabilities were run together; the
initial-data solver works on uniform meshes on one rank without punctures; clumps with
momentum are Gaussians only; `<fastflow> hmean_tol` acts on the surface integral of the
expansion and silently ends searches in cosmological boxes; the particle module is
single-rank.


## core-v0.3 (tagged; written 2026-11-15 as a proposal): wave-1 capabilities of decision 0010

Proposed tag: `core-v0.3` on commit **609a875** of `core/nrpic` (the last commit that
changes `athenak/src/`; every later commit of this session touches `tracks/core/` only).
Both executables of the regression were built from a `git archive` of 609a875:
`wt/core/.work/build_cpu_609a875/src/athena` (sha256 in
`scratch/core/tmp/lead/exe_sha256.txt`) and `wt/core/.work/build_gpu_609a875/src/athena`.

```
git tag -a core-v0.3 609a875 -m "core-v0.3: collisions, scalar field and stochastic sources, Newtonian mode, Bowen-York punctures, initial data with extrinsic curvature, reproducible random numbers"
git push origin core-v0.3
```

### What is merged (in this order)

| Branch (head) | Merge | Capability | Switch (absent = off) | Interface document |
|---|---|---|---|---|
| core/rng (a6e5c46) | fcc3179 | counter-based random numbers (Philox-4x64-10), bit-identical on processor, card and NumPy twin; test kick | `<job> rng_seed`; `<particles> test_kick` | `tracks/core/interfaces/rng.md`, `docs/RNG.md` |
| core/collisions (ba50bff) | c88804c | relativistic Monte Carlo collisions in the normal-observer frame of each cell; homogeneous static metric for tests (`nrpic_geodesic` `metric_kind = homogeneous`) | `<particles> collisions = true` | `tracks/core/interfaces/collisions.md`, `docs/COLLISIONS.md` |
| core/scalar-field (59c47d7) | 65648c8 | minimally coupled scalar field evolved with Z4c, sources through `Tmunu::tmunu_tot` (with particles), stochastic sources (generic and Mukhanov-Sasaki), restart side file, outputs `sf_phi`, `sf_Pi`, `sf` | a `<scalar_field>` block | `tracks/core/interfaces/scalar_field.md` |
| core/id-extrinsic (6fa6472) | dc93a72 | `nrpic_cf` radial table of format 2 (extrinsic curvature, lapse, shift; optional `# breaks`); expanding-ball generator `problems/ic/make_ball.py` | a table whose header says `# format = 2` | `tracks/core/interfaces/spherical_id_format2.md`, `docs/FORMATS.md` |
| core/multi-puncture (81d4651) | 7c11538 | Bowen-York momentum and spin for any number of punctures of `nrpic_cf`, regular corrections (closed form with background factor, or table), trackers, refined regions and horizon finders per puncture | `comp<c>_p1..3`, `_s1..3`, `_corr`; `<problem> puncture_setup = true` | `tracks/core/interfaces/multi_puncture.md`, `docs/FORMATS.md` (format mp1) |
| core/newton (ce329f5) | 66bd4c3 | Newtonian mode of the particle module: rest-mass deposit, multigrid Poisson solve, kick-drift-kick, comoving coordinates; `MGGravityDriver::SolveSource` | `<particles> pusher = newton` | `tracks/core/interfaces/newtonian_mode.md`, `docs/FORMATS.md` |

Maintainer commits on top of the merges:
- **0f11630** `nrpic_cf`: the curvature of a format-2 table is added to the Bowen-York
  curvature instead of replacing it (the semantic overlap of core/id-extrinsic and
  core/multi-puncture). Verified by test P5 of the lead (run id in `stage/G2/EVIDENCE.md`).
- **609a875** collisions refuse `pusher = newton` (the Newtonian mode keeps the potential
  in the lapse slot that the pair probability reads).

### Input options (`tracks/core/verify/options_at.py 52c44eb 609a875`)

80 options added, none removed. The ten "changed defaults" the scan reports are second
call sites in new opt-in files (`nrpic_puncture_setup.hpp` writes `<fastflow>` and
`<z4c_amr>` parameters only with `puncture_setup = true`; `scalar_field_tests.cpp` reads
`<problem> id` and `omega` for its own generator; `<particles> deposit` defaults to true
also for `pusher = newton`). No default of an existing input changed; the byte
regression below confirms it for twelve existing set-ups.

- `<job>` rng_seed
- `<particles>` collisions, coll_sigma, coll_sigma_model, coll_sigma_w, coll_pmax,
  coll_subcycle, coll_nsub_max, coll_cell_factor, coll_weights, coll_hist_dcycle,
  coll_dump_cycle, coll_budget; test_kick, test_kick_mode, test_kick_key,
  test_kick_sigma, test_kick_prob; newton_expansion, newton_hubble, newton_exponent,
  newton_cfl, newton_mg_tol; `pusher = newton`
- `<problem>` (nrpic_cf) shift, shift_comp, comp<c>_p1..3, comp<c>_s1..3, comp<c>_corr,
  comp<c>_corr_file, corr_background, puncture_setup, puncture_horizons,
  puncture_radius, puncture_level, comp<c>_radius, comp<c>_level; (nrpic_geodesic)
  metric_kind, alpha0, gxx..gzz; (rng_test, scalar_field) test-generator options
- `<scalar_field>` (new block) potential, mass, lambda, mu, v0, vev, v_offset,
  table_file, couple, diss, hist_dcycle, dump_dcycle, dump_dt, noise and its 20
  noise_* options
- outputs `sf_phi`, `sf_Pi`, `sf` (NOUTPUT_CHOICES 154 -> 157)

### Files and formats added

`<basename>.coll.hst`, collision dump; `<basename>.sf.hst`, `.sf.NNNNN.dump`, restart side
file `<restart>.sf`; `<basename>.newton.hst`, restart side file `*.rst.prt.nwt`; radial
table format 2; puncture correction table format mp1 (`docs/FORMATS.md`).

### Evidence

Regression and tests on the merged executables: `tracks/core/stage/G2/REPORT.md` and
`EVIDENCE.md`. The capability tests themselves were run by the work packages on their
branches (run ids in each interface document and journal); the lead reran the quick
ones on the merged executables.

### Known limitations carried into core-v0.3

`tracks/core/stage/G2/OPEN.md` and `tracks/core/RISKS.md`. The most important: the
collision steps raise the energy at the particles' own metric by 1e-9 to 1e-8 per
collision in a potential (cell-frame conservation only); no lapse condition tried for the
expanding ball is free of a lapse front from a sharp surface; the shift damping of the
Gamma-driver is one number for all punctures; the Newtonian mode, the scalar field and
the collisions have no test on refined meshes beyond one smoke run each, and the particle
module is single-rank.
