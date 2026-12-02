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

## Entry 2, 2026-12-02 07:05 PST: term-by-term comparison with core's (2.8); tools; predictions of the battery

Core's section 2 read AFTER commit a2065a199. Term by term (my Q-numbers of DERIVATION.md
section 4 against core's (2.8)):
- Q3 = (1/2) g_cd DD_cd g_ij; Q1 = g_c(i D_j) G_c (evolved Gamma); Q2 = (1/2)(D_a g_ad) D_d
  g_ij (mine keeps -(1/2) D_c tr g in Gamma^c; core sets tr g = 0, which section 1 of
  DERIVATION shows the code keeps); Q4 = core's GammaGamma_ij, same three products in the
  same index order; Q5, Q7, Q11, Q12, Q13 identical.
- Core cancels -(1/2) u DD u (my Q6) against +(1/2) u DD u inside my Q9: same sum.
- Core's -(1/6) g lap u = my Q8 (+1/2) + the lap u part of Q10 (-2/3); core's -(1/3) g D.G
  = the rest of Q10; core's u(-(1/2) lap g + D_(i G_j)) = the rest of Q9. Same.
- Linear part (2.9): identical, including the stencil leak of u2: core's
  +(chi_b/2) P[DD u2] is my -(1/2) chi_b P[M] u2 (DD has symbol -M). Core LEAVES IT OUT
  of its reference (u2 depends on the kick completion); I include it, taken from the
  even part of chi, and report its size. P1 held; P2: core does not carry the leak.
No term differs. [VERIFIED, read against my committed text.]

Tool tests (run registered below as R1, t_unit.py), seen in a scratch trial first:
reader box means against the .hst 6.3e-13 (a common factor in all four columns, the
hst's volume normalisation; rms of phi 7e-12), symbols against the stencil coefficients
6e-16, projector identities <= 2e-15, planted TT wave 5e-16; algebra test: my Q against
the even part of my port of the full At right-hand side, 1.67e-7 at eps = 1e-3, ratio
4.00 when eps halves (fourth order remainder), so no second-order term is missing from Q;
control with Q4 flipped 0.22.

A scratch trial (not registered; SR32 pair to t = 1.47, nsub = 4) was seen before these
predictions: Q4 d = 2.8e-2 at t = 0.25 falling to 4.4e-3 at t = 1.47, rho 0.99999,
ratio 1.002; matter term dropped d = 22-36; geometric share 3-4.5 per cent.

Predictions of the battery (R2: every pair of core's runs with my route; sensitivity
runs on SR32), before it runs:
- B1 (global mode, Q4): d falls from ~3e-2 at the first dump to <= 5e-3 by t = 1.5 and
  stays below 5e-3 to the end (the kick-period error is carried, then frozen); rho >=
  0.9999; ratio within 5e-3. Q8: d <= 5e-2 once its modes are in (t >= 2).
- B2 (cadence): with every second dump only (every = 2) d grows by 8 to 16 where it is
  interpolation-limited; if it does not grow, the residual is not interpolation and core's
  claim would be in question.
- B3 (integration step): nsub 4 -> 8 changes d by < 1e-4.
- B4 (scheme): four-point Lagrange for f, u, g instead of Hermite: d larger by >= 2.
- B5 (controls): matter term dropped d >= 10; matter alone d = the geometric share
  (3-6 per cent), resolved by >= 5 times my d after t = 1.5; a single geometric term
  flipped is resolved where 2 x its share > 3 x my d.
- B6 (u2 leak): its effect on Q4 below 1e-4 (axis and body-diagonal vectors zero); on
  Q8 up to 1e-3.
- B7 (single run): + run alone against the reference: d >= 1 on Q8 from t ~ 1, of order 1
  on Q4 late (leak comparable with the field).
- B8 (amplitude pair US32x2): even part 4.000 x within 1e-4 on Q4, odd 2.000.
- B9 (64 cells): d of the same size as 32 cells (same physical mode set and dump times).
- B10 (both sectors UT32): Q4 d <= 1e-2 after t = 1.5; matter alone misses by > 1.
Refutation of core's claim by this route: Q4 d after t = 2 above 2e-2 and not reduced
by the cadence test (B2), or a residual concentrated on off-axis vectors at the size of
the u2 leak.
