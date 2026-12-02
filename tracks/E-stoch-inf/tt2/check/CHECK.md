# Second-agent check of core's second-order transverse-traceless reference

Track E, package `tt2/check`, batch 64 (decision 0074 item 4(a); decision 0065 item 3 (b),
(c), (d)). Checked: `origin/core/tt-second-order` (commit ad5d84f70), its interface text
`tracks/core/interfaces/tt_second_order.md` and module `python/nrpic/sf_tt2.py`, and the runs
of core named there (release core-v0.12, processors): core-20261202-125400-767e4c2 (SR32,
US32, US32x2), core-20261202-125351-0e785ce (SR64, US64), core-20261202-133553-c6c7361 (SR32,
second seed), core-20261202-135213-51a76ea (UT32, both sectors). My runs (all processors, 0
card-hours): R1 E-20261202-142852-e9cf929 (unit tests), R2 E-20261202-142905-dc756ec and R3
E-20261202-142946-0c6e6f9 (first battery, superseded scheme), R4 E-20261202-143406-d7e1991
(gauge map), R5 E-20261202-144010-09dd8cd (battery), R6 E-20261202-144815-9133092 (leak
equation), R7 E-20261202-145247-871cf1d (figures, summary), R8 E-20261202-145427-a5fbc69
(gauge map on dumps, shell power). Labels: [VERIFIED] measured in the run named or read at the
locator; [JUDGEMENT]; [NOT SHOWN] not tested here.

Blocking for citing this verification in a non-linear tensor result: none for the scalar
sector at noise level 0 on 32 and 64 cells and for the one both-sectors pair; the citation must
carry the two changes of section 7 (the u2 stencil leak enters the comparison on |n|^2 > 16 in
the inflection deck, and the Poisson-gauge field on |n|^2 > 16 depends on the lattice form of
the map at 0.1-0.6 per cent of X), and nothing beyond the runs listed is covered.

## 1. The equation, derived independently (item 1)

