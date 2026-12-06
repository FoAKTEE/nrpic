# Journal of the migration to Delta (orchestrator)

Tests of the port (D1 to D10 of `HANDOFF-DELTA.md` section 6) are journalled here, each with
its prediction before it runs and its outcome after, failed predictions included.

## 2026-12-04 03:42 PST, entry 1: is the handoff tag self-contained? (run on anta)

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

### Outcome of entry 1 (run orch-20261204-114236-61003c2, 03:42 to 04:05 PST)

P-clone FAILED AS WRITTEN, by a flaw of the test and not by a difference: the vacuum deck
`problems/tests/z4c_bench.athinput` has no output block, so both executables wrote no file
and nothing of Z4c was compared ("0 files", which the script counts as a failure, rightly).
What the run does show:
- the clone of the tag (commit 27838a6b6, clean) built the serial processor executable in
  170 s with nothing from outside the clone but the Kokkos objects referenced (same commit);
- both runs of the vacuum deck ended normally (4 cycles, 256 MeshBlock-cycles);
- the stochastic scalar-field deck with its tracked mode file: 4 of 4 output files identical
  (`sr.sf.00000.dump`, `sr.sf.00000.modes`, `sr.sf.hst`, `sr.sf.con.hst`).
The vacuum half of the prediction is untested. I did not look at a deck's outputs before
choosing it; a deck is now chosen by its output blocks.

## 2026-12-04 04:06 PST, entry 2: the vacuum half of the clone check

Test (`tracks/orch/delta/compare_deck.sh`): the executable built from the clone in entry 1
against the release executable on `problems/tests/adm_mass_puncture.athinput` as it stands
(a puncture on a 48^3 mesh in 24^3 MeshBlocks, 8 cycles; it writes a history file, restart
files every 4 cycles and the record of the mass on three spheres), started in the clone's
own `problems/tests/`.

Prediction P-clone-2: every output file equal byte for byte, restart files included (same
source tree, compiler, flags and host). Refuted by any file that differs or is missing on
one side. If a restart file differs only in bytes that are not data (the classes a and b of
`tracks/core/analysis/release/regress_v04.py`: never-set header members, a `last_time`
line), that is reported as a difference here and named.

### Outcome of entry 2 (run orch-20261204-120646-70cba0d, 04:06 to 04:08 PST)

P-clone-2 HOLDS: 6 of 6 output files identical between the release executable and the one
built from the clone (`adm.adm_mass.txt`, `adm.z4c.user.hst`, four restart files
`rst/adm.0000{0,1,2,3}.rst`). No file differs in any class.

Taken together (entries 1 and 2): a fresh clone of the handoff tag builds the serial
processor executable on this machine with nothing from outside the clone, and that
executable writes the bytes of release core-v0.13 on a stochastic scalar-field deck (4 of 4
files) and on a puncture deck with restart output (6 of 6). Not tested by this: the card
build, the threaded and MPI builds, a deck that needs generated initial data (those are made
by the tracked generators), and anything on Delta.

## 2026-12-04 06:20 PST, entry 3: the handoff state with release core-v0.14 (tag `delta-handoff-v0.14`)

Since entries 1 and 2 `main` took release core-v0.14 and the machine-neutral run scripts, and
the clerk built `.work/build_cpu_v14` and `.work/build_gpu_v14` without running them. Test:
`clone_check.sh` (now with the puncture deck that writes outputs in place of the vacuum deck
that writes none) on a fresh clone of the tag `delta-handoff-v0.14`, against the release
executable `.work/build_cpu_v14/src/athena`.

Prediction P-clone-3: the fresh clone builds through the changed `scripts/_build.sh` with
nothing set (so with this machine's defaults), and both decks give the release executable's
bytes: 6 of 6 files of the puncture deck and 4 of 4 of the stochastic deck. It is the first
run of the clerk's v14 processor build. Refuted by a build failure, by a missing file on one
side, or by any file that differs (which would mean the clerk's build is not the tagged
tree's, or that the changed build script changes the binary).

### Outcome of entry 3 (run orch-20261204-142103-2fcbb90, 06:21 to 06:26 PST)

P-clone-3 HOLDS. A fresh clone of the tag `delta-handoff-v0.14` (commit 2fcbb9071, clean)
built the serial processor executable through the changed `scripts/_build.sh` in 173 s with
this machine's defaults, and its outputs equal those of the release executable
`.work/build_cpu_v14/src/athena` byte for byte: 6 of 6 files of the puncture deck (history,
the mass record, four restart files) and 4 of 4 of the stochastic deck. The clerk's v14
processor build is thereby run for the first time and is the tagged tree's.

Not tested by entries 1 to 3: the card build, the threaded and MPI builds from a fresh
clone, any deck that needs generated initial data, the new script options with a real second
Slurm, and anything on Delta.

Correction, 2026-12-04 06:30 PST: the clock times in the headings of entries 1 to 3 were first
written from estimates and were up to 45 minutes late; they now come from the run manifests
(`started`, `ended`) and the commit times. The same correction was made in the status lines
of decisions 0087, 0088 and 0089. No run id, number or outcome changed.
