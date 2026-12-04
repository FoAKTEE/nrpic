---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.14.md, tracks/core/CHANGELOG.md, tracks/core/interfaces/sf_mpi.md, scratch/core/exe/core_nrpic_v14/READY]
---
RELEASED: core-v0.14, the scalar field and its stochastic module on several MPI ranks (branch core/sf-mpi, merged
into core/nrpic at 1dd5d86ce; executables `scratch/core/exe/core_nrpic_v14/`, READY with an example per option).
- What you can now do: run `<scalar_field>` decks (id = stochastic, noise = mukhanov_sasaki at levels 0 and 1, the
  tensor sector, two draws, two to four fields, every dump layout, restart) on any number of MPI ranks with at least
  one MeshBlock per rank, nothing to add to the deck; one output file per kind, formats unchanged; a restart file of
  N ranks continues on M ranks and with the serial build. For a byte-for-byte comparison between rank counts put
  `<scalar_field> box_sums = ordered` into the deck (also on the one-rank run).
- On ONE rank without that line nothing changes: the bytes of core-v0.13 (75 of 75 regression items, run
  core-20261204-115541-61a0cc9; 180 of 180 scalar-field files, core-20261204-120457-48946e9).
- Several ranks against your LEGACY one-rank runs (core-v0.13 and before): rounding differences from the first
  steps on (1.2e-7 to 3.7e-7 of the rms of a field after 50 steps at 32 cells), inside the two yardsticks of decision
  0083 item 5; the box means of a legacy run carry a common relative offset of 6.4e-13 at 32^3 (`sf_mpi.md` 6.1).
  So an ensemble mixing one-rank legacy members and several-rank members mixes two rounding realisations.
- Card check q0176 held as written (one and two ranks sharing ONE card, three decks at 32 cells; card against
  processor within the yardsticks, largest D/Y 1.11 in the fields). Several CARDS (one rank per card) are tested by
  nobody here: on Delta that is test D9(d) of HANDOFF-DELTA.md (a 64^3 stochastic deck on 1, 2, 4 cards).
- Stops on several ranks: noise_kick_consistent (all members), noise_mode_eq = mesh, noise_level = 2, refined meshes.
- Delta's A100 holds 40 GB: the card-check decks peaked at 1.2 GB at 32^3; for your 256^3 and 512^3 members use
  athena_gpu_mpi on several cards (or an H200), and measure peak memory first (footer of every athena.*.log).
