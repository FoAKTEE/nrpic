# Journal of the collapse-leg scoping

Worktree `wt/pbh-collapse`, branch `delta/pbh-collapse` (from `delta/port` bb3ec3b9c). Owner id of the
runs: orch. Predictions are written here BEFORE a test runs; outcomes follow, failed ones included.
Labels as in DESIGN.md: [VERIFIED] read in this tree at the locator given; [DERIVED] in README.md;
[ESTIMATE]; [JUDGEMENT]; literature from memory is marked \verify{} in the section and listed in
README.md section 8. Nothing was fetched from the web; nothing was computed on the login node.

## 2026-12-04 09:20 CST, entry 0: what was read

- `AGENT_RULES.md`, `DESIGN.md` 0, 1.1, 1.2, 2, 4, 5, 15, `analysis/threshold.py`, `techpaper/sections/09-collapse.tex`.
- Source tree `athenak/src/` at bb3ec3b9c (release core-v0.13), read only: `dyn_grmhd/`, `eos/primitive-solver/`,
  `eos/primitive_solver_hyd.hpp`, `coordinates/{coordinates,excision}.cpp`, `z4c/{z4c,z4c_calcrhs,z4c_amr,
  z4c_tasks,fastflow}.cpp`, `mesh/{meshblock_pack,mesh_refinement}.cpp`, `pgen/pgen.cpp`,
  `pgen/nrpic/nrpic_cosmo.cpp`, `pgen/tests/{shock_tube,linear_wave}.cpp`, both `CMakeLists.txt`.
- Builds `.work/build_*_v13/CMakeCache.txt` (eight): every one has `PROBLEM=built_in_pgens`.
- Decks: `problems/tests/fluid_tov_z4c.athinput`, `athenak/inputs/dyn_grmhd/*.athinput`,
  `problems/cosmo_amr/peak_amr.athinput`, `problems/scalar/flrw_dust_field.athinput` (a scalar field, not a
  fluid), `python/nrpic/expanding_ball.py` (dust ball for particles).
- Track A through git (`origin/track/A-emd-pbh`, never edited): `tracks/A-emd-pbh/STATUS.md`,
  `gauge/GAUGE.md`, `periodic_threshold/{README.md,scripts/make_peak_ic.py}`; `cosmo/ic/make_field.py`.

Finding that decides test 6 of the brief: the module `dyn_grmhd` is compiled into every existing build and
Z4c with it, but no problem generator of those builds initialises a fluid together with a Z4c spacetime.
`dyngr_tov` (the star of `fluid_tov_z4c.athinput`) needs a build with `PROBLEM=dyn_grmhd/dyngr_tov`, which
does not exist under `.work/`; the built-in `shock_tube` and `linear_wave` fill the ADM variables of a FIXED
flat spacetime (`<adm>` block; `shock_tube.cpp:297-308`) and never call `ADMToZ4c`. So the test "an existing
deck with hydro and Z4c together" cannot be run without a new build, and I do not build. What the existing
build CAN answer is the other open point of the inventory, the equation of state: tests C1 and C2 below
(processors, one core each, seconds).

## 2026-12-04 09:25 CST, entry 1: predictions for C1 and C2 (written before the run)

Executable `.work/build_cpu_v13/src/athena`. Runner `scripts/radtube.sh`, check `scripts/radtube_check.py`.

**C1 (smoke).** The stock deck `athenak/inputs/dyn_grmhd/sod.athinput` (dyn_grmhd, flat fixed spacetime,
magnetised Sod tube, gamma = 2) runs to t = 0.5 and exits 0. Refuted by any other exit status or a
non-finite table. (Says only that the module of this tree runs in this build.)

**C2 (radiation limit of the ideal gas).** `decks/radtube.athinput`: gamma = 4/3, p_L = 1, p_R = 0.1, at
rest, B = 0, tracer rest-mass density s on both sides, 400 cells, rk3, ppm4, hlle, t = 0.4. The ideal gas of
the primitive solver has e = n(m_b + T/(gamma-1)), p = nT (`idealgas.hpp:58-66`), so p/e = (1/3)(1 - s/e):
radiation up to s/e. Exact solution for p = e/3 (README 3.6), by hand before the run: p* about 0.314,
v* about 0.463, shock speed about 0.752 (shock at x about 0.801), rarefaction head at
x = 0.5 - 0.4/sqrt3 = 0.269, tail at about 0.438. Predictions:
- P-C2a: s = 1e-4 and s = 1e-8 run to the end with finite fields; the plateau between tail and shock has
  p and v within 0.5 per cent of the exact p*, v*; the shock sits within 2 cells (0.005) of the exact place;
  inside the fan |artanh v - (sqrt3/4) ln(p_L/p)| < 5e-3.
- P-C2b: the pressure of s = 1e-8 differs from that of s = 1e-4 by less than 1e-3 relative on the smooth
  parts (the difference is of order s/e = 1e-4).
- P-C2c: s = 1 (rest mass comparable to the pressure, NOT a radiation fluid) differs from the exact p = e/3
  plateau by more than 2 per cent. This is the control: if it agreed, the test would not see the equation of
  state.
- P-C2d: s = 1e-12 (enthalpy per rest mass 4e12) still runs and still holds P-C2a. I give this 70 per cent;
  a failure here bounds the tracer density from below and is recorded as such.
Refuted: a clause above not holding. Consequence if P-C2a fails: the ideal gas cannot stand in for the
radiation fluid and an equation-of-state policy for p = e/3 becomes a required source item, not an optional one.

## 2026-12-04 09:32 CST, entry 2: outcome of C1 and C2

Run orch-20261204-152922-b95636c (processor lane, 5 runs of one core each, 40 to 76 s of processor time
per run; executable sha256 in `exe.sha256` of the run directory; exit 0). Figure `fig/radtube.png`
(looked at: the three radiation-limit cases lie on the exact curve and on each other; the s = 1 case is
visibly different, lower shock speed and velocity plateau). Numbers `fig/check.txt`.

Exact solution (script): p* = 0.313983, v* = 0.463381, V_s = 0.752115, head 0.2691, tail 0.4378, shock
0.8008. My hand values of entry 1 (0.314, 0.463, 0.752, 0.269, 0.438, 0.801) agree.

| Clause | Outcome |
|---|---|
| P-C1 | HOLDS. `sod.athinput` to t = 0.5, exit 0, 51 tables, none with a non-finite entry. |
| P-C2a | HOLDS for s = 1e-4 and 1e-8: plateau p within 3.4e-4 and 2.9e-4 of p*, v within 1.7e-4 and 2.1e-4 of v* (bound 5e-3); shock cell at 0.80125 against 0.80085 (0.16 cell; bound 2 cells); fan invariant within 6.5e-4 (bound 5e-3); pressure in the fan within 4.0e-3. No message of the primitive solver in the logs. |
| P-C2b | HOLDS: s = 1e-8 against s = 1e-4, pressure within 5.9e-5 on the smooth parts (bound 1e-3; expected order s/e = 1e-4). |
| P-C2c | HOLDS (the control sees the equation of state): s = 1 gives a plateau p = 0.339, v = 0.270 and a shock at 0.709, against 0.314, 0.463, 0.801. |
| P-C2d | HOLDS (I gave it 70 per cent): s = 1e-12 runs, and is equal to s = 1e-8 to six digits in every number of the table. |

What this establishes: on a fixed flat spacetime, in one dimension, the ideal gas of `dyn_grmhd` with
gamma = 4/3 and a tracer rest mass reproduces a strong shock tube of the radiation fluid to the truncation
error of the scheme, down to a tracer density of 1e-12 of the pressure. So an equation-of-state policy
(item C3) is not required. What it does NOT establish: anything with Z4c, with an expanding background,
with refinement, in three dimensions, or on a card. Those need item C1.

Not tested, and it matters for the tracer: in an expanding universe n m_b/e grows as a. Starting at 1e-8
and expanding by 1e3 leaves it at 1e-5, a relative change of the threshold of the same order (the
threshold depends on w at order one), far below the 1 per cent aimed at.

