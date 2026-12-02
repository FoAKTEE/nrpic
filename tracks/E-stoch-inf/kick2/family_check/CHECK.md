# CHECK: the selection argument for the family of consistent kicks (second agent)

Second agent of Track E, batch 65, 2026-12-02; decision 0075 item 1(b). Checked: section 8.8 of
`origin/core/kick-family:tracks/core/interfaces/kick_second_order.md` (lines 554-750: equations 8.2 to 8.5, answers
(i) to (iv), the delta-N table, the leading-order calculation) against the papers at their locators, an own
derivation (`DERIVATION.md`, committed as cf95490a8 BEFORE section 8.8 was opened; journal entry 0 says what was
read before, including the one-line member formulas of the READY file), and processor runs of my own. Labels:
[VERIFIED] read at the locator, derived here step by step, or measured in the run named; [JUDGEMENT]; [TO VERIFY].
P0 = arXiv:2401.08530 (`Stochastic_Inflation.tex`), P1 = arXiv:2512.14649 (`PRD_v2.tex`), read with
`scripts/read_lines.py` and `scripts/grep_src.py` under `python3 -I`.

Runs of this package (processors, 0 card-hours; manifests under `tracks/E-stoch-inf/runs/`):
E-20261202-163121-0369441 (seed 2 of flow and time, 4 members), E-20261202-164143-d7bf136 (test (h): homogeneous
initial slice, 10 members; (d): dense-dump pair), E-20261202-170230-822b879 (level-2 ablation pair; a first attempt,
E-20261202-170151-9b435a1, failed at start-up and is on record), E-20261202-171218-f498ab7 (final reading, terms,
figures; a first reading without level 2, E-20261202-170244-db7c776, gave the same numbers). Read, not rerun: Track E's E-20261202-124925-ab2a243 (absent and k, seeds 0-7), core's
core-20261202-145049-17903c3 and -145428-82d4173 (pi, flow, time), core's reading -154003-54cead8 and model
-145333-086be0e (their JSON only).

## 0. Answers in one screen

- The algebra of 8.8 holds: (8.2) to (8.5), the member table and the identities flow = k + lambda (pi - k),
  lambda = d/(d+3), agree with my derivation term by term (`DERIVATION.md`, committed before 8.8 was read).
- "The long-wavelength system selects the member up to the slicing" HOLDS WITH A CHANGE. It selects f once THREE
  choices are made, and the papers state each only at first order: the slicing of simultaneity, the variable that
  carries the noise, and whether the noise coefficients are the background's or the cell's. Core's argument fixes the
  last two silently (carrier Pi = dphi/dtau as in P0; background coefficients). P1 prints another carrier (pi =
  dphi/dN, P1:106-107) and its runs use local coefficients ("stochastic backreaction is switched on", P1:520; level 2,
  P1:487, 783-790). Measured on the same 32^3 deck: level 2 moves a_zeta by +4.43e-3 of itself, 12 times the {k, time}
  separation (3.67e-4) [run E-20261202-170230-822b879]; the carrier dphi/dN would move it by roughly 0.4 to 2 times
  that separation [JUDGEMENT, from the sizes of its kick, not run].
- "pi and flow correspond to no slicing" HOLDS: a slicing member always contains dt_T d_t sPi, i.e. the time
  derivative of the noise, which pi and flow do not; pi is instead "the noise carried by K with Pi slaved".
- Numbers of 8.8 reproduced with my own reader to every printed digit; one more seed for flow and time
  (E-20261202-163121-0369441): flow -6.536e-5 +- 0.095e-5, time - k +2.477e-6 +- 0.044e-6 (three seeds).
- The leading-order model's factor 2.3 to 2.5 (pi) and 1.6 (flow) is NOT explained by the initial slice: a run without it
  (homogeneous initial slice, E-20261202-164143-d7bf136) has the same first-order variance (4.471e-3 against
  4.479e-3; the model 1.585e-3) and the same Delta a within 5 per cent. The model's first order is what is wrong.
