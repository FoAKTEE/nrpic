# Journal of the source item kick-family (core, batch 64, 2026-12-02)

Branch `core/kick-family` (from `origin/core/kick-order2` at 5b5772ca3, merged with main at
30b62c0ad). Worktree `wt/core-s5`. Decision 0074 item 2(a), decision 0069 item 2. Papers
(read-only, `kb-data/raw/arxiv/`): P0 = arXiv:2401.08530
(`2401.08530/v2/src/Stochastic_Inflation.tex`), P1 = arXiv:2512.14649
(`2512.14649/v2/src/PRD_v2.tex`). Labels [VERIFIED] (read at the locator or measured in the
run named), [BACKGROUND], [JUDGEMENT], [TO VERIFY]. Notation and equation numbers (1.1),
(3.3), (4.1), (8.1) are those of `tracks/core/interfaces/kick_second_order.md`.

## Entry 0 (06:11 to 06:25 PST): state, what was read

No pause flag. The slot stood on `core/faces-finder` (clean); branch created with `git switch
-c core/kick-family origin/core/kick-order2`, upstream unset, `git merge --no-edit main`
(merge commit bf4c10cb5). Read: `kick_second_order.md` (all), `scalar_field_kick2.cpp` (all),
Track E's `kick2/check/CHECK.md` (part 5) and `kick2/dn_pairs/README.md`, decision 0074, P0
lines 486 to 522 and 640 to 722, P1 lines 100 to 116, 323, 392 to 394, 487, 503, 783 to 791,
`scalar_field_noise.cpp` 554 to 905 (background, shell factors, synthesis, stage, Kick),
`scalar_field_rhs.cpp` 135 to 155 (the kick of Pi), the task order in `scalar_field.cpp` 191
to 220 (SF_Kick runs after SF_CalcRHS and Z4c_CalcRHS and before SF_ExplRK, so a correction
may be added to the right-hand side of Pi from `Kick2Apply`).

## Entry 1 (06:25 PST): DERIVATION, before any code

### 1.1 The family

A stage adds the first-order kick s = (sPi, sK, sA_ij) to the right-hand sides of (Pi, Khat,
At_ij) and nothing to (phi, chi, gt_ij). On a state with first-order perturbations the
constraints of the diagnostic then change at the rates J_H, J_a of (3.3), which are of
second order. Let c = (cphi, cPi, cchi, cK, cA_ij, cg_ij) be second-order additions to the
kick. The constraints are linear in the increments with the operators of the background
(section 4 of the interface text; error third order):

    dH/dt   = J_H + (4/3) K cK - 16 pi (Pi cPi + V'(phi) cphi) + 2 lap cchi + chi_b d_i d_j cg_ij
    dM_i/dt = J_i + d_j cA_ij - (2/3) d_i cK + 8 pi Pi d_i cphi                           (F0)

(S_i = -Pi d_i phi, so a second-order cphi enters M with the background Pi; a second-order
cPi multiplies d_i phi, first order, and enters M at third order only; cchi and cg_ij do
not enter M: the p2 terms of section 2 cancel.) Asking both rates to vanish gives four
equations.

Kicks of the momenta only (cphi = cchi = cg_ij = 0, the structure of both papers: P0 writes
sources into the equations of K, K~_ij and Pi and none into the definitions of the momenta,
lines 650 to 674; "numerous null RHS in equations that encode either field definitions or
constraints", line 690 [VERIFIED]). Seven functions (cPi, cK, five of cA_ij), four equations.
General solution, with f(x, t) an arbitrary second-order scalar function:

    cPi   = f
    cK    = -(3/(4 K)) (J_H - 16 pi Pi f)                                                 (F1)
    cA_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W + cTT_ij,
            D_j cA_ij = -J_i[with sPi + f, sK + cK]      (the solve (8.1), unchanged)

cTT_ij transverse and trace-free, free (two functions), set to zero in every member here.
The vector part of cA is fixed by the transverse part of J_i, the scalar part of cA by the
longitudinal part once cK is known. The box mean of J_i is reached by no member.

Members (lambda = 16 pi Pi f/J_H, the share of the Hamiltonian part that goes into Pi):

| name | f | cK | what it is |
|---|---|---|---|
| `k` (= `true`, exists) | 0 | -(3/4) J_H/K | all of J_H into the expansion rate; lambda = 0 |
| `pi` | J_H/(16 pi Pi) | 0 | all of J_H into the field momentum; lambda = 1; needs Pi != 0 |
| `flow` | -J_H (K Pi - V')/(16 pi Pi V') | -(3/4) J_H Pi/V' | (cK, cPi) = (dK/dt, dPi/dt) of the cell's own Friedmann flow times dtau, dtau = -J_H/(16 pi Pi V'); this is member (b) of Track E's CHECK.md part 5; lambda = 1 - K Pi/V' = d/(d + 3), d = (dPi/dt)/(H Pi); needs V' != 0 and Pi != 0 |
| `time` | d(sPi dt_N)/dt, dt_N = dN/(alpha H_b) | from (F1) | the kick of Pi applied at the cell's own number of e-folds: equation (N) of 1.2 |

Steps for `flow`. The homogeneous cell obeys dPi/dt = K Pi - V', dK/dt = K^2/3 + 4 pi (2 Pi^2 -
2 V) = 12 pi Pi^2 on the constraint (2/3) K^2 = 16 pi (Pi^2/2 + V) (`scalar_field_noise.cpp`
618 to 628 [VERIFIED]). A shift of BOTH momenta and coordinates along the flow by dtau
keeps the constraint (it is the same solution at another time), so (4/3) K dK/dt - 16 pi Pi
dPi/dt = 16 pi V' dphi/dt = 16 pi V' Pi; a shift of the momenta alone changes H by that
times dtau. Hence dtau = -J_H/(16 pi Pi V'), cK = 12 pi Pi^2 dtau, cPi = (K Pi - V') dtau;
check: (4/3) K cK - 16 pi Pi cPi = -J_H K Pi/V' + J_H (K Pi - V')/V' = -J_H. In slow roll K Pi
= V' up to d/3, so `flow` tends to `k`; where the potential is flat (ultra slow roll, d ->
-3) lambda diverges: the member is singular at V' = 0 and large near it.

