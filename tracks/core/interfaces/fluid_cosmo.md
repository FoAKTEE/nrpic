# Radiation fluid in the periodic cosmology generator (`nrpic_cosmo` with `<mhd>`)

Source item C1 (request `tracks/orch/delta/pbh/outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md`),
branch `delta/core-c1`. Written for the independent checker: what the code does, in which
conventions, where it departs from the request, and what was and was not tested. The working record,
with every prediction and outcome, is `tracks/core/JOURNAL-delta-c1.md`.

Source files: `athenak/src/pgen/nrpic/nrpic_cosmo.cpp` (the generator; everything below unless said
otherwise) and `athenak/src/z4c/z4c_tasks.cpp` (`Z4c::ADMConstraints_`, section 7). Nothing else under
`athenak/src` is changed.

## 1. The switch

The fluid is present exactly when the input has an `<mhd>` block together with `<z4c>`: AthenaK then
builds its GRMHD module on a dynamical metric (`dyn_grmhd`), and `nrpic_cosmo` fills it. There is no
key that turns the fluid on. Without `<mhd>` no new key is read, the release kernel is textually the
one of core-v0.14, and the outputs keep its bytes (section 9).

## 2. What the input must contain

| Block, key | Value | Why |
|---|---|---|
| `<mhd> eos`, `dyn_eos` | `ideal` | the fluid is the ideal gas of the module; another `dyn_eos` stops |
| `<mhd> gamma` | `1.3333333333333333` | radiation; anything farther than 1e-12 from 4/3 stops unless `<problem> fluid_any_gamma = true` |
| `<time> integrator` | `rk3` (or rk2, rk1) | the fluid module has no second register for the four-stage scheme; `rk4` stops |
| `<coord> a` | `0.0` | `coordinates.cpp` reads it without a default when a fluid lives on a dynamical metric |
| `<coord> excise` | `false` unless wanted | its default is `true` in that case |
| `<time> cfl_number` | chosen for the expansion | see section 8, "no step limit" |
| `<problem> id` | `flrw` or `file` | as before |

New keys of `<problem>`, read only with `<mhd>`:

| Key | Default | Meaning |
|---|---|---|
| `fluid_rho_ref` | `3 hubble^2/(8 pi)` | reference energy density of the tracer law |
| `fluid_tracer` | `1e-8 fluid_rho_ref` | rest-mass density of the tracer where rho = `fluid_rho_ref`; must be positive and below `fluid_rho_ref` |
| `fluid_any_gamma` | `false` | accept an ideal gas with another `gamma` in (1, 2) |
| `user_hist` | (AthenaK's) | `true` writes the record of section 6 to `<basename>.user.hst` |

The command line can change a key of the input file but cannot add one (AthenaK's rule): `id_file`,
`fluid_tracer`, `fluid_any_gamma` must stand in the file to be overridden.

## 3. Initial data

**`id = flrw`.** Flat slice, psi = 1, K = -3 `hubble`, lapse 1, zero shift; fluid at rest with
rho = 3 `hubble`^2/(8 pi), computed as `3.0*hubble*hubble/(8.0*M_PI)`; B = 0.

**`id = file`, format NRCOSMO2.** Little-endian:

    8 bytes   "NRCOSMO2"
    3 int64   n1, n2, n3
    19 arrays of n1*n2*n3 float64, first index fastest (index = (k*n2 + j)*n1 + i):
       0 psi   1 K   2 alpha   3..8 Ahat_xx, xy, xz, yy, yz, zz
       9..14 gt_xx, xy, xz, yy, yz, zz   15 rho   16..18 u_x, u_y, u_z

The file is 32 + 152 n1 n2 n3 bytes. The request says "20 arrays" after listing these 19; that is a
miscount (found first by the collapse agent). A twentieth array stops the run, as does a short file.
Values sit at cell centres x = x1min + (i + 1/2) dx of a mesh that covers the root box.

Meaning: gamma_ij = psi^4 gt_ij; K_ij = psi^-2 Ahat_ij + (1/3) psi^4 gt_ij K; alpha the lapse;
rho the energy density in the fluid's rest frame; u_i = W v_i, the spatial covariant components of the
four-velocity (W the Lorentz factor seen by the normal observers). The shift starts at zero.

**File mesh.** (n1, n2, n3) must be the cell numbers of the root mesh, each times a power of two
(2^p, p >= 0, separately per direction, at most 16384 cells). This departs from the request ("the
arrays are on the root mesh"): the collapse agent measured that a peak given on a 64^3 root and
interpolated to the fourth level starts with a Hamiltonian residual of 8 to 16 per cent of the local
source, and 0.6 per cent from a 256^3 file; the orchestrator adopted the change on 2026-12-04.

**Interpolation.** For every cell of every MeshBlock (ghost cells included), in units of the file's
cells: where the cell centre is one of the file's centres the file's value is taken without arithmetic;
elsewhere a tensor-product cubic Lagrange interpolation over the 4 x 4 x 4 nearest file cells, periodic.
With the file on the root mesh, root cells take file values and refined cells are interpolated (as the
release does for NRCOSMO1). With a finer file, no root cell is a file centre (its centre is a corner of
file cells), so every cell is interpolated, at mid-points on the root.

**After the interpolation, in every cell:** gt_ij is divided by det(gt)^(1/3); Ahat_ij loses its trace
with respect to that gt (Ahat_ij -= gt_ij gt^kl Ahat_kl / 3); then the ADM variables are formed as
above. The Z4c variables follow from the ADM variables by the module's own conversion. psi and rho
must be positive in every file cell (stop otherwise).

## 4. The fluid variables

`dyn_grmhd` carries a rest-mass density, which radiation does not have. The generator gives the fluid a
tracer:

    D = fluid_tracer (rho / fluid_rho_ref)^(3/4)      (exponent 1/gamma for another gamma)
    internal energy density = rho - D,  pressure p = (gamma - 1)(rho - D)

so that the code's energy density in the fluid frame, D + p/(gamma - 1), is rho. "Exactly" in the
request is met to rounding: the pressure is obtained from the internal energy through the module's own
equation of state (`ConvertInternalEnergyToPressure`), and the minimum and maximum of rho read back in
the homogeneous case are one unit in the last place from the input. The exponent makes the entropy per
tracer uniform, so the tracer follows the fluid adiabatically (D a^3 constant in the background).

Primitive variables as the module stores them: `w0(IDN)` = D, `w0(IVX..IVZ)` = W v^i = gamma^ij u_j
(contravariant, with the interpolated metric of the same cell), `w0(IPR)` = p. B = 0 on faces and in
cells. The conserved variables and the matter source of Z4c come from the module's `PrimToConInit`.

Consequences of the tracer the checker should expect:
- The fluid is not pure radiation: p/rho = (1/3)(1 - D/rho). In the background
  rho a^4 / rho_i = 1 + s (a - 1) with s = `fluid_tracer`/`fluid_rho_ref` (1e-8 by default): +9.9e-7 at
  a = 100. The request's "rho a^4 constant to 1e-6" from a = 1 to 100 cannot hold with the default; it
  holds for the radiation part (rho - D) a^4.
- The Eulerian energy density and momentum density differ from those of pure radiation with the same
  rho and u_i by -(D/3)(W^2 - 1) and -(D/3) W u_i: relative 2.5e-9 by default, zero for a fluid at rest.
- The module's history column `tot-E` is the volume integral of the conserved tau = E sqrt(gamma) - D
  sqrt(gamma), not of rho.

## 5. Stops (each: one message, status 1, before the first step)

| Combination | Message begins |
|---|---|
| NRCOSMO2 file, no `<mhd>` | `... has the format NRCOSMO2 (metric and fluid), but the input has no <mhd>` |
| `<mhd>`, `id = file`, NRCOSMO1 file | `... has the format NRCOSMO1, which holds no matter: with an <mhd> block` |
| `<mhd> gamma` not 4/3 within 1e-12, `fluid_any_gamma` not set | `<mhd> gamma = ... is not 4/3 within 1e-12` |
| `<mhd>` and `<particles>` | `<mhd> and <particles> together` |
| `<time> integrator = rk4` with `<mhd>` | `<time> integrator = rk4 with <mhd>` |
| `<mhd> dyn_eos` not `ideal` | `<mhd> dyn_eos must be ideal` (not exercised by a test) |
| a twentieth array | `... holds more than the 19 arrays of NRCOSMO2` |
| short file | `... is truncated` |
| cell numbers not root times 2^p | `... each number must be that of the root mesh times a power of two` |
| psi or rho not positive in a file cell | `... psi and rho must be positive in every cell` |
| `fluid_tracer` >= `fluid_rho_ref`, or either not positive | `<problem> fluid_tracer must be below fluid_rho_ref` |

The first four are the request's; the rest are additions.

## 6. The history record (`<problem> user_hist = true`, file `<basename>.user.hst`)

Columns after time and dt: `alpha-min`, `alpha-max`, `alpha-mean`, `chi-mean`, `chi-min`, `rho-min`,
`rho-max`, `rho-mean`, `rhoa4-mean` (mean of rho/chi^2), `W-max`, `D-min`. rho = D + p/(gamma - 1) from
the primitives. Means are weighted with the coordinate volume of the cells (not the proper volume),
over all MeshBlocks; on a refined mesh coarse cells under fine ones do not exist in AthenaK, so nothing
is counted twice. The means are sums and carry their rounding (5e-13 relative on 32^3 cells).

## 7. Constraint diagnostic with a fluid (`z4c_tasks.cpp`)

AthenaK evaluates the constraints at the end of a step with the matter source that is in memory. The
fluid module computes that source at the head of every stage, so at the end of an rk3 step it is the
source of the state half a step back, against the geometry of the new time. In an expanding universe
the Hamiltonian norm then reads 2 H dt of the source (1.4e-2 of 16 pi rho at H dt = 1/128, measured)
whatever the true violation. `Z4c::ADMConstraints_` now recomputes the source at the new time level
first when the fluid is present and neither particles nor a scalar field are. The evolved variables do
not change (the next step computes the same source again at its head; checked digit for digit on the
smoke case). This is a change for every `dyn_grmhd` run with Z4c, not only for `nrpic_cosmo`: their
constraint outputs and history norms change, their evolution does not.

## 8. What it does not do

- **No step limit by the expansion rate.** Without particles the step is the Courant number times the
  finest cell. A box whose cells are wide in Hubble times integrates the background badly without a
  word: at Courant 0.25 the F3 box would take H dt = 0.98. Choose `cfl_number` so that H dt at the start
  is a few per cent at most, and less for a long run (section 10).
- **rk4.** Not available with the fluid (stop).
- **Particles with fluid.** Not implemented (stop).
- **Magnetic field.** Zero; the generator has no key for one.
- **Memory of the file.** Every rank reads the whole file and keeps it on its device during
  initialisation: 152 bytes per file cell per rank (2.55 GB for 256^3).
- **Order of the interpolation.** Cubic, whatever the order of the differences.
- **Refinement criteria.** Unchanged; a criterion that needs particles is not available with the fluid
  (item C2, not part of this work).

## 9. What was tested, and what was not

Every prediction was written before its run; the journal has them with the refuted ones. Run ids are
directories under `scratch/orch/` with manifests under `tracks/orch/runs/`.

| Test | What ran | Outcome | Runs |
|---|---|---|---|
| Stops and keys (S0) | 16 input cases, processor build | every stop of section 5 except `dyn_eos`; accepted cases start | orch-20261204-184353-44b61a9 (first attempt -183610-7b8daa8 failed on my test decks) |
| Bytes without `<mhd>` | serial processor build against the core-v0.14 build: nine release decks (46 files) and `id = file` with NRCOSMO1, uniform and with one static level (21 files) | all files identical | orch-20261205-002538-d5ad765, -003146-4277e11, -002851-28b441b |
| F1, homogeneous radiation | 8^3, one MeshBlock, a = 1 to 100, H_0 dt = 1/128 and 1/256, processor; the first on a card | third order in the step. At 1/128: alpha sqrt(chi) - 1 = -9.4e-5, radiation part of rho a^4 off by 1.6e-7, Hamiltonian norm 1.8e-4 of 16 pi rho at a = 100 and growing as a^2.5, momentum norm 1e-13. Card against processor: 1e-14 (yardsticks 4e-12 to 2e-11) | orch-20261205-002553-560a55e, -004258-dee0b5f, -004538-f4891d5 (damping 0.5), -005459-726c1e9, -005909-ea2b419 (card), -010044-b96c41e |
| F2, file against `id = flrw` | 32^3, 64 steps, homogeneous NRCOSMO2 file | 14 output files identical (11 after removing the parameter dump) | orch-20261205-002620-7e0257f |
| F3, plane wave | (32, 8, 8) and (64, 8, 8) cells, to k/(aH) = 6; 32 cells at half the step; 64 cells at half the step to k/(aH) = 3 | initial constraints converge at the order of the differences (ratio 15.96 with three ghost cells, 60 with four). The contrast converges at second order: 2.7 per cent off the table at 32 cells per wavelength, 0.7 at 64. The 1 per cent clause holds only at 64 cells with H_0 dt = 0.02 | orch-20261205-002559-1f56840, -005147-1a3e5c9, -005652-24a18b2, -011527-c9663a0 |
| F4, the wave across a static level | 6 ranks, 18 MeshBlocks | as the uniform 32-cell run within 0.7 per cent; asymmetric part 4e-5 of the wave; the harmonic measure I planned is not valid on two cell sizes | orch-20261205-004028-eb71c76, -011711-6e406fc |
| F5, restart | 40 steps against a restart at cycle 18, one rank | 40 of 40 files identical | orch-20261205-002613-ae7e468 |
| F6, collapse of a peak | four card runs (1.2 and 0.8 delta_c, 256^3 and 64^3 files), 288 MeshBlocks, t = 0 to 60 | above: lapse ratio to 0.027, a trapped shell on the axis from t = 58, **no surface accepted by the horizon finder**; below: lapse ratio back to 0.92, nothing trapped. 9 minutes and 13 GiB per run | orch-20261205-010120-9a8be80, -011023-5ad6e63, -011033-3bf5dac, -011045-e8c2750, analysis -012010-35087dd; start on processors -005011-c3a5340 |

Not tested, so not claimed:
- byte identity without `<mhd>` for the MPI build and the card build (serial processor build only), and
  for the release decks `dep` and `os` (their inputs are not on this machine);
- the stop for `dyn_eos`;
- homogeneity across MeshBlocks over a long run (F1 ran on one MeshBlock; the 32^3 run on a card is in
  the queue as `12-c1-2-f1-card32`);
- a restart of a run on more than one rank, or on a refined mesh;
- another `gamma` (`fluid_any_gamma`) beyond its start;
- the fluid inside a horizon for any length of time (the F6 runs end two time units after the first
  trapped slice; the continuation to t = 90 is in the queue as `12-c1-5-f6-a256-ext`), and fluid
  excision (`<coord> excise = true`).

## 10. For whoever sets up a run

- **Step.** The background's error is third order in H_0 dt and grows with a: at H_0 dt = 1/128 the
  lapse is 1.6e-4 behind at a = 100, at 0.039 it is 1.2 per cent behind at a = 120. Raising
  `damp_kappa1` from 0.02 to 0.5 moves the error from the lapse to the Hamiltonian norm and back; it
  does not remove it. Halve the step to gain a factor 8.
- **Resolution.** The fluid and its coupling are second order. A wave needs 64 cells per wavelength
  for 1 per cent on the density contrast through horizon entry, 32 give 2.7 per cent.
- **Static regions.** AthenaK refines every MeshBlock a `<refined_regionN>` touches (the block is
  `<refined_regionN>`, not `<refinementN>`), then the neighbours for the 2:1 rule. Regions that cut
  through MeshBlocks give many more blocks than their volume suggests (1856 where 687 were expected).
  Put the edges on block faces.
- **`<z4c> excise_chi = 0.0`.** Without it the constraint history is all zeros once chi < 1/16
  everywhere (a > 4).
- **Horizon finder.** With the settings of the F6 deck it does not converge at a of order 60 (section
  9). A trapped surface of a spherical run can be read from an axis slice:
  `tracks/core/analysis/fluid_cosmo/f6_analyse.py`.
- **Constraint history with a fluid** is meaningful only from this branch on (section 7).
