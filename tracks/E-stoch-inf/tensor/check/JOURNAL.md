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

## entry-4 (2026-12-01 06:55 PST, helper tensor/check): predictions of T2-T7, T10 and of the open items, before the runs

(Correction of entry 3: its header time "06:55" was written by hand and is wrong; the entry was committed at 06:40 PST,
before run E-20261201-144230-0d0a8e9 started at 06:42.)

Reference numbers from run E-20261201-144900-4d5ce26 (`tcheck.py predict`, Track E's reference only: background,
window, mode solver of `tensor/spec/ref/tensor_ref.py`, the first-order (g, A) system per wave vector started from the
committed mode file, own Philox draws; `fig_predict.png` looked at): on 32^3 the lattice reference (stencil k^2 of
nghost 4, continuum source) differs from the continuum W h_q by e = 2.92e-4 at t = 8.5 (6.6e-6 for |n|^2 <= 16; frozen
amplitude moved by at most 3.85e-3, top shells), on 64^3 by 5.6e-6 (1.1e-7); the realisation's box variance
<h_ij h_ij> at t = 8.5 is 4.575e-11 (lattice sum 1.8e-4 above the continuum sum on 32^3), the expectation 4.223e-11 with
a sampling sd of 4.17e-12 (9.9 per cent): z = +0.84.

Runs (32^3, nmax2 = 64, to t = 8.5, dumps every 0.25; lists `inputs/list_{b,c,e}.list`):
B: P1/PM/PH/PMH tensor only at scale 1, -1, 1/2, -1/2; L3/L3m at +-1e-3; L3b at 1e-3 with Courant 0.125; PC/PCm continuum
projector at +-1. C: SA scalar only, SB scalar + tensor, SC at scale -1, S6b/S6c Courant 0.125/0.0625, SAh scalar only at
noise_mode_scale 0.5, KF `noise_kick_tensor = false` (tensor only), BE `noise_background_eq = evolved`, NG2/NG3 nghost 2/3
(tensor only). E (64^3, to t = 3): P1_64, PM_64, SA_64. D: T7r = SB continued from its restart file at t = 2.

