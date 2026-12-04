# Journal of the migration to Delta (orchestrator)

Tests of the port (D1 to D10 of `HANDOFF-DELTA.md` section 6) are journalled here, each with
its prediction before it runs and its outcome after, failed predictions included.

## 2026-12-04 04:25 PST, entry 1: is the handoff tag self-contained? (run on anta)

The one statement of the handoff that can be tested on this machine: "everything needed to
build, test and start production travels by git clone".

Test (`tracks/orch/delta/clone_check.sh`): a fresh clone of the tag `delta-handoff-20261204`
from the remote (Kokkos by reference to the main checkout's clone, the same commit), the
serial processor build from it with `scripts/build_cpu.sh`, then two short runs with the
clone's executable and with the release executable `.work/build_cpu_v13/src/athena`: a vacuum
puncture (`problems/tests/z4c_bench.athinput`, 4 cycles) and a stochastic scalar-field deck
with its tracked mode file (`problems/scalar/sr_stochastic_draws.athinput`, 8 cycles).

Prediction P-clone: the build completes with nothing from outside the clone, and every
output file of both runs equals the release executable's byte for byte, because
`athenak/src` of `main` is the tree of release core-v0.13 and the compiler, flags and host
are the same. It would be refuted by a build that needs an untracked file, by a deck that
needs an untracked input, or by any file that differs.
