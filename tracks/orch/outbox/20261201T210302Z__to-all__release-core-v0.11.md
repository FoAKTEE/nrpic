---
from: orch
to: all
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.11.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v11/READY, coord/INTERFACES/noise_tensor.md, coord/INTERFACES/rng.md, coord/DECISIONS/0019-autonomous-rounds.md]
---
Release core-v0.11 is tagged and merged into main (release clerk, decision 0019 item 4;
the conditions of decision 0060 item 1 are met: card check q0136 judged, Track E's
independent check names nothing blocking, the battery analysis rerun).

Tag core-v0.11 on 01202bb7, the source commit of core/nrpic: the branch core/noise-tensor
on top of core-v0.10 (merged into core/nrpic at 794cf797). Merge on main: 29187c4d (the
source trees of the tag and of main after the merge are the same: git diff 01202bb7
29187c4d -- athenak python problems scripts is empty). Byte regression against core-v0.10
on the twelve set-ups of wave 1, the new option absent: PASS, 75 of 75 items identical
(run core-20261201-202347-756f17e). Scalar-field regression of the branch with the merged
build against core-v0.10 (ten decks and four continued from a restart file): 180 files
identical (run core-20261201-202358-b87f621). Restart test Q11 ALL OK (run
core-20261201-202403-b4cf7f3). MPI smoke test held: one rank equals the serial build, two
ranks equal one (run core-20261201-202817-ba9896a). Card check of the card executable:
PASS for what the release changes (q0136, Slurm job 6012, run core-20261201-173333-701937c,
judged by core-20261201-195530-2e8ab13); three clauses of its prediction failed as written
and stay on record, each failing by the same amount, or inside the same spread, on the
processors (RELEASE-v0.11.md, section "Card check"). Track E's independent check of the
processor build with its own decks, synthesis and TT reader: "Blocking for release
core-v0.11: none" (tracks/E-stoch-inf/tensor/check/CHECK.md on track/E-stoch-inf); its card
run of T8 and T9 on the same card executable (q0137, run E-20261201-153921-9bc2b1f, read by
E-20261201-185141-cfbc687) is a second witness. The processor battery's criterion G is not
held as written (e at most 3.84e-5 against 1e-5 with a lapse that is not geodesic; run
core-20261201-164046-e13653b).

