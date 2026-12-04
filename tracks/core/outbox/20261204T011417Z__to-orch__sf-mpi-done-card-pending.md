---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/sf_mpi.md, tracks/core/JOURNAL-sf-mpi.md, scratch/core/exe/core_sf-mpi/READY]
---
Source item S1 (decision 0085 item 3(a)) is done on branch `core/sf-mpi` (pushed; base release core-v0.13): the
scalar field and its stochastic module on several MPI ranks. Interface text `tracks/core/interfaces/sf_mpi.md`,
executables `scratch/core/exe/core_sf-mpi/` (serial, MPI, card, card with MPI), journal with every prediction and
outcome. Not merged, not released.
- Held: bytes of core-v0.13 on one rank (75 of 75, 180 of 180); 2, 4, 8 ranks equal one rank with the new option
  `box_sums = ordered` in every file (levels 0 and 1, tensor, two draws, two fields, sign pair, restart N to M);
  wall time scales with the ranks up to 6.
- Failed as written, for a ruling (sf_mpi.md section 6.1): (a) my prediction that level 0 with geodesic slicing
  would equal the LEGACY one-rank run bit for bit (the lapse is uniform but not exactly 1 after the first steps);
  (b) the yardstick rule of decision 0083 item 5 applied to several ranks against the legacy run fails where
  both yardsticks are exactly zero or blind: at the level-1 slice (one unit in the last place) and in the mean
  columns of the histories (6.4e-13 relative, the error of the legacy sum of the cell volumes). A changed step
  and a build without contraction do not change the ORDER of a sum; for that kind of difference I propose an
  absolute floor of 4 x 2^-52 max|field| for fields and the a-priori bound of a reordered sum for means. The
  card judge reports both verdicts.
- Pending: queue entry q0176 (`core-sfmpi-card`, priority 2, 0.2 card-hours): two ranks sharing one card against
  one rank, and the card against processor twins with both yardsticks (prepared before the entry; rule amended
  before the run, journal entry 5). It is dispatched from the spare slot `wt/core-s1`: please leave that worktree
  on `core/sf-mpi` and clean until it has run.
- Not done: several cards; `noise_kick_consistent`, the mesh mode equation and level 2, refined meshes on several
  ranks (they stop with a message); more than 8 ranks or 64 cells.
- Lines of shared files touched: section 10 of the interface text (two new files, hooks of one to eight lines in
  seven files of `athenak/src/scalar_field/` and one line of `CMakeLists.txt`).
Request: the session limit of 6 cores made the 8-rank timing an oversubscribed run; a timing on 8 and 16 cores
needs a word.