`DERIVATION.md` (committed a2065a199 before core's section 2 was opened) reads the equation
off `z4c_calcrhs.cpp` and `scalar_field_rhs.cpp`: d_t H = -2A, d_t A = (1/2) chi_b q2s H +
K_b A + P[Q] - (1/2) chi_b P[M] u2, with thirteen quadratic terms Q1-Q13. Term by term against
core's (2.8) (JOURNAL entry 2): no term differs; core groups Q6 with Q9 (they cancel in part),
Q8 with Q10, and sets tr g = 0 (the code keeps it zero). The linear part is the same, including
the second-order stencil leak of u2, which core states in (2.9) and then leaves out of its
reference. My expansion is checked against the even part of a port of the full At right-hand
side: 1.67e-7 at amplitude 1e-3, falling by 4.00 when the amplitude halves (R1, U4) [VERIFIED].
The kicks are state-independent (`scalar_field_noise.cpp:866-900`, `scalar_field_noise_tensor.cpp:429-449`:
background coefficients times synthesised noise), so they have no second-order part; the
end-of-step algebraic constraints change gt and At at second order only by delta_ij multiples
[VERIFIED, read; the run comparison leaves no room for a missing even term above 1e-4 of X].

## 2. My route against the runs (item 2)

Reader (`scripts/tt2lib.py`) tested on the history file (box means to 6e-13, a common
normalisation factor), stencil symbols against the coefficients (6e-16), projector identities
(<= 2e-15), a planted TT wave (5e-16) (R1, `fig/fig_unit.png`) [VERIFIED]. Route: first-order
fields from the ODD part of each pair; Q1-Q13 and the u2 term from them and from the EVEN
chi; RK4 per wave vector between dumps; first-order fields between dumps by Hermite
interpolation of F/W (W the window of each wave vector) with exact derivatives (p, (2/3) kap,
-2a), a and kap as derivatives of those interpolants (`scripts/check_pair.py`, scheme
hermiteWd). d = |measured - predicted| / |predicted| over the set; global integration from the
second dump (the first dump interval is the one my route resolves worst; from t = 0 in
parentheses). R5, `fig/fig_pairs.png`, `fig/fig_scatter.png`:

| pair | Q4 (|n|^2 <= 16), max over t >= 2 | Q4 end, rho, ratio | Q8 (16 < |n|^2 <= 64), max t >= 2 | Q16 end |
|---|---|---|---|---|
| SR32 (t to 5.9) | 2.0e-4 | 1.9e-4 (8.5e-4), 0.99999998, 1.000013 | 1.8e-3 | 7.8e-3 |
| US32 (t to 10.3) | 1.5e-4 | 1.5e-4 (7.9e-4), 0.99999999, 1.000027 | 1.9e-3 | 2.5e-2 |
| US32x2 (scale 2, t to 5.9) | 6.4e-5 | 6.4e-5 | 3.3e-4 | 4.1e-3 |
| SR64 (t to 2.95) | 1.1e-4 | 8.5e-5 (8.9e-4) | 1.2e-3 | 4.9e-3 |
| US64 (t to 2.95) | 8.0e-5 | 7.5e-5 (8.1e-4) | 6.8e-4 | 4.9e-3 |
| SR32 second seed | 3.0e-4 | 3.0e-4 (6.7e-4) | 2.1e-3 | - |
| UT32 both sectors (t to 5.9) | 8.8e-4 | 8.0e-4 (1.2e-2), 0.9999997, 1.00015 | 2.2e-4 | 1.0e-3 |

[VERIFIED, R5.] What limits my route: the step (nsub 4 and 8 agree to three digits); the
interpolation (Lagrange or plain Hermite: 2-5e-3 on SR32, 8e-2 on UT32; every second dump
with my scheme: x 2.0-2.2, `fig/fig_sensitivity.png`); the run's rounding (US32 Q4 1.5e-4 at
scale 1 against 6.4e-5 at scale 2; Q8 1.3e-3 against 3.2e-4, the factor 4 of rounding). So my
residual on Q4 is a route floor of ~6e-5 (the kick period) plus the run's rounding; core's
6e-5 to 6e-4 on Q4 lies inside what my route can resolve, and nothing above it was found.
With the tensor sources my route is ten times coarser than core's reference (8e-4 against
1.8e-5 to 8.4e-5): it confirms the both-sectors field to 1e-3, not to core's level [VERIFIED].
Per-interval increments restarted from the measured even state agree to 1e-3 - 3e-3 while
the modes enter (t <= 2.5), `fig/fig_increments.png`.

Prediction record: B1-B9 held, B10 failed (the first scheme reached only 0.1 with both sectors;
cause found and removed), C1-C5 of entry 3 held except C2's first dump interval (JOURNAL).

## 3. Controls that must fail (item 3) [VERIFIED, R5, `fig/fig_flips.png`]

- Matter term dropped (integrated from t = 0): d >= 25 on Q4 for every scalar pair (t >= 0.9);
  0.37-0.45 with both sectors.
- Matter term alone: d = 0.016-0.040 on Q4 (scalar pairs; the geometric share 1.7-2.5 per
  cent at the end), 50-200 times my d; with both sectors 2.0-2.8.
- Each of Q1-Q12 flipped in sign alone: smallest effect 1.9e-3 (SR32 seed 2) to 2.9e-3 against
  my d 0.8-3.0e-4 in the scalar pairs (6-30 times over); with both sectors Q3, Q4, Q11, Q12
  give 0.6-1.1, the smallest (Q5) 5.0e-3 against 8.8e-4 (5.6 times). Every term of (2.8) is thereby tested
  with its sign in at least one pair.
- The pair replaced by the + run alone: d = 0.2-0.4 on Q4 and 19-43 on Q8 at the end (32
  cells); 1.6e6 with both sectors (the odd part is the tensor field itself).

## 4. The leak (item 4) [VERIFIED, R5, R6, `fig/fig_leak.png`]

- Absent from the even part: the even TT part of the scale-2 pair is 4.0000 times that of the
  scale-1 pair on Q4 (3.999935-4.000052 over 0.74 <= t <= 10.3) and on Q8 from t = 1.5
  (3.99997-4.00046); the odd part 2.000 (1.99983-2.00133). And my route, which knows nothing of
  the first-order leak, matches the even part on Q8 to 1.8e-3 where the leak is 13-43 times the
  even field.
