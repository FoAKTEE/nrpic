# The vacuum slice with the constraints (source item S2)

Status: PROPOSAL of core (branch `core/vacuum-slice`, 2026-12-05, batch 77; updated
2026-12-06, batch 78: the card check judged, PASS as written (section 8, T7); the rulings
of decision 0090 (section 12); the size of the lockstep inconsistency (section 13)). Not
a release. Clients: Track E (programs P2 and P3 of
`coord/PLAN-cluster-stochastic-inflation.md`), the orchestrator (two rulings asked,
section 6). Predictions and outcomes, the failed ones included:
`tracks/core/JOURNAL-vacuum-slice.md`. Every number carries a run id
(`tracks/core/runs/<run_id>/manifest.json`, outputs `scratch/core/<run_id>/`). Evidence
labels as in the brief. Reference: `python/nrpic/sf_vacuum.py`.

## 1. The result first

1. **The first-order violation of the momentum constraint of the F6 form is not in the
   slice.** At t* the part of M_i odd in the amplitude is rounding (2.0e-11 of its
   largest linear term). The evolution makes it within 0.3 time units, in the shells
   with k dx > pi/2, and at a fixed band it converges away as the mesh is refined (by
   21.0 and 43.1 per doubling). It is a truncation error of evolving modes close to the
   Nyquist wave number, and no initial slice removes it (section 4). [VERIFIED, runs
   core-20261205-161446-db7e198 and core-20261205-163438-06d3631.] The premise of this
   item for part (b), a metric part missing for some modes, is refuted.
2. **What a slice can remove is second order at t\*:** the energy of the perturbations
   in H and their momentum density in M_i. `<problem> slice_constraints = solved` does
   that: it keeps the field content (phi, Pi), gt_ij and the inhomogeneous part of K of
   today's slice bit for bit and solves both constraints, as the code's own diagnostic
   evaluates them, for chi, the homogeneous part K_0 of K and a longitudinal At_ij
   (section 5). After it H is at rounding on every mesh.
3. **Two things it does not do,** each a physical statement and each put to the
   orchestrator (section 6): (i) the box mean of M_i, which is 8 pi times the net momentum
   of the realisation, cannot be absorbed by any metric of the torus without changing
   the first-order field content, and is left; (ii) the box mean of H goes into the mean
   expansion, so the zero-point energy of every lattice mode gravitates: the shift of K_0
   grows as the fourth power of the cut-off (measured: times 16.0 from 32 to 64 cells).
   The lockstep background does not follow that shift: section 13 gives the size. How
   the option is to be used is ruled by decision 0090 (section 12).

## 2. Variables and constraints

Z4c with `chi_psi_power = -4`: chi = psi^-4, gamma_ij = gt_ij/chi, K_ij = (At_ij + gt_ij
K/3)/chi, K = Khat + 2 Theta, Theta = 0 on the slice, alpha = 1, beta = 0. Field: phi, Pi =
n.d phi. Sources as `ScalarField::AssembleSources` forms them, with D the centred first
difference of the mesh (order 6 with `nghost = 4`):

    E = Pi^2/2 + (chi/2) gt^ab D_a phi D_b phi + V(phi),      S_a = -Pi D_a phi.

Constraints as `Z4c::ADMConstraints` forms them from the physical g_ab and K_ab:

    H   = R + K^2 - K^a_b K^b_a - 16 pi E,
    M_a = g^bc D_c K_ab - g^bc D_a K_bc - 8 pi S_a        (covariant derivative D).

For a conformally flat slice (gt_ij = delta_ij, f = 1/chi) the operations of the
diagnostic reduce exactly, on the mesh, to [derived here; the solve does not use these
closed forms, it ports the diagnostic]

    R     = -2 chi^2 Lap2(f) + (3/2) chi^3 sum_a (D_a f)^2,
    f M_a = D_c (f At_ac) + (1/2) (D_d f) At_ad - (2/3) [D_a (f K) - K D_a f] + 8 pi f Pi D_a phi,

with Lap2 the sum of the three SECOND differences (symbol -q^2): only the diagonal second
differences enter R, and only first differences enter M. In the continuum these are R =
-8 psi^-5 Lap psi and psi^-6 d_j Ahat_ij - (2/3) d_i K + 8 pi Pi d_i phi with Ahat_ij =
psi^6 At_ij.

## 3. First order: the metric part of each field mode (part b)

