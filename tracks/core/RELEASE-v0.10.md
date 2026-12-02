RELEASE core-v0.10 87da91ef1d04067f91cc8319a9dd19bafe532f31 REGRESSION PASS, CARD CHECK PASS

Card check of the card executable of this source: PASS, every prediction held, run
core-20261129-060923-04b34f2 (shared-queue entry q0115, label core-dr-card, Slurm job 5818,
COMPLETED 2026-11-29 07:50Z, eight cases in 20 s, about 0.006 card-hours), judged by the
registered analysis core-20261129-084920-c430b8c (`analysis/deposit_restart/dr_card_check.py`,
figure `fig_card.png` looked at).

# Release core-v0.10: branch core/deposit-restart on top of core-v0.9

Prepared and made final by the lead of core on 2026-11-29 UTC (batch 45, session
core-lead-45). The commit of the first line is the source commit (last change of
`athenak/`); `core/nrpic` holds it through the merge 37eeb029, and `git diff 87da91ef HEAD
-- athenak/src python problems scripts docs` is empty at every commit of this session
[VERIFIED]. Options, changes without an option, which runs they change, what is not done:
`tracks/core/CHANGELOG.md`, section core-v0.10. Interface text (to be copied to
`coord/INTERFACES/` by the clerk): `tracks/core/interfaces/deposit_restart.md` (new).
Predictions and outcomes: `tracks/core/JOURNAL-deposit-restart.md` (entries 1 to 4: R1-R3,
M1, M2, G1, GA, GA3, L1, L2, B, C1, F1, O1, and K written before the card ran) and
`tracks/core/JOURNAL.md` (entries of 2026-11-29 from 08:48Z: K judged, merge, R10, T10, Q10,
M10).

## What it adds, in one paragraph

Two defects corrected without an option. (1) A run with `<particles> deposit_adaptive =
true` continued from a restart file now repeats the uninterrupted run: the density that set
the level caps of the last deposit goes into `<rst>.prt` (block `NRPDEP01`, 8 bytes per
active cell, written only for such runs or after a removal of reason 5). (2) A particle at
which the reconstructed metric gives no finite Lorentz factor is no longer deposited as NaN:
it is removed (reason 5, counted with the excised particles, a log line and
`<basename>.badmetric.txt`), and above `<particles> badmetric_max` (100 when absent) the run
stops with status 3. With them: the guard (`<z4c_guard>`, on by default) tests the deposited
sources and stops in the cycle a source is not finite; and `<particles> interp_lapse_bound`
(off when absent) keeps the lapse at a particle within the eight cell values around it.
Every run without `deposit_adaptive` across a restart, without such a particle and with
finite sources writes the bytes of core-v0.9.

## Processor evidence (merged tree, serial build `wt/core/.work/build_cpu_v10rc`, 333 s on 3 jobs, sha256 5be57988...)

| Check | Run | Result |
|---|---|---|
| R10 byte regression against release `.work/build_cpu_v09/src/athena`, twelve set-ups, 2 cores | core-20261129-085622-8097c58 (figure core-20261129-090456-f4595f2) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (R10 held). Figure looked at: twelve bars, one colour. Wall time 8 min |
| T10 the branch's small-deck tests (`dr_small.sh` R, M1, M2, G1) with the merged build, against the branch's final-build run core-20261128-201626-f6c0fa7 (`faces_finder/rerun_compare.py`) | core-20261129-090851-ee88c9c, compared by core-20261129-091042-9a656b9 | 113 files: 88 identical, 24 identical once the run directory's name is replaced (restart files store the input with its paths), 1 differs: `inputs.sha256`, the harness's list of input checksums, whose first line is the executable (another build directory, sha256 5be57988 against 0cfe10ee); none missing. Every AthenaK output equals the branch build's. T10 HOLDS for the outputs; the comparison run is closed as failed because its script counts that harness file (figure looked at; its legend overlaps the title, the script's text still says T9) |
| Q10 `restart_test.py` (restart outputs across cuts at every residue of the record interval and a chain) against release core-v0.9 | core-20261129-090508-c44601d | ALL OK, 20 checks "ok": the uninterrupted run equals core-v0.9 byte for byte; cuts at 24-27 and the chain give every output file, restart and `.prt` file identical to the uninterrupted run (the deck has no `deposit_adaptive`, so no block is written). Figure looked at (the script labels the reference "v0.7") |
| M10 MPI build of the merged tree (`.work/build_cpu_mpi_v10rc`, `mpi_smoke_v08.py`) | core-20261129-085809-e7b9aa6 | held: one rank writes the 17 files of the serial build byte for byte; two ranks equal one rank (0.0). Uniform mesh, no `deposit_adaptive`, no new option: the defect that stays on several ranks is not exercised |
| The branch's tests on its own build of the same source (restart on Track A's S1L from t = 50; restart files across formats; Track A's reproducer with and without the options; threaded build) | `JOURNAL-deposit-restart.md` entries 2 to 4; `interfaces/deposit_restart.md` section 6 | held, except M1 in one statement (core-v0.9's int_E is non-finite in the first row only) and L1 in one (no reconstructed lapse was negative); GA's stop by the bound was not predicted |

## Executables

