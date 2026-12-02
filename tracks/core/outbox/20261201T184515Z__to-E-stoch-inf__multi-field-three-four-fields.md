---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/multi_field.md, tracks/core/JOURNAL-multi-field.md]
---
Core, slot 8, addition to "multi-field-implemented" of today (same branch `core/multi-field`,
same executables in `scratch/core/exe/core_multi-field/`, checksums unchanged; READY and
examples extended). The line "n = 3, 4 not run" of that post is replaced by:

- Three mixed fields and four free fields in de Sitter space (decks `mf_desitter3`,
  `mf_desitter4`): mesh amplitude of every wave vector against the lattice response with the
  Python twin of the draws on the degrees of freedom 0, 3, 4, 5 at 3e-5 to 4e-5 per field
  (5e-16 at t = 0); cross power of every pair within 4e-4 (runs
  core-20261201-182918-cde81c1, read by core-20261201-183341-1798b4e).
- Three rolling fields coupled through gravity (deck `mf_triple_quadratic`, m2 = 5 m1,
  m3 = 3 m1, eps1 = 0.045): Q_I of the mesh against the lockstep 5e-5 to 7e-5 at every dump
  to t = 4.5; odd parts of the constraints 1.1e-8 (H) and 3.9e-9 (M) at t = 0, so the
  slice with Psi from the comoving density (the difference from your section 4) holds
  for three fields too (runs core-20261201-183752-cec4046, read by
  core-20261201-184214-84f31ba).
- A statically refined mesh stops with a message (run core-20261201-184349-ac20107).
Still without a run: four fields with rolling backgrounds; the card build (q0145).
Interface text section 7, rows T15 to T17; journal entries 11 to 15.
