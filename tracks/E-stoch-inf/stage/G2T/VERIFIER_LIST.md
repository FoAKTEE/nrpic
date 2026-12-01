# What the fresh verifier of the addendum G2T recomputes (lead of E, batch 49, 2026-12-01)

Criteria: `tensor/spec/TESTS.md` T0-T10 as written and with the dated amendments A1-A7 (post hoc, marked as such);
`CRITERIA.md` here. Give the verifier these and the run outputs, not `CHECK_VERDICTS.md` or `tensor/check/CHECK.md`.
The source under test is branch `core/noise-tensor` (source commit 01202bb7; executables
`scratch/core/exe/core_noise-tensor/`), to be repeated on release core-v0.11 for the gate result (decision 0061 item 1).
The verifier writes its own TT projector and mode reference (Track E's `tensor/check/tt_power.py`, `tcheck.py`,
`t8card.py` and `tensor/spec/ref/` may be read, not imported) and tests the projector on analytic fields first.

| # | Recompute | From (raw) | Criterion |
|---|---|---|---|
| W1 | T1: kick field T^h and the slice's At, gt after one step against an own synthesis from the mode file and the Philox draws | run E-20261201-144230-0d0a8e9 (T1 member) | 1e-12 of the rms (gt: A1 reading) |
| W2 | T3: constraint fields H, M of the pairs at scale +-1, +-1/2 and 1e-3; odd and even parts; even-part ratio with the s = 0 run subtracted; H against the stencil residual of gt | runs E-20261201-150553-0707bfd (P1, PM, PH, PMH, L3, L3m), E-20261201-154454-2897314 (P0) | T3(i)-(v) as written and A2-A4 |
| W3 | T10: box variance of h_ij against the realisation's own lattice sum and the expectation's sampling sd | the scale-1 run of W2 | 1e-4; 3 sd |
| W4 | T8 at 128^3 (card): per-mode amplitudes against the lattice reference (|n|^2 <= 256), ratio r per shell against 16 eps1 at crossing x next order, median | card run E-20261201-153921-9bc2b1f, member SR128T | T8(a)-(c) |
| W5 | T9 at 128^3 (card): R^NR shell spectra with and without the tensor sector; record means of |H|/[H], |M|/[M] both over scalar only; H_T - H_S against the stencil residual | same card run, members USR128T, USR128S | T9(b), (c) as written and A7 |
| W6 | T2, T6 per-mode convergence in the step (optional) | runs of `tensor/check/README.md` (B, C lists) | T2, T6 |

Open items the verifier should see: T9(c) for M fails A7 (9.26 against 3) and its cause is open; T8(b) shows 7 of 854
shells beyond 3 sigma, all upward; T9(a) and T9(d) not read; core's own card check (q0136) had not run when q0137 ran.