- **T2 (L3, L3b; 32^3, not SR64: TESTS's numbers for (c) are 64^3/256^3, mine for 32^3 above).** (a) e against the
  lattice reference <= 3e-5 at every dump at Courant 0.25 (criterion 1e-4 holds), below 5e-6 from t = 3 on;
  (b) e(0.25)/e(0.125) at the last dump between 12 and 20 (holds); (c) e against the continuum W h_q at t = 8.5 equal to
  the reference's own lattice-continuum distance 2.92e-4 within a factor 1.2 (criterion: factor 2), so the code agrees
  with the lattice reference better than with the continuum one by a factor 10 or more. Refuted by e above 1e-3, a ratio
  below 8, or e_continuum < e_lattice.
- **T3 (P1, PM, PH, PMH, PC, PCm).** (i) Momentum: rms O[M]/rms(qh At_odd) below 1e-12 at t = 0; later it need not stay
  there: core measured up to 1.5e-8 (of rms(At)/dx). I predict the criterion 1e-12 FAILS as written after t = 0, with
  values 1e-10 to 1e-7. (ii) E[M](1/2)/E[M](1) in [0.24, 0.26] at every dump after the first crossing (t >= 0.5).
  (iii) O[H] equals chi_b IFFT[sum_a (qh_a^2 - qq_a^2)(gt_aa - 1)] (my stencil residual, sign included) within 1e-3 of
  rms O[H] at every dump with t >= 0.5; at t = 0 too unless rms O[H] is at its rounding there. (iv) E[H](1/2)/E[H](1) in
  [0.24, 0.26]. (v) Control: continuum projector O[M]/rms(qh At) >= 1e-6. Refuted by a first-order momentum residual
  that does not depend on the stencil (control and stencil runs alike), O[H] off the stencil residual by more than 1e-2,
  or even parts not scaling as s^2 (ratio outside [0.2, 0.3]).
- **T4 (P1, SB).** |det gt - 1| <= 1e-13 and |gt^ij At_ij| <= 1e-13 max|At| at every dump (expected ~1e-15); the centred
  divergence (stencil symbol, my spectral form) of the odd part of At below 1e-12 of rms(qh At) at every dump: this is
  the quantity of (i) without the other terms of M, so it can hold where (i) fails; the TT projection of the odd part of
  gt - delta holds at least 1 - 1e-10 of its power (expected 1 - 1e-20: rounding of numbers near one squared).
- **T5 (SA, SB, SC).** (a) phi, Pi, chi, K at t = 0 bit-identical, the six scalar noise fields bit-identical at every
  dump (holds). (b) rms(R_B - R_A)/rms(R_A) at the last dump between 1e-7 and 1e-5 (criterion 1e-4 holds); the even
  part (R_B + R_C)/2 - R_A: second order in h (h ~ 3e-6) against R ~ 5e-5, i.e. 1e-9 to 1e-7 of rms(R_A); the
  criterion 1e-8 may fail as written (TESTS assumed h^2 ~ 1e-10 relative). (c) per shell with > 10 modes
  |Delta_B/Delta_A - 1| below 1e-5 (criterion 1e-4 holds). R^NR from Track E's reader `ladder_lib.curvature`.
- **T6 (SB, S6b, S6c).** Successive differences of the per-mode tensor coefficients at t = 8.5 fall by 12 to 21
  (order 3.6 to 4.4).
- **T7 (SB, T7r).** Every dump, `.modes`, `.tmodes` written after the restart byte-identical to SB's, and the
  history lines after t = 2 identical. Refuted by a differing byte.
- **T10 (P1).** Mesh TT box variance over the realisation's own lattice sum within 1e-4 at every dump after t = 0.25
  (expected ~1e-5: the time-integration error, squared amplitude), within 3e-4 against the realisation's continuum
  sum (the 1.8e-4 of the lattice dispersion); against the expectation z = +0.84 (within 3 sd).
- **(3a) The odd part of M (core: up to 1.5e-8).** Two candidate causes: rounding of terms of M that carry the
  background (K_ij = (At_ij + gt_ij K/3)/chi with K = -3H of order one, a^2 growing to e^16), an absolute floor
  independent of the tensor amplitude s; or a first-order truncation term, proportional to s. Discriminating runs:
  the pair at +-1e-3 (L3, L3m) against +-1 (P1, PM): rounding predicts O[M]/rms(qh At) 1e3 times larger at 1e-3;
  first order predicts the same ratio; the mesh pair (P1_64/PM_64 against P1/PM to t = 3): first-order truncation of
  a sixth-order stencil falls by about 2^6 at fixed k, rounding does not fall. My prediction [JUDGEMENT]: rounding.
  The centred divergence of the odd At (T4) at its rounding at the same time supports it.
- **(3b) TT part of scalar-only runs (core: share 2.5e-12 to 1.2e-9).** Amplitude pair SA (noise_mode_scale 1) and
  SAh (1/2): scalar-induced (second order) TT power scales as s^4 (ratio 16), a first-order leakage of the scalar part
  into the TT projection (mismatch of the stencils the evolution uses, diagonal second differences against products
  of first differences) as s^2 (ratio 4). Mesh pair SA against SA_64 at t <= 3: the induced part converges (changes
  little), the leakage falls with the truncation order. Prediction [JUDGEMENT]: a mixture, leakage at the top shells,
  induced at the low shells; the box TT power ratio SA/SAh between 4 and 16.
- **(3c) Untested options.** KF: the slice equals P1's at t = 0 bit for bit (same slice, kick off); afterwards the mesh
  follows the no-source lattice reference (free evolution of the window-cut slice) with e <= 1e-4 and its TT power at
  the end is far below P1's (only |n|^2 <= 2 carried W(t*) >= 0.03). BE: runs; tensor e against the lattice reference
  <= 1e-4 (the evolved background differs from the Friedmann one at the fourth order of the step); scalar R^NR moved
  against SB by about 1e-5 (as level 0 against level 1 at 32^3 in noise_level2.md 6a). NG2, NG3: run; e against the
  lattice reference built with their own stencil symbols <= 1e-4 (the polarisation rule of the nghost); against the
  continuum much larger (second-order stencils: qq^2/k^2 = 0.81 at k dx = pi/2).

## entry-5 (2026-12-01 06:56 PST, helper tensor/check): Track E's n1024 tensor mode files; predictions of the card members of T8 and T9

(The header times of entries 3 and 4 were written by hand: entry 4 was committed at 06:50 PST, not 06:55. From this
entry on the time comes from `date`.)

Run E-20261201-145258-871c313 (`tensor_ref.py modefile`, 1 core): tensor mode files for nmax2 = 1024 (854 shells each,
quadratic and inflection; copied to `inputs/modes_tensor_{sr,usr}_n1024.txt`). Consistency: the committed n64 files
of the spec session (written by `predictions.py`) regenerated by `tensor_ref.write_modefile` agree to 6.9e-12 (sr) and
1.4e-11 (usr) of max |h| (integration tolerance) [VERIFIED].

Card entry (list `inputs/card_t8t9.list`, card build `scratch/core/exe/core_noise-tensor/athena_gpu`, sha256 df1e1dae...;
**the card executable is untested for this option until core's queue entry q0136 (core-nt-card) has run and been
judged; this entry is queued --after core-nt-card**): SR128T (quadratic, 128^3, nmax2 = 1024, both sectors, t = 8.5),
USR128T (inflection, both sectors, t = 10.4375) and USR128S (its scalar-only twin, same seed). Dumps every tlim/4 without
noise fields and magnitudes, restart only at the end; disk about 8 GB on /data. Cost predicted at most 0.25 card-hours
(USF256 took 0.66 card-hours at 256^3, run E-20261123-021204-2f573ec, `repro/figs/CARD_COSTS.md`; 128^3 is 1/16 of the
cell-steps); requested 0.6.

Predictions (TESTS.md T8, T9 at 128^3 instead of 256^3; the top shell has k dx = pi/2 as on 32^3 with nmax2 = 64):
- T8(a): mesh Delta[h^TT] over the realisation's own linear tensor spectrum (per-mode lattice reference of
  `tcheck.py`, own draws) within 1e-3 for |n| <= 16 (k <= k_max/2); against the continuum realisation sum within the
  dispersion bound (rms 3e-4, at most 4e-3 per mode at the top shells, as on 32^3 in E-20261201-144900-4d5ce26) and
  within TESTS's 2e-2. (b) r_meas = Delta[h^TT]/Delta[R^NR] per shell over the reference r(k) (R6 of
  `tensor/spec/fig/predictions.json`: 0.1748 at k_min rising towards 0.1924 at |n| = 64) within 3 sqrt(1/(2m) + 1/m)
  in all but a few of the ~850 shells (about 2 excursions beyond 3 sigma expected by chance). (c) median over shells of
  r_meas/(16 eps1(N_cross)) within 0.01 of 0.983 (R6: 0.9819 to 0.9836).
