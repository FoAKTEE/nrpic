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

## entry-3 (2026-12-01 06:55 PST, helper tensor/check, batch 48): set-up and predictions of T0 and T1 (before any run)

Executables (read-only): branch `scratch/core/exe/core_noise-tensor/athena_cpu` (sha256 4a10d416..., COMMIT
30590b48, source of athenak/ unchanged since 01202bb7) and release `.work/build_cpu_v10/src/athena` (core-v0.10).
Option names: the four tensor lines of `inputs/sr64_tensor.athinput` already carry core's names (READY); added
`noise_tensor_mode_eq = shells`, `noise_tensor_modes_dump = true`, `dump_tensor = false`,
`noise_background_eq = constraint` (core's defaults), so that every variant sets them on the command line.
Mesh: T0 and T1 on SR64 as TESTS.md says (64^3, nmax2 = 64); the evolution tests (T2-T7, T10) on 32^3 with the
same mode set (nmax2 = 64, k dx up to pi/2 at the top shell), core's mesh, because a 64^3 run to t = 8.5 costs
hours on one core (timing below); one 64^3 member for the mesh pair of item (3). Disk: run outputs under
scratch/E-stoch-inf/<run_id>/ (/data, 7.0 TB free at 06:40; this package writes a few GB at most).

Background at t* from the deck alone (no integration): H0 = 1.0000000000000002, eps1 = 0.0111071048,
eps2 = -0.0221331477 (Launay sign), a = 1; window x = 5 ln(H0/|n|), W(|n| = 1) = 1/2.

**T0 (neutrality; SR64, nlim = 64).** T0r = scalar deck on core-v0.10, T0a = scalar deck on the branch,
T0s = tensor deck with `noise_tensor_scale = 0` on the branch. Predict: (a) T0a against T0r: every output file
byte-identical (dumps, `.sf.hst`, `.sf.con.hst`, `.modes`, history), restart files identical after their header.
(b) T0s against T0a: every dump, `.sf.hst`, `.sf.con.hst`, `.modes` byte-identical; T0s has in addition
`.tmodes` files and `.sf.tens.hst` with zeros in the field columns; restart files differ (input text in the header,
the lockstep side file longer by four numbers per shell). Refuted by any differing byte of a common data file.

**T1 (slice and kick; SR64 tensor only, one cycle, dumps at t = 0 and after the step, `dump_tensor = true`).**
My synthesis: hemisphere modes |n|^2 <= 64 (1054 [count from the reader]), beta^s_n from Track E's own Philox
re-implementation (`noise/ref/philox_ref.mode_alpha`, seed 20261115, dof 1 = +, dof 2 = x, epoch 0), polarisation
tensors from the stencil vector of nghost 4 by my cross-product rule (`tt_power.eps_tensors`, A7), h and h' from the
committed mode file, W, W', W'' from the algebraic background above, field placed by inverse FFT with the phase of
the cell centres x - x0 = (j + 1/2) dx (checked against the direct sum of SPEC 4.3 at random cells), then
gt = (delta + H) det^(-1/3), At = -(1/2) B with the trace w.r.t. gt removed. Predict:
- (a) At_ij at t = 0 equal to mine within 1e-13 of rms(At) (criterion 1e-12 holds);
- (a) gt_ij - delta_ij: NOT within 1e-12 of its rms. rms(h_ij) at t = 0 is about 7e-7 (box variance
  4 L^-3 sum |W h|^2 dominated by |n| = 1, W = 1/2), and a number 1 + h_ij carries a rounding of 1.1e-16 absolute,
  so the max difference over cells is 1e-16 to 4e-16 absolute, i.e. 1e-10 to 6e-10 of the rms: the criterion fails as
  written for a reason of arithmetic and the difference may even pass the refutation bound 1e-10 without any
  defect. The meaningful bound is absolute: at most a few units of the last place of 1 (<= 1e-15).
- (b) T^h_ij of the dump equal to the synthesis from the S_h column of the `.tmodes` record next to the same dump
  within 1e-13 of rms(T^h), and that S_h, W, W' and h at t = 0 equal to my algebraic values (h: the mode file) within
  1e-12 relative. If the t = 0 dump holds no kick field (written before the first right-hand side), (b) is judged
  on the dump after the first step against the record next to it, plus the record's S_h at that stage time against my
  reference mode function and window (then within 1e-8 relative, the lockstep's own time error).
Refuted by a difference above 1e-10 of the rms in At or T^h (basis, sign, polarisation, phase, key or normalisation
show at order one), or above 1e-14 absolute in gt.
