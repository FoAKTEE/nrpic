# Specification: several scalar fields with their stochastic sources (F12 first part, F7)

Track E, package `future/plan`, 2026-12-01 (decision 0058 items 1(a) and 2; decision 0060 item 7:
"several scalar fields with their sources" is the next source item after core-v0.11, specified by
Track E first). Route of decision 0010: Track E specifies, supplies the reference
(`mf/twofield_ref.py`) and the tests below; core writes the capability into
`athenak/src/scalar_field/`; Track E checks it with its own tools.

Labels: [VERIFIED] read at the locator or checked by a registered run of this package;
[BACKGROUND] standard result, not re-derived; [JUDGEMENT] our choice or inference; [TO VERIFY] open.
Paper A = arXiv:2401.08530 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`), paper
B = arXiv:2512.14649 (`.../2512.14649/v2/src/PRD_v2.tex`). Units of the code: G = c = 1
(Mpl^2 = 1/(8 pi)), lapse alpha, geodesic slicing in every deck of this track (alpha = 1,
beta = 0), time unit 1/H*.

## 0. What to build, in one screen

1. n canonical, minimally coupled fields phi_I with momenta Pi_I (I = 1..n; first n = 2), flat
   field-space metric, potential V(phi_1, ..., phi_n) = sum_I V_I(phi_I) + V_int, each V_I one of
   the existing kinds (`quadratic`, `quartic`, `plateau`, `inflection`, `table`), V_int optional
   (section 1). Matter terms of Z4c are sums over the fields.
2. Per shell |n|^2 of the noise mode set, an n x n complex mode matrix u_I^alpha(t) of the
   flat-gauge perturbations, integrated in lockstep with the background exactly as the scalar
   R_q is now (section 2); start values from a mode file written by Track E's reference.
3. Sources per field and per quantum mode alpha: S_I^alpha = u_I^alpha W'' + (2 du_I^alpha + 3 H
   u_I^alpha) W' with the existing window; fields
   I_I(x) = L^(-3/2) sum_{n in H} 2 Re[ sum_alpha S_I^alpha(q) a_n^alpha e^(i k_n.(x - x0)) ] and the
   projected T_I,ij as now. Amplitudes a_n^alpha: alpha = 1 uses dof 0 (the release's draws), alpha =
   2..n use dof 1 + alpha (dof 3, 4, ...; unassigned in `coord/INTERFACES/rng.md` section 6.2; dof 1
   and 2 are the tensor polarisations).
4. Kicks (section 3):
       d_t Pi_I  += alpha_b I_I,
       d_t Khat  += -(4 pi alpha_b / H) sum_I Pi_b,I I_I,
       d_t At_ij += (4 pi alpha_b / H) sum_I Pi_b,I (delta_ij I_I/3 - T_I,ij).
   For n = 1 these are the release's kicks exactly (test MF5 of the reference, below).
5. The initial slice of `id = stochastic` for n fields (section 4).
6. With the new options absent every output is byte-identical to the release.

## 1. Fields, matter, potential

- Evolution per field, as the release's single field (`athenak/src/scalar_field/scalar_field_rhs.cpp`)
  with V' replaced by dV/dphi_I. Matter of Z4c [BACKGROUND]: E = sum_I (Pi_I^2/2 +
  gamma^ij d_i phi_I d_j phi_I / 2) + V; S_i = -sum_I Pi_I d_i phi_I (the sign of the release, fixed by
  this package's reading of the momentum constraint in the dumps: residual 7.7e-5 of |I|^2 with the
  minus sign, at least 3.1e-4 and mostly O(1) with the plus sign, run E-20261201-145203-e0fe3ef);
  S_ij = sum_I d_i phi_I d_j phi_I + gamma_ij (sum_I (Pi_I^2 - gamma^kl d_k phi_I d_l phi_I)/2 - V).
- Potential options proposed (names are core's): `<scalar_field> nfields = 2`; per field the
  existing keys with a suffix `_<I>` (`potential_2`, `mass_2`, ...), field 1 keeping the unsuffixed
  names so that every existing deck is field 1; `v_int = none | quartic_coupling` with
  V_int = (g/2) phi_1^2 phi_2^2 (not needed by the first references; for preheating-like and
  turning cases later). A non-flat field-space metric G_IJ (the thesis sketches the coarse-graining
  with G_IJ, 2610.32592v1 chap_SIbeyondGR.tex L990-1070 per the kb survey [TO VERIFY]) is out of
  scope of this item.

## 2. Linear theory in the code's variables

Flat-gauge (Sasaki-Mukhanov) perturbations Q_I [BACKGROUND; written out in `mf/twofield_ref.py`]:

    Q_I'' + 3 H Q_I' + (k/a)^2 Q_I + sum_J M_IJ Q_J = 0,
    M_IJ = V_IJ - (8 pi / a^3) d/dt (a^3 Pi_I Pi_J / H)
         = V_IJ - 8 pi [3 Pi_I Pi_J + (dPi_I Pi_J + Pi_I dPi_J)/H - Pi_I Pi_J dH/H^2],
    dPi_I = -3 H Pi_I - V_I,   dH = -4 pi sum Pi^2,   H^2 = (8 pi/3)(sum Pi^2/2 + V).

Quantisation with n independent operators: Q_I = sum_alpha u_I^alpha a_alpha + h.c., Bunch-Davies
start u_I^alpha = delta_I^alpha e^(-i k tau)/(a sqrt(2k)), du = (-i k/a - H) u. The Wronskian matrix
a^3 sum_I (u_I^a du_I^b* - du_I^a u_I^b*) = i delta^ab is conserved because M is symmetric (a check
for core's lockstep integrator: relative to the size of its terms, 6e-10 and 4e-10 in our reference,
run E-20261201-145608-053a3e5).

Relation to the release's single-field variables (derived here, [VERIFIED] numerically by MF2):
Q = (Pi_b/H) R, and with f = Pi_b/H, 2 f'/f = -eps2 H (Launay's eps2 = -d ln eps1/dN), so
S_Q = Q W'' + (2 Q' + 3 H Q) W' = f [R W'' + (2 R' + (3 - eps2) H R) W'] = f S_R exactly: the
release's Pi kick (Pi_b/H) I_R is I_Q, its Khat kick -eps1 I_R = -(4 pi Pi_b/H) I_Q, its At kick
eps1(...) = (4 pi Pi_b/H)(...)_Q. The n-field kicks of section 0 item 4 are the sums of these over
the fields; for n = 1 they reduce to the release's (MF5).

Noise of each field and their correlation. Per wave vector, the source of field I is
sum_alpha S_I^alpha a^alpha. The covariance of the noises of fields I and J per mode is
C_IJ = sum_alpha S_I^alpha S_J^alpha*: non-zero off the diagonal whenever the mode matrix is not
diagonal, i.e. whenever M_IJ couples the fields (a turning background, or any field with
Pi_b,I != 0 through the metric term). The implementation must therefore draw per quantum mode
alpha and contract with the mode matrix; drawing independent noises per field is wrong except for
decoupled spectators. Contracting keeps the time coherence of the frozen draws (the noise of a
mode at all later times is fixed by the same a^alpha), which a per-step Cholesky factorisation
would not.

Anisotropic source. Each field contributes to the At_ij kick through its own projected field
(delta_ij/3 - qh_i qh_j/qh^2) I_I with weight 4 pi Pi_b,I/H; a field with Pi_b,I = 0 (a spectator on
the bottom of its potential) gives no metric kick at first order and enters the metric only at
second order through E, S_i, S_ij. This is the "several fields with their anisotropic sources" of
paper A (L895) at first order [JUDGEMENT: paper A does not write the n-field sources; this is the
linear superposition of its single-field sources, to be re-derived independently by core as was
done for the tensor sector (decision 0060 item 1)].

## 3. Constraints to first order

Hamiltonian constraint, linear: (4/3) K dK = 16 pi dE (no gradient term at the instant of a kick);
with K = -3H and dE = sum_I Pi_I dPi_I (phi is not kicked) this gives dK = -(4 pi/H) sum_I Pi_I dPi_I:
the Khat kick of section 0 is the one that keeps the Hamiltonian constraint at first order, for any
n [derivation, JUDGEMENT until core's independent derivation]. The momentum constraint is linear
in each field's contribution, so its first-order preservation follows field by field from the
single-field case (paper A L561-700 and our repro/equations identities, run
E-20261123-022009-a53e7ee) [JUDGEMENT].

## 4. Initial slice at t*

The coarse-grained Q_I^> = sum_alpha W u_I^alpha a^alpha (and its time derivative) on the slice;
dphi_I and dPi_I of the geodesic slice from Q_I with the gauge shift that the release applies to the
single field, using the adiabatic combination R = H sum_I Pi_I Q_I / sum Pi^2 for the metric
(the entropy combination s = (Pi_1 Q_2 - Pi_2 Q_1)/|Pi| enters the fields only); then the existing
constraint step. Core designs the details; the test is M2-M4 at the first dump.

## 5. Reference (Track E) and its tests

`mf/twofield_ref.py` (linear n-field background and mode matrix, spectra of fields, of R and of the
entropy mode, Wronskian, kick factors, an independent single-field Mukhanov-Sasaki integrator) and
`mf/test_twofield.py`. Registered runs: E-20261201-145534-0ee1eea (first run: MF1 failed as written,
JOURNAL entry 4), E-20261201-145608-053a3e5 (amended MF1a/MF1b; all others), E-20261201-145630-9e270d5
(figure `fig_mf_ref.png`, looked at). Results [VERIFIED by these runs]:

| Test | Case | Result |
|---|---|---|
| MF1a, MF1b | Wronskian, relative to its terms / absolute to N_k + 1 | 6.3e-10 / 7.0e-10 (S), 4.3e-10 / 4.8e-10 (T) |
| MF2 | inflaton + decoupled massless spectator: P_R two-field vs single-field Mukhanov-Sasaki | 1.2e-10 relative |
| MF3 | spectator P_chichi / (H_k/2 pi)^2 - 1 at eps_k = 0.0096; phi-chi cross spectrum | -0.0054; 0 |
| MF4 | double quadratic m2/m1 = 9, phi0 = chi0 = 2.2 (G = 1): final P_R vs slow-roll delta-N (H_*/2 pi)^2 16 pi^2 (phi_*^2 + chi_*^2); growth through the turn at N about 34 | +0.75 per cent; factor 2.08 |
| MF5 | n = 1 kick factors vs the release's | equal to the last digit |

Known answers a run can be compared with [BACKGROUND unless marked]:
- a light spectator in (quasi) de Sitter: per-shell power (H_k/2 pi)^2 at late times, independent of
  the inflaton (zero cross-correlation); the coarse-grained one-point variance grows by H^2/(4 pi^2)
  per e-fold of crossings (Starobinsky-Yokoyama; on the lattice the exact sum over the shells that
  crossed, computable from the mode file). Equilibrium 3 H^4/(8 pi^2 m^2) needs about 3H^2/(2m^2)
  e-folds of crossings, more than any box holds (a box stops receiving noise after ln(N/4) e-folds):
  not testable on the lattice [JUDGEMENT].
- a turn: the delta-N value at leading slow-roll order, which our linear reference reproduces within
  0.75 per cent for the double-quadratic case (MF4); a published two-field spectrum with its
  parameters (double inflation of Polarski-Starobinsky, or a code paper's example) for a
  like-for-like comparison: [TO VERIFY], requested from kb (README, Requests).

## 6. Tests the implementation must pass (fixed now; processors unless said)

Common deck: paper B's quadratic case at 32^3-64^3 (`inputs/f9_sr32.athinput` family), field 2 as
stated per test, release core-v0.11 (or later) as baseline.

| Id | What | Pass if |
|---|---|---|
| M0 | `nfields` absent | 75 regression items byte-identical to the release |
| M1 | n = 2, field 2 massless spectator with chi_b = Pi_chi = 0 and its sources on | Khat, At kicks from field 2 exactly 0 (Pi_b,2 = 0); the inflaton sector (phi, Pi, K, At, chi) differs from the n = 1 run at second order only: rms difference / rms field <= 10 (rms dchi)^2 at every dump; draws of field 1 identical (dof 0) |
| M2 | M1's spectator: per-shell power at N_k + 3 against the realisation's own linear field from the mode file | within 1e-3 for k <= k_max/2 and 5e-3 at every shell (the scalar criteria of G1/A2) |
| M3 | cross-correlation phi-chi per shell (M1) | |r| < 3/sqrt(count) at 99 per cent of the shells |
| M4 | double quadratic, crossings before the turn inside the box (deck from `mf/twofield_ref.py`, parameters chosen so the turn lies 2-4 e-folds after the last crossing) | per-shell P_R after the turn against the paired linear reference within 1e-2; growth factor of P_R through the turn within 2 per cent of the reference's |
| M5 | constraints | H and M residual norms change by a factor 4 +- 10 per cent when field 2's mode scale is doubled (second order) |
| M6 | restart | exact (bytes) on one rank |
| M7 | one-point variance of the coarse-grained spectator against the lattice sum over crossed shells | within 3/sqrt(number of independent modes) |
| M8 (card) | M4 at 128^3 | as M4, plus the convergence of M4's per-shell error with resolution (64^3 to 128^3) at the order of the stencil or better |

## 7. Not specified here

A curved field-space metric; V_int's physics cases; the multi-field generalisation of noise level
2 (local coefficients); several MPI ranks; refinement. F7's estimator (bispectrum of zeta with the
extra field) is a separate item of `../PLAN.md` that starts after M4 holds.

## 8. Amendments after Track E's independent check of `core/multi-field` (2026-12-01, lead of E, batch 52)

Source: `../../mf_check/CHECK.md` section 4 (helper future/mf_check, batch 51a; runs named there). The wording of
sections 0-7 above is kept as it was; where it and this section differ, this section governs. Each amendment was
read against the check's runs and its derivation before acceptance; none was written by the lead.

- **A1 accepted (section 4, the slice).** The text of section 4 ("dphi_I and dPi_I of the geodesic slice ... using
  the adiabatic combination R ... for the metric") is withdrawn. The slice is the one with gt_ij = delta_ij,
  At_ij = 0 and Psi from the comoving density: Psi = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I],
  dphi_I = A_I - (Pi_I/H) Psi, dPi_I = B_I - (Pi_I'/H) Psi - (4 pi Pi_I/H) sum_J Pi_J A_J,
  dK = 12 pi sum_I Pi_I dphi_I, chi = chi_b (1 + 2 Psi), with A_I = W Q_I, B_I = (W Q_I)' (`../../mf_check/
  DERIVATION.md`). Reason: the single-field form Psi = -eps1 H a^2 (W R)'/k^2 with the adiabatic R leaves a
  first-order Hamiltonian residual 32 pi W Pi'_perp . Q on a turning trajectory; measured 0.20 of the first-order
  terms on the turning deck S2 against 1.6e-9 for the code's slice (runs E-20261201-192730-aee6734,
  E-20261201-192843-69d6fdb; three fields 0.051 against 1.9e-9, E-20261201-194211-9aa91f0) [VERIFIED by those runs].
  The term is the turn term of the standard multi-field equation for R' (R' sourced by the turn rate times the
  entropy perturbation) [BACKGROUND; locator in the kb TO VERIFY]. New test M9: odd part of H at t = 0 below 1e-6
  of the first-order terms on a deck turning at 0.1 H or more, and the slice per mode against the reference within
  1e-9.
- **A2 accepted (review B5, PLAN.md section 6 A-B5 (i)-(iii)).** New tests on a coupled, turning deck: M10 kick
  fields of every field and J at a dump against the synthesis from the code's `.modes` source column and the
  reference draws, 1e-10; M11 the `.modes` matrices against an independent integration from the mode file, 3e-4 at
  Courant 0.25 and falling by 16 +- 1 at half the step, with the control "M_IJ diagonal" at least 10 times further
  off after half an e-fold; M12 the cross power per shell against the expectation by a chi-square over shells
  (p > 0.01) and against the realisation's own within 1e-3 of sqrt(P_II P_JJ). A-B5 (ii) (the reference with
  u_I^alpha off-diagonal zeroed) is answered by the M4 sensitivity row of CHECK.md 2b (1.4 to 40 per cent).
- **A3 accepted (M1).** The M1 bound "rms difference / rms field <= 10 (rms dchi)^2" compared a relative difference
  with an absolute square and failed as written by a factor of about 7e6 on a code whose spectator acts at exactly
  second order (ratio 4.0000 on doubling, run E-20261201-200204-66ac14a). It stays on record as failed as written.
  New M1: (i) J = Pi_b,1 I_1 to rounding; (ii) two fields with the spectator's mode scale 0 against the single-field
  run within 1e-5 of the perturbation; (iii) with the spectator on, the difference to (ii) scales by 4.00 +- 0.05 on
  doubling the spectator's mode scale, at every dump from t = 1 on.
- **A4 accepted (M3).** "|r| < 3/sqrt(count) at 99 per cent of the shells" becomes a chi-square over shells with
  p > 0.01 (also review B5 (iv)).
- **A5 accepted (M5).** M5 names its deck (coupled and turning: S2 or M4), splits odd and even parts by the signs of
  the mode scales, carries the negative control noise_pi_sign = -1 (odd H above 0.1 of the terms) and the
  per-quantum-mode split by the four sign combinations of noise_mode_scale_1, _2; noise_mode_scale_<alpha> must be
  in the deck (the command line cannot add it on a fresh start).
- **A6 accepted (M7).** Against the realisation's own lattice sum within 1e-3 (review B5 (v), as T10 of the tensor
  sector, with the lattice mode functions named); against the expectation the box-to-box scatter is stated, not
  3/sqrt(N).
- **A7 accepted (M4).** The reference is the paired realisation; 64^3 on processors costs about 4 h on one core, so
  M4's resolution leg is M8 on a card.

First runs once `core-v0.12` exists (lean dump only at 256^3 and above, decision 0063 item 5):
- F12: M8 on the card (M4's double-quadratic turn deck at 64^3 and 128^3, one seed each, the paired reference;
  about 0.1 card-h), then M9-M12 on the release processor build (the check ran them on the branch); the 256^3 x 4
  seeds turn runs (2.8 card-h, lean dump) only after M8's resolution leg holds.
- F7: nothing on cards first. F7-a (estimator on synthetic maps) and F7-b (G3 maps) need no new release; F7-c
  (an extra-field f_NL with a known delta-N value) waits for its analytic case and locator (kb request, PLAN.md F7
  [TO VERIFY]) and for M8; its first run is a 32^3 processor deck with the estimator on it.