- T9(a) as T8(a). (b) R^NR spectrum per shell of USR128T within 1e-3 of USR128S at N_f (expected 1e-6).
  (c) record means after N = 0.5: <|M|/[M]> up to about 2 times the twin's and <|H|/[H]> 3 to 10 times (the first-order
  stencil residual of the Hamiltonian diagnostic): the factor 1.5 of TESTS FAILS as written for H and probably for M
  (core on 32^3: 2.05 and 7.8). (d) needs P1's 256^3 Fig. 6 times and units: not judged by this entry.
Refuted by: a stop or non-finite field; Delta[h^TT] off the realisation by more than 1e-2 at |n| <= 16; a shell-mean r
off by more than 5 sigma; the scalar spectrum moved by more than 1e-2; constraint means moved by more than a factor 30.

## entry-6 (2026-12-01 07:18 PST, helper tensor/check): queue entry q0137; run A closed; predictions of lists D and F

- Card entry queued as **q0137** (label E-tcheck-t8t9, priority 2; list `inputs/card_t8t9.list`). It is not chained
  after core's q0136 (core-nt-card): `nrpic-queue add --after` accepts only labels of the same owner. So q0137 may run
  before the card build has been checked by core; its outputs are judged only after q0136 is judged.
- Run A (E-20261201-144230-0d0a8e9) closed as "failed (exit 2)": all four athena entries ended with rc = 0
  (status.txt: T1 26.7 s, T0r 1373.5 s, T0a 1382.1 s, T0s 1384.2 s), but I edited `scripts/run_list.sh` while bash was
  executing it, and bash, which reads a script as it runs, hit a syntax error after the last entry. The outputs are
  complete; the exit status is an artefact of the wrapper. Rule for the rest of the package: no edit of the runner
  while a list runs.
- List D (T7r, SB of list C continued from `rst/sr.00001.rst`, t = 2): prediction of entry 4 (T7) stands.
- List F (inflection deck at 32^3, nmax2 = 64, Track E's mode files, U32T both sectors, U32S scalar only, to
  t = 10.4375): processor evidence for T9(b), (c) before the card. Predict: both run to the end; T9(b) R^NR shell spectra
  of the last dump within 1e-3 of the twin (expected 1e-6 to 1e-5); T9(c) <|M|/[M]> ratio up to about 2 and
  <|H|/[H]> ratio between 3 and 10 after N = 0.5 (core on its 32^3 deck: 2.05 and 7.8), i.e. the factor 1.5 FAILS as
  written for H, and the cause is the diagnostic: per dump the difference H_T - H_S equals the stencil residual of
  gt_T - gt_S (`tcheck.py t9`) within 1e-2 of its rms where H_T - H_S is dominated by the tensor (refuted if the
  residual explains less than half of rms(H_T - H_S) at the times of the largest ratio).

## entry-7 (2026-12-01 07:21 PST, helper tensor/check): outcomes of T0 and T1 (analysis E-20261201-152119-81d06a1 of run E-20261201-144230-0d0a8e9)

- **T0(a) HOLDS**: SR64, 64 cycles, scalar deck on the branch against core-v0.10: all 20 output files byte-identical
  (7 dumps, 7 `.modes`, `.sf.hst`, `.sf.con.hst`, 4 restart files including their headers; `t0/bytes.json`).
  This is one deck, not core's 75-item regression; my sample agrees with core's run core-20261201-134705-01202bb.
- **T0(b) HOLDS**: tensor deck with `noise_tensor_scale = 0` against the scalar deck (both branch): the 16 common data
  files identical (7 dumps, 7 `.modes`, both records); the 4 restart files differ (predicted: input text and the
  longer lockstep side file); 7 `.tmodes` and `.sf.tens.hst` exist only with the option.
- **T1(a) At_ij HOLDS**: max over cells of |At_code - At_mine| = 1.2e-15 of rms(At) (all six components, rms(At) =
  5.6e-6), with my synthesis from the mode file, my Philox draws, my polarisation rule, the algebraic window and the
  det/trace rescaling. The difference map (`t1/fig_t1.png`, looked at) is structureless rounding.
