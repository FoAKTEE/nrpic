# CHECK: Track E's independent check of core's tensor stochastic sources (G2T, decision 0057 item 5(c))

Helper tensor/check of E-stoch-inf, batch 48, 2026-12-01. Executables (read-only): processor build of branch
`core/noise-tensor` (`scratch/core/exe/core_noise-tensor/athena_cpu`, sha256 4a10d416..., COMMIT 30590b48) and release
core-v0.10 (`.work/build_cpu_v10/src/athena`). Readers and references: Track E's own only (`tcheck.py`, `tt_power.py`,
`tensor/spec/ref/`, `noise/ref/philox_ref.py`, `ladder/scripts/ladder_lib.py`); nothing of `python/nrpic/` was
imported and core's analysis scripts were not run. Criteria: `tensor/spec/TESTS.md` (fixed 2026-12-01 before the
implementation). Predictions and outcomes in detail: `JOURNAL.md` entries 3 to 11. Meshes: SR64 = 64^3 for T0 and T1
(TESTS's deck); the evolution tests on 32^3 with the same mode set (nmax2 = 64, top shell at k dx = pi/2), core's mesh,
because a 64^3 run to t = 8.5 costs about 2 h on one core (22 s per cycle, run E-20261201-144230-0d0a8e9); 64^3
members to t = 3 for the mesh pairs of item (3).

Verdict words: **held**; **failed as written** (the criterion's wording does not hold; reason stated; where the cause
is not a defect of the implementation a dated amendment is proposed below, the earlier wording kept); **not run**.

Runs (all registered under `tracks/E-stoch-inf/runs/`): A = E-20261201-144230-0d0a8e9 (T0, T1; 64^3);
B = E-20261201-150553-0707bfd (tensor only, 32^3: P1, PM, PH, PMH, L3, L3m, L3b, PC, PCm);
C = E-20261201-150610-66f7645 (SA, SB, SC, SAh, S6b, S6c, KF, BE, NG2, NG3; 32^3); D = E-20261201-152201-cdf4de7 (T7r);
E = E-20261201-154454-2897314 (P1_64, PM_64, SA_64 to t = 3; P0 32^3); F = E-20261201-153133-f431df9 (U32T, U32S).
Analyses: a1 = E-20261201-152119-81d06a1 (T0, T1), a2 = E-20261201-152824-3df879a (T7, T10, +-1 pair),
a3 = E-20261201-153025-e3c0bd8 (T5, T3 pairs, T4), a4 = E-20261201-154640-665bb5f (T2, T6, items 3a-3c;
E-20261201-154509-34e6881 superseded), a5 = E-20261201-155311-c47f979 (T3 even with s = 0, T9 processors),
a6 = E-20261201-155447-30e43bd (amended T3/T4 criteria), a7 = E-20261201-162901-79228c8 (64^3 pairs).

| Test | Criterion (TESTS.md, abridged) | Verdict | Mine (run) | Core's (interface text section 7) |
|---|---|---|---|---|
| T0(a) | option absent: bytes of core-v0.10 | **held** (one deck) | SR64 64 cycles: 20 of 20 files identical incl. restart files (A, a1) | 75 of 75 regression items, 180 files of ten decks |
| T0(b) | scale 0: bytes except the new lockstep rows | **held** | 16 of 16 common data files identical; restart files differ (input text, longer side file); `.tmodes`, `.sf.tens.hst` added (A, a1) | 16 of 16 files |
| T1(a) At | max diff <= 1e-12 of rms | **held** | 1.2e-15 of rms(At) = 5.6e-6 (A, a1) | 3.4e-15 |
| T1(a) gt | max diff <= 1e-12 of rms | **failed as written** (rounding of 1 + h) | off-diagonal 7.6e-16 of rms; diagonal 4.4e-16 absolute = 1.8e-10 of rms(gt - delta) = 2.5e-6, i.e. 2 ulp(1); above the refutation bound 1e-10 without a defect (A, a1) | 4.4e-16 absolute (5.0e-10 of rms h) |
| T1(b) | kick field T^h <= 1e-12 of rms | **held** | 1.2e-15 against my algebraic synthesis at t = 0 and against the record's S_h at both dumps; record h, h' exact, S_h 6.8e-16 (A, a1) | 2.5e-15 |
| T2(a) | e <= 1e-4 at every dump (Courant 0.25), against the lattice reference | **held** | max 5.9e-5, end 5.4e-5, 32^3, scale 1e-3 (B, a4) | lattice mode eq. 2.3e-5 / 2.5e-6 against its own record |
| T2(b) | e(0.25)/e(0.125) in [12, 20] at the last dump | **held** | 14.9 (5.44e-5 / 3.65e-6) (B, a4) | 13.5 at scale 1e-3 |
| T2(c) | continuum offset within 2 of the reference's dispersion | **held** | 3.2e-4 against my lattice-continuum distance 2.9e-4 (factor 1.1) (B, a4; E-20261201-144900-4d5ce26) | shells 2.9e-4 |
| T3(i) | rms O[M] < 1e-12 rms(qh At) | **failed as written** (rounding floor) | 1.2e-10 at t = 0, 2e-9 to 4e-9 during entry, 8.2e-5 at t = 8.5; absolute floor 6.5e-16 to 2.3e-14, the same at s = 1, 1/2, 1e-3 (relative values scale as 1/s: factor 760-1240 between s = 1 and 1e-3) (B, a2, a3, a4) | up to 1.5e-8 of rms(At)/dx |
| T3(ii) | E[M](1/2)/E[M](1) in [0.24, 0.26] | **failed as written; held after subtracting s = 0 where above the floor** | without s = 0 subtraction 0.2500-0.2509 to t = 4, then 0.41-0.89 (floor); with P0 subtracted 0.2481-0.2509 to t = 5.01 (B, E, a3, a5) | 0.2500-0.2503 (s = 0 subtracted) |
| T3(iii) | O[H] = stencil residual within 1e-3 of rms O[H], every dump | **failed as written** at t <= 0.8 and t >= 6.3 (rounding floor of H) | 0.50 at t = 0, below 1e-3 for 1.03 <= t <= 6.0 (minimum 9e-7), 8.2e-2 at 8.5; the remainder is an amplitude-independent floor 2e-15 to 3.7e-14; sign as predicted (B, a2, a3) | within 6.3e-4 from t = 1 (3.6e-14 absolute before) |
| T3(iv) | E[H](1/2)/E[H](1) in [0.24, 0.26] | **failed as written** (background part); **held after subtracting s = 0** where above 10 floors | without subtraction 1.0 (E[H] = 3.07e-11 is the homogeneous evolution's violation, even in s); with P0 subtracted 0.2483-0.2554 at the 16 dumps above 10 floors (t <= 3.78) (E, a5, a6) | 0.248-0.251 (s = 0 subtracted) |
| T3(v) | control: continuum O[M] >= 1e-6 rms(qh At) | **held from t = 0.79; failed at t = 0** | 2.1e-8 at t = 0 (slice dominated by low shells), 9.6e-6 at 0.79, 4.3e-3 from t = 2.3; non-TT fraction of odd gt 3.8e-6 (B, a4) | 1.5e-6 rising to 1e-2 |
| T4 det, trace | <= 1e-13 | **held** | 1.3e-15 / 1.6e-15; 7.3e-16 / 6.5e-16 of max|At| (P1 / SB) (a3) | 1.3e-15, 6.2e-16 |
| T4 divergence | odd D_j At_ij <= 1e-12 rms(qh At) | **failed as written after t = 0** (rounding floor) | 9.6e-13 at t = 0 (not first order: 1.4e-15 at s = 1e-3; third order of the slice's det/trace rescaling [JUDGEMENT]), then 1e-9 to 2e-9, 8.9e-7 at t = 8.5; absolute 3.8e-17 at the end for s = 1, 1/2 and 1e-3 (a2, a3, a4, a6) | not reported separately |
| T4 TT fraction | odd gt TT power >= 1 - 1e-10 | **held** | 1 - 2.1e-19 (a2) | 1 - 1.9e-16 |
| T5(a) | scalar fields at t = 0 and noise fields bit-identical | **held** | phi, Pi, chi, K identical; six noise fields identical at 35 of 35 dumps (C, a3) | identical |
| T5(b) change | rms(R_B - R_A)/rms R_A <= 1e-4 | **held** | 9.4e-7 at the end (odd part 9.4e-7) (C, a3) | 9.4e-7 per mode |
| T5(b) even | (R_B + R_C)/2 - R_A <= 1e-8 of rms R_A | **failed as written** (the second order is h^2/R ~ 2e-7, not 1e-10) | 5.8e-8 from t = 2 on (9.6e-9 at t = 0) (C, a3) | phi even part 2.5e-8 |
| T5(c) | per shell |Delta_B/Delta_A - 1| <= 1e-4 | **held** | 4.3e-6 max over 44 shells (C, a3) | - |
| T6 | Richardson ratio 12-21 | **held** | 16.09 at t = 7.76, 8.00, 8.50 (order 4.01) (C, a4) | 16.09 to t = 4 |
| T7 | bytes after the restart | **held** | 78 of 78 dumps/.modes/.tmodes identical; 133 of 133 lines of each of the three records (C, D, a2) | 15 of 15 files |
| T8 | ratio in the quadratic deck (card) | **not run** (queued: q0137, 128^3) | predictions JOURNAL entry 5 | 32^3: 0.983 of 16 eps1 |
| T9(a), (d) | tensor spectrum; Fig. 6 medians (card) | **not run** (q0137 for (a); (d) needs 256^3) | - | - |
| T9(b) | scalar spectrum with both sectors within 1e-3 of the twin | **held on processors** (32^3; card member q0137 pending) | 1.2e-6 max per shell (F, a5) | phi moved by 1.4e-6 |
| T9(c) | constraint record means within a factor 1.5 of the twin | **failed as written** (processors, 32^3) | <\|H\|/[H]> up to 7.85 (N = 6.0), <\|M\|/[M]> up to 2.06 (N = 0.88); H_T - H_S equals the diagnostic's stencil residual of gt_T - gt_S within 5.4e-4 (t = 2.65) and 2.0e-3 (t = 5.25) (F, a5) | 7.8 and 2.05 |
| T10 | box variance vs own sum within 1e-4; within 3 sd of the expectation | **held** | at most 4.5e-5 for t >= 0.25 (2.5e-5 at the end); z = +0.84 (B, a2) | 6e-6 (lattice), 1.8e-4 (shells); z = 0.84 |

Items of the task beyond TESTS.md:

| Item | Verdict | Evidence |
|---|---|---|
| (3a) odd part of M_i: rounding or not | **rounding** [VERIFIED by amplitude and mesh] | absolute rms O[M] identical within a factor 1.76 at s = 1 and s = 1e-3 at every dump (a6); relative values 760-1240 times larger at s = 1e-3 (a4); same for the centred divergence of odd At (factor <= 1.05 after t = 0). Mesh: on 64^3 rms O[M] is 4.7 to 6.4 times the 32^3 value (t = 0.5 to 3; 1.3e-8 against 3.1e-9 of rms(qh At) at t = 3): a truncation term of the sixth-order stencils would fall by about 64, rounding through derivative operators grows (E, a7) |
| (3b) TT part of scalar-only runs: induced or discretisation | **both, separated** [VERIFIED by amplitude and mesh] | TT power SA/SAh (scalar amplitude 1 vs 1/2) = 16.0 early and at |n|^2 <= 4 (second order: induced), 4.01 after t = 5 at the other shells (first order: leakage of the scalar part into the TT projection); share 1.25e-9 at the end at both amplitudes (C, a4). Mesh: TT share equal on 64^3 and 32^3 while the second-order part dominates (2.94e-12 / 2.99e-12 at t = 1.25), 20-30 times lower on 64^3 once the leakage dominates on 32^3 (4.6e-12 / 1.5e-10 at t = 2.8); per shell at t = 3 the 64^3/32^3 ratio is 0.98-1.02 for |n|^2 <= 8 and on the axis and diagonal shells (no stencil-direction mismatch there), 0.001-0.7 elsewhere: the induced part converges, the leakage is the stencil direction mismatch (E, a7) |
| (3c) noise_kick_tensor = false | **held** | t = 0 dump byte-identical to P1's; mesh against my no-kick lattice reference within 1.5e-6 (C, a4) |
| (3c) nghost 2 and 3 | **held** | e against references built from their own stencils 5.5e-5 and 5.4e-5 (continuum 8.1e-3, 1.3e-3) (C, a4) |
| (3c) noise_background_eq = evolved | **held** (tensor sector) | e = 3.4e-5 against my lattice reference (C, a4); scalar sector of that run not compared |

## Proposed dated amendments of TESTS.md (2026-12-01, helper tensor/check; the earlier wording stays in force until the lead accepts them)

Each amendment keeps the earlier criterion as written above it and adds a wording that separates the property tested
from rounding and from parts that do not depend on the tensor sector. Measured on my runs (a6 evaluates A2-A4):

- **A1 (T1(a), gt).** Earlier: "max over cells of the difference below 1e-12 of the rms of the field ... for all six
  components". Amendment: for the diagonal of gt, |gt_ii(code) - gt_ii(reference)| <= 4 ulp(1) = 8.9e-16 absolute; the
  off-diagonal components, At_ij and T^h_ij keep 1e-12 of their rms. Reason: gt_ii = 1 + h_ii carries the rounding of 1
  (2.2e-16), which is 1e-10 of rms(h) = 2.5e-6. Measured 4.4e-16.
- **A2 (T3(i), T4 divergence).** Earlier: "rms of O[M_i] below 1e-12 of rms(qh At)" and "first-order (odd) part of
  the centred divergence ... <= 1e-12 of rms(qh At)". Amendment: at every dump, rms O[M](s = 1) <= 2 rms O[M](s = 1e-3)
  and the same for the centred divergence of the odd At after t = 0 (at t = 0 <= 1e-12 of rms(qh At)), i.e. no part
  proportional to s above the amplitude-independent rounding floor. Reason: M is built from quantities that carry
  the O(1) background (gt ~ 1, K ~ -3, gamma ~ a^2), whose rounding (1e-15 to 2e-14 absolute) exceeds 1e-12 of the
  decaying tensor At. Measured: factor 1.76 (M), 1.05 (divergence after t = 0); 9.6e-13 at t = 0.
- **A3 (T3(iii)).** Earlier: "O[H] equals the diagnostic stencil residual ... within 1e-3 of rms(O[H]) at every dump".
  Amendment: rms(O[H] - R_lin) <= 1e-3 rms O[H] + 2 F_H at every dump, F_H = rms(O[H] - R_lin) of the s = 1e-3 pair.
  Reason as A2 (second differences of gamma_ij ~ 1 and of a^2, and 2K^2/3 - 16 pi rho ~ 6). Measured: holds at all 35
  dumps.
- **A4 (T3(ii), (iv)).** Earlier: "rms E[M](1/2)/rms E[M](1) between 0.24 and 0.26 at every dump after the first
  crossing"; "E[H] halves to a quarter (0.24 to 0.26)". Amendment: E computed after subtracting the s = 0 run (the
  homogeneous evolution's own violation is even in s), judged at the dumps where rms E(1/2) exceeds 10 times rms E of
  the s = 1e-3 pair. Measured: E[H] 0.2483-0.2554 at 16 of 16 such dumps; E[M] 0.2481-0.2509 at 20 of 21, and 0.2797 at
  t = 5.25 where E[M](1/2) is 10.6 floors (the floor of one pair scatters by a factor 2 between dumps). With a
  threshold of 20 floors E[M] holds at every applicable dump [JUDGEMENT; the threshold is chosen after the measurement,
  say so if adopted].
- **A5 (T3(v)).** Earlier: control "at least 1e-6 of rms(qh At)". Amendment: at every dump after t = 0. Reason: the
  slice is dominated by the low shells, where stencil and continuum vectors nearly agree (2.1e-8 at t = 0).
- **A6 (T5(b) even part).** Earlier: "(R_B + R_C)/2 - R_A at most 1e-8 of rms(R_A)" (based on "h^2 ~ 1e-10").
  Amendment: at most 1e-6 of rms(R_A), with the even part checked to scale as s^2 by a pair at half amplitude (not run
  here). Reason: second order relative to R is h^2/R ~ (6.8e-6)^2/(2e-4) ~ 2e-7 [JUDGEMENT on the magnitudes];
  measured 5.8e-8.
- **A7 (T9(c)).** Earlier: "record means <|H|/[H]> and <|M|/[M]> within a factor 1.5 of USF256 at every record after
  N = 0.5". Amendment: <|M|/[M]> within a factor 3; for H, per dump rms(H_T - H_S - R_lin(gt_T - gt_S)) <= 1e-2
  rms(H_T - H_S) wherever rms(H_T - H_S) exceeds 10 times the scalar-only floor, i.e. the H record is judged after
  removing the diagnostic's first-order stencil term (Z4c's own Ricci has no such term). Measured on 32^3: M 2.06;
  H residual 5.4e-4 and 2.0e-3 at the dumps of the large ratio (the end dump is at the floor).

Core's three reports, judged from my runs: (1) T9(c) factor 1.5: fails as written in my runs too (7.85 and 2.06 on
32^3), cause verified (H: diagnostic stencil residual; M: second-order tensor terms while the modes enter);
(2) thresholds 1e-12 of T3 and T4: fail as written, cause verified as an amplitude-independent rounding floor (s = 1,
1/2, 1e-3 pairs); (3) T2(a) at 1e-4 only against the lattice reference: TESTS.md's T2(a) is written against the
lattice reference and holds (5.9e-5); against the continuum the distance is 3.2e-4, which is what T2(c) predicts.
No amendment of T2 is needed.

## Blocking for release core-v0.11

**Blocking for release core-v0.11: none** (processor build, 32^3 and 64^3). Every failure as written has a cause that
is not a defect of the implementation (rounding floors that do not depend on the tensor amplitude, the homogeneous
evolution's own violation, the diagnostic's stencil residual, second-order magnitudes). Not judged by this check: the
card build (core's q0136 and my q0137 are queued; until q0136 is judged the card executable is untested for this
option), T8 and T9(a, d) at 128^3/256^3.

## Requests

- **lead of E-stoch-inf**: accept or reject amendments A1-A7 as dated amendments of `tensor/spec/TESTS.md` (the spec
  package's file; this helper does not edit it); copy the verdict column into `stage/G2T/CRITERIA.md` (State) or
  point it at `stage/G2T/CHECK_VERDICTS.md`; post `outbox_draft/to-core-orch__tensor-check.md`; after q0137 runs, read
  T8/T9 with `tcheck.py` (`lin` for the per-mode tensor amplitudes, `t9` for the twin) and the R6 values of
  `tensor/spec/fig/predictions.json` (predictions JOURNAL entry 5); a fresh verifier should rerun at least T1, T3 and
  T10 from the dumps (CRITERIA.md's last paragraph).
- **core**: (i) the record's W column (and the W of the slice) is computed as (1 + tanh x)/2 and loses up to 2.2e-8
  relative where W ~ 1e-9; harmless here (the source uses W' and W''), but 1/(1 + e^{-2x}) costs nothing
  [JUDGEMENT; not a release blocker]. (ii) The interface text's "odd part of M_i at most 1.5e-8 of rms(At)/dx" reads
  as a property of the evolution; on my runs it reaches 1e-4 at t = 8.5 and is an amplitude-independent rounding
  floor; suggest stating it as a floor (absolute 1e-15 to 2e-14) rather than as a relative number.
- **orch**: none.
