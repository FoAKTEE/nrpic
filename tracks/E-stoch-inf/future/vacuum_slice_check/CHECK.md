# Independent check of `<problem> slice_constraints = solved` (branch core/vacuum-slice)

**Release: nothing in the code blocks it** (every claim I tested about what the option does
holds, on our own pairs and on my own runs of the published executable, read with my own
constraint evaluation). **The interface text must be corrected before it ships as the
option's documentation**: section 3's displacement rule for delta K has the wrong sign of the
k^2/a^2 term, so the "pole of the uniform-K slicing" does not exist and the sign of the shear
term is fixed, not open (a text correction, no code and no rerun; nothing in the code uses
the rule).

Helper of Track E, batch 78 (decision 0090 items 1, 3, 6). Predictions: `JOURNAL.md`
entry 1 (commit bfc40c9db, before any number). Outcomes: entries 2 and 3, written before I
read core's tests (sections 7 to 13 of `vacuum_slice.md`, `JOURNAL-vacuum-slice.md`).
Comparison with core: entry 4 and the tables below. What I saw of core's numbers before
predicting: core's post, sections 1 to 6 and decision 0090 (entry 1 says so).

Tools (all mine, in `scripts/`): `adm_eval.py` (H and M_i from the textbook ADM equations in
the code's variables, order-6 stencils of `athenak/src/utils/finite_diff.hpp` or spectral;
own NRSFDMP2 reader; own cubic Hermite of the table potential), tested against two slices
with closed-form constraints (run E-20261206-144217-188279d, `fig/fig_closed_form.png`:
order 6, factors 44 to 62 per doubling; spectral at rounding). Not used: core's diagnostic
for any evaluation (its dumped H, M_i were only compared with mine), `sf_vacuum`,
`sf_kick2.adm_constraints`, core's scripts. Used from `python/nrpic`: `mode_set` and
`mode_alpha` (the draws of the realisation, the twin of the code's generator) in
`predict_k0.py` only.

## Check 1: the cause of the first-order violation of M (our pairs)

Runs E-20261206-144359-9b7380d, E-20261206-145019-e5f47db (strict count),
`fig/fig_check1_cause.png`. Pairs E-20261202-192634-7ccfca8 (amplitude 1) and
E-20261202-194934-2e3d68e (1/2), five dumps each; my own M_i from the dumps (the original
decks did not dump M).

| Statement (core's post) | Mine | Core's (own members core-20261205-161446-db7e198) | Difference |
|---|---|---|---|
| odd part of M rounding at t = 0 | 2.4e-11 (amp 1), 4.8e-11 (1/2) of the odd matter term | 2.0e-11, 4.1e-11 | same order; different normalisation of the term |
| odd part > 0.98 of M^2 at t = 1.78 | 0.99969 (1), 0.99992 (1/2) at t = 1.80 | 0.989 to 0.9997 over 0.43 to 2.81 | none |
| odd scales by 2 | 2.00000 at t = 1.80 | 2.0000 | none |
| even scales by 4 at every dump | 4.00000, 4.00000, 4.003, 4.020, 4.022 | 4.0000 at t* | small growth late (third-order cross terms in the even part); fine |
| > 99 per cent of odd power at \|n\| > 8 | 0.99592 (n^2 > 64) at t = 1.80 | 0.9955 to 0.9967 | none |
| band-limited reading | r(n) = sqrt(P[M_odd]/P[matter odd]) <= 9.3e-3 for \|n\| <= 6, >= 0.21 for \|n\| >= 12, rising monotonically from 1e-5 at \|n\| = 1 | (core used a fixed-band ladder) | the violation lives in the high shells only: supported |
| fixed band \|n\| <= 6: max <\|M\|/[M]> 0.170, 8.12e-3, 1.88e-4 | 0.1703, 8.120e-3, 1.882e-4 (factors 20.98, 43.14), read from the code's records of core's ladder (E-20261206-145159-34a6c28, `fig/fig_ladder_read.png`) | the same | none (a reading of core's runs, not a rerun) |

Found beyond the claim: after ultra slow roll the odd part is no longer first order. Between
the amplitudes it scales by 7.69 at t = 3.57 and 6.78 at t = 7.13 (8 = third order), by 2.04
at t = 5.38; there the even (second-order) part carries 99.3 per cent of M^2 (t = 3.57).
"Doubles exactly with the amplitude" holds through ultra slow roll (core: to t = 2.81; mine:
t = 1.80), not after it.

Verdict: core's cause is supported by our own pairs: the first-order M of the F6 form is
absent at t*, made by the evolution in the shells above half the Nyquist wave number, and a
band-limited reading shows it only in the high shells.

## Check 2: the solve, from dumps of my own runs, with my evaluation

Runs E-20261206-144314-d1e7135 (eight one-cycle runs of `core_vacuum-slice/athena_cpu`,
core's copy of our F6 deck, 32 and 64 cells, none/solved x pair/independent) and
E-20261206-144642-909676b (reading), `fig/fig_check2_solve.png`.

| Quantity | Mine | Core's | Difference |
|---|---|---|---|
| rms H, today's slice -> solved, 32 cells (terms 12) | 2.116e-6 -> 1.36e-13 (pair); 1.997e-6 -> 1.34e-13 (indep.) | 2.12e-6 -> 1.2e-13 | rounding level differs by 10 per cent (different summation order) |
| the same, 64 cells | 3.376e-5 -> 5.43e-13; 3.160e-5 -> 5.43e-13 | 3.38e-5 -> 4.9e-13 | idem |
| my H, M against the code's dumped ones | <= 3.4e-13 (32), 1.4e-12 (64); M <= 2.3e-14 | clone vs code 3.4e-13, 5.7e-15 | none: the code's diagnostic is the textbook constraint with these stencils |
| M after the solve | box mean + seven Nyquist corners + <= 5e-15 | "constant up to rounding plus seven Nyquist corners" | none |
| box mean of M_x, one draw, 32 | -3.708471e-7 (= 8 pi <Pi D_x phi> to 6.5e-8 relative) | -3.708e-7 | none |
| what stays of rms M: one draw / two draws | 0.406, 0.411 / 0.0109, 0.0044 (32, 64) | the same | none |
| of which the box mean, two draws | 0.0051 (32), 0.0020 (64) | not separated | NEW: with two draws the corners dominate the remainder |
| phi, Pi, gt_ij off vs solved | bit-identical (all 8 members) | bit-identical | none |
| K_s - K_o | one constant, spread 0.0 | one constant | none |
| <chi> | 1 before and after | kept at 1 | none |

Not predicted, recorded: with spectral derivatives the solved slice has rms H 7.4e-6 (32)
and 2.8e-5 (64), as today's (7.7e-6, 4.5e-5): the first-order slice is built with the
stencil symbol (slice_k2 = stencil), so "H at rounding" is a statement about the code's
discrete constraint (the one the evolution propagates), not about the continuum one.

## Check 3: the three statements no run of core's tests

**(a) Slicing family (section 3).** Own derivation (journal D2): displacing the slice by T
(core's sign convention) gives delta K -> delta K - (3 eps1 H^2 + k^2/a^2) T and
At_ij -> At_ij - (k_i k_j - delta_ij k^2/3) T/a^2; core prints delta K -> delta K -
(3 eps1 H^2 - k^2/a^2) T and leaves the shear sign open. Test (run E-20261206-145001-17d475d,
`fig/fig_check3a_slicing.png`): a linear zero-shear slice of the F6 background displaced with
each sign, my evaluator: my rule keeps H at the undisplaced level (max|H|/(4Hk^2 tau) = 7.1e-5
to 1.4e-4, the second-order remainder); core's gives 1.99 to 2.00 (= 8 H k^2 tau, as
predicted). Both keep M (the momentum constraint alone cannot fix the sign; K_ij = -nabla_i
n_j ties shear and trace). Consequences: the uniform-K slicing has the positive denominator
3 eps1 H^2 + k^2/a^2 and no pole (core's pole at k = sqrt(3 eps1) a H = 0.135 does not exist;
it would lie below the lowest box mode, 1.61, anyway). R_c = Psi + H delta phi/Pi_b is
unchanged by T to 7e-21: the choice of slicing changes no first-order invariant, so core's
choice (zero shear) is free at first order. Core's size of what another slicing changes at
second order, eps1 a H/k: measured |Psi|/|A - Psi| 3.2e-3 at the lowest shell (estimate
3.8e-3) and 3.6e-4 at the window (3.1e-4): supported to a factor 1.2. Not checked: the
second-order freedom of section 5 (second-order K, 0.64 and 0.56 per cent).

**(b) Net momentum (section 6).** Own derivation (journal D3): integrating M_a over the torus
with the background translations, <sqrt(g) M_a> = -8 pi <sqrt(g) S_a> - (1/2)<sqrt(g) pi^bc
D_a g_bc>, and no second-order datum enters the right side, so no metric of the torus
absorbs the box mean; it is a condition on the first-order data (the net momentum of the
realisation). On the dumps: the identity holds to 2.5e-11 of its geometric part in all eight
members (far below third order: exact on the mesh); the geometric part is 1.1e-4 (32) and
2.7e-5 (64) of the momentum part; the box mean does not change under the solve (6.5e-8
relative). Core's number (-3.708e-7 = 8 pi <Pi D_x phi>, one draw, 32 cells): reproduced.

**(c) The shift of K_0 (section 6).** Predicted from the mode file and deck alone (journal
D4; runs E-20261206-144520-d919d9c and, after a symbol fix, E-20261206-144941-06deacb,
`fig/fig_predict_k0.png`): dK_0 = -(3/(4K_0))<H_slice>, dominated by -16 pi <E_2> (54 per
cent kinetic, 46 per cent gradient energy of the populated modes; curvature and K^2 terms
1e-4 of it).

| | mode file, expectation | mode file, pair draws | measured (my runs) | core's |
|---|---|---|---|---|
| 32 cells, one draw | -3.8079e-7 | -3.765922e-7 | -3.765922e-7 (2.7e-9 relative) | -3.766e-7 (-3.77e-7) |
| 32 cells, two draws | -3.8079e-7 | - | -3.8051e-7 (0.07 per cent from expectation) | -3.805e-7 |
| 64 cells, one draw | -6.0069e-6 | -6.012510e-6 | -6.012504e-6 (9.7e-7: the dropped dK_0^2 term) | -6.0125e-6 (-6.01e-6) |
| 64 cells, two draws | -6.0069e-6 | - | -6.0161e-6 | not quoted |
| ratio 64/32 | 15.77 | 15.97 | 15.966 | 15.97 |

My number does not differ from core's: core's shift is the zero-point energy of the populated
modes. The ratio is 15.8 to 16.0, not exactly 2^4: the window doubles with the mesh, so the
cut-off scales by 2 and the energy by about 2^4 [the k^4 law beyond 64 cells and the 512-cell
extrapolation of section 6 and 13 are NOT checked here].

## Statements of the interface text my artefacts do not support

1. Section 3: "delta K -> delta K - (3 eps1 H^2 - k^2/a^2) T": REFUTED (sign of k^2/a^2; run
   E-20261206-145001-17d475d). "At_ij -> At_ij +- (...)" / "the sign of the shear term is not
   fixed there": the sign is fixed, -(k_i k_j - delta_ij k^2/3) T/a^2 in core's T.
   "T_k = delta K_k/(3 eps1 H^2 - k^2/a^2) (uniform K; it has a pole at k = sqrt(3 eps1) a
   H)": no pole; the denominator is 3 eps1 H^2 + k^2/a^2. Section 9 "The displacement rules
   of section 3 were derived on paper and tested by no run": now tested, delta K refuted,
   delta phi, delta Pi, Psi held.
2. Section 1 item 1 and decision 0090 item 1 ("during the run it carries 0.989 to 0.9997 of
   M^2, doubles exactly with the amplitude"): true through ultra slow roll only; after it the
   odd part of our pairs is third-order dominated (factor 7.69 at t = 3.57, 6.78 at t = 7.13).
   A qualification, not a refutation of the cause.
3. Section 12 item 2 / decision 0090 item 4, read as "with two draws the net momentum leaves
   1.1 and 0.44 per cent": the remainder with two draws is mostly the seven Nyquist corners;
   the box mean (net momentum) is 0.51 and 0.20 per cent of today's rms M. The numbers
   themselves are right ("what stays", section 6).
4. Not tested by me (neither supported nor refuted): section 5's second-order freedom and its
   sizes (0.64, 0.56 per cent); the Hamiltonian-only control (3.0e-13); T3's order 5.99 of
   the solution; T4 (evolution to t = 3.2 with and without the option, the resolved pair at
   amplitude 10); T5, T6, T7 (regression, restart, card); section 13 (lockstep against the
   shift) and every extrapolation to 512 cells; section 6's "what a lattice code does"
   (labelled BACKGROUND by core; the knowledge base read it in batch 78); several ranks,
   several fields, the tensor example, the set-up of arXiv:2412.19731.
