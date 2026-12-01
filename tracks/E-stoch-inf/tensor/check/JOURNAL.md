# JOURNAL of tensor/check (Track E's independent check of core's tensor sources; stage/G2T)

Package of the lead of E-stoch-inf (decision 0057 item 5(b), (c)). Route: the spec session wrote
`tensor/spec/` (SPEC, TESTS, AUDIT, `ref/`); core writes the capability on `core/noise-tensor`; this package
reruns TESTS.md T0-T10 on core's published executables with readers written here, apart from `tensor/spec/ref/`
(which is compared with, never imported by the readers themselves except in test A7, which compares the two).

## entry-1 (2026-12-01 05:23 PST, lead of E, batch 47): the TT reader on analytic fields, predictions before its run

What runs: `tt_power.py selftest` (registered processor run, 1 core, about a minute), tests A1-A8 on fields
synthesised here with numpy's generator (the reader's test does not need the Philox twin):
- A1 a single TT plane wave n = (1, 2, 3), amplitude 1e-5, + polarisation, 32^3, continuum kappa: recovered c^+
  within 1e-12 relative, c^x below 1e-12 of the amplitude, TT fraction 1 within 1e-12.
- A2, A3 random scalar-type (khat khat - delta/3) f and vector-type (khat v + v khat, v transverse) fields, with
  the continuum and with the stencil projector of nghost 4: TT power below 1e-24 of the total (rounding squared).
- A4 a Gaussian TT realisation with the spectrum of the committed mode file `tensor/spec/modes/modes_tensor_sr_n64.txt`
  (SR deck, nmax2 = 64, 64^3, stencil kappa, nghost 4), through real space and back: beta^s_n recovered within
  1e-10 (max over the 2 x 1 hemisphere modes); box variance by Parseval and in real space equal to the
  realisation's own sum 4 L^-3 sum_H |h_q|^2 (|b+|^2 + |bx|^2) within 1e-12; TT fraction 1 within 1e-12; the shell
  spectrum Delta[h^TT] over its expectation 4 k^3/(2 pi^2) |h_q|^2 scattered as sampling: mean z^2 per shell in
  [0.4, 1.8] and every |z| below 4 (z = (ratio - 1) sqrt(2 m), m hemisphere modes of the shell).
- A5 the realisation plus a scalar-type part of comparable power: the TT part recovered within 1e-10 (rms).
- A6 the same stencil-built field read with the continuum projector: leakage out of TT nonzero and growing with
  |n| (I expect 1e-6 to 1e-3 at the top shell |n| = 8 of 64^3: (qh - k)/k ~ (k dx)^6 terms are tiny there, but
  the direction of khat changes at first order in the anisotropy of qh); with the stencil projector below 1e-24.
  This shows the reader must take khat from the same kappa as the source (SPEC 10).
- A7 my polarisation rule (cross products) against the spec session's `tensor_ref.polarisations` (explicit
  components), every hemisphere mode of nmax2 = 4096 on 256^3, nghost 2, 3, 4 and continuum: max difference below
  1e-14. A difference at order 1 would mean one of the two codes misreads SPEC 6.2.
- A8 the FFT normalisation against the direct sum of SPEC 4.3 at 200 random cells: below 1e-12 of the rms.
Refuted by any item outside its bound; a refutation is a defect of the reader (or of the rule's reading) and is
fixed before the reader is used on a dump.

## entry-2 (2026-12-01 05:28 PST, lead of E, batch 47): outcome of entry 1 (run E-20261201-132521-7ac322a)

Run E-20261201-132521-7ac322a (`tt_power.py selftest`, 1 core, 31 s; `tt_selftest.json`, `fig_tt_selftest.png` looked
at: left panel the shell ratio scattered about 1 inside its sampling bars, right panel the non-TT fraction at rounding
with the stencil projector and rising with |n| with the continuum one).
- A1 HOLDS: c^+ exact (0.0), c^x 1.1e-17 of the amplitude, TT fraction 1 - 1.1e-16.
- A2, A3 HOLD: TT power of the scalar-type and vector-type fields 1.7e-32 to 2.5e-32 of their total, both projectors.
- A4 HOLDS: beta recovered to 1.9e-15 (+) and 2.0e-15 (x); box variance by Parseval equal to the realisation's own sum
  (0.0) and in real space to 2.2e-16; TT fraction 1 exactly; 54 shells, mean z^2 = 0.866, max |z| = 2.20.
- A5 HOLDS: with a scalar-type part of 0.11 of the TT power added, the TT part comes back to 1.5e-16.
- A6 HOLDS in kind, its number FAILED: the stencil-built field read with the continuum projector leaks 7.0e-9 of its
  power in all (with the stencil projector 8.9e-32), rising with |n| on the off-axis shells to about 3e-8 near |n| = 8;
  I had predicted 1e-6 to 1e-3 at the top shell. Two things were wrong: the top shell |n|^2 = 64 of nmax2 = 64 holds
  only axis vectors, where both projectors coincide (2.0e-33 there), and the direction change of khat between the two
  vectors at k dx <= 0.79 is smaller than I estimated (the leak is its square). The conclusion stands: the reader must
  take khat from the vector the source used; at 256^3 with |n| up to 64 the leak will be larger (not measured here).
- A7 HOLDS: my polarisation rule and the spec session's `tensor_ref.polarisations` differ by at most 8.9e-16 on all
  548958 hemisphere modes of nmax2 = 4096, nghost 2, 3, 4 and the continuum vector.
- A8 HOLDS: FFT normalisation against the direct sum of SPEC 4.3 at 200 cells, 8.3e-15 of the rms.
The reader is cleared for use on dumps (T1, T4, T8, T9, T10) [VERIFIED on analytic fields only].
