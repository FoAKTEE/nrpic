# Journal of source item C1 on Delta: a radiation fluid in `nrpic_cosmo`

Core-role agent (AGENT_RULES.md "Core role on Delta"; orchestrator journal entry 35), worktree
`wt/core-c1`, branch `delta/core-c1` from `delta/port` at release core-v0.14. Owner id of the runs: orch
(the Delta harness registers every run under it). Work order: `tracks/orch/delta/pbh/outbox/
20261204T1535Z__to-core__collapse-leg-DRAFT.md`, section C1, items 1 to 5, tests F1 to F6. Predictions are
written here BEFORE a test runs; outcomes follow, failed ones included; a prediction is never rewritten.
Interface text: `tracks/core/interfaces/fluid_cosmo.md`. Tools and decks: `tracks/core/analysis/fluid_cosmo/`,
`problems/cosmo/flrw_radiation.athinput`.

## 2026-12-04 12:20 CST, entry 0: what was read, and what the draft gets wrong

Read: AGENT_RULES.md (with the deletion rule of 67c865014 and its correction 92938caf9: own temporary files
may be deleted; I delete nothing; `ulimit -c 0` before every run); CLAUDE.md; HANDOFF-DELTA.md sections 3
to 5; tracks/core/HANDOFF.md, RELEASE-v0.14.md; decisions 0083 and 0010; interfaces/cosmo_gauge.md; the
draft; collapse/README.md, radiation_id.py and, on delta/pbh-collapse at 1b611c990, nrcosmo2.py,
linear_transfer.py, scripts/make_c1_inputs.py and the journal note of 12:01. Source at core-v0.14:
`pgen/nrpic/nrpic_cosmo.cpp`, `dyn_grmhd/dyn_grmhd.{hpp,cpp}`, `eos/primitive_solver_hyd.hpp`,
`eos/primitive-solver/{idealgas,reset_floor}.hpp`, `mesh/meshblock_pack.cpp:196-231`,
`coordinates/coordinates.cpp:25-100`, `driver/driver.cpp:105-180, 465-520, 805-900`,
`mhd/{mhd_tasks,mhd_update,mhd_newdt}.cpp`, `outputs/history.cpp:28-70`, `pgen/pgen.cpp:36-120`,
`pgen/dyn_grmhd/dyngr_tov.cpp` (how an upstream generator starts the fluid with Z4c).

Corrections to the draft, each with its evidence (all in the interface text, section 2):

1. **19 arrays, not 20.** The list of C1.2 has 3 + 6 + 6 + 1 + 3 = 19 arrays. Found by the collapse agent
   while writing its writer (its journal, note of 12:01); its `nrcosmo2.py` writes 19 (32 + 152 n1 n2 n3
   bytes). The reader takes exactly 19 and stops on a longer file.
2. **The fluid cannot be run with `<time> integrator = rk4`**, the integrator of every cosmology deck of
   this tree. `MHD::CopyCons` (`mhd/mhd_tasks.cpp:223-231`) copies u0 into the second register in stage 1
   only, and `mhd_update.cpp:80` forms `gam0 u0 + gam1 u1 - beta dt divF`; the four-stage scheme of the
   driver (`driver.cpp:148-179`, RK4()4[2S]) needs `u1 += delta u0` in every stage, which Z4c
   (`z4c_tasks.cpp:170-178`), the scalar field and `hydro` (`hydro_tasks.cpp:170-181`) have and `mhd` has
   not. With rk4 the fluid would be advanced with coefficients that are no Runge-Kutta scheme, silently.
   The generator stops on that combination; fluid runs use rk3 (as every upstream `dyn_grmhd` deck does).
   Consequence for F1: the time integration is of third order, see the prediction.
3. **"Constraints at rounding" in F1 cannot hold for the Hamiltonian constraint.** K and E are advanced
   by separate equations; their difference (2/3)K^2 - 16 pi E is the truncation error of the time
   integrator (the dust test C0 of this tree measured 2.5e-5 and 6.0e-8, cosmo_gauge.md section 4).
   Homogeneity and the momentum constraint can hold at rounding.
4. **"rho a^4 constant to 1e-6" cannot hold with the default tracer**, by the equation of state itself:
   the code's energy density is D + 3p with D a^3 and p a^4 constant, so rho a^4/rho_b = 1 + s (a - 1),
   s = fluid_tracer/fluid_rho_ref: +9.9e-7 at a = 100 with the default s = 1e-8. The radiation part,
   (rho - D) a^4, is the quantity that is constant.
5. **`<coord> a` and `excise = false` are required in a fluid deck** (`coordinates.cpp:47-54`: with a
   dynamical metric and a fluid, `a` is read with GetReal and `excise` defaults to true, which then
   demands `dexcise`, `texcise`). No change of source; the decks carry both lines.
6. **The primitive velocity of `dyn_grmhd` is W v^i (contravariant)** (`dyn_grmhd.cpp:596-598`,
   `primitive_solver_hyd.hpp:238-241`), so "velocity from u_i with the full metric" is
   w(IVX..IVZ) = gamma^ij u_j, with the metric recomputed from the Z4c variables (the one the first
   conserved-to-primitive solve will see).
7. **"Equals rho exactly" is to rounding**, through the module's own equation of state: the generator
   gives the internal energy density rho - D to `ConvertInternalEnergyToPressure`, as the upstream
   generators do, so p = (gamma - 1)(rho - D) in the arithmetic of `idealgas.hpp` for whatever gamma.