The wider family (kicks of phi, chi, gt_ij allowed) is larger by more than it looks: cchi
enters (F0) only through its Laplacian, so at leading order in gradients a second-order
kick of the conformal factor is unconstrained, and it IS a second-order curvature
perturbation (zeta = delta N = -(1/2) delta ln chi on the final slice). The constraints
alone therefore leave the second-order zeta entirely free; what forbids cchi is the
long-wavelength system (1.2, step L2), not a constraint. The neutral direction of the wider
family is the shift of the whole cell along its flow, (cphi, cPi, cchi, cK) = d/dt(phi, Pi,
chi, K) dtau: at leading order in gradients it is the residual time reparametrisation of
the synchronous gauge. Modulo it, `flow` is the kick (cphi, cchi) = -(dphi/dt, dchi/dt)
dtau of the coordinates with the momenta left alone.

### 1.2 Does the long-wavelength system select a member?

The system the two papers start from [VERIFIED at the lines]:

- P1 (SIeq), lines 102 to 110, "formulated in the uniform efolds gauge ... patches of the
  universe are then evolving independently": d phi/dN_b - pi = Sigma_phi; d pi/dN_b + (3 -
  eps1) pi + V'/H^2 = Sigma_pi; H^2 = V/(1 - pi^2/(6 M_Pl^2)); all quantities of the cell
  ("^>"), the Sigma from the linear modes with dW/dN_b.
- P0 (SImine), lines 704 to 713, the same limit of its own equations, "choosing t as the
  background efolding N_b ... alpha^> is given by the Hamiltonian constraint in the long
  wavelength limit": d_t Pi = -3 Pi - V'/H^> + (1/H) S_Pi; Pi = H^> d_t phi (no source);
  H^>^2 = V/(1 - (d_t phi)^2/(6 M_Pl^2)). The source carries the BACKGROUND H, the drift
  the cell's H^>.

Three properties, used below:
(L1) the expansion rate of a cell is a function of its (phi, Pi): it is not an independent
     variable and has no kick of its own;
(L2) the clock is the number of e-folds: every cell is kicked at equal N, and N (the
     conformal factor) receives no kick;
(L3) the kicks act on the field and its momentum (P0: on the momentum only) with
     amplitudes that are functions of N_b alone and linear in the Gaussian amplitudes.

Assumptions of what follows: (A1) leading order in gradients at the time of the kick; (A2)
At_ij and the gradient energy of a cell neglected (P0 line 506: "considered higher order in
the gradient expansion"); (A3) amplitudes from the global background (P1's levels 0 and 1;
at level 2 the coefficients are local and (L3) reads differently); (A4) zero shift in both
slicings, so the cells of the code and of the long-wavelength system are the same world
lines at leading order.

Step 1, from (L1). In the code's variables the cell's Friedmann constraint is the
Hamiltonian constraint without its gradient and At terms, (2/3) K^2 = 16 pi (Pi^2/2 + V).
A kick (sPi + cPi) of the momentum of a cell whose state is (K_b + K1, Pi_b + Pi1) then
forces the kick of K: (4/3) K (sK + cK) = 16 pi Pi (sPi + cPi), that is

    cK = -(3/(4 K)) (J_H^0 - 16 pi Pi cPi),     J_H^0 = (4/3) K1 sK - 16 pi Pi1 sPi          (S1)

(the first-order part is the papers' sK = -eps1 I_R = 12 pi Pi_b sPi/K_b: the code's sK IS the
slaved kick, linearised). (S1) is (F1) without the term -2 At^ab sA_ab of J_H. Every member
obeys it, so (L1) alone selects nothing; what it says is that the free function is not
"where the Hamiltonian part goes" but "what the second-order kick of the field momentum
is": K never carries a kick of its own.

Step 2, from (L2). cchi = 0. Every member of (F1) obeys it; the wider family of 1.1 is
excluded at leading order.

Step 3, from (L3) with (L2): the selection. The long-wavelength system gives the cell the
kick (S_Pi/H_b)(N) dN when its own scale factor is e^N. The code's slices are slices of
equal proper time (geodesic slicing, P1 line 503), on which the cell x has N_loc(x, t) =
N_b(t) + dN(x, t), dN = -(1/2) delta ln chi, first order. Per unit coordinate time the
long-wavelength kick of that cell is (dN_loc/dt) (S_Pi/H_b)(N_loc); the code applies sPi(t)
= alpha S_Pi(N_b(t)). With dt_N = dN/(alpha H_b), the time by which the cell is ahead of the
background (N_b(t + dt_N) = N_loc), and d(dt_N)/dt = (H_loc - H_b)/H_b + eps1 dN:

    f_N = sPi(t + dt_N) (1 + d(dt_N)/dt) - sPi(t) = d/dt [ sPi dt_N ]                        (N)

to second order. More generally, if the linear kick is taken simultaneous on the slices of
any time function displaced by a first-order dt_T(x, t) from the code's, f_T = d(sPi
dt_T)/dt: the free scalar function of the family, at leading order in gradients, is the
choice of the slicing on which the papers' first-order kick is simultaneous.

