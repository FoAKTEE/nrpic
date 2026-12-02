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
initial slice, 10 members; (d): dense-dump pair), @@LRUN@@ (level-2 ablation pair), @@READRUN@@ (reading, terms,
figures). Read, not rerun: Track E's E-20261202-124925-ab2a243 (absent and k, seeds 0-7), core's
core-20261202-145049-17903c3 and -145428-82d4173 (pi, flow, time), core's reading -154003-54cead8 and model
-145333-086be0e (their JSON only).

## 0. Answers in one screen

@@ONESCREEN@@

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
| 11 | Answer (ii): proper time gives k, equal e-folds gives time; "simultaneous in proper time, which is how both papers write their full equations (P0 650-674; P1 503)" | HOLDS WITH A CHANGE | k and time: HOLD (carrier Pi, level 0). The locators: P1 runs in geodesic slicing (P1:483, 503) [VERIFIED]; P0's full equations are written for a general lapse and gauge family (P0:653-659, 684, 694), so they are simultaneous on the coordinate slices of whatever gauge is evolved, proper time only in geodesic slicing. Equal e-folds also needs an origin of N: core takes N_cell = -(1/2) ln chi, the absolute volume, whose perturbation on the decks' initial slice is not zero (section 3 item c) |
| 12 | Answer (iii): pi and flow are selected by no slicing; f_pi = sPi (K1/K - Pi1/Pi) is not d(sPi dt_T)/dt for a dt_T that is a function of the state | HOLDS | (a) Algebra: f_pi(isotropic) = sPi (dH/H - dPi/Pi), as core writes. (b) A slicing member contains dt_T d_t sPi, hence d_t I_R, which is not a function of I_R and the state at a point; pi and flow are I_R times state functions (and T_ij times shear), so dt_T = 0 and f = 0: contradiction (`DERIVATION.md` section 4). (c) Construction attempt: dt_T = (1/sPi) int f dt diverges on the zero set of I_R(t, .), which every time slice of a Gaussian field has. (d) What pi IS: the noise carried by K with Pi slaved (my (3.4)); flow moves the momenta along the cell's flow without moving phi. Both are readings of "which variable carries the noise", not slicings |
| 13 | Answer (iv): {k, time} brackets what the long-wavelength system allows; pi and flow bracket what the constraints alone allow | HOLDS WITH A CHANGE | First half: only at level 0 with carrier Pi; P1's printed carrier and P1's run setting (level 2) are outside it (section 5: @@IV_NUMBERS@@). Second half: the constraints allow any f; pi and flow are two members, not bounds (core's own text: lambda of flow runs to -1e3 deeper in USR) |
| 14 | What stays free beyond leading order: the shear share, the TT functions, terms with d_i dt_N; (A1) not small at sigma = 1 | HOLDS | My D5, D6; measured in section 3 |
| 15 | "On a slice of equal proper time that started flat, dN ... is of order eps1 dPi/Pi" | HOLDS WITH A CHANGE | The decks' slice did not start flat: chi = chi_b (1 + 2 Psi) (`coord/INTERFACES/scalar_field_2.md` line 50). Measured (run (d)): @@DN_NUMBERS@@ |
| 16 | Delta-N table: Delta a_zeta per member (k +8.752e-7, pi +1.2763e-4, flow -6.466e-5, time +3.3045e-6), skewness 1.3e-4, 1.89 %, -0.96 %, 4.9e-4 of itself | HOLDS | Own reader (`scripts/fc_dn.py`, Track E's table map, nothing of core's code): section 6 |
| 17 | Leading order: signs, order pi > flow > time > k, time to 4 per cent, pi and flow to a factor 2; the model leaves out the initial slice | @@V17@@ | Test (h), section 7 |
| 18 | "The change is made while the band enters and is conserved afterwards; all of it is in the state (Delta a_R = -Delta a_zeta)" | NOT SHOWN | Not read here (Track E's dn_pairs showed the second statement for k only) |

## 2. Core's assumptions A1 to A4: printed by the papers or core's

| | Statement (8.8) | Printed where | Status |
|---|---|---|---|
| A1 | leading order in gradients at the time of the kick | the premise of SIeq: "on scales much larger than the Hubble radius" (P1:102) and of the long-wavelength constraints (P0:500-506); contradicted by the papers' runs: sigma = 1, "fully gradient-enabled" (P1:519, 530), and P0:697 ("the long-wavelength approximation has been removed from the equations") | printed as the systems' premise; violated by every deck (section 3) |
| A2 | At_ij and the gradient energy of a cell neglected (P0 line 506) | P0:506 [VERIFIED]: Stilde = 0 "usually", higher order in the gradient expansion, Ktilde decays; P0:501 keeps Ktilde.Ktilde in the long-wavelength Hamiltonian constraint | printed (as the usual assumption); note that the code's first-order shear sA_ij = eps1 I_R (delta/3 - khat khat) is NOT gradient-suppressed, so A2 removes a term of the same order as K1 sK from J_H (section 3 item d) |
| A3 | amplitudes of the global background (levels 0 and 1) | SIeq (P1:112-120) and SImine (P0:708) print background amplitudes; P1's runs use level 2 (P1:487, 520, 790) | core's choice; P1's own runs make the other one (section 4) |
| A4 | zero shift in both slicings | P0:704 (beta^i = 0), P1:483 (geodesic slicing, beta^i = 0) [VERIFIED] | printed |
| (A5, missing) | the noise of background amplitude is carried by Pi = dphi/dtau | P0:708 (noise on Pi); P1:106-107 carries it on (phi, pi = dphi/dN - Sigma_phi) | core's choice, not stated in 8.8; a different carrier gives another member (section 5) |

@@SECTIONS@@
