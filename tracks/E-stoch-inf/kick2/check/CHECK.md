# CHECK: second-agent check of core's second-order residual of the kicks and of `noise_kick_consistent`

Helper kick2/check of E-stoch-inf, batch 59, 2026-12-02. Decision 0069 item 2(b). I produced none of core's
work. Checked: `origin/core/kick-order2` (interface text `tracks/core/interfaces/kick_second_order.md` at
6ece71352, sections 2-8 and 11), the published executable `scratch/core/exe/core_kick-order2/athena_cpu`
(sha256 ce42dee0...), against the release `scratch/core/exe/core_nrpic_v12/athena_cpu` (36c641be...).
Own derivation `DERIVATION.md` (commit 3eb43ab1e, before core's text was read), own code `scripts/`
(nothing of `python/nrpic/` imported; `sf_kick2.py` not read), predictions in `JOURNAL.md` before every run.
All runs on processors, 0 card-hours.

## Verdicts per claim

| # | core's claim (locator) | my result (run) | verdict |
|---|---|---|---|
| 1 | Diagnostic M_a in the code's variables (sec. 1, (1.1)) | same, reduced independently to conformal form (DERIVATION (0.1)) | reproduced |
| 2 | Second-order residual of a flat-TT kick on gt = delta + H: J_a = Q_a[H, s], continuum Q = -H_cd d_d s_ac - (1/2) s_bc d_a H_bc + (1/3) d_a(H_bc s_bc) (sec. 2-3, (2.2), (3.2)) | identical term by term (DERIVATION (2.3) with kap = s) | reproduced |
| 3 | J_H = -2 a_ij s_ij; general J (3.3) incl. -(3/2) s chi-term, matter term 8 pi sPi d_a phi1, (4/3) K sK - 16 pi Pi sPi | identical term by term (DERIVATION (2.1), (2.2)); core's -(2/3) d_a sK(2) is zero in the code (kick factors are background quantities) | reproduced |
| 4 | Constraint subsystem (4.1) of this Z4c (alpha = 1, beta = 0, k1 = 0) | identical term by term, derived from z4c_calcrhs.cpp by the exact identity d_t K_ij = ADM + alpha Sig_ij (DERIVATION 3) | reproduced (damping terms k1, k2 not derived: cannot check) |
| 5 | Slice residual M(t=0) = Q[H(0), a(0)]: correlation 0.99999998, difference 2.1e-4 (P1, core-20261202-055055-1fc89ba) | correlation 1.000000, rms ratio 1.0000, difference 2e-4 (E-20261202-091207-0a2afdd) | reproduced |
| 6 | Prediction of M of U32TO at 10 dumps to t = 5.01 from mode file, keys, deck: correlation 0.98915-0.99999, ratio 0.9678-1.0456 (P2) | correlation 0.98914-1.00000, ratio 0.968-1.046, box means to 3-4 digits (same run) | reproduced (to the fourth digit) |
| 7 | Control without kick source fails: ratio 0.070 at 0.54, < 0.01 from 1.03 (P2b) | 0.070, 0.0082, <= 0.006 | reproduced |
| 8 | Control without couplings fails only from t = 2.50 (P2c) | 1.02-1.03 to 2.01, 0.87 ... 0.05 from 2.50 (my own prediction of an earlier failure was wrong, journal entry 2) | reproduced |
| 9 | Scalar kick: even M of a pair, correlation 0.99999, ratio 0.9995-1.0005 to t = 1.18 (P5', core-20261202-062047-27c0b2b); control 0.66 at 0.29, 0.057 at 0.98 | correlation >= 0.99999, ratio 0.9989-1.0002 at 24 dumps; control 0.66 (0.29), 0.057 (0.98) (E-20261202-093448-843b0a0) | reproduced |
| 10 | Option absent: bytes of the release (core: of v11, 75/75 and 42/42) | 26 of 26 output files of the tensor-only deck identical to release v12 athena_cpu, restart files included (E-20261202-091559-2fd48c7, -093449-093d5ad) | reproduced (against v12) |
| 11 | Kick part of M at k != 0 falls to 0.1-2 % for t <= 1.5, 6-15 % from t = 2 (Q1/parts) | 0.38, 0.14, 0.90 % at 0.54, 1.03, 1.52; 6.5 % at 2.01 | reproduced |
| 12 | Box mean of M unchanged (sec. 8.1) | equal to 8e-6 relative; it cannot be reached by any divergence (DERIVATION 3, k = 0) | reproduced |
| 13 | First order unchanged: odd TT of gt within 8e-11 (Q2); phi within 1.2e-10 | odd TT 0.9-1.0e-10 relative; odd phi 0.7-1.2e-10; shell power of odd phi over open shells within 1.8e-10, total power within 1.4e-11 (a first reading over all shells, 5.9e-4, was dominated by shells whose window is closed) | reproduced with another number (same order) |
| 14 | Second-order TT field unchanged within 1e-4 (rounding) (Q3) | even TT of the pairs 2.6-5.5e-4 relative; TT part of gt(on) - gt(off) 3.7-7.8e-4 of the even TT part, while the full difference is 1e4 times its TT part | reproduced with another number (rounding level of gt ~ 1 against an even TT part ~ 3e-13 is ~3e-4) |
| 15 | Even K of a tensor-only run: factor 13 at t = 0.54, 6.8-8.5 at 1.03-2.01 (Q4) | 13.1, 8.0, 8.5, 6.8 | reproduced |
| 16 | Scalar pair: second-order phi moves by 4 to 46 %, K by 1.5-6.7, chi by 3-13 (Q6) | 4.1 % (0.10), 12 % (0.49), 46.5 % (0.88), 26 % (0.98), 8.9 % (1.18); K 1.5-6.7; chi 3.3-12.7 | reproduced (same numbers) |
| 17 | Scalar pair with the option: even M (no mean) = slice residual propagated, ratio 0.998-1.000 (Q5) | correlation 0.9981-1.0000, ratio 0.998-1.0001 (E-20261202-094052-15d9bf8) | reproduced |
| 18 | NOT TESTED by core: several MeshBlocks | 8 MeshBlocks of 16^3: every dumped field identical in value to one MeshBlock | new: holds |
| 19 | NOT TESTED by core: restart with the option | restart from t = 0 (12/12 files) and from t = 1.03 (6/6) byte-identical (E-20261202-094050-a1ba8ae) | new: holds |
| 20 | NOT TESTED by core: noise_tensor_mode_eq = lattice | kick part with/without 0.38, 0.14, 0.91, 6.5 % (as shells) | new: holds |
| 21 | NOT TESTED by core: 64^3 | tensor-only even-K ratio 13.2 (t = 0.52), 8.5 (1.01) against 13.1, 8.0 at 32^3; scalar pair even phi change 12.1 % (0.49), 26.4 % (0.98), even K 3.56, 1.62, even chi 12.7, 4.39: the 32^3 values to three digits (E-20261202-094829-c91e484, analysis E-20261202-104436-9222dcc) | new: holds, mesh-independent |
| 22 | Central claim (0069 item 2): second-order scalar quantities differ by order one, TT does not; the constraints do not narrow the family | rows 14-16 and part 5 | reproduced; argument below |

## Part 5: the central claim of decision 0069 item 2

**Measured (own sign-pair analysis, `scripts/kopt.py`, runs E-20261202-091559-2fd48c7 and
E-20261202-093449-093d5ad; 64^3: see the last paragraph).**
- Tensor-only member (K, chi have no first-order part): rms(K - <K>) with the option / without = 13.1, 8.0,
  8.5, 6.8 at t = 0.54, 1.03, 1.52, 2.01; chi/<chi> - 1: 4.3e-13 against 4.4e-14 at 0.54 (factor 10). The TT
  part of gt moves by 3.7e-4 to 7.8e-4 of its even (second-order) part, i.e. not beyond rounding, while gt itself
  moves by 1e4 times that in its longitudinal part.
- Scalar pair (even part = second order): phi changes by 4.1 % (t = 0.10), 12 % (0.49), 46.5 % (0.88),
  26 % (0.98), 8.9 % (1.18); K by factors 1.5 to 6.7; chi by 3.3 to 12.7. First order (odd parts) within 1.2e-10.
So "order one" holds as stated, and it is not a defect of either run: it is the size of the second-order
increment the completion adds compared with what the evolution of first-order kicks alone produces.

**The argument "the constraints do not narrow the family" [DERIVED, DERIVATION.md section 4].** At second
order a kick that keeps the constraints must add increments that satisfy four linear equations with the
background operators: (4/3) K_b cK - 16 pi Pi_b cPi = -J_H and d_j cA_ij - (2/3) d_i cK = -J_i (a second-order
cPi does not enter M because d_i phi_b = 0; a second-order cA does not enter H because A_b = 0). With momenta
only (cK, cPi, cA: 7 functions): the transverse part of J_i fixes the vector part of cA; the longitudinal part
and J_H are two equations for three scalars (cK, cPi and the scalar part E of cA); the two TT functions of cA
enter neither. Free: one scalar function and two TT functions, plus everything the metric could carry if a
kick were allowed to move chi, gt or phi. Core's member is cPi = 0, TT = 0; at least two other members are as
natural: (a) the Hamiltonian part into Pi (cK = 0); (b) a local time shift dt, (cK, cPi) = (dK_b/dt, dPi_b/dt) dt
with dt fixed by J_H (the separate-universe reading of a change of energy). Members (a), (b) and core's differ in
the second-order K by an amount of the size of cK itself, i.e. by the factor 13 measured above in the
tensor-only case (my estimate from the structure; members (a), (b) were not run) [JUDGEMENT]. The box mean of
J_i belongs to no member (a divergence has no mean on the torus) [DERIVED]. So the claim holds as an argument:
the constraints fix 4 of 7 functions and leave second-order scalar quantities free at the order of the effect.

**Does a physical condition single out a member?**
- "The kick is the coarse-graining of a solution of the full equations." Let g solve the full equations and
  g_W = W * g its windowed field. Then d_t g_W = W * F(g) + (dW/dt) * g, while the stochastic equations use
  F(g_W) + noise. At second order W * F(g) - F(W * g) = [W*, F](g) is not zero: F is quadratic and the window
  does not commute with products of a mode inside the window's transition and a long mode. For the constraints
  C (also quadratic), C(W * g) = W * C(g) - [W*, C](g) = -[W*, C](g) != 0. The coarse-graining of an exact solution
  therefore violates the constraints at second order by a commutator that lives exactly at the scales where the
  kick acts; it does not single out a member of the constraint-preserving family, it lies outside it [DERIVED,
  in outline; not evaluated numerically]. A rule that does pick a member would have to define the coarse field
  so that it commutes with the constraint operator (for example: window the free data, then solve the
  constraints), and neither paper does: P1 line 392 ("satisfies the constraints at first order in perturbation
  theory by construction"), line 394 (the "linearized noise" approximation), P0 line 682 ("here up to
  O(S_R^2)") [VERIFIED at the lines].
- Separate universe / gradient expansion. At leading order in gradients the momentum constraint is satisfied
  identically and the Hamiltonian constraint is the local Friedmann equation; if the noise is a change of the
  field's energy, the local expansion should follow it, which favours putting the Hamiltonian part into K
  (core's choice) or into a time shift (member (b)) rather than into Pi alone [JUDGEMENT]. It says nothing about
  the longitudinal split (E against cK) or the TT part, which are of higher order in gradients, and the kick acts
  at k ~ sigma a H = aH where the gradient expansion does not apply [JUDGEMENT].
- Conclusion [JUDGEMENT]: no condition available in the two papers selects a member. The dependence of
  second-order scalar statistics on the completion is a systematic of the formalism at second order; it can be
  bounded by running two or more members (core's option and the first-order kick, as ruled in 0069 item 2(c);
  members (a) or (b) would widen the bracket), not removed by a code change.

**64^3** (run E-20261202-094829-c91e484, same 1054 modes, analysis E-20261202-104436-9222dcc). The tensor-only
ratio of rms(K - <K>) with/without the option is 13.2 at t = 0.52 and 8.5 at 1.01 (32^3: 13.1 at 0.54, 8.0 at
1.03); the scalar pair's second-order phi changes by 12.1 % (t = 0.49) and 26.4 % (0.98), K by factors 3.56 and
1.62, chi by 12.7 and 4.39, which are the 32^3 numbers to three digits. "Order one" is a property of the
completion, not of the mesh: the fields involved are band-limited (|n| <= 8, products to 16) and resolved at
32^3 to the third digit.

**A scale for what it does to non-Gaussianity [scouting; not the delta N reading].** On the slice, with
zeta ~ -(1/2) delta ln chi, the rms of the second-order (even) part over the square of the rms of the
first-order (odd) part is 1.35 without and 3.22 with the option at t = 0.49, 2.99 and 13.1 at 0.98, 7.1 and 21.9
at 1.18 (scalar pair, 32^3; the same at 64^3). A local f_NL-like quantity of the box therefore moves by a factor
2 to 4 between the two members at these early times. Whether this survives to the end-of-run delta N statistics
is what the paired set of decision 0069 item 2(c) measures; decision 0069 already rules that such statistics
carry the dependence on the completion.


## Blocking

Blocking for a paired set with the option on and off: none.

Conditions that go with it (not blocking): the option must be used where core's stops allow it (one rank, one
pack, uniform periodic mesh, nfields = 1, noise_level 0 or 1, cell numbers with factors 2, 3, 5, 7); the box mean
of M and the slice's own residual stay in both members and must not be read as a failure of the option; the
card build has run in no test (core's card check, decision 0069 item 2(f), is still owed before card members).

## Wording I would let a note use

"The stochastic sources of both papers are constructed at first order in the perturbations (P1, line 392; P0,
line 682). In our runs the first-order kick leaves a residual in the momentum and Hamiltonian constraints at
second order in the amplitude, which we predict cell by cell from the mode functions and the random numbers
alone. Making the kick consistent at second order is possible but not unique: the four constraints fix four of
the seven functions a kick of the momenta can carry, leaving one scalar and two tensor functions free, and the
coarse-graining of an exact solution does not single one out because the window does not commute with the
constraint operators at second order. The member we implement leaves the first-order fields and the
second-order tensor field unchanged to rounding but changes second-order scalar quantities at order one (the
second-order part of K by a factor 7 to 13, the second-order field perturbation by 4 to 47 per cent on 32^3
cells, the same to three digits on 64^3 cells). Every statistic of the curvature perturbation beyond first order that we quote is
therefore given for the first-order kick (the papers' formalism) and for the consistent member, and the
difference is stated as a systematic of the formalism at second order, not as an error of either run."

## Requests

- To the lead of Track E: nothing blocks the paired set of decision 0069 item 2(c). If the bracket on
  second-order statistics is to be more than two members, ask core for a variant of the option that puts the
  Hamiltonian part into Pi or into a local time shift (members (a), (b) of part 5); with the two runs that exist
  the bracket is a lower bound on the systematic. Use the wording above or narrower.
- To core: (1) section 8.1 of the interface text may add that the coarse-graining of an exact solution is not a
  member of the family (commutator of the window with the constraint operators) and that a time-shift member
  exists; (2) the "NOT TESTED" list of the READY file can now cite this check for several MeshBlocks (identical
  values), restart (byte-identical from t = 0 and from t = 1.03), the lattice mode equation (same reduction) and
  64^3 (the 32^3 numbers to three digits); (3) nothing else.
- To the orchestrator: none.

## Not done (and why)

- The damping terms k1, k2 of (4.1) and the damped run K1P (core sec. 6): not derived or rerun (out of scope for
  the decks of Track E, which have k1 = k2 = 0).
- The scalar-kick predictor uses the members' own dumped first-order state and noise fields (as core's P5' does),
  not a synthesis from the mode file; the tensor predictor is synthesised from mode file, keys and deck alone.
- Members (a) and (b) of part 5 were not run (no executable carries them); their difference from core's member is
  an estimate from the structure.
- The section 9 gauge formula and the card build: not mine (knowledge base, core).
- The effect of the option on delta N statistics: not measured (the lead's paired set); the slice-level ratio
  of second-order to squared first-order ln chi in kopt.json is a scale, not the delta N reading.
