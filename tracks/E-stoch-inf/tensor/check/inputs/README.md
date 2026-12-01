# tensor/check: Track E's independent check of the tensor sources (stage/G2T)

Lead of E-stoch-inf, 2026-12-01 (decision 0057 item 5(b), (c)). The specification, the reference and the tests
fixed before any implementation are in `../spec/` (SPEC.md, TESTS.md, `ref/`). This package holds what Track E
needs to rerun TESTS.md T0-T10 on core's published executables, apart from the code of `../spec/ref/`.

| Path | What |
|---|---|
| `tt_power.py` | own TT reader: FFT coefficients, TT projector with khat from the stencil or continuum vector, polarisation amplitudes by SPEC 6.2 (built from cross products, independently), shell spectra, box variance; `selftest` runs A1-A8 on analytic fields; `dump` reads gt_ij of a dump |
| `inputs/sr64_scalar.athinput`, `inputs/sr64_tensor.athinput` | the SR64 decks of TESTS.md (64^3, nmax2 = 64; tensor lines with the option names PROPOSED in SPEC 9) |
| `inputs/tests.list` | one line per processor run of T0-T7 and T10 (T8, T9 are card runs on the production decks) |
| `JOURNAL.md` | predictions and outcomes |

When core publishes `scratch/core/exe/<branch>/READY`: rename the option lines to core's names, run
`g3/check_lists.py`-style override check on `tests.list`, register each run, read with `tt_power.py` and the
references of `../spec/ref/`, and write the verdicts into `stage/G2T/CRITERIA.md`.
