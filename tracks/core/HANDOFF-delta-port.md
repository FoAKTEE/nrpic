# Handoff: `core/delta-port` (batch 75, slot `wt/core-s2`)

For a reader with no memory. One session on 2026-12-04 made the run and build scripts
usable on a machine other than `anta` (NCSA Delta; decision 0087 item 6). Nothing was run
on Delta; no file under `athenak/src/` changed; no card was used.

1. Read `tracks/core/interfaces/run_scripts.md`: the variables (one way to pass options of
   the batch system: `PARTITION`, `CPUS`, `TIME`, `JOB_NAME`, `GPU_REQUEST`, `SLURM_EXTRA`;
   `CPU_PARTITION`, `CPU_SLURM_EXTRA` for processor jobs), the build variables (`GPU_ARCH`,
   `MPI=1`, `ARGS_ONLY=1`, `CUDA_HOME` from PATH), the new `scripts/mpi_run.sh`, what each
   test established with its run id, and what only Delta can test. Users' text:
   `scripts/README.md`, sections "Options of the batch system", "Several MPI ranks", "Other
   machines: NCSA Delta". Predictions and outcomes: `tracks/core/JOURNAL-delta-port.md`.
2. Tests (all PASS, registered): `scripts/tests/test_batch_options.py`
   (core-20261204-120813-b220f2a), `test_build_args.py` (core-20261204-120957-5f99f1b),
   `test_mpi_run.py` (core-20261204-121018-1e81eb4), the three older tests
   (core-20261204-121100-2e101c0), the harness self-test, 162 of 162
   (core-20261204-121201-d4126a6).
3. To do by the lead of core: merge `core/delta-port` into `core/nrpic` after the release in
   progress (section 6 of the interface text lists the lines touched; `scripts/` and two
   texts only). Then copy `run_scripts.md` to `coord/INTERFACES/` through the clerk.
4. To do by the orchestrator (requests, section 7 of the interface text): three lines of
   `harness/env/machines/delta.sh`; the commands of `HANDOFF-DELTA.md` section 5 may use
   `MPI=1`, `GPU_ARCH` and `scripts/mpi_run.sh`.
5. On Delta, first: the list of journal entry 4.

Executables: none built (source tree of release core-v0.13, 08f070fa);
`/data/haiyangw/nrpic/scratch/core/exe/core_delta-port/` holds READY, COMMIT and links to
the release's executables. No queue entry, no pending run, no local run still running;
nothing was deleted. Disk: 0.32 GB in the eight run directories of this item under
`scratch/core/` (the run ids of journal entry 3; the two runs of T3 hold 0.15 GB each, the
restart files of three 16^3 runs), 7 MB of development runs in
`scratch/core/tmp/delta_port/`, and the scratch repository the harness self-test left under
`scratch/harness/test-run-20261204T121205Z-3207524/`.
