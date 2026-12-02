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

## Fresh verifier (batch 52) and what follows from it (lead of E, 2026-12-01)

Verdicts per criterion beside the lead's: `verifier/VERIFIER.md` section 1 (reproduced: T1(a) At and gt, T1(b), T3(i),
T3(iii), T3(iv), T4 det/trace/TT, T10 (lattice reading), T2-like and T8(c)-like on the RELEASE processor executable,
T8(a) card, T9(c); reproduced with another number: T3(ii) (same failing dump), T3(v) (scale), T4 divergence at t = 0
(scale); not recomputed: T0, T5, T6, T7, T8(b), T9(b)). Amendments after it: `tensor/spec/TESTS.md` A8-A10 (batch 52):
T10's reading fixed (lattice mode functions), the undefined scale of A2/A5/T4 removed, A7's M bound replaced by a
criterion with the mechanism (A10), A6's s^2 pair queued.

### Claims of G2T (adopted from VERIFIER.md section 4)

May claim: (1) the tensor slice and kick are the specified fields (At, T^h to 3e-15 of rms; gt to 2 ulp);
(2) transverse-traceless to rounding, odd momentum constraint at an amplitude-independent floor; (3) the Hamiltonian
diagnostic's first-order stencil term R_lin (factor 1.0000), no first-order tensor violation of the evolution;
(4) linear tensor power on the mesh (e = 5.9e-5 on 32^3, release executable, both sectors; card 128^3 within 1.6e-4
per shell for k <= k_max/2; box variance within 4.5e-5 of the lattice sum, 0.84 sd above its expectation);
(5) r = 0.9828-0.9836 of 16 eps1 at crossing per shell in the quadratic deck (card median 0.9849 is the checker's);
(6) mode files equal an independent Bunch-Davies integration within 1e-6.
May not claim: local (level-2) tensor coefficients; several ranks or refined meshes; constraint preservation at
second order in the tensor amplitude (the momentum residual is second order, relative O(h), mesh-, step- and
mode-equation-independent) and therefore nothing at second order in the tensor amplitude (scalar-induced tensors,
tensor-scalar cross-correlations, the TT part of a scalar-only run's nonlinear evolution) without its own test;
the tensor power per shell during a run; `slice_window = false`, `noise_level2_background = friedmann` with tensors;
the card build's restart, lattice mode equation and kick-off options; T10 without naming the mode functions.

### State for the gate review

Every row has a verdict with a run id (CHECK_VERDICTS.md) and the fresh verifier has rerun T1, T3 and T10 from the
dumps (the condition above): the package is complete for an independent gate review, with two open items the
reviewer should weigh: T9(c) M (failed as written and under A7; A10 holds on processors at 32^3 and 64^3, its card
members wait in the queue as E-t128-mech) and T9(a), (d) (not read: the inflection deck's Fig. 6 medians need 256^3).
The verifier's independence is partial (it read CHECK.md and CHECK_VERDICTS.md before predicting; VERIFIER.md
section 5 item 6).

### Claims after the gate review (batch 54, 2026-12-01; decision 0065 items 1 and 3; GATE_REVIEW.md section 3)

G2T is signed PASS WITH RESERVATIONS for the first-order tensor capability only (tag
`stage/E-stoch-inf/G2T-pass-20261201`; coord/GATES.md). The claim list above stands with the reviewer's refinements:
- Item (4), linear tensor power: Track E's independent evidence is the QUADRATIC (slow-roll) deck (V1 at 32^3, SR128T
  on the card). On the inflection deck Track E has read the scalar spectrum and the constraint records with tensors
  on, not the tensor spectrum (T9(a) not run); the only number there is core's K4 (e = 2.5e-4). Every statement of
  item (4) names the deck.
- Item (5), the ratio: 0.9828-0.9836 of 16 eps1 is the lockstep (mode-function) ratio, the EXPECTED r of the deck; the
  mesh measures the realisation's r (core's K3: within 6.2e-4 of it on every shell); the card median 0.9849 is
  sampling around the expected value. Every quotation says which of the two it is.
- Item (3): "no first-order tensor violation of the evolution" rests on odd M at an amplitude-independent floor and on
  odd H equal to R_lin, the diagnostic's residual predicted in SPEC 6.3; that Z4c's own Ricci carries no such term is
  core's statement (interface section 8), taken over and not tested separately.
May not claim, added: any ratio of constraint records with tensors to a scalar-only twin (decision 0064 item 2(a));
the H record of a run with tensors as a measure of constraint violation (it carries R_lin); the inflection deck's
tensor spectrum and the anisotropic panel of Paper II's Fig. 6 (T9(a), (d) not run); that the scalar statistics are
unchanged at second order in the tensor amplitude (T5(b) only bounded by A6, whose s^2 pair has not run); anything on
the production decks with tensors (256^3, nmax2 = 4096: no tensor run exists); that the 7 upward excursions of T8(b)
are explained. Nothing at second order in the tensor amplitude before the six points of decision 0065 item 3 (OPEN.md).