ANSWER. (i) The long-wavelength system does select: K is slaved (S1), chi is not kicked,
and the second-order kick of the momentum is fixed by the slicing of simultaneity. (ii) It
selects `k` (f = 0) if the kick is simultaneous in proper time, which is how both papers
write their full equations (sources as functions of t on the slices of the run: P0
(CoarseGrainedADM), lines 650 to 674; P1 line 503, k_sigma(t)), and it selects `time` (f =
f_N) if the process is the one of (SIeq)/(SImine), kicked at equal e-folds. Both readings
are in the papers; they agree at first order (P0 lines 694 and 695: "evidence of small-gauge
invariance of our equations at first order"; "the gauge-invariance of the fully non-linear
equations is less obvious") and differ at second by the total derivative (N). (iii) `pi`
and `flow` are selected by no slicing: f = J_H^0/(16 pi Pi) = sPi (K1/K - Pi1/Pi) is not d(sPi
dt_T)/dt for a dt_T that is a function of the state (it would need dt_T = (1/sPi) int sPi
(K1/K - Pi1/Pi) dt, non-local in time and singular at the zeros of the kick field). They are
solutions of the constraints that treat the kick of K as given and slave the matter to it,
the reverse of (L1). (iv) So the preference is not between "into K" and "into Pi": with the
papers' linear noise the pair {`k`, `time`} brackets what the long-wavelength system
allows, and `pi`, `flow` bracket what the constraints alone allow.

What stays free beyond leading order in gradients: (a) the share of the shear term -2 At^ab
sA_ab of J_H between K and Pi (the long-wavelength system has no At_ij); (b) the two
transverse-traceless functions (no tensors in it); extending `time` to sA_ij would give d(sA_ij
dt_N)/dt, which has a transverse-traceless part and would fix them, an extension the
long-wavelength system does not license [JUDGEMENT]; (c) terms with d_i dt_N (the threads
of the two slicings differ at first order in gradients). And (A1) is not a small parameter
in the runs: the decks kick at noise_sigma = 1.0, k = a H
(`tracks/E-stoch-inf/kick2/dn_pairs/inputs/usr_prod_k2.athinput` on origin/track/E-stoch-inf
[VERIFIED]), where the dropped terms are of relative order sigma^2 = 1. The selection is
therefore exact only in the limit sigma -> 0 the papers' long-wavelength system assumes.

What a run could refute. (R1) Response: at leading order in gradients zeta of a cell
changes, between two members, by int dt (f_1 - f_2) G(t), G = dN_end/dPi of the cell's flow;
members with the same f have the same zeta. `k` against the first-order kick (f = 0 in
both; they differ by a Hamiltonian residual in K that decays as a^-6): no change; measured
by Track E, 1.28e-4 of the skewness (run E-20261202-124925-ab2a243). A change of the
skewness between `k` and "absent" as large as between `k` and `pi` would refute (S1) as
the leading-order statement. (R2) Size: for `pi`, f = sPi (K1/K - Pi1/Pi) with Pi1/Pi of the
size of the curvature perturbation of the modes that have just entered (the kick itself
puts it there), so the change of zeta is O(1) x zeta(entering) x zeta(entering), not
suppressed by slow roll; for `time`, int f_N G dt = -int sPi dt_N (dG/dt) dt and dG/dt = -d H G
in slow roll (G = 1/(3 Pi)), so the change is O(d) x zeta^2, of the size of the intrinsic
second-order term. Hence |Delta(statistic)| of `pi` >> of `time` >> of `k` relative to
"absent" is predicted (numbers in the prediction of the dn_pairs run, entry 3). `time`
moving the skewness MORE than `pi` would refute the estimate. (R3) Every member must leave
the first order and the transverse-traceless second order alone and remove the same
constraint residual; a member whose even M or H differs from the others' beyond rounding
would refute (F1).

### 1.3 What each member does

- Box mean. <M_a> is touched by no member (section 8.1 of the interface text; to be tested:
  equal to four digits in every member). <H>: every member removes the kicks' part. The mean
  of the correction itself differs: `k` has <cK> = -(3/4) <J_H/K> (the mean expansion rate
  takes up the energy of the kicked modes) and <cPi> = 0; `pi` has <cK> = 0 and <cPi> =
  <J_H/(16 pi Pi)> (the mean field velocity does: the mean field then reaches a given value
  at another time, a second-order shift of the mean number of e-folds); `time` has <f_N> =
  d<sPi dt_N>/dt, the correlation of the kick with the cell's e-fold lead, which integrates
  to zero over the entry of a mode.
- First order: nothing in any member (every correction is even under the sign flip of the
  amplitudes). To be tested on the odd parts of a pair, member against member.
- Transverse-traceless second order: nothing (cK is a trace, cPi a scalar of the matter,
  cA longitudinal; they reach the TT part of gt_ij through products with first-order
  fields, third order). To be tested: even TT part equal within the rounding level (1e-3
  relative, as Q3).
- Second-order scalars: K at order one between `k` and `pi` (the kick of K differs by the
  whole of cK, which is what made the factor 13 of Q4); phi and Pi at order one between
  `pi` and `k` (cPi against none); chi (the curvature perturbation) follows from the
  different momentum through the expansion history.

### 1.4 Implementation plan (written before the code)

Values of `<scalar_field> noise_kick_consistent`: `true` and `k` the existing member
(arithmetic untouched: the existing kernel stays as it is, in an else branch), `pi`,
`flow`, `time`; `false` or absent: off. New file `scalar_field_kick2_family.cpp`: the
option's value and the load kernel of the other members (kernel (1) of `Kick2Apply` with f
and cK of (F1); cPi added to the right-hand side of Pi; sPi + f in the momentum operator);
the momentum operator, the transforms and the solve are shared. `time` needs d(sPi)/dt:
the lockstep data y0 and its derivative yrhs exist at every stage; the shell factors and
the kick factor are functions of y, so their time derivative is the directional derivative
along yrhs, taken as a central difference of `NoiseModeRHS` at y0 +- h yrhs (h = 1e-4/H_b),
one more synthesis with the differenced shell factors into a second field array, then
`NoiseModeRHS(y0)` again restores the factors of the stage bit for bit. `time` at
noise_level = 0 only (at level 1 the background is the box mean, not part of y). Hooks in
shared files: `scalar_field_kick2.cpp` (the value parser in `Kick2Init`, the branch around
kernel (1)), `scalar_field.hpp` (declarations), `CMakeLists.txt` (one line).

## Entry 2 (06:25 to 06:45 PST): source, a first finding of the smoke tests, PREDICTIONS of the member tests

Source: `athenak/src/scalar_field/scalar_field_kick2_family.cpp` (new: `Kick2Member`, the
value of the option; `Kick2FamilyLoad`, step (1) of `Kick2Apply` for the members pi, flow,
time; `Kick2TimeDerivative`). Hooks: `scalar_field_kick2.cpp` (the call of `Kick2Member` in
place of `GetBoolean` in `Kick2Init`; the branch `if (k2_member != 0) { Kick2FamilyLoad(); }
else { <the existing kernel, untouched> }`), `scalar_field.hpp` (seven lines after the
declarations of the option), `CMakeLists.txt` (one line). A report line of its own for the
members (`rms f`, `rms d(sPi)/dt`) before the existing one.

Unregistered smoke tests in `scratch/core/tmp/kf_smoke/` (four cycles, both sectors, each
member): all run. FINDING, not predicted: with the member `time` as planned in 1.4 (dN of a
cell against the lockstep background, dN = (2/p) ln chi - ln a_b) the correction cK was 9.3e-11
in the first stage and 8.1e-8, 3.5e-9 in the next two (member k: 1.1e-10, 3.5e-11, 6.8e-11). A
diagnostic line showed rms dN = 4.8e-7 in the first stage of every step and 3.7e-3, 1.3e-4,
1.0e-3 in the others: at an intermediate stage of the low-storage Runge-Kutta scheme ln a of
the lockstep data (integrated as ln a) and of the mesh (integrated as chi) differ by O((H
dt)^2) = 2e-3, uniformly, four orders above the first-order dN. Changed before any registered
run: dN and the expansion rate of a cell are taken against the box means of the SAME stage
(`MeshMeans`), which differ from the background at second order, so f changes at third; cK of
`time` is then 9.3e-11, 4.3e-11, 5.2e-11, of the size of member k's in every stage.
[VERIFIED in the smoke runs; they are not registered and no number of them is used below.]

