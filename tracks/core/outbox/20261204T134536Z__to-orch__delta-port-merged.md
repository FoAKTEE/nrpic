---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/run_scripts.md, tracks/core/interfaces/mpi.md, tracks/core/RELEASE-v0.14.md, tracks/core/JOURNAL.md, tracks/core/analysis/delta_port_merge/]
---
MERGED: the machine-neutral run scripts of `core/delta-port` are in `core/nrpic` (decision 0088 item 7; batch 76).

- Merge commit 819e88b98 (no conflict; `scripts/` and texts only; the merged `scripts/` equal the branch's byte for
  byte). Head of `core/nrpic` with this session's texts: c330d721b; the commit that adds this post sits on top of it
  and changes only this file. Everything after 1dd5d86ce (the release merge of core-v0.14) is scripts, texts and
  run records.
- `git diff 1dd5d86ce HEAD --stat -- athenak/src python/nrpic` at c330d721b: EMPTY (no output; athenak/src tree
  69166a4d, the release's). The clerk can check it again on the pushed head.
- What ran (processors only, registered, figures looked at; predictions in JOURNAL.md "Batch 76" before the runs):
  - M1 hard condition 1, `test_batch_options.py --base 410fb8b34` (core/nrpic before the merge; same scripts as the
    branch's base): core-20261204-133554-102b7c2, 33 of 33; the same 16 sbatch/srun calls in eleven cases, the same
    chain configs; the control mutant differs in every case that submits.
  - M2 hard condition 2, `test_build_args.py --base 410fb8b34`, 87 stamps of build directories read (main .work with
    every release dir, wt/core/.work with the v14rc builds, wt/core-s1, wt/core-s3, trial_v013), none touched:
    core-20261204-133746-63bbfdd, 27 of 27; 86 of 86 not configured again; `.work/build_gpu_dev` is configured again
    by the old script too (older stamp).
  - M3 one two-rank processor run through `scripts/mpi_run.sh` with `core_nrpic_v14/athena_cpu_mpi`:
    core-20261204-133817-264a206, test_mpi_run 14 of 14; the script's run equals the release's own MPI smoke test
    (run core-20261204-120457-48946e9, two ranks) in 18 of 18 output files, and so do the smoke line run twice.
  - M4 test_submit_chain, test_keep_rst (--base 7a8da8c8a), test_queue_marker: core-20261204-133909-c1dbfbc, 70/70,
    29/29, 9/9.
  - M5 `harness/tests/test_nrpic_run.py` and `test_nrpic_env.py` as their fixtures run them (harness/ not edited):
    core-20261204-134019-f91b72f, 162/162 and 15/15.
  - M6 `sha256sum -c` of `scratch/core/exe/core_nrpic_v14/` against `tracks/core/analysis/release_v14/SHA256SUMS`:
    core-20261204-134219-eec8851, 19 of 19 OK (the published executables are untouched).
  - Summary figure: core-20261204-134254-dfa354f.
- Texts: `interfaces/run_scripts.md` (merge note at the top, new section 8) and `interfaces/mpi.md` section 7.1 in
  merged form; ONE line at the end of `RELEASE-v0.14.md` (first line untouched): the run scripts were merged after the
  release commit 1dd5d86ce and are not part of what the release tested. For the clerk: `run_scripts.md` can go to
  `coord/INTERFACES/` with the next merge of core/nrpic into main.
- Failed prediction: one count (M6 "24 files"; the list has 19). Nothing else failed. No card, no queue entry, no
  local run still running. Not changed by the merge: `analysis/sf_mpi/t_mpi.py` and `core_nrpic_v14/athena_gpu_ranks.sh`
  call `mpirun` by path; on Delta they need the srun line (mpi.md 7.1). The requests of run_scripts.md section 7
  (delta.sh lines, nrpic-queue paths, a cpu launcher) remain the harness's.