Wall time of the test: under two minutes. No card was used (the card lane was empty for the whole
session, `current.env` had `LANE_a100int=` at every reading).

## 2026-12-04 09:50 CST, entry 3: scoping closed; what is handed over

Verdict (b): feasible after source item C1 (required, about 250 lines) and C2 (conditional, about 80);
README section 0. Written: `README.md` (evidence, derivation, cost, risks, fallback, literature list CK1
to CK9), `../techpaper/sections/09-collapse.tex` in full, the draft request
`../outbox/20261204T1535Z__to-core__collapse-leg-DRAFT.md` (not sent; its front matter says so).

A correction made while writing, recorded because it changed a statement: I first wrote the spherical
validation family as an explicit formula in the zeta radial coordinate. The shape parameter of DESIGN 2.4
carries a factor 1 - (3/2)C that I believe comes from the change between the curvature-form radial
coordinate and the zeta one, so the explicit family in the zeta coordinate is not what I wrote. V2 now
names the family by its source and leaves form and coordinate to K5. The three threshold values
(0.457, 0.489, 0.553) are arithmetic of the formula in `analysis/threshold.py` and do not depend on this.

Proposed to the orchestrator (not edited by me, they are not my files):
- DESIGN 7.1, row S9 (b): replace "not specified here" by a pointer to `collapse/README.md` and the draft.
- DESIGN 1.2, stretch: the radiation route needs no reheating model beyond "instant", and takes the
  member's own periodic box as the collapse box.
- Literature list for the knowledge base: README section 8 (CK1 to CK9), extending K5, K6, K13.
- Section 08's sigmoid width w_c is what the leg would measure (offset and scatter of the true threshold
  about the criterion); at nu = 8 a scatter of 2 per cent already multiplies beta by 2.3.

Not done, and why: no run with Z4c and a fluid (no executable has a generator for it; building was
outside the brief); no card used (card lane empty all session); no cost measured (the 2 to 6 card-hours
per run is arithmetic on the scalar-field throughput with an assumed factor for the fluid); the
initial-data formulas (C.1) to (C.5) are derived by hand and have not been checked numerically (the first
task once the leg is approved: the Python writer with a spectral check that the constraints vanish and
that the growing mode of a linear wave is reproduced).

The registered run's manifest was committed on the main checkout (delta/port) by nrpic-run; I did not push
that branch.

## 2026-12-04 09:48 CST, entry 4: the initial-data writer; predictions for its checks (written before any run)

(Entry 3 is stamped 09:50; it was written about ten minutes earlier, my stamp was fast. Order of the entries is right.)