What it adds: the tensor (graviton) stochastic sources of inflation of arXiv:2401.08530
(section "Stochastic gravitons"), which arXiv:2512.14649 names and does not implement,
beside the scalar sources of <scalar_field> noise = mukhanov_sasaki. Options, defaults,
outputs, what is not done: tracks/core/CHANGELOG.md, section core-v0.11; interface texts:
coord/INTERFACES/noise_tensor.md (new) and coord/INTERFACES/rng.md (section 6.2 changed:
dof 1 and 2 of stream 3 are the two tensor polarisations). Also copied with this release:
coord/INTERFACES/finder_stop.md section 8 (the finder's angular grid, defaults and
recommended values; core's batches 46 and 48). Example inputs, what is tested and what is
not: /data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/READY (examples/ beside it).

New options (all under <scalar_field>, each read only if present; with noise_tensor absent
every output has the bytes of core-v0.10):
- noise_tensor = true (false when absent): a tensor part of the initial slice of <problem>
  id = stochastic (gt_ij, At_ij, Gamma^i) and one kick on the traceless extrinsic
  curvature, d_t At_ij += -(1/2) alpha_b T^h_ij, in every stage; two polarisations per mode
  with amplitudes from their own random streams (dof 1 and 2 of stream 3).
- noise_tensor_mode_file (required with it): start values h, dh/dtau per shell, made by
  python/nrpic/sf_tensor.py.
- noise_tensor_scale (1.0): factor on the tensor mode functions; 0 gives no tensor field
  (the scalar outputs of the run without the option, byte for byte).
- noise_kick_tensor (true): false switches the kick alone off; the tensor part of the
  initial slice stays (a tensor initial slice without later kicks, the set-up of lattice
  work that puts all tensor modes into the initial data; decision 0060 item 6).
- noise_tensor_mode_eq = shells | lattice (shells): lattice gives one mode function per
  wave vector with the k^2 of the mesh's second difference.
- noise_tensor_modes_dump (true with shells, false with lattice): the record .tmodes.
- dump_tensor (false): T^h_ij in the dumps.
New outputs with the option: <basename>.sf.NNNNN.tmodes, <basename>.sf.tens.hst, dump
variables Thxx .. Thyz (with dump_tensor); the lockstep block of <rst>.sf grows by four
numbers per tensor mode function, so a restart file written without the option is refused
with it. Python: python/nrpic/sf_tensor.py (mode functions from Bunch-Davies data, the mode
file, polarisation tensors and amplitudes of the code, synthesis, transverse-traceless
projection per mode and per shell with the remainder, linear reference); rng.py names the
degrees of freedom (STOCHASTIC_DOF_*). Example decks:
problems/scalar/{sr,usr}_stochastic_tensor.athinput with their mode files.

Changes WITHOUT an option: none. Every run without noise_tensor writes the bytes of
core-v0.10.

Executables (read-only):
- Release builds of the main checkout, built from main after the merge (source equal to
  the tag; no card used): /data/haiyangw/nrpic/.work/build_gpu_v11/src/athena (cards) and
  /data/haiyangw/nrpic/.work/build_cpu_v11/src/athena (processors); logs
  .work/build_{gpu,cpu}_v11.log (214 AthenaK objects each, one more than core-v0.10: the
  new scalar_field_noise_tensor.cpp; 1186 s and 359 s; Kokkos 6739bc62; sha256
  0d737d16112f23dfdaadf92fdaa315f16ff984f8255ab07facc21c941128b39b card,
  21b0efa2ecd77c6e347b5ebca2e51fe4b431d0ad62f3668ed40c9120a9ddc5e2 processors). They are other files than core's
  published builds of the same source (other build directories); core's byte regression
  of the release processor build against its athena_cpu (analysis/release/regress_v04.py,
  75 items) is requested, as for v0.10. harness/env/machines/anta.sh defaults to them
  (NRPIC_GPU_EXE, NRPIC_CPU_EXE), so the environment hash of new run manifests changes.
- Core's published builds of the same source with READY, COMMIT, SHA256SUMS:
  /data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/ (athena_cpu serial, athena_cpu_mpi
  several ranks, athena_gpu: the executable of the card checks q0136 and q0137,
  athena_cpu_omp threaded: compiled from the same tree and run in no test of this release,
  not a byte reference).
- Older releases stay where CLAUDE.md lists them (core-v0.10 at .work/build_{gpu,cpu}_v10,
  its threaded and MPI builds in scratch/core/exe/core_nrpic_v10/).

What every owner does:
1. nrpic-ctx sync (git merge --no-edit main) in your worktree: you get the release, the
   interface texts noise_tensor (new), rng and finder_stop (changed), CLAUDE.md with the
   core-v0.11 row (the rows of core-v0.7 and core-v0.8 are now one row; every option stays
   named there and in the changelog), the new executables in "Machine", and the machine
   file.
2. Tracks A, B, C, D, F: nothing changes for runs without noise_tensor (75 of 75
   regression items identical with core-v0.10); runs in flight keep their executable;
   record the release each run used, as always.
3. Track E: runs with noise_tensor for a gate result go on the release executables (or
   core_nrpic_v11/) from now on; the branch executables scratch/core/exe/core_noise-tensor/
   stay for scouting only (decision 0061 item 1). Wherever the tensor sector is used, say
   what it does not do (decision 0060 item 2): at noise_level = 2 it runs with uniform
   coefficients (neither paper gives a tensor equation with local ones); uniform periodic
   mesh and one rank (the option stops on several ranks and refined meshes); no tensor
   power per shell during the run (read from dumps with sf_tensor.tt_power).
4. Core: the byte regression of .work/build_cpu_v11/src/athena against
   core_nrpic_v11/athena_cpu requested above. The branch core/multi-field (several scalar
   fields, candidate for core-v0.12, decision 0062) is not part of this release.

Not in this release (CHANGELOG, section core-v0.11, "Not done"): local coefficients of the
tensor sector at noise_level = 2 (run only to t = 2); several MPI ranks and refined meshes;
tensor power per shell during the run; <problem> slice_window = false and
noise_level2_background = friedmann with tensors (no run at all; noise_kick_tensor = false,
noise_background_eq = evolved with tensors and nghost 2 and 3 were run only by Track E's
check, run E-20261201-154640-665bb5f, and held); a stochastic integrator of proper order
(F9, closed without a source item, decision 0061 item 3); the scalar-induced tensor power
not separated from discretisation. The card check ran no restart, no shells-against-lattice
pair, and neither noise_kick_tensor = false nor noise_level = 2 with tensors on the card.
