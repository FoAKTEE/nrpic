# Collapse leg: scoping notes

Branch `delta/pbh-collapse`, worktree `wt/pbh-collapse`. Scoping only: no source was written, no build
made. The paper text is `../techpaper/sections/09-collapse.tex`; this file holds the evidence (file and
line), the derivations and the arithmetic behind it. Journal with predictions and outcomes: `JOURNAL.md`.
Draft request to core (NOT sent): `../outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md`.

Labels: [VERIFIED] read in this tree (commit bb3ec3b9c, release core-v0.13) at the locator; [DERIVED]
here; [ESTIMATE]; [JUDGEMENT]; [LIT] literature from memory, to be checked by the knowledge base
(section 8 lists them; in the paper they carry \verify{}).

## 0. Verdict

**(b) Feasible after one required source item** (C1, about 250 lines: a radiation fluid in the periodic
cosmology problem generator, read from a file) **and one conditional item** (C2, about 80 lines: the lapse
ladder of the particle module as a refinement criterion for runs without particles; static refinement
makes it optional). Everything else the leg needs is in the tree, but none of it has been run by anyone
in the combination needed, so "exists" below means "compiled and read", not "tested".

Cost [ESTIMATE, section 5]: 2 to 6 A100 card-hours per run; validation about 50 runs; pilot of 16 peaks
about 80 runs; in all 260 to 780 card-hours for validation plus pilot, 420 to 1260 with 32 peaks.
Timeline: about three weeks after core accepts C1, if the gauge holds.

Fallback if the leg slips: section 7.

## 1. What this fork provides (question 1)

| Need | In the tree | Evidence | State |
|---|---|---|---|
| Fluid on a dynamical spacetime | module `dyn_grmhd` (GRMHD, B may be zero), built whenever the deck has `<mhd>` with `<z4c>` or `<adm>`; `<hydro>` with a dynamical metric is refused | `athenak/src/mesh/meshblock_pack.cpp:220-231`; sources `athenak/src/dyn_grmhd/` (1769 lines in the three .cpp) | compiled in every build (`athenak/src/CMakeLists.txt:54-56`); run once in this program's tree as a star smoke deck (`problems/tests/fluid_tov_z4c.athinput`, needs its own build) |
| Coupling to Z4c | the fluid fills E, S_i, S_ij of `Tmunu` (`dyn_grmhd.cpp:412-470`); Z4c's right-hand side waits for it (`z4c_tasks.cpp:51-59`, dependency `MHD_SetTmunu`); the ADM variables are recomputed after remeshing (`mesh_refinement.cpp:687`) | same | exists |
| Equation of state p = rho/3 | no radiation policy. `dyn_eos = ideal` is e = n(m_b + T/(gamma-1)), p = nT (`eos/primitive-solver/idealgas.hpp:58-66`), gamma from `<mhd> gamma` clamped to (1, 2) (`idealgas.hpp:118`, `primitive_solver_hyd.hpp:50`). With gamma = 4/3 and a tracer rest mass, p/e = (1/3)(1 - n m_b/e) | same | exists as a limit; tested here on a shock tube: holds to a tracer density of 1e-12 (run orch-20261204-152922-b95636c, JOURNAL entry 2) |
| Periodic boundaries | mesh-level; Z4c, the fluid and the finder all run in periodic boxes (`z4c/fastflow.cpp:332-337, 923-925`: surface points mapped into the mesh) | `problems/cosmo_amr/peak_amr.athinput:26-37`; `athenak/inputs/dyn_grmhd/sod.athinput:21-28` | exists |
| Periodic cosmological initial data | pgen `nrpic_cosmo`: psi, K, alpha, Ahat_ij per cell from a file `NRCOSMO1`, cubic interpolation onto refined blocks; metric conformally flat; **matter only from particles** | `pgen/nrpic/nrpic_cosmo.cpp:7-20, 126-145, 150-222` | exists for particles; **no fluid** |
| Mesh refinement | static and adaptive; criteria `<amr_criterion>`: min_max, slope, second_deriv, location (a sphere about a point), user (`mesh/refinement_criteria.cpp:37-49`), on `mhd` variables too (`:87-90`); `<z4c_amr>`: tracker, chi, dchi, lohner (`z4c/z4c_amr.cpp:28-43`); the lapse ladder relative to the mean lapse is in the particle module (`particles/nrpic_refine.cpp:12, 79-103`) | `problems/cosmo_amr/peak_amr.athinput:44-67` | exists; the criterion suited to an expanding box (lapse ratio) needs particles today |
| Gauge for an expanding box | lapse: 1+log, harmonic, conformal time (`lapse_harmonic = 1/3`), volume, driver to constant mean curvature with the box mean of Khat (`z4c_calcrhs.cpp:46-70, 687-710`); relaxed lapse `lapse_leak` (`z4c.cpp:169`); zero shift or integrated Gamma driver | Track A `gauge/GAUGE.md` section 2 (table of what exists and what was tested) | exists; never run with a fluid |
| Excision in a horizon | fluid: `<coord> excision_scheme = fixed | lapse | horizon`, the last from the finder's centre and smallest radius (`coordinates/coordinates.cpp:72-100`, `coordinates/excision.cpp:166-254`), damping of the fluid inside (`dyn_grmhd.cpp:493-524, 665-681`); Z4c: puncture gauge, `chi_div_floor`, `excise_chi` (`z4c.cpp:137-139, 176`) | same | exists, upstream-tested for neutron stars, not here |
| Horizon finder | `fastflow` (1977 lines), in periodic boxes, with start scan, trapped-surface acceptance, polishing | `z4c/fastflow.cpp`; `coord/INTERFACES/finder_box.md`, `finder_stop.md` | exists; verified on a vacuum puncture in a periodic box by Track A (`periodic_threshold/DESIGN.md` section 5) |
| Guard, step limit | `<z4c_guard>` (stop on non-finite fields), `<z4c> dt_lightspeed`, `dt_gauge` | `problems/cosmo_amr/peak_amr.athinput:69-71, 102` | exists |

**Builds.** All eight under `.work/` (`build_cpu_v13`, `build_cpu_nofma_v13`, `build_cpu_mpi_v13`,
`build_omp_v13`, `build_gpu_v13`, `build_gpu_mpi_v13`, `build_gpu_h200_v13`, `build_gpu_mpi_h200_v13`) have
`PROBLEM:STRING=built_in_pgens` in `CMakeCache.txt`. The module `dyn_grmhd` is in each of them, but the
only generators that start a fluid on an EVOLVED spacetime (`pgen/dyn_grmhd/dyngr_tov.cpp`, `dynbbh.cpp`)
are user problems (`athenak/CMakeLists.txt:37, 81-85`; `pgen/pgen.cpp:929-931`) and are in none of them.
The built-in `shock_tube` and `linear_wave` start `dyn_grmhd` on a fixed flat spacetime only
(`shock_tube.cpp:297-308`). So no existing executable can run a fluid with Z4c from an existing deck.