Today's slice (`scalar_field_slice.cpp`, `coord/INTERFACES/scalar_field_2.md` section 2),
per mode with A = W R, B = (W R)' and Psi = -eps1 H a^2 B/q^2 (q^2 the stencil symbol):

    delta phi = (Pi_b/H)(A - Psi),          chi = chi_b (1 + 2 Psi),
    delta K   = 3 eps1 H (A - Psi) = 12 pi Pi_b delta phi,
    delta Pi  = (Pi_b/H) B - Pi_b (eps1 + eps2/2)(A - Psi),      At_ij = 0.

It is the hypersurface of the longitudinal (zero-shear) gauge at t*. For ANY pair (A, B)
the linearised constraints of section 2 vanish on the mesh: H because Psi is divided by
q^2, M because delta K and delta phi are proportional cell by cell and both enter through
the same first difference. So every mode of the mode set has its metric part, and there
is nothing to add at first order. [VERIFIED: odd part of M_i at t* 1.85e-15 against
9.14e-5, run core-20261205-163438-06d3631; the same in run core-20261115-154907-eb68eaa.]

**The freedom that is left at first order** is one function per mode, the choice of
the hypersurface: a displacement T of the slice along the background flow changes
[derived on paper from the transformation of the expansion and the shear of the normals;
not run]

    delta phi -> delta phi - Pi_b T,     delta Pi -> delta Pi - (dPi_b/dt) T,
    Psi -> Psi + H T,                    delta K -> delta K - (3 eps1 H^2 - k^2/a^2) T,
    At_ij -> At_ij +- (k_i k_j - delta_ij k^2/3) T/a^2      (a longitudinal shear),

and leaves R and R' of the mode unchanged. Members: T = 0 (zero shear; today's);
T = -Psi/H (flat slicing: chi unperturbed and delta phi = (Pi_b/H) A exactly, the variable
of a lattice calculation without metric perturbations); T_k = delta K_k/(3 eps1 H^2 -
k^2/a^2) (uniform K; it has a pole at k = sqrt(3 eps1) a H).

**Choice made: zero shear, as today.** Why: it is the slice the program has verified and
compared mode by mode (gates G1 to G3 of Track E rest on it); its constraints hold on the
mesh to rounding per mode; it has no pole; and it leaves At_ij free of first-order
scalar parts, so the tensor slice's transverse At_ij is the whole first-order At_ij.
**What an alternative would change:** nothing at first order in R, R' or any
gauge-invariant spectrum. At second order it changes which field is linear in the draws
(Gaussian): today delta phi of the zero-shear slice; with flat slicing the
Sasaki-Mukhanov field. The two differ by (Pi_b/H) Psi, of relative size eps1 (a H/k)^2
(B/H A), which is eps1 a H/k for sub-horizon vacuum modes: 4e-3 at the lowest mode of the
F6 box (k = 1.6 a H, eps1 = 6.05e-3) and 3e-4 at its window. [JUDGEMENT from these
formulas; no run.] Not implemented.

## 4. Why M is violated at first order during the run (part a)

The evolution takes the Laplacians of the Ricci tensor and of the field equation with
second differences (symbol -q^2), and the mixed derivatives, the derivative of the
evolved conformal connection Gamma^i, the momentum constraint and S_i with first
differences (symbol i kappa). The identities that keep M_i = 0 hold with one operator,
not with two. Their relative difference in one direction is

    1 - kappa^2/q^2 = 0.60, 0.11, 0.025, 2.6e-3, 4.9e-4   at   k dx = 3 pi/4, pi/2, 3 pi/8, pi/4, 3 pi/16

(`sf_vacuum.mixed_defect`, `nghost = 4`). The F6 form puts its window at 3/4 of the
Nyquist wave number, where the two operators differ by 60 per cent.

Measured (Track E's large-NG F6 deck at 32 cells, sign pairs at amplitude 1 and 1/2,
release core-v0.14; `tracks/core/analysis/vacuum_slice/cause.py`, figure
`fig_cause.png` of run core-20261205-163438-06d3631):

| Statement | Number |
|---|---|
| odd part of M_i at t*, over its largest linear term | 2.0e-11 (amplitude 1), 4.1e-11 (1/2) |
| even part at t*: factor between the amplitudes | 4.0000 |
| share of the odd part in M^2, t = 0.43 to 2.81 | 0.989 to 0.9997; factor between amplitudes 2.0000 |
| the same at t = 3.2 (after ultra slow roll) | 0.018: second order dominates there |
| power of the odd part in shells \|n\| > 8 (k dx > pi/2) | 0.9955 to 0.9967 |
| fixed band \|n\| <= 6, amplitude 1e-3: max of <\|M\|/[M]> over 0.2 <= t <= 3 at 16, 32, 64 cells | 0.170, 8.12e-3, 1.88e-4 (falls by 21.0 and 43.1) |

