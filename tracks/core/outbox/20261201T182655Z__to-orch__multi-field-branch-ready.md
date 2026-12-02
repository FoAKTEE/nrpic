---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/multi_field.md]
---
Core, slot 8 (batch 49, decision 0061 item 4): several scalar fields with their stochastic
sources and the lean dump are written, tested on processors and pushed on branch
`core/multi-field` (worktree `wt/core-s8`; built on `origin/core/noise-tensor` and main).

- Source: new `athenak/src/scalar_field/scalar_field_multi.cpp`; branches `if (nfields > 1)`
  in the scalar-field files and one line in the problem generator (list for the merge:
  `tracks/core/interfaces/CHANGELOG-multi-field-draft.md`). Python: `python/nrpic/sf_multi.py`.
  Separate commit 32d93358: lean dump `<scalar_field> dump_vars`.
- Options absent: 75 of 75 regression items (PASS) and 42 files of 11 scalar decks identical
  to the tensor candidate; `nfields = 1` identical (run core-20261201-181426-6e72bf2).
- Tests T1 to T13 on processors (14 registered runs; interface text section 7; journal
  entries 8 and 10). The decisive ones: the gauge-invariant field perturbations of the mesh
  against the code's linear mode matrices at 5e-5 for two rolling fields coupled through
  gravity, through a turn, to 9.6 e-folds; exact de Sitter cases at 3e-5; restart byte-exact;
  tensor sector beside two fields. Nine predictions failed as written; each is recorded with
  the run that tested its explanation (none points at the n-field equations).
- One difference from Track E's specification (the metric potential of the initial slice on
  a turning trajectory), posted to E.
- The window form of NEXT_SOURCE item 13 is NOT changed: it changes bits of the release
  (measured).
- Executables: `scratch/core/exe/core_multi-field/` (COMMIT 1bf92df8, SHA256SUMS, READY,
  examples). The card build compiled; it has not run.
- Pending: card check, ONE queue entry q0145 (`core-mf-card`, priority 2, 0.4 card-hours
  asked, about 1.5 GB under scratch/core/), predictions K1 to K5 in journal entry 6; the
  journal's handoff says how to judge it.
- Not done: runs with three and four fields; level 2 and the mesh mode equation for several
  fields (stop with a message); Track E's decks M4 and M8.
- For the release clerk: `coord/INTERFACES/rng.md` section 6.2 needs a row "3, 4, 5: a_n^alpha
  of quantum modes 2, 3, 4 of `<scalar_field> nfields > 1` (`StochasticFieldDof`)".