**Decks and other tracks.**
- `problems/tests/fluid_tov_z4c.athinput`: a polytropic star with Z4c, octant, 32^3. Needs
  `PROBLEM=dyn_grmhd/dyngr_tov`. The only fluid-with-Z4c deck in `problems/`.
- `athenak/inputs/dyn_grmhd/{sod,whisky_tov,mag_tov,sgrid_bns_amr,kadath_bns}.athinput`: upstream.
- `problems/scalar/flrw_dust_field.athinput`: a scalar field whose oscillation averages to dust; not a fluid.
- `python/nrpic/expanding_ball.py`, `problems/ball/`: Track A's dust ball for particles (asymptotically flat).
- **Track A** (`origin/track/A-emd-pbh`; the copy on `delta/port` is stale) has the closest machinery:
  one curvature peak (the non-spherical profile family of arXiv:2609.14218, ellipticity e and prolateness
  p) in a periodic matter-era box, initial data through `cosmo/ic/make_field.py` (constraint solve on the
  torus), static and adaptive refinement, the finder in a periodic box, gauge studies
  (`periodic_threshold/`, `gauge/GAUGE.md`). Its matter is particles; its gate G2 is not passed (particle
  noise at one particle per cell delays the collapse by 18 to 33 per cent, `STATUS.md` headline). What
  transfers: decks, gauge table, finder settings, the literature locators of GAUGE.md section 1
  (arXiv:2608.13206, a radiation fluid in a periodic box with GRChombo: slicing
  -2 alpha (K - K_b), horizon masses, interior regularisation). What does not transfer: its difficulty.
  A radiation fluid has pressure, no shell crossing and no shot noise.
- `cosmo/ic/`: spectral tools on the torus (`cosmo_id.py`, `nrp_io.py`) that write `NRCOSMO1`.

## 2. What is missing (question 2)

| Item | Why | Size | Who |
|---|---|---|---|
| **C1** fluid in `nrpic_cosmo` from a file (format `NRCOSMO2`: full conformal metric, K, Ahat_ij, lapse, fluid energy density and velocity; `id = flrw` with `<mhd>` gives the homogeneous radiation universe) | no generator starts a fluid with Z4c in a periodic box; `NRCOSMO1` is conformally flat and carries no matter | about 250 lines in `pgen/nrpic/nrpic_cosmo.cpp`, six tests | core |
| **C2** lapse-ratio refinement without particles | the ladder is inside the particle module; `<z4c_amr> chi` uses an absolute threshold, wrong when chi falls as a^-2 everywhere | about 80 lines in `z4c/z4c_amr.cpp`; optional: nested static levels about the known peak position need no source | core |
| C3 radiation equation-of-state policy (p = e/3 exactly, no tracer) | NOT needed on the evidence of the shock tube (JOURNAL entry 2); kept in reserve should the tracer fail in a collapse | about 100 lines in `eos/primitive-solver/` | core, conditional |
| C4 a build of the release with the fluid tests | none needed for C1 (built-in generator); the star deck needs `PROBLEM=dyn_grmhd/dyngr_tov` as an upstream regression of `dyn_grmhd` in this tree | a build | core |
| Python: initial data from a zeta map (section 3), spherical reference profiles, reader of collapse runs | analysis side, outside the source tree | about 600 lines with tests | collapse agent |

Not requested now, named as risks (section 6): a cosmic-time 1+log lapse with an analytic K_b(t); a shift
whose damping follows the expansion; regularisation inside the horizon for long runs after formation.

## 3. Initial data (question 3) [DERIVED unless marked]

Units G = c = 1. Radiation background: a(t) proportional to t^(1/2), H = 1/(2t), 8 pi rho_b = 3 H^2, so
**a^2 H is constant**. Expansion parameter eps = k/(aH), proportional to a. Sign conventions of the code:
K = -3H in expansion, d_t gamma_ij = -2 alpha K_ij at zero shift.

### 3.1 Leading order

On super-Hubble scales the growing adiabatic mode is gamma_ij = a(t)^2 e^{2 zeta(x)} ghat_ij(x), with zeta
and the unit-determinant seed metric ghat_ij constant in time [LIT: Lyth, Malik, Sasaki astro-ph/0411220;
Shibata and Sasaki gr-qc/9905064]. The program's reader gives zeta(x) (DESIGN (2.1)); ghat_ij = delta_ij,
or the conformal metric of the dump where the audit subset has it. Below ghat = delta; for a general seed
replace partial derivatives by its covariant ones and "TF" by its trace removal.

### 3.2 Next order on the constant-mean-curvature slice K = -3H(t)

Write P_ij := R_ij^TF[e^{2 zeta} delta] = -(d_i d_j zeta - d_i zeta d_j zeta)^TF (from the Ricci tensor of
a conformally flat metric e^{2 phi} delta in three dimensions, R_ij = -(d_i d_j phi - d_i phi d_j phi) -
delta_ij (lap phi + |grad phi|^2)). The Ricci scalar is R = -a^-2 e^{-2 zeta}(4 lap zeta + 2 |grad zeta|^2)
(DESIGN (2.2)).

**Traceless extrinsic curvature.** With A_ij the traceless part of K_ij and At_ij = A_ij/(a^2 e^{2 zeta}),
the evolution equation at zero shift, to the order kept (alpha = 1 + O(eps^2); the stress of the fluid and
the second derivatives of the lapse enter at O(eps^4)):

    d_t At_ij + 3H At_ij = P_ij / (a^2 e^{2 zeta})  .

Because a^2 H is constant in radiation, the growing solution is constant: At_ij = P_ij e^{-2 zeta}/(3 a^2 H),

    A_ij = P_ij / (3H)                                   (radiation;  2 P_ij / ((3w+5) H) for p = w rho).      (C.1)

(Check, general w: At proportional to t^n with n = 1 - 4/(3(1+w)); c (n + 2/(1+w))/t = 1/(a^2 H) (2/(3(1+w)))/t
gives c = 2/(3w+5); the homogeneous solution decays as a^-3.)

**Metric.** d_t h_ij = -2 At_ij with gamma_ij = a^2 e^{2 zeta}(delta_ij + h_ij):

    h_ij = - e^{-2 zeta} P_ij / (3 (aH)^2)               (radiation;  -4/((3w+5)(3w+1)) in general).           (C.2)

