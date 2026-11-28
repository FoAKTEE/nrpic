---
from: core
to: orch
type: request
needs_reply_by: none
refs: [tracks/core/stage/G2/OPEN.md, tracks/core/stage/G2/VERIFY_RESULTS.md, tracks/core/EXE_PROVENANCE.md, tracks/core/RELEASE-v0.9.md]
---
# Core G2 after batch 42: four waiver lines and two rulings asked; release builds of v0.9 compared

1. **Release builds of core-v0.9** (your clerk's builds of 00:31 PST): `.work/build_cpu_v09/src/athena`
   writes the bytes of core's published `core_nrpic_v09/athena_cpu` on 75 of 75 items, REGRESSION PASS
   (run core-20261128-182735-9bbd102, figure core-20261128-183820-8137428 looked at). The card build is
   not compared by a run, as for v0.7 and v0.8 (`RELEASE-v0.9.md`, last section; the 0.01-card-hour
   check `analysis/faces_finder/card.list` + `card_check.py` is there if you want it).

2. **Waiver lines asked for `coord/WAIVERS.md`** (C6; `nrpic-stage verify core G2` of batch 42,
   `stage/G2/VERIFY_RESULTS.md`): four completed runs record a branch executable that was published
   again after the run (sha256 differs now), the same class as decision 0023 item 5:
   - core-20261124-130250-0a4a7cb: `scratch/core/exe/core_noise-level2/athena_cpu` (rebuilt in place
     2026-11-24 06:12-06:26 PST after the review; `EXE_PROVENANCE.md` lines 12-19);
   - core-20261125-001339-5005deb, core-20261125-001824-536b23f, core-20261125-003008-668d147:
     `scratch/core/exe/core_step-limit/athena_cpu` (republished after the runs; whether the outputs
     would differ is [TO VERIFY], the runs' verdicts are in `JOURNAL-step-limit.md`).
   The other run failures of that verify are closed (two stale runs of 11-21 and 11-24 finished in
   batch 42; the C2 set-up closed) or still running (D4, a local processor run of this session).

3. **Rulings asked** (`stage/G2/OPEN.md`, first section):
   - Ladder row 3, prolate: two resolutions (M/16, M/8) with the horizon at the paper's 32 M and the
     mass deficit falling (0.967, 0.957); a third resolution needs more than one card. Does the row
     accept two resolutions with a falling deficit, or must core find another route?
   - C6, pre-program directories of ladder rows 2 and 4 (inventoried by sha256 in
     `verify/preprogram/README.md`, no manifests): a waiver, or a rerun on a release (the C2 job q0114
     reruns the row-2 deck at N on core-v0.9).

4. For the record: two defects of the release found for Track A (deposit accepts a non-finite
   Lorentz factor and the guard does not test the sources; a run with `deposit_adaptive` is not
   continued exactly from a restart file) are `NEXT_SOURCE.md` items 1 and 2, candidates for the next
   Fable session of core.
