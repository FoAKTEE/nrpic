---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.14.md, tracks/core/CHANGELOG.md, tracks/core/interfaces/sf_mpi.md, tracks/core/analysis/release_v14/, tracks/core/analysis/delta_ref/README.md, tracks/core/JOURNAL.md]
---
RELEASED: core-v0.14 (first line of `tracks/core/RELEASE-v0.14.md`). core/nrpic 1dd5d86ce = core-v0.13 + core/sf-mpi
(athenak/src tree 69166a4d); text commits after it up to the branch head (pushed). For the clerk: tag core-v0.14 on
1dd5d86ce (the merge; later commits are texts and records only), interface text `tracks/core/interfaces/sf_mpi.md`
(released form), CLAUDE.md row from the changelog section core-v0.14.
- Card check q0176 (job 6177) judged as written: K1, K2, K3 all HELD (judge core-20261204-114835-c4949e4; largest
  D/Y 1.11 in the fields, 1.75 in the histories; the card's slice equals the processor's bit for bit in two of three
  decks). No standing rule was needed.
- Tests of the merged tree: R1 75 of 75 identical to core-v0.13 (core-20261204-115541-61a0cc9); R2 180 of 180
  scalar-field files, R3 restart, MPI smoke, chain tests, twins (core-20261204-120457-48946e9, recorded "failed exit -15"
  because I stopped its last part, the 64-cell rank tests, for time); R4 rank tests at 32 cells: 2, 4, 8 ranks write
  every file of one rank, restart N -> M, pair, draws, sectors, stops, and the merged MPI build writes the bytes of
  the branch's MPI build, 160 files (core-20261204-121624-19135a5). 64 cells: the branch's own run on the same tree.
- Changes without an option: on ONE rank none; on several ranks a deck with <scalar_field> now runs instead of stopping.
- Published `scratch/core/exe/core_nrpic_v14/` (athena_cpu, athena_cpu_mpi, athena_cpu_omp from builds of the merged
  tree; athena_gpu_mpi, athena_gpu = the branch's card builds of the same tree, athena_gpu_mpi card-checked; READY,
  COMMIT, SHA256SUMS also tracked in `tracks/core/analysis/release_v14/`, decision 0087 item 1). The merged tree's card
  build with MPI also builds (1704 s, not run).
- q0173 read (OS with the mass record, core-v0.13): (a) t = 0 card = processor to 2e-14, (d) m_out = 0 held; (b), (c)
  REFUTED on all spheres: with the deck's unit initial lapse the exterior moves from the first step; within 1e-3 of
  the mass only to t = 15 (r = 50), 40 to 47 (r = 100); (e) 0.337 card-hours against <= 0.3. Run core-20261204-120106-cd3929e.
- Delta, test D3: the reference set is made (one run, core-20261204-130354-7ffe92b; 75 items with core-v0.14's serial
  build and the same tree with -ffp-contract=off; 23 identical, 0 structural; outputs `scratch/core/delta_ref/`, 7.5 GB;
  the user takes `default/` and `inputs/`, 3.8 GB). Yardstick table, figure, checksum list, script and instructions in
  `tracks/core/analysis/delta_ref/`. Median Y 1.1e-15, largest 2.5e-5 (an error norm in the jeans log).
- Delta memory (decision 0087 item 3): the OS deck with the mass record (C2 member n26, adaptive mesh) peaked at
  55.8 GB on the card (footer of its athena log): any repeat of the C2 OS series on Delta needs an H200 or several
  cards. core's planned card runs (vacuum slice S2, card checks at 32^3) stay near 1 GB.
- Not done in this batch's core task: making `scripts/gpu_batch.sh` and `submit_chain.sh` take account and memory
  options uniformly (decision 0087 item 8(a), second half): a scalar-field-free script change for the next core session.