Coordinator's next step (branch merged as efc6ee6fd; delta/port merged here first): the Python writer
zeta map -> radiation-slice data (C.1) to (C.5), checked numerically before anything else. Modules:
`radiation_id.py` (writer, and a constraint checker that does NOT share the writer's algebra),
`qfamily.py` (the spherical family), `scripts/check_id.py` (all checks, one registered run).

Derived before coding, because the checks need them (by hand):

**(i) The family is settled by a calculation, not only by the literature.** With C(r) = C_m r^2
exp[(1 - r^(2q))/q] in the AREAL coordinate (r_m = 1), the areal volume average inside r_m is
3 C_m e^(1/q) Int_0^1 r^4 exp(-r^(2q)/q) dr; with t = r^(2q)/q this is an incomplete gamma function of
index 5/(2q) and argument 1/q, the structure of the formula in `analysis/threshold.py`. So if the family
and the coordinate are what I believe, the averaged compaction of the profile with C_m = delta_c(q) is
exactly 2/5. This removes the doubt of entry 3: the factor 1 - (3/2)C of DESIGN 2.4 is the change from the
areal to the zeta coordinate, since d ln R/d ln r_zeta = 1 + r zeta' = sqrt(1 - (3/2)C). The profile in the
zeta coordinate: zeta(R) = Int_R^inf [(1 - (3/2)C)^(-1/2) - 1] dR'/R', r_zeta = R e^(-zeta).

**(ii) Exact linear solution on uniform-expansion slices (radiation), for check (b).** Conformal Newtonian
potential Phi = 3 Phi_p (sin y - y cos y)/y^3, y = x/sqrt3, x = k/(aH) = k eta. Energy constraint:
delta_N = -(2/3) x^2 Phi - 2 x Phi_x - 2 Phi. Expansion of the Newtonian slices: delta theta =
-3H(Phi + x Phi_x). A time shift T changes delta theta by -(3 Hdot - k^2/a^2) T (flat-space check: the
slice t = c - T(x) has theta = -lap T), so the uniform-expansion slice has
H T = 3 (Phi + x Phi_x)/(6 + x^2), and

    delta_UE = delta_N + 4 H T = -x^2 Phi_p (1 - x^2/9 + ...),
    S_i^UE   = -(H/4 pi) [x^2/(6 + x^2)] d_i (Phi + x Phi_x)      (from D^j K_ij - d_i K = 8 pi S_i in the
               Newtonian gauge, S_i^N = -d_i(H Phi + Phidot)/4 pi, and S_i -> S_i + (rho + p) d_i T).

Leading order agrees with (C.3), (C.4) for zeta = -(3/2) Phi_p. At the next order the writer's data
(metric e^{2 zeta}(delta + h), linear R = 4 k^2 zeta (1 + x^2/18)) give delta = -x^2 Phi_p (1 + x^2/18):
the data are NOT the growing mode of amplitude Phi_p = -(2/3) zeta to relative O(x^2) but differ by x^2/6
in the density and (4/15) x^2 in the momentum. Part of it is a relabelling of the amplitude (the curvature
variable on this slice itself drifts as 1 - x^2/9), the rest (x^2/10 in the momentum) is decaying mode.
README 3.3 said "error O(eps^4) relative to the leading terms": true in absolute size, but relative to
the density contrast it is O(eps^2), which is what a threshold sees. To be corrected in README after the
run, with the measured coefficients.

Predictions (refuted by the clause not holding):

- **P-ID-0 (family).** For q = 0.5, 1, 3 the areal volume average of the profile with C_m = delta_c(q) is
  0.4 within 1e-6; the zeta-coordinate table gives back C from (2/3)[1 - (1 + r zeta')^2] within 1e-5; the
  shape parameter of DESIGN 2.4 computed in the zeta coordinate equals q within 1e-3.
- **P-ID-a1 (smooth map).** zeta = six modes with |n| <= 3, max |zeta| about 0.8, k_max/H = 0.3. With the
  independent checker (conformal variables, spectral derivatives): Hamiltonian residual rms over rms of
  16 pi (E - rho_b) below 1e-6 at 64^3, momentum residual rms over rms of 8 pi S below 1e-4; both fall by
  more than 100 from 48^3 to 96^3 (spectral convergence; what is left is aliasing of e^{2 zeta}).
- **P-ID-a2 (real map).** zeta_1 of the last dump of the M1 smoke member p1e-2_n128 (run
  orch-20261204-135738-3535433; FIRST ORDER in the field, the only reading that exists for these members:
  zeta_1 = -(1/2) ln(chi/<chi>) - (H/Pi)(phi - <phi>), `m1/scripts/smoke_read.py`; sigma 0.129, maximum
  0.62), low-passed at |n| <= 32, k_max/H = 0.3. Native 128^3: Hamiltonian residual below 1e-3, momentum
  below 1e-2 (relative, as above); on the map Fourier-interpolated to 192^3 each at least 30 times
  smaller. Everywhere E > 0, S < E, det(delta + h) > 0, max |h_ij| < 0.1. The same map times 1.6 (maximum
  about 1): bounds ten times looser. The raw map (not low-passed): reported, no prediction.
- **P-ID-a3 (what the code will see; information for C1).** With fourth-order centred differences in the
  checker the residuals on the native 128^3 are above 0.05 (the band edge has four cells per wave) and
  fall by at least 3 on 192^3. If this holds, the root mesh of a collapse run must be finer than the
  member's, or the map low-passed harder, for the constraint residual of the initial slice to be small.
- **P-ID-b (linear wave).** zeta = 1e-6 cos(k.x), n = (1, 2, 2), 32^3, x = 0.05, 0.1, 0.2, 0.4.
  delta(data)/delta_UE(exact) - 1 = x^2/6 and S(data)/S_UE(exact) - 1 = (4/15) x^2, each coefficient within
  20 per cent for x <= 0.2. Conformally flat variant: x^2/9 in the density, (4/15) x^2 in the momentum.
  The fluid velocity u_i equals S_i/((4/3) rho) to 1e-9 relative.
- **P-ID-c (spherical peak).** q = 0.5, 1, 3 at C_m = delta_c(q), 128^3, box 9.2 r_m with 27 periodic
  images summed, start at 1/(H r_m) = 0.05. The compaction recovered from the WRITER'S density and metric
  (C = (2 H^2/R) Int delta R^2 dR on spheres, areal R from the conformal factor) agrees with the input
  C(r) within 1e-2 C_m for q = 0.5 and 1 and within 3e-2 C_m for q = 3 (sharper, so larger local eps) out to
  2 r_m; the position of its maximum within 1 per cent. Between 1/(H r_m) = 0.1 and 0.05 the difference
  from the input falls by a factor 3 to 5 where the O(eps^2) part dominates.

## 2026-12-04 09:55 CST, entry 5: outcome of P-ID-0, a1, b; a term found missing in (C.2); new prediction P-ID-b2

Run orch-20261204-155233-d5ef56f (processors, 8 cores, 17 s of work; code at commit 4630c5755). Figure
`fig/fig_id_linear.png` (looked at: both orders lie on the predicted lines over 1.5 decades in x).

| Clause | Outcome |
|---|---|
| P-ID-0 | HOLDS. Averaged compaction of the threshold profile = 0.4 to better than 1e-10 for q = 0.5, 1, 3 (delta_c = 0.456946, 0.489191, 0.553156); C from the zeta table within 1e-10; the shape parameter of DESIGN 2.4 in the zeta coordinate = 0.50000006, 0.99999983, 3.0000018. So the family, its areal coordinate and the factor 1 - (3/2)C are consistent with the threshold formula by calculation. Central zeta of the threshold profiles: 1.0897, 0.9094, 0.7718; R_m/r_m = 1.583, 1.428, 1.290. |
| P-ID-a1 | HOLDS. 64^3: Hamiltonian 1.9e-13, momentum 3.1e-13 (bounds 1e-6, 1e-4). 48^3 to 96^3: 7.2e-10 to 2.2e-13 and 2.8e-9 to 4.6e-13 (factors 3300 and 6100; bound 100); 64^3 is already at rounding. Fourth-order differences at 64^3: 1.0e-4 and 1.4e-4; sixth order 6.5e-6 and 8.5e-6. |
| P-ID-b | HOLDS, to more digits than asked. Density: (data/exact - 1)/x^2 = 0.1667, 0.1667, 0.1667, 0.1668 at x = 0.025 to 0.2 (predicted 1/6); conformally flat 0.1110, 0.1111, 0.1111, 0.1110 (predicted 1/9). Momentum: 0.2667, 0.2667, 0.2669, 0.2677 (predicted 4/15) for both. u_i against S_i/((4/3) rho): 1.7e-16. |

**What the held prediction means: (C.2) as written in README 3.2 is incomplete at its own order.** The
density of the data with h_ij is FURTHER from the exact growing mode (x^2/6) than without it (x^2/9). The
exact solution has delta_UE = (2/3) x^2 zeta (1 - x^2/9). The missing piece is the trace part of the
metric correction: on the slice K = -3H with zero shift, d_t ln sqrt(gamma) = -alpha K exactly, so the
conformal exponent obeys d_t zeta_tot = H (alpha - 1) = -H delta_CMC/2 (README 3.2, lapse on that slice);
with delta_CMC proportional to a^2 proportional to t and H = 1/(2t),

    zeta_tot = zeta - delta_CMC/4          (radiation;  -delta_CMC/(3(1+w)) in general),                (C.2b)

delta_CMC of (C.3) evaluated with zeta. Linear check by hand: R = 4 k^2 zeta (1 - x^2/6) + (2/9) k^4 zeta/H^2
gives delta = (2/3) x^2 zeta (1 - x^2/6 + x^2/18) = (2/3) x^2 zeta (1 - x^2/9), the exact coefficient. I had
kept the traceless correction h_ij and dropped the trace one; the literature solution has both (the
correction to the conformal factor) [LIT CK1]. The constraints are unaffected (they hold for any chosen
geometry); what changes is how close the data are to the growing mode.

Change to the writer, made now: `order = "cf"` (leading metric), `"h"` (the former "full": h_ij only),
`"full"` (h_ij and (C.2b)).

**P-ID-b2 (before the rerun).** With the new `full`, the density deviation has no x^2 term:
|delta(data)/delta_UE - 1| < 0.01 x^2 for x <= 0.2 (what is left is O(x^4)); the momentum coefficient stays
4/15 within 5 per cent (the momentum is O(eps^3) and its relative O(eps^2) correction is the next order of
A_ij, not in the data). `h` and `cf` reproduce the numbers above. Refuted by an x^2 term in the density.

The run of a2/a3 already under way (started before this change) uses the former "full" (= "h") and "cf";
it is kept as such and a2 is repeated with the new `full`.

## 2026-12-04 09:58 CST, entry 6: outcome of P-ID-a2, a3 on the real map (writer orders "h" and "cf")

Run orch-20261204-155338-97eb8ea (processors, 8 cores; code at 4630c5755, so its "full" is what is now
called "h"). Map: M1 smoke member p1e-2_n128, last dump (code time 7.161), zeta_1 at FIRST ORDER only
(no nonlinear zeta exists for these members): sigma = 0.1286, max = 0.6184, min = -0.5390. Start at
k_max/H = 0.3 with k_max = 2 pi 32/L. Figure `fig/fig_id_real.png` (looked at: the residual is
small-scale, with a mesh-scale pattern, concentrated where the density contrast is largest; no large-scale
structure in it).

| Clause | Outcome |
|---|---|
| a2, native 128^3, Hamiltonian < 1e-3 | **FAILS by a factor 2.6**: 2.59e-3 rms relative to the rms source (5.7e-2 at the worst point; 4.1e-6 of the background term). |
| a2, native, momentum < 1e-2 | HOLDS: 9.2e-4. |
| a2, 192^3 at least 30 times smaller | HOLDS: 2.23e-5 and 5.2e-6 (factors 116 and 176); worst point 5.9e-4. |
| a2, E > 0, S < E, det > 0, max h < 0.1 | HOLDS: E/rho_b in [0.984, 1.010], max S/E = 3.5e-4, det = 1.000, max h = 1.8e-3, W - 1 < 3.4e-8. |
| a2, map times 1.6 (max 0.99), bounds ten times looser | HOLDS: native 6.8e-3 and 2.4e-3; 192^3 9.6e-5 and 2.3e-5. |
| a2, raw map | Same numbers as the low-passed map to all digits shown: the map has a fraction 2e-15 of its variance above n = 32, i.e. it is already band-limited there (the smoke members' spectrum is cut at or below n = 32). The low pass did nothing. |
| a3, fourth-order differences native > 0.05 | HOLDS: 0.0785 and 0.0502 (sixth order 0.027 and 0.017). |
| a3, at least 3 times smaller on 192^3 | HOLDS: 0.0180 and 0.0112 (factors 4.4 and 4.5; sixth order 2.9e-3 and 1.9e-3, factor 9). |

Not predicted: starting four times earlier (k_max/H = 0.075) leaves the relative residuals unchanged
(2.60e-3, 8.5e-4): they are set by the mesh, not by the expansion parameter.

Reading. The failed clause is a resolution statement, not a defect of the data: the residual of the
independent checker falls by 116 when the same band-limited map is put on 1.5 times as many points, which
is spectral convergence of the aliasing error of the products (e^{2 zeta}, the quadratic terms), and at
192^3 it is 2e-5. My bound 1e-3 for the native mesh was a guess at the aliasing of a map filling the mesh
to n/4; it is 2.6 times too optimistic. What the member's own mesh carries is therefore: constraints of
the spectral data good to 0.3 per cent of the perturbation source at n_max = n/4, and to 2e-5 at
n_max = n/6. What a finite-difference evolution code sees at the same resolution is 5 to 8 per cent
(fourth order) of the perturbation source at 4 points per shortest wavelength, 1 to 2 per cent at 6 points:
that is truncation error of the evolution code's operators on these data, and it is the number that
matters for the first steps of a collapse run. It sets a requirement for C1/V3: the member box must be
refined (or the map band limit lowered) until the shortest wavelength carried has at least ~8 to 12 points,
not 4. This is a property of any data on that mesh, so it goes in the report as a requirement, not as a
failure of the writer.

## 2026-12-04 10:11 CST, entry 7: outcome of P-ID-b2, P-ID-c, a1/a2 with the trace term; prediction P-ID-d

Run orch-20261204-155749-8b3f79b (processors, 8 cores, 11.5 min; code at 9ff58f770). Figures
`fig/fig_id_linear.png`, `fig/fig_id_sphere.png`, `fig/fig_id_real.png` (all three looked at).

| Clause | Outcome |
|---|---|
| P-ID-b2, density has no x^2 term | HOLDS. (data/exact - 1)/x^2 = 1.6e-4, -5e-5, -1.6e-4, -6.3e-4 at x = 0.025, 0.05, 0.1, 0.2 (bound 0.01); the deviation is -0.0157 x^4 (-2.5e-5 at x = 0.2, -6.2e-3 at x = 0.8). At x = 0.025 it is at the rounding of a 1e-6 amplitude. |
| P-ID-b2, momentum coefficient 4/15 within 5 per cent | HOLDS: 0.2667 to 0.2677 for x <= 0.2, the same for all three orders. |
| P-ID-b2, h and cf unchanged | HOLDS: 0.1667 and 0.1111 as in entry 5. |
| a1 with the new full | 64^3: 2.8e-13 and 3.5e-13; 48^3: 9.9e-10 and 2.5e-9. As before. |
| a2 with the new full | native 2.67e-3 (still above the 1e-3 bound: the same failed clause) and 8.9e-4; 192^3: 2.21e-5 and 5.4e-6; fourth-order differences 0.078 and 0.050 native, 0.018 and 0.011 on 192^3. The trace term changes nothing at this level. E/rho_b in [0.985, 1.006]. |
| P-ID-c, C recovered within 1e-2 C_m (q = 0.5, 1), 3e-2 C_m (q = 3) out to 2 r_m | HOLDS: worst deviation from the input 6.7e-3, 2.5e-3, 7.3e-3 of C_m over the three start times. |
| P-ID-c, position of the maximum within 1 per cent | HOLDS: r_m recovered as 1.000 (search step 0.001) in all 18 cases; C at r_m = 0.4567 to 0.4568, 0.4889 to 0.4892, 0.5525 to 0.5531. |
| P-ID-c, error falls by 3 to 5 between 1/(H r_m) = 0.1 and 0.05 | **FAILS for q = 0.5 and 1** (ratios 0.89, 0.99), holds for q = 3 (3.6). The worst deviation is not the expansion error: it sits at r < 0.2 r_m, is the same for the conformally flat data (which have no such error by construction, since their Hamiltonian constraint is the compaction identity) and does not move with the start time. It is the floor of the measurement on a 128^3 mesh with 14 points per r_m. Away from the centre the expected term is there and visible in the figure: at r = r_m the deviation of the full data is 5.2e-4, 1.3e-4, 3e-5 C_m-units for q = 1 (C at r_m 0.48892, 0.48912, 0.48917 against 0.48919), a factor 4 per halving, as an O(x^2) term must. |

Not predicted, and it matters for V2: **the q = 0.5 profile is not smooth and its spectral data are poor.**
Independent-checker residuals at 128^3, box 9.2 r_m: q = 1: 3e-7 and 7e-7; q = 3: 1e-9 and 2e-9;
q = 0.5: 2 to 3 per cent (Hamiltonian) and 9 per cent (momentum). Also for q = 0.5 the +-1 image sum is not
enough (C from the periodic zeta differs from the input by 1.8e-3 C_m; 5e-10 for q = 1).

**P-ID-d (before the run).** Two candidate causes for q = 0.5. (1) The centre: C contains R^(2q+2) = R^3,
so zeta has an r^3 term, its third derivatives jump at the origin, and D^j A_ij and the second derivatives
of h_ij (order 1/r) are singular there. (2) The image sum cut at +-1 box leaves a slope jump of order
C(8.7 R_m) ~ 1e-5 on the box faces. My guess is (1). Run: q = 0.5 at C_m = delta_c, 1/(H r_m) = 0.05, box
9.2 r_m, images 1 and 3, meshes 96, 128, 192, orders full and cf. Prediction: images 3 against 1 changes
both residuals by less than a factor 2; with mesh size they fall only algebraically (less than a factor
10 from 96 to 192, i.e. slower than third order); the conformally flat data have a Hamiltonian residual
at least 10 times smaller than the full data (no second derivatives of h_ij) but a similar momentum
residual. Refuted (cause is (2)) if three images lower the residuals by more than 10. For comparison the
same at q = 0.75 (R^3.5: one more half power) should be at least 5 times better than q = 0.5 at 128^3.

## 2026-12-04 10:20 CST, entry 8: outcome of P-ID-d (the q = 0.5 profile)

First pass orch-20261204-161153-5550e18 was killed by my own 170 s limit on the srun line after the six
cases q = 0.5, images 1 (its run.log holds them; closed as stopped). Second pass
orch-20261204-161527-df21fd7 (completed) ran the rest, reduced to what the limit allows: three images at
96 and 128 only, q = 0.75 with one image at 96, 128, 192. Code at c6f388491 plus the reduced loop.

| Clause | Outcome |
|---|---|
| three images against one change the residuals by less than 2 | HOLDS: unchanged to 6 digits (0.0750299 against 0.0750298 at 96^3; 0.0283762 both at 128^3). The image sum is not the cause; cause (1), the centre, stands. |
| fall from 96^3 to 192^3 less than a factor 10 | Hamiltonian **FAILS narrowly**: 0.0750, 0.0284, 0.0069 (factor 10.9, order 3.4). Momentum HOLDS: 0.158, 0.093, 0.042 (factor 3.7, order 1.9). Algebraic, as the claim behind the clause says; my bound on the Hamiltonian order was half an order too low. |
| conformally flat Hamiltonian residual at least 10 times smaller than full | **FAILS**: 0.0788, 0.0311, 0.0086, slightly larger than full. So the second derivatives of h_ij are not what limits it; the r^3 term of zeta itself is (through e^{2 zeta} and the curvature of the conformal factor). |
| q = 0.75 at least 5 times better at 128^3 | HOLDS: 1.8e-3 and 8.3e-3 against 2.8e-2 and 9.3e-2 (factors 16 and 11); 3.2e-4 and 2.9e-3 at 192^3. |

At the worst point (the centre) the q = 0.5 Hamiltonian residual is 3.0 times the rms source at 128^3 and
1.05 times at 192^3. Consequence for V2: the profile with q = 0.5 is not representable to better than a
few per cent on a uniform mesh of this size by ANY method, because the profile itself has a kink in its
third derivative at the centre; with mesh refinement at the centre the error is local and falls with the
finest spacing (momentum at second order only). Proposal: do V2 first at q = 1 and 3 (residuals 3e-7 and
1e-9 on the same mesh), and take the broad end of the family at q = 0.75 unless the literature number for
exactly q = 0.5 is wanted, in which case the data go on the refined mesh and the tolerance of V2 for that
profile is set from a two-resolution run, not from the 1 per cent of the other two.

## 2026-12-04 11:59 CST, entry 9: inputs for the C1 tests (F2, F3, F6); derivation of the transfer function; predictions

Coordinator: C1 approved (orchestrator journal entry 35), a core agent builds it on delta/core-c1 from the
draft. My part: the NRCOSMO2 writer with a round trip, the F2 file, the F3 files and the linear transfer
function in the code's gauge, the F6 deck and data, a cost. delta/port (release core-v0.14, 153f0b695)
merged first. Units of all files: G = c = 1, H_i = 1 at a_i = 1 (`hubble = 1.0`, the default).

### (i) The gauge of F3 and the linear transfer function [DERIVED]

The code's cosmological lapse (cosmo_gauge.md section 1, `lapse_oplog = 0`, `lapse_harmonic = 1/3`,
zero shift): d_t alpha = -(1/3) alpha^2 K - mu alpha_ref alpha (K - K_ref), mu = `lapse_kdriver`
(0 in F1 to F3 as the draft words them, "conformal-time lapse"; 1 in the peak decks of Track A, the
candidate for F6). With mu = 0 this is alpha / gamma^(1/6) constant in time at each point: t is conformal
time, alpha = a on the background.

Linear perturbations of flat radiation FLRW, conformal time, zero shift, one Fourier mode, x = k tau =
k/(aH) (script-H = 1/tau): gamma_ij = a^2 e^(2 phi)(delta_ij + traceless), alpha = a (1 + A),
K = -(3 scriptH / a)(1 + kappa), rho = rho_b (1 + delta), coordinate velocity v^i with Theta = div v / k.

    d phi/dx   = (A + kappa)/x                       (d_t ln sqrt(gamma) = -alpha K)
    d A/dx     = (A + kappa)/x + 3 mu kappa/x        (the lapse condition; mu = 0: A = phi - phi_i)
    d kappa/dx = -(x/3) A - 2 A/x - delta/x          (d_t K = -D^2 alpha + alpha (K^2/3 + 8 pi rho))
    d delta/dx = -(4/3) Theta - 4 d phi/dx           (energy)
    d Theta/dx = delta/4 + A                         (momentum; the Hubble terms cancel for p = rho/3)

Start, per unit zeta, from the linear limit of the writer (order "full"): phi = 1 - x^2/6, A = 0,
kappa = 0, delta = (2/3) x^2 (1 - x^2/9), Theta = -x^3/18 (from S_i = k^2 d_i zeta/(36 pi H)).
"phi" is what the draft calls zeta read from chi: phi = -(1/2) ln(chi a^2). The density contrast is that
of the fluid-frame energy density at fixed coordinate position on the code's time slices, against code
time t = a - 1 (mu = 0).

Independent route for mu = 0, by a gauge transformation of the conformal-Newtonian solution
Phi = 3 Phi_p (sin y - y cos y)/y^3, y = x/sqrt3, Phi_p = -(2/3) zeta: a time shift T with zero shift kept
(L' = T) gives A = Phi - T' - scriptH T, psi = Phi + scriptH T, delta = delta_N + 4 scriptH T, and the
lapse condition A' = phi' becomes, with That = k T/sqrt3,

    d^2 That/dy^2 + That = 2 dPhi/dy,     delta = delta_N + 4 That/y,
    delta_N = -2 y^2 Phi - 2 y dPhi/dy - 2 Phi,

started on the uniform-expansion slice with A = 0: That = y (Phi + y Phi_y)/(2 + y^2), dThat/dy =
Phi - That/y. A driven oscillator at its own frequency, with a drive falling as 1/y^2: That stays bounded.

### (ii) Predictions (before any run)

- **P-W1 (round trip).** A file written by `nrcosmo2.write` and read by `nrcosmo2.read` gives back all
  20 arrays bit for bit (sha256 of the bytes equal), size 32 + 160 n1 n2 n3 bytes; and psi, K, alpha,
  Ahat written through `cosmo/ic/nrp_io.write_fields` as NRCOSMO1 are byte-identical to bytes 32 to
  32 + 72 n1 n2 n3 of the NRCOSMO2 file (same ordering convention, on a non-cubic mesh with distinct
  values in every cell).
- **P-T1.** The two routes agree on delta/zeta within 2e-3 (absolute, in units of zeta) for
  0.05 <= x <= 20; the difference is the decaying mode of the data, of relative size (4/15) x_i^2 = 7e-4.
  Refuted above 1e-2: then one derivation is wrong and no table goes out.
- **P-T2.** max |delta/zeta| lies between 2.5 and 5 and is reached at 2 < x < 5; after that an
  oscillation of period 2 pi sqrt3 in x.
- **P-T3.** phi/phi_i - 1 at x = 0.3 is between -3e-2 and -3e-3 (on CMC slices it would be -(x^2 -
  x_i^2)/6 = -1.5e-2). If so the F3 clause "zeta read from chi constant to 1e-4 until k/(aH) = 0.3"
  cannot hold as a relative statement; it holds only as an absolute one for amplitude 1e-3 (1.5e-5).
- **P-T4.** With mu = 1 the density transfer differs from mu = 0 by more than 1 per cent of its maximum
  somewhere in 1 < x < 10 (so the table must be the one of the gauge actually run).
- **P-F3.** Plane wave zeta = 1e-3 cos(k x), x_i = 0.05, cell centred, meshes (32,16,16) and (64,16,16):
  constraints with the spectral checker below 1e-8 (relative to the perturbation source); with fourth-order
  differences the residuals fall by 16 (within 10 per cent) from 32 to 64 cells.
- **P-F6a.** q = 1 at C_m = 1.2 and 0.8 delta_c, 1/(H r_m) = 0.1, root 64^3 over 9.2 r_m, peak at the box
  centre (a cell corner): spectral constraints of the root data below 1e-3 (128^3 gave 3e-7 at threshold;
  64^3 has half the points).
- **P-F6b (the format question).** The draft has the file on the ROOT mesh and cubic interpolation onto
  refined blocks. Root: 7 cells per r_m. I expect the interpolated data on the finest level (spacing
  L/1024) near the centre to violate the Hamiltonian constraint, as seen by fourth-order differences
  there, at more than 1 per cent of the local perturbation source, and the same from a 256^3 file at
  less than 1e-3. If so the draft's format clause needs a change: the file mesh must be allowed to be
  finer than the root. Refuted if the 64^3 file gives less than 3e-3.
- **Cost of an F6 run (ESTIMATE, not a run).** Deck: root 64^3, blocks 16^3, static levels with half
  widths 2.3, 1.725, 0.8625, 0.43125 r_m (finest spacing r_m/111): 687 blocks, 2.8e6 cells, 9.5e6 stored
  cells, about 10 GB. Step 0.25 x 0.0898 = 0.0225 in conformal time (r_m = 10); to t = 60 (6 r_m) 2700
  steps: 7.6e9 cell updates. At 2e6 to 5e6 updates per second on an A100: **0.4 to 1.1 card-hours; I
  predict 1 card-hour per F6 run, at most 2** (interactive lane, one hour, fits if the upper end is not
  reached; otherwise two segments).

**Note, 12:01 CST, before any run of entry 9: the draft miscounts its own arrays.** Writing `nrcosmo2.py`:
the list of C1.2 is psi; K; alpha; Ahat (6); gt (6); rho; u (3) = 19 arrays, and the draft then says
"20 arrays" (so did my report and the writer's docstring). There is no twentieth field. The writer follows
the LIST (19 arrays, 32 + 152 n1 n2 n3 bytes), so the size clause of P-W1 as written (160) is already
known to be wrong and will be recorded as failed. To be relayed to the C1 agent: a reader that expects
20 arrays will stop on every file of this program.

**Rule change received (AGENT_RULES.md at delta/port 67c865014): nothing is deleted, own files included;
`ulimit -c 0` before every run.** Applied from here on. Earlier in this session I removed one temporary
launcher of my own from scratch/orch (before the rule).

**12:09 CST, before the second F6 run.** The first (orch-20261204-180603-5e3c97f, outcome in entry 10) wrote
the 256^3 file only for the peak above threshold. Rerun with 256^3 for both. Prediction: the three files
written again (above 64, above 256, below 64) have the checksums of the first run (the writer is
deterministic at 8 threads); below threshold from the 256^3 file the finest-level residual at the centre
is below 5e-3 (above gave 5.6e-3; the profile is less steep).

## 2026-12-04 12:10 CST, entry 10: outcome of the predictions of entry 9

Runs orch-20261204-180303-bdc4627 (round trip, transfer function, F2, F3; code at 1b611c990) and
orch-20261204-180603-5e3c97f (F6, first; same code). Figure `fig/fig_transfer.png` (looked at: the two
routes for mu = 0 lie on each other; mu = 1 leads in phase by about 0.4 in x at the first maximum; phi
and the lapse perturbation of mu = 0 keep oscillating with amplitude of order zeta after entry).

| Clause | Outcome |
|---|---|
| P-W1, bit for bit | HOLDS: 19 arrays on a (5, 6, 7) mesh of random numbers read back identical; rewritten file has the same sha256; psi, K, alpha, Ahat stretch byte-identical to `nrp_io.write_fields` (NRCOSMO1); first index fastest confirmed on the bytes. |
| P-W1, size 32 + 160 N | **FAILS as foretold in the note**: 31952 = 32 + 152 x 210 bytes; the draft's count of 20 arrays is wrong, there are 19. |
| P-T1, two routes within 2e-3 | HOLDS with a wide margin: largest difference 3.7e-7 (units of zeta) over 0.05 <= x <= 20. (Starting from the conformally flat variant of the data instead would differ by 1.2e-3.) A = phi - phi_i to 1e-15 for mu = 0. |
| P-T2, maximum 2.5 to 5 at 2 < x < 5 | HOLDS: delta/zeta = +4.252 at x = 4.75; then -4.053 at x = 10.60, +4.023 at x = 16.13. At x = 1: 0.4283. |
| P-T3, phi drifts by 3e-3 to 3e-2 by x = 0.3 | HOLDS: phi/phi_i - 1 = -5.6e-4 (x = 0.1), -9.2e-3 (x = 0.3), -0.107 (x = 1). So the F3 clause "zeta read from chi constant to 1e-4 until k/(aH) = 0.3" is wrong as a relative statement (the true drift is 92 times larger) and true only in absolute terms for amplitude 1e-3 (9.2e-6). It should read: phi follows the table within 1 per cent of its change. |
| P-T4, mu = 1 differs by more than 1 per cent | HOLDS: 21 per cent of the maximum (first maximum 4.145 at x = 4.33 instead of 4.252 at 4.75). The F3 reference is gauge specific; the table for mu = 0 is `c1_inputs/transfer_mu0.txt`, for mu = 1 `transfer_mu1.txt`. |
| P-F3, spectral constraints below 1e-8 | HOLDS: 7e-11 and 2e-15 (32 cells), 1.5e-10 and 7e-15 (64). |
| P-F3, fourth-order residuals fall by 16 | HOLDS: 15.94 (Hamiltonian) and 15.95 (momentum): 9.9e-5 to 6.2e-6 and 4.9e-5 to 3.1e-6. Second order: 3.98 and 3.99 (1.3e-2 to 3.2e-3); sixth order: 63.6 (8.1e-7 to 1.3e-8). These are the numbers the code should show on the initial slice for its own stencil order. |
| P-F6a, root 64^3 data below 1e-3 | **FAILS above threshold**: 2.4e-2 (Hamiltonian), 5.4e-2 (momentum), 0.63 of the rms source at the worst point; 5.2e-5 and 2.1e-4 at 128^3. HOLDS below threshold: 6.5e-5 and 1.3e-4. At C_m = 1.2 delta_c = 0.587 the profile is close to the type-II limit 2/3 (central zeta 1.47, psi up to 2.08) and 7 cells per r_m do not carry it. |
| P-F6b, file on the root mesh, cubic interpolation: more than 1 per cent on the finest level | HOLDS: fourth-order Hamiltonian residual in a 32^3 interior patch of level-4 spacing at the centre, relative to the local rms source: 0.16 (above), 0.079 (below) from the 64^3 file; momentum 0.11 and 0.038. On level 2 at the centre 0.062; at r_m 0.058. |
| P-F6b, the same from a 256^3 file below 1e-3 | **FAILS on the finest level**: 5.6e-3 (momentum 1.9e-3); holds on level 2 (1.8e-4 at the centre, 6.5e-5 at r_m). From a 128^3 file: 3.6e-2 on level 4, 7.6e-4 on level 2. The level-4 residual falls by 4.5 and 6.4 per doubling of the file mesh. |

What this says about the draft (to be relayed; I do not edit the source):

1. **Array count: 19, not 20.**
2. **F3's zeta clause** as above.
3. **The file-on-root clause is adequate for F2 to F5 and marginal for F6, and not adequate for V2 or a
   production peak.** With the file on a 64^3 root the finest level starts with a Hamiltonian violation
   of 8 to 16 per cent of the local perturbation source (1e-3 of the background term 16 pi rho_b), and
   above threshold the root data themselves are off by 2 to 5 per cent. F6 asks only for a horizon at
   +20 per cent and none at -20 per cent, which this very likely survives; a threshold to 1 per cent
   does not. Proposed change of C1.2: the file mesh may be finer than the root mesh by a power of two
   per direction (n_file = 2^p n_root, values at the cell centres of that finer mesh over the same box);
   every MeshBlock, the root included, is filled by the same periodic cubic interpolation from the file
   mesh. With p = 2 (256^3, 2.6 GB) the finest level of the F6 deck starts at 6e-3 and level 2 at 2e-4.
   A quintic interpolation would be the alternative; not measured.

**12:27 CST, outcome of the second F6 run (orch-20261204-182109-cd31c7e, code at f989bb4b5).** Both clauses
HOLD. The three files written again have the checksums of the first run (fc6a1c5d..., 7eb0df09...,
4f6eb725...). Below threshold from the 256^3 file: finest level at the centre 2.2e-3 (Hamiltonian),
4.5e-4 (momentum); level 2: 2.7e-5 at the centre, 2.0e-5 at r_m. Checksums of all four F6 files:
`c1_inputs/SHA256SUMS.f6`. The files to use are those of this run directory.

## 2026-12-04 12:36 CST, entry 11: the collapse is the main line; path from an NR member to radiation-era data; predictions

Coordinator: branch merged (delta/port feb0c2804); the three corrections went to the C1 builder, C1.2 now
takes a file mesh 2^p x root; the user's decision (DESIGN 15 item 7): the NR result of the paper is the
collapse of NR peaks with their environment; C2 is being built now. My six step logs in scratch/orch
(collapse_a2, p3, p4, c1a, c1b, c1c .log), my own temporary files, deleted at the coordinator's word.
Tasks: (1) V2 plan and inputs, (2) the path member -> NRCOSMO2 and its test on an existing M1 member,
(3) the pilot specification, then section 09. Up to 16 cores per step.

### The path (module `nr_member_id.py`)

1. Last dump of the member (N_f): chi, K, phi, Pi. zeta = the READER's map of DESIGN (2.1),
   -(1/2) ln chi + Delta N(phi, Pi/H_loc), through `th1/th1_reduce.full_reader` (Track E's table of the
   homogeneous map); never zeta_S. Box mean removed (it is a constant rescaling of a).
2. Peak list by `analysis/peaks.find_peaks` on the reader's zeta (for the test: the peak with the largest
   Cbar_l; in production the criterion agent's choice is passed in as centre and r_m).
3. The whole periodic box is kept. Units of the radiation run: H_i = 1, a_i = 1, so the box is
   L = (L/r_m)/x_m with x_m = 1/(H_i r_m).
4. Fourier interpolation of zeta to the file mesh 2^p x root, with a phase shift that puts the peak at the
   origin of [-L/2, L/2)^3 (a cell corner on every level), then `radiation_id(..., order = "full")` and
   `nrcosmo2.write_data`.
5. Static levels nested about the origin, in units of r_m (deck written per peak).

Assumption carried by step 1 to 3, stated for the paper: zeta is conserved from N_f to the radiation era
on the scales of the box (all of them far outside the Hubble radius between the two), with an
instantaneous transition to p = rho/3; the transfer through reheating is not computed.

**A conflict with the instruction "at 1/(H r_m) = 0.1", to be reported.** The data are the growing mode
only for wavelengths outside the Hubble radius at the start (error (4/15)(k/H)^2 in the momentum, entry 5).
The map of a member carries modes to n_max = 32 with L about 9 r_m, so k_max r_m is about 22 and at
x_m = 0.1 the shortest modes have k/H = 2.2: inside the Hubble radius, where (C.1) to (C.5) are not a
solution of anything (the constraints still hold; the data are simply not what the inflation member
evolves into). The start must satisfy k_max/H <= 0.3, x_m = 0.3/(k_max r_m), about 0.014 (README 3.4 of
the scoping said this). In the conformal-time gauge the earlier start costs 0.086 r_m of conformal time
out of 5. The module takes x_kmax (default 0.3) and derives x_m; the test below runs both.

### Predictions (run: member p1e-2_n128 of orch-20261204-135738-3535433, last dump)

- **P-M1.** Reader's zeta: rms between 0.125 and 0.17 (zeta_1 gave 0.129; the reader departs by a third of
  sigma at the tail, not in the rms), maximum between 0.6 and 1.1; fraction of the variance above n = 32
  between 1e-7 and 1e-2 (the map is non-linear, so the field is no longer band limited).
- **P-M2 (constraints, spectral checker, start k_max/H = 0.3, k_max at n = 32).** File mesh 256^3: both
  residuals below 1e-3; native 128^3: Hamiltonian between 2e-3 and 5e-2. Fourth-order differences on
  256^3: below 0.02 (8 cells per shortest carried wave; 192^3 gave 0.018 at 6).
- **P-M3 (compaction).** About the test peak, C(r) rebuilt from the data's energy density and conformal
  factor agrees with the reader's C(r) = C_l - (3/8) C_l^2 from the angular mean of zeta within 0.02 of
  its maximum out to 1.5 r_m, and the position of the maximum within 2 per cent.
- **P-M4 (the late start as instructed, x_m = 0.1).** E stays positive, but the density contrast of the
  data is no longer small: max |E/rho_b - 1| above 0.3, against below 0.03 for the early start; and
  C(r) of P-M3 still agrees within 0.05 near r_m (the compaction is an integral over the large scale and
  does not show the problem; the density field does).
- **P-M5.** The file is deterministic: writing it twice gives the same sha256.

## 2026-12-04 12:40 CST, entry 12: V2 inputs, predictions (before the run)

`scripts/make_v2_inputs.py`: the threshold table of the family at q = 0.5, 0.75, 1, 1.5, 2, 3, 5, 10
(the formula of `analysis/threshold.py`), and the first bracket of the bisection as 256^3 files
(q = 1 and 3 at C_m = 0.95 and 1.05 delta_c; r_m = 10, box 92).

- **P-V1.** delta_c: 0.475 +- 0.005 (q = 0.75), 0.515 +- 0.01 (1.5), 0.53 +- 0.01 (2), 0.575 +- 0.01
  (5), 0.60 +- 0.015 (10); the areal average at each is 0.4 to 1e-8 (the identity of entry 4 holds for
  every q, not only the three checked).
- **P-V2.** Finest-level Hamiltonian residual at the centre from the 256^3 file (as entry 10): q = 1 at
  1.05 delta_c between 1e-3 and 5.6e-3 (less steep than 1.2 delta_c, which gave 5.6e-3); q = 3 at
  1.05 delta_c (C_m = 0.581, close to the 2/3 limit) between 2e-3 and 3e-2.

## 2026-12-04 18:02 CST, entry 13: outcome of the member test (P-M1 to P-M5); one large failure and its reading; P-M6

(The session was stopped by an account limit between the run and this entry; worktree and run were intact.)
Run orch-20261204-183906-1ab37be (16 cores, 28 min, of which 12 in the peak finder with every candidate
characterised: 118 peaks kept, 5578 edge maxima, 10832 removed by cloud-in-cloud; code at 62ecb9ffe).
Test peak: the largest Cbar_l (0.269), at x = (3.23, -0.43, 11.05) cells; the finder's r_m (maximum of the
averaged linear compaction) is 0.2147 of the box, its innermost shell maximum of C_l is at 0.0506 of the
box (6.5 cells), and the script took the SHELL radius as r_m: box = 19.7 r_m, k_max r_m = 10.2, early start
at 1/(H r_m) = 0.0295. (Which radius is "the" r_m of a lattice peak is the criterion agent's question; the
path takes it as an input.)

| Clause | Outcome |
|---|---|
| P-M1 reader's zeta | HOLDS: rms 0.1294 (zeta_1: 0.1286; rms difference 0.0059), maximum 0.736 (zeta_1: 0.618), minimum -0.481; variance above n = 32: 3.1e-5, above 48: 8e-7. (Above n = 16: 9.4 per cent; above 8: 28 per cent: the spectrum of the member is broad.) |
| P-M2 256^3 below 1e-3 | HOLDS by three orders: 7.5e-7 (Hamiltonian), 2.1e-7 (momentum); worst point 4e-5. |
| P-M2 native 128^3 between 2e-3 and 5e-2 | HOLDS: 5.0e-3 (momentum 1.0e-3). |
| P-M2 fourth-order on 256^3 below 0.02 | HOLDS: 6.0e-3 and 3.7e-3 (native 128^3: 0.078 and 0.050, as for zeta_1). |
| P-M3 C(r) of the data against the reader's C(r) within 0.02 of the maximum | **FAILS, grossly**: the data give C(r_m) = -0.047 where the reader's formula gives +0.107; largest difference 3.5 times the reader's maximum inside 1.5 r_m. The maximum sits at 0.964 r_m against 1.000. |
| P-M4 late start: max contrast above 0.3 | **FAILS**: E/rho_b within [0.883, 1.067] at 1/(H r_m) = 0.1 (k_max/H = 1.02 with this small r_m, not 2.2); the early start gives [0.987, 1.006] (holds). Constraints equally good (8e-7). |
| P-M5 deterministic | HOLDS: the 256^3 file written twice has the same sha256 (a98fd9d3...). |

So the path works as a constraint solver on a real member: 256^3 data from a 128^3 member satisfy both
constraints to better than 1e-6 of the perturbation source, and to 6e-3 as a fourth-order code sees them.

**Reading of the P-M3 failure (to be tested, P-M6).** The two compactions are different objects on a
non-spherical field. The reader's C(r) = C_l - (3/8) C_l^2 is built from the ANGULAR MEAN of zeta. The
data's is the mass excess, (2 H^2/R) Int delta R^2 dR with delta = R[gamma]/(6 H^2): the angular mean of
the full non-linear curvature. They agree for a spherical zeta (check (c), entry 7). For a general zeta,
by parts,

    <delta> H^2 = -(1/3) <e^(-2 zeta)(2 lap zeta + |grad zeta|^2)> = -(5/3) <e^(-2 zeta) |grad zeta|^2>  < 0

over the box: the constant-mean-curvature slice K = -3H of a box with fluctuations has mean density
BELOW 3 H^2/(8 pi) (negative mean curvature), and in the compaction this enters as (2/3) <delta> (H R)^2,
which does not depend on the start time and grows as r^2. With sigma = 0.13 and a broad spectrum,
<|grad zeta|^2> r_m^2 is of order 0.1: the size of the failure. Not a defect of the writer, and not
small: it is the second-order gradient energy of the short modes, which the angular-mean formula drops.
It matters for the paper: (i) the criterion variable on NR peaks must say which compaction it is;
(ii) the collapse run does not care, it evolves the full data; (iii) rho_b of the file is 3 H^2/(8 pi)
while the box mean of E is lower, which is correct general relativity for K = -3H, but any diagnostic
"relative to the background" in the run must use the box mean at that time.

**P-M6 (before the run; `scripts/member_compaction.py`, native 128^3 only, peak and radii from the JSON
of the first run, no peak finder).**
- (a) Box mean of the data's delta equals -(5/3) <e^(-2 zeta)|grad zeta|^2>/H^2 (spectral gradient of
  the same zeta) within 2 per cent, at both starts.
- (b) An independent code, `analysis/ricci_compaction.compaction_ricci` on gamma = e^(2 zeta) delta
  of the reader's zeta (finite differences of order 4, proper areas, spheres by spline interpolation),
  gives the data's C(r) within 0.02 (absolute) out to 1.5 r_m for the early start. This is the
  validation of the path that P-M3 was meant to be.
- (c) After removing the uniform term (2/3) <delta> (H R)^2 the data's C(r_m) differs from the reader's
  angular-mean value by less than 0.05 in magnitude (what is left is the difference between the gradient
  energy inside the ball and its box mean).
- (d) The same three statements with r_m = the finder's 0.2147 of the box (radius 27 cells): (a)
  unchanged; (b) within 0.05 out to 1.2 r_m; (c) the uniform term alone is larger than 1 in magnitude
  at that radius (the compaction relative to 3H^2/8 pi is meaningless there), and after removing it the
  two agree within 0.1.

## 2026-12-04 18:37 CST, entry 14: outcome of P-M6 and of the V2 inputs (P-V1, P-V2); prediction P-M7

Runs orch-20261205-002357-12a9470 (P-M6) and orch-20261205-002626-1df20ae (V2 inputs); code at 9012b2c2e.

| Clause | Outcome |
|---|---|
| P-M6 (a) box mean of delta = -(5/3)<e^(-2 zeta)|grad zeta|^2>/H^2 within 2 per cent | HOLDS for the early starts (ratio 0.990: -2.224e-4 against -2.247e-4). **FAILS for the late starts** (0.887 at k_max/H = 1.02, 0.758 at 4.3): the O(x^2) terms of the data are not small there, which is the point of starting early. |
| P-M6 (b) the independent geometric compaction within 0.02 of the data's | **FAILS**: at r_m (shell radius, 6.5 cells) the data give -0.047, `compaction_ricci` on the native 128^3 mesh +0.070, the angular-mean formula +0.107; largest difference inside 1.5 r_m 0.30. |
| P-M6 (c) data minus the uniform term within 0.05 of the reader's value at r_m | **FAILS narrowly**: +0.057 (uniform term -0.211, data minus it +0.164, reader +0.107). |
| P-M6 (d) finder's radius (27 cells): uniform term above 1 in magnitude | HOLDS: -2.91. After removing it agreement within 0.1: **FAILS**, 0.147. Geometric against data: 3.1 inside 1.2 r_m (the geometric value at r_m is -0.32, the data's -2.58). |
| P-V1 delta_c(q) | 0.474732 (q = 0.75), 0.511720 (1.5), 0.528745 (2), 0.582426 (5): HOLD. q = 10: 0.615195 against 0.60 +- 0.015: **FAILS by 2e-4**. Areal average 0.4 at all eight q to better than 1e-9: HOLDS. |
| P-V2 finest-level residual from the 256^3 file | q = 1 at 1.05 delta_c: 3.6e-3 (HOLDS); at 0.95: 2.9e-3. q = 3 at 1.05: 1.1e-3 Hamiltonian, **below my range** (2e-3 to 3e-2: failed on the good side), momentum 4.9e-3; at 0.95: 7.9e-4 and 5.8e-3. Level 2: 5e-5 to 7e-5 (q = 1), 1e-5 (q = 3). |

P-M6 (b) is not understood yet. Mean Ricci scalar of the native mesh with fourth-order differences: -587.6
(box units) against -10 <e^(-2 zeta)|grad zeta|^2> = -605.6 spectrally: 3 per cent low, so the uniform
terms of the two codes agree (-0.207 and -0.211) and the disagreement of 0.12 is in the fluctuating part.
Candidates: (1) `compaction_ricci` differentiates and spline-interpolates a field whose shortest waves
have 4 cells (the fourth-order residual of the data on this mesh is 8 per cent, entry 6), and the mean of
R over a sphere of radius 6.5 cells is a small remainder of a large fluctuating field; (2) my areal radius
uses the angular mean of zeta, the other code the proper area; (3) an error in one of the two.

**P-M7 (before the run).** `compaction_ricci` on the same zeta Fourier-interpolated to 256^3 (8 cells
per shortest wave) and to 384^3 (run at 320^3: the lane could not give the memory for 384^3; changed before the run), orders 4 and 6, about the same peak, against the data's C(r) on 128^3
(exact spectral angular means). If (1) is the cause the geometric value at the shell radius moves from
+0.070 towards the data's -0.047 and is within 0.03 of it at 384^3 with order 6, and the largest
difference inside 1.5 r_m falls below 0.05. If it stays near +0.07, the cause is (2) or (3) and my
compaction-from-data is suspect on non-spherical fields; the constraint checks do not depend on it.

**18:38 CST, while P-M7 runs (its result not yet read): the figure of P-M6 points to cause (2), a weighting,
not to resolution.** `fig/fig_member_compaction.png` (looked at): at both radii the geometric curve is
the reader's curve plus about ONE FIFTH of the uniform term of the data (shell radius: 0.107 - 0.2 x 0.211
= 0.065 against 0.070; finder's radius: 0.189 - 0.2 x 2.91 = -0.39 against -0.32). By parts, for
R[e^(2 zeta) delta] = -e^(-2 zeta)(4 lap zeta + 2 |grad zeta|^2) on the torus:

    coordinate mean   <R>            = -10 <e^(-2 zeta) |grad zeta|^2>     (my compaction-from-data: angular means of delta and of zeta taken separately)
    area weight       <e^(2 zeta) R> =  -2 <|grad zeta|^2>                 (`compaction_ricci`: area-weighted mean on spheres, DESIGN (2.5))
    volume weight     <e^(3 zeta) R> =  +2 <e^(zeta) |grad zeta|^2>        (proper-volume integral of the density excess)

The three second-order terms are in the ratio -10 : -2 : +2. They differ because the curvature and the
conformal factor are correlated on the short scales (R is about 4 k^2 zeta), so the mean of a product is
not the product of means; in spherical symmetry about the centre there is nothing to correlate and all
agree (check (c)). So: neither code is wrong, my `compaction_from_data` is the wrong comparator on a
non-spherical field (it drops the correlation), and the prediction of P-M7 as written (resolution brings
the geometric value to the data's) should FAIL: I now expect the geometric value at the shell radius to
stay within 0.03 of +0.07 at 256^3 and 384^3. What P-M7 still tests: the recentring (native mesh about the
sub-cell centre against the interpolated mesh about its origin must give the same geometric curve).

**18:41 CST.** The first launch of P-M7 never started: the step asked for 96 GB of a lane holding 120 GB with
other agents on it and waited; I stopped my own srun after 3 minutes (no run was registered). Relaunched
with 56 GB and the largest mesh 320^3 instead of 384^3; the prediction and the later note stand with 320
in place of 384.

## 2026-12-04 18:49 CST, entry 15: outcome of P-M7

Run orch-20261205-004204-f47a5ad (16 cores; code at 6da69ddcf).

| Clause | Outcome |
|---|---|
| P-M7 as written: with resolution the geometric value moves to the data's (-0.047) | **FAILS**: +0.0700 (128^3, order 4), +0.0720 (128^3, order 6), +0.0723 and +0.0724 (256^3), +0.0723 and +0.0724 (320^3). Largest difference from the data's curve inside 1.5 r_m: 0.30 at every resolution. Resolution is not the cause. |
| The later note: it stays within 0.03 of +0.07 | HOLDS (0.0724, converged to 1e-4). |
| Recentring | Verified: the native mesh about the sub-cell centre and the interpolated meshes about their origin agree to 4e-4 (the fourth-order error of the native mesh); the mean Ricci scalar converges to -605.6 = -10 <e^(-2 zeta)|grad zeta|^2> (spectral: -605.62). |
| Areal radius in my compaction (angular mean of zeta against <e^(2 zeta)>) | Changes the data's curve by at most 0.011: not the cause either. |

Conclusion: the weighting identities of the note are the explanation (coordinate, area, proper-volume
means of the curvature differ at second order as -10 : -2 : +2). `compaction_from_data` is correct for
spherical profiles and is NOT a comparator for the reader on a member; the comparator that tests the path
is the geometric compaction of the same field before and after recentring, which agrees to 4e-4.