Failed predictions kept: wave vectors along an axis are not exempt (my mechanism through
the mixed derivatives alone is refuted: the first difference of Gamma^i meets the second
difference of the metric on the same axis); at t = 3.2 the violation is second order.

**Consequence for the programs, to be ruled on by the orchestrator with Track E:** the
ratio <|M|/[M]> through ultra slow roll is set by the top of the band in units of the
Nyquist wave number, about 0.2 at 3/4, 8e-3 at 3/8, 2e-4 at 3/16 on this deck. A band
"like for like" with a lattice code that fills its mesh to the Nyquist wave number
cannot be evolved with the constraints kept: at 512 cells a band to 3/8 of Nyquist is
|n| <= 96, not 192. What would change this is a change of the EVOLUTION (one difference
operator for all second derivatives), not of the slice; it is not proposed here.

## 5. Second order at t*: the solve (part c)

**Unknowns.** Given phi, Pi (the field content), gt_ij, and K = K_0 + delta K with delta K
of section 3, the four constraints are solved for chi (H at non-zero wave vectors), K_0
(the box mean of H) and a longitudinal At_ij (M_i):

    dAt_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W.

**The freedom left at second order** is again one scalar function: the gradient part of
the second-order momentum density can go into a second-order K (zero shear kept at
second order) instead of the scalar part of W. **Choice made: all of it into At_ij; K
keeps its first-order inhomogeneous part and is otherwise homogeneous.** Why: the field
content and the first-order slice stay bit for bit; one vector solve, the one of the
kicks consistent at second order (`kick_second_order.md` section 3), and no second
scalar inversion. **What the alternative would change:** a second-order K of rms
0.64 and 0.56 per cent of the first-order delta K on the F6 deck with one and two draws
(7.1e-8 and 6.4e-8 against 1.12e-5 and 1.14e-5; run core-20261205-165058-d87bf89), i.e. a
second-order displacement of the slice on which the first-order field is laid down; by section 3
that changes the second-order part of the field by Pi_b T, suppressed by the same
gravitational coupling. It is the freedom decision 0076 item 2 met for the kicks. Not
implemented.

**Algorithm** (`scalar_field_slice_solve.cpp`, `sf_vacuum.solve`): a defect correction.
The residuals H, M_a of the current state are computed with the operations of
`Z4c::ADMConstraints` and the sources of `AssembleSources`, on one array of the whole
mesh with periodic wrap-around (the ghost zones are not filled yet when the slice is
built). The corrections use the operators linearised about the homogeneous background:

    delta chi_k = H_k/(2 q^2)   (k != 0),        delta K_0 = -(3/4) <H>/<K>,
    <chi> (-kappa^2 W_a - kappa_a (kappa.W)/3) = -M_a(k)     (kappa^2 > 0),

and At_ij is made trace-free with gt_ij. Then the residuals again. It stops when
err = max(rms H/((2/3) K_0^2), rms of the removable part of M/((2/3)|K_0|/dx)) is below
`slice_solve_tol`, or stops falling (rounding), or after `slice_solve_maxit` corrections;
a run whose err is then above 1e3 tol and above 1e-8 of the first err stops with a fatal
message. Because the residual is the diagnostic itself, the converged slice satisfies
the code's constraints to rounding whatever gt_ij and the transverse At_ij are (tensor
slice on or off), and there is no truncation level of H to converge: what converges with
the mesh, at the order of the stencils, is the solution (section 8, T3).

**To which order M survives the solve of H:** changing chi and K_0 changes M only
through chi-weighted products with first-order terms, at third order. A
Hamiltonian-only solve changes M by 3.0e-13 against its rms 9.17e-7 on the F6 deck
(3.2e-7 of it; twin, run core-20261205-165058-d87bf89). The coupled iteration removes
this as well.

## 6. Integrability on the torus, and the two statements put to the orchestrator

