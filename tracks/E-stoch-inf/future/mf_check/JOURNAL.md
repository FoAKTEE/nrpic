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