- Present in a single run, with the size: on 32 cells at t = 2.95, the leak per mode (core's
  normalisation, c = eps:t/2, t = fftn/N^3) is 4.2e-15 (Q4) and 5.8e-14 (Q8) in SR32, 6.8e-15 and
  1.3e-13 in US32, against an even field of 4.1e-14 / 4.4e-15 (SR32) and 6.4e-14 / 4.4e-15
  (US32). Core's "8.6e-14 a mode against 4.0e-14 (Q4) and 3.1e-15 (Q8)" HOLDS WITH A CHANGE:
  the 8.6e-14 is the Q8 leak (it lies between my SR32 and US32 values), the leak on Q4 is 0.1 of
  the field, not above it; on 64 cells the leak is 60 times smaller (Q4 0.002, Q8 0.26-0.57 of
  the field).
- Its equation: my own first-order leak equation (core's (4.1)) integrated from the odd chi
  predicts P[odd g] to 5e-4 - 2.5e-3 (rho >= 0.999998) on Q4 and Q8 from t = 1.7 on 32 cells;
  on 64 cells Q8 to 1e-3, Q4 only to 5e-2 - 0.1 where the leak is ~30 times the rounding (R6).

## 5. The gauge map (item 5) [VERIFIED, R4, R8, `fig/fig_gauge_check.png`, `fig/fig_extras.png`]

- Closed form: plane waves (one scalar wave; two scalar waves; two scalar and one tensor wave,
  random amplitudes and phases, N = 16, 32, 64, stencil and continuum symbols) as finite sums of
  exponentials, (G.1) of kb's GAUGE.md evaluated product by product with my projector, against
  `sf_tt2.poisson_terms` on the same fields: every group (log, ss, st, tt) and the total within
  1e-15 of the total (case A, whose total is pure lattice anisotropy, within 1.4e-12 of a total
  of 1e-9).
- A finding: the two forms core offers, (G.1) and (9.1) with item 1, are equal in the continuum
  (2.0e-15) but not on the mesh: 9.8e-2 (N = 16), 1.3e-4 (N = 32), 2.0e-6 (N = 64) for waves
  |n| ~ 2-3, the truncation of the discrete product rule. On the dumps at t = 5.89 (R8): Q4
  1.7e-4 (SR32), 2.8e-5 (US32), 1.0e-5 (UT32) of X; Q8 6.3e-3, 1.5e-3, 1.5e-4 of X, i.e. up to
  10 per cent of the Poisson-gauge terms themselves on Q8 in the slow-roll deck.
- Sizes on the dumps (tool G.1): gauge terms 2.6 per cent (SR32) and 2.9 per cent (US32) of X on
  Q4, 6.1 and 13 per cent on Q8; 31 per cent (Q4) and 73 per cent (Q8) with both sectors.

## 6. Both sectors (item 6) [VERIFIED, R5, R8]

UT32 at every dump from t = 0.49 to 5.89 (from dump 1): Q4 d <= 1.1e-3 (8.0e-4 at the end),
Q8 <= 6.5e-4 (2.1e-4 at the end), rho 0.9999997. The geometric terms carry the field (Q4 shares
at the end: Q12 = -2 a a 0.84, Q4 (Gamma Gamma) 0.80, Q3 0.47, Q13 matter 0.38, Q11 0.31); the
matter term alone misses by 2.0-2.8. Power per shell over the scalar-only pair (same scalar
draws: the odd phi of US32 and UT32 agree to 7e-9) at t = 5.89: 2.07 (|n|^2 = 1), 4.80 (2),
14.8 (3), 14.1 (4).

## 7. "What a non-linear tensor result of Track E may claim" (core's section 8 item 2)

1. "That the even part of the TT projection of gt of a sign pair (every stochastic scale
   flipped) is the second-order response of Einstein's equations to the first-order fields of the
   papers' formalism, in geodesic slicing with zero shift, with the accuracy above, with or
   without the tensor sources" -- HOLDS WITH A CHANGE. My route shows the even part is the
   second-order response of the code's equations to the run's own first-order fields (its odd
   part) to 1-3e-4 (scalar, Q4), 2e-3 (Q8), 8.8e-4 / 6.5e-4 with both sectors; "the papers'
   formalism" rests on core's T1 (odd parts against the mode-file reference), NOT SHOWN here.
   Change: the accuracy with both sectors is confirmed to 1e-3, not to core's 8.4e-5.