- **T1(a) gt_ij FAILS AS WRITTEN, as predicted (entry 3)**: off-diagonal 6-8e-16 of rms (holds), diagonal 4.4e-16
  absolute = 1.78e-10 of rms(gt - delta) = 2.5e-6; this is two units in the last place of a number near one, the
  rounding of 1 + h_ii and of the det^(-1/3) rescaling, not a defect; it even exceeds TESTS's refutation bound 1e-10.
  A wording that can hold: |gt_ij - gt_ij(mine)| <= 4 ulp(1) = 8.9e-16 absolute on the diagonal (measured 4.4e-16),
  1e-12 of the rms off the diagonal (dated amendment proposed in CHECK.md).
- **T1(b) HOLDS**: the dump at t = 0 holds the kick field of the first stage; T^h_ij against my algebraic synthesis
  1.2e-15 of rms(T^h) = 3.1e-5, against the synthesis from the record's S_h column 1.2e-15 (also at the dump after
  the first step, 1.2e-15); the record at t = 0 against my values: h and h' exact (0.0, the mode file), S_h 6.8e-16,
  W' 4.6e-16 relative, H, eps1, eps2 equal to 15 digits. **Observation**: the record's W column (and so the W of the
  slice) differs from my cancellation-free W = 1/(1 + e^{-2x}) by up to 2.2e-8 relative where W ~ 1e-9 (|n| = 8): the
  code evaluates W as (1 + tanh x)/2, which loses 1e-16/W of relative precision. Harmless here (the absolute error is
  2e-17 of |h|; the source uses W' and W'', which agree to 5e-16) [JUDGEMENT]; my own first debug pass had the same
  loss (6e-8) before I changed the formula.

## entry-8 (2026-12-01 07:31 PST, helper tensor/check): outcomes of T7, T10, T4, T5 and of T3 on the pairs +-1, +-1/2 (analyses E-20261201-152824-3df879a, E-20261201-153025-e3c0bd8)

Runs: list B E-20261201-150553-0707bfd (P1, PM, PH, PMH, L3b done), list C E-20261201-150610-66f7645 (SA, SB, SC, SAh,
S6b done), list D E-20261201-152201-cdf4de7 (T7r). Figures looked at: `con_t3/fig_con.png`, `t5/fig_t5.png`,
`lin_P1/fig_lin.png` (analysis directories under scratch/E-stoch-inf/<analysis run id>/).

- **T7 HOLDS**: SB continued from `rst/sr.00001.rst` (t = 2.06) to t = 8.5: 78 of 78 dumps, `.modes`, `.tmodes`
  byte-identical to the straight run, and all 133 data lines of each of `.sf.hst`, `.sf.con.hst`, `.sf.tens.hst`
  written after the restart identical to the straight run's lines of the same time and cycle.
- **T10 HOLDS** (P1, scale 1, 32^3): mesh TT box variance over the realisation's own lattice sum at most 4.5e-5 for
  t >= 0.25 (2.5e-5 at the end; criterion 1e-4), over the continuum sum 2.06e-4 at the end (lattice dispersion: my
  reference predicted 1.8e-4); the realisation sits z = +0.84 sampling sd above the expectation (prediction 0.84).
- Per-mode, P1 against my lattice reference: e = 5.4e-5 from t = 2.3 on (|n|^2 <= 16: 3.1e-6), against the continuum
  W h_q 3.2e-4 (my lattice-continuum distance 2.9e-4). Whether 5.4e-5 is the step error is T2's question (L3/L3b).
- **T4**: |det gt - 1| <= 1.3e-15 (P1) and 1.6e-15 (SB); |gt^ij At_ij| <= 7.3e-16 and 6.5e-16 of max|At| (HOLD,
  criterion 1e-13); TT projection of the odd part of gt - delta holds 1 - 2.1e-19 of its power (HOLDS). The centred
  divergence of the odd part of At: 9.6e-13 of rms(qh At) at t = 0, then 1e-9 to 2e-9 while the modes enter and
  rising to 8.9e-7 at t = 8.5 (where At has decayed to 6.7e-12): **FAILS AS WRITTEN (1e-12) after t = 0**. Its absolute
  size does not depend on the amplitude: 3.8e-17 at t = 8.5 for both the +-1 and the +-1/2 pair, and at every dump the
  relative value of the +-1/2 pair is twice that of +-1 (fig_con, left panel). An amplitude-independent floor is
  rounding, not a first-order truncation term [VERIFIED for the factor 2 between s = 1 and 1/2; the +-1e-3 pair is the
  stronger test, pending].
- **T3(i) momentum FAILS AS WRITTEN**: rms O[M]/rms(qh At) = 1.2e-10 at t = 0, 2e-9 to 4e-9 during entry, then rising
  to 8.2e-5 at t = 8.5; rms O[M] itself is an absolute floor (2e-14 early, 3e-15 for t >= 3) and the same for the
  +-1/2 pair (3.6e-15 at the end): rounding of M, whose terms carry the O(1) background (K_ij = (At_ij + gt_ij K/3)/chi
  with K ~ -3, gamma_ij = gt_ij/chi growing as a^2), not a first-order momentum residual (which would be proportional
  to s). Core reported "up to 1.5e-8 of rms(At)/dx"; my number on the same normalisation is 1.0e-4 at t = 8.5,
  because At decays by 1e6 after the modes freeze while the floor does not. Below 1e-8 of rms(At)/dx for t <= 4.
- **T3(iii) Hamiltonian, odd part = stencil residual: FAILS AS WRITTEN at early and late times**: rms(O[H] - R_lin)/rms
  O[H] = 0.50 at t = 0, 0.13 at 0.29, 2.4e-2 at 0.54, 3.6e-3 at 0.79, below 1e-3 from t = 1.03 to 6.0 (minimum 9e-7 at
  t = 2.26), then 1.2e-3 at 6.28 rising to 8.2e-2 at 8.5. The sign is the one I predicted (O[H] + R_lin is 2 rms O[H]).
  The remainder O[H] - R_lin is again an amplitude-independent floor (the +-1/2 pair's relative remainder is twice
  +-1's): the rounding of H (second differences of gamma_ij near 1 and a^2, of 2K^2/3 - 16 pi rho ~ 6), 3e-14 at
  t = 0 and 2e-15 late, against an O[H] that is small early (W h at the top shells, where the residual lives, is small
  before crossing) and decays as chi_b = a^-2 after freezing.
- **T3(ii), (iv) even parts FAIL AS WRITTEN**: E[M](1/2)/E[M](1) = 0.2500 to 0.2509 for t <= 4.0 (holds there), then
  0.41, 0.73, 0.89 at t = 6, 7, 8 as both even parts reach the rounding floor (5e-15); E[H](1/2)/E[H](1) = 0.2497 at
  t = 0 and then 1.27 to 1.0000: E[H] is dominated by the constraint violation of the homogeneous evolution
  (rms E[H] = 3.07e-11 for both pairs), which is even in s and was not removed. TESTS T3 asks for E at s = 1/2 from
  the pair without subtracting s = 0; core subtracted its s = 0 run. Run P0 (list E) gives the s = 0 member for the
  subtraction (prediction: E[H] - H(s=0) halves to 0.24-0.26 where it exceeds the rounding floor).
- **T5(a) HOLDS**: phi, Pi, chi, K at t = 0 bit-identical (SA vs SB); the six scalar noise fields identical at all
  35 dumps. **T5(b)**: rms(R_B - R_A)/rms(R_A) = 9.4e-7 at the end (holds, 1e-4); its odd part 9.4e-7, its even part
  (R_B + R_C)/2 - R_A = 5.8e-8 of rms(R_A) from t = 2 on (9.6e-9 at t = 0): **FAILS AS WRITTEN (1e-8)**, inside my
  predicted range 1e-9 to 1e-7: second order in h ~ 3e-6 against R ~ 5e-5 is h^2/R ~ 2e-7, not the "h^2 ~ 1e-10"
  TESTS assumed [JUDGEMENT on the order; the scaling with s of the scalar+tensor even part was not run].
  **T5(c) HOLDS**: 44 shells with more than 10 modes, max |Delta_B/Delta_A - 1| = 4.3e-6 (criterion 1e-4).

## entry-9 (2026-12-01 07:49 PST, helper tensor/check): T2, T6, items 3a-3c (analysis E-20261201-154640-665bb5f; E-20261201-154509-34e6881 superseded)

The first analysis 3 (E-20261201-154509-34e6881) is superseded and stays on record as failed: (i) argparse took
`-1e-3` for an option (exit 2 before the constraint pairs); (ii) a defect of my reader: `LinRef` cached the reference
per wave vector without the output times, so the second run of one `lin` call (L3b, S6b, S6c) was compared with the
first run's times; it showed e = 3e-2 to 6e-2 at early dumps of the runs with a smaller step. Fixed in 665bb5f (times in
the key); the rerun gives the numbers below. Figures looked at: `t2/fig_lin.png`, `tt3b/fig_tt_scalar.png`.

- **T2 HOLDS (a, b, c)** on 32^3 (scale 1e-3): (a) e against my lattice reference at most 5.9e-5 at Courant 0.25
  (criterion 1e-4), 5.4e-5 at the end; my numeric prediction (<= 3e-5, < 5e-6 from t = 3) FAILED: the step error of
  the top shells at Courant 0.25 is 5.4e-5, not below 5e-6. (b) e(0.25)/e(0.125) at the last dump = 5.44e-5/3.65e-6 =
  14.9 (criterion 12-20). (c) against the continuum W h_q e = 3.2e-4 at the end, my reference's lattice-continuum
  distance being 2.9e-4 (factor 1.1; criterion within 2); the code is 5.9 times closer to the lattice reference at
  Courant 0.25 and 81 times at 0.125. The scale-1 run P1 has the same e (5.43e-5) as the scale-1e-3 run: no nonlinear
  floor is visible at this level on 32^3.
- **T6 HOLDS**: successive differences of the per-mode tensor coefficients of SB, S6b, S6c (Courant 0.25, 0.125,
  0.0625, scalar + tensor) fall by 16.09 at t = 7.76, 8.00 and 8.50 (order 4.01; criterion 12-21). Against my lattice
  reference: 5.4e-5, 4.0e-6, 2.2e-6: the last halving gains only 1.8, so the code converges (to fourth order) to a
  limit 2e-6 away from my linear reference; in a scalar + tensor run the TT coefficients also carry the TT leakage of
  the scalar part (item 3b) [JUDGEMENT; not separated by a run].
- **(3c) noise_kick_tensor = false (KF) HOLDS**: its t = 0 dump is byte-identical to P1's (same slice); afterwards
  the mesh follows my no-kick lattice reference (free evolution of the window-cut slice) within 1.5e-6 (2.0e-7 at the
  end); realisation 1.05 sd above the no-kick expectation.
- **(3c) noise_background_eq = evolved (BE) HOLDS** for the tensor sector: runs to the end; e against my lattice
  reference 3.4e-5 at the end (SB with the Friedmann background: 5.4e-5). The scalar sector of BE was not compared.
- **(3c) nghost 2 and 3 (NG2, NG3, tensor only) HOLD**: e against the lattice reference built from their own stencil
  symbols and polarisation vectors 5.5e-5 and 5.4e-5 at the end; against the continuum 8.1e-3 and 1.3e-3 (the larger
  dispersion of lower-order stencils, as predicted). A wrong polarisation vector or kappa for nghost 2 or 3 would show
  at order one.
- **(3a) The odd part of M is rounding [VERIFIED by the amplitude pair]**: rms O[M] is an absolute floor, 2.1e-14 at
  t = 0.79 and 1.9e-15 to 4.7e-15 for t >= 3 at s = 1e-3, the same as at s = 1 (1.7e-14, 3e-15); relative to
  rms(qh At) the s = 1e-3 pair is 760 to 1240 times the s = 1 pair at every dump (1000 expected for an
  amplitude-independent floor, 1 for a first-order residual). The same for the centred divergence of the odd At
  (absolute 3.8e-17 at t = 8.5 for s = 1, 1/2, 1e-3). At t = 0 that divergence scales as s^3 relative to s (9.6e-13 at
  s = 1, 1.4e-15 at 1e-3): the third-order part of the slice's det/trace rescaling. Mesh dependence: list E pending.
- **T3(v) control**: with the continuum projector O[M]/rms(qh At) = 2.1e-8 at t = 0, 9.6e-6 at t = 0.79, 4.3e-3 from
  t = 2.3 on; criterion "at least 1e-6" holds from t = 0.79, fails at t = 0 (the slice is dominated by the low shells,
  where the two vectors nearly agree); the odd part of gt of the control has a non-TT power fraction 3.8e-6 (stencil
  runs 2e-19): the test can fail.
- **(3b) TT part of scalar-only runs: a mixture, as predicted [VERIFIED by the amplitude pair]**: TT power of
  gt - delta in SA (noise_mode_scale 1) over SAh (1/2) = 16.0 at t = 0.54 (second order: scalar-induced), 4.65 at
  t = 2.0, 4.015 at t = 5 and 4.012 at t = 8.5 (first order: a linear leakage of the scalar part into the TT
  projection), with the total power ratio 4.000. Per shell at the end: 16.0 for |n|^2 <= 4 and the top shell, 4.0 for
  the others. The TT share of the power, 1.25e-9 at the end (stencil projector; 2.45e-9 with the continuum one), is the
  first-order leakage, the same at both amplitudes; it is a discretisation property, not physics. Mesh pair: list E.

## entry-10 (2026-12-01 07:54 PST, helper tensor/check): T3 even parts with s = 0 subtracted; T9(b, c) on processors (analysis E-20261201-155311-c47f979)

Runs: P0 of list E (E-20261201-154454-2897314, scale 0, tensor only, 32^3); list F (E-20261201-153133-f431df9: U32T,
U32S, inflection deck 32^3, nmax2 = 64, Track E's mode files). Figures looked at: `con_even/fig_con.png`, `t9/fig_t9.png`.

- **T3 (ii), (iv) with the s = 0 member subtracted**: E[H](1/2)/E[H](1) = 0.2483 to 0.2512 and E[M](1/2)/E[M](1) =
  0.2481 to 0.2509 at every dump from t = 0 to t = 4.03 (H) and 5.01 (M); afterwards both even parts reach the
  amplitude-independent floor (the +-1e-3 pair: E[H] 2e-15 to 7e-15, E[M] 2e-15 to 5e-15) and the ratio leaves the band
  (0.27 at 4.52 for H, 0.26 at 5.55 for M, then up to 1.1). The even parts scale as s^2 wherever they exceed ten times
  the floor [VERIFIED]. The prediction of entry 8 (0.24-0.26 after the subtraction, above the floor) holds.
- Floors for the amendments (rms over the box, s = 1e-3 pair, any dump): O[M] 6.5e-16 at t = 0, at most 2.3e-14
  (t = 0.54), 1.5e-15 to 5e-15 for t >= 2.5; the s = 1 pair's O[M] lies within a factor 1.3 of it at every dump.
  O[H] - R_lin of the s = 1 pair: 3.4e-14 at t = 0, 1.6e-14 at t = 1, 2e-15 for t >= 3: the same size as the
  s = 1e-3 pair's O[H] where its R_lin is negligible (2.3e-14 at t = 0, 1.5e-15 to 3e-15 late).
- **T9(b) HOLDS on processors** (inflection deck, 32^3): R^NR shell spectra of the last dump with and without tensors
  differ by at most 1.2e-6 (criterion 1e-3); rms relative change of R^NR 1.0e-6.
- **T9(c) FAILS AS WRITTEN on processors, as predicted**: after N = 0.5 the record mean <|H|/[H]> with tensors is up to
  7.85 times the scalar-only one (at N = 6.0) and <|M|/[M]> up to 2.06 times (at N = 0.88); core's 32^3 numbers 7.8 and
  2.05 are reproduced with Track E's deck, mode files and reader. Cause of the H ratio [VERIFIED]: per dump H_T - H_S
  equals the stencil residual of gt_T - gt_S (chi_b IFFT[sum_a (qh_a^2 - qq_a^2)(gt_aa)]) within 5.4e-4 of its rms at
  t = 2.65 and 2.0e-3 at t = 5.25 (the times of the large ratio); at t = 0 the difference 3.4e-11 is not the residual
  but the second-order -At_ij At^ij of the tensor slice (rms At ~ 5.6e-6), and at the end both are at the floor
  (4.7e-15). The H ratio is the diagnostic's first-order truncation term on a tensor field, not a violation by the
  evolution (Z4c's own Ricci has no such term; core's section 8). The M ratio of 2 is early (N < 1.5), where the
  tensor's second-order terms are comparable to the scalar's (r = 0.18).

## entry-11 (2026-12-01 08:30 PST, helper tensor/check): the 64^3 mesh pairs of items 3a and 3b (analysis E-20261201-162901-79228c8 of run E-20261201-154454-2897314)

Runs: P1_64, PM_64 (tensor only, +-1) and SA_64 (scalar only) on 64^3 to t = 3 (about 44 min each on one core; 13 dumps
of 69 MB each, 2.7 GB on /data). Figures looked at: `con64/fig_con.png`, `tt64/fig_tt_scalar.png` (its right panel puts
SA_32's last dump, t = 8.5, beside SA_64's, t = 3.0; the per-shell ratios below compare equal times).

- **(3a) mesh**: the odd part of M does not fall with resolution, it grows: rms O[M] on 64^3 over 32^3 = 2.0 (t = 0),
  6.2 (0.5), 6.4 (1.0), 6.2 (1.5), 5.8 (2.0), 4.8 (2.5), 4.7 (3.0); relative to rms(qh At) (which is the same on both
  meshes to 10 per cent) 1.3e-8 on 64^3 against 3.1e-9 on 32^3 at t = 3. The odd divergence of At behaves alike (6.5
  times larger on 64^3 at t = 3), and so does the remainder O[H] - R_lin (5.8e-15 against 2.3e-15). A first-order
  truncation term of the sixth-order stencils would fall by about 2^6 = 64; rounding passed through derivative
  operators grows as 1/dx to 1/dx^2. Together with the amplitude pair: **the remaining odd part of M_i is rounding, not
  a first-order term [VERIFIED by amplitude and mesh]**. Entry 4 predicted rounding and wrote that rounding "does not
  fall"; the cause holds, the picture of a mesh-independent floor FAILED: the floor grows by a factor 5-6 on the finer
  mesh (written here as found, after the run).
- **(3b) mesh**: the TT share of the power of gt - delta in the scalar-only run is the same on 64^3 and 32^3 while the
  second-order part dominates (1.13e-12 / 1.07e-12 at t = 0.27, 2.94e-12 / 2.99e-12 at t = 1.25) and falls with
  resolution once the leakage dominates on 32^3 (3.96e-12 / 8.9e-11 at t = 2.26, 4.6e-12 / 1.5e-10 at t = 2.8). Per shell
  at t = 3 the 64^3/32^3 ratio of Delta[h^TT] is 0.98-1.02 for |n|^2 <= 8 and for the axis and diagonal shells
  (|n|^2 = 12, 16, 36, 48, 64, where the stencil vector is parallel to k and no direction mismatch exists), and 0.001 to
  0.7 for the off-axis shells, falling towards the top. **The induced (second-order) part converges with resolution and
  is the physical scalar-induced TT field in the gauge of the run; the first-order part is the direction mismatch of
  the stencils (a discretisation leakage) and vanishes on axis and diagonal shells [VERIFIED by amplitude and mesh].**
- P1_64 against my lattice reference (T2-type on 64^3): e = 3.7e-6 at most (5.9e-5 on 32^3: a factor 16 for a step
  half as large, fourth order), against the continuum 6.7e-6 (my reference: 5.6e-6 at t = 8.5); box variance over the
  realisation's lattice sum 2.0e-6; det and trace 1.3e-15, 8.9e-16.

## entry-12 (2026-12-01 08:31 PST, helper tensor/check): close of the package

Done: T0-T7, T10 run and judged on processors (CHECK.md), T9(b, c) on processors with the inflection deck at 32^3,
items (2) and (3a)-(3c), amendments A1-A7 proposed, stage/G2T/CHECK_VERDICTS.md, the outbox draft to core and orch.
Verdict: blocking for release core-v0.11: none (processor build).
Pending: card entry q0137 (run E-20261201-153921-9bc2b1f, job 6006, pending in Slurm at 07:58; SR128T, USR128T, USR128S;
predictions entry 5); it was dispatched before core's q0136, so it runs on a card build that core has not yet
judged. Not done: T8, T9(a, d) readings (need q0137; T9(d) needs 256^3); the s^2 scaling of T5's even part (a
scalar + tensor pair at half amplitude); a comparison of the scalar sector of BE with SB. Card time charged by this
package so far: 0 (q0137 not started). Processor time: about 7 core-hours (lists A-F) plus analyses.

## entry-13 (2026-12-01 10:51 PST, lead of E, batch 49): reading q0137 (E-20261201-153921-9bc2b1f), before the reader runs

- Job 6006 completed 09:26-09:32 PST (6 min 22 s, 0.11 card-hours; rc = 0 for SR128T, USR128T, USR128S); closed with
  `nrpic-run finish` (74 files, 8.55 GB on /data). It ran BEFORE core's q0136 (core-nt-card, job 6012 still pending at
  10:50 PST): the card build of core/noise-tensor is read here without core's own card check; what it shows is Track
  E's evidence on the card build, not core's release condition (a).