8. **Momentum and energy densities of the data differ from the code's by the tracer's share**:
   S_i(code) = (4/3 rho - D/3) W u_i and E(code) = rho (4W^2 - 1)/3 - D (W^2 - 1)/3, against (4/3) rho W u_i
   and rho (4W^2 - 1)/3 in the writer's constraints: a relative 2.5e-9 in the momentum constraint with the
   default tracer. Not removed (the draft fixes rho, not E and S_i); below every truncation error here.

Added beyond the draft (inside the item's file, active only with `<mhd>`):
- stop when `<mhd> dyn_eos` is not `ideal`; stop on rk4 (item 2); stop when psi or rho of the file is not
  positive; stop when `fluid_tracer >= fluid_rho_ref`.
- a history record `<basename>.user.hst` with `<problem> user_hist = true` (minimum, maximum and mean
  lapse, mean and minimum chi, minimum, maximum and mean energy density, mean of rho/chi^2, largest
  Lorentz factor, smallest tracer density). The draft lists such a record as "not asked ... can be read
  from outputs"; without particles there is no per-cycle record of the lapse at all, and F1 and F6 need one.

## 2026-12-04 12:20 CST, entry 1: the implementation as first written (before any build of it)

`athenak/src/pgen/nrpic/nrpic_cosmo.cpp` only. The kernel of release core-v0.14 that fills the ADM
variables is left as it is, inside `if (!fluid)`; the fluid has its own kernel (the same interpolation
with 19 arrays, then the unit determinant and the trace removal in EVERY cell, root cells included, where
it changes values at rounding only). Keys are read only when `<mhd>` exists, so the parameter dump of a
deck without it is unchanged. Order: ADM variables -> ADMToZ4c -> (noise) -> Z4cToADM -> primitives from
rho and u_i with that metric -> ConvertInternalEnergyToPressure -> B = 0 -> PrimToConInit (conserved
variables and E, S_i, S_ij) -> ADMConstraints, which now holds the matter terms.

## 2026-12-04 12:22 CST, entry 2: predictions for the smoke test S0, F1 and F2 (before the first run)

**S0 (smoke).** `problems/cosmo/flrw_radiation.athinput` for 20 cycles on one core starts, prints the
fluid line, ends with status 0. At cycle 0 the Hamiltonian norm of `.z4c.user.hst` is at rounding (below
1e-12 of 16 pi rho = 6) and `rho-mean` = 3/(8 pi) = 0.119366207318921... within 1e-15 relative. The four
stops of the draft and my two (rk4, dyn_eos) each end with status 1 and their message. Refuted by a
start-up failure I did not list, a constraint above 1e-10 at cycle 0, or a stop that does not fire.

**F1.** Deck as it stands: 32^3 cells in eight MeshBlocks, box 1, hubble 1, rk3, Courant 0.25, so
H_0 dt = 1/128, 12672 steps to t = 99 (a = 100). Exact solution: alpha = a = 1 + t up to the tracer.
- P-F1a: runs to t = 99, status 0, no message of the primitive solver; `alpha-max - alpha-min` and
  `rho-max - rho-min` stay below 1e-11 of their means (homogeneity at rounding), `W-max` - 1 below 1e-12.
- P-F1b: alpha sqrt(chi) (the draft's alpha/a) stays within 1e-5 of 1; my number 1e-6.
- P-F1c: `rhoa4-mean`/rho_b - 1 at a = 100 is s (a - 1) = 9.9e-7 from the tracer plus the truncation of
  rk3, which I put at 3 (H_0 dt)^3 = 1.4e-6 within a factor of 5 either way (0.3e-6 to 7e-6). So the
  draft's clause "constant to 1e-6" FAILS as written at this step (predicted). The radiation part
  (rho-mean - D-min)/chi-mean^2 deviates by the truncation alone.
- P-F1d: the same deck with Courant 0.125 has the truncation part of P-F1c and of the Hamiltonian
  constraint smaller by a factor 8 (accepted: 6 to 10). This is the test that the deviation is the time
  integrator and nothing else. If it holds, the clause "to 1e-6" holds for the radiation part at
  H_0 dt = 1/256 or at 1/512.
- P-F1e: Hamiltonian norm relative to 16 pi rho (sqrt(H-norm2)/(16 pi rho-mean)): between 1e-8 and 1e-5
  through the run, largest in the first e-fold; NOT at rounding (correction 3). Momentum norms below 1e-12
  of 8 pi rho.
- P-F1f (tracer): `D-min`/chi-mean^(3/2) constant to the truncation level (the tracer is conserved).
Refuted by: a non-zero status; inhomogeneity above 1e-9; the factor of P-F1d outside 6 to 10; a deviation
of the radiation part above 1e-5 at Courant 0.25.

**F2.** A file NRCOSMO2 with psi = 1, K = -3, alpha = 1, Ahat = 0, gt = delta, rho = 3/(8 pi) (computed
as 3.0*1.0*1.0/(8.0*pi), the generator's expression), u = 0, and the deck of F1 with `id = file`: every
history file equal byte for byte to F1's, and every mesh dump equal after the embedded parameter dump
(which holds `id` and `id_file`). Run to t = 2 (256 steps) in both. Refuted by one differing data byte.
