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
lines 652 to 668; "numerous null RHS in equations that encode either field definitions or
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

- P1 (SIeq), lines 103 to 109, "formulated in the uniform efolds gauge ... patches of the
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
(CoarseGrainedADM), lines 652 to 668; P1 line 503, k_sigma(t)), and it selects `time` (f =
f_N) if the process is the one of (SIeq)/(SImine), kicked at equal e-folds. Both readings
are in the papers; they agree at first order (P0 lines 693 to 695: "evidence of small-gauge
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