**H.** The second difference has no box mean, so the mean of the right-hand side must
vanish. Candidates: the mean expansion K_0 or the mean conformal factor. On the
background the coefficient of chi in H vanishes (Friedmann), so the mean of chi is a
zero mode: a rescaling of the box. Absorbing a second-order mean of H in it would need
a change of chi of order one, fixed by a ratio of two second-order quantities, with no
solution when their signs disagree. It is not a perturbative option. **K_0 absorbs it**
(delta <H> = (4/3) K_0 delta K_0): the box expands with the energy of its perturbations,
which is what a lattice code does when it puts the mean energy into its Friedmann
equation [BACKGROUND, not read at a source here]. <chi> = 1 is kept (the code's e-fold
clock, -ln<chi>/2 = 0 at t*).
*Statement (ii) for the orchestrator.* With every lattice mode in its vacuum state this
energy is the zero-point energy of the lattice, and it grows as the fourth power of the
cut-off: the shift of K_0 (= -3) is -3.77e-7 at 32 cells and -6.01e-6 at 64 cells of
the F6 form, a factor 15.97 (run core-20261205-165118-6b78e30). Scaled with the fourth
power to 512 cells it would be 0.8 per cent of K_0 [JUDGEMENT: an extrapolation, not a
run]. Today's slice has the same energy as a violation of H (rms 2.1e-6 and 3.4e-5 at 32
and 64 cells). The lockstep background of
`noise_level = 0` (the mode functions, the linear reference) does not know of it (its
size during a run: section 13). The
alternative is a counter-term: a constant taken from the potential (`v_offset`, no source
change) so that K_0 keeps the Friedmann value at t*; it stops matching as the modes
redshift. Neither paper of the lattice set-ups was read on this point here.

**M.** The first difference of anything has no box mean and vanishes on the Nyquist
planes; so the components of the right-hand side on the wave vectors with kappa = 0 (the
box mean and seven Nyquist corners) cannot be removed by any At_ij. For the box mean this
is not a defect of the method: summed over the torus the momentum constraint says that
the total momentum of the perturbation vanishes at second order,

    <M_a> = -8 pi <S_a> + (terms of first-order metric times first-order K) = 0,

a condition ON THE FIRST-ORDER DATA (the linearisation-stability condition of a closed
space with translations): a realisation whose modes carry a net momentum is not the
first order of any solution on the torus. One complex draw per pair of opposite wave
vectors (the printed prescription, `noise_draws = pair`) carries a net momentum of the
size of the local momentum density (finding F1); two draws (`noise_draws = independent`)
carry a random one, smaller by about the square root of the number of pairs.
*Statement (i) for the orchestrator.* Every way to satisfy the box mean changes the
first-order field content: (A) a uniform velocity c_j, Pi -> Pi - c_j D_j phi (the rest
frame of the realisation; c is a ratio of two second-order quantities, so every mode's
momentum changes at first order by c.k, relative size 1/sqrt(pairs) with two draws and
of order one with one draw); (B) equal moduli of the two draws of a pair (changes the
statistics of every mode); (C) a first-order tensor or metric part carrying the opposite
momentum (arbitrary). **None is implemented: the option leaves the box mean of M_i as
today's slice has it and prints it.** Measured on the F6 form (run
core-20261205-165118-6b78e30): with one draw per pair what stays is 0.406 (32 cells) and
0.411 (64 cells) of today's rms M; with two draws 0.0109 and 0.0044. Use
`noise_draws = independent` with the option.

## 7. Option, messages, what is touched

| Option (`<problem>`) | Default | Meaning |
|---|---|---|
| `slice_constraints` | absent | `none` or absent: today's slice, today's bytes. `solved`: the solve of section 5 at the end of `InitialSlice`. There is no value `linear`: today's slice is the linear one |
| `slice_solve_tol` | 1e-13 | err of section 5 at which the iteration stops |
| `slice_solve_maxit` | 60 | largest number of corrections |
| `slice_solve_momentum` | true | false: Hamiltonian constraint alone (a control) |

All four are read only if present (a deck without them writes the bytes it wrote before,
restart files included). It stops with a message on several MPI ranks, on a refined or
non-periodic mesh, with MeshBlocks in more than one pack, with `nfields > 1`, with
`couple = false`, with a cell number that has a prime factor above 7, and when the
iteration does not converge. It runs with the tensor slice, with either `noise_draws`,
with any potential kind, with `slice_window` on or off. The log has one line per
iteration and a summary (corrections, rms H, removable and remaining part of M, the box
mean of M_i, K_0 and its change). Memory: 29 doubles per cell during the solve (the work
array of the kicks consistent at second order, released at the end); cost: one
evaluation of the constraints and eleven transforms per correction.

