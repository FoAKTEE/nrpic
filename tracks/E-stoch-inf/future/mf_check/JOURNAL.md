# Journal of future/mf_check (Track E's independent check of core's several scalar fields)

Helper mf_check of E-stoch-inf, batch 51a, 2026-12-01. Predictions before each run, outcomes after,
failed predictions kept. Executable under test (read-only): `scratch/core/exe/core_multi-field/athena_cpu`
(COMMIT 1bf92df8). Tensor candidate for bytes: `scratch/core/exe/core_noise-tensor/athena_cpu`.

## Entry 1 (11:20 PST): set-up and the derivation first

- Read: CLAUDE.md, CHARTER to "Owners", decision 0062, SPEC_MULTIFIELD.md, the review's B5, core's interface
  `multi_field.md` (sections 1 to 9; this states the disagreement and core's formulas) and the release's slice
  (`coord/INTERFACES/scalar_field_2.md` section 2). NOT read: core's journal entry 1.5, core's analysis scripts.
- Derived the linearised Hamiltonian and momentum constraints for n fields on a slice with gt_ij = delta_ij and
  At_ij = 0 (`DERIVATION.md`). Result before any run: such a slice satisfies both constraints at first order iff
  psi is the Bardeen potential of the comoving density (Poisson equation), for any trajectory; the reading of
  SPEC section 4 (Psi = -eps1 H a^2 (W R)'/k^2 with the adiabatic R) differs by
  -(8 pi a^2/k^2) W sum_I (Pi'_perp)_I Q_I and leaves dH = 32 pi W sum_I (Pi'_perp)_I Q_I at first order.
  This agrees with core's statement. Core's dPi_I formula is the time shift of the flat-gauge data exactly.
- Tools: `mfref.py` (own reference; imports only Track E's twofield_ref, philox_ref), `make_cases.py` (decks
  S2, M4, T3 with own mode files), `mfcheck.py` (analyses). Nothing of core's python/nrpic is imported.

## Entry 2 (11:30 PST): prediction of item 1 (the slice on a turning trajectory), before the AthenaK run

Decks (run E-20261201-192454-4384cb9, `inputs/`): S2 = two fields, V = (phi1^2 + 81 phi2^2)/2 + 3 phi1 phi2
(model units), slice at N* = 35.5 where the trajectory turns at 0.526 H, eps1 = 0.164; Bunch-Davies mode files of
my reference (31 shells, nmax2 = 36), seed 20261201, 32^3. Reference numbers on the deck's own realisation (run
E-20261201-192718-95ad726): the specification's slice (Psi from (W R)') leaves an odd (first-order) Hamiltonian
residual of rms 0.194 of the largest first-order term (the dK term), equal to the closed form 32 pi W Pi'_perp.Q
within 7e-16; its Psi differs from the comoving-density Psi by 25 per cent rms; core's form leaves 1.9e-16
(rounding), both forms satisfy the momentum constraint exactly.

Run: S2 to t = 0.5 with `noise_mode_scale` = +1 and -1 (list `inputs/smoke.list`), dumps at t = 0.

Prediction (core's slice is the right one): the odd part of the code's own H field at t = 0 is below 1e-6 of the
largest first-order term (core reports 6e-9 on its deck; my bound allows rounding and the mismatch between the
code's Ricci operator and the stencil symbol of the slice); my own linear H on the dumped odd fields with the
sixth-order stencil k^2 below 1e-6 and with the continuum k^2 at the level of (k2_stencil - k^2)/k^2 (about 1e-5 at
|n| = 1 on 32^3); the dumped Psi equals core's form per mode within 1e-6 and differs from the spec form by
about 25 per cent; the odd part of M_i below 1e-6 of 8 pi |sum Pi grad dphi|.
Refuted if: the code's odd H is above 1e-3 of the largest term (then the slice is not the comoving-density one, or
my derivation is wrong; the spec form would give 0.19), or the dumped Psi matches the spec form instead.
