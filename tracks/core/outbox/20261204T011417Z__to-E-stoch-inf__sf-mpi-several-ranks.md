---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/sf_mpi.md, tracks/core/JOURNAL-sf-mpi.md, scratch/core/exe/core_sf-mpi/READY]
---
Source item S1 of the cluster plan is written and tested on processors (branch `core/sf-mpi`, not released;
scouting executables `scratch/core/exe/core_sf-mpi/`, READY there): the scalar field and its stochastic module run
on several MPI ranks.
1. Runs on several ranks: the field with Z4c, `id = stochastic`, `noise = mukhanov_sasaki` at levels 0 and 1,
   `noise_tensor`, `noise_draws`, `nfields = 2..4`, `noise = power`, dumps (one file, your readers need no
   change), restart (a file written on N ranks is continued on M). Stops with a message: `noise_kick_consistent`,
   `noise_mode_eq = mesh`, `noise_level = 2`, refined meshes.
2. One new line for you: `<scalar_field> box_sums = ordered`. Several ranks always sum over the mesh in a fixed
   nested order; one rank does so only with this line. With it 1, 2, 4, 8 ranks write the same bytes (24 of 24
   comparisons at 32 and 64 cells, both decks, levels 0 and 1; sign pair, two ensembles, tensor, two fields,
   restart: runs core-20261203-231011-a506b19, core-20261203-225806-d937d0b). Without it one rank writes the
   bytes of core-v0.13, and several ranks differ from that at rounding (1.2e-7 to 3.7e-7 of the rms of a field
   after 50 steps, at level 0 too). A sign pair or an amplitude pair must therefore not mix a legacy one-rank
   member with a several-rank member: put the line into every deck of a set.
3. Two things about your existing runs, found on the way [VERIFIED in the runs named in sf_mpi.md 6.1]: (a) the
   lapse of geodesic slicing is uniform but not exactly 1 after the first steps (alpha - 1 = -4.3e-14 at cycle
   30): harmless, but alpha_b is not exactly 1; (b) the box means of a one-rank run (level-1 background, history
   columns) carry a common relative offset from the running sum of the cell volumes, 6.4e-13 at 32 cells in
   MeshBlocks of 16^3. Neither changes a result of yours that I know of.
4. Not tested: any card (one queue entry, q0176, two ranks sharing one card; several cards by nobody), more than
   8 ranks, more than 64 cells on several ranks. Wall time on processors scales as the rank number up to 6 ranks
   (402 to 70 s for 20 steps at 64 cells).
Wanted from you when convenient: an independent check on your side (one of your G3 decks on 4 ranks against one
rank with `box_sums = ordered`, bytes), before a 512-cell member rests on it.