Not changed by the option: phi, Pi, gt_ij, Gamma^i, the inhomogeneous part of K, the
lockstep background and the mode functions (they keep the Friedmann K of `phi0`, `pi0`).

Lines of files that existed (against `origin/core/nrpic` at dba5596db):

| File | What |
|---|---|
| `athenak/src/scalar_field/scalar_field_slice_solve.cpp` | new: `SliceSolveRequested`, `SliceSolve` |
| `athenak/src/scalar_field/scalar_field.hpp` | four lines after `slice_done`: the two declarations |
| `athenak/src/scalar_field/scalar_field_slice.cpp` | ten lines: the option is read before the several-field branch (which stops with it), the solve is called after the tensor slice |
| `athenak/src/CMakeLists.txt` | one line: the new source |
| `python/nrpic/sf_vacuum.py` | new: the twin and the stencil symbols |
| `problems/scalar/usr_stochastic_solved.athinput` | new: example deck |

The solve uses `Kick2Setup`, `Kick2Lines` and the members `k2_*` of
`scalar_field_kick2.cpp` without changing them; it sets `kick2_ready = false` at its end
so that the kicks build their own work array at their first use.

## 8. What is verified

Predictions were written before the registered runs (journal entries 1, 3, 5), outcomes in
entries 2, 4, 6. Executable: the branch processor build of the source of commit 06d3631fd
(`.work/build_cpu_vs`; published copy: section 10). Deck unless said otherwise: Track E's
large-NG F6 deck at 32 cells (`tracks/core/analysis/vacuum_slice/inputs/`). Figures (each
looked at): `fig_cause.png`, `fig_t2_twin.png`, `fig_t3.png`, `fig_t4.png` in the run
directories named.

| Statement | Evidence |
|---|---|
| T2. The code's solve equals the Python twin: largest difference over the cells 1.7e-15 (chi), 4.4e-16 (K), 4.1e-16 (At_ij) on three cases (F6 with one and with two draws per pair, the tensor example deck); the same number of corrections and the same residual at each. phi, Pi and gt_ij are bit-identical with and without the option; K changes by one constant (spread 0). The clone of the diagnostic agrees with the code's own H and M_i within 3.4e-13 and 5.7e-15 | run core-20261205-165058-d87bf89, `fig_t2_twin.png` |
| T3. At t*, the code's own record at cycle 0, today's slice against the solved one, 32 cells: rms H 2.12e-6 against 1.2e-13; rms M 9.17e-7 against 3.72e-7 (one draw: what stays is the box mean) and 7.59e-7 against 8.2e-9 (two draws). 64 cells: rms H 3.38e-5 against 4.9e-13; rms M 1.47e-5 against 6.06e-6 (one draw), 1.20e-5 against 5.3e-8 (two draws). The removable part of M after the solve is 3e-15 to 4e-15. Two corrections on every member | members core-20261205-163835-a3403ea, reading core-20261205-165118-6b78e30 (and core-20261205-171656-3231066: the same numbers, corrected figure label), `fig_t3.png` |
| T3. Amplitude 1 against 1/2: today's rms H and rms M scale by 4.0000 (second order already; "first order" holds only during the run, section 4); after the solve what stays of M scales by 4.0000 and the shift of K_0 by 4.0000 | the same |
| T3. The solution converges at the order of the stencils: at the fixed band \|n\| <= 6 (no window, two draws) on 32, 64, 128 cells the shift of K_0 is -3.10885e-8, -3.11559e-8, -3.11570e-8 (order 5.99), the box mean of At_ij At_ij has order 5.57, the mean square change of chi 5.81. rms H after the solve 3e-13, 5e-13, 2e-12 (rounding grows as 1/dx^2) | the same |
| T4. Evolution of the F6 deck to t = 3.2: the maximum of <\|M\|/[M]> over 0.2 <= t <= 3 is 0.19482 from today's slice and 0.19479 from the solved one (two draws: 0.19599 and 0.19598). After ONE step the two runs differ by 4 per cent in <\|M\|/[M]> (9.05e-3 against 8.65e-3) and from t = 0.25 on by less than 2e-3: the truncation error of section 4 takes over at once | the same, `fig_t4.png` |
| T4. The first-order field is unchanged: the part of phi and of Pi odd in the amplitude (sign pairs) from the solved slice differs from today's by at most 2.9e-7 of its rms at the nine dumps to t = 3.2 (bound stated before: 1e-4) | the same |
| T4. Where the band is resolved and the amplitude larger (\|n\| <= 4 at 32 cells, amplitude 10, two draws) the solve pays through the whole run: maximum of <\|M\|/[M]> 7.7e-4 against 5.8e-3; <\|H\|/[H]> 3.1e-10 against 1.07e-7 at t = 0.1 and 4.7e-10 against 6.9e-9 at t = 1; equal from t = 2 on | the same |
| T5. With the option absent the branch writes the bytes of release core-v0.14: 75 of 75 items of the twelve set-ups; scalar-field regression 180 of 180 files | runs core-20261205-165614-2085a7a, core-20261205-170937-d0221ec (its first start, core-20261205-170628-c64c4eb, failed on a relative path) |
| T6. A run from the solved slice continued from the restart file of cycle 10 writes the dump of cycle 20 and the ten later records of `.sf.hst` and `.sf.con.hst` byte for byte, and does not solve again. One MeshBlock against eight: the 20 variables of the dump of cycle 0 bit-identical. With `noise_kick_consistent` (which shares the transforms and the work array) the deck runs, both log lines present | run core-20261205-170738-3312c1e (the first, core-20261205-170633-633539b, failed on a missing table file of the test script) |
| T7. Card check, PASS AS WRITTEN on all five cases (rule fixed before the card ran, journal entry 5: \|card - P\| <= 10 max(\|Pu - P\|, \|Pd - P\|, \|Poff - P\|, floor)). K1, the slice: card and processor differ by at most 8.9e-16 over the cells (chi at most 8.9e-16, K by 0), D/Y at most 0.089. K2, the solve: 2, 2, 1, 1 corrections on card and processors, rms H of the last iteration 4.5e-14 to 1.32e-13, the part of M not removed equal to seven digits. K3, the last records: D/Y at most 6.22; above 1 only eleven box means of order-one quantities, judged at the floor 1e-13 \|q\| + 1e-15 (the card differs there by 5e-13 to 6e-13 of the value), and three maxima of \|M\| at D/Y 1.1 to 1.9. The case without the option holds the same clauses (the rule is not blind). No clause failed, so no standing rule (decisions 0063, 0068, 0083 item 5, 0086 item 2) was needed | card run core-20261205-174518-bb22c19 (q0184, job 6260, 8 s of a card), judge core-20261206-135446-1354f27 (`fig_vs_card.png`), twins and both yardsticks core-20261205-171214-23fd27e (made before the card ran), dry run core-20261205-171616-15a954f; journal entries 5, 7, 9 |

