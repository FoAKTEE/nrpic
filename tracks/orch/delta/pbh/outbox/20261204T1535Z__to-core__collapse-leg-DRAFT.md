---
from: orch
to: core
type: request
status: DRAFT, NOT SENT (scoping of the collapse leg; the orchestrator decides whether and when to send)
needs_reply_by: (to be set when sent)
refs: [tracks/orch/delta/pbh/collapse/README.md, tracks/orch/delta/pbh/techpaper/sections/09-collapse.tex, tracks/orch/delta/pbh/DESIGN.md#71-source-items-for-core-numbering-continues-the-plans-s1-to-s5]
---
DRAFT. Source items for an end-to-end collapse leg of the PBH-abundance program (stretch item S9 (b) of
DESIGN section 7.1, now specified): a radiation fluid on a periodic expanding box with Z4c, started from
gradient-expansion data built from a zeta map, evolved through horizon re-entry to a horizon or to
dispersal. Scoping notes with file and line evidence: `tracks/orch/delta/pbh/collapse/README.md` on
branch delta/pbh-collapse. Priority BELOW S6 (S6 blocks the abundance itself).

What exists and is NOT asked for (read at bb3ec3b9c, release core-v0.13): `dyn_grmhd` coupled to Z4c
through Tmunu (`dyn_grmhd.cpp:412-470`, `z4c_tasks.cpp:51-59`), built whenever a deck has `<mhd>` with
`<z4c>` (`meshblock_pack.cpp:219-230`); the ideal gas with gamma = 4/3 and a tracer rest mass as the
radiation fluid (tested on a shock tube against the exact p = e/3 solution, run
orch-20261204-152922-b95636c: plateau within 3e-4, no change from tracer density 1e-4 to 1e-12);
periodic boxes, refinement, the cosmological lapse options, `<z4c_guard>`, `dt_lightspeed`, the finder in
a periodic box, fluid excision by lapse or by horizon.

## C1 (required). A fluid in `nrpic_cosmo`

Today `pgen/nrpic/nrpic_cosmo.cpp` sets a conformally flat metric from `NRCOSMO1` and leaves the matter to
the particles (`:7-20`). Asked:

1. `<problem> id = flrw` with an `<mhd>` block present: homogeneous radiation, total energy density
   3 hubble^2/(8 pi), at rest, B = 0, then `PrimToConInit`.
2. `<problem> id = file` with a file of magic `NRCOSMO2`: 8 bytes magic, 3 int64 (n1, n2, n3), then arrays
   of n3*n2*n1 doubles, first index fastest, at the cell centres of the root mesh, in this order:
   psi; K; alpha; Ahat_xx, xy, xz, yy, yz, zz (as NRCOSMO1); gt_xx, xy, xz, yy, yz, zz (conformal metric of
   unit determinant, so gamma_ij = psi^4 gt_ij and K_ij = psi^-2 Ahat_ij + (1/3) psi^4 gt_ij K); rho (energy
   density in the fluid frame); u_x, u_y, u_z (covariant spatial components of the four-velocity, W v_i).
   20 arrays. Interpolation onto refined blocks as today (cubic, periodic), then the unit determinant of
   gt_ij restored and the trace of Ahat_ij removed with gt_ij.
3. Keys of `<problem>`: `fluid_tracer` (rest-mass density of the tracer at rho = rho_ref, default 1e-8
   rho_ref), `fluid_rho_ref` (default 3 hubble^2/(8 pi)). Primitives: n = fluid_tracer
   (rho/fluid_rho_ref)^(3/4), pressure rho/3 minus the tracer's share so that the code's total energy
   density n(m_b + 3T) equals rho exactly, velocity from u_i with the full metric.
4. Stops, each with a message: `NRCOSMO2` without `<mhd>`; `<mhd>` with `id = file` and `NRCOSMO1`;
   `<mhd> gamma` not 4/3 within 1e-12 unless `<problem> fluid_any_gamma = true`; particles and the fluid
   together (not needed; say so rather than leave it untested).
5. Absent `<mhd>`: the bytes of the release.

Size: about 250 lines in `nrpic_cosmo.cpp` (the reader and interpolation exist for 9 arrays and become 20;
the fluid block is new). Python writer and the data themselves come from this program
(`tracks/orch/delta/pbh/collapse/`, to be written against `cosmo/ic/nrp_io.py`).

Tests (each with its prediction in core's journal; references supplied by this program):

- F1 homogeneous radiation universe, `id = flrw`, conformal-time lapse, zero shift, 32^3, from a = 1 to
  a = 100: rho a^4 constant to 1e-6, constraints at rounding, alpha/a constant; the same on a card within
  the yardstick of decision 0083.
- F2 the same from an `NRCOSMO2` file holding the homogeneous solution: the bytes of F1.
- F3 a plane wave of zeta of amplitude 1e-3 from this program's writer, start at k/(aH) = 0.05: Hamiltonian
  and momentum residuals of the initial slice fall by 2^p from 32 to 64 cells per wavelength, p the order
  of the stencil; zeta read from chi constant to 1e-4 until k/(aH) = 0.3; density contrast through re-entry
  within 1 per cent of the linear transfer function this program supplies.
- F4 the same wave on a mesh with one static level across the wave: no reflection above the truncation
  level at the level face (fluid fluxes and Z4c both).
- F5 restart exact on one rank.
- F6 a spherical peak of the reference family at an amplitude 20 per cent above threshold, the deck this
  program supplies (root 64^3, four static levels): the finder accepts a trapped surface; 20 per cent
  below: none, and the central lapse returns to the background value. This is the acceptance test of the
  item; it is also the first measurement of the cost per run.

## C2 (conditional, small). The lapse ladder without particles

`<particles_amr> lapse_ratio_<n>` (`particles/nrpic_refine.cpp:79-103`) refines to level n where
min(alpha) < ratio <alpha>; it needs the particle module. Asked: the same ladder as
`<z4c_amr> method = lapse_ratio`, `lapse_ratio_<n>`, `hysteresis` (about 80 lines in `z4c/z4c_amr.cpp`),
because `method = chi` compares with an absolute value and chi falls as a^-2 in every cell of an expanding
box. Not needed if nested static levels about the peak (whose position is known beforehand) prove enough
in F6: decide after F6.

## C3 (in reserve, not asked). A radiation equation-of-state policy

p = e/3 without a rest mass, about 100 lines in `eos/primitive-solver/`. The shock-tube evidence says the
tracer is enough. Asked only if a collapse run shows the primitive recovery failing at the centre.

## Not asked, named so that core can say if they are cheap

- A cosmic-time 1+log lapse with an analytic background, d_t alpha = -2 alpha (K - K_b(t)), and a Gamma
  driver whose coefficients follow the expansion (arXiv:2608.13206 as read by Track A,
  `tracks/A-emd-pbh/gauge/GAUGE.md` section 1). The existing `lapse_kdriver` with the box mean is the
  closest option; whether it suffices for a radiation fluid is what F6 shows.
- A history record of the centre (minimum lapse, maximum rho/rho_b) per cycle; it can be read from
  outputs instead.
- A build of the release with `PROBLEM=dyn_grmhd/dyngr_tov` as a regression of the upstream fluid module
  in this tree (`problems/tests/fluid_tov_z4c.athinput`); none of the eight builds under `.work/` on Delta
  has it.