- Gradients (A1): during the kicks the dropped terms are 11-16 per cent (Laplacian against friction) and 11-90 per
  cent (3-curvature against the matter term of the Hamiltonian constraint; 95 on the initial slice) of the kept
  ones [dense pair, E-20261202-164143-d7bf136].
- Blocking for stating the selection argument in a note: the wording only (name the carrier and the background
  coefficients as conditions beside the slicing, and quote level 2 next to the bracket); nothing computational.

## 1. Verdict per claim of section 8.8

| # | Claim of 8.8 (locator in `kick_second_order.md`) | Verdict | Why (evidence) |
|---|---|---|---|
| 1 | (8.2): rates of H and M_i under second-order additions; cchi enters H only as 2 lap cchi, cg as chi_b d_i d_j cg_ij, a second-order cPi enters M at third order (lines 563-570) | HOLDS | Linearised R of gamma = gt/chi at chi_b: conformal part 2 lap(delta chi) (from R = -8 psi^-5 lap psi, chi = psi^-4), transverse part chi_b d_i d_j cg_ij; S_i = -Pi d_i phi gives +8 pi Pi d_i cphi and f d_i phi1 is third order [VERIFIED, this check] |
| 2 | (8.3): kicks of the momenta only leave one scalar f and a TT tensor free; cK = -(3/(4K))(J_H - 16 pi Pi f) (lines 572-578) | HOLDS | Identical term by term to my (3.2) (`DERIVATION.md` section 3) once J_H = (4/3) K1 sK - 2 At1.sA - 16 pi Pi1 sPi is inserted; Track E's earlier check found the same count (kick2/check, CHECK.md part 5) |
| 3 | "Kicks of the momenta alone, as both papers write them (P0 lines 650 to 674 and 690)" (line 571) | HOLDS WITH A CHANGE | True of P0's coarse-grained ADM system (P0:653-671: sources on K, Ktilde_ij, Pi only) and of P1's numerical scheme (P1:492, the integrals of S_{Pi,K,A_ij}); NOT of P1's long-wavelength system SIeq, which kicks the field (Sigma_phi, P1:106). Write "as P0's ADM system and P1's scheme write them" |
| 4 | Table of members: k f = 0; pi f = J_H/(16 pi Pi), cK = 0; flow f = -J_H (K Pi - V')/(16 pi Pi V'), cK = -(3/4) J_H Pi/V', = k + lambda (pi - k), lambda = 1 + 3 H Pi/V' = d/(d+3); time f = d(sPi dt_N)/dt (lines 579-586) | HOLDS | Each row satisfies (4/3) K cK - 16 pi Pi f = -J_H (checked by hand); f_flow = (1 + 3 H Pi/V') f_pi and cK_flow = (1 - lambda) cK_k; lambda = d/(d+3) with d = -3 - V'/(H Pi) [VERIFIED, algebra in this check] |
| 5 | A kick of chi is unconstrained at leading order in gradients; (L2) forbids it (lines 588-593) | HOLDS | My D3; P1:102 and P0:704 make the e-fold number the clock |
| 6 | (L1) K is slaved, has no kick of its own (P1 SIeq 102-110; P0 SImine 704-713) | HOLDS | P1:108, P0:704 and 710 [VERIFIED at the lines] |
| 7 | (L3) the kicks act with amplitudes that are functions of N_b alone, linear in the Gaussian amplitudes | HOLDS WITH A CHANGE | True of SIeq (P1:112-120) and SImine (P0:708, the noise carries 1/H without >) as printed. NOT of P1's runs: "stochastic backreaction is switched on" (P1:520), level 2 = local values of the coefficients (P1:487, 783-788), which P1 itself calls a second-order correction "important for e.g. non-gaussianity" (P1:790). See section 4 |
| 8 | (8.4): the cell's Friedmann constraint forces cK = -(3/(4K))(J_H^0 - 16 pi Pi cPi), J_H^0 without the shear term; the papers' sK = 12 pi Pi_b sPi/K_b is its linearisation | HOLDS | My (3.2) without its last term; (2/3) K_b sK = 8 pi Pi_b sPi on the background checked in `DERIVATION.md` section 2 |
| 9 | (8.5): with the kick (S_Pi/H_b)(N) dN at the cell's own e-folds, f_N = d/dt[sPi dt_N], dt_N = dN/(alpha_b H_b); for any slicing displaced by dt_T, f_T = d(sPi dt_T)/dt | HOLDS | Identical to my (3.3) and to (3.1) with carrier Pi. Independence caveat: I had seen the READY line before writing (journal entry 0) |
| 10 | Answer (i): the long-wavelength system selects: K slaved, chi not kicked, f fixed by the slicing of simultaneity | HOLDS WITH A CHANGE | f is fixed by the slicing AND by the variable that carries a noise of background amplitude and by how that amplitude is evaluated (`DERIVATION.md` 3.3): carrier Pi (P0, the code's first order) gives the family f_T; carrier pi = dphi/dN (P1's printed variable) adds sPi [d_N H/H + d_N eps1/(3 - eps1)] on the same slices; local amplitudes (P1's level 2) add a further term. Sizes in section 5 |
| 11 | Answer (ii): proper time gives k, equal e-folds gives time; "simultaneous in proper time, which is how both papers write their full equations (P0 650-674; P1 503)" | HOLDS WITH A CHANGE | k and time: HOLD (carrier Pi, level 0). The locators: P1 runs in geodesic slicing (P1:483, 503) [VERIFIED]; P0's full equations are written for a general lapse and gauge family (P0:653-659, 684, 694), so they are simultaneous on the coordinate slices of whatever gauge is evolved, proper time only in geodesic slicing. Equal e-folds also needs an origin of N: core takes N_cell = -(1/2) ln chi, the absolute volume, whose perturbation on the decks' initial slice is not zero (row 15) |
| 12 | Answer (iii): pi and flow are selected by no slicing; f_pi = sPi (K1/K - Pi1/Pi) is not d(sPi dt_T)/dt for a dt_T that is a function of the state | HOLDS | (a) Algebra: f_pi(isotropic) = sPi (dH/H - dPi/Pi), as core writes. (b) A slicing member contains dt_T d_t sPi, hence d_t I_R, which is not a function of I_R and the state at a point; pi and flow are I_R times state functions (and T_ij times shear), so dt_T = 0 and f = 0: contradiction (`DERIVATION.md` section 4). (c) Construction attempt: dt_T = (1/sPi) int f dt diverges on the zero set of I_R(t, .), which every time slice of a Gaussian field has. (d) What pi IS: the noise carried by K with Pi slaved (my (3.4)); flow moves the momenta along the cell's flow without moving phi. Both are readings of "which variable carries the noise", not slicings |
| 13 | Answer (iv): {k, time} brackets what the long-wavelength system allows; pi and flow bracket what the constraints alone allow | HOLDS WITH A CHANGE | First half: only at level 0 with carrier Pi; P1's printed carrier and P1's run setting (level 2) are outside it (sections 4, 5: level 2 moves a_zeta by 4.43e-3 of itself, 12 times the {k, time} separation). Second half: the constraints allow any f; pi and flow are two members, not bounds (core's own text: lambda of flow runs to -1e3 deeper in USR) |
| 14 | What stays free beyond leading order: the shear share, the TT functions, terms with d_i dt_N; (A1) not small at sigma = 1 | HOLDS | My D5, D6; measured in section 3 |
| 15 | "On a slice of equal proper time that started flat, dN ... is of order eps1 dPi/Pi" | HOLDS WITH A CHANGE | The decks' slice did not start flat: chi = chi_b (1 + 2 Psi) (`coord/INTERFACES/scalar_field_2.md` line 50). Measured (run (d)): rms dN = 3.64e-7 at t = 0 (the slice), 1.1e-7 at t = 1.5, 3.0e-7 from t = 2.9 on; eps1 rms(dPi/Pi) = 2e-7 to 3e-7 during the kicks, so the order eps1 dPi/Pi holds, but the slice contributes as much as the evolution |
| 16 | Delta-N table: Delta a_zeta per member (k +8.752e-7, pi +1.2763e-4, flow -6.466e-5, time +3.3045e-6), skewness 1.3e-4, 1.89 %, -0.96 %, 4.9e-4 of itself | HOLDS | Own reader (`scripts/fc_dn.py`, Track E's table map, nothing of core's code): section 6 |
| 17 | Leading order: signs, order pi > flow > time > k, time to 4 per cent, pi and flow to a factor 2; the model leaves out the initial slice | HOLDS WITH A CHANGE | Test (h), section 7 |
| 18 | "The change is made while the band enters and is conserved afterwards; all of it is in the state (Delta a_R = -Delta a_zeta)" | NOT SHOWN | Not read here (Track E's dn_pairs showed the second statement for k only) |

## 2. Core's assumptions A1 to A4: printed by the papers or core's

| | Statement (8.8) | Printed where | Status |
|---|---|---|---|
| A1 | leading order in gradients at the time of the kick | the premise of SIeq: "on scales much larger than the Hubble radius" (P1:102) and of the long-wavelength constraints (P0:500-506); contradicted by the papers' runs: sigma = 1, "fully gradient-enabled" (P1:519, 530), and P0:697 ("the long-wavelength approximation has been removed from the equations") | printed as the systems' premise; violated by every deck (section 3) |
| A2 | At_ij and the gradient energy of a cell neglected (P0 line 506) | P0:506 [VERIFIED]: Stilde = 0 "usually", higher order in the gradient expansion, Ktilde decays; P0:501 keeps Ktilde.Ktilde in the long-wavelength Hamiltonian constraint | printed (as the usual assumption); note that the code's first-order shear sA_ij = eps1 I_R (delta/3 - khat khat) is NOT gradient-suppressed, so A2 removes from J_H a term of the order of the K1 sK term (measured: the shear part is 0.7-1 per cent of member pi's kick, the K1 sK part about eps1, 2 per cent; both small against Pi1 sPi; section 5) |
| A3 | amplitudes of the global background (levels 0 and 1) | SIeq (P1:112-120) and SImine (P0:708) print background amplitudes; P1's runs use level 2 (P1:487, 520, 790) | core's choice; P1's own runs make the other one (section 4) |
| A4 | zero shift in both slicings | P0:704 (beta^i = 0), P1:483 (geodesic slicing, beta^i = 0) [VERIFIED] | printed |
| (A5, missing) | the noise of background amplitude is carried by Pi = dphi/dtau | P0:708 (noise on Pi); P1:106-107 carries it on (phi, pi = dphi/dN - Sigma_phi) | core's choice, not stated in 8.8; a different carrier gives another member (section 5) |

## 3. A1 at noise_sigma = 1: the dropped gradient terms on the 32-cell deck (item 3)

Run (d), E-20261202-164143-d7bf136: option absent, seed 0, both signs, standard slice, 21 dumps to t = 5.22; first
order = odd part, background = box mean of the even part; read by `scripts/fc_terms.py` in E-20261202-171218-f498ab7
(`fig/fig_terms.png`, looked at). The band |n| <= 8 is kicked between t = 0 and t ~ 2.6 (eps1 from 1.3e-2 to 2.4e-2
and back to 6.7e-3; then the ultra-slow-roll phase, eps1 -> 1e-8 by t = 5.2).

| t | eps1 | (a) chi lap(dphi) / (K dPi) | (b) dR / (16 pi Pi dPi) | (c) dR / ((4/3) K dK) |
|---|---|---|---|---|
| 0 (slice) | 1.32e-2 | 0.076 | 0.95 | 1.40 |
| 0.30 | 1.50e-2 | 0.160 | 0.90 | 0.28 |
| 0.54 | 1.67e-2 | 0.142 | 0.48 | 0.15 |
| 1.08 | 2.11e-2 | 0.117 | 0.13 | 0.043 |
| 1.57 | 2.40e-2 | 0.127 | 0.14 | 0.040 |
| 2.11 | 1.98e-2 | 0.117 | 0.19 | 0.047 |
| 2.65 | 6.67e-3 | 0.018 | 0.14 | 0.084 |
| 3.14 | 9.06e-4 | 0.0037 | 0.30 | 0.30 |

(a) The Laplacian of the field equation, which the long-wavelength system drops, is 11-16 per cent of the friction
term while the band is kicked. (b), (c) The 3-curvature, which the cell's Friedmann constraint drops, is 11-90 per cent
of the matter term and 4-28 per cent of the expansion term during the kicks, and of the order of both on the initial
slice. After t ~ 3.4 (kicks over) (b) grows to 5e2 and (c) tends to 1: in the ultra-slow-roll phase the first-order
Hamiltonian constraint is a balance of curvature and expansion with no matter, where no separate-universe slaving of K
to (phi, Pi) holds. Also measured: (dK/K)/(dPi/Pi) is 3.0-3.9 times eps1/3 during the kicks (prediction P3c failed:
the phi and curvature terms of the first-order constraint are not small). Verdict on the caveat of 8.8 ("(A1) is not
small ... relative order sigma^2 = 1"): HOLDS, measured: 0.1 to 1 at the times the kick acts, on these members. The
selection argument is a statement about the limit sigma -> 0; on the decks it fixes the bookkeeping of the completion,
not a physically preferred member.

## 4. P1's level 2: a printed second-order completion outside {k, time}

P1:783-788 defines three levels for the coefficients of the mode equation of R: Friedmann (0), box means (1), local
values (2); P1:487 and 520: the runs of P1 have it switched on; P1:790: the corrections "would be of second order in
perturbation theory and so do not matter if the leading behavior is of interest but would be important for e.g.
non-gaussianity". With local coefficients I_R becomes a function of the fields (P1:711), so every first-order kick
(sPi, sK, sA) gains a second-order part (sPi, sK, sA) dI_R/I_R; it satisfies the linearised constraints by
construction (K slaved), it has no term dt_T d_t sPi, so it is neither k, time nor any slicing member. Core's own
`coord/INTERFACES/noise_level2.md` (section 6, the "third choice") already notes that local kick factors would add a
term of the order of the level-2 effect.

Measured (32^3, band |n| <= 8, seed 0, both signs, option absent, level 2 against level 0 on the same mesh mode
equation with the evolved background, `inputs/level2.list`, run E-20261202-170230-822b879, reading -171218-f498ab7):
first order equal to 6.6e-8; Delta a_zeta = +2.994e-5 = +4.43e-3 of a_zeta. For comparison, on the same deck and
seed: time - k +2.45e-6 (3.6e-4 of a_zeta), pi - k +1.23e-4 (1.82e-2), flow - k -6.44e-5 (-0.95e-2). Track E's
production-size reading of the same switch (128^3, band to |n| = 32, 16 pairs, against level 0 on shells): skewness
+1.81e-4 +- 0.017e-4 on 1.97e-2, i.e. +0.92 per cent (E-20261201-134431-f4001b0, `level2/level2.json`). [VERIFIED for
these runs; one seed at 32^3]

## 5. The carrier and the amplitude: sizes of the members not built

From `DERIVATION.md` 3.3, on the dense pair (section 3), rms over the box of the multiplier of sPi:

| t | member pi: dH/H - dPi/Pi | time, state part: dH/H + eps1 dN | dN (times d_t sPi/H in time) | carrier dphi/dN, extra: d_N H/H + d_N eps1/(3 - eps1) | ratio extra/pi (correlation) | shear share of pi's f |
|---|---|---|---|---|---|---|
| 0.30 | 1.35e-5 | 2.1e-7 | 3.2e-7 | 2.3e-7 | 0.017 (-0.42) | 0.0071 |
| 1.08 | 1.23e-5 | 2.6e-7 | 1.5e-7 | 3.1e-7 | 0.025 (-0.55) | 0.0086 |
| 1.87 | 1.09e-5 | 3.1e-7 | 1.6e-7 | 4.1e-7 | 0.038 (-0.71) | 0.0098 |
| 2.36 | 1.50e-5 | 1.9e-7 | 2.5e-7 | 3.3e-7 | 0.022 (-0.996) | 0.0009 |
| 2.65 | 2.37e-5 | 8.9e-8 | 2.9e-7 | 2.0e-7 | 0.008 (-0.998) | 0.0002 |

The extra kick of P1's carrier is anticorrelated with member pi's kick and 0.8 to 3.8 per cent of it while the band is
kicked; by linear response its Delta a_zeta would be about -(0.008 to 0.038) x 1.23e-4 = -1e-6 to -5e-6 relative to
time, i.e. 0.4 to 2 times the {k, time} separation [JUDGEMENT: rms ratio as a proxy, correlations 0.4 to 1; the member is
not built]. The shear term of J_H that both 8.4 and the model leave out is 0.7-1 per cent of pi's kick, so neither the
selection nor the model's factor 2 turns on it.

## 6. The members' numbers with my own reader (item 4)

`scripts/fc_dn.py`: zeta from the dumps through Track E's G3 table map, odd and even parts of each mirrored pair,
Delta a = slope of the change of the even part on (odd part)^2 of the option-absent pair of the same seed. Nothing of
core's code. Run E-20261202-171218-f498ab7 (`fig/fig_members.png`, `fig/members_summary.json`).

| member | seeds | Delta a_zeta per seed | mean | of a_zeta (6.758e-3) | core's table |
|---|---|---|---|---|---|
| k | 0-3 | +8.814e-7, +8.600e-7, +8.799e-7, +8.794e-7 | +8.752e-7 | 1.30e-4 | +8.752e-7 (identical per seed) |
| pi | 0-3 | +1.2390e-4, +1.2621e-4, +1.2989e-4, +1.3054e-4 | +1.2763e-4 | 1.889e-2 | +1.2763e-4 (identical) |
| flow | 0-2 | -6.3551e-5, -6.5777e-5, -6.6753e-5 (seed 2 new) | -6.536e-5 +- 0.095e-5 | -0.967e-2 | -6.466e-5 (seeds 0-1) |
| time | 0-2 | +3.3317e-6, +3.2773e-6, +3.4421e-6 (seed 2 new) | +3.350e-6 +- 0.048e-6 | 4.96e-4 | +3.3045e-6 (seeds 0-1) |

The pair the long-wavelength system allows at level 0 with carrier Pi, {k, time}: 1.30e-4 and 4.96e-4 of a_zeta,
3.67e-4 apart (time - k per seed 2.450e-6, 2.417e-6, 2.562e-6); the family: -0.967 to +1.889 per cent, span 2.86 per
cent. Decision 0075's "3.6e-4" and "about 2.9 per cent" HOLD with three seeds. First-order parts of every member equal
those of the absent member to 1.6e-8 to 4.4e-8. (Core showed Delta skewness / skewness = Delta a / a to four digits
for every member; I read a only.) Seed 2 of flow and time is in the package's run E-20261202-163121-0369441 (P1a held,
P1b failed narrowly: the two-seed band was too tight; journal entry 4).

## 7. The leading-order model and its factor (item 4)

Core's model (`kf_predict.py`, run core-20261202-145333-086be0e, read as its JSON and docstring; not rerun, not
reimplemented): +2.95e-4 (pi), -1.01e-4 (flow), +2.34e-6 (time), each above k; first-order variance 1.585e-3 against
the measured 4.41e-3; core's explanation: the model "leaves out what the initial slice already holds of the lowest
shells".

Test (h), the run in which that explanation can fail (prediction in journal entry 2 before the run): the same deck
and seed with a homogeneous initial slice (`problem/id = flrw`), so that the first order is made by the kicks alone,
as in the model; run E-20261202-164143-d7bf136. Outcome:

| | standard slice, seed 0 | homogeneous slice, seed 0 | model |
|---|---|---|---|
| first-order variance of zeta | 4.479e-3 | 4.471e-3 | 1.585e-3 |
| pi - k | +1.230e-4 | +1.171e-4 | +2.95e-4 (x 2.52 of h) |
| flow - k | -6.443e-5 | -6.156e-5 | -1.01e-4 (x 1.64) |
| time - k | +2.450e-6 | +2.112e-6 | +2.34e-6 (x 1.11) |

Removing what the model leaves out changes the first-order variance by 0.2 per cent and Delta a by 5 per cent (14 per
cent for time); the model stays 2.5 and 1.6 times off. Core's named cause is REFUTED [VERIFIED by this run]. By the rule
I wrote before the run (P2a failed: the model's own first order is 2.8 times low), the run does not say what the cause
is; the candidates are in the model's first order [JUDGEMENT: the gradient terms of section 3 at sigma = 1, which the
separate-universe mode response drops]. The model's agreement for time (4 per cent) is then not a confirmation of the
argument: time's kick is a small, differently weighted piece (section 5) and its agreement may be fortuitous.

## 8. The sentence a note may use for the bracket of the second-order completion (decision 0075 item 1(a))

"The constraints do not fix how the first-order kicks are completed at second order: one scalar function, the
second-order kick of the field momentum, remains free. The long-wavelength Langevin systems of both papers fix it only
once the slicing on which the kick acts, the variable that carries the noise and the coefficients of the noise
(background or local) are chosen, which the papers state at first order alone. With the field momentum as carrier and
background coefficients, the slicing of the papers' numerical runs (equal proper time) and that of their Langevin
systems (equal e-folds) give two completions that change the local coefficient of the curvature perturbation (and its
skewness) by 1.3e-4 and 5.0e-4 of itself, 3.7e-4 apart; completions that only satisfy the constraints span 2.9 per
cent; the local noise coefficients of P1's runs (its level 2) change it by 4.4e-3 (32^3, band |n| <= 8; three seeds,
one for level 2)."

## 9. Requests

- To core (through Track E's lead), for 8.8 of `kick_second_order.md` and the READY: (a) state the carrier (Pi =
  dphi/dtau, P0:708) and the background coefficients (level 0) as conditions of the selection beside the slicing, and
  cite P1:106-107 (carrier dphi/dN) and P1:487, 520, 783-790 (level 2 in P1's runs) where (L3) and (A3) are stated; (b)
  replace "pi and flow bracket what the constraints alone allow" by "two members the constraints allow" (lambda of flow
  runs to -1e3 deeper in USR, so they bound nothing); (c) "how both papers write their full equations" for proper
  time: P1:483 (geodesic slicing) yes, P0:653-659 is written for a general lapse and four gauge families (P0:694); (d)
  "slaves K ... allows no kick of chi" and "a slice of equal proper time that started flat": the decks' slice is not
  flat (chi = chi_b (1 + 2 Psi)); time's dN = N_cell - <N> keeps the slice's Psi, so "equal e-folds" also depends on
  the origin of N (the homogeneous-slice run changes time - k by 14 per cent); (e) withdraw "the model leaves out the
  initial slice" as the explanation of the model's factor (run E-20261202-164143-d7bf136; section 7).
- To core, optional: a member with carrier dphi/dN (P1's variable, `DERIVATION.md` (3.5)) and one with local kick
  factors at level 2, if the lead wants the estimates of sections 4-5 measured as members (each 20 minutes of
  processors at 32^3 once built).
- To Track E's lead: quote the bracket with the conditions of section 8 and the level-2 number beside it; the
  numbers of decision 0075 item 1(a) are reproduced with a third seed.
- To the orchestrator: none.
