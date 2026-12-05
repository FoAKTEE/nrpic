# The vacuum slice with the constraints (source item S2)

Status: PROPOSAL of core (branch `core/vacuum-slice`, 2026-12-05, batch 77). Not a
release. Clients: Track E (programs P2 and P3 of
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
[T2: filled in section 8] of the first-order delta K on the F6 deck, i.e. a second-order
displacement of the slice on which the first-order field is laid down; by section 3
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
Hamiltonian-only solve (`slice_solve_momentum = false`) changes M by [T2: section 8]. The
coupled iteration removes this as well.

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
cut-off: the shift of K_0 is [T3: section 8] at 32 and 64 cells of the F6 form. Scaled to
512 cells it is of the order of a per cent of K_0. The lockstep background of
`noise_level = 0` (the mode functions, the linear reference) does not know of it. The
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
today's slice has it and prints it.** Its measured size is in section 8. Use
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
mean of M_i, K_0 and its change). Memory: 27 doubles per cell during the solve (the work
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
