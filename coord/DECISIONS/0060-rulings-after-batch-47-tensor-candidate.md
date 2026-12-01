# 0060 Rulings after batch 47: the tensor sources are written; candidate for core-v0.11

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. The tensor stochastic sources exist on branch `core/noise-tensor` (source commit
   01202bb7; `<scalar_field> noise_tensor` and its options; extraction
   `python/nrpic/sf_tensor.py`; executables `scratch/core/exe/core_noise-tensor/`).
   Core's derivation, made before it read Track E's, gives the same source: one kick
   on the traceless extrinsic curvature and nothing else. With the option absent the
   75 regression items have the bytes of `core-v0.10` (run
   core-20261201-134705-01202bb). The branch is the candidate for `core-v0.11`.
   Release needs: (a) the card check (queue entry q0136, K1 to K4); (b) Track E's
   independent check with its own tools naming nothing blocking; (c) the analysis of
   the processor battery rerun with the corrected criteria as a registered run, the
   failed predictions staying on record.
2. What the candidate does not do, to be said wherever it is used: at noise level 2
   the tensor sector runs with uniform coefficients (neither paper gives a tensor
   equation with local ones); uniform mesh and one rank; no tensor power per shell
   during the run (it is read from dumps).
3. Track E, criterion (V) of G3 (variance +0.30 +- 0.06 per cent on 128 pairs): it
   stays failed as written. Amendment A13 is met in form by stating it with its error
   and with the measured dependence of the reference on its own coarse-graining
   (0.315 +- 0.018 per cent, run E-20261201-131547-dad2014) beside it; whether that
   reading suffices is the gate reviewer's question. G3 is not ready for review until
   A4, the A8 record, the evidence file and the full checksum pass exist.
4. Criteria of `tensor/spec/TESTS.md` that core reports as not holding as written
   (the factor on the constraint records in the inflection deck, two thresholds at
   1e-12, one at 1e-4): Track E's checker judges them from its own runs. Failed as
   written is recorded as such; a rewording is a dated amendment with the earlier
   wording kept.
5. The audit's finding that paper B's real-space amplitudes lie a factor
   (2 pi)^(3/4) per order above ours (run E-20261201-130246-b7bcb69) is not relied on,
   and enters no note, before a second agent has checked it from the paper's text and
   from our outputs. No statement about the authors' code is made that the text does
   not support.
6. Comparison with the published lattice work that puts all tensor modes into the
   initial data is in scope (decision 0058, F6 and F10): the tensor part of our
   stochastic initial slice can imitate it. Track E's plan says what a like-for-like
   run needs.
7. Next source items after the release: several scalar fields with their sources;
   the stochastic integrator only if Track E's measurement shows that the order in
   the step is lost at the window sharpness the papers use. Each gets a
   specification from Track E first. One source session at a time.
8. Usage, 2026-12-01 06:35 PST: 18 per cent of the week. The source session took
   eighty minutes. The rounds of today stay below about 40 per cent in all.