Failed predictions and criteria kept (journal entries 2 to 4): the axis wave vectors
(P-a4); the odd share at t = 3.2 (P-a2); the first twin criterion (relative to what the
solve changed: chi is of order one, restated as absolute before the registered run); the
refutation clause of T4 as I wrote it ("the solved slice raises no ratio anywhere in
t <= 0.5") is met on the F6 members by 4e-4 (H, one draw), 8e-4 (H, two draws) and 1.5e-4
(M, two draws): there the truncation part dominates after the first steps and the solved
slice is not better; the bound "a Hamiltonian-only solve changes M by less than 1e-5 of
its rms" fails as written on the tensor example (1.7e-4) where M itself is 1.1e-11 and
the change 1.9e-15, rounding.

## 9. Limits and what is not done

- Cards: one card, five cases at 32 cells, 12 or 20 cycles (section 8, T7). Not run on
  a card: meshes above 32 cells, long evolutions, several cards.
- Several MPI ranks (the option stops; the solve needs the whole mesh in one array, as
  the consistent kicks do: source item S6 of the plan would serve both), refined meshes,
  `nfields > 1`, `noise_level = 2` (not tested, not stopped: the slice does not depend on
  the noise level), meshes above 128 cells, cell numbers with a factor 3, 5 or 7.
- Amplitudes where the iteration contracts slowly: every test here took one to three
  corrections; the published set-up of arXiv:2412.19731 (H violated by 19 to 36 per cent,
  decision 0077 item 4) was not run.
- The alternatives of sections 3, 5 and 6 (another slicing; a second-order K; a cure of
  the net momentum; a counter-term for the zero-point energy) are not implemented.
- The lockstep background and the linear reference do not follow the shift of K_0
  (size: section 13; measured at 32 cells only).
- The displacement rules of section 3 were derived on paper and tested by no run.
- The 92-character line 327 of `scalar_field_slice_solve.cpp` exceeds the 90 of the
  style check; left, so that the published executables are those of the tests.

## 10. Published executables (decision 0013)

`/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/`: `athena_gpu`, `athena_cpu`
(source commit 2085a7a594a8172bfd966f881369539196095425), `COMMIT`, `SHA256SUMS`, `READY`
(the three also in `tracks/core/analysis/vacuum_slice/`), `card.list`, `examples/`.
`athena_cpu` is the executable of T5 and T6 and writes the bytes of the executable of
T2 to T4 on the two members compared (the source changed in between only in the order of
two box sums, journal entry 6). Script: `tracks/core/analysis/vacuum_slice/publish.sh`.

## 11. How to rerun

    A=tracks/core/analysis/vacuum_slice; X=$PWD/.work/build_cpu_vs/src/athena
    harness/bin/nrpic-run submit --kind scouting --gate G2 --cores 6 --package $A -- \
      python3 $A/vs_runs.py '$NRPIC_RUN_DIR' --exe $X --cores 6 <members of the journal>
    harness/bin/nrpic-run submit ... -- python3 $A/cause.py --pair1 D+,D- --pairh D+,D- --ladder D16,D32,D64 --out '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... -- python3 $A/t2_twin.py --none D --solved D --label L --out '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... -- python3 $A/t34_read.py <members' run directory> --out '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit ... -- python3 $A/t6_restart.py '$NRPIC_RUN_DIR' --exe $X
    harness/bin/nrpic-run submit ... -- python3 $A/vs_card_runs.py '$NRPIC_RUN_DIR' --exe $X --off <build with -ffp-contract=off>
    python3 $A/vs_card.py OUT --card <card batch directory> --proc <twins' run directory>
    harness/bin/nrpic-run submit ... -- python3 $A/kzero_read.py '$NRPIC_RUN_DIR' --members <members' run directory>

The member lists are in the manifests of runs core-20261205-161446-db7e198 and
core-20261205-163835-a3403ea.

## 12. Rulings of decision 0090

Decision 0090 (2026-12-05) ruled on what sections 4 to 6 put to the orchestrator. Every
deck and note that uses `slice_constraints = solved` follows these four rules; they are
conditions of use, not options of the code.

1. **The band rule (item 2).** A run whose constraints or second-order quantities are
   quoted ends its band at 3/8 of the Nyquist wave number or below: there the largest
   <|M|/[M]> through ultra slow roll is 8.12e-3, at 3/16 it is 1.88e-4, at 3/4 about 0.2
   (fixed band, F6 deck; runs core-20261205-161446-db7e198, core-20261205-163438-06d3631;
   section 4). At 512 cells that is |n| <= 96. A band to 3/4 of Nyquist runs only as a
   labelled scouting comparison, with its violation of M stated as a truncation error of
   the evolution. The solved slice does not relax the rule: it removes what is second
   order at t*, not the truncation error, which takes over within the first step on a
   band the mesh does not resolve (section 8, T4). One difference operator for every
   second derivative of the evolution and of the diagnostic is NOT a source item.
2. **Use it with `<scalar_field> noise_draws = independent` (item 4).** The box mean of
   M_i is 8 pi times the net momentum of the realisation and no metric of the torus
   absorbs it (section 6). With one draw per pair of opposite wave vectors 41 per cent of
   today's rms M stays after the solve, with two draws 1.1 per cent (32 cells) and 0.44
   per cent (64 cells) (run core-20261205-165118-6b78e30). The field content is not
   changed to remove it; the remainder the log prints ("not removed (box mean and
   Nyquist corners of M)") is quoted with every result.
3. **Every deck states the printed shift of K_0 (item 5).** The log's summary line ends
   with `K_0 <value>, changed by <shift>`; the README or note of every run that uses the
   option quotes that shift (on the F6 deck -3.766e-7 at 32 cells with one draw,
   -3.805e-7 with two, -6.0125e-6 at 64 cells). The alternative, a counter-term taken
   from the potential so that K_0 keeps its Friedmann value, is not used before the
   knowledge base has read what the lattice papers do on this point, and no member of
   programs P2 or P3 starts before that reading. That the lockstep background does not
   follow the shift is stated with its size (section 13).
4. **The two slicing choices are the scouting default until Track E's check (item 6).**
   Zero shear at first order, as today's slice (section 3), and all of the second-order
   momentum constraint into a longitudinal At_ij with K homogeneous beyond its first-order
   part (section 5). The alternatives (flat or uniform-K slicing at first order; a
   second-order K) are not implemented and change, by the numbers of sections 3 and 5,
   second-order quantities only.

Also ruled (items 3 and 7): the option enters a release only after its card check (held,
section 8, T7) and after Track E's independent check of the three points this session
named (post `vacuum-slice-what-to-check`); on several ranks it stops, and source item S6
(the Fourier solves of the scalar-field module on several ranks) would serve it and the
consistent kicks alike.

## 13. The lockstep background against the shift of K_0 (decision 0090 item 5)

**What is inconsistent.** The background integrated on the host in lockstep with the mesh
(phi_b, Pi_b, ln a, its Friedmann H from `phi0`, `pi0`) does not contain the energy of
the perturbations. The mode functions, the linear reference and the window read it, and
the kicks at noise levels above 0 take their coefficients from it. The solved slice puts
that energy into the mean expansion of the mesh (K_0 shifted); the lockstep background is
not changed (section 7). Today's slice carries the same energy as a violation of H, and
its lockstep background ignores it too.

**Measured** (F6 deck, 32 cells unless said; reading run core-20261206-135811-725b0d7 of
the evolved pairs of run core-20261205-163835-a3403ea, geodesic lapse, no damping, to
t = 3.2, i.e. 3.17 e-folds of the lockstep; figure `fig_kzero.png` looked at; journal
entries 8 and 9). D = -ln<chi>/2 - ln a is the lead of the mesh's e-fold clock over the
lockstep's; Delta is solved minus today's.

| Quantity | Value | Run |
|---|---|---|
| shift of K_0 at t* (K_0 = -3) | -3.766e-7 (one draw), -3.805e-7 (two draws); -6.0125e-6 at 64 cells | core-20261205-165118-6b78e30; card log of q0184 |
| relative mismatch of the expansion rate at t*, Delta K_0/K_0 | 1.255e-7, 1.268e-7; 2.004e-6 at 64 cells | the same |
| lockstep columns (time, phi_b, Pi_b, ln a), solved against today's | bit-identical at all 106 records of three pairs | core-20261206-135811-725b0d7 |
| \|Delta<K>\| at t = 3.2 over its value at t* | 6.75e-5, 6.76e-5 (and 6.68e-5 for the resolved pair \|n\| <= 4, amplitude 10) | the same |
| Delta D: the lead of the solved mesh's clock, constant from ln a = 1 on | 2.110e-8, 2.132e-8 (resolved pair 3.196e-8) | the same |
| Delta D / \|Delta K_0/K_0\| | 0.1681 on all three pairs | the same |
| D in today's members at t = 3.2 (the lag that exists without the option) | -3.70e-7 (-3.68e-7 resolved pair) | the same |

So the inconsistency is a transient of the expansion rate that falls to 1e-2 of its
start within about one e-fold, and a constant offset of the e-fold clock that it leaves
behind; it does not accumulate over the 3.2 e-folds measured. The offset evolves as a
linear response of the homogeneous background: the three pairs, with two bands, two
amplitudes and one or two draws, fall on one curve once divided by Delta K_0 (my
prediction of a decay between a^-2 and a^-4 failed: faster than a^-4 in the first
e-fold, a shoulder near 1e-3, a near-zero at ln a = 2.55). At 32 cells the offset due to
the shift (2.1e-8 e-folds) is 1/17 of the lag the lockstep background already has without
the option (3.7e-7, cause not read here).

**Extrapolated, not run** [JUDGEMENT]. With the linear response (Delta D = 0.168 |Delta
K_0/K_0|, measured at 32 cells only) and the measured shift at 64 cells: Delta D of about
3.4e-7 e-folds at 64 cells. With the fourth power of the cut-off, measured only from 32 to
64 cells (factor 15.97), at 512 cells: Delta K_0 of about -2.5e-2 (0.82 per cent of K_0)
and Delta D of about 1.4e-3 e-folds; that is a mismatch of about 1.4e-3 in ln(k/aH)
between a mode on the mesh and the lockstep's mode functions and kick coefficients for
the rest of the run, after a transient of about one e-fold in which the expansion rates
differ by up to 0.8 per cent. Neither the k^4 law beyond 64 cells, nor the linear
response at an offset of 0.8 per cent, nor the lag without the option at any other mesh
was run.

**Not done.** A lockstep background that follows the shift (the box mean of the energy
of the perturbations in its Friedmann equation) or the counter-term of section 6: both
wait for the knowledge base's reading of the lattice papers (decision 0090 item 5).
