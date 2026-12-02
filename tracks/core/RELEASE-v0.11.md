RELEASE core-v0.11 01202bb73d6adae7307055bd1636bf3ecd93f503 REGRESSION PASS, CARD CHECK PASS (three clauses of the prediction failed as written, below)

Card check of the card executable of this source: PASS for what the release changes, run
core-20261201-173333-701937c (shared-queue entry q0136, label core-nt-card, Slurm job 6012,
COMPLETED 2026-12-01 19:40Z, six cases in 6 min 19 s, about 0.11 card-hours), judged by the
registered analysis core-20261201-195530-2e8ab13 (`analysis/noise_tensor/t_card.py`; figures
`fig_t8_ratio_128.png`, `fig_t9_usr_128.png` looked at), the constraint-record clause tested
further by core-20261201-200454-5d71333, core-20261201-200725-b0bd9df and
core-20261201-201357-0d36ff3 (`analysis/b50/k1_con.py`, figure `fig_k1_con.png` looked at).
Three clauses of prediction K failed as written and stay on record (section "Card check").
Track E's independent card run of its tests T8 and T9 on the same executable (q0137, run
E-20261201-153921-9bc2b1f, read by E-20261201-185141-cfbc687) is a second witness: T8(a),
T8(c), T9(b) held; nothing named blocking. Track E's independent check of the processor
build names nothing blocking (`tracks/E-stoch-inf/tensor/check/CHECK.md`, decision 0061
item 1).

# Release core-v0.11: branch core/noise-tensor on top of core-v0.10

Prepared and made final by the lead of core on 2026-12-01 UTC (batch 50, session
core-lead-50; batch 48 had left this file unreleased for want of the card check). The
commit of the first line is the source commit (last change of `athenak/`); `core/nrpic`
holds it through the merge 794cf797, and `git diff 01202bb7 HEAD -- athenak python problems
scripts` is empty at every commit of this session [VERIFIED]. Options, what changes without
an option (nothing), what is not done: `tracks/core/CHANGELOG.md`, section core-v0.11.
Interface texts (to be copied to `coord/INTERFACES/` by the clerk): `tracks/core/interfaces/
noise_tensor.md` (new) and `tracks/core/interfaces/rng.md` (section 6.2 changed: dof 1 and 2
of stream 3 are in use). Predictions and outcomes: `tracks/core/JOURNAL-noise-tensor.md`
(branch: derivation, entries 1 to 7; prediction K in entry 3) and `tracks/core/JOURNAL.md`
(batch 48: B2, B2a, B3; batch 50 from 19:55Z: KJ, KM, KP, the release judgement, R11, T11,
B4, Q11, M11).

## What it adds, in one paragraph