2. "...and that it does not depend on the second-order completion of the kicks" -- HOLDS WITH A
   CHANGE: the kicks have no second-order part (read), but the TT field takes up u2 through the
   stencil leak, and u2 does depend on the completion: on Q4 its effect is <= 3e-7 of X; on Q8
   in the inflection deck it is 1.1e-3 of X (US32 at t = 10.3) and dominates the comparison at
   scale 2 (Q8: 3.2e-4 with the term, 1.96e-3 without, R5) -- this term, not rounding, is core's
   Q8 floor of 2.0e-3 at scale 2.
3. "Its power per shell as a number, in the code's gauge and, with poisson_terms, in the Poisson
   gauge ... Scalar sector alone: the two gauges differ by 2.6 to 2.9 per cent at |n|^2 <= 16
   and 6 to 13 per cent over the kick set once frozen, by order one while the modes enter. Both
   sectors: by 31 per cent at |n|^2 <= 16 at t = 5.9 and by a factor 6 at the first dump" --
   HOLDS WITH A CHANGE: 2.6, 2.9, 6.1, 13 and 31 per cent reproduced at t = 5.89 (R8); the
   Poisson-gauge value on |n|^2 > 16 carries the lattice form ambiguity of section 5 (0.15-0.6
   per cent of X), to be stated with it. "By order one while the modes enter", "a factor 6 at
   the first dump": NOT SHOWN.
4. "Scalar sector alone: that the standard equation ... holds for it to 2 to 6 per cent in this
   gauge" -- HOLDS WITH A CHANGE: 1.6-4.0 per cent for t >= 0.9 in my runs (up to 6.9 per cent at
   the first dumps). "With the tensor sources it does not ... the second-order power on the
   shells 1 and 2 is 2.1 and 4.8 times the scalar-only one at t = 5.9" -- HOLDS (2.07, 4.80);
   "the matter term's response is 0.18 to 0.37 of the rest": NOT SHOWN in that form (matter
   alone misses by 2.0-2.8; matter dropped misses by 0.37-0.45).
5. "It may not claim the scalar-induced gravitational-wave spectrum" -- HOLDS.
6. "... a second-order tensor power without its definition ... P[h h]/2, 1.4e-13 a mode against
   X = 1.2e-13 in the run with both sectors" -- the formula HOLDS (closed form, section 5); the
   sizes NOT SHOWN.
7. "... anything from one run without its sign partner ...: scalar sector alone, the leak exceeds
   the signal on 32 cells; with the tensor sources the odd TT part is the first-order tensor
   field itself, 6e5 times X" -- HOLDS WITH A CHANGE: on 32 cells the leak exceeds the signal on
   |n|^2 > 16 (13-43 times) but is 0.1 of it on |n|^2 <= 16; with the tensor sources the odd part
   is 1.5-1.6e6 times X at t = 2.95 on Q4 and Q8 (the factor depends on set and time).
8. "... the same verification for noise levels 1 and 2, lattice, production meshes and mode
   sets, both sectors on a second mesh, deck or seed: none was run here" -- HOLDS (none run here
   either).
9. "... an order of magnitude from R10 for the scalar sector alone" -- NOT SHOWN.

## 8. Not done

No run of AthenaK (none needed); the reference of core (`sf_tt2.Reference`) was not run or read
beyond its interface; the first dump interval of UT32 (7.7e-2 of the then small field) is not
resolved by my route; noise levels 1, 2, other decks, meshes and seeds: not checked; R10: not
checked. The superseded first battery (R2, R3) stays on record (entry 3).