Predictions (scripts `tracks/core/analysis/kick_family/kf_runs.py`, `kf_read.py`,
`kf_dsdt.py`; 32^3, the deck and mode files of the kick-order2 tests; "k" is the value
`true`):

- U1, the time derivative of the kick (run S_time_P, a dump with I_R at every cycle): the rms
  of d(sPi)/dt that the code reports at t = 2 dt over the rms of the five-point difference
  of fpi I_R of the dumps of cycles 0 to 4 is within 2e-3 of 1 (truncation of the five-point
  formula (s H dt)^4/30 = 1e-4 with sharpness s = 5; of the three-point one 1e-2). Refuted
  (the derivative is wrong) outside [0.98, 1.02].
- B1, bytes of the existing member: B_true_P has every field of all 13 dumps identical to
  B_old_P (the executable of core/kick-order2, `core_kick-order2b/athena_cpu`), and B_k_P to
  B_true_P. If not: the branch changed the compiled arithmetic of the existing kernel and the
  hook has to be restructured.
- B2, restart: RB_<m> (continued from the restart file of t = 0.5) writes the dumps of RA_<m>
  value for value, m = pi, flow, time (no member has a state: the time derivative comes from
  the lockstep data, which the restart file holds).
- B3, MeshBlocks: M8_<m> (eight blocks of 16^3) against RA_<m>: every field identical for pi
  and flow; for time NOT identical, because its box means are sums in another order: largest
  difference of any field below 1e-11.
- C1, the constraints: (a) the rms of the even M_a without its box mean of every member is
  within [0.8, 1.25] of member k's at every dump from t = 0.5, and against the pair without
  the option at most 0.25 at t = 0.54 and 0.1 from t = 1.0 (Q12: 0.219, 0.029); (b) the box
  mean of the even M_a is the same in every member and without the option to three digits;
  (c) the rms of the even H without its mean is within [0.8, 1.25] of member k's from t = 0.5.
  Refuted: a member with twice member k's even M_a or H at a dump from t = 0.5, or a box mean
  off by more than 1 per cent. (d) Scalar pairs S_<m> against the source-free propagation of
  their slice residual (`k2_scalar.py`, as Q5), without box mean: correlation >= 0.95 and rms
  ratio in [0.85, 1.15] at 0.1 <= t <= 1.0 for pi, flow, time. (e) Tensor sector alone, T_pi_P
  (`k2_tensor.py --no-kicks --demean`, as Q1): correlation >= 0.95, ratio in [0.85, 1.15] at
  t = 0.54 and 1.03.
- C2, first order: the odd parts of phi, Pi and gt_xy of every member equal member k's within
  1e-8, those of K and chi within 1e-7 (Q5: K at 1.3e-8, the rounding of K = -3).
- C3, transverse-traceless second order: the TT part of (even gt_ij of the member - even
  gt_ij of k) is at most 1e-3 of the TT part of the even gt_ij (rounding; Q3: 0.9e-4 to
  1.9e-4), while the whole difference of the even gt_ij is at least ten times its TT part.