- Reader: `t8card.py` (new, this entry): `tcheck.py lin` extended to the n1024 mode file and nmax2 = 1024; lattice
  reference only for |n|^2 <= 256 (k <= k_max/2, grouped by the sorted |n| triple), continuum reference per shell for
  all 854 shells; ratio r_meas = Delta[h^TT_ij]/Delta[R^NR] = 2 <|c+|^2+|cx|^2>/(L^3 <|R_ll|^2>) per shell at the last
  dump (SPEC 10; tcheck's coefficients carry L^1.5, ladder_lib's do not), against r_ref = 0.9828 x 16 eps1(N_cross)
  (R6 range 0.98195-0.98364 replaced by its middle; the band is 1e-3, far inside the per-shell tolerance). T9 with
  `tcheck.py t9 --nmax2 1024`.
- Predictions: entry 5 stands unchanged. Added for the normalisation: if the ratio leg comes out near 0.49, 1.97 or
  (2 pi)^{+-3} times 0.983 the cause is the convention of the reader, not the run; that would be written as a reader
  defect and fixed, not as a failure of T8(c).

## entry-14 (2026-12-01 10:54 PST, lead of E, batch 49): outcome of q0137 (analysis E-20261201-185141-cfbc687; figures fig_t8card, fig_t9 looked at)

