RELEASED

# Release core-v0.14 (batch 75, 2026-12-04, session core-lead-75): the scalar field and its stochastic module on several MPI ranks

Decisions 0086 item 1 (the branch, released after its card check), 0087 items 3 and 8(a) (the next release before
anything else of core, since Delta's A100 cards hold 40 GB). Branch `core/sf-mpi` (source item S1 of
`coord/PLAN-cluster-stochastic-inflation.md`; batch 74; source commit 3f320f0e, athenak/src tree 69166a4d) merged
into `core/nrpic` at 1dd5d86ce. No source was written in this session. Journal: `tracks/core/JOURNAL.md`, batch 75
(prediction before every run, outcomes, failed predictions); the branch's own journal `JOURNAL-sf-mpi.md`
(entries 1 to 6 from batch 74, entry 7 the card check's outcome from this session).

## 1. The card check q0176, judged as written: every clause HELD

Card run core-20261204-013510-aa2eb3b (Slurm job 6177, 30 s on one A100, COMPLETED; closed from core/nrpic, the
branch's worktree `wt/core-s1` was not written); judged by the branch's `analysis/sf_mpi/card_judge.py` against the
processor twins and the two yardsticks of run core-20261204-003028-84f2121, made BEFORE the card ran (Y1: one rank,
step 0.25 (1 + 1e-12); Y2: the serial build with `-ffp-contract=off`, the only differing flag); judge run
core-20261204-114835-c4949e4, figure `fig_card.png` looked at. Clauses and rule: `JOURNAL-sf-mpi.md` entries 3 and 5
(K2 amended before the card ran; decision 0086 item 2 "stands as amended").

| clause | as written | numbers |
|---|---|---|
| K1 two MPI ranks sharing the card write every file of one rank on the card | HELD, 3 of 3 | 8 (SR1, US0) and 12 (UT0) files byte for byte |
| K2 card (one rank) against the processor twin, D <= 10 max(Y1, Y2) or D <= 1e-13 of the rms, every dump and field; history columns likewise | HELD, 72 of 72 field parts, every history column | at the slice the card equals the processor bit for bit in SR1 and US0; UT0 gxx 4.0e-10 of the rms against Y2 = 8.1e-10; after 50 steps D/Y 0.0013 to 1.11 (fields), at most 1.75 (histories, US0 `.sf.con.hst` column 14: 8.5e-7 against 4.9e-7) |
| K2 amended (4 ulp of max\|field\| at the first record beside the rule) | HELD; no part needed it | |
| K3 six runs status 0 | HELD | `MpiLockstepSame` found one lockstep state on both ranks |

No clause failed, so no standing rule (decisions 0063, 0068, 0083 item 5, 0086 item 2) was applied.

## 2. Merge, builds, executables

- `git merge --no-ff origin/core/sf-mpi` = 1dd5d86ce; one add/add conflict, the q0176 manifest (kept core/nrpic's
  closed copy); `git diff origin/core/sf-mpi HEAD -- athenak/src python scripts problems` empty; `HEAD:athenak/src`
  = 69166a4d, the tree of the branch's executables.
- Processor builds of the merged tree in `wt/core/.work/`: serial `build_cpu_v14rc` (`scripts/build_cpu.sh`, 271 s),
  MPI `build_cpu_mpi_v14rc` (`CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON`), threaded `build_cpu_omp_v14rc`
  (`scripts/build_cpu_omp.sh`), and the yardstick build `build_cpu_nofma_v14rc` (`CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=
  -ffp-contract=off"`; not published as a release executable). Card build with MPI of the merged tree:
  `build_gpu_mpi_v14rc` (`scripts/build_gpu.sh`, `CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON`) built with rc 0 in 1704 s (sha256 f37d9e51...): the merged checkout builds for cards; it was not run and is not published.
- Published `scratch/core/exe/core_nrpic_v14/` (COMMIT, SHA256SUMS, READY with an example per option; the three
  texts also in `tracks/core/analysis/release_v14/`, decision 0087 item 1): athena_cpu, athena_cpu_mpi,
  athena_cpu_omp from the builds above; athena_gpu_mpi and athena_gpu = the branch's card builds
  (`scratch/core/exe/core_sf-mpi/`, built from 3f320f0e whose athenak/src tree is 69166a4d, the merged tree's;
  athena_gpu_mpi is the executable of the card check), as in release core-v0.13; athena_gpu_ranks.sh (N ranks on
  one card) pointing at the published athena_gpu_mpi.

## 3. Tests of the merged tree (processors; predictions R1 to R4 in the journal before they ran)

| test | outcome | run |
|---|---|---|
| R1 byte regression of the serial build against release core-v0.13 (`.work/build_cpu_v13`), twelve set-ups | **75 of 75 identical**, REGRESSION PASS | core-20261204-115541-61a0cc9 |
| R2 scalar-field regression against core-v0.13 (`noise_tensor/t_regress.py`) | **180 of 180 identical** | core-20261204-120457-48946e9 |
| R3 restart test (against core-v0.13) | ALL OK | core-20261204-120457-48946e9 |
| R3 MPI smoke test of the particle module | one rank = serial build (17 files); two ranks = one rank (0.0) | core-20261204-120457-48946e9 |
| R3 chain tests (`test_keep_rst.py`, `test_submit_chain.py`) | TEST PASS, TEST PASS | core-20261204-120457-48946e9 |
| R3 Python twins (second-order kick, table potential, second draw) | U1 to U5 ok; ALL True; moments as expected | core-20261204-120457-48946e9 |
| R4 rank tests at 32 cells with the merged builds: MPI build on one rank = serial; 2, 4, 8 ranks = one rank with `box_sums = ordered` (slow-roll and inflection, levels 0 and 1, slice and 50 steps); restart N -> M; sign pair; two draws; sectors; stops | every rank-count identity HELD (45 checks); two lines of the script FAIL as in the branch's own run, "4 ranks identical to the LEGACY one-rank run after 50 steps at level 0" (the branch's failed prediction P2, `sf_mpi.md` 6.1: within the yardsticks, not a rank-count identity) | core-20261204-121624-19135a5 |
| R4 merged MPI build against the branch's MPI build (byte group, 32 cells) | 160 files identical, 0 differ | core-20261204-121624-19135a5 |

The run core-20261204-120457-48946e9 is recorded as failed (exit -15): I stopped it by process id 50 s into its last
part, the rank tests at 32 AND 64 cells, which would have taken about two hours on 4 cores (the branch's byte group
took 4812 s on 6 cores, run core-20261203-231011-a506b19). Its R2 and R3 parts had completed with status 0 each.
The rank tests were re-entered at 32 cells (eight MeshBlocks of 16^3; 2, 4 and 8 ranks). The 64-cell cases are
covered on the identical source tree by the branch's run a506b19 (24 of 24 comparisons identical) and, for the
merged MPI build, through its byte identity with the branch's MPI build in R4.

**Does any change act without an option?** On ONE rank, no: with every new option absent the merged serial build
writes the bytes of core-v0.13 (R1 75 of 75, R2 180 of 180). On SEVERAL MPI ranks, yes: a deck with
`<scalar_field>` that stopped at start-up in core-v0.13 now runs, with the box sums of `box_sums = ordered` (the
only value there); runs without `<scalar_field>` are unchanged on any rank count.

## 4. The Oppenheimer-Snyder run with the mass record (q0173, core-v0.13, read in this session)

Run core-20261203-210001-59a2ae9 (job 6163, 0.337 card-hours) read by core-20261204-120106-cd3929e against
prediction OS-M of batch 73: (a) t = 0 card against processor 1.97e-14 (held); (d) m_out = 0 (held); (b) and (c)
REFUTED on all three spheres (the exterior slice moves from the first step with the deck's unit initial lapse;
within 1e-3 of the known mass only to t = 15 (r = 50, M_adm), 40 (r = 100, M_adm), 47 (r = 100, M_psi)); (e) 0.337
against 0.1 to 0.3 card-hours (refuted). The record is right where it can be checked; as a mass it needs larger
spheres or a gauge statement. Journal batch 75, step 4.

## 5. Not done in this release

The consistent kicks, the mesh mode equation and noise level 2, refined meshes with `<scalar_field>` on several
ranks (they stop); more than 8 ranks; several nodes; several CARDS (the card check had two ranks sharing ONE card;
one card per job on this machine); the card build without MPI and the threaded build in a test; 64 cells and more
on cards; on several ranks run by nobody: `potential = table`, three and four fields, `noise_tensor_mode_eq =
lattice`, `noise_draws = equal`, `dump_vars`, `dump_magnitudes`, `NRSFDMP1`, the guard's record, a restart on the
signal. Changelog section core-v0.14; interface text `interfaces/sf_mpi.md` in released form.

The run scripts of `core/delta-port` (`scripts/`, `GPU_REQUEST`, `MPI=1`, `GPU_ARCH`, `scripts/mpi_run.sh`, `CPU_LAUNCH`) were merged into `core/nrpic` after the release commit 1dd5d86ce (merge 819e88b98, batch 76) and are not part of what this release tested; no file under `athenak/src` or `python/nrpic` changed (`interfaces/run_scripts.md` section 8).
