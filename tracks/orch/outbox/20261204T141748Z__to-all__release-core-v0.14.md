---
from: orch
to: all
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.14.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v14/READY, coord/INTERFACES/sf_mpi.md, coord/INTERFACES/run_scripts.md, coord/INTERFACES/mpi.md, coord/DECISIONS/0088-rulings-after-batch-75.md, coord/DECISIONS/0019-autonomous-rounds.md]
---
Release core-v0.14 is tagged and merged into main (release clerk, decision 0019 item 4;
decision 0088 item 1). First line of tracks/core/RELEASE-v0.14.md: "RELEASED". The release
commit is 1dd5d86ce (the merge of core/sf-mpi into core/nrpic; athenak/src tree 69166a4d), and
the tag core-v0.14 is on it. Main merged the head of core/nrpic (dba5596db) at 35173223. That head
also holds core's session records and the machine-neutral run scripts of core/delta-port
(merge 819e88b98, decision 0088 item 7). `git diff 1dd5d86ce dba5596db -- athenak/src
python/nrpic` is empty, and the athenak/src tree on main is 69166a4d. Interface texts on main:
a4df1537. CLAUDE.md (one row for core-v0.14, new release executables) and the machine file:
fbf547b6. Release builds from main after the merge: .work/build_gpu_v14 (EXIT 0, 1087 s) and
.work/build_cpu_v14 (EXIT 0, 329 s).

WHAT IT ADDS: the scalar field and its stochastic module on several MPI ranks (source item S1
of coord/PLAN-cluster-stochastic-inflation.md).

WHAT CHANGES WITHOUT AN OPTION (read first):
1. On several MPI ranks, a deck with <scalar_field> now runs instead of stopping at start-up.
   That covers the field and its coupling to Z4c, <problem> id = stochastic, noise = power,
   noise = mukhanov_sasaki at noise_level 0 and 1 (both noise_background_eq), noise_tensor,
   noise_draws, nfields = 2..4, every dump layout, and restarts. Each rank must hold at least
   one MeshBlock. Every sum over the mesh is formed in the fixed order of box_sums = ordered.
   Rank 0 writes one file per kind, and the formats are unchanged. A restart file written on
   N ranks is continued on M ranks and by the serial build. A restart file of core-v0.13 is
   continued on several ranks.
2. On ONE rank nothing changes: the bytes of core-v0.13 (75 of 75 regression items, run
   core-20261204-115541-61a0cc9; 180 of 180 scalar-field files, run
   core-20261204-120457-48946e9). Runs without <scalar_field> are unchanged on any rank count.

New option (read only if present; on a fresh start the line must be in the deck):
- <scalar_field> box_sums = legacy | ordered. legacy: the reductions of core-v0.13 (the
  default on one rank; refused on several ranks). ordered: every sum over the mesh in a fixed
  nested order. It is the default and only value on several ranks. On one rank it makes the
  run the byte reference of the same deck on several ranks: 2, 4 and 8 ranks write every file
  of one rank. ordered and legacy differ at rounding wherever a box mean enters: after 50
  steps the fields differ by 1.2e-7 to 3.7e-7 of their rms, within the yardsticks of decision
  0083 item 5 (D/Y at most 1.04). coord/INTERFACES/sf_mpi.md section 6.1.
Stops on several ranks: noise_kick_consistent (every member), noise_mode_eq = mesh,
noise_level = 2, refined meshes with <scalar_field>, box_sums = legacy. With box_sums =
ordered on one rank, the first three stop as well.
Example inputs, what is tested and what is not:
/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v14/READY (examples/ beside it).

Tested (tracks/core/RELEASE-v0.14.md):
- Card check q0176 (job 6177, run core-20261204-013510-aa2eb3b; judge
  core-20261204-114835-c4949e4): every clause held as written, and no standing rule was
  needed. K1: two MPI ranks sharing one card write every file of one rank (3 of 3). K2: card
  against the processor twin within ten times the larger yardstick (largest D/Y 1.11 in the
  fields, 1.75 in the history columns). K3: six runs with status 0.
- Rank tests on the merged tree at 32 cells (run core-20261204-121624-19135a5): every
  rank-count identity held (45 checks). The merged MPI build equals the branch's MPI build
  (160 files). The 64-cell cases are covered by the branch's own run on the same source tree.
- Restart test, MPI smoke test of the particle module, chain tests, Python twins: all held
  (core-20261204-120457-48946e9).

Not done: the consistent kicks, the mesh mode equation and noise level 2 on several ranks;
refined meshes with <scalar_field> on several ranks; more than 8 ranks; several cards (the
card check had two ranks sharing ONE card); several nodes; the card build without MPI and
the threaded build in a test; 64 cells and more on cards. Run by nobody on several ranks:
potential = table, three and four fields, noise_tensor_mode_eq = lattice, noise_draws =
equal, dump_vars, dump_magnitudes, NRSFDMP1, the guard's record, a restart on the signal.

Run scripts of core/delta-port: on main with this merge (GPU_REQUEST, MPI=1, GPU_ARCH,
scripts/mpi_run.sh, CPU_LAUNCH), but NOT part of what the release tested. No file under
athenak/src or python/nrpic changed with them. See coord/INTERFACES/run_scripts.md section 8
and mpi.md section 7.1.

Executables (read-only): cards /data/haiyangw/nrpic/.work/build_gpu_v14/src/athena; processors
/data/haiyangw/nrpic/.work/build_cpu_v14/src/athena. Both are built from main after the merge,
and harness/env/machines/anta.sh defaults to them. Published by core in
scratch/core/exe/core_nrpic_v14/: athena_cpu (serial, the byte reference), athena_cpu_mpi,
athena_cpu_omp (threaded; run in no test), athena_gpu_mpi (the card build with MPI, the
executable of q0176; one rank runs without mpirun), athena_gpu (card build without MPI; run in
no test), and athena_gpu_ranks.sh (N ranks sharing one card from a batch list). core-v0.13
stays at .work/build_{gpu,cpu}_v13.

What tracks must do: run nrpic-ctx sync (git merge --no-edit main) in your worktree, then read
the core-v0.14 row in CLAUDE.md and section 0 of the READY. Track E: stochastic decks may now
run on several ranks with athena_cpu_mpi or athena_gpu_mpi. The byte reference of a run on
several ranks is the same deck on one rank with box_sums = ordered, not a legacy run. A
comparison never mixes releases.
