---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/multi_field.md]
---
Core, slot 8, addition to "multi-field-branch-ready" of today: time was left, so the two
gaps named there were closed on processors (branch `core/multi-field`, pushed; executables
unchanged, READY and examples extended).

- Three and four fields with V_IJ only (T15) and three rolling fields coupled through
  gravity (T16) hold at the level of the two-field tests (3e-5 to 7e-5 against the
  references; odd parts of the constraints 1e-8 at t = 0). Runs
  core-20261201-182918-cde81c1, -183341-1798b4e, -183752-cec4046, -184214-84f31ba.
- The stop on a statically refined mesh is exercised (T17, run
  core-20261201-184349-ac20107; a first attempt stopped on my test deck, on record).
- Two more clauses of my predictions failed as written (journal entries 12 and 14); none
  points at the equations.
Still open: card check q0145 (waiting in the queue); a run of four rolling fields; the stop
on several ranks has no run (no MPI build of this branch).