- C4, second-order scalars against member k, rms(even X_m - even X_k)/rms(even X_k) at
  t = 0.98: pi: K above 0.5 (k carries all of cK, pi none), phi and Pi above 0.05; time: phi,
  K and chi between 1e-4 and 1, each below pi's; flow: 0.03 to 0.13 of pi's value for K (lambda
  = d/(d + 3) = 0.063 at the start of this deck, where the smoke run had cK(flow)/cK(k) =
  0.937). Tensor sector alone: T_time equals T_true within 1e-9 in even K (the scalar kick is
  off, so sPi = 0 and f = 0); T_pi has an even K of the size of the run without the option
  (below 0.3 of member k's at t = 0.54, where Q4 had a factor 13) and an even Pi that member k
  does not have (more than ten times k's).
- C5, box means against the pair without the option (reported; loose prediction): the mean
  of Pi moves in pi by more than ten times what it moves in k; the mean of K moves in k and
  less than a third of that in pi.
- R1, regression: 75 of 75 items identical with `.work/build_cpu_v12` (option absent: nothing
  of the new file runs).

## Entry 3 (06:50 PST): the delta-N measurement, PREDICTIONS before the runs

Outcome R1 first (it ended while this was written): REGRESSION PASS, 75 of 75 items identical
with `.work/build_cpu_v12` (run core-20261202-143746-4c5ce3a, 2 cores, 480 s). Held.

Set-up. Track E's list and reader of `kick2/dn_pairs` read through git at 0069a815a
(origin/track/E-stoch-inf): the G3 inflection deck at 32^3, band |n| <= 8, seeds 20262000 +
i, mode amplitudes +-1 at identical random numbers. Own copies: `kf_dn_list.py` (the list
with the member as an override), `kf_dn_run.py` (runner), `kf_dn_read.py` (Track E's reader
with the module directory from the environment and the fixed axis range dropped; its
modules g3/, zeta/, repro/figs/figures/, ladder/scripts, noise/ref and python/ of that commit
are a `git archive` snapshot in `scratch/core/tmp/E_snapshot_0069a815a/`), decks
`inputs/usr_prod.athinput`, `inputs/usr_prod_k2.athinput` (copies). The members without the
option are Track E's own runs (E-20261202-124925-ab2a243, fp<i>, fm<i>), linked beside mine;
its members with the option (op<i>, om<i>) are member k. An unregistered try of the reader
copy on that run gave Track E's stored values of seed 0 digit for digit; it is repeated
registered below (D0).

What the measurement can show. zeta of a cell changes between two members by int (f_1 - f_2)
G dt, G = dN_end/dPi (entry 1, R1). This deck is not in slow roll: an unregistered try of
`kf_predict.py` gave eps2 = +0.43 at the start, -1.5 at t = 2.2 and -6 from t = 3.7 to 6
(eps1 falls from 2.4e-2 to 1e-12), and Pi G = dN_end/dln Pi = -15 at t = 0 growing in size to
-1e4 at t = 2.1: the ultra-slow-roll phase amplifies a momentum perturbation of the band's
modes by that much. So the first-order zeta is |Pi G| times dPi/Pi, and a second-order kick
of relative size (dPi/Pi)^2 moves zeta by zeta^2/|Pi G|: every member's change of the local
coefficient a_zeta is suppressed by 1/|Pi G|, as the intrinsic a_zeta = 6.76e-3 of the run
without the option already is (Track E). And the e-fold lead dN of a cell on a slice of
equal proper time is NOT zeta: it is the time integral of dH, of order eps1 dPi/Pi (in de
Sitter all cells expand alike), so dt_N of the member time is smaller than zeta/H by eps1/|Pi
G|. (Entry 1 said `time` would move the statistic by O(d) zeta^2 "of the size of the
intrinsic term"; that used dN = zeta, which holds on the comoving slice, not on the slice of
equal proper time from a flat start. Corrected here, before any run.)

Predictions at the reading time N_f (table map), paired differences against "absent":
- D0: the reader copy returns Track E's stored a_zeta(off) = 6.7575e-3 and Delta a_zeta(k) =
  +8.656e-7 +- 0.075e-7 (8 seeds) from Track E's own run directory.
- D1: first order: odd parts of zeta, phi, chi of pi, flow, time equal those without the
  option within 1e-6 of their rms (k: 1.8e-8).
- D2: with my executable k/op000 has the dumps of Track E's op000 and absent/fp000 those of
  its fp000, value for value.
- D3 (pi): |Delta a_zeta| between 1e-4 and 5e-2, that is 100 to 60000 times member k's and
  0.015 to 7 times a_zeta(off). Refuted below 1e-5 (then 1/|Pi G| is not the scale) or above
  0.2.
- D4 (time): |Delta a_zeta| between 1e-7 and 3e-3 and below |Delta a_zeta(pi)|. Refuted if
  above pi's.
- D5 (flow): lambda = 1 + 3 H Pi/V' is 0.063, 0.02, -0.34 at t = 0, 1.5, 2.2 while the band
  enters, so |Delta a_zeta(flow)| <= 0.35 |Delta a_zeta(pi)|; it diverges later (-3.3 at t =
  3, -1e3 at t = 4.5) where the kicks are over (tails of the window, exp(-10 dN)): no stop
  for a non-finite correction, no visible effect of the late divergence.
- D6: variance of zeta: relative change below 1e-3 for every member; excess kurtosis change
  below 1e-3; tail counts beyond 2 and 3 standard deviations change by at most 5 cells of
  32768 for pi and by none for time.
- D7 (the bracket): max over members of |Delta skewness| = 6 sigma |Delta a_zeta| is pi's,
  between 4e-5 and 2e-2 (skewness without the option 2.687e-3): the family's bracket on the
  skewness is between 1.5 per cent and 7 times the skewness itself. The calculation
  `kf_predict.py` (linear response of the separate-universe flow to pairs of kicked modes;
  registered before the runs are read) sharpens D3 to D5 to a number each.

### Entry 3b (06:54 PST): the prediction as numbers, before any delta-N run is read

`kf_predict.py` (run core-20261202-145333-086be0e; the script was rewritten twice before
this run: a first version with frozen modes injected a purely adiabatic first-order kick
and gave Delta a of order +-10, an artefact; the registered version integrates the code's
mode functions from the mode file). Its first-order zeta has the variance 1.585e-3 (rms
0.0398) against the measured 4.413e-3 (rms 0.0664, Track E): the model leaves out what the
initial slice already holds of the lowest shells, so it is trusted to a factor 3.

| member | Delta a_zeta against "no second-order kick of Pi" | of which shells more than 0.5 e-folds apart | Delta skewness (model sigma) |
|---|---|---|---|
| pi | +2.95e-4 | +3.4e-5 | +7.0e-5 |
| flow | -1.01e-4 | -2.0e-5 | -2.4e-5 |
| time | +2.34e-6 | +1.1e-6 | +5.6e-7 |

Sharpened predictions (they replace the brackets of D3 to D5, which they lie inside):
- D3': Delta a_zeta(pi - absent) = +3e-4, between +1e-4 and +9e-4 (positive); with the
  measured sigma the skewness moves by +1.2e-4 (between +4e-5 and +3.6e-4), 1.5 to 13 per
  cent of the skewness 2.687e-3.
- D4': Delta a_zeta(time - k) = +2.3e-6, between +0.8e-6 and +7e-6; against absent it adds
  to member k's +8.7e-7 (which is beyond this leading order).
- D5': Delta a_zeta(flow - absent) = -1e-4, between -3e-4 and -0.3e-4 (negative, a third of
  pi's size with the other sign: lambda < 0 where the kicks weigh most).
- Most of the effect is between shells that enter within half an e-fold of each other (89,
  80 and 51 per cent for pi, flow, time): it is not of the local shape, so the slope a_zeta
  catches it only in part and the per-seed scatter of Delta a_zeta is expected larger than
  member k's 2.5 per cent.
So the bracket of the family on the skewness is predicted at about 5 per cent (pi), and the
pair {k, time} that the long-wavelength system allows at 1e-3 of it. A measured |Delta
a_zeta(pi)| above 3e-3 or below 3e-5 refutes the separate-universe response as the
leading-order description at this band (kicks at k = a H).

## Entry 4 (06:57 PST): U1 failed as written; prediction U1b

U1 (run core-20261202-145549-d16bdbc; a first registered try, core-20261202-145537-c81f8b8,
failed on a key of my reader): the code's rms of d(sPi)/dt at t = 2 dt is 3.38222e-5, the
five-point difference of the dumps gives 3.41445e-5 (ratio 0.9906), the three-point one
3.38702e-5 (ratio 0.9986); the two differences differ from each other by 1.7 per cent of
their rms. Failed as written (0.9906 is outside 1 +- 2e-3), not refuted (inside [0.98,
1.02]). My error estimate of the five-point formula was too small: the kick holds W'' of a
tanh window of sharpness 5, which varies over 1/(2 s H) = 0.1, two steps of dt = 0.049, so
the test cannot resolve one per cent at this step. U1b, before it runs: the same deck at a
quarter of the step (cfl 0.0625, dt = 0.0123, a dump at every cycle to t = 0.08): the
three-point and five-point differences then agree within 2e-3 of their rms (they differ by
1.7e-2 now; a factor 16 for the three-point error), and the code's rms is within 2e-3 of
the five-point one. Refuted (the derivative of the code is off by a per cent) if the ratio
stays outside 1 +- 5e-3 while the two differences agree to 2e-3.

## Entry 5 (07:00 PST): OUTCOMES of the member tests; U1b; the card check written before it runs

Runs: members core-20261202-143755-7f102e0 (35 cases, 3 cores, 16 min), reading
core-20261202-145435-eda3476 (figure `analysis/kick_family/fig/fig_kf_members.png`, looked
at: the four members lie on one curve in even M_a and even H, the run without the option
stays an order above; the changes of the second-order scalars against k are lines well
apart; first-order changes at 1e-8, the transverse-traceless change is one curve for all
three members), constraints and U1 core-20261202-145549-d16bdbc, U1b
core-20261202-145707-d49ebac.

| Prediction | Outcome | Verdict |
|---|---|---|
| R1 regression | 75 of 75 identical with `.work/build_cpu_v12` (core-20261202-143746-4c5ce3a) | held |
| B1 bytes of the existing member | B_true_P against B_old_P (executable of core/kick-order2): 13 of 13 dumps with every field identical, 26 of 26 mode files; B_k_P against B_true_P the same | held |
| B2 restart | RB against RA: 2 of 2 dumps and 4 of 4 mode files identical for pi, flow, time | held |
| B3 MeshBlocks | M8 against RA: pi, flow 5 of 5 dumps identical; time 1 of 5 identical, largest difference of any field 2.1e-13 (bound 1e-11) | held (the box means of `time` are sums in another order, as predicted) |
| C1(a) even M_a without box mean | the four members agree to four digits at every dump (t = 0.54: 2.992e-12, 2.991e-12, 2.992e-12, 2.992e-12 for k, pi, flow, time; 1.03: 5.988e-13, 5.987e-13, 5.988e-13, 5.988e-13); against the pair without the option 0.219 at t = 0.54, 0.029 at t = 1.03 | held |
| C1(b) box mean of the even M_a | the same to five digits in the four members and without the option (-1.3135e-12 at t = 0.54, -1.9781e-12 at t = 1.23) | held |
| C1(c) even H without mean | the four members agree to four digits (1.455e-12 at t = 0.54, 5.59e-13 at 1.03; without the option 1.67e-11, 1.20e-11) | held |
| C1(d) scalar pairs against the source-free propagation of the slice residual | pi, flow, time: rms ratio 0.9934 to 1.0000 and correlation 0.9935 to 1.0000 at the fourteen times 0 <= t <= 1.26 | held |
| C1(e) tensor sector, pi | t = 0.54: correlation 0.9985, ratio 0.9986; t = 1.03: 0.9849, 0.9854 (later the known excess of the mesh: 0.31 at 1.52) | held |
| C2 first order | odd parts against k at 0.15 <= t <= 1.23: gt_xy at most 2.8e-10, phi 4.3e-9 (pi), 8.3e-10 (flow), 1.2e-10 (time); K at most 1.0e-8, chi 2.3e-9; **Pi of member pi 1.3e-8 to 2.2e-8** (flow 2.1e-9, time 7.7e-10; the pair without the option against k: 7.5e-10) | held for phi, gt_xy, K, chi; failed as written for Pi of pi (bound 1e-8): the odd part of Pi changes at third order, a second-order kick of Pi times a first-order field, largest in the member that puts everything into Pi |
| C3 transverse-traceless second order | TT part of the difference of the even gt_ij over the TT part of the even gt_ij: 1.6e-3 at t = 0.15, 9.5e-4 at 0.25, falling to 2.4e-4 at 1.23, the same three digits for pi, flow, time and for the pair without the option; in absolute terms 2.9e-16 to 5.6e-16 (rounding of gt_ij = 1); the whole difference is 100 to 13600 times its TT part | failed as written at the first dump (1.6e-3 against 1e-3, on a TT part of 1.8e-13); held from t = 0.25; the refutation (a TT change beyond rounding) not met |
| C4 pi | even K 0.73 to 3.96 of k's (2.85 at t = 0.93); even phi 29 to 91 times k's; even Pi 6 to 104 times | held (the size of phi and Pi far above the bound: member k has almost no second-order phi) |
| C4 time | even K 0.04 to 0.31, chi 0.05 to 0.37, below pi's at every dump; **even phi 31 falling to 1.8 times k's** (5.8 at t = 0.93) | K, chi held; phi failed as written (bound 1): k's even phi is 1e-14 to 4e-13, any kick of Pi dwarfs it |
| C4 flow | even K 0.064 of pi's change at every dump (0.0581/0.9095 to 0.2529/3.955), phi 0.063 to 0.065, Pi 0.055 to 0.065 | held: the value is lambda = d/(d + 3) = 0.063 of this deck, so flow = k + lambda (pi - k) at second order while lambda is constant |
| C4 tensor sector | T_time equals T_true in every printed digit; T_pi: even K 1.10 times k's at t = 0.54, 3.3 at 1.03, 4.4 at 2.01; even Pi 5.7e-12 against 1.3e-14 | time held; **pi's even K failed** (predicted below 0.3 of k's): with the constraint kept, K follows the changed momentum through the evolution; it is small only when the constraint is violated (option absent) |
| C5 box means against the pair without the option | mean Pi: k -6e-14, pi -2.1e-11 (330 times), flow -1.3e-12, time -2.1e-12 at t = 0.15 falling to -1.4e-13 (the total time derivative); mean K: k -5.0e-12 from t = 0.34 on, **pi -0.9e-12 at t = 0.34 growing to -2.5e-11 at 1.23** | mean Pi held; mean K failed as written (pi's is smaller only before t = 0.6: the changed mean momentum then drives the mean expansion rate) |
| U1b | at a quarter of the step the code's rms of d(sPi)/dt over the five-point difference is 1.000046; three-point 1.0043 (the two differences differ by 4.3e-3) | the deciding clause held (bound 2e-3); the clause on the two differences (2e-3) failed as written (4.3e-3) |

Failed as written, in one list: U1 (step of the dumps too coarse; U1b decides); C2 for the
odd Pi of member pi (2.2e-8 against 1e-8; third order); C3 at the first dump; C4 for the
even phi of time (above 1); C4 for the even K of pi in the tensor sector; C5 for the mean
K of pi; U1b's clause on the two differences.

Not predicted and worth keeping: (i) flow is lambda of the way from k to pi, lambda = 0.063
to three digits in three fields; (ii) the second-order K of a member that kicks only Pi is
not small: the Hamiltonian constraint slaves K to the matter during the evolution exactly
as (S1) of entry 1 says it does at the kick. What distinguishes the members is therefore
the second-order field momentum alone, f; every other second-order scalar follows from it.

During this entry I found that the card build I believed stopped at 06:29 (kill of the
script and of `cmake --build` by process id) had gone on with six compile jobs and ended at
06:38 with the final source (object of the new file 06:37, source 06:32). From 06:37:46 to
06:38 it overlapped the regression's two cores: the session was above its six cores for
under a minute. The executable is the final source's; nothing was rebuilt.

Executables copied to `scratch/core/exe/core_kick-family/` (athena_cpu sha256 9c39109e...,
the one every run above used; athena_gpu 1604471c..., run in no test yet; COMMIT fc7b10ea8).

### Card check (ONE queue entry, priority 2), written before it is entered

Why: Track E's 128-cell paired set (decision 0074 item 2(b)) can only bracket the family on
cards if the members run there. List `analysis/kick_family/card.list`: C_<m>_P, C_<m>_M for
m = pi, flow, time (the processor pairs B_<m>_P, B_<m>_M: 32^3, both sectors, t = 1.26, 13
dumps each), 0.25 card-hours requested, a few card-minutes expected, about 0.55 GB. Reader
`kf_card.py`: the clauses K1 to K5 of the card check of the existing member exactly as
restated in entry 22 of JOURNAL-kick-order2.md (K1 first-order fields phi, gt_xy within
three times the larger of two processor rounding realisations; K2 the M_a field, median and
largest; K3 the records; K4 the option's effect on the even M_a without box mean; K5 finite
to tlim), member by member, with the realisations B_<m>_{P,M}{u,d} (step times 1 +- 1e-12,
run core-20261202-145912-f78b2e5, running now) and N_P, N_M of core-20261202-143755-7f102e0.
Prediction: all five clauses hold for pi and flow. For time I expect K2 and K4 to be the
ones at risk: its box means (`MeshMeans`, a reduction whose order the card changes) enter
dN, so the card's f differs from the processor's at rounding (2e-13 between one and eight
MeshBlocks, B3), which is the size the step realisations also produce; if the card's
difference of M_a exceeds three times the realisations', clause K2 fails as written and the
member time is held, not the others. The second-order kick of Pi is added to the right-hand
side of Pi inside a reduction kernel on the card (a parallel_reduce that also writes): if
that were unsafe, K5 or K1 would fail grossly (not at rounding).

(Correction of locators, 07:04 PST: the line ranges of the papers quoted in entry 1 were
re-read with grep and corrected in place: P0 (CoarseGrainedADM) with its sources is lines
650 to 674, the two sentences on gauge invariance lines 694 and 695, P1 (SIeq) lines 102 to
110. The quoted words did not change.)

## Entry 6 (07:50 PST): OUTCOME of the delta-N measurement: the bracket of the family

Runs: members core-20261202-145049-17903c3 (list A: pi, time, flow seeds 0 and 1, both
signs; k/op000, absent/fp000; 14 members, 3 cores, 49 min) and core-20261202-145428-82d4173
(list B: pi seeds 2 and 3); the members without the option and member k are Track E's run
E-20261202-124925-ab2a243; first reading of seed 0 at three dumps
core-20261202-151411-5736358; the reading at N_f of all seeds core-20261202-154003-54cead8
(figure `analysis/kick_family/fig/fig_kf_dn.png`, looked at: per seed the four members sit
on four separate levels, pi and time above zero, flow below; the bars of the leading-order
calculation lie a factor 2.3 above pi, 1.6 above flow and 0.7 of time, whose points are
time minus absent while its bar is time minus k); the rounding spread of the card reader
test core-20261202-152426-45b41e7 (all clauses hold with a processor realisation standing
in for the card, as they must; two realisations differ by 0.67 per cent (median) and 0.97
per cent (largest) in M_a for each of pi, flow, time).

At the reading time N_f = N* + 10 (t = 10.438, table map; its largest deviation from the
full map 5e-9), 32^3 cells, band |n| <= 8, paired differences member minus "option absent"
at identical random numbers, mean +- standard error over the seeds:

| | k (4 seeds; Track E's runs) | pi (4) | flow (2) | time (2) |
|---|---|---|---|---|
| Delta a_zeta | +8.752e-7 +- 0.051e-7 | +1.2763e-4 +- 0.016e-4 | -6.466e-5 +- 0.11e-5 | +3.3045e-6 +- 0.027e-6 |
| relative to a_zeta = 6.7579e-3 | 1.30e-4 | 1.89e-2 | -9.57e-3 | 4.89e-4 |
| Delta skewness | +3.517e-7 +- 0.046e-7 | +5.128e-5 +- 0.085e-5 | -2.587e-5 +- 0.031e-5 | +1.3245e-6 +- 0.017e-6 |
| relative to the skewness 2.7162e-3 | 1.29e-4 | 1.89e-2 | -9.56e-3 | 4.90e-4 |
| Delta variance, relative | +6.4e-10 | +5.83e-8 | -3.62e-8 | +1.33e-9 |
| Delta excess kurtosis | +4.0e-9 | +5.7e-7 | -2.7e-7 | +1.6e-8 |
| largest change of a tail count (2, 3 sd) | 0 | 1 | 0 | 0 |
| Delta a_R (the state) | -8.753e-7 | -1.2764e-4 | +6.467e-5 | -3.303e-6 |
| Delta (a_zeta + a_R) (the end-surface map) | -7e-11 | -4.1e-9 | +4.6e-9 | +1.5e-9 |
| rms change of the even zeta over its rms | 1.9e-4 | 3.2e-2 | 1.7e-2 | 1.0e-3 |
| share of that change that is a_zeta (O^2 - <O^2>) | 0.45 | 0.35 | 0.32 | 0.24 |
| odd zeta, phi, chi against absent | 1.8e-8, 1.1e-8, 4.6e-9 | 4.1e-8, 2.0e-8, 8.0e-9 | 2.8e-8, 1.3e-8, 5.0e-9 | 1.8e-8, 1.1e-8, 4.9e-9 |
| leading order (`kf_predict.py`) of Delta a_zeta | none (zero) | +2.95e-4 | -1.01e-4 | +2.34e-6 above k |

At seed 0 the change of a_zeta is the same at N* + 5, N* + 7.5 and N* + 10 (pi: +1.239e-4
at all three; flow -6.355e-5; time +3.328e-6 to +3.332e-6; k +8.80e-7 to +8.84e-7): it is
made while the band enters and is conserved afterwards.

Verdicts:
- D0: seed 0 of member k read from Track E's directory gives Track E's stored values digit
  for digit (a_zeta(off) 0.006758148967357697, Delta a_zeta 8.814240585566938e-07). Held for
  the seeds read; I read seeds 0 to 3, so the eight-seed mean +8.656e-7 was not recomputed
  (four seeds: +8.752e-7).
- D1 held (odd parts within 4.1e-8). D2 held: k/op000 and absent/fp000 run with my
  executable have 5 of 5 dumps identical in every field with Track E's op000 and fp000.
- D3' held: pi +1.276e-4 (bracket +1e-4 to +9e-4), near its lower edge: the leading-order
  calculation is 2.3 times too large. The refutation (above 3e-3 or below 3e-5) not met.
- D4' held: time - k = +2.43e-6 (predicted +2.34e-6, bracket 0.8e-6 to 7e-6).
- D5' held: flow -6.47e-5 (bracket -3e-4 to -0.3e-4), -0.51 of pi's (predicted "a third").
- D6 held: variance within 6e-8, excess kurtosis within 6e-7; one tail count changed by one
  cell in one member of pi, none elsewhere.
- D7 held: the largest change of the skewness in the family is pi's, 1.9 per cent.
- The prediction of 3b that the per-seed scatter would be larger than member k's 2.5 per
  cent: failed. Standard deviation over seeds 2.5 per cent of the difference for pi, 2.4 for
  flow, 1.2 for time, 1.2 for k on these four seeds.

THE BRACKET. On the statistic Track E quotes (32^3, band |n| <= 8, this deck):
- the pair the long-wavelength system allows, {k, time}: the skewness moves by +1.3e-4 (k)
  and +4.9e-4 (time) of itself; between the two 3.6e-4;
- the whole family tested, what the constraints alone allow: from -0.96 per cent (flow) to
  +1.89 per cent (pi) of the skewness; the variance and the tails do not move (6e-8, one
  cell);
- every change is in the state (Delta a_R = -Delta a_zeta to four digits in each member);
  the end-surface map's part is unchanged at 5e-9, as Track E found for k.
So Track E's two-member number was a lower bound by a factor 150 for the family and by a
factor 3.8 for the pair {k, time}. The leading-order (separate-universe) response gave the
signs, the order pi > flow > time > k and time to 4 per cent; pi and flow to a factor 2.
That it works at all with kicks at k = a H says the gradient terms it drops are a factor of
order one here, not more.

What this is not: a statement at 128^3 or for the band |n| 9 to 32, which is kicked later,
deeper in the ultra-slow-roll phase, where lambda of `flow` runs away (to -3.3 at t = 3,
-1e3 at t = 4.5: `kf_predict.py`) and Pi falls by six orders: there `flow` and `pi` may do
far more, or stop on a non-finite correction. Not run.

## Entry 7 (07:55 PST): close

Done. (1) The derivation, before any code (entry 1): the family (8.3 of the interface
text), the selection by the long-wavelength system (the slicing of simultaneity: `k` or
`time`; `pi` and `flow` by no slicing), what each member does. (2) Source: the members `pi`,
`flow`, `time` as values of `noise_kick_consistent`, `true`/`k` untouched; new file
`scalar_field_kick2_family.cpp`, hooks of 13 lines in three shared files. (3) Tests on
processors with predictions first: R1 (75 of 75), B1 to B3, C1 to C5, U1/U1b; figures looked
at. (4) The measurement that decides how much it matters: Track E's delta-N set with each
member, predicted first by a separate-universe calculation; the bracket (entry 6). (5)
Interface text section 8.8 with answer (e), sections 10 and 11; example deck; executables,
COMMIT, SHA256SUMS, READY in `scratch/core/exe/core_kick-family/`; one card queue entry;
posts to E-stoch-inf and orch; `tracks/core/DISK-kick-family.md`.

Failed as written (entries 4 to 6): U1 at the full step; U1b's clause on the two difference
formulas; C2 for the odd Pi of `pi`; C3 at the first dump; C4 for the even phi of `time`
and for the even K of `pi` in the tensor sector; C5 for the mean K of `pi`; the guess that
the per-seed scatter of the delta-N change would grow. Corrected before any run: the
estimate of entry 1 that `time` would act at the size of the intrinsic second-order term
(entry 3), and the reference of dN in the code (entry 2).

Not done: the card check (q0167, waiting at close; nothing of the card build has run); 64
cells and the production band; `pi` and `flow` at noise_level 1 and with lattice mode
functions (untested), `time` at level 1 (stops); a member with a transverse-traceless
second-order part or with sA_ij shifted in time; an independent check of section 8.8 and of
`kf_predict.py` (asked of Track E); the release text (RELEASE-v0.13.md and the changelog
are the lead's, with the ruling on which values are released).

Pending for whoever reads q0167: `python3 tracks/core/analysis/kick_family/kf_card.py
'$NRPIC_RUN_DIR' --card <card run> --proc scratch/core/core-20261202-143755-7f102e0
scratch/core/core-20261202-145912-f78b2e5`, registered; judge K1 to K5 as written in entry
5; a failed clause for `time` alone holds `time`, not the others.

No run of this session is left running; the worktree is clean after the last commit.

## Entry 8 (2026-12-02 19:10 PST, release session of batch 72): the card check q0167 judged as written

q0167 (job 6116, COMPLETED; six labels rc=0) closed as run core-20261202-234846-c8ef5d4;
judged with `kf_card.py` as entry 7 names it (run core-20261203-030238-2167f1b; the three
member figures `pi/`, `flow/`, `time/fig_k2b_card.png` looked at: the card's M differences
lie on the dashed realisations after t = 0 and at 1.4e-4 at t = 0 where the realisations are
identical by construction; the right panels show pi above the grey spread at cycle 11 and
flow at cycles 17 and 25). Clauses of entry 5 (those of kick-order2 entries 16 and 22,
member by member):

| member | K1 | K2 (median; max) | K3 | K4 | K5 |
|---|---|---|---|---|---|
| pi | held | held (5.82e-3 vs 3 x 6.73e-3; 7.55e-3 vs 3 x 9.68e-3) | **FAILED**: rms(H) part (ii), max 5.42e-7 against 3 x 1.91e-9 | **FAILED** at cycle 11: 1.45e-6 against max(3 x 1.61e-7, 1e-6) | held |
| flow | held | held (5.80e-3; 7.55e-3) | **FAILED**: rms(H) (ii), 5.42e-7 against 3 x 4.97e-9 | **FAILED** at cycles 17 (6.22e-6 against 3.64e-6) and 25 (2.64e-5 against 2.27e-5) | held |
| time | held | held (5.85e-3; 7.58e-3) | **FAILED**: rms(H) (ii), 5.42e-7 against 3 x 1.84e-9 | held (12 of 12) | held |

The rms|M| parts of K3 hold in all three members. The largest card difference of rms(H),
5.421488836926431e-7, is the same number in all three members and in label C_BM of q0156:
it is reached where the members do not yet differ [JUDGEMENT: at the first records; not
tested]. My prediction of entry 5 (all five hold for pi and flow; K2 and K4 at risk for time)
is refuted: K2 holds everywhere, K3 fails for all three, K4 for pi and flow, not for time.

Under decision 0063 item 2 every member is HELD FOR RULING; the branch is in any case left
out of release core-v0.13 because it stands on core/kick-order2, whose own check q0156 failed
K3 and K4 (JOURNAL-kick-order2.md entry 27).
