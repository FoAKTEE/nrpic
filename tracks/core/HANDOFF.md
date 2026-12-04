# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-04 05:45 PST, batch 76, session core-lead-76): **release core-v0.14 is RELEASED**
(`tracks/core/RELEASE-v0.14.md`, first line; merge of core/sf-mpi at 1dd5d86ce; athenak/src tree 69166a4d; executables
`scratch/core/exe/core_nrpic_v14/`, texts copied to `tracks/core/analysis/release_v14/`). The clerk tags and merges it
into main in batch 76. Owner core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. Gate G2 of core NOT
met (`stage/G2/OPEN.md`). The user moves production to NCSA Delta (decision 0087; `HANDOFF-DELTA.md` at the root).

## What happened in batch 76 (JOURNAL.md, "Batch 76"; every number has its run id there)
1. `core/delta-port` (Fable, batch 75; the machine-neutral run scripts, decision 0088 item 7) merged into core/nrpic:
   merge 819e88b98, no conflict. Only `scripts/` and texts; `git diff 1dd5d86ce HEAD --stat -- athenak/src python/nrpic`
   is EMPTY (the clerk checks this before merging the head into main). The merged `scripts/` equal the branch's.
2. Tests on the merged tree, all held (runs in STATUS.md and `interfaces/run_scripts.md` section 8): both hard
   conditions (same sbatch/srun calls and same cmake lists with nothing new set; 86 of 87 build stamps kept, the 87th
   `build_gpu_dev` is re-configured by the old script too), `mpi_run.sh` on two ranks with the v0.14 MPI build equal to
   the release's own smoke-test bytes (18 of 18 files), the older script tests, the harness self-tests (162/162,
   15/15), `sha256sum -c` of core_nrpic_v14 (19/19). Summary figure: run core-20261204-134254-dfa354f.
3. Texts: `interfaces/run_scripts.md` (merge note at the top, section 8), `interfaces/mpi.md` section 7.1 (merged form),
   one line at the end of RELEASE-v0.14.md (the scripts are not part of what the release tested). Post to orch:
   `tracks/core/outbox/20261204T*__to-orch__delta-port-merged.md`.
4. Analysis scripts of this item: `tracks/core/analysis/delta_port_merge/` (`smoke_bytes.py`, `summary.py`).

## Run next
1. Nothing waits in the queue for core. Next source session: item S2 of the cluster plan (the vacuum slice of the F6
   form with the constraints satisfied; NEXT_SOURCE.md row 2; decision 0087 item 8(c)); then S6 (consistent kicks on
   several ranks, decision 0088 item 3).
2. If a later session touches the rank tools: `analysis/sf_mpi/t_mpi.py` and `athena_gpu_ranks.sh` call `mpirun` by
   path; on Delta they need `srun` (mpi.md 7.1); `scripts/mpi_run.sh` can start a stochastic deck [JUDGEMENT, untested].
3. On Delta (whoever ports): D3 with `tracks/core/analysis/delta_ref/README.md`; the [TO VERIFY ON DELTA] list of
   `interfaces/run_scripts.md` and `scripts/README.md` "Other machines"; harness requests in run_scripts.md section 7.

## Traps
- `nrpic-run submit` refuses a dirty worktree: commit the prediction (and any new script) before each registered run.
- `test_build_args.py --stamps` reads `.configure_args` of every directory its globs match; it never writes there, but
  it lists stamps of older `_build.sh` versions (`build_gpu_dev`) as "configured again by both": not a failure.
- The harness self-tests leave scratch repositories under `scratch/harness/` (their fixture's place); nothing deleted.
- `t_mpi.py`'s byte group prints two FAIL lines (sf_mpi.md 6.1): the branch's known failed prediction, not a defect.
- AthenaK outputs embed absolute input paths in their parameter dump: byte comparisons across directories differ there.
- Journal headings from `date` at the moment of writing.