The tensor (graviton) stochastic source of arXiv:2401.08530 (section "Stochastic
gravitons"), which arXiv:2512.14649 names and does not implement, beside the scalar sources
of `<scalar_field> noise = mukhanov_sasaki`: with `<scalar_field> noise_tensor = true` a
tensor part of the initial slice of `<problem> id = stochastic` (gt_ij, At_ij, Gamma^i) and
one kick on the traceless extrinsic curvature, d_t At_ij += -(1/2) alpha_b T^h_ij, in every
stage, two polarisations per mode with amplitudes of their own random streams (dof 1 and 2
of stream 3). Options `noise_tensor_mode_file`, `noise_tensor_scale`, `noise_kick_tensor`
(false: a tensor initial slice without later kicks, the set-up of lattice work that puts all
tensor modes into the initial data, which Track E's comparison needs), `noise_tensor_mode_eq
= shells | lattice`, `noise_tensor_modes_dump`, `dump_tensor`. Uniform periodic mesh, one
rank, cards and processors. With the option absent every output has the bytes of core-v0.10.

What it does not do (decision 0060 item 2; say so wherever it is used): at `noise_level = 2`
the tensor sector runs with uniform coefficients (neither paper gives a tensor equation with
local ones); uniform mesh and one rank; no tensor power per shell during the run (it is read
from dumps).

## Processor evidence (merged tree, serial build `wt/core/.work/build_cpu_v11rc`, 430 s on 3 jobs, sha256 3f168be7...)

| Check | Run | Result |
|---|---|---|
| R11 byte regression against release `.work/build_cpu_v10/src/athena`, twelve set-ups, 2 cores | core-20261201-202347-756f17e (figure core-20261201-203329-53c7f6a) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (R11 held). Figure looked at: twelve bars, one colour. The branch's own build of the same source gave the same (core-20261201-134705-01202bb) |
| T11 the branch's scalar-field regression (`noise_tensor/t_regress.py`, ten decks for 12 cycles and four continued from a restart file) with the merged build against core-v0.10, 2 workers | core-20261201-202358-b87f621 | 180 files identical, none in another class: held. `flrw_dust_field` not run (needs a particle file; no scalar noise in it). Figure looked at |
| B4 the battery's analysis from the merged tree (`t_runs.py --analyse-only`, the T2 row fix applied in the merge) | core-20261201-202940-19a088c, compared by core-20261201-203130-599a59a | 462 numeric leaves equal to the analysis of record core-20261201-164046-e13653b, none differing; the same flags (G not held) |
| Q11 `restart_test.py` (restart outputs across cuts at every residue of the record interval and a chain) against release core-v0.10 | core-20261201-202403-b4cf7f3 | ALL OK. Figure looked at (the script labels the reference "v0.7") |
| M11 MPI build of the merged tree (`.work/build_cpu_mpi_v11rc`, `mpi_smoke_v08.py`) | core-20261201-202817-ba9896a | held: one rank writes the 17 files of the serial build byte for byte; two ranks equal one rank (0.0). The tensor option itself stops on several ranks (not exercised) |
| The branch's battery on its own build of the same source (T0b to T10, G, L, B, F, I, U, M; 27 runs) | core-20261201-133628-edb953a and the runs of `JOURNAL-noise-tensor.md` entries 3 to 7; analysis with the corrected criteria core-20261201-164046-e13653b (batch 48) | flags of record: T0b, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, L, B held; **G not held** (e at most 3.84e-5 with the lapse up to 1.62, against 1e-5 as written). The first wordings of T1, T2, T3, T5, T9 and T0b failed and stay failed on record (branch journal entries 2 and 5; `JOURNAL.md` B2 to B3) |
| Track E's independent check (processor build, 32^3 and 64^3; own decks, own synthesis, own TT reader) | `tracks/E-stoch-inf/tensor/check/CHECK.md` and `stage/G2T/CHECK_VERDICTS.md` on `track/E-stoch-inf` (9f2030b7) | "Blocking for release core-v0.11: none". Failures as written with causes named there (T1(a) rounding of 1 + h; T3/T4 rounding floors; T9(c)); `noise_kick_tensor = false`, `nghost` 2 and 3, `noise_background_eq = evolved` held (E-20261201-154640-665bb5f); the odd part of M_i is an amplitude-independent rounding floor (E-20261201-155447-30e43bd, E-20261201-162901-79228c8) |

## Executables

Published 2026-12-01 by the lead of core in a new directory,
`/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v11/` (COMMIT, SHA256SUMS, READY,
`examples/`): `athena_cpu` (serial; the build of R11, T11, Q11, sha256 3f168be7...),
`athena_cpu_mpi` (Open MPI; the build of M11, 8bd69eac...), `athena_cpu_omp` (below) and `athena_gpu` (one A100; copy of
`scratch/core/exe/core_noise-tensor/athena_gpu`, df1e1dae..., the executable that q0136 and
q0137 ran), all of the source tree 01202bb7. `athena_cpu_omp` (threaded, Kokkos OpenMP, 4b88263c...) was compiled from the same tree in `.work/build_omp_v11rc` at the end of the session and run in no test (not a byte reference). The branch's directory
`scratch/core/exe/core_noise-tensor/` stays. The release builds `.work/build_{cpu,gpu}_v11` in
the main checkout are the clerk's.

## Card check

Run core-20261201-173333-701937c: six runs of the card build in one job (list
`analysis/noise_tensor/card.list`), all with status 0. Prediction K: `JOURNAL-noise-tensor.md`
entry 3 (05:47, written before the processor battery ran), unchanged; what I expected of each
clause knowing the battery: `JOURNAL.md` prediction KJ (19:55Z), with the release rule fixed
before the numbers (clauses that fail on the card by the same amount and for the same
established cause as on the processors do not block; a card/processor difference beyond
rounding blocks).

| Prediction (entry 3) | Outcome |
|---|---|
| K1 `k1_la32` (tensor only, `lattice`, 32^3, t = 6) against processor run `c_la25`: TT coefficients of gt per dump within 1e-9 rms relative; mesh against lockstep on the card e <= 1e-5; constraint records within 1e-6 relative after t = 0.5 | coefficients 1.03e-10 at most over 13 dumps: **held**. e = 2.3253981e-5 on the card against 2.3253982e-5 on the processor (equal to 3e-9): the bound 1e-5 **failed as written**, as T2 did on processors (cause established by test F, run core-20261201-141852-08d810e: second-order terms of the tensor field, which vanish with the amplitude). Constraint records: <\|H\|/[H]> 5.5e-6, <\|M\|/[M]> 2.5e-3 at most: **failed as written**. Tested (KM, KP): the M record of this run decays to a few times its rounding floor (2e-15 to 5e-15) after t = 4.4; a processor run whose step differs from c_la25 by 1e-12 differs from it by 0.39 (<\|M\|/[M]>) and 2.4e-4 (<\|H\|/[H]>), 160 and 40 times more than the card does, so the card lies inside the processor's own spread [VERIFIED by runs core-20261201-200725-b0bd9df, core-20261201-201357-0d36ff3]. My own prediction of that spread (within a factor 10 of the card's) failed: the pair differs far more |
| K2 `k2_sc32` (scalar-only deck) against `k2_s032` (tensor deck, `noise_tensor_scale = 0`) on the card: every file of the scalar field byte-identical | 16 of 16 files identical: **held** on the bytes (the script asks for more than 20 files and says "not held", a fault of the script, as T0b on processors) |
| K3 `k3_sr128` (quadratic, 128^3, `noise_nmax2 = 1024`, both sectors, t = 8.44): mesh over linear ratio within 1 per cent for \|n\|^2 <= 256; lockstep ratio over 16 eps1 at crossing in [0.975, 0.99]; tensor e below 1e-2 at the end, below 2e-4 for \|n\|^2 <= 256 | 0.999992 to 1.0000096 (all 854 shells 0.99952 to 1.00062); 0.98224 to 0.98363; e 2.54e-4, low shells 5.39e-6: **held** |
| K4 `k4_usr128` against its scalar-only twin `k4_usr128s` (t = 10.43): both to the end; tensor e below 1e-2; phi with against without tensors below 1e-3 of rms(delta phi); constraint records within a factor 1.5 of the twin after t = 0.5; cost factor at most 1.6 | both to t = 10.43; e 2.50e-4; phi 6.2e-7; cost 1.070 (14.54e6 against 13.60e6 zone-cycles per second): **held**. Constraint records: H ratio 0.95 to 28.9, M ratio 1.0004 to 9.2: **failed as written**, as T9 on processors (7.8 and 2.05 at 32^3) and in Track E's q0137 (29.1 and 9.26); the H part is the first-order term of the Hamiltonian diagnostic (`noise_tensor.md` section 8) |

Verdict of the lead [VERIFIED for every number above; JUDGEMENT that this suffices, as for
core-v0.8, whose card check passed with K3 in part refuted]: the card build does what the
processor build does wherever the release changes something; the three clauses that failed
as written fail by the same amount, or inside the same spread, on the processors. The card
check does not run a restart, the `shells`-against-`lattice` pair or the options `noise_kick_
tensor = false` and `noise_level = 2` with tensors on the card.

## Not done in this release

Local coefficients of the tensor sector at `noise_level = 2`; several MPI ranks and refined
meshes (the option stops); tensor power per shell during the run (read from dumps); options
no run of core exercised (`noise_kick_tensor = false`, `noise_background_eq = evolved` with
tensors, `nghost` 2 and 3: run by Track E's check and held; `<problem> slice_window = false`
and `noise_level2_background = friedmann` with tensors: no run at all); the criterion G of the
battery not held as written (3.84e-5 against 1e-5); the scalar-induced tensor power not
separated from discretisation. CHANGELOG, section core-v0.11.

## For the release clerk

Merge `core/nrpic` into main; tag `core-v0.11` on the source commit of the first line
(01202bb7), or on the merge on main after comparing the source trees (`git diff 01202bb7
<merge> -- athenak python problems scripts` empty); build `.work/build_gpu_v11` and
`.work/build_cpu_v11` from that source. Copy to `coord/INTERFACES/`: new
`tracks/core/interfaces/noise_tensor.md`; replace `rng.md` by `tracks/core/interfaces/rng.md`
(section 6.2: dof 1 and 2 of stream 3 are the two tensor polarisations of `noise_tensor`).
CLAUDE.md row: the tensor stochastic sources (`<scalar_field> noise_tensor` and its six
options, `noise_kick_tensor = false` for a tensor initial slice without kicks), nothing
changes without an option, uniform coefficients of the tensor sector at noise level 2,
uniform mesh and one rank, no tensor power per shell during the run; executables
`scratch/core/exe/core_nrpic_v11/`. Compare a release build with core's `athena_cpu` by
`analysis/release/regress_v04.py` (75 items) as for core-v0.10. Another session of core
works on `core/multi-field` (several scalar fields, on top of this candidate; decision 0062):
that branch is not part of this release.

## Release builds against core's published executables (batch 52, 2026-12-01; decision 0057 item 1)

The clerk built `.work/build_cpu_v11` and `.work/build_gpu_v11` (processors 2026-12-01 12:47
PST) from main after the merge 29187c4d; tag `core-v0.11` on 01202bb7; `git diff --stat
core-v0.11 main -- athenak/src python problems scripts docs` is empty at 21:07Z [VERIFIED].
Checksums differ from core's published files, as builds in other directories do (processors
21b0efa2... against `core_nrpic_v11/athena_cpu` 3f168be7...). Prediction V11:
`tracks/core/JOURNAL.md`, entry of 2026-12-01T21:08Z.

| Check | Run | Result |
|---|---|---|
| `.work/build_cpu_v11/src/athena` against `scratch/core/exe/core_nrpic_v11/athena_cpu`, `regress_v04.py`, twelve set-ups, 2 cores | core-20261201-210758-b673c5a (figure core-20261201-211804-ee49755) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS (V11 held). Figure looked at: twelve bars, one colour. The run directory holds 7.5 GB of outputs of both executables (superseded now; `DISK.md`) |
| `.work/build_gpu_v11/src/athena` | none | NOT DONE, as for v0.7 to v0.10: a CUDA build does not run on processors, and card runs with deposition are not byte-reproducible from run to run. Same source tree as `core_nrpic_v11/athena_gpu`, whose card check passed (q0136, job 6012; decision 0063 item 1) |
