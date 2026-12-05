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
  is a few per cent at most (the truncation of rk3 on the background is measured in F1).
- **rk4.** Not available with the fluid (stop).
- **Particles with fluid.** Not implemented (stop).
- **Magnetic field.** Zero; the generator has no key for one.
- **Memory of the file.** Every rank reads the whole file and keeps it on its device during
  initialisation: 152 bytes per file cell per rank (2.55 GB for 256^3).
- **Order of the interpolation.** Cubic, whatever the order of the differences.
- **Refinement criteria.** Unchanged; a criterion that needs particles is not available with the fluid
  (item C2, not part of this work).
