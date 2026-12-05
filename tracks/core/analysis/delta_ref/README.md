# Reference set of `anta` for test D3 of the port to Delta (HANDOFF-DELTA.md section 6; decision 0087 item 4)

Made in batch 75 (2026-12-04) by the core lead with the newest released processor build, core-v0.14
(`scratch/core/exe/core_nrpic_v14/athena_cpu`, sha256 236f06b6...) and the same source tree built with
`-ffp-contract=off` alone (`wt/core/.work/build_cpu_nofma_v14rc/src/athena`, ec15b010..., the build line of batch 73:
`CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off" scripts/build_cpu.sh <dir>`).

| What | Where |
|---|---|
| outputs of the 12 set-ups of `analysis/release/regress_v04.py` (75 items) with both builds, and the inputs they read | `scratch/core/delta_ref/core-20261204-130354-7ffe92b/{default,nofma,inputs}` (7.5 GB; inputs 3.9 MB) |
| checksums of every file there | `SHA256SUMS.reference` (this directory; 190 files) |
| executables, their checksums and exit status of the 24 runs | `reference.json` |
| the yardstick of `anta` per item (default against no contraction) | `yardstick.tsv`, `fig_yardstick.png` (run core-20261204-131923-ec501d3) |
| the script | `delta_ref.py` (`reference`, `run`, `compare`) |

## On Delta (test D3; recorded, not blocking)

Bring `scratch/core/delta_ref/core-20261204-130354-7ffe92b/default/` and `inputs/` (about 3.8 GB) and check them
against `SHA256SUMS.reference` (`sha256sum -c`, from that directory). Then, with Delta's two serial builds of the same
tag (default, and `-ffp-contract=off` alone):

    python3 tracks/core/analysis/delta_ref/delta_ref.py run --exe <delta default> --inputs <copied inputs> --out DD
    python3 tracks/core/analysis/delta_ref/delta_ref.py run --exe <delta nofma>   --inputs <copied inputs> --out DN
    python3 tracks/core/analysis/delta_ref/delta_ref.py compare --ref <copied default> --new DD --out D   # D per item
    python3 tracks/core/analysis/delta_ref/delta_ref.py compare --ref DD --new DN --out Y                # Delta's Y

The `run` mode uses the copied inputs (fixed files and the particle files of c1 to c5 made here), never this
machine's paths or numpy. An item holds where D <= 10 Y in the column `scaled`, or D is below 1e-13; where `mag` (the
largest magnitude of the worst column) is below 1e-13, compare `abs` instead (decision 0083 item 3(d)). A parameter
line that names a file (a "/" in its value) is not compared, since paths differ between machines.

## The yardstick of anta (run core-20261204-131923-ec501d3)

75 items: 23 identical (every first output written before contracted arithmetic: initial particle snapshots, the
cycle-0 mesh outputs, the c3 mesh outputs, c4's Z4c history), 52 differ, none structurally (same sizes, same text).
Effective Y (scaled, or absolute where mag < 1e-13): median 1.1e-15 over the differing items; largest 2.5e-5 (the
error-norm lines of the jeans log, an error norm of size 2e-6 whose own difference is 5e-11), then 1.2e-7 (jeans mesh
outputs), 6.5e-13 (os restart files after three steps); history columns whose values sit at the rounding floor
(east, c2, os `nrpic.hst`: mag 4e-17 to 8e-19) differ by about their own size and are judged in absolute
difference. The prediction (journal batch 75, DR1 to DR4) and its outcome are in `tracks/core/JOURNAL.md`.
