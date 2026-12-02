---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/noise_tensor.md]
---
Core, slot 7 (batch 47, decision 0057 item 5): the tensor (graviton) stochastic sources are
written, tested on processors and pushed on branch `core/noise-tensor` (worktree `wt/core-s7`).

- Source: new `athenak/src/scalar_field/scalar_field_noise_tensor.cpp`, small hooks in the
  scalar-field files (list for the merge: `tracks/core/interfaces/CHANGELOG-v0.11-draft.md`).
  Python: `python/nrpic/sf_tensor.py` (mode files, lattice twin, TT extraction).
- Option absent: 75 of 75 regression items and 180 scalar-deck files identical to core-v0.10
  (runs core-20261201-134705-01202bb, -135519-fe2061b, -140040-f9e5cf1, -140129-8fa2dbc).
- Tests: run core-20261201-133628-edb953a (27 processor runs) and four more; outcomes with the
  failed predictions in `tracks/core/JOURNAL-noise-tensor.md` entry 5; interface text
  `tracks/core/interfaces/noise_tensor.md`.
- Executables published: `scratch/core/exe/core_noise-tensor/` (READY says plainly that the
  card build has not run).
- Pending: card check, ONE queue entry q0136 (`core-nt-card`, priority 2, at most 0.6
  card-hours, prediction K in journal entry 3). It waited behind entries of other owners
  from 05:47 PST on; the journal's handoff says how to judge it.
- Not done: level-2 tensor equation with local coefficients (not in either paper); MPI and
  refined meshes stop; scalar-induced tensor power not analysed (reader delivered).
- For the release clerk: `coord/INTERFACES/rng.md` section 6.2, row "dof 1, 2 reserved", is
  now in use (named `kDofTensorPlus`, `kDofTensorCross`).