Card build of core/noise-tensor (sha256 df1e1dae...), read before core's q0136 has run. Cost 0.11 card-hours (6 min 22 s).
- T8(a) HELD: per-mode TT amplitudes against the realisation's lattice reference, rms 7.1e-6 at |n|^2 <= 256 (bound 1e-3;
  the processor 64^3 runs gave the same order); continuum reference over all 68532 modes rms 3.3e-4 (predicted 3e-4),
  per-mode relative max 4.1e-3 against "at most 4e-3" predicted (a marginal excess of the prediction, inside 2e-2).
- T8(b): 7 of 854 shells beyond 3 sigma (all upward), none beyond 5, chi^2 per shell 1.04. The prediction "about 2 beyond
  3 sigma" FAILED (7 seen); the tolerance assumes a Gaussian ratio, while the ratio of two chi^2 variables with few
  modes has a heavier upper tail [JUDGEMENT: consistent with all excursions being upward; not tested]. Not refuted (none
  beyond 5 sigma).
- T8(c) HELD: median over 838 shells (more than 10 modes) of r/(16 eps1(N_cross)) = 0.9849 (prediction 0.983 +- 0.01);
  mode-weighted mean 0.9898. So the normalisation of the reader (2 <|c|^2>/(L^3 <|R|^2>)) is the SPEC 10 ratio.
