# G2T of Track E (tensor sources of release core-v0.11): what is carried (batch 54, 2026-12-01)

Signed PASS WITH RESERVATIONS for the first-order tensor capability only (decision 0065 item 1; GATE_REVIEW.md; tag
`stage/E-stoch-inf/G2T-pass-20261201`; coord/GATES.md). Claims: CRITERIA.md, last section. Nothing below is passed.

## Carried tests (owner: Track E unless named)

| Item | State | What closes it |
|---|---|---|
| T9(c) constraint records of the inflection deck, both sectors | FAILED as written (H ratio 29.1, M ratio 9.26 on the card; 7.85, 2.06 at 32^3) and as first amended (A7: M fails); A10 was written after the data and holds only on the runs it was built from | q0150 (E-t128-mech, waiting; future/round2 JOURNAL entry 1, P1-P7) is A10's first independent test; read it with `future/round2/scripts/mech.py RUNDIR OUT` |
| T9(a) tensor amplitudes of the inflection deck against the lattice reference | NOT RUN by Track E (core's K4: e = 2.5e-4 at 128^3) | read from the existing card dumps of q0137 (E-20261201-153921-9bc2b1f, member USR128T) with the tensor/check reader; processors only |
| T9(d) anisotropic spectra with tensors (Paper II Fig. 6) | NOT RUN (needs 256^3) | only if the anisotropic sector is to be claimed: a 256^3 card member, entered at priority 5 with its cost |
| T8(b) "within 3 sigma per shell" | FAILED as written: 7 of 854 shells beyond 3 sigma (2.3 expected for a Gaussian), all upward, none beyond 5; not refuted | stays failed; an explanation of the count (skew of a ratio of sampled powers) is a judgement until a test on another seed set |
| T6 second clause (lockstep tensor mode functions against `tensor/spec/ref/` at order 4) | NO VERDICT anywhere | processor reading of the existing T6 runs (S6b, S6c of E-20261201-150610-66f7645) against `tensor/spec/ref/`; record a verdict or NOT RUN |
| A6's s^2 pair of T5(b) | not run (USR128Tq in q0150) | read with q0150 |

## The six points of decision 0065 item 3 (before any non-linear tensor result: F1 beyond an upper bound, F6, F10)

| Point | Owner | State |
|---|---|---|
| (a) derivation of the second-order residual of the kick and of the initial slice that predicts the measured momentum-constraint field cell by cell (correlation and amplitude stated in advance), its rise to t ~ 2 and decay, its independence of mesh and step | core (next source session), Track E supplies the measured field | field posted to core this batch: member U32TO of run E-20261201-211309-cf82fa8 with its reader (outbox, measured-momentum-field-u32to) |
| (b) effect of the residual on the second-order transverse-traceless field: a kick and slice consistent at second order, or a run in which the observable could change (changed damping, `noise_kick_tensor = false`) | core (derivation, source), Track E (the run) | open |
| (c) scalar-induced TT power separated from the first-order leakage of the scalar part through the projection stencil: two meshes, axis and diagonal shells, s^4 against s^2 | Track E | open; inputs exist in part (tensor/check item 3b, 32^3 and 64^3) |
| (d) a statement on the gauge: the TT part of gt in geodesic slicing while sources act is not the induced GW spectrum; read after the sources stop, or in two slicings | core (statement), Track E (reading) | open |
| (e) q0150 judged and the remaining parts of T9 run if the anisotropic sector is to be claimed | Track E | q0150 waiting; T9(a) processor reading; T9(d) only on demand |
| (f) the same derivation for the scalar kick (the scalar-only twin's early momentum residual is mesh-independent too: gate review R2, decision 0065 item 2) | core | open; Track E supplies member U32S of the same run on request |

## Other reservations of the review (GATE_REVIEW.md section 5)

Post-hoc amendments with thin margins (A2's factor 2 against a measured 1.76; A4's 10-floor threshold with one failing
dump; A8's reading of T10; A9's removal of the t = 0 scale; A10's bands set on the runs they describe); partial
independence (the verifier read the checker's verdicts first; T0, T5, T6, T7, T8(b), T9(b) have one Track E reader);
not exercised: the card build's restart, lattice mode equation and kick-off options, several ranks and refined meshes,
level-2 local tensor coefficients, `slice_window = false` and `noise_level2_background = friedmann` with tensors, any
256^3 tensor run. The note's tensor section follows the claim list from note R22 (E-20261201-235704-62008b5).
