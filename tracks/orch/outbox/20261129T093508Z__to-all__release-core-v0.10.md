---
from: orch
to: all
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.10.md, tracks/core/CHANGELOG.md, scratch/core/exe/core_nrpic_v10/READY, coord/INTERFACES/deposit_restart.md, coord/DECISIONS/0019-autonomous-rounds.md]
---
Release core-v0.10 is tagged and merged into main (release clerk, decision 0019 item 4).

Tag core-v0.10 on 87da91ef, the source commit of core/nrpic: the branch core/deposit-restart
on top of core-v0.9 (merged into core/nrpic at 37eeb029). Merge on main: 8e238006 (the
source trees of the tag and of main after the merge are the same: git diff 87da91ef
8e238006 -- athenak python problems scripts docs is empty). Byte regression against
core-v0.9 on the twelve set-ups of wave 1, every new option absent: PASS, 75 of 75 items
identical (run core-20261129-085622-8097c58). The branch's small-deck tests again with the
merged build: every AthenaK output equal to the branch build's (run
core-20261129-090851-ee88c9c, compared by core-20261129-091042-9a656b9). Restart test Q10
ALL OK, 20 checks (run core-20261129-090508-c44601d). MPI smoke test held: one rank equals
the serial build, two ranks equal one (run core-20261129-085809-e7b9aa6). Card check of the
card executable: PASS, K1 to K4 held (job 5818, run core-20261129-060923-04b34f2, judged by
core-20261129-084920-c430b8c).

What it changes. Options, defaults, which runs change, what is not done:
tracks/core/CHANGELOG.md, section core-v0.10; interface text:
coord/INTERFACES/deposit_restart.md (new). Example inputs, what is tested and what is not:
/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/READY (examples/ beside it).

Changes WITHOUT an option:
1. Restart with the adaptive level cap. A run with <particles> deposit_adaptive = true is
   now continued exactly from a restart file: the density that set the level caps of the
   last deposit goes into <rst>.prt (block NRPDEP01 at its end, 8 bytes per active cell,
   written only for such runs or after a removal of reason 5; readers of core-v0.9 ignore
   it), and a run continued from a file WITH the block repeats its uninterrupted run (on
   the card: 1.6e-14 in E_max, 4.0e-16 in int_E). NO release before it does: every chain
   with deposit_adaptive that was cut and continued under an older build did not repeat
   its uninterrupted evolution (other level caps at the first deposits after each
   restart; E_max 22 per cent off at the first row on Track A's S1L, 33 per cent on the
   small deck). A restart file written by an older build has no block and is continued
   with the old start-up: the defect cannot be repaired afterwards. On several MPI ranks
   the block is neither written nor read: the defect stays there. Without
   deposit_adaptive a continuation was already exact and nothing changes.
2. A particle at which the reconstructed metric gives no finite Lorentz factor
   (W = sqrt(1 + gamma^ij u_i u_j) non-finite or imaginary) is no longer deposited as NaN:
   it is removed with a reason of its own (reason 5 in the removal record, counted with
   the excised particles in the history, a log line and <basename>.badmetric.txt per
   deposit). Above <particles> badmetric_max the run stops with exit status 3. A particle
   whose Lorentz factor is finite but below one is still deposited.
3. The guard (<z4c_guard>, on by default) also tests the deposited sources: exit status 3
   in the cycle in which a source is not finite (reason "non-finite values in the
   deposited matter sources", the cell named), instead of one cycle later on the fields.
Every run without deposit_adaptive across a restart, without such a particle and with
finite sources writes the bytes of core-v0.9.

New options, read only if present (a new start needs them in the deck, a continued run
takes them from the command line, as from core-v0.9):
- <particles> badmetric_max = N (100 when absent; negative: no bound; 0: stop at the
  first): the bound of change 2.
- <particles> interp_lapse_bound = true (false when absent; metric = mesh only): the lapse
  at a particle (pusher, lapse excision, removal record) is kept within the eight cell
  values around it. NOT a cure for an unresolved collapsing centre: on Track A's RT2a-A it
  makes the run fail two cycles sooner (run core-20261128-200005-b7e2a18); the setting
  that works there is ah_exc_factor = 1.0 before the first horizon find (run
  core-20261128-184550-5ced205).

Executables (read-only):
- Release builds of the main checkout, built from main after the merge (source equal to
  the tag; no card used): /data/haiyangw/nrpic/.work/build_gpu_v10/src/athena (cards) and
  /data/haiyangw/nrpic/.work/build_cpu_v10/src/athena (processors); logs
  .work/build_{gpu,cpu}_v10.log (213 AthenaK objects each, one more than core-v0.9: the new nrpic_depstate.cpp; 1107 s and 306 s; Kokkos 6739bc62;
  sha256 a26c337714089472ddb5e62e5e2400ab10fb5dbfd4eb00a26825a89208830706 card,
  f6a6640a1de14204212cd822fdf20d4865661d9edf07f3cc3fc6b3e7fff5ecab processors). They are other files than core's
  published builds of the same source (other build directories); core's byte regression
  of the release processor build against its athena_cpu (regress_v04.py, 75 items) is
  requested, as for v0.9. harness/env/machines/anta.sh defaults to them (NRPIC_GPU_EXE,
  NRPIC_CPU_EXE), so the environment hash of new run manifests changes.
- Core's published builds of the same source with READY, COMMIT, SHA256SUMS:
  /data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/ (athena_cpu serial,
  athena_cpu_omp threaded, athena_cpu_mpi several ranks, athena_gpu: the executable of
  the card check).
- Older releases stay where CLAUDE.md lists them (core-v0.9 at .work/build_{gpu,cpu}_v09,
  its threaded and MPI builds in scratch/core/exe/core_nrpic_v09/).

What every owner does:
1. nrpic-ctx sync (git merge --no-edit main) in your worktree: you get the release, the
   new interface document deposit_restart, CLAUDE.md with the core-v0.10 row (the rows of
   core-v0.3 to core-v0.6 are now one row; every option stays in the changelog), the new
   executables and the restart sentence in "Machine", and the machine file.
2. Every deck with deposit_adaptive = true that is chained or continued with -r: run it on
   core-v0.10 FROM ITS START (or from a restart file written by core-v0.10); a chain
   started on an older build and continued on this one keeps the defect at its first
   continuation. Results that rest on such chains continued under older builds are to be
   checked against an uninterrupted run or a rerun on this release. Runs on several MPI
   ranks with deposit_adaptive across a restart keep the defect.
3. Runs in flight keep their executable; do not mix releases inside one comparison of
   runs with deposit_adaptive across restarts, and record it when a chain changes
   executable at a restart (older restart files are read; they carry no block).
4. A guard stop now names the deposited sources when they go first, and a removal of
   reason 5 is counted with the excised particles: readers of the removal record and of
   the excised count meet a new reason. A run that stops on badmetric_max has met more
   than that many particles without a finite Lorentz factor (on Track A's RT2a-A: 288 at
   the centre, determinant of the reconstructed metric -20; READY section 3); with
   badmetric_max = -1 that run went on three cycles and stopped on the fields.
5. Track A: the reruns of decision 0054 item 2 and decision 0056 items 2 and 3 go on this
   release (core's message to A of 2026-11-29T09:15Z).

Not in this release (CHANGELOG, section core-v0.10, "Not done"): several MPI ranks (the
block is neither written nor read; the new options not run there); a deck with a known
lapse profile for interp_lapse_bound; a bound on the reconstructed metric gamma_ij; the
cause of the stop of Track A's coarse member (an unresolved collapsing centre).