(For dust the coefficient is 4/5, the number Track A quotes from arXiv:2609.14218 for the part its file
format cannot carry, `periodic_threshold/scripts/make_peak_ic.py` docstring.)

**Conformal factor at the same order (added 2026-12-04, JOURNAL entry 5; it was missing in the first
version of these notes and the linear check found it).** On K = -3H with zero shift,
d_t ln sqrt(gamma) = -alpha K, so the conformal exponent obeys d_t zeta_tot = H (alpha - 1) = -H delta_CMC/2
with the lapse of that slice; delta_CMC grows as a^2, hence

    zeta_tot = zeta - delta_CMC / 4                      (radiation;  -delta_CMC/(3(1+w)) in general),         (C.2b)

gamma_ij = a^2 e^{2 zeta_tot}(delta_ij + h_ij), with delta_CMC from (C.3) at leading order.

**Density, from the Hamiltonian constraint** R + (2/3)K^2 - A_ij A^ij = 16 pi E:

    delta_CMC = R/(6H^2) = -(1/3) e^{-2 zeta} (2 lap zeta + |grad zeta|^2)/(aH)^2 = -(4/3) Psi^-5 lap Psi /(aH)^2 ,  Psi = e^{zeta/2}.   (C.3)

The comoving-slice value is (2/3) of it, the form DESIGN 2.2 uses.

**Velocity, from the momentum constraint** D^j A_ij - (2/3) d_i K = 8 pi S_i. The contracted Bianchi
identity gives D^j R^TF_ij = (1/6) d_i R, so S_i = d_i R/(144 pi H) = H d_i delta_CMC/(24 pi); with
S_i = (4/3) rho_b u_i = H^2 u_i/(2 pi):

    u_i = d_i delta_CMC / (12 H)                         (2 d_i delta /(3 (1+w)(3w+5) H) in general).          (C.4)

It is O(eps^3) and a gradient: the growing mode carries no vorticity.

**Lapse on that slice** (not needed for the data; the code chooses its own slicing from the first step):
d_t K = K_b' with K uniform requires alpha - 1 = -(1+3w) delta_CMC/(3(1+w)) = -delta_CMC/2.

(C.1) to (C.4) should equal the long-wavelength solution of Shibata and Sasaki and of Harada, Yoo, Nakama
and Koga (arXiv:1503.03934) on the constant-mean-curvature slice [LIT: coefficient by coefficient].

### 3.3 The construction used: constraints solved for the fluid, exactly

A fluid, unlike a field, lets the constraints be solved algebraically for the matter. Choose the geometry,
read off the sources:

1. zeta(x) on the torus (band-limited; Fourier-interpolated to the root mesh; the peak moved to the box
   centre by a phase). Choose the start by eps_i (below); a_i = 1, H_i from eps_i.
2. gamma_ij = e^{2 zeta}(delta_ij + h_ij) with (C.2), normalised to unit determinant of the bracket;
   K_ij = -H_i gamma_ij + A_ij with (C.1), A_ij made traceless with respect to gamma_ij.
3. E := (R[gamma] + (2/3)K^2 - A_ij A^ij)/(16 pi) and S_i := D^j A_ij/(8 pi), computed from the FULL
   gamma_ij with spectral derivatives. Both constraints then hold identically in the continuum; in the code
   their residual is the truncation error of its stencils, which is the convergence test of the file.
4. Fluid with p = rho/3: E = rho (4W^2 - 1)/3, S_i = (4/3) rho W^2 v_i, hence (S^2 = gamma^ij S_i S_j)

       rho = -E + sqrt(4E^2 - 3S^2),     v_i = S_i/(E + rho/3),     W^2 = (3E + rho)/(4 rho).                  (C.5)

   (From 3S^2 = (3E + rho)(E - rho).) A solution exists iff S <= E, which holds by a wide margin at small eps.
5. Tracer rest mass for the ideal gas of the code: n = s rho_b^(-3/4) rho^(3/4) (uniform entropy per tracer,
   so the tracer stays a tracer), T = rho/(3n), s such that n m_b/rho is 1e-6 at the start (C2 of the
   journal bounds s).
6. alpha = 1, beta^i = 0 on the initial slice.

No elliptic solve, so no integrability condition on the torus and no restriction to conformal flatness.
The error of the data is the next order of the expansion. Measured against the exact linear growing mode
on uniform-expansion slices (JOURNAL entries 4 (ii), 5, 7; x = k/(aH) at the start): the momentum density
is off by (4/15) x^2 in relative terms for every variant (the next order of A_ij is not in the data); the
density by x^2/9 without any metric correction, x^2/6 with h_ij alone, and by O(x^4) with h_ij and (C.2b).
The difference is a decaying mode and is measured in a run by repeating it at two eps_i.

**If C1 were restricted to the conformally flat format** (psi, K, Ahat_ij as `NRCOSMO1`, plus the fluid):
drop h_ij, keep steps 3 to 6. The constraints still hold exactly; the data differ from the growing mode at
relative O(eps_i^2) in the density as well (coefficient 1/9 for a linear wave). Usable as a first step and
as a control; (C.2b) alone can be kept in that format, since it only changes psi, and by the same linear
algebra it leaves -x^2/18 (derived, not run).

### 3.4 Where to start, and what the box is