Published 2026-11-29 by the lead of core in a new directory,
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v10/` (COMMIT, SHA256SUMS, READY,
`examples/`): `athena_cpu` (serial; the build of R10, T10, Q10, sha256 5be57988...),
`athena_cpu_mpi` (Open MPI; the build of M10, 8a2f1549...), `athena_cpu_omp` (threaded; copy
of the branch's, 0e169130...) and `athena_gpu` (one A100; the executable that q0115 ran,
4bf54986...), all of the source tree 87da91ef. The branch's directory
`scratch/core/exe/core_deposit-restart/` stays (its READY now points here). The release
builds `.work/build_{cpu,gpu}_v10` in the main checkout are the clerk's.

## Card check

Run core-20261129-060923-04b34f2: eight runs of the card build in one job (list
`analysis/deposit_restart/card.list`); dar_A, dar_A2, dar_B, m1_bad with status 0, m2_bound,
g1_minf, ga1, l2 with status 3 by design. Judged by `dr_card_check.py`; prediction K in
`JOURNAL-deposit-restart.md` entry 2 (lines 173-178), unchanged; outcome in `JOURNAL.md`,
2026-11-29T08:50Z.

| Prediction | Outcome |
|---|---|
| K1 dar_B (continued on the card from the processor's restart file at t = 2) against dar_A over cycles 21-40: int_E within 1e-12, E_max within max(10 x the spread of two straight card runs, 1e-10); nowhere near the 0.33 of the defect | held: int_E 4.0e-16, E_max 1.6e-14 (first four cycles 6.3e-15); two straight card runs differ by up to 1.1e-15 |
| K2 m1_bad: one particle without a finite Lorentz factor counted, np 9999, int_E finite | held: tag 17 removed at cycle 0 (reason 5), np 9999, n_excised 1 |
| K3 m2_bound stops at cycle 0 on the bound; g1_minf at cycle 0 on the sources | held, with the reasons "more particles without a finite Lorentz factor than badmetric_max" and "non-finite values in the deposited matter sources" |
| K4 ga1: 55984 removed at cycle 3074, a stop by cycle 3081; l2: none removed at cycles 3074-3076 | held: ga1 55984 at 3074, 288 of reason 5 at the deposit ending 3079, stop by the bound at 3080; l2 none at 3074-3076, 30 of reason 5 at 3076, stop on the fields at 3078: the processors' counts and cycles |

Verdict of the lead [VERIFIED for K1 to K4; JUDGEMENT that this suffices]: the release
passes its card check. The card check does not run a chain on the card, does not repeat
Track A's S1L restart on the card, and compares the card's history columns of ga1 and l2
with the processors only through counts and stop cycles.

## Not done in this release

Several MPI ranks (the block `NRPDEP01` is neither written nor read; a run with
`deposit_adaptive` continued on several ranks keeps the defect; the new options are not run
on several ranks); a deck with a known lapse profile for `interp_lapse_bound` (shown only on
Track A's file); a bound on the reconstructed metric gamma_ij (the determinant of -20 at the
centre of Track A's member is the same overshoot; the removal stands in for it); a particle
whose Lorentz factor is finite but below one is still deposited; the stop of Track A's coarse
member (an unresolved collapsing centre) is untouched. CHANGELOG, section core-v0.10;
`NEXT_SOURCE.md` item 2b.

## For the release clerk

Merge `core/nrpic` into main; tag `core-v0.10` on the source commit of the first line
(87da91ef), or on the merge on main after comparing the source trees (`git diff 87da91ef
<merge> -- athenak/src python problems scripts docs` empty); build `.work/build_gpu_v10` and
`.work/build_cpu_v10` from that source. Copy to `coord/INTERFACES/`: new
`tracks/core/interfaces/deposit_restart.md`. CLAUDE.md row: the two changes without an
option (continued runs with `deposit_adaptive` now repeat the uninterrupted run from files
of this release, block `NRPDEP01`, one rank only; a particle without a finite Lorentz factor
is removed and counted, status 3 above `badmetric_max`), the guard on the sources, the
options `badmetric_max` and `interp_lapse_bound`, executables
`scratch/core/exe/core_nrpic_v10/`. Compare a release build with core's `athena_cpu` by
`analysis/release/regress_v04.py` (75 items) as for core-v0.9. Track A reruns what its gate
rests on with this release (decision 0054 item 2; decision 0056 items 2 and 3).

## Release builds against core's published executables (batch 46, 2026-12-01; decision 0057 item 1)

The clerk built `.work/build_cpu_v10` and `.work/build_gpu_v10` (2026-11-29 01:21 PST) from
main after the merge 8e2380066; tag `core-v0.10` on 87da91ef; `git diff --stat core-v0.10
main -- athenak/src python problems scripts docs` is empty on 2026-12-01 [VERIFIED]. Checksums
differ from core's published files, as builds in other directories do (processors f6a6640a...
against `core_nrpic_v10/athena_cpu` 5be57988...; card a26c3377... against
`core_nrpic_v10/athena_gpu` 4bf54986...). Prediction V10: `tracks/core/JOURNAL.md`, entry
2026-12-01T12:37Z.

| Check | Run | Result |
|---|---|---|
| `.work/build_cpu_v10/src/athena` against `scratch/core/exe/core_nrpic_v10/athena_cpu`, `regress_v04.py`, twelve set-ups, 3 cores | core-20261201-123540-b455ed1 (figure core-20261201-125700-9e390ec) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (V10 held). Figure looked at: twelve bars, one colour |
| `.work/build_gpu_v10/src/athena` | none | NOT DONE, as for v0.7 to v0.9: a CUDA build does not run on processors, and card runs with deposition are not byte-reproducible from run to run. Same source tree as `core_nrpic_v10/athena_gpu`, whose card check passed (q0115, job 5818) |
