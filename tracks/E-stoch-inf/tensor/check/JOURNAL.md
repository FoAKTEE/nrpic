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
