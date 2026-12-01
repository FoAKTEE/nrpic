# G2T: the tensor sources as an addendum to Track E's G2 (decision 0057 item 5(c))

Opened 2026-12-01 by the lead of E-stoch-inf (batch 47), before any implementation exists (core's branch
`core/noise-tensor` holds no commit beyond main at this date). The criteria are those of
`tensor/spec/TESTS.md` (fixed 2026-12-01 by the spec session, commit 056261198), listed here with who runs
what and Track E's own check. Judged on 2026-12-01 (batch 48) on the processor build: the State column below points
to `CHECK_VERDICTS.md` (verdicts as written and under the dated amendments of TESTS.md); the card rows wait for q0137.

| Item | What (TESTS.md) | Criterion (abridged; TESTS.md governs) | Core runs | Track E reruns with | State |
|---|---|---|---|---|---|
| T0 | neutrality | option absent: 75 regression items and SR64 byte-identical to core-v0.10; scale 0: identical except new lockstep rows | branch vs `.work/build_cpu_v10` | `tensor/check/inputs/tests.list` T0r, T0a, T0s; `cmp` | held (CHECK_VERDICTS) |
| T1 | kick and slice fields, one step | max difference below 1e-12 of the rms, six components, (a) slice, (b) kick T^h | SR64 tensor only | tests.list T1; synthesis from the mode file, Philox twin, own polarisation rule (`tt_power.py`, A7) | At, T^h held; gt diagonal failed as written, held under A1 |
| T2 | tensor only, linear regime | e <= 1e-4 at every dump; e(0.25)/e(0.125) in [12, 20]; continuum offset within 2x of R9 | SR64 at 1e-3 | T2a, T2b; `tensor/spec/ref` sourced_system with qq^2 | held |
| T3 | constraints second order | O[M] < 1e-12 rms(qh At); E halves to [0.24, 0.26]; O[H] = stencil residual within 1e-3; continuum control fails as it should | SR64 scales 1, 1/2, -1, continuum | T3p, T3h, T3m, T3c | (i), (iii), (ii)/(iv) without s = 0 failed as written; held under A2-A4 (one dump of E[M] fails A4); (v) held from t = 0.79 |
| T4 | det, trace, transversality | all at or below 1e-13 (det, trace), 1e-12 (divergence), TT fraction >= 1 - 1e-10 | T3 and T5 runs | `tt_power.py dump` (TT fraction) | det, trace, TT held; divergence failed as written after t = 0, held under A2 |
| T5 | scalar + tensor vs scalar | scalar fields at t = 0 and scalar noise bit-identical; R^NR change <= 1e-4, odd; spectrum per shell <= 1e-4 | SR64 A, B, C | T5A, T5B, T5C | (a), (c) held; (b) change held, even part failed as written (5.8e-8), held under A6 |
| T6 | step convergence | per-mode h order 3.6-4.4 | SR64 at 0.25, 0.125, 0.0625 | T5B, T6b, T6c | held (16.09) |
| T7 | exact restart | byte-identical after t = 2 | SR64 straight and restarted | T5B and T7r (by hand, `-r`) | held (78/78 files, 133/133 lines) |
| T8 | ratio, quadratic deck | Delta[h^TT] vs realisation within 1e-3 (k <= k_max/2); r_meas vs R6 per shell within 3 sigma; median r/(16 eps1) = 0.983 +- 0.01 | SR256 card (or SR128) | `tt_power.py dump` on the card dumps, R6 of `tensor/spec/fig/predictions.json` | card 128^3 (q0137, branch card build, before core's q0136): (a), (c) held; (b) 7/854 beyond 3 sigma, none beyond 5 (CHECK_VERDICTS; E-20261201-185141-cfbc687) |
| T9 | inflection deck, both sectors | scalar spectrum within 1e-3 of USF256 (E-20261123-021204-2f573ec); constraints within 1.5x; Fig. 6 tensor medians of R8 within 20 % | USR256 card | as T8 and `repro/figs` Fig. 6 reader | card 128^3: (b) held (1.2e-6); (c) failed as written (H 29.1, M 9.26) and for M under A7; (a) not read, (d) needs 256^3 (CHECK_VERDICTS) |
| T10 | lattice power | box variance = realisation's own sum within 1e-4; within 3 sampling sd of the expectation (recomputed for nmax2 = 64) | T3p | `tt_power.py` (Parseval, A4) | held (4.5e-5; z = +0.84) |

Track E's readers: `tensor/check/tt_power.py` (TT projector, polarisation amplitudes, shell power, box
variance; its analytic tests A1-A8 in `tensor/check/JOURNAL.md` entry 1). Reference: `tensor/spec/ref/`.
Card time (T8, T9): from Track E's allotment (decision 0057 item 5(c)); about 0.9 card-hours plus the tensor
overhead core measures.

The capability is judged as G2T only after core's branch executables are published with a READY that names an
example deck per option (request R-T4 of `tensor/spec/README.md`), every row above has a verdict with a run id,
and a fresh verifier has rerun at least T1, T3 and T10 from the dumps.