- T9(b) HELD: R^NR shell spectra of USR128T within 1.2e-6 of USR128S (predicted 1e-6 to 1e-3).
- T9(c) as written FAILED, and the prediction of its size FAILED: <|H|/[H]> ratio up to 29.1 (N = 3.67; predicted 3 to
  10), <|M|/[M]> ratio up to 9.26 (N = 2.53; predicted about 2). Below the refutation "factor 30" of entry 5 for both.
  Under A7: H holds where A7 applies (t = 5.23, rms(H_T - H_S) = 21 x the scalar-only rms; remainder after the stencil
  residual 1.1e-3 of it, bound 1e-2); at t = 7.83 the residual still explains H_T - H_S to 6.4e-3 (A7 does not apply,
  5.9 x). M fails A7 (9.26 > 3). The figure shows the M excess where the scalar-only <|M|/[M]> has its minimum (about
  1e-5, N = 1.5-3), so the factor depends on the floor of the twin; I name no cause.
- T9(a) not read: t8card.py and tcheck.dumps know only the quadratic background and the basename sr; (d) needs 256^3.
- What it shows about the card build: on this one card run the tensor amplitudes, the ratio and the unchanged scalar
  spectrum agree with Track E's references as on processors; the one difference from the processor reading is the size of
  the constraint ratios (H 29 vs 7.85, M 9.3 vs 2.06 at 32^3), which may come from the mesh (128^3 vs 32^3) and not the
  build: a processor 128^3 twin would separate the two [TO VERIFY]. It is not core's release condition (a) (q0136).
