# CHECK: Track E's independent check of core's tensor stochastic sources (G2T, decision 0057 item 5(c))

Helper tensor/check of E-stoch-inf, batch 48, 2026-12-01. Executables (read-only): processor build of branch
`core/noise-tensor` (`scratch/core/exe/core_noise-tensor/athena_cpu`, sha256 4a10d416..., COMMIT 30590b48) and release
core-v0.10 (`.work/build_cpu_v10/src/athena`). Readers and references: Track E's own only (`tcheck.py`, `tt_power.py`,
`tensor/spec/ref/`, `noise/ref/philox_ref.py`, `ladder/scripts/ladder_lib.py`); nothing of `python/nrpic/` was
imported. Criteria: `tensor/spec/TESTS.md` (fixed 2026-12-01 before the implementation). Predictions and outcomes in
detail: `JOURNAL.md` entries 3 to 10. Meshes: SR64 = 64^3 (T0, T1, TESTS's deck); the evolution tests on 32^3 with the
same mode set (nmax2 = 64, top shell at k dx = pi/2), core's mesh, because a 64^3 run to t = 8.5 costs about 2 h on
one core (22 s per cycle, run E-20261201-144230-0d0a8e9); 64^3 members to t = 3 for the mesh pairs of item (3).

Verdict words: **held**; **failed as written** (the criterion's wording does not hold; the reason is stated and, where
the cause is not a defect, a dated amendment is proposed below the table with the earlier wording kept); **not run**.

PENDING_TABLE

## Proposed dated amendments of TESTS.md (2026-12-01, helper tensor/check; the earlier wording stays in force until the lead accepts them)

PENDING_AMENDMENTS

## Blocking for release core-v0.11

PENDING_BLOCKING

## Requests

PENDING_REQUESTS
