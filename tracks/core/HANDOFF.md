# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-04 05:30 PST, batch 75, session core-lead-75, release session of core-v0.14):
**release core-v0.14 is RELEASED** (`tracks/core/RELEASE-v0.14.md`, first line). Releases before it: core-v0.13 and
older (tags on main). Owner core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. core/nrpic = core-v0.13
+ core/sf-mpi (merge 1dd5d86ce; athenak/src tree 69166a4d = the tree of the branch's executables). Executables:
`scratch/core/exe/core_nrpic_v14/` (READY, COMMIT, SHA256SUMS; copies of the three texts in
`tracks/core/analysis/release_v14/`, tracked by decision 0087 item 1). Gate G2 of core NOT met (`stage/G2/OPEN.md`).
The user moves production to NCSA Delta (decision 0087; `HANDOFF-DELTA.md` at the repository root).

## What happened (JOURNAL.md, batch-75 entries; every number has its run id there)
1. q0176, the card check of core/sf-mpi: closed from core/nrpic (its manifest and the `analysis/sf_mpi/` scripts were
   brought with `git checkout origin/core/sf-mpi -- <paths>`; `wt/core-s1` was not written); judged as written with
   the branch's `card_judge.py`: K1, K2, K3 HELD (core-20261204-114835-c4949e4). JOURNAL-sf-mpi.md entry 7.
2. Merge, builds (serial, no-contraction, MPI, threaded, card with MPI, all rc 0), R1 75/75, R2 180/180, R3, R4 (runs in
   the release file). Published; RELEASE-v0.14.md, CHANGELOG section core-v0.14, `interfaces/sf_mpi.md` released form.
3. q0173 read against OS-M: the record is right at t = 0 and m_out = 0; as a mass on spheres r <= 100 in this gauge it
   drifts from the first step (unit initial lapse; cause a [JUDGEMENT], untested). Post to C-sidm.
4. Delta D3 reference set: `analysis/delta_ref/` (script `delta_ref.py` with `reference`, `run`, `compare`; README for
   Delta; `yardstick.tsv`, `fig_yardstick.png`, `SHA256SUMS.reference`, `reference.json`). Outputs
   `scratch/core/delta_ref/core-20261204-130354-7ffe92b/` (the user takes `default/` and `inputs/`, 3.8 GB).
5. Posts: orch (RELEASED first), E-stoch-inf, C-sidm (outbox 20261204T13*).

## Run next
1. Nothing waits in the queue for core. Next source session: item S2 of the cluster plan (the vacuum slice of the F6
   form with the constraints satisfied; NEXT_SOURCE.md row 2; decision 0087 item 8(c)).
2. On Delta (whoever ports): D3 with `tracks/core/analysis/delta_ref/README.md`; D7 includes the rank tests of
   `tracks/core/analysis/sf_mpi/t_mpi.py` (`--groups bytes,restart,pair,draws,sectors,stops --cells 32`; mpirun is
   hard-wired in t_mpi.py and athena_gpu_ranks.sh: Delta needs srun there, HANDOFF-DELTA.md section 8).

## Traps
- `t_mpi.py`'s byte group prints two FAIL lines "4 ranks identical to the LEGACY one-rank run after 50 steps (level 0)"
  in every run: the branch's known failed prediction (sf_mpi.md 6.1), not a rank-count defect.
- The 64-cell byte group takes about 80 min on 6 cores; use `--cells 32` for a quick check.
- `nrpic-run submit --kind production` needs `--preregistered`; reference sets were entered as scouting.
- AthenaK outputs embed absolute input paths in their parameter dump: byte comparisons across run directories differ
  there (DR4); `delta_ref.py compare` skips such lines.
- Journal headings from `date` at the moment of writing.
