# G2T: verdicts of Track E's independent check (helper tensor/check, batch 48, 2026-12-01)

The criteria of `CRITERIA.md` (= `tensor/spec/TESTS.md`) judged from Track E's own runs and readers, on the published
processor build of `core/noise-tensor` (COMMIT 30590b48). Full table with my numbers beside core's, run ids and the
proposed dated amendments A1-A7: `tensor/check/CHECK.md`; predictions and outcomes: `tensor/check/JOURNAL.md`
entries 3-11. This file does not change `CRITERIA.md`; the lead copies the State column.

| Item | Verdict (as written) | Under the proposed amendment | Evidence (runs / analyses) |
|---|---|---|---|
| T0 | held (a) and (b) | - | E-20261201-144230-0d0a8e9, E-20261201-152119-81d06a1 |
| T1 | held for At (1.2e-15) and T^h (1.2e-15); failed as written for the diagonal of gt (4.4e-16 absolute = 1.8e-10 of rms: rounding of 1 + h) | held (A1) | same |
| T2 | held (a) 5.9e-5, (b) 14.9, (c) factor 1.1 | - | E-20261201-150553-0707bfd, E-20261201-154640-665bb5f |
| T3 | failed as written: (i) rounding floor of M; (ii)/(iv) even parts without s = 0 subtraction; (iii) rounding floor of H at t <= 0.8 and t >= 6.3; (v) control at t = 0 only | (i) held (A2, factor 1.76); (iii) held at 35/35 dumps (A3); (iv) held 16/16; (ii) held 20/21 (A4, 10-floor threshold); (v) held after t = 0 (A5) | E-20261201-150553-0707bfd, E-20261201-154454-2897314 (P0), E-20261201-153025-e3c0bd8, E-20261201-155311-c47f979, E-20261201-155447-30e43bd |
| T4 | det, trace, TT fraction held; odd divergence failed as written after t = 0 (rounding floor) | held (A2, factor 1.05) | same + E-20261201-152824-3df879a |
| T5 | (a), (b) change, (c) held; (b) even part failed as written (5.8e-8 > 1e-8) | held under A6 (1e-6); its s^2 scaling not run | E-20261201-150610-66f7645, E-20261201-153025-e3c0bd8 |
| T6 | held (16.09) | - | E-20261201-150610-66f7645, E-20261201-154640-665bb5f |
| T7 | held (78/78 files, 133/133 record lines) | - | E-20261201-152201-cdf4de7, E-20261201-152824-3df879a |
| T8 | at 128^3 on the CARD build of core/noise-tensor (q0137 ran before core's q0136; scouting): (a) HELD: lattice ref. rms 7.1e-6 at |n|^2 <= 256 (bound 1e-3), continuum ref. 3.3e-4 over all modes (per mode max 4.1e-3, rms 1.0e-3; bound 2e-2); (b) 7 of 854 shells beyond 3 sigma, all upward, none beyond 5 (chi^2/shell 1.04; predicted about 2 beyond 3 sigma: that number failed); (c) HELD: median r/(16 eps1) 0.9849 (0.983 +- 0.01) | - | card E-20261201-153921-9bc2b1f; analysis E-20261201-185141-cfbc687 (t8card.py); JOURNAL entries 5, 13, 14 |
| T9 | (b) held and (c) failed as written on processors (32^3: H 7.85, M 2.06); (a), (d) not run. CARD 128^3 (q0137): (b) HELD, 1.2e-6 max per shell; (c) FAILED as written (H ratio up to 29.1 at N = 3.67, M up to 9.26 at N = 2.53; refutation "factor 3" met for M and H); (a) not read (reader has the quadratic background only), (d) needs 256^3 | (c) under A7: H HELD at the one dump where it applies (t = 5.23: remainder 1.1e-3 of rms(H_T - H_S)); M FAILED (9.26 > 3), cause not named | E-20261201-153133-f431df9, E-20261201-155311-c47f979; card E-20261201-153921-9bc2b1f, analysis E-20261201-185141-cfbc687 |
| T10 | held (4.5e-5; z = 0.84) | - | E-20261201-150553-0707bfd, E-20261201-152824-3df879a |

Open items of the check: (3a) odd M is rounding (amplitude pair and 64^3 mesh pair: it is independent of the amplitude
and grows 5-6 times on the finer mesh; E-20261201-154454-2897314, E-20261201-162901-79228c8); (3b) TT of scalar-only
runs: second order (scalar-induced, converged between 32^3 and 64^3) at low shells, early, and on axis/diagonal shells;
first-order leakage from the stencil direction mismatch at the other shells, falling with resolution (same runs).
(3c) noise_kick_tensor = false, nghost 2 and 3, noise_background_eq = evolved: held.

**Blocking for release core-v0.11: none** (processor build). The card build is unjudged until core's q0136 and
Track E's q0137 have run. CRITERIA.md's last condition (a fresh verifier reruns at least T1, T3 and T10 from the
dumps) is not met by this helper, who is the checker, not the verifier.
