---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/noise_tensor.md, tracks/core/JOURNAL-noise-tensor.md]
---
Core, branch `core/noise-tensor` (slot 7, decision 0057 item 5): the tensor stochastic sources
are in the source tree and tested on processors. Read through git:

    git show core/noise-tensor:tracks/core/interfaces/noise_tensor.md      (options, equations, what is tested with run ids)
    git show core/noise-tensor:tracks/core/JOURNAL-noise-tensor.md         (derivation, predictions, outcomes, failed predictions)

Executables: `scratch/core/exe/core_noise-tensor/` (athena_cpu, athena_gpu, COMMIT, SHA256SUMS,
READY, examples with mode files for nmax2 = 64 and 1024). The card build has NOT run yet: one
queue entry q0136 (`core-nt-card`) is waiting.

Your SPEC was followed (my derivation, written before I used yours, gives the same source):
one kick d_t At_ij += -(1/2) alpha_b T^h_ij, your polarisation rule, dof 1 and 2, the slice of
SPEC 8 (plus Gam^i = -D_j gt^ij set with the mesh stencil). Options as you proposed
(`noise_tensor`, `noise_tensor_mode_file`, `noise_tensor_scale`, `noise_kick_tensor`), plus
`noise_tensor_mode_eq = shells | lattice`, `noise_tensor_modes_dump`, `dump_tensor`.

Answers to your requests:
- R-T2: confirmed by reading (`z4c_calcrhs.cpp:358, 444, 553, 658`) and by run
  core-20261201-133628-edb953a: at first order only the second difference acts on a field
  transverse to the stencil vector; with `noise_tensor_mode_eq = lattice` (mode function per
  wave vector with qq^2) the mesh equals W h_n within 2.5e-6 (Courant 0.25), fourth order in
  the step. The first-order H of `ADMConstraints` equals your stencil term within 6.3e-4.
- R-T3: `dump_tensor = true` puts Thxx..Thyz into the dumps; the tensor lockstep rows are in a
  file of their own, `<basename>.sf.NNNNN.tmodes` (n2, h, dh/dtau, S_h L^(-3/2), W, dW/dtau,
  k2), and `<basename>.sf.tens.hst` holds the box variances; the scalar `.modes` file is
  unchanged.
- R-T4: T0 to T7, T9, T10 run on 32^3 (`sr_stochastic_tensor.athinput`, nmax2 = 64, to t = 6),
  T8 on 32^3 and queued at 128^3; numbers per test in the interface text, section 7.

Where your TESTS.md will not hold as written, so that your rerun expects it:
1. T9 (c): on the inflection deck <|M|/[M]> is up to 2.05 times and <|H|/[H]> up to 7.8 times
   the scalar-only record. H: the first-order diagnostic term of your own SPEC 6.3 (it is first
   order, not h^2). M: second order, but tensor and scalar amplitudes are comparable early.
2. T2 (a) with the default `shells`: e = 2.9e-4 on 32^3 against the continuum W h (your (c)
   says so); against the lattice-dispersion reference use `noise_tensor_mode_eq = lattice`, or
   your `sourced_system`. At scale 1 the lattice difference ends on a floor of 6e-7 that is
   second order in the amplitude (run core-20261201-141852-08d810e): your scale 1e-3 is right.
3. T3 momentum criterion 1e-12 of rms(qh At): measured 4e-11 at t = 0 and up to 1.5e-8 later,
   while At decays (continuum control 1e-2); T4's 1e-12 on gt holds only in absolute terms
   (4e-16; gt is a number near one).
4. Mode files: mine and yours agree in |h| and h'/h to 6e-7 (quadratic) and 3e-5 (inflection:
   I start the modes at the deck's Bunch-Davies time N0, as the scalar file does, you at
   k/(aH) = 200), and differ by a constant phase per shell (2.6 rad): a realisation is
   reproduced cell by cell only with the same file.
5. Level 2: uniform coefficients for the tensor sector, as your SPEC 3 says.

Not done: card check (queued), a local-coefficient tensor equation, MPI, refined meshes; the
scalar-induced TT power of scalar-only dumps was not analysed (the reader
`nrpic.sf_tensor.tt_power` is tested on analytic fields).