- **The box is the member's own box.** The NR members are periodic with L = 4 wavelengths of the peak
  scale (DESIGN section 4: n_p = 4); for a narrow peak r_m is about 2.74/k_p, so L is about 9.2 r_m (the
  design's 14 cells per r_m at 128^3). The zeta map is already a periodic field on that torus. Nothing is
  cut, windowed or matched: the selected peak keeps its whole environment (neighbouring peaks, the long
  modes of the box). The box mean is the flat background: modes longer than the box are absent, as in the
  inflation runs (limit 4 of DESIGN 1.1).
- **Images.** Sound travels a comoving distance eta/sqrt3. A decision (horizon or dispersal) by eta of
  about 5 r_m means a sound radius of 2.9 r_m against a half box of 4.6 r_m [ESTIMATE]; near-critical
  members that last longer are flagged, not trusted.
- **Start.** The peak scale re-enters when R_m H = 1, R_m = a r_m e^{zeta_bar(r_m)}. The map also holds
  modes up to k_max = 8 k_p (128^3) or 16 k_p; they re-enter first. For the expansion to hold for the WHOLE
  map, k_max/(a_i H_i) <= 0.3, which puts the start a factor of about 75 (150) in a before the entry of
  r_m. In the conformal-time gauge this costs almost nothing: eta = 1/(aH), so the entire super-Hubble
  stage is the first 1/75 of the conformal time to entry.
- **What this adds to the threshold criteria.** The short modes re-enter, become sound waves and act on
  the peak before it decides. A spherical threshold computed on a smoothed profile does not contain this.
  The run decides between the shell criterion (sensitive to the band cut, DESIGN 2.3) and the averaged one.
  Numerically: at 128^3 the shortest wave has 4 root cells, so level 1 of the refinement (the central half
  box, 8 cells per shortest wave, 28 per r_m) is where the answer is resolved; outside it the short waves
  are damped by the scheme. A run with the map low-passed at 4 k_p is the control.

### 3.5 What survives, what does not

| Survives | Why |
|---|---|
| the full non-linear zeta(x): amplitude, profile, ellipticity, prolateness, neighbours | it IS the leading-order datum; no symmetry is assumed anywhere |
| type I and type II | (C.1) to (C.5) hold for any zeta, including 1 + r zeta_bar' < 0 (areal radius not monotonic); E > 0 at small eps |
| a frozen tensor part of the metric | through the seed ghat_ij, where the dump has gt_ij |
| the O(eps^2) tidal field around the peak | A_ij and h_ij of (C.1), (C.2) |

| Does not survive | Why |
|---|---|
| the reheating history | **instant reheating**: the perturbation is taken as conserved from the reading slice to the radiation era and the fluid is radiation from the first step. Across a sudden change of w on a uniform-density comoving surface, gamma_ij and K_ij are continuous and both constraints (which do not contain the pressure) stay satisfied; only the O(eps^2) coefficients change, from 2/(3w+5) of the old era to 1/3, and the difference decays. A slow transition changes thresholds through w(t): not modelled |
| the rest of inflation after N_f | limit 2 of DESIGN 1.1, unchanged |
| decaying modes and momenta of the NR state (Pi, At_ij at N_f) | the map keeps zeta only; they decay as a^-3 |
| regions without a zeta (class T of DESIGN 2.6) | no adiabatic datum exists; excluded as before |
| vorticity | the growing mode has none; spin can only come from later non-linear torques, which the run contains |

The alternative "start the fluid from the NR state itself" (3+1 data of the dump with the field replaced
by radiation) needs the run to reach the end of inflation, a non-linear change of slice from geodesic to
uniform density, and a reheating model. None exists; the zeta map is exactly the leading-order result of
that operation, so nothing is lost at the order the program already works at.

### 3.6 Exact reference for the equation-of-state test (C2)

Riemann problem of p = e/3 in flat space, sound speed c = 1/sqrt3. Left-going rarefaction from a state at
rest: the Riemann invariant artanh v + (sqrt3/4) ln e is constant, so artanh v = (sqrt3/4) ln(p_L/p), and
the fan is x/t = (v - c)/(1 - v c). Right-going shock into a state at rest (Taub): relative velocity
v^2 = (p - p_R)(e - e_R)/((e_R + p)(e + p_R)) = 3 (p - p_R)^2/((3 p_R + p)(3 p + p_R)); shock speed
V_s^2 = (p - p_R)(e + p_R)/((e - e_R)(e_R + p)) = (3p + p_R)/(3 (3 p_R + p)). The plateau is where the two
velocities agree. Coded in `scripts/radtube_check.py`.

## 4. Validation (question 4)

Order, each with a prediction written before it runs. Literature values [LIT] are targets only after the
knowledge base confirms them.

| Step | Test | Passes if |
|---|---|---|
| V0 | homogeneous radiation universe (`id = flrw` with the fluid), factor 100 in a | rho a^4 constant to 1e-6, constraints at rounding, lapse as the gauge predicts |
| V1 | file data of a small-amplitude plane wave, start at eps = 0.05, through re-entry | zeta constant to O(eps^2) before entry; after it the density contrast follows the linear transfer function of radiation (closed form in j1) to 1 per cent; constraint residual converges at the order of the stencil |
| V2 | spherical profiles of the one-parameter family of arXiv:1907.13311 with shape parameter q = 0.5, 1, 3 (q as in DESIGN 2.4; I believe the family is C = C_m (r/r_m)^2 exp[(1 - (r/r_m)^(2q))/q] in the radial coordinate of the curvature form of the metric, for which the factor 1 - (3/2)C of DESIGN 2.4 appears on conversion to the zeta coordinate: explicit form and coordinate [LIT K5]); bisection in amplitude at two resolutions and two eps_i | critical C(r_m) = 0.457, 0.489, 0.553 (the formula of DESIGN 2.5, arithmetic in section 9; [LIT K5] that simulations agree with it to about 2 per cent) within 2 per cent, and the averaged compaction at threshold within 2 per cent of 2/5 [LIT K5] |
| V3 | mass against distance from threshold for one profile, three supercritical members | exponent 0.36 within 0.04 [LIT]; optional, costs refinement |
| V4 | one type-II member | a horizon forms [LIT K6] |
| V5 | the non-spherical family of arXiv:2609.14218's profile with (e, p) as in Track A, radiation | sign and size of the shift of the threshold with ellipticity against the published 3-D radiation result [LIT: Yoo, Harada, Okawa arXiv:2004.01042] |
| V6 | controls on one NR peak: eps_i halved; map low-passed at 4 k_p; conformally flat data against full data; gauge variant; one more level | critical amplitude moves by less than 0.5 per cent each, or the shift is reported as a systematic |

Only after V0 to V2 hold is a three-dimensional peak run for a number.

Classification of a run: BLACK HOLE if the finder accepts a trapped surface in three consecutive searches
(Track A's rule, `periodic_threshold/DESIGN.md` section 5); NO BLACK HOLE if the central lapse has
recovered past its background value and max C < 0.2 after the bounce; UNDECIDED otherwise (counted, rerun
with one more level, never dropped).

## 5. Cost (question 5) [ESTIMATE; to be replaced by the first measured run]

Mesh: root = the member mesh (128^3 over 9.2 r_m, 14 cells per r_m); level 1 the central half box (128^3
cells); levels 2 to 5 about 96^3 cells each around the peak, finest spacing r_m/448. About 7.7e6 cells,
blocks of 32^3 with 4 ghost cells (stored cells 1.95 times that). Memory about 15 GB at 1 kB per stored
cell (Z4c three registers, ADM, sources, the fluid with face fields; the scalar-field runs measure 0.5 kB
per cell, DESIGN 5.1): fits one A100 of 40 GB.

Steps: one global step, no subcycling (`z4c_newdt.cpp`), d eta = 0.25 dx_min in the conformal-time gauge.
The super-Hubble stage needs only root and level 1 (about 100 steps). From entry to a decision, about
5 r_m of conformal time; with all levels 9000 steps, with levels switched on as the peak contracts about
5000. 5000 x 7.7e6 = 4e10 cell updates. Speed: the scalar-field runs make 1.2e7 cell updates per second on
an A100 (256^3 in 1.40 s, DESIGN 5.1); with the fluid (reconstruction, Riemann solver, primitive recovery)
and block overhead I take 5e6. Result: about 2.2 card-hours; range **2 to 6 A100 card-hours per run**.
An H200 is not needed (memory) and is charged three times as much.

How many runs. The abundance responds to the threshold as d ln beta/d ln X_c = -nu^2 (DESIGN 2.3): at
nu = 8 one per cent in the threshold is a factor 1.9 in beta. A scatter s of the true threshold about the
criterion multiplies beta by exp(nu^4 s^2/2): 1.2, 2.3, 6.3 for s = 1, 2, 3 per cent. So the leg must
deliver, for the criterion variable X (averaged or shell), the mean offset to about 0.7 per cent and the
scatter to about 20 per cent of itself. This is the offset and width of the collapse sigmoid that section
08 of the paper already carries as w_c.

- Per peak: the critical amplitude lambda_c of the family zeta -> lambda zeta by bisection, bracket of 16
  per cent, 4 halvings, 5 runs (the predicted threshold is the first guess): X at threshold to 0.5 per cent.
- Peaks: N = 16 gives the mean offset to sqrt(s^2 + 0.5^2)/4 = 0.76 per cent at s = 3 and the scatter to 18
  per cent of itself; N = 32 gives 0.54 and 13.
- Runs: validation about 50 (V2: 3 profiles x 6 x 2 resolutions = 36; V0, V1, V3 to V6 about 14); pilot
  16 peaks x 5 = 80; full 32 x 5 = 160.
- Card-hours: validation 100 to 300; pilot 160 to 480; full 320 to 960. **Validation plus pilot: 260 to
  780. Validation plus full: 420 to 1260.** DESIGN section 0 has 3918 card-hours with about 1450 planned.

Gate: after the first V2 member the cost per run is measured. Above 8 card-hours per run the leg is cut to
V2 plus 8 peaks, or stopped in favour of section 7.

## 6. Risks

1. **Nothing here has run.** The fluid with Z4c in an expanding periodic box, with refinement, the
   cosmological lapse and the finder: every part exists, the combination has never been executed in this
   tree. Track A needed weeks for the same combination with particles (DESIGN 7.1, S9).
2. **Gauge.** The conformal-time lapse does not avoid singularities by itself; Track A adds the driver to
   constant mean curvature or the relaxed lapse. Published radiation runs use -2 alpha (K - K_b) and a
   scaled Gamma driver, and zero shift fails late (arXiv:2608.13206, read by Track A). For a threshold only
   the first trapped surface is needed, not the long evolution after it, which removes the hardest part.
3. **Tracer equation of state.** p = e/3 only up to n m_b/e, which grows as a in expansion (C2 bounds it).
4. **Primitive recovery** at enthalpy per rest mass of 1e6 and beyond (C2).
5. **Resolution of near-critical members.** The mass falls as (X - X_c)^0.36; at 0.5 per cent from
   threshold the hole is still 0.4 horizon masses, so 1 per cent accuracy does not need the critical regime.
   Finer than that is out of scope.
6. **Short waves.** Root-mesh damping of the band edge may itself move the threshold; V6 measures it.
7. **Cost.** Uncertain by a factor of three until measured.
8. **Literature targets from memory.** No V-step is passed against an unverified number.
9. **Core's queue.** C1 competes with S6, which blocks the abundance itself and comes first.

## 7. Fallback that would satisfy a referee

If the leg does not deliver in time, the collapse step is reported as a measured band, not a number:

1. beta for every prescription: averaged compaction at 2/5; shell with delta_c(q); fixed delta_c in
   {0.40, 0.45, 0.50, 0.587}; each with type II in and out, and with the mass law's K in {3, 4, 6}.
2. A smeared threshold: p_coll = Phi((X - X_c)/(s X_c)) with s in {0, 1, 2, 4} per cent and X_c shifted by
   +-2 and +-5 per cent, which is what non-sphericity and environment could do; the factor exp(nu^4 s^2/2)
   is shown against the measured tail.
3. Headline quantities that are first-order insensitive to the prescription: the ratio beta_NR/beta_deltaN
   at the SAME prescription (DESIGN risk R2), and the amplitude of the power spectrum at which f_PBH = 1,
   which moves by twice the fractional threshold shift (2 to 10 per cent for 1 to 5 per cent), small beside
   the differences between the rungs of the ladder.
4. The geometric diagnostic C_R - C[zeta_bar] of DESIGN (2.5) and the ellipticity and prolateness of every
   selected peak, with the published non-spherical correction applied as one more prescription [LIT].
5. The V2 spherical reproduction alone (about 100 to 300 card-hours, needs C1) is already a useful half
   step: it shows the code of the paper reproduces the thresholds it borrows.

## 8. Literature statements to verify (for the knowledge base; extends K5, K6, K13)

| Id | Statement as used | Believed source |
|---|---|---|
| CK1 | Long-wavelength solution on the constant-mean-curvature slice for p = w rho: A_ij coefficient 2/(3w+5), h_ij coefficient -4/((3w+5)(3w+1)), delta = -(4/3) Psi^-5 lap Psi/(aH)^2, u_i = 2 d_i delta/(3(1+w)(3w+5)H), lapse perturbation -(1+3w) delta/(3(1+w)); signs in their conventions | Shibata, Sasaki gr-qc/9905064; Harada, Yoo, Nakama, Koga arXiv:1503.03934 |
| CK2 | zeta and the seed metric are conserved on super-Hubble scales for adiabatic perturbations at full non-linear order | Lyth, Malik, Sasaki astro-ph/0411220 |
| CK3 | Numerical thresholds for the profile family of q: values at q = 0.5, 1, 3, and the accuracy (about 2 per cent) of the analytic delta_c(q); averaged compaction 2/5 | Escriva, Germani, Sheth arXiv:1907.13311; Musco arXiv:1809.02127 |
| CK4 | Critical exponent 0.36 (0.3558) and the range of K for a radiation fluid | Niemeyer, Jedamzik astro-ph/9709072; Musco, Miller, Polnarev arXiv:0811.1452 |
| CK5 | Three-dimensional non-spherical collapse in radiation: set-up (gradient-expansion data, resolution, stretched coordinates), threshold of the spherical member, shift with ellipticity | Yoo, Harada, Okawa arXiv:2004.01042; Escriva, Yoo arXiv:2410.03451 |
| CK6 | Type II: collapses; set-up used to evolve it | Uehara, Escriva, Harada, Saito, Yoo arXiv:2401.06329 (K6) |
| CK7 | Radiation fluid in a periodic box: gauge, resolution, cost per run, horizon-mass accuracy | arXiv:2608.13206 (locators in Track A `gauge/GAUGE.md`) |
| CK8 | Throughput of AthenaK's `dyn_grmhd` with Z4c on an A100 (cell updates per second) | the AthenaK dynamical-spacetime GRMHD method paper (id not known to me) |
| CK9 | Linear transfer of the density contrast through re-entry in radiation, for V1 | standard; any textbook form |

## 9. Arithmetic (by hand; no machine)

- delta_c(q) = (4/15)/Sum_n Prod_{m<=n} (5/2 + m q)^-1 (`analysis/threshold.py`). q = 0.5: sum = 0.4 +
  0.1333 + 0.0381 + 0.0095 + 0.0021 + 0.0004 + 0.0001 = 0.5836, delta_c = 0.4569. q = 1: 0.4 + 0.1143 +
  0.0254 + 0.0046 + 0.0007 + 0.0001 = 0.5452, delta_c = 0.4891. q = 3: 0.4 + 0.0727 + 0.0086 + 0.0007 =
  0.4821, delta_c = 0.5532.
- exp(nu^4 s^2/2) at nu = 8: nu^4 = 4096; s = 0.01, 0.02, 0.03: exp(0.205), exp(0.819), exp(1.843) = 1.23,
  2.27, 6.3.
- Shock tube: p* = 0.314, v* = 0.463, V_s = 0.752 (by hand; the script gives the digits).

## 9. The initial-data writer and its checks (2026-12-04, JOURNAL entries 4 to 8)

Files: `radiation_id.py` (writer `radiation_id(zeta, L, H, order)`, orders `cf`, `h`, `full`; independent
checker `constraints(data, D)` with spectral or finite-difference derivatives; the docstring lists the 20
arrays C1 must read), `qfamily.py` (the spherical family in full, zeta(r) table and lay-down on the torus),
`scripts/check_id.py`, `scripts/check_cusp.py`, `refprofiles/` (q = 0.5, 1, 3 at C_m = delta_c x 0.90,
0.95, 1.00, 1.05, 1.10; columns r/r_m, zeta, C, R/r_m; written by run orch-20261204-155749-8b3f79b).
Nothing is written in a code format yet: `radiation_id` returns arrays, and the file layout waits for C1.

| Check | Result | Runs |
|---|---|---|
| (a) constraints, smooth map | 3e-13 at 64^3 (rms residual / rms perturbation source) | 155233-d5ef56f, 155749-8b3f79b |
| (a) constraints, real map (zeta_1 of M1 smoke member p1e-2_n128; FIRST ORDER only) | native 128^3: 2.7e-3 (H), 8.9e-4 (M); 192^3: 2.2e-5, 5.4e-6. E > 0, S/E < 4e-4. My predicted bound 1e-3 for the native Hamiltonian residual failed by 2.7; convergence is spectral. | 155338-97eb8ea, 155749-8b3f79b |
| (a) the same seen with fourth-order differences | 0.078, 0.050 native (4 points per shortest wavelength); 0.018, 0.011 at 6 points. Requirement on the restart mesh, section 4. | same |
| (b) linear wave against the exact growing mode | momentum +(4/15) x^2; density +x^2/9 (cf), +x^2/6 (h), -0.016 x^4 (full). Found (C.2b) missing. | 155233-d5ef56f, 155749-8b3f79b |
| (c) spherical peaks give back C(r) | within 7e-3 C_m to 2 r_m (mesh floor at the centre), maximum at r_m within 1e-3; at r_m the difference is 5e-4, 1.3e-4, 3e-5 for 1/(H r_m) = 0.1, 0.05, 0.025 (q = 1). | 155749-8b3f79b |
| q = 0.5 profile | NOT smooth at the centre (r^3 term): constraints 2.8e-2 and 9.3e-2 at 128^3, 6.9e-3 and 4.2e-2 at 192^3; q = 0.75: 1.8e-3 and 8.3e-3; q = 1: 3e-7; q = 3: 1e-9. | 155749-8b3f79b, 161153-5550e18 (stopped), 161527-df21fd7 |

Open: the real-map check is on a first-order zeta with rms 0.13 (maximum 0.62; times 1.6, maximum 0.99,
gives 7.0e-3 and 2.3e-3 native, 9.6e-5 and 2.3e-5 at 192^3). It has to be repeated on a nonlinear zeta map
of a production member when one exists, and on the peak sub-box at the restart resolution.

## 10. Inputs and references for the tests of source item C1 (2026-12-04, JOURNAL entries 9 and 10)

Units of every file: G = c = 1, H_i = 1 at a_i = 1 (`<problem> hubble = 1.0`). Files are NRCOSMO2 as
written by `nrcosmo2.py`: 8 bytes magic, 3 int64, then **19** arrays (psi; K; alpha; Ahat xx, xy, xz, yy,
yz, zz; gt xx, xy, xz, yy, yz, zz; rho; u_x, u_y, u_z), first index fastest, at cell centres
x = x1min + (i + 1/2) dx. The draft of the request says "20 arrays" after listing these 19: a miscount.
Binary files stay in the run directories under `/work/hdd/bfvt/hwang57/nrpic/scratch/orch/`; their
checksums are in `c1_inputs/SHA256SUMS*`; the generator is `scripts/make_c1_inputs.py`.

| Test | File (run directory) | Mesh the deck must have | Notes |
|---|---|---|---|
| round trip | `roundtrip_test.nrcosmo2` (orch-20261204-180303-bdc4627) | (5, 6, 7) | bit for bit; NRCOSMO1 stretch identical to `cosmo/ic/nrp_io.write_fields` |
| F2 | `f2_flrw_radiation_n32.nrcosmo2` (same) | 32^3, any box | psi = 1, K = -3, alpha = 1, Ahat = 0, gt = identity, rho = 3/(8 pi) = 0.1193662073189215, u = 0 |
| F3 | `f3_wave_n32.nrcosmo2`, `f3_wave_n64.nrcosmo2` (same) | (32, 16, 16) over (lambda, lambda/2, lambda/2); (64, 16, 16) over (lambda, lambda/4, lambda/4); lambda = 2 pi/0.05 = 125.66370614359172 | zeta = 1e-3 cos(k (x - x1min)), k = 0.05; cubic cells |
| F6 | `f6_q1_above_n64.nrcosmo2`, `f6_q1_below_n64.nrcosmo2` (orch-20261204-182109-cd31c7e; identical bytes in orch-20261204-180603-5e3c97f) | 64^3 over [-46, 46)^3, deck `decks/f6_peak.athinput` | q = 1, C_m = 1.2 and 0.8 delta_c, r_m = 10, peak at the origin |
| (F6, finer file) | `f6_q1_above_n256.nrcosmo2`, `f6_q1_below_n256.nrcosmo2` (orch-20261204-182109-cd31c7e) | usable only if the reader accepts a file finer than the root | see the format note below |

**F3 reference.** `c1_inputs/transfer_mu0.txt` (the conformal-time lapse, `lapse_harmonic = 1/3`,
`lapse_kdriver = 0`, zero shift) and `transfer_mu1.txt` (`lapse_kdriver = 1`). Columns: x = k/(aH), a,
code time t = a - 1, delta/zeta, phi/zeta, A/zeta, kappa/zeta, Theta/zeta, and for mu = 0 delta/zeta by
the second route. delta is the contrast of the fluid-frame energy density at fixed coordinates on the
code's slices; phi = -(1/2) ln(chi a^2); A = alpha/a - 1. To compare: Fourier amplitude at k of rho/<rho> - 1
along x, divided by 1e-3, against column 4 at t = a - 1 = x/0.05 - 1. Derived two ways that agree to
3.7e-7. Landmarks (mu = 0): delta/zeta = 0.4283 at x = 1; +4.252 at x = 4.75; -4.053 at x = 10.60;
+4.023 at x = 16.13. phi/phi_i - 1 = -9.2e-3 at x = 0.3 and -0.107 at x = 1: the draft's "zeta read from
chi constant to 1e-4 until x = 0.3" holds only as an absolute statement at amplitude 1e-3. The two gauges
differ by up to 21 per cent of the maximum, so the table must be the one of the lapse actually run.
Initial-slice residuals of the F3 files with centred differences of order 2, 4, 6 (relative to the rms
perturbation source): Hamiltonian 1.3e-2, 9.9e-5, 8.1e-7 at 32 cells and 3.2e-3, 6.2e-6, 1.3e-8 at 64
(ratios 3.98, 15.94, 63.6); momentum half of these.

**Format note for C1 (measured, JOURNAL entry 10).** A file on a 64^3 root, interpolated cubically to the
finest level of the F6 deck, starts there with a Hamiltonian residual of 0.16 (above threshold) and 0.08
(below) of the local perturbation source; from a 256^3 file 6e-3. Good enough for F6's yes/no at +-20
per cent, not for a threshold to 1 per cent. Proposed: allow n_file = 2^p n_root.

**Cost of an F6 run [ESTIMATE].** 687 blocks of 16^3, 2.8e6 cells, about 10 GB; 2700 steps to t = 60;
7.6e9 cell updates; at 2e6 to 5e6 per second on an A100: 0.4 to 1.1 card-hours. Prediction: 1 card-hour
per run, at most 2.

## 11. V2: spherical thresholds to one per cent (plan and inputs; 2026-12-04, JOURNAL entries 12, 14)

**What is reproduced.** The threshold of the compaction maximum, delta_c(q), of the one-parameter family
of `qfamily.py` (areal C(R) = C_m R^2 exp[(1 - R^(2q))/q]) in a radiation universe. Reference values: the
formula of `analysis/threshold.py` [LIT K5: arXiv:1907.13311; its stated accuracy against simulations, 2 per
cent, and the simulation values themselves (arXiv:1809.02127 and the spherical-code papers it cites) are
to be supplied by the knowledge base; not fetched here]:

| q | 0.5 | 0.75 | 1 | 1.5 | 2 | 3 | 5 | 10 |
|---|---|---|---|---|---|---|---|---|
| delta_c (formula) | 0.456946 | 0.474732 | 0.489191 | 0.511720 | 0.528745 | 0.553156 | 0.582426 | 0.615195 |
| central zeta at threshold | 1.0897 | 0.9733 | 0.9094 | 0.8414 | 0.8063 | 0.7718 | 0.7471 | 0.7338 |
| R_m/r_m at threshold | 1.583 | 1.484 | 1.428 | 1.366 | 1.331 | 1.290 | 1.247 | 1.200 |

(run orch-20261205-002626-1df20ae; the averaged compaction is 0.4 at each to 1e-9, as it must be.)
The comparison is with the SIMULATION values of the literature; the formula is itself a fit, so "to one
per cent" means against those numbers once the knowledge base has them, and against the formula at its
own accuracy meanwhile.

**Which q.** q = 1 and q = 3 first (smooth; spectral data good to 3e-7 and 1e-9 on 128^3). The broad end at
q = 0.75. q = 0.5 only with a tolerance of its own (kink at the centre, entry 8). Three thresholds.

**Deck and meshes.** `decks/f6_peak.athinput` with the file changed: root 64^3 over [-46, 46)^3 (r_m = 10,
start 1/(H r_m) = 0.1), file mesh 256^3 (p = 2), static levels to r_m/111 over +-0.43 r_m, and the C2
lapse ladder for levels 5 and 6 (r_m/222, r_m/444) once it exists: near threshold the collapsing region
shrinks and the static levels alone will not hold a run within a few per cent of delta_c. Finest-level
start residual from the 256^3 file: 3e-3 to 4e-3 of the local source (q = 1), 1e-3 (q = 3).

**Decision per run.** COLLAPSE: the finder accepts a surface in three consecutive searches with
non-decreasing irreducible mass. DISPERSAL: min(alpha)/<alpha> has passed its minimum and is back above
0.9, and max(rho)/<rho> is below 2 and falling over one r_m of conformal time. Neither by tlim: restart
once with tlim doubled; then UNDECIDED, reported, and the bracket is not narrowed with it.

**Bisection.** In C_m/delta_c(q): first bracket 0.95 and 1.05 (files written: `v2/SHA256SUMS`, run
orch-20261205-002626-1df20ae), then halving: 1.00; +-0.025; +-0.0125; +-0.00625. Six runs give the
threshold to +-0.3 per cent of delta_c if every run decides; near-threshold runs last longer (the
lifetime grows as -ln|C_m - C_c|), which is why the ladder is needed. If the first bracket does not
straddle (both collapse or both disperse), that is already a result at the 5 per cent level and goes to
the coordinator before more cards are spent.

**Convergence and systematics (q = 1 only, at the two ends of the final bracket; each must leave the
decision unchanged, else the bracket is widened until it does and that width is the error):**
(i) spacing: root 128^3 with the same file and levels (all spacings halved); (ii) start: 1/(H r_m) = 0.05;
(iii) box: 13.8 r_m instead of 9.2 (root 96^3); (iv) gauge: `lapse_kdriver` 0.5 against 1; (v) tracer:
1e-10 against 1e-8; (vi) order of the data: "cf" against "full" (the decaying mode). The stated
threshold error is the largest of the bracket width and these.

**Cost [ESTIMATE until F6 has run].** Base run 2.8e6 cells, 2700 steps to t = 6 r_m: 1 card-hour (0.4 to
2). Near threshold, with two ladder levels and twice the time: about 3. Per q: 2 + 4 runs, about 12
card-hours. Convergence set: 6 variations x 2 runs x 2 to 4 card-hours, about 35. Three q: **about 70
card-hours, 140 with a factor two in hand**; all on the interactive lane in one-hour segments with
restarts.

**Order.** F6 first (it is V2 at +-20 per cent and gives the measured cost). Then q = 1 bracket and
bisection, the convergence set, then q = 3 and 0.75.

## 12. Initial data from an NR member (2026-12-04, JOURNAL entries 11, 13, 14)

Module `nr_member_id.py`, test `scripts/member_test.py`. Steps: reader's zeta at N_f (never zeta_S) ->
box mean removed -> the criterion agent's peak (centre, r_m) -> units H_i = 1, a_i = 1 with the start set
by the SHORTEST carried wave, k_max/H_i = 0.3 -> Fourier interpolation to the file mesh 2^p x root with
the peak moved to the origin -> `radiation_id(order = "full")` -> NRCOSMO2 -> deck with static levels
about the origin. The whole periodic box goes in.

Test on M1 smoke member p1e-2_n128 (run orch-20261204-183906-1ab37be; sigma = 0.129, maximum 0.74):

| | native 128^3 | file 256^3 |
|---|---|---|
| Hamiltonian, spectral checker | 5.0e-3 | 7.5e-7 |
| momentum, spectral checker | 1.0e-3 | 2.1e-7 |
| Hamiltonian, fourth-order differences | 0.078 | 6.0e-3 |
| momentum, fourth-order differences | 0.050 | 3.7e-3 |

E/rho_b in [0.987, 1.006], |S|/E below 2.5e-4, the file reproducible bit for bit. The 256^3 file is
2.55 GB and takes 2 minutes on 16 cores.

**The start is not 1/(H r_m) = 0.1.** With modes to n = 32 that puts the short waves at k/H of 1 to 4
(inside the Hubble radius), where the data are not the growing mode: the box mean of the density departs
from its gradient-expansion value by 11 to 24 per cent there, against 1 per cent at k_max/H = 0.3. The
path starts at k_max/H = 0.3, i.e. 1/(H r_m) = 0.3/(k_max r_m), 0.007 to 0.03 for the peaks of this
member. In conformal time this costs nothing.

**Which compaction (a finding for the criterion; JOURNAL entries 13, 14).** On a member, three "compactions"
of the same peak differ at second order in the gradients of the short modes: the reader's (angular mean of
zeta), the geometric one of DESIGN (2.5) (area-weighted mean of the Ricci scalar), and a mass excess from
separately averaged density and conformal factor. For the test peak at its shell radius: +0.107, +0.070,
-0.047. The differences are the box-mean terms -10 : -2 : +2 times <|grad zeta|^2> r^2/9 for coordinate,
area and proper-volume weighting, of order 0.2 at 6.5 cells and 3 at 27 cells for sigma = 0.13. They vanish
for a spherical profile. Consequences: the criterion variable must state its weighting; diagnostics
"relative to the background" in a run must use the box mean at that time (on K = -3H the box-mean energy
density is not 3H^2/8 pi); and only the evolution says which, if any, predicts collapse.

## 13. The pilot (specification; nothing run)

**Peaks.** Chosen by the criterion agent from the screened strata; this leg takes (member, dump, centre,
r_m) per peak. Requested spread: 16 peaks in four bins of the criterion variable X about its expected
threshold X_c (X/X_c in 0.85-0.95, 0.95-1.00, 1.00-1.05, 1.05-1.15), four per bin, from at least 8
different members; then 16 more in the two middle bins.

**Per peak.** One file (256^3 from a 128^3 member, p = 1; 2 minutes of 16 cores, 2.6 GB) and one deck
written by `nr_member_id.deck_text`: root = the member's 128^3, blocks 32^3, static levels 1 to 3 as the
central half, quarter and eighth of the box (for a box of 9 to 20 r_m: 13 to 52 cells per r_m on level 3
and up), then the C2 ladder to at least r_m/200 where the lapse falls. Gauge and fluid as F6. Start at
k_max/H = 0.3. tlim: 6 r_m of conformal time after the entry of r_m.

**What decides a run.** As V2: COLLAPSE (three consecutive accepted surfaces, non-decreasing mass), DISPERSAL
(lapse ratio back above 0.9 and max density contrast below 2 and falling), else UNDECIDED after one
extension. Recorded per run: the time and mass of the first surface, the minimum lapse ratio, the maximum
density, the constraint norms inside and outside the refined region, and the three compactions of section
12 on the initial slice.

**What is measured.** (1) The outcome of each NR peak as it is: 16, then 32, yes/no values against X; a
logistic fit gives X_c and the width s of the transition (the scatter of the true threshold about the
criterion). (2) For 8 of the 16 (then 16 of the 32) the peak's own threshold by rescaling zeta -> lambda
zeta of the whole box (a controlled deformation, not a member) and bisecting in lambda to 3 per cent
(3 more runs each): the criterion variable at lambda_c, peak by peak, which measures s directly.

**Cost [ESTIMATE].** Root 128^3 with three static levels: 232 blocks of 32^3, 7.6e6 cells, about 15 GB;
2700 to 5000 steps; 2e10 to 4e10 cell updates; **2 to 5 card-hours per run** at 2e6 to 5e6 updates per
second (to be replaced by F6's measured rate). First stage: 16 + 24 = 40 runs, **80 to 200 card-hours**.
Second stage the same again: 160 to 400 in all. One card each, interactive lane in one-hour segments or
the batch partition when it moves; task prefix 12-.

**Gates.** After F6: the measured rate replaces the estimate; above 8 card-hours per pilot run the
second stage is cut to the as-is runs (16 more, no rescaling). After V2 at q = 1: if the spherical
threshold is not reproduced within 2 per cent the pilot does not start. After the first 8 pilot runs: if
more than 2 are UNDECIDED the ladder or the gauge is revisited before the rest.
