# Journal of tt2/check (Track E, second-agent check of core's second-order TT reference)

## Entry 1, 2026-12-02 06:40 PST: derivation committed before reading core's

Read so far of core's material: the header and section 1 ("Setting") of
`origin/core/tt-second-order:tracks/core/interfaces/tt_second_order.md`, and the run
directories (decks, `runs.json`, `.hst`), not section 2, not the journal, not `sf_tt2.py`.
My derivation: `DERIVATION.md` (equations (3.1)-(3.3), source Q1-Q13, leak term of u2).

Predictions for the term-by-term comparison with core's (2.8), written before opening it:
- P1. Core's equation has the same operator (d_t^2 - K_b d_t + chi_b q2s) and the same
  thirteen source terms up to grouping; if core writes the derivative term with Gamma
  computed from the metric and not the evolved one, that differs from the code only by
  the first-order Gamma constraint (zero to the momentum-constraint violation).
- P2. Core may or may not carry the second-order leak of u2 (-(1/2) chi_b P[M] u2). If it
  does not, its claimed agreement "to rounding" at off-axis wave vectors with |n|^2 <= 16
  needs the leak to be below rounding there; I predict the leak is 1e-4 to 1e-3 of H at
  |n| = 4 off the axes on 32 cells (from (q2_a - q_a^2)/q2s ~ 3e-3 times u2/h2 of order
  0.1 to 1). Refutation of my prediction: the measured even field matches without it to
  better than 1e-5 at those wave vectors.

Predictions for the comparison with the runs (my route: odd part -> Q -> integrate per
wave vector between dumps -> even part), written before any run:
- P3. Dump cadence 0.2454 (5 steps at 32 cells, 10 at 64), dumps hold phi, Pi, chi, K,
  gt, At. The kicks bring mode |n| in around t = ln|n| over Delta ln a ~ 0.35, i.e. 0 < t
  < 2.5 for the kick set |n|^2 <= 64. Between dumps I interpolate the first-order fields
  in time (four-point Lagrange per Fourier coefficient). For a mode inside the window
  (omega = k/a <~ 1.5 H) the interpolation error is ~ (omega dt)^4/100 ~ 2e-4; during its
  kick ramp (time scale ~ 0.2) it is of order several per cent of that mode. Expected
  agreement of the per-interval increment (measured minus free evolution, against the
  integrated source): 1e-2 to 1e-1 relative during 0 < t < 2.5, better than 1e-3 after
  t = 3 (no kicks, slow fields), until the increments reach the rounding of the run
  (|g2| ~ 1e-10 on a background 1: relative rounding 1e-6 per value, so increments
  smaller than ~1e-4 of H are rounding-limited).
- P4. Integrated from t = 0 (no re-initialisation): agreement with the even part at the
  end of the run to 1e-2 (the kick-period error accumulates once and is then carried).
- P5. Refutation of core's claim by my route would be: a residual per wave vector after
  t = 3 above 1e-3 of the increment that does not shrink with the integration step and
  is not explained by the interpolation; or a different scaling (the even part of the
  amplitude-2 pair not four times that of the amplitude-1 pair to rounding).
- P6. Controls that must fail: Q13 dropped (the matter term) changes H by 0.9-1 of itself
  (core's text says 94-98 % is the gradient stress); one geometric term with flipped sign
  changes H by at least several per cent; the + run alone instead of the pair puts the
  first-order leak P[g] into the "measured" field, small at low |n| (~(kh)^8 suppressed)
  and dominant at the top of the kick set.
- P7. The even part of a pair has no first-order leak: P[even(g)] of the amplitude-2 pair
  equals 4 x that of the amplitude-1 pair to rounding (a leak would scale as 2).
